"""Fetch the DOC tracks near the route (DOC open data, CC BY 4.0) into data/doc_tracks.json.

Usage: python -I scripts/fetch_doc_tracks.py data
"""
import json, sys, urllib.parse, urllib.request
from pathlib import Path

D = Path(sys.argv[1])
URL = "https://services1.arcgis.com/3JjYDyG3oajxU6HO/arcgis/rest/services/DOCTracks/FeatureServer/0/query"
q = urllib.parse.urlencode({
    "where": "1=1", "geometry": "176.05,-39.34,176.52,-38.95", "geometryType": "esriGeometryEnvelope", "inSR": 4326,
    "spatialRel": "esriSpatialRelIntersects", "outFields": "TechObjectName,SubObjectType", "outSR": 4326, "f": "geojson"})
req = urllib.request.Request(URL + "?" + q, headers={"User-Agent": "kaimanawa-trip-planner"})
feats = json.load(urllib.request.urlopen(req, timeout=120))["features"]
out = []
for f in feats:
    g = f["geometry"]
    lines = g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]
    for ln in lines:
        out.append({"name": f["properties"]["TechObjectName"], "type": f["properties"]["SubObjectType"],
                    "coords": [[round(x, 5), round(y, 5)] for x, y in ln]})
json.dump(out, open(D / "doc_tracks.json", "w"), separators=(",", ":"))
print(len(out), "lines", (D / "doc_tracks.json").stat().st_size, "bytes")
