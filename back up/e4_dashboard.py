#!/usr/bin/env python3
"""Build Leaflet dashboard for mangrove extent + health, TJT 2025.

Reads health_v3 GeoTIFFs (UTM 48S, 20 m) -> PNG overlays (RGBA) + bounds in
WGS84 + area stats -> data.js + index.html in v2/dashboard/.
"""
import json
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image
from rasterio.warp import transform as warp_transform

BASE = Path('/home/ubuntu/mangrove_tjt')
V2L = BASE / 'v2/labels'
OUT = BASE / 'v2/dashboard'
OUT.mkdir(exist_ok=True)
(OUT / 'assets').mkdir(exist_ok=True)

KECS = ['Kuala_Jambi', 'Mendahara', 'Muara_Sabak_Timur', 'Nipah_Panjang']
# RGBA: outside transparent; degraded red, less yellow, healthy green
COLS = {1: (228, 77, 68), 2: (240, 200, 70), 3: (56, 168, 82)}

overlays = {}
areas = {}
for kec in KECS:
    stem = kec + '_2025_20m'
    with rasterio.open(V2L / f'health_v3_{stem}.tif') as s:
        h = s.read(1)
        xs, ys = warp_transform(s.crs, 'EPSG:4326',
                                [s.bounds.left, s.bounds.right],
                                [s.bounds.bottom, s.bounds.top])
    # Leaflet wants [[S,W],[N,E]]; warp gives xs=[W,E], ys=[S,N]
    b = [[ys[0], xs[0]], [ys[1], xs[1]]]
    rgba = np.zeros((*h.shape, 4), dtype='uint8')
    for k, c in COLS.items():
        rgba[h == k] = (*c, 165)
    # upscale x2 for web legibility
    im = Image.fromarray(rgba).resize((h.shape[1] * 2, h.shape[0] * 2), Image.NEAREST)
    p = OUT / 'assets' / f'health_{kec}.png'
    im.save(p)
    overlays[kec] = {'png': f'assets/health_{kec}.png', 'bounds': b}
    n = {int(k): int((h == k).sum()) for k in (1, 2, 3)}
    areas[kec] = n
    print(kec, b, n)

data = {'overlays': overlays, 'areas': areas}
(OUT / 'data.js').write_text('const DATA = ' + json.dumps(data) + ';')

html = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Peta Mangrove Tanjung Jabung Timur 2025</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
 body{margin:0;font-family:system-ui,sans-serif;background:#0f172a;color:#e2e8f0}
 #map{height:100vh;width:100%}
 .panel{position:fixed;top:12px;left:12px;z-index:1000;background:#0f172acc;
   border:1px solid #334155;border-radius:10px;padding:14px 16px;max-width:300px}
 .panel h1{font-size:15px;margin:0 0 4px}
 .panel .sub{font-size:11px;color:#94a3b8;margin-bottom:10px}
 .kec{font-size:13px;margin:2px 0 8px;cursor:pointer}
 .sw{display:inline-block;width:11px;height:11px;border-radius:2px;margin-right:6px;vertical-align:-1px}
 .tbl{width:100%;font-size:11px;border-collapse:collapse;margin-top:8px}
 .tbl td,.tbl th{padding:2px 4px;text-align:right;border-bottom:1px solid #1e293b}
 .tbl th{color:#94a3b8;font-weight:500}
 .note{font-size:10px;color:#64748b;margin-top:10px;line-height:1.4}
</style>
</head>
<body>
<div class="panel">
 <h1>Mangrove Tanjung Jabung Timur</h1>
 <div class="sub">Extent + kesehatan 2025 · Sentinel-2 · U-Net v2b</div>
 <div id="kecList"></div>
 <table class="tbl" id="areaTbl"></table>
 <div class="note">Kelas kesehatan = ambang NDVI/NDMI di dalam extent
 (Pujiono 2013; Baloloy 2020). Label 2025 interpretasi citra,
 bukan ground truth lapangan.</div>
</div>
<div id="map"></div>
<script src="data.js"></script>
<script>
const map = L.map('map',{zoomControl:true}).setView([-1.2,104.0],9);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
 {attribution:'© OpenStreetMap'}).addTo(map);
const layers={};
let boundsAll=null;
for(const [kec,o] of Object.entries(DATA.overlays)){
 layers[kec]=L.imageOverlay(o.png,o.bounds,{opacity:1});
 if(!boundsAll)boundsAll=L.latLngBounds(o.bounds);
 else boundsAll.extend(o.bounds);
}
map.fitBounds(boundsAll);
const NAMES={Kuala_Jambi:'Kuala Jambi',Mendahara:'Mendahara',
 Muara_Sabak_Timur:'Muara Sabak Timur',Nipah_Panjang:'Nipah Panjang'};
const list=document.getElementById('kecList');
const tbl=document.getElementById('areaTbl');
tbl.innerHTML='<tr><th></th><th>Sehat</th><th>Kurang</th><th>Degr.</th><th>Total</th></tr>';
for(const kec in DATA.overlays){
 const a=DATA.areas[kec];
 const px=20*20/1e4;
 const t=(a[1]+a[2]+a[3])*px;
 const row=document.createElement('div');
 row.className='kec';
 row.innerHTML=`<span class="sw" style="background:#38a852"></span>${NAMES[kec]}`;
 row.onclick=()=>{map.fitBounds(DATA.overlays[kec].bounds);
  for(const k in layers)layers[k][k===kec?'addTo':'removeFrom'](map);
  show(kec);};
 list.appendChild(row);
 const tr=document.createElement('tr');
 tr.innerHTML=`<td style="text-align:left">${NAMES[kec]}</td>
  <td>${(a[3]*px).toFixed(0)}</td><td>${(a[2]*px).toFixed(0)}</td>
  <td>${(a[1]*px).toFixed(0)}</td><td>${t.toFixed(0)}</td>`;
 tbl.appendChild(tr);
}
function show(kec){for(const k in layers)layers[k].removeFrom(map);
 layers[kec].addTo(map);}
// start: all layers on
for(const k in layers)layers[k].addTo(map);
</script>
</body>
</html>
"""
(OUT / 'index.html').write_text(html)
print('dashboard built:', OUT)
