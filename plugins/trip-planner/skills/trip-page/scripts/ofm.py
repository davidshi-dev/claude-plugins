"""OpenFreeMap vector tiles, decoded at build time into basemap.py's simple layers (no tiles at view time).

OpenFreeMap's terms allow offline download of up to 3000 tiles / 50 MB, at most 4 requests in parallel; we fetch
one at a time. Schema: OpenMapTiles (transportation, water, waterway, park, place). Stdlib only.
"""
import gzip
import json
import math
import time
import urllib.request

AGENT = 'trip-planner-skill/2.1 (Claude plugin)'
TILEJSON = 'https://tiles.openfreemap.org/planet'
MAJOR = {'motorway', 'trunk', 'primary', 'secondary', 'tertiary'}
MINOR = {'minor'}  # not 'service': alleys and car parks double the file for little gain
PLACE_RANK = {'city': 1, 'town': 2, 'village': 3, 'suburb': 3, 'quarter': 4, 'neighbourhood': 4, 'hamlet': 4}
_url = None


# OpenFreeMap's terms allow an offline download of at most 3000 tiles and 50 MB: one run of this script is one download.
LIMIT_TILES, LIMIT_BYTES = 2500, 45_000_000
_tiles, _bytes = {}, 0


def _tile(url):
    """A tile, fetched once per run. Past the limit it raises OSError, and basemap.py falls back to Overpass."""
    global _bytes
    if url not in _tiles:
        if len(_tiles) >= LIMIT_TILES or _bytes >= LIMIT_BYTES:
            raise OSError('OpenFreeMap limit for one run reached')
        _tiles[url] = _get(url)
        _bytes += len(_tiles[url])
        time.sleep(0.1)
    return _tiles[url]


def _get(url):
    req = urllib.request.Request(url, headers={'User-Agent': AGENT})
    for attempt in range(3):  # the CDN drops the odd connection
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                b = r.read()
            break
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))
    return gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b


# ---- minimal protobuf reader: enough for the vector tile spec (varint, 64-bit, length-delimited, 32-bit)
def _fields(buf):
    i, n = 0, len(buf)
    while i < n:
        key, i = _varint(buf, i)
        f, wt = key >> 3, key & 7
        if wt == 0:
            v, i = _varint(buf, i)
        elif wt == 1:
            v, i = buf[i:i + 8], i + 8
        elif wt == 2:
            ln, i = _varint(buf, i)
            v, i = buf[i:i + ln], i + ln
        elif wt == 5:
            v, i = buf[i:i + 4], i + 4
        else:
            raise ValueError('wire type %d' % wt)
        yield f, wt, v


def _varint(buf, i):
    shift = res = 0
    while True:
        b = buf[i]
        i += 1
        res |= (b & 0x7f) << shift
        if b < 0x80:
            return res, i
        shift += 7


def _packed(buf):
    out, i = [], 0
    while i < len(buf):
        v, i = _varint(buf, i)
        out.append(v)
    return out


def _value(buf):
    import struct
    for f, wt, v in _fields(buf):
        if f == 1:
            return v.decode('utf-8', 'replace')
        if f == 2:
            return struct.unpack('<f', v)[0]
        if f == 3:
            return struct.unpack('<d', v)[0]
        if f in (4, 5):
            return v
        if f == 6:
            return (v >> 1) ^ -(v & 1)
        if f == 7:
            return bool(v)


