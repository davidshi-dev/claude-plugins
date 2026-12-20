"""Background maps for the trip page.

Usage: python3 scripts/basemap.py trip.json out_dir

trip.json: {"days": {...}, "items": {...}}, the documents of the page (the file that passed check.mjs).
Writes out_dir/YYYY-MM-DD.json for each day. Publish those files as maps/YYYY-MM-DD.json beside the page.

Each file holds:
- roads, water, railways, parks and place names: OpenFreeMap vector tiles (ofm.py), decoded here, so the page
  never loads tiles. Overpass is the fallback when OpenFreeMap fails. A big day also gets street-level patches
  around each group of stops, which the page shows when the traveller zooms in;
- country borders, and coastlines where the tiles gave no water: Natural Earth via world-atlas on jsDelivr;
- the walking and driving path of each leg: OSRM on routing.openstreetmap.de, one request a second.
A source that fails is left out of the file; a day with no file gets Natural Earth borders from the page itself.
Data (c) OpenMapTiles (c) OpenStreetMap contributors (ODbL); the page shows the credit.
"""
import json
import math
import pathlib
import re
import sys
import time
import urllib.parse
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).parent))  # ofm.py sits beside this script, also under python3 -I
import ofm  # noqa: E402

OVERPASS = ('https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://overpass.kumi.systems/api/interpreter')
AGENT = ofm.AGENT
WORLD = 'https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/countries-50m.json'
ROUTER = 'https://routing.openstreetmap.de/routed-{}/route/v1/driving/{},{};{},{}?overview=simplified&geometries=geojson'
PROFILE = {'walk': 'foot', 'car': 'car', 'taxi': 'car'}
FLIGHT_KM = 150  # a longer leg that is not by road or rail is a flight: the page draws an arc, not a path
MAJOR = ('motorway', 'trunk', 'primary', 'secondary', 'tertiary')
MINOR = ('residential', 'unclassified', 'living_street', 'pedestrian')
PLACE_RANK = {'city': 1, 'town': 2, 'village': 3, 'suburb': 3, 'hamlet': 4}
SMALL = 0.08  # degrees of latitude (~9 km): below this, add minor roads and parks
LARGE = 0.5   # degrees: above this, only main roads, towns and villages, and coarser lines


def bbox_for(points, pad=0.15, min_km=2):
    lats = [p[0] for p in points]
    lngs = [p[1] for p in points]
    s, n, w, e = min(lats), max(lats), min(lngs), max(lngs)
    dlat, dlng = n - s, e - w
    s, n, w, e = s - dlat * pad, n + dlat * pad, w - dlng * pad, e + dlng * pad
    min_lat = min_km / 111 * 1.0001  # a hair over, so float error never lands under min_km
    min_lng = min_km / (111 * math.cos(math.radians((s + n) / 2)))
    if n - s < min_lat:
        mid = (s + n) / 2
        s, n = mid - min_lat / 2, mid + min_lat / 2
    if e - w < min_lng:
        mid = (w + e) / 2
        w, e = mid - min_lng / 2, mid + min_lng / 2
    # the map box on screen is wider than tall: cover at least twice the height in width
    k = math.cos(math.radians((s + n) / 2))
    if (e - w) * k < 2 * (n - s):
        mid, half = (w + e) / 2, (n - s) / k
        w, e = mid - half, mid + half
    return (s, w, n, e)


def query(bbox):
    b = ','.join(f'{v:.5f}' for v in bbox)
    small = bbox[2] - bbox[0] < SMALL
    if max(bbox[2] - bbox[0], bbox[3] - bbox[1]) > LARGE:  # borders come from Natural Earth: only towns here
        return f'[out:json][timeout:90];\nnode["place"~"^(city|town)$"]({b});\nout;'
    minor = (f'way["highway"~"^({"|".join(MINOR)})$"]({b});\n  way["leisure"="park"]({b});\n  ') if small else ''
    return (f'[out:json][timeout:90];\n(\n  way["highway"~"^({"|".join(MAJOR)})(_link)?$"]({b});\n  {minor}'
            f'way["natural"="water"]({b});\n  relation["natural"="water"]({b});\n  way["waterway"="river"]({b});\n'
            f'  way["natural"="coastline"]({b});\n  way["railway"="rail"]({b});\n'
            f'  node["place"~"^(city|town|village|suburb|hamlet)$"]({b});\n);\nout geom;')


