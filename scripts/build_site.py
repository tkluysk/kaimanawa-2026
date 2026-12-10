"""Write docs/trip-data.js and docs/kaimanawa-kaweka-2026.gpx from data/trip_geo.json.

Usage: python -I scripts/build_site.py <repo root>
"""
import json
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(sys.argv[1])
geo = json.load(open(ROOT / "data" / "trip_geo.json"))

DOC = "https://www.doc.govt.nz/parks-and-recreation/places-to-go"
KAI = DOC + "/central-north-island/places/kaimanawa-forest-park"
KAW = DOC + "/hawkes-bay/places/kaweka-forest-park"
URLS = {
    "makahu": KAW + "/things-to-do/huts/makahu-saddle-hut/",
    "poronui": KAI + "/things-to-do/tracks/boyd-oamaru-and-cascade-hut-tracks/",
    "oamaru": KAI + "/things-to-do/huts/oamaru-hut/",
    "boyd": KAI + "/things-to-do/huts/boyd-hut/",
    "tussock": KAW + "/things-to-do/huts/tussock-hut/",
    "harkness": KAW + "/things-to-do/huts/harkness-hut/",
    "venison": KAW + "/things-to-do/huts/venison-tops-hut-tira-lodge/",
    "kawekaj": KAW + "/",
    "tepuke": KAW + "/things-to-do/huts/te-pukeohikarua-te-puke-hut/",
    "mangaturutu": KAW + "/things-to-do/huts/mangaturutu-hut/",
    "ford_oamaru": "https://flowrate.co.nz/river/mohaka-river/poronui-station",
    "ford_ngaruroro": "https://flowrate.co.nz/river/ngaruroro-river/kuripapango",
    "ford_oamaru2": "https://flowrate.co.nz/river/mohaka-river/poronui-station",
    "ford_waitawhero": "https://flowrate.co.nz/river/ngaruroro-river/kuripapango",
    "ford_boyd_pre": "https://flowrate.co.nz/river/ngaruroro-river/kuripapango",
    "ford_ngaawapurua": "https://flowrate.co.nz/river/ngaruroro-river/kuripapango",
    "ford_harkness": "https://flowrate.co.nz/river/ngaruroro-river/kuripapango",
    "ballard": KAW + "/things-to-do/huts/ballard-hut/",
}

