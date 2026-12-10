"""Assemble walking-day tracks (BRouter + OSM way for day 2) and driving routes into data/trip_geo.json."""
import json, math, sys, time, urllib.request, urllib.parse
from pathlib import Path

D = Path(sys.argv[1])

def hav(a, b):
    R = 6371.0
    la1, la2 = math.radians(a[1]), math.radians(b[1])
    dla, dlo = la2 - la1, math.radians(b[0] - a[0])
    h = math.sin(dla/2)**2 + math.cos(la1)*math.cos(la2)*math.sin(dlo/2)**2
    return 2*R*math.asin(math.sqrt(h))

def thin(coords, min_km=0.04):
    out = [coords[0]]
    for c in coords[1:-1]:
        if hav(out[-1], c) >= min_km:
            out.append(c)
    out.append(coords[-1])
    return out

def brouter(name):
    f = json.load(open(D / f"walk_{name}.json"))["features"][0]
    return [[round(x[0], 5), round(x[1], 5), round(x[2])] for x in f["geometry"]["coordinates"]]

def elevations(pts):
    out = []
    for i in range(0, len(pts), 100):
        chunk = pts[i:i+100]
        q = urllib.parse.urlencode({"latitude": ",".join(str(p[1]) for p in chunk),
                                    "longitude": ",".join(str(p[0]) for p in chunk)})
        req = urllib.request.Request("https://api.open-meteo.com/v1/elevation?" + q,
                                     headers={"User-Agent": "kaimanawa-trip-planner"})
        out += json.load(urllib.request.urlopen(req, timeout=30))["elevation"]
        time.sleep(1)
    return out

# Day 2: OSM "Oamaru - Boyd Track" way runs Boyd -> Oamaru; reverse it and add the hut ends.
way = json.load(open(D / "ob.json"))[0]["geojson"]["coordinates"][::-1]
d2 = [[176.2649, -39.0763]] + [[round(c[0], 5), round(c[1], 5)] for c in way] + [[176.1694, -39.1545]]
d2 = thin(d2)
cache = D / "d2_elev.json"
if not cache.exists():
    json.dump(elevations(d2), open(cache, "w"))
ev = json.load(open(cache))
# the 90 m DEM is noisy on valley sides: smooth over ~7 points (~300 m) before use
ev = [sum(ev[max(0, i-3):i+4]) / len(ev[max(0, i-3):i+4]) for i in range(len(ev))]
for p, e in zip(d2, ev):
    p.append(round(e))

days = {"d1": thin(brouter("d1")), "d2": d2, "d3": thin(brouter("d3")),
        "d4": thin(brouter("d4")), "d5": thin(brouter("d5"))}

# The legs above run hut to hut. The camps are past the huts (Tom, 28 Nov 2026):
#   night 1: on the Oamaru River, about an hour past Oamaru Hut (~3.5 km up the valley);
#   night 2: on the Ngaruroro, about 45 min past Boyd Hut (~2.6 km), on the flats past the ford.
# Move those stretches from the start of the next day onto the end of the day before.
CAMP1_KM, CAMP2_KM = 3.5, 2.6

def cut(c, km):
    d = 0.0
    for i in range(1, len(c)):
        d += hav(c[i-1], c[i])
        if d >= km:
            return i
    return len(c) - 1

i = cut(days["d2"], CAMP1_KM)
days["d1"] = days["d1"] + days["d2"][1:i+1]
days["d2"] = days["d2"][i:]
i = cut(days["d3"], CAMP2_KM)
seg = [p[:] for p in days["d3"][:i+1]]
# Day 2 elevations (Open-Meteo) and day 3's (BRouter) disagree by tens of metres at Boyd Hut;
# taper the difference out over the moved stretch so the day 2 profile has no false step.
off = days["d2"][-1][2] - seg[0][2]
lens = [0.0]
for a, b in zip(seg, seg[1:]):
    lens.append(lens[-1] + hav(a, b))
for p, l in zip(seg, lens):
    p[2] = round(p[2] + off * (1 - l / lens[-1]))
