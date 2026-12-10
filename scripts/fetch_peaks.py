"""Fetch named peaks with heights near the route from OpenStreetMap (via Nominatim) into data/peaks.json.

Usage: python -I scripts/fetch_peaks.py data
"""
import json, sys, time, urllib.parse, urllib.request
from pathlib import Path

D = Path(sys.argv[1])
W, E, S, N = 176.05, 176.55, -39.36, -38.95
COLS, ROWS = 5, 4
seen = {}
for i in range(COLS):
    for j in range(ROWS):
        x0, x1 = W + (E - W) * i / COLS, W + (E - W) * (i + 1) / COLS
        y0, y1 = N + (S - N) * j / ROWS, N + (S - N) * (j + 1) / ROWS
        q = urllib.parse.urlencode({"q": "peak", "format": "json", "extratags": 1, "limit": 50,
                                    "viewbox": f"{x0},{y0},{x1},{y1}", "bounded": 1})
        req = urllib.request.Request("https://nominatim.openstreetmap.org/search?" + q, headers={"User-Agent": "kaimanawa-trip-planner"})
        for e in json.load(urllib.request.urlopen(req, timeout=60)):
            ele = (e.get("extratags") or {}).get("ele")
            if e["type"] == "peak" and ele:
                seen[e["osm_id"]] = {"name": e["name"], "ele": round(float(ele)), "lat": round(float(e["lat"]), 5), "lon": round(float(e["lon"]), 5)}
        time.sleep(1.2)
json.dump(list(seen.values()), open(D / "peaks.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(seen), "peaks")