def fetch(q):
    data = urllib.parse.urlencode({'data': q}).encode()
    err = None
    for attempt, url in enumerate(OVERPASS):  # each server once; when all fail the day goes on without OpenStreetMap
        req = urllib.request.Request(url, data=data, headers={'User-Agent': AGENT})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.load(r)
        except (urllib.error.HTTPError, OSError, ValueError) as e:  # ValueError: an error page, not JSON
            if isinstance(e, urllib.error.HTTPError) and e.code not in (429, 502, 503, 504):
                raise
            err = e
            time.sleep(10 * (attempt + 1))
    raise err


def _pts(geometry, tol):
    out = []
    geometry = geometry or []
    for k, g in enumerate(geometry):
        p = [round(g['lat'], 4), round(g['lon'], 4)]
        last = k == len(geometry) - 1  # always keep the end point, so lines still meet
        if out and (p == out[-1] or (not last and abs(p[0] - out[-1][0]) < tol and abs(p[1] - out[-1][1]) < tol)):
            continue
        out.append(p)
    return out


def _grow(bbox):
    """bbox with half its size again on each side: lines are kept that far out, so panning shows no cut ends."""
    s, w, n, e = bbox
    return (s - (n - s) / 2, w - (e - w) / 2, n + (n - s) / 2, e + (e - w) / 2)


def _clip(line, box):
    s, w, n, e = box
    pieces, cur = [], []
    for p in line:
        if s <= p[0] <= n and w <= p[1] <= e:
            cur.append(p)
        else:
            if len(cur) > 1:
                pieces.append(cur)
            cur = []
    if len(cur) > 1:
        pieces.append(cur)
    return pieces


def stitch(segments):
    """Join way segments that share end points into closed rings (multipolygon outers)."""
    segs = [list(s) for s in segments if len(s) > 1]
    rings = []
    while segs:
        ring = segs.pop(0)
        changed = True
        while ring[0] != ring[-1] and changed:
            changed = False
            for i, seg in enumerate(segs):
                if seg[0] == ring[-1]:
                    ring += seg[1:]
                elif seg[-1] == ring[-1]:
                    ring += seg[::-1][1:]
                elif seg[-1] == ring[0]:
                    ring = seg[:-1] + ring
                elif seg[0] == ring[0]:
                    ring = seg[::-1][:-1] + ring
                else:
                    continue
                segs.pop(i)
                changed = True
                break
        if ring[0] == ring[-1] and len(ring) > 3:
            rings.append(ring)
    return rings


def convert(osm, bbox):
    s, w, n, e = bbox
    span = max(n - s, e - w)
    large = span > LARGE
    tol = span / (600 if large else 1500)
    major = MAJOR[:3] if large else MAJOR
    near = _grow(bbox)
    out = {'v': 1, 'bbox': list(bbox), 'water': [], 'parks': [], 'coast': [], 'rivers': [],
           'minor': [], 'major': [], 'rail': [], 'places': []}

    def area(ring, key):
        lats = [p[0] for p in ring]
        lngs = [p[1] for p in ring]
        if max(max(lats) - min(lats), max(lngs) - min(lngs)) >= span / 200:  # drop ponds too small to see
            out[key].append(ring)

    for el in osm.get('elements', []):
        t = el.get('tags', {})
        if el['type'] == 'node':
            if t.get('name') and t.get('place') in PLACE_RANK and PLACE_RANK[t['place']] <= (3 if large else 4):
                out['places'].append([t['name'], round(el['lat'], 4), round(el['lon'], 4), PLACE_RANK[t['place']]])
            continue
        if el['type'] == 'relation':
            if t.get('natural') == 'water':
                outers = [_pts(m.get('geometry'), tol) for m in el.get('members', []) if m.get('role') == 'outer']
                for ring in stitch(outers):
                    area(ring, 'water')
            continue
        line = _pts(el.get('geometry'), tol)
        if len(line) < 2:
            continue
        if t.get('natural') == 'water' and line[0] == line[-1]:
            area(line, 'water')
        elif t.get('leisure') == 'park' and line[0] == line[-1]:
            area(line, 'parks')
        else:
            hw = t.get('highway', '').replace('_link', '')
            if hw in MAJOR and hw not in major:
                continue
            key = ('major' if hw in MAJOR else 'minor' if hw in MINOR else 'coast' if t.get('natural') == 'coastline'
                   else 'rivers' if t.get('waterway') == 'river' else 'rail' if t.get('railway') == 'rail' else None)
            if key:
                out[key] += _clip(line, near)
    out['places'].sort(key=lambda p: p[3])
    return out