days["d2"] = days["d2"] + seg[1:]
days["d3"] = days["d3"][i:]
print("camp 1", days["d1"][-1], "camp 2", days["d2"][-1])

def stats(c):
    dist = sum(hav(a, b) for a, b in zip(c, c[1:]))
    # smooth elevation a little before summing climb, like BRouter's "filtered ascend"
    up = down = 0.0
    ref = c[0][2]
    for p in c[1:]:
        d = p[2] - ref
        if abs(d) >= 10:
            up += max(d, 0); down += max(-d, 0); ref = p[2]
    return {"km": round(dist, 1), "up": round(up), "down": round(down),
            "min": min(p[2] for p in c), "max": max(p[2] for p in c)}

out = {"walk": {k: {"coords": v, **stats(v)} for k, v in days.items()}, "drive": {}}
# Bail-out option (Tom N, Dec 2026): Venison Tops Hut -> Mangaturutu Hut -> Te Puia Hut -> Mangatutu Hot Springs
# road end, routed with BRouter (hiking-mountain) through those four points. Not part of the five days.
bail = thin(brouter("bail"))
bail_props = json.load(open(D / "walk_bail.json"))["features"][0]["properties"]
out["bail"] = {"coords": bail, **stats(bail), "h": round(int(bail_props["total-time"]) / 3600, 1)}
# Bail-out, second leg (Tom, Dec 2026): from Te Puia Hut back to the cars at Makahu Saddle on foot, by the low route
# (Makino track junction, Middle Hill Hut, Kaweka Flats Bivvy), routed with BRouter (hiking-mountain).
bail2 = thin(brouter("bail2"))
bail2_props = json.load(open(D / "walk_bail2.json"))["features"][0]["properties"]
out["bail2"] = {"coords": bail2, **stats(bail2), "h": round(int(bail2_props["total-time"]) / 3600, 1)}
for k in ["seatoun_makahu", "seatoun_palmy_makahu", "seatoun_napier_makahu", "makahu_poronui", "mangatutu_makahu"]:
    r = json.load(open(D / f"drive_{k}.json"))["routes"][0]
    out["drive"][k] = {"km": round(r["distance"]/1000), "min": round(r["duration"]/60),
                       "coords": [[round(x, 4), round(y, 4)] for x, y in thin(r["geometry"]["coordinates"], 0.3)]}
# Car 1 (Wellington crew) drives up on Fri 11 Dec and sleeps in Napier: record the two legs.
r = json.load(open(D / "drive_seatoun_napier_makahu.json"))["routes"][0]
out["drive"]["seatoun_napier_makahu"]["legs"] = [{"km": round(l["distance"]/1000), "min": round(l["duration"]/60)} for l in r["legs"]]
# Car 2 starts in Levin and joins Car 1 in Palmerston North: keep only the Levin -> Palmy lead-in
# (the Palmy -> Makahu stretch is already drawn by seatoun_palmy_makahu).
r = json.load(open(D / "drive_levin_palmy_makahu.json"))["routes"][0]
PALMY = [175.611021, -40.356028]
pts = r["geometry"]["coordinates"]
j = min(range(len(pts)), key=lambda n: hav(pts[n], PALMY))
leg = r["legs"][0]
out["drive"]["levin_palmy"] = {"km": round(leg["distance"]/1000), "min": round(leg["duration"]/60),
                               "coords": [[round(x, 4), round(y, 4)] for x, y in thin(pts[:j+1], 0.3)]}
out["drive"]["levin_palmy_makahu"] = {"km": round(r["distance"]/1000), "min": round(r["duration"]/60),
                                       "coords": [[round(x, 4), round(y, 4)] for x, y in thin(pts, 0.3)]}
# Other DOC tracks near the route (data/doc_tracks.json from scripts/fetch_doc_tracks.py): keep only the stretches
# that are not on our own route (the five days or the bail-out), as the "adjacent trails / detours" layer.
LAT0 = -39.15
KX, KY = 111.32 * math.cos(math.radians(LAT0)), 110.57
def xy(p):
    return ((p[0] - 176.2) * KX, (p[1] - LAT0) * KY)