POINTS = [
    # id, name, lat, lon, kind, note
    ("seatoun", "Seatoun (Car 1 leaves)", -41.3260, 174.8320, "town", "Tom K, Henry, Halifax, Jonathan and Gils. Leaves Fri 11 Dec at 15:00 and sleeps in Napier."),
    ("levin", "Levin (Car 2 leaves)", -40.6218, 175.2864, "town", "Tom N, Kahu and Tane. Drives to Palmerston North to collect Leo, then on to Makahu Saddle."),
    ("palmy", "Palmerston North (pick up Leo)", -40.3560, 175.6110, "town", "Car 2 collects Leo here on Saturday morning (Car 1 goes via Napier instead)."),
    ("napier", "Napier", -39.4928, 176.9120, "town", "The Wellington crew (Car 1) sleeps here in an Airbnb on Fri 11 Dec: about 4 h 25 from Seatoun, then 1 h 15 (69 km) to Makahu Saddle on Saturday. Fuel, food and supplies."),
    ("taupo", "Taupō", -38.6857, 176.0702, "town", "Nearest town to the Poronui start, on the Napier–Taupō road (SH5)."),
    ("makahu", "Makahu Saddle car park", -39.2869, 176.4078, "car", "Cars wait here all week. Merv collects us at 10:00 on Sat 12 Dec; Kate meets us here on Wed 16 Dec."),
    ("poronui", "Taharua road end, Poronui (Helisika hangar)", -38.9978, 176.2950, "start", "Start of the walk. Poled route through private Poronui Station: foot traffic only, no hunting, no dogs."),
    ("oamaru", "Oamaru Hut", -39.0763, 176.2649, "hut", "Day 1 passes here; the camp is about an hour further up the Oamaru River."),
    ("camp1", "Camp 1: Oamaru River", -39.09318, 176.23712, "camp", "Night 1 (Sat 12 Dec). The best campsites, about an hour (3.5 km) past Oamaru Hut up the Oamaru River. Position approximate."),
    ("boyd", "Boyd Hut", -39.1545, 176.1694, "hut", "Day 2 passes here: serviced hut, 16 bunks, airstrip. The camp is about 45 min further on."),
    ("camp2", "Camp 2: Ngaruroro River", -39.17424, 176.17997, "camp", "Night 2 (Sun 13 Dec). A great spot on the Ngaruroro, about 45 min (2.6 km) past Boyd Hut, past the ford. Position approximate."),
    ("ford_oamaru", "River crossing: Kaipō/Oamaru River", -39.0726, 176.2683, "ford", "Day 1, just before Oamaru Hut (position approximate). Fine at normal flow; don't cross if it's up. Nearest gauge: Mohaka at Poronui Station."),
    ("ford_oamaru2", "River crossing: Oamaru River (day 2)", -39.12474, 176.1933, "ford", "About 5.8 km in: the track crosses the Oamaru River here, with the Waitawhero Stream joining beside it. Position taken from the OpenStreetMap river line, so approximate. DOC says the upper Kaipō (Oamaru) has numerous crossings and log jams. Nearest gauge: Mohaka at Poronui Station."),
    ("ford_waitawhero", "Stream crossings: Waitawhero Stream", -39.1410, 176.1945, "ford", "The track zigzags across the Waitawhero Stream about 5 times on the way down towards Boyd Hut. Positions approximate. No gauge on the stream; the Ngaruroro at Kuripapango shows how wet the catchment is."),
    ("ford_boyd_pre", "River crossing: Ngaruroro River, before Boyd Hut", -39.1507, 176.1764, "ford", "About 0.8 km before Boyd Hut: the track crosses the braided Ngaruroro (several channels) to reach the hut on the far side. Taken from the OpenStreetMap track and river lines, so the exact ford isn't known: look for the best line when you get there. Gauge downstream: Ngaruroro at Kuripapango."),
    ("ford_ngaruroro", "River crossing: Ngaruroro River", -39.1692, 176.1794, "ford", "End of day 2, about 2 km past Boyd Hut, with two smaller channels in the next km. Usually below knee deep; floods quickly after rain. If it's up, camp at Boyd Hut. Gauge downstream: Ngaruroro at Kuripapango."),
    ("ford_ngaawapurua", "Stream crossings: Ngaawapurua Stream", -39.1958, 176.2296, "ford", "Day 3, the last 3 km into Harkness Hut: about 30 crossings through scrub. Easy at normal flow. No gauge on the stream; the Ngaruroro at Kuripapango shows how wet the catchment is."),
    ("ford_harkness", "Stream crossings past Harkness Hut", -39.1954, 176.2430, "ford", "Start of day 4: five crossings in the first 600 m before the climb. Same stream system as day 3."),
    ("tussock", "Tussock Hut", -39.1656, 176.2153, "hut", "Lunch or morning-tea stop on day 3, at the top of the climb from the Ngaruroro."),
    ("harkness", "Harkness Hut", -39.1955, 176.2392, "camp", "Night 3 (Mon 14 Dec), Tane's birthday: chocolate pudding. Wood stove, rain tank, long drop."),
    ("venison", "Venison Tops Hut (Tira Lodge)", -39.2472, 176.3217, "camp", "Night 4 (Tue 15 Dec). On the edge of the Kaweka tops. DOC alert: broken water tap; a crew is due to fix it on 14 Dec. If it isn't fixed, take the tank lid off and reach in."),
    ("kawekaj", "Kaweka J, 1724 m", -39.2762, 176.3819, "peak", "Highest point of the trip; memorial cairn. Exposed tops."),
    ("tepuke", "Te Pukeohikarua (Te Puke) Hut", -39.1935, 176.2766, "hut", "Day 4 passes here after about 4 km: a good first break."),
    ("mangaturutu", "Mangaturutu Hut", -39.2192, 176.3299, "hut", "Shelter option, and the start of the easier way out: down to Te Puia Hut and out to Mangatutu (dotted line)."),
    ("tepuia", "Te Puia Hut (Te Puia Lodge)", -39.1724, 176.4098, "hut", "Bail-out option: on the way from Mangaturutu Hut down to Mangatutu."),
    ("mangatutu", "Mangatutu Hot Springs road end (bail-out exit)", -39.1827, 176.4587, "car", "End of the bail-out walk. The cars are at Makahu Saddle, about 32 km and an hour away by road: two people would have to hitch or get a lift round to fetch them."),
    ("middlehill", "Middle Hill Hut", -39.2275, 176.4253, "hut", "Bail-out route on foot from Te Puia Hut back to the cars, by the low route."),
    ("kawekaflats", "Kaweka Flats Bivvy", -39.2622, 176.4167, "hut", "Bail-out route on foot from Te Puia Hut back to the cars: the last 3.5 km or so climbs from here to Makahu Saddle."),
    ("ballard", "Ballard Hut", -39.2380, 176.3698, "hut", "Other hut nearby (shelter option)."),
]

import math
def hav_km(a, b):
    la1, la2 = math.radians(a[1]), math.radians(b[1])
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(math.radians(b[0] - a[0]) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))
huts_doc = json.load(open(ROOT / "data" / "doc_huts.json", encoding="utf-8"))

