"""Fill in the real page numbers for DAFTAR ISI, DAFTAR TABEL, DAFTAR GAMBAR."""
import re

import docx
from docx.oxml.ns import qn

DOCX = "CAPSTONE_A14_REVISI.docx"
PDFTXT = "pt/all.txt"

pages = open(PDFTXT).read().split("\f")
while pages and not pages[-1].strip():
    pages = pages[:-1]

BODY_START = 10  # 0-based index of the page printed as "1"


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def printed_number(idx):
    lines = [l.strip() for l in pages[idx].split("\n") if l.strip()]
    for l in lines[:2] + lines[-2:]:
        if re.fullmatch(r"\d{1,3}", l) or re.fullmatch(r"[ivxlcdm]{1,6}", l):
            return l
    if idx >= BODY_START:
        return str(idx - BODY_START + 1)
    return None


def find_page(title, start=BODY_START):
    m = re.match(r"\s*(BAB\s+[IVX]+)", title, re.I)
    if m:
        key = norm(m.group(1))
        for i in range(start, len(pages)):
            for line in pages[i].split("\n"):
                lk = norm(line)
                if lk.startswith(key) and len(lk) <= len(key) + 10:
                    return i
        return None
    key = norm(title)[:55]
    if not key:
        return None
    keys = [key]
    stripped = re.sub(r"^\d+", "", key)
    if stripped and stripped != key:
        keys.append(stripped)
    for i in range(start, len(pages)):
        for line in pages[i].split("\n"):
            lk = norm(line)
            if not lk:
                continue
            lk2 = re.sub(r"^\d+", "", lk)
            for k in keys:
                if (lk.startswith(k) or lk2.startswith(k)) and len(lk) <= len(k) + 20:
                    return i
    return None


def find_front(title):
    key = norm(title)
    for i in range(len(pages)):
        for line in pages[i].split("\n"):
            raw = line.strip()
            if not raw or len(raw) > len(title) + 3:
                continue
            if norm(raw) == key:
                return i
    return None


def find_caption(label):
    """label like 'Tabel 3.2' -> page where that caption appears."""
    pat = re.escape(label)
    for i in range(BODY_START, len(pages)):
        if re.search(pat + r"\s+[A-Z]", pages[i]):
            return i
    return None


d = docx.Document(DOCX)

# ---------------------------------------------------------------- DAFTAR ISI
entries = []
for sdt in d.element.body.iter(qn("w:sdt")):
    for p in sdt.iter(qn("w:p")):
        ts = p.findall(".//" + qn("w:t"))
        if len(ts) < 2:
            continue
        title = "".join(t.text or "" for t in ts[:-1]).strip()
        last = ts[-1]
        if not re.fullmatch(r"[\divxlcdm]{1,6}", (last.text or "").strip()):
            continue
        entries.append((title, last))

filled = 0
ptr = BODY_START
in_body = False
for title, last in entries:
    if title.upper().startswith("BAB I"):
        in_body = True
        ptr = BODY_START
    start = ptr if in_body else 0
    idx = find_page(title, start) if in_body else find_front(title)
    if idx is None:
        continue
    num = printed_number(idx)
    if num:
        last.text = num
        filled += 1
        if in_body:
            ptr = idx


# ------------------------------------------------- DAFTAR TABEL / DAFTAR GAMBAR
def patch_list(pars):
    n = 0
    for par in pars:
        t = par.text
        m = re.match(r"((?:Tabel|Gambar)\s+\d+\.\d+)", t)
        if not m:
            continue
        idx = find_caption(m.group(1))
        if idx is None:
            continue
        num = printed_number(idx)
        if not num or not par.runs:
            continue
        par.runs[-1].text = num
        n += 1
    return n


pars = d.paragraphs
dt = [pars[i] for i in range(44, 52)]
dg = [pars[i] for i in range(53, 66)]
n1 = patch_list(dt)
n2 = patch_list(dg)

d.save(DOCX)
print(f"toc={filled} tabel={n1} gambar={n2}")
for par in dt + dg:
    print("  ", par.text)