def dseg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / ((dx * dx + dy * dy) or 1.0)))
    return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))
route = [[xy(c) for c in v["coords"]] for v in out["walk"].values()] + [[xy(c) for c in out[k]["coords"]] for k in ("bail", "bail2")]
segs = [(a, b) for r in route for a, b in zip(r, r[1:])]
NEAR_KM = 0.08
def near_route(p):
    q = xy(p)
    return any(dseg(q, a, b) < NEAR_KM for a, b in segs if abs(a[0] - q[0]) < 1 and abs(a[1] - q[1]) < 1 or abs(b[0] - q[0]) < 1 and abs(b[1] - q[1]) < 1
               or min(a[0], b[0]) - 1 < q[0] < max(a[0], b[0]) + 1 and min(a[1], b[1]) - 1 < q[1] < max(a[1], b[1]) + 1)
alt = []
junc = []
for t in json.load(open(D / "doc_tracks.json")):
    c = t["coords"]
    flags = [near_route(p) for p in c]
    for i, f in enumerate(flags):
        if f and ((i > 0 and not flags[i - 1]) or (i + 1 < len(c) and not flags[i + 1])):
            junc.append((c[i], t["name"]))
    run = []
    for p, f in zip(c, flags):
        if not f:
            run.append(p)
        else:
            if len(run) >= 2: alt.append({"name": t["name"], "type": t["type"], "coords": run})
            run = []
    if len(run) >= 2: alt.append({"name": t["name"], "type": t["type"], "coords": run})
alt = [{**a, "coords": thin(a["coords"], 0.05)} for a in alt if sum(hav(x, y) for x, y in zip(a["coords"], a["coords"][1:])) >= 0.2]
out["alt"] = alt
# Trail junctions: where a nearby DOC track leaves our route; the height comes from the nearest point of our route.
allr = [c for k in list(out["walk"]) for c in out["walk"][k]["coords"]] + out["bail"]["coords"] + out["bail2"]["coords"]
juncs = []
for pt, name in junc:
    for j in juncs:
        if hav(j["pt"], pt) < 0.25:
            j["names"].add(name); break
    else:
        near = min(allr, key=lambda r: (r[0] - pt[0]) ** 2 + ((r[1] - pt[1]) * 1.3) ** 2)
        juncs.append({"pt": pt, "ele": near[2], "names": {name}})
out["junctions"] = [{"lon": j["pt"][0], "lat": j["pt"][1], "ele": j["ele"], "names": sorted(j["names"])} for j in juncs]
print("junctions", len(juncs))
# Major peaks near the route (OSM names and heights): within 1.5 km of any route point.
routept = [c for c in allr]
pk = []
for q in json.load(open(D / "peaks.json", encoding="utf-8")):
    d = min(hav([q["lon"], q["lat"]], r) for r in routept[::2])
    if d <= 1.5:
        pk.append({**q, "name": "Kaweka J" if q["name"] == "Kaweka" else q["name"], "d": round(d, 1)})
out["peaks"] = sorted(pk, key=lambda x: -x["ele"])
print("peaks", len(out["peaks"]), ascii([(p["name"], p["ele"], p["d"]) for p in out["peaks"]]))
print("alt trails", len(alt), "pieces,", round(sum(hav(x, y) for a in alt for x, y in zip(a["coords"], a["coords"][1:]))), "km")
json.dump(out, open(D / "trip_geo.json", "w"), separators=(",", ":"))
for k, v in out["walk"].items():
    print(k, {kk: vv for kk, vv in v.items() if kk != "coords"}, len(v["coords"]))
print("bail", {kk: vv for kk, vv in out["bail"].items() if kk != "coords"}, len(out["bail"]["coords"]))
for k, v in out["drive"].items():
    print(k, v["km"], v["min"], len(v["coords"]))
kj = max(days["d5"], key=lambda p: p[2]); print("Kaweka J approx", kj)
print("size", (D / "trip_geo.json").stat().st_size)
