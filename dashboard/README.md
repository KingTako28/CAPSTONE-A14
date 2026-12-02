# Mangrove TJT Dashboard - Kelompok A14

Interactive dashboard for mangrove extent and health mapping in Tanjung Jabung
Timur, Jambi. Static site: plain HTML/CSS/JS with Leaflet, no build step.

## Data

- Extent 16,464.3 ha; healthy 12,762.6 ha (77.5%), less healthy 1,883.0 ha
  (11.4%), degraded 1,818.6 ha (11.0%).
- Model `best_unet_v2b.pt` (7.77M params): IoU 0.325 (CI 0.270-0.379),
  F1 0.490, OA 62.7%, kappa 0.224.
- Four districts: Kuala Jambi, Mendahara, Muara Sabak Timur, Nipah Panjang.

## Run locally

```bash
python3 -m http.server 8094
```

Then open <http://localhost:8094/>.

## Files

- `index.html` - single-page dashboard, hash routing per section
- `data.json` - figures consumed by the page
- `assets/` - hero, banner and map overlays
