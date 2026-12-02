#!/usr/bin/env bash
# Rebuild CAPSTONE_A14_REVISI: patch source DOCX -> PDF -> fill page numbers -> PDF
set -e
cd "$(dirname "$0")"
PY=~/.venvs/docx2/bin/python

$PY patch_docx.py
rm -f CAPSTONE_A14_REVISI.pdf
timeout 300 soffice --headless --norestore --convert-to pdf CAPSTONE_A14_REVISI.docx --outdir . >/dev/null 2>&1
pdftotext -layout CAPSTONE_A14_REVISI.pdf pt/all.txt
$PY fix_pagenums.py | head -1
rm -f CAPSTONE_A14_REVISI.pdf
timeout 300 soffice --headless --norestore --convert-to pdf CAPSTONE_A14_REVISI.docx --outdir . >/dev/null 2>&1
pdftotext -layout CAPSTONE_A14_REVISI.pdf pt/all.txt
pdfinfo CAPSTONE_A14_REVISI.pdf | grep Pages
