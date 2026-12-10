"""Fetch DOC huts near the route, with bunk counts (DOC open data, CC BY 4.0), into data/doc_huts.json.

Usage: python -I scripts/fetch_doc_huts.py data
"""
import json, re, sys, urllib.parse, urllib.request
from pathlib import Path

D = Path(sys.argv[1])
URL = "https://services1.arcgis.com/3JjYDyG3oajxU6HO/arcgis/rest/services/DOC_Huts_Open_Data/FeatureServer/0/query"
q = urllib.parse.urlencode({"where": "1=1", "geometry": "176.05,-39.36,176.55,-38.95", "geometryType": "esriGeometryEnvelope",
                            "inSR": 4326, "spatialRel": "esriSpatialRelIntersects", "outFields": "*", "outSR": 4326, "f": "geojson"})
req = urllib.request.Request(URL + "?" + q, headers={"User-Agent": "kaimanawa-trip-planner"})
out = []
for f in json.load(urllib.request.urlopen(req, timeout=120))["features"]:
    p = f["properties"]
    ch = {p.get(f"CharName{i}"): p.get(f"CharValue{i}") for i in (2, 3, 4, 14, 15) if p.get(f"CharName{i}")}
    m = re.match(r"\d+", ch.get("WEB_HUT_BUNKS") or "")
    name = re.sub(r"^T\d: ", "", p["TechObjectName"])
    name = re.sub(r" \(H\)$", "", name)
    out.append({"name": name, "type": p["SubObjectType"], "lon": round(f["geometry"]["coordinates"][0], 5),
                "lat": round(f["geometry"]["coordinates"][1], 5), "bunks": int(m.group()) if m else None,
                "facilities": ch.get("WEB_FACILITIES_HUT") or ""})
json.dump(out, open(D / "doc_huts.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(out), "huts")
