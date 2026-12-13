"""Background maps for the trip page, drawn from OpenStreetMap data.

Usage: python3 scripts/basemap.py points.json out_dir

points.json: {"YYYY-MM-DD": [[lat, lng], ...], ...} - for each day, last night's base, tonight's base and every
placed item. Writes out_dir/YYYY-MM-DD.json for each day. Publish those files as maps/YYYY-MM-DD.json
beside the page. The data is (c) OpenStreetMap contributors (ODbL); the page shows the credit.

Uses the Overpass API (one query per day, one at a time), not map tiles: the tile servers do not
allow downloading tiles in advance.
"""
import json
import math
import pathlib
import sys
import time
import urllib.parse
import urllib.request

OVERPASS = ('https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://overpass.kumi.systems/api/interpreter')
AGENT = 'trip-planner-skill/2.0 (Claude plugin)'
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
    minor = (f'way["highway"~"^({"|".join(MINOR)})$"]({b});\n  way["leisure"="park"]({b});\n  ') if small else ''
    return (f'[out:json][timeout:90];\n(\n  way["highway"~"^({"|".join(MAJOR)})(_link)?$"]({b});\n  {minor}'
            f'way["natural"="water"]({b});\n  relation["natural"="water"]({b});\n  way["waterway"="river"]({b});\n'
            f'  way["natural"="coastline"]({b});\n  way["railway"="rail"]({b});\n'
            f'  node["place"~"^(city|town|village|suburb|hamlet)$"]({b});\n);\nout geom;')


def fetch(q):
    data = urllib.parse.urlencode({'data': q}).encode()
    err = None
    for attempt in range(6):  # take the servers in turn; a busy or silent one gets another turn after a wait
        url = OVERPASS[attempt % len(OVERPASS)]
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
    near = (s - (n - s) / 2, w - (e - w) / 2, n + (n - s) / 2, e + (e - w) / 2)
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


def main(points_path, out_dir):
    days = json.loads(pathlib.Path(points_path).read_text())
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for day, pts in sorted(days.items()):
        if not pts:
            continue
        path = out / f'{day}.json'
        if path.exists():  # done in an earlier run; delete the file to draw it again
            continue
        bbox = bbox_for(pts)
        data = convert(fetch(query(bbox)), bbox)
        path.write_text(json.dumps(data, separators=(',', ':'), ensure_ascii=False))
        print(f'{day}: {path.stat().st_size // 1024} KB')
        time.sleep(2)  # one query at a time, gently


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