def km(a, b):
    r = math.radians
    h = math.sin(r(b[0] - a[0]) / 2) ** 2 + math.cos(r(a[0])) * math.cos(r(b[0])) * math.sin(r(b[1] - a[1]) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def _docs(x):
    return x if isinstance(x, dict) else {d['id']: d for d in x}


CAR_WORDS = re.compile(r'\b(taxi|cab|uber|drive|car)\b', re.I)
WALK_WORDS = re.compile(r'\bwalk', re.I)
JOURNEY = re.compile(r'\bto\b', re.I)
FLIGHT_WORDS = re.compile(r'\b(flights?|fly|plane)\b', re.I)


def mode_of(it):
    """The leg's mode. A Travel item has no travelMode (its duration is the journey): a taxi, drive or walk by its title."""
    if it.get('travelMode'):
        return it['travelMode']
    if it.get('category') != 'Travel':
        return None
    title = it.get('title', '')
    if not JOURNEY.search(title) or FLIGHT_WORDS.search(title):  # as wayOf in trip-page.html: only a journey ("… to …") names a leg; a flight is an arc
        return None
    return 'car' if CAR_WORDS.search(title) else 'walk' if WALK_WORDS.search(title) else None


def stops(trip, day, plan=None):
    """The day's pins in the order the page joins them (dayMap in trip-page.html): last night's base, the placed
    main items of one plan ('main' or 'backup'; default the day's usePlan), tonight's base.
    Each stop is (lat, lng, mode of the leg that ends there)."""
    days, items = _docs(trip['days']), _docs(trip['items'])
    ids = sorted(days)
    k = ids.index(day)
    has = lambda o, a, b: isinstance(o.get(a), (int, float)) and isinstance(o.get(b), (int, float))
    out = []
    prev = days[ids[k - 1]] if k else {}
    if has(prev, 'baseLat', 'baseLng'):
        out.append((prev['baseLat'], prev['baseLng'], None))
    plan = plan or ('backup' if days[day].get('usePlan') == 'backup' else 'main')
    main = sorted((i for i in items.values() if i.get('day') == day and (i.get('plan') == 'backup') == (plan == 'backup')
                   and i.get('kind') != 'extra' and i.get('status') != 'skipped'), key=lambda i: i.get('order') or 0)
    last_item = False  # several items at one place share a pin, but never with a base
    for it in main:
        if not has(it, 'lat', 'lng'):
            continue
        if not (last_item and (it['lat'], it['lng']) == out[-1][:2]):
            out.append((it['lat'], it['lng'], mode_of(it)))
        last_item = True
    t = days[day]
    if has(t, 'baseLat', 'baseLng') and not (out and (t['baseLat'], t['baseLng']) == out[-1][:2]):
        back = (t['baseLat'], t['baseLng'])  # back to tonight's stay: on foot up to 2 km, as the page estimates it
        d = km(out[-1], back) if out else 0  # as the page: a far way back is a drive only after a road leg, else an arc
        out.append((*back, ('walk' if d <= 2 else 'car' if d <= FLIGHT_KM or out[-1][2] in PROFILE else None) if out else None))
    others = [(i['lat'], i['lng'], None) for i in items.values() if i.get('day') == day and has(i, 'lat', 'lng')]
    return out, others


def route(a, b):
    """(path, minutes) of one leg: the path as [[lat, lng], ...] from a's pin to b's and the router's travel time;
    None for no road mode, a flight, or no answer."""
    prof = PROFILE.get(b[2])
    d = km(a, b)
    if not prof or d < 0.05 or (d > FLIGHT_KM and b[2] not in ('car', 'taxi')):
        return None
    req = urllib.request.Request(ROUTER.format(prof, a[1], a[0], b[1], b[0]), headers={'User-Agent': AGENT})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            best = json.load(r)['routes'][0]
            coords = best['geometry']['coordinates']
    except (OSError, ValueError, KeyError, IndexError) as e:
        print(f'  no path {a[:2]} -> {b[:2]}: {e}')
        return None
    finally:
        time.sleep(1)  # the server allows one request a second
    return [list(a[:2])] + [[round(y, 5), round(x, 5)] for x, y in coords] + [list(b[:2])], max(1, round(best.get('duration', 0) / 60))


_world = None


def world():
    """Natural Earth 1:50m countries as lines: arcs shared by two countries are borders, the others coast."""
    global _world
    if _world is None:
        req = urllib.request.Request(WORLD, headers={'User-Agent': AGENT})
        with urllib.request.urlopen(req, timeout=120) as r:
            topo = json.load(r)
        (sx, sy), (tx, ty) = topo['transform']['scale'], topo['transform']['translate']
        arcs = []
        for arc in topo['arcs']:
            x = y = 0
            line = []
            for dx, dy in arc:
                x, y = x + dx, y + dy
                line.append([y * sy + ty, x * sx + tx])
            arcs.append(line)
        uses = [set() for _ in arcs]

        def walk(o, gid):
            for v in o:
                if isinstance(v, list):
                    walk(v, gid)
                else:
                    uses[v if v >= 0 else ~v].add(gid)
        for gid, g in enumerate(topo['objects']['countries']['geometries']):
            walk(g.get('arcs', []), gid)
        _world = {'borders': [a for a, u in zip(arcs, uses) if len(u) > 1],
                  'coast': [a for a, u in zip(arcs, uses) if len(u) == 1]}
    return _world


def world_lines(key, bbox):
    s, w, n, e = bbox
    tol = max(n - s, e - w) / 800
    out = []
    for line in world()[key]:
        for piece in _clip(line, _grow(bbox)):
            out.append(_pts([{'lat': p[0], 'lon': p[1]} for p in piece], tol))
    return [l for l in out if len(l) > 1]


def clusters(points, km_apart=3):
    """Stops grouped greedily: each joins the first group whose first stop is within km_apart."""
    groups = []
    for p in points:
        g = next((g for g in groups if km(g[0], p) < km_apart), None)
        g.append(p) if g else groups.append([p])
    return groups


def make_day(trip, day, overpass_ok=True):
    """One day's map. Returns (data, overpass_ok): Overpass is skipped for the rest of the run once it fails."""
    line, others = stops(trip, day, 'main')
    if not line + others:
        return None, overpass_ok
    # the backup plan's legs too, so the page has paths whichever plan the traveller picks
    has_backup = any(i.get('day') == day and i.get('plan') == 'backup' for i in _docs(trip['items']).values())
    lines = [line] + ([stops(trip, day, 'backup')[0]] if has_backup else [])
    pairs = list(dict.fromkeys((a, b) for ln in lines for a, b in zip(ln, ln[1:])))  # a leg both plans share is routed once
    legs = [[*a[:2], *b[:2], *r] for a, b in pairs if (r := route(a, b))]  # [..., path, minutes]
    line = [p for ln in lines for p in ln]  # the detail patches cover both plans' stops
    pts = [p[:2] for p in line + others] + [q for leg in legs for q in leg[4]]  # the map covers the paths too
    bbox = bbox_for(pts, pad=0.35)  # room to pan: the page's first view already pads the pins
    data = None
    try:  # OpenFreeMap tiles decoded here: reliable, already simplified per zoom
        data, z = ofm.layers(bbox)
        data.update(v=1, bbox=list(bbox), coast=[], attr='© OpenMapTiles © OpenStreetMap contributors')
    except (OSError, ValueError) as e:
        print(f'  OpenFreeMap failed ({e})')
        z = 14
    if data is None and overpass_ok:
        try:
            data = convert(fetch(query(bbox)), bbox)
        except (urllib.error.HTTPError, OSError, ValueError) as e:
            print(f'  Overpass failed ({e}): borders and paths only from now on')
            overpass_ok = False
    if data is None:
        data = convert({'elements': []}, bbox)
    # a big day zoomed out has main roads only: add street-level patches around each group of stops,
    # which the page shows once the reader zooms in
    data['detail'] = []
    if z < 13:
        for group in clusters([p[:2] for p in line]):
            box = bbox_for(group, pad=0.3, min_km=2.5)
            try:
                d, dz = ofm.layers(box, max_tiles=9)
                data['detail'].append({'bbox': list(box), **{k: d[k] for k in ('water', 'parks', 'minor', 'major', 'rail', 'places')}})
            except (OSError, ValueError) as e:
                print(f'  no detail for {box}: {e}')
    try:
        data['borders'] = world_lines('borders', bbox)
        if not data['coast'] and not data['water']:  # tiles' water already holds the sea; else Natural Earth's coast
            data['coast'] = world_lines('coast', bbox)
    except (OSError, ValueError) as e:
        print(f'  no Natural Earth borders ({e})')
        data.setdefault('borders', [])
    data['legs'] = legs
    return data, overpass_ok


def main(trip_path, out_dir):
    trip = json.loads(pathlib.Path(trip_path).read_text())
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    ok = True
    for day in sorted(_docs(trip['days'])):
        path = out / f'{day}.json'
        if path.exists():  # done in an earlier run; delete the file to draw it again
            continue
        data, ok = make_day(trip, day, ok)
        if data is None:
            continue
        path.write_text(json.dumps(data, separators=(',', ':'), ensure_ascii=False))
        print(f'{day}: {path.stat().st_size // 1024} KB, {len(data["legs"])} paths' + ('' if data['major'] or data['places'] else ', no OpenStreetMap layer'))
        time.sleep(2)  # one query at a time, gently


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