def decode(buf, z, x, y, want):
    """{layer: [(tags, type, [ring/line of [lat, lng]])]} for the layer names in want."""
    out = {}
    n = 2 ** z
    for f, _, layer in _fields(buf):
        if f != 3:
            continue
        name, feats, keys, vals, extent = None, [], [], [], 4096
        for lf, _, lv in _fields(layer):
            if lf == 1:
                name = lv.decode()
            elif lf == 2:
                feats.append(lv)
            elif lf == 3:
                keys.append(lv.decode())
            elif lf == 4:
                vals.append(_value(lv))
            elif lf == 5:
                extent = lv
        if name not in want:
            continue

        def ll(px, py):
            gx, gy = (x + px / extent) / n, (y + py / extent) / n
            return [round(math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * gy)))), 5), round(gx * 360 - 180, 5)]

        for feat in feats:
            tags, gtype, geom = {}, 0, []
            for ff, _, fv in _fields(feat):
                if ff == 2:
                    t = _packed(fv)
                    tags = {keys[t[k]]: vals[t[k + 1]] for k in range(0, len(t), 2)}
                elif ff == 3:
                    gtype = fv
                elif ff == 4:
                    geom = _packed(fv)
            parts, cur, cx, cy, i = [], None, 0, 0, 0
            while i < len(geom):
                cmd, cnt = geom[i] & 7, geom[i] >> 3
                i += 1
                if cmd == 7:  # ClosePath
                    if cur:
                        cur.append(cur[0])
                    continue
                for _ in range(cnt):
                    dx, dy = geom[i], geom[i + 1]
                    i += 2
                    cx += (dx >> 1) ^ -(dx & 1)
                    cy += (dy >> 1) ^ -(dy & 1)
                    if cmd == 1:
                        cur = [ll(cx, cy)]
                        parts.append(cur)
                    else:
                        cur.append(ll(cx, cy))
            out.setdefault(name, []).append((tags, gtype, parts))
    return out


def tiles_for(bbox, z):
    s, w, n_, e = bbox
    n = 2 ** z
    tx = lambda lng: int((lng + 180) / 360 * n)
    ty = lambda lat: int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
    return [(x, y) for x in range(tx(w), tx(e) + 1) for y in range(ty(n_), ty(s) + 1)]


def zoom_for(bbox, max_tiles=12):
    """Highest zoom (<= 14) whose tiles over bbox number at most max_tiles."""
    for z in range(14, 3, -1):
        if len(tiles_for(bbox, z)) <= max_tiles:
            return z
    return 4


def _simplify(line, tol):
    out = [line[0]]
    for p in line[1:-1]:
        if abs(p[0] - out[-1][0]) >= tol or abs(p[1] - out[-1][1]) >= tol:
            out.append(p)
    out.append(line[-1])
    return out


def layers(bbox, z=None, max_tiles=12, minor=None):
    """basemap.py-shaped layers for bbox from OpenFreeMap tiles at zoom z (chosen from bbox when None)."""
    global _url
    if _url is None:
        _url = json.loads(_get(TILEJSON))['tiles'][0]
    z = z or zoom_for(bbox, max_tiles)
    minor = z >= 13 if minor is None else minor
    s, w, n, e = bbox
    tol = max(n - s, e - w) / 1500
    out = {'water': [], 'parks': [], 'rivers': [], 'minor': [], 'major': [], 'rail': [], 'places': []}
    seen = set()
    for x, y in tiles_for(bbox, z):
        layer = decode(_tile(_url.format(z=z, x=x, y=y)), z, x, y, {'transportation', 'water', 'waterway', 'park', 'place'})
        for tags, gtype, parts in layer.get('transportation', []):
            c = tags.get('class', '')
            key = 'major' if c in MAJOR and (z >= 10 or c in ('motorway', 'trunk', 'primary')) else 'minor' if c in MINOR and minor else 'rail' if c == 'rail' and tags.get('brunnel') != 'tunnel' else None
            if key:
                out[key] += [_simplify(p, tol) for p in parts if len(p) > 1]
        for tags, gtype, parts in layer.get('water', []):
            out['water'] += [_simplify(p, tol) for p in parts if len(p) > 3]
        for tags, gtype, parts in layer.get('waterway', []):
            if tags.get('class') in ('river', 'canal'):
                out['rivers'] += [_simplify(p, tol) for p in parts if len(p) > 1]
        for tags, gtype, parts in layer.get('park', []) if z >= 10 else []:  # national parks would cover a zoomed-out map
            out['parks'] += [_simplify(p, tol) for p in parts if len(p) > 3]
        for tags, gtype, parts in layer.get('place', []):
            name, rank = tags.get('name:en') or tags.get('name'), PLACE_RANK.get(tags.get('class'))
            if name and rank and parts and name not in seen and (rank <= 3 or z >= 13):
                seen.add(name)
                out['places'].append([name, *parts[0][0], rank])
    out['places'].sort(key=lambda p: p[3])
    return out, z