def get_heights(coords):
    """Heights in m for (lat, lon) pairs from the Open-Meteo elevation API, cached in data/hut_elev.json."""
    import urllib.parse, urllib.request
    cache_file = ROOT / "data" / "hut_elev.json"
    cache = json.load(open(cache_file)) if cache_file.exists() else {}
    key = lambda c: f"{c[0]:.4f},{c[1]:.4f}"
    todo = [c for c in coords if key(c) not in cache]
    for i in range(0, len(todo), 100):
        chunk = todo[i:i + 100]
        q = urllib.parse.urlencode({"latitude": ",".join(str(c[0]) for c in chunk), "longitude": ",".join(str(c[1]) for c in chunk)})
        req = urllib.request.Request("https://api.open-meteo.com/v1/elevation?" + q, headers={"User-Agent": "kaimanawa-trip-planner"})
        for c, e in zip(chunk, json.load(urllib.request.urlopen(req, timeout=30))["elevation"]):
            cache[key(c)] = e
    if todo:
        json.dump(cache, open(cache_file, "w"))
    return {key(c): round(cache[key(c)] / 10) * 10 for c in coords}

heights = get_heights([(p[2], p[3]) for p in POINTS if p[4] in ("hut", "camp")] + [(h["lat"], h["lon"]) for h in huts_doc])
hkey = lambda lat, lon: f"{lat:.4f},{lon:.4f}"
points = []
used = set()
for p in POINTS:
    d = dict(zip(["id", "name", "lat", "lon", "kind", "note"], p), url=URLS.get(p[0], ""),
             link="River level on FlowRate" if p[4] == "ford" else "DOC page")
    if p[4] in ("hut", "camp"):
        d["ele"] = heights[hkey(p[2], p[3])]
    if p[4] in ("hut", "camp", "car"):
        best = min(huts_doc, key=lambda h: hav_km([p[3], p[2]], [h["lon"], h["lat"]]))
        if hav_km([p[3], p[2]], [best["lon"], best["lat"]]) < 0.3 and best["bunks"]:
            d["bunks"] = best["bunks"]
            used.add(best["name"])
    points.append(d)
# Other DOC huts in the area (not already a marker on the map), shown subtly
for h in huts_doc:
    h["ele"] = heights[hkey(h["lat"], h["lon"])]
others = [h for h in huts_doc if h["name"] not in used and not any(
    hav_km([h["lon"], h["lat"]], [q[3], q[2]]) < 0.3 for q in POINTS if q[4] in ("hut", "camp", "car"))]

data = {
    "points": points,
    "huts": others,
    "walk": geo["walk"],
    "drive": geo["drive"],
    "bail": geo["bail"],
    "alt": geo["alt"],
    "bail2": geo["bail2"],
    "peaks": geo["peaks"],
}
docs = ROOT / "docs"
docs.mkdir(exist_ok=True)
(docs / "trip-data.js").write_text(
    "window.TRIP = " + json.dumps(data, separators=(",", ":")) + ";\n", encoding="utf-8")

# GPX: one track per walking day, plus the waypoints, for offline phone apps.
DAY_NAMES = {
    "d1": "Day 1 Sat 12 Dec: Taharua road end past Oamaru Hut to camp on the Oamaru River",
    "d2": "Day 2 Sun 13 Dec: Oamaru River camp past Boyd Hut to camp on the Ngaruroro",
    "d3": "Day 3 Mon 14 Dec: Ngaruroro camp to Tussock Hut to Harkness Hut",
    "d4": "Day 4 Tue 15 Dec: Harkness Hut to Venison Tops Hut",
    "d5": "Day 5 Wed 16 Dec: Venison Tops Hut over Kaweka J to Makahu Saddle",
}
out = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<gpx version="1.1" creator="kaimanawa-2026" xmlns="http://www.topografix.com/GPX/1/1">',
       '<metadata><name>Kaimanawa to Kaweka traverse, 12-16 Dec 2026</name></metadata>']
for p in POINTS:
    if p[4] in ("town",):
        continue
    out.append(f'<wpt lat="{p[2]}" lon="{p[3]}"><name>{escape(p[1])}</name><desc>{escape(p[5])}</desc></wpt>')
for k, name in DAY_NAMES.items():
    out.append(f"<trk><name>{escape(name)}</name><trkseg>")
    out += [f'<trkpt lat="{c[1]}" lon="{c[0]}"><ele>{c[2]}</ele></trkpt>' for c in geo["walk"][k]["coords"]]
    out.append("</trkseg></trk>")
out.append("<trk><name>Bail-out option (not part of the 5 days): Venison Tops Hut via Mangaturutu Hut and Te Puia Hut to Mangatutu Hot Springs</name><trkseg>")
out += [f'<trkpt lat="{c[1]}" lon="{c[0]}"><ele>{c[2]}</ele></trkpt>' for c in geo["bail"]["coords"]]
out.append("</trkseg></trk>")
out.append("<trk><name>Bail-out option, second leg: Te Puia Hut by Middle Hill Hut and Kaweka Flats Bivvy back to the cars at Makahu Saddle</name><trkseg>")
out += [f'<trkpt lat="{c[1]}" lon="{c[0]}"><ele>{c[2]}</ele></trkpt>' for c in geo["bail2"]["coords"]]
out.append("</trkseg></trk>")
out.append("</gpx>")
(docs / "kaimanawa-kaweka-2026.gpx").write_text("\n".join(out), encoding="utf-8")
print("wrote", docs / "trip-data.js", docs / "kaimanawa-kaweka-2026.gpx")
