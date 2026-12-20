import importlib.util
import math
import pathlib
import sys
import unittest
from unittest import mock

SCRIPT = pathlib.Path(__file__).parent.parent / 'skills/trip-planner/scripts/basemap.py'
spec = importlib.util.spec_from_file_location('basemap', SCRIPT)
basemap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(basemap)
sys.path.insert(0, str(SCRIPT.parent))


def g(*pts):
    return [{'lat': a, 'lon': b} for a, b in pts]


class BboxTest(unittest.TestCase):
    def test_one_point_gets_at_least_2_km_each_way(self):
        s, w, n, e = basemap.bbox_for([[38.95, -9.19]])
        self.assertTrue(s < 38.95 < n and w < -9.19 < e)
        self.assertGreaterEqual((n - s) * 111, 2)
        self.assertGreaterEqual((e - w) * 111 * math.cos(math.radians(38.95)), 2)

    def test_points_are_padded_by_15_percent(self):
        s, w, n, e = basemap.bbox_for([[40.0, -10.0], [40.5, -7.0]])
        self.assertAlmostEqual(s, 40.0 - 0.075)
        self.assertAlmostEqual(n, 40.5 + 0.075)
        self.assertAlmostEqual(w, -10.0 - 0.45)
        self.assertAlmostEqual(e, -7.0 + 0.45)

    def test_a_tall_area_is_widened_to_fill_a_wide_screen(self):
        s, w, n, e = basemap.bbox_for([[38.90, -9.20], [38.96, -9.19]])
        k = math.cos(math.radians((s + n) / 2))
        self.assertGreaterEqual((e - w) * k, 2 * (n - s) * 0.999)
        self.assertAlmostEqual((w + e) / 2, -9.195)

    def test_small_areas_ask_for_minor_roads_and_large_areas_do_not(self):
        self.assertIn('residential', basemap.query((38.94, -9.21, 38.96, -9.17)))
        self.assertNotIn('residential', basemap.query((39.5, -10.5, 40.6, -9.0)))


class ConvertTest(unittest.TestCase):
    def test_features_are_sorted_rounded_and_stitched(self):
        osm = {'elements': [
            {'type': 'way', 'tags': {'highway': 'primary'}, 'geometry': g((38.950011, -9.190011), (38.950012, -9.190012), (38.96, -9.2))},
            {'type': 'way', 'tags': {'highway': 'residential'}, 'geometry': g((38.95, -9.19), (38.951, -9.191))},
            {'type': 'way', 'tags': {'natural': 'water'}, 'geometry': g((38.0, -9.0), (38.0, -9.1), (38.1, -9.1), (38.0, -9.0))},
            {'type': 'relation', 'tags': {'natural': 'water', 'name': 'Lake Test'}, 'members': [
                {'type': 'way', 'role': 'outer', 'geometry': g((39.0, -10.0), (39.0, -10.1), (39.1, -10.1))},
                {'type': 'way', 'role': 'outer', 'geometry': g((39.0, -10.0), (39.1, -10.0), (39.1, -10.1))},
                {'type': 'way', 'role': 'inner', 'geometry': g((39.05, -10.05), (39.06, -10.05), (39.05, -10.05))},
            ]},
            {'type': 'way', 'tags': {'natural': 'coastline'}, 'geometry': g((38.98, -9.3), (38.99, -9.1))},
            {'type': 'way', 'tags': {'railway': 'rail'}, 'geometry': g((38.95, -9.3), (38.95, -9.1))},
            {'type': 'way', 'tags': {'leisure': 'park'}, 'geometry': g((38.94, -9.2), (38.94, -9.19), (38.945, -9.19), (38.94, -9.2))},
            {'type': 'node', 'tags': {'place': 'town', 'name': 'Testtown'}, 'lat': 38.97, 'lon': -9.18},
            {'type': 'node', 'tags': {'place': 'hamlet'}, 'lat': 38.97, 'lon': -9.18},
        ]}
        out = basemap.convert(osm, (38.0, -10.2, 39.2, -9.0))
        self.assertEqual(out['v'], 1)
        self.assertEqual(out['major'], [[[38.95, -9.19], [38.96, -9.2]]])
        self.assertEqual(out['minor'], [[[38.95, -9.19], [38.951, -9.191]]])
        self.assertEqual(len(out['water']), 2)
        lake = out['water'][1]
        self.assertEqual(lake[0], lake[-1])
        self.assertEqual(len(lake), 5)
        self.assertEqual(len(out['coast']), 1)
        self.assertEqual(len(out['rail']), 1)
        self.assertEqual(len(out['parks']), 1)
        self.assertEqual(out['places'], [['Testtown', 38.97, -9.18, 2]])
        self.assertEqual(out['bbox'], [38.0, -10.2, 39.2, -9.0])

    def test_lines_far_outside_the_area_are_cut_off(self):
        osm = {'elements': [{'type': 'way', 'tags': {'highway': 'trunk'}, 'geometry': g((33.0, -9.0), (38.5, -9.5), (38.6, -9.5), (43.0, -9.0))}]}
        out = basemap.convert(osm, (38.0, -10.0, 39.0, -9.0))
        self.assertEqual(out['major'], [[[38.5, -9.5], [38.6, -9.5]]])


class FetchTest(unittest.TestCase):
    def test_a_server_that_answers_with_an_error_page_is_skipped(self):
        import io
        from unittest import mock
        calls = []

        def fake(req, timeout):
            calls.append(req.full_url)
            body = b'<html>runtime error</html>' if len(calls) == 1 else b'{"elements": []}'
            return io.BytesIO(body)
        with mock.patch.object(basemap.urllib.request, 'urlopen', fake), mock.patch.object(basemap.time, 'sleep', lambda s: None):
            self.assertEqual(basemap.fetch('q'), {'elements': []})
        self.assertEqual(len(calls), 2)
        self.assertNotEqual(calls[0], calls[1])


class StopsTest(unittest.TestCase):
    trip = {'days': {
        '2030-06-01': {'baseLat': 1.0, 'baseLng': 1.0},
        '2030-06-02': {'baseLat': 2.0, 'baseLng': 2.0},
    }, 'items': {
        'a': {'day': '2030-06-02', 'order': 20, 'lat': 1.5, 'lng': 1.5, 'travelMode': 'car'},
        'b': {'day': '2030-06-02', 'order': 10, 'lat': 1.2, 'lng': 1.2, 'travelMode': 'walk'},
        'c': {'day': '2030-06-02', 'order': 30, 'lat': 1.5, 'lng': 1.5, 'travelMode': 'walk'},  # same place as a
        'x': {'day': '2030-06-02', 'order': 40, 'lat': 9.0, 'lng': 9.0, 'kind': 'extra'},
        's': {'day': '2030-06-02', 'order': 50, 'lat': 8.0, 'lng': 8.0, 'status': 'skipped'},
        'w': {'day': '2030-06-02', 'order': 60, 'lat': 7.0, 'lng': 7.0, 'plan': 'backup'},
    }}

    def test_stops_follow_the_pages_order(self):
        line, others = basemap.stops(self.trip, '2030-06-02')
        self.assertEqual(line, [(1.0, 1.0, None), (1.2, 1.2, 'walk'), (1.5, 1.5, 'car'), (2.0, 2.0, 'car')])  # back > 2 km: car
        self.assertEqual(len(others), 6)  # every placed item is on the map, extras and backups too

    def test_both_plans_of_a_day_get_their_legs(self):
        trip = {'days': {'2030-06-01': {'baseLat': 1.0, 'baseLng': 1.0}, '2030-06-02': {'baseLat': 1.0, 'baseLng': 1.0}},
                'items': {'m': {'day': '2030-06-02', 'order': 10, 'lat': 1.01, 'lng': 1.0, 'travelMode': 'walk'},
                          'b': {'day': '2030-06-02', 'order': 10, 'lat': 1.0, 'lng': 1.01, 'travelMode': 'walk', 'plan': 'backup'}}}
        asked = []
        fake = lambda a, b: asked.append((a, b)) or ([list(a[:2]), list(b[:2])], 5)
        with mock.patch.object(basemap, 'route', fake), mock.patch.object(basemap.ofm, 'layers', side_effect=OSError('offline')), \
                mock.patch.object(basemap, 'world_lines', side_effect=OSError('offline')):
            data, _ = basemap.make_day(trip, '2030-06-02', overpass_ok=False)
        # base -> m -> base, then base -> b -> base: four legs, the backup's walk home included
        self.assertEqual([l[:4] for l in data['legs']], [[1.0, 1.0, 1.01, 1.0], [1.01, 1.0, 1.0, 1.0], [1.0, 1.0, 1.0, 1.01], [1.0, 1.01, 1.0, 1.0]])
        self.assertEqual(len(asked), 4)
        s, w, n, e = data['bbox']
        self.assertTrue(s < 1.0 < 1.01 < n and w < 1.0 < 1.01 < e)

    def test_a_leg_both_plans_share_is_routed_once(self):
        trip = {'days': {'2030-06-01': {'baseLat': 1.0, 'baseLng': 1.0}, '2030-06-02': {}},
                'items': {'m': {'day': '2030-06-02', 'order': 10, 'lat': 1.01, 'lng': 1.0, 'travelMode': 'walk'},
                          'b': {'day': '2030-06-02', 'order': 10, 'lat': 1.01, 'lng': 1.0, 'travelMode': 'walk', 'plan': 'backup'}}}
        with mock.patch.object(basemap, 'route', lambda a, b: ([list(a[:2]), list(b[:2])], 5)), mock.patch.object(basemap.ofm, 'layers', side_effect=OSError('offline')), \
                mock.patch.object(basemap, 'world_lines', side_effect=OSError('offline')):
            data, _ = basemap.make_day(trip, '2030-06-02', overpass_ok=False)
        self.assertEqual(len(data['legs']), 1)

    def test_a_taxi_is_routed_by_road_and_a_train_is_not(self):
        self.assertEqual(basemap.mode_of({'category': 'Travel', 'title': 'Taxi to the station'}), 'car')
        self.assertIsNone(basemap.mode_of({'category': 'Travel', 'title': 'Train to Porto'}))
        self.assertEqual(basemap.mode_of({'category': 'Travel', 'title': 'Collect bags, walk to the station'}), 'walk')
        self.assertIsNone(basemap.mode_of({'category': 'Travel', 'title': 'Flight home, car park at the airport'}))
        self.assertIsNone(basemap.mode_of({'category': 'Travel', 'title': 'Car drop off'}))  # a task, not a journey
        self.assertIsNone(basemap.mode_of({'category': 'Activity', 'title': 'Vintage car museum'}))
        self.assertEqual(basemap.mode_of({'travelMode': 'walk', 'title': 'Taxi rank'}), 'walk')

    def test_a_flight_and_a_transit_leg_get_no_path(self):
        from unittest import mock
        with mock.patch.object(basemap.urllib.request, 'urlopen', side_effect=AssertionError('no request')):
            self.assertIsNone(basemap.route((38.95, -9.36, None), (40.95, -9.36, 'walk')))  # 222 km: too far to walk, so no path
            self.assertIsNone(basemap.route((38.95, -9.36, None), (38.96, -9.2, 'transit')))

    def test_a_walk_gets_a_path_that_starts_and_ends_on_the_pins(self):
        import io
        from unittest import mock
        body = b'{"routes":[{"duration":330,"geometry":{"coordinates":[[-9.19,38.95],[-9.18,38.951]]}}]}'
        with mock.patch.object(basemap.urllib.request, 'urlopen', lambda req, timeout: io.BytesIO(body)), mock.patch.object(basemap.time, 'sleep', lambda s: None):
            path, minutes = basemap.route((38.9501, -9.1901, None), (38.9512, -9.1799, 'walk'))
        self.assertEqual(minutes, 6)
        self.assertEqual(path[0], [38.9501, -9.1901])
        self.assertEqual(path[-1], [38.9512, -9.1799])
        self.assertEqual(path[1:-1], [[38.95, -9.19], [38.951, -9.18]])


def _varint(v):
    out = bytearray()
    while v >= 0x80:
        out.append((v & 0x7F) | 0x80)
        v >>= 7
    out.append(v)
    return bytes(out)


def _field(n, payload):
    return _varint(n << 3 | 2) + _varint(len(payload)) + payload


class DecodeTest(unittest.TestCase):
    def test_a_vector_tile_line_is_decoded_to_lat_lng(self):
        import ofm
        zz = lambda v: (v << 1) ^ (v >> 31)
        geom = b''.join(_varint(v) for v in (1 << 3 | 1, zz(0), zz(4096), 1 << 3 | 2, zz(4096), zz(-4096)))  # (0,4096) to (4096,0)
        tags = _varint(0) + _varint(0)
        feat = _field(2, tags) + _varint(3 << 3 | 0) + _varint(2) + _field(4, geom)
        layer = _field(1, b'transportation') + _field(2, feat) + _field(3, b'class') + _field(4, _field(1, b'primary')) + _varint(5 << 3 | 0) + _varint(4096)
        out = ofm.decode(_field(3, layer), 1, 0, 0, {'transportation'})
        (tags, gtype, parts), = out['transportation']
        self.assertEqual(tags, {'class': 'primary'})
        self.assertEqual(gtype, 2)
        (a, b), = parts
        self.assertEqual(a, [0.0, -180.0])
        self.assertAlmostEqual(b[0], 85.05113, places=4)
        self.assertEqual(b[1], 0.0)


class WorldTest(unittest.TestCase):
    def test_shared_arcs_are_borders_and_the_rest_coast(self):
        topo = {'transform': {'scale': [1, 1], 'translate': [0, 0]},
                'arcs': [[[0, 0], [0, 1]], [[0, 1], [1, 0]], [[1, 1], [1, 0]]],
                'objects': {'countries': {'geometries': [{'arcs': [[0, 1]]}, {'arcs': [[~0, 2]]}]}}}
        import io, json
        from unittest import mock
        basemap._world = None
        with mock.patch.object(basemap.urllib.request, 'urlopen', lambda req, timeout: io.BytesIO(json.dumps(topo).encode())):
            w = basemap.world()
        basemap._world = None
        self.assertEqual(w['borders'], [[[0, 0], [1, 0]]])
        self.assertEqual(len(w['coast']), 2)


if __name__ == '__main__':
    unittest.main()


class TileBudgetTest(unittest.TestCase):
    def test_a_tile_is_fetched_once_and_the_run_stops_at_the_limit(self):
        ofm = sys.modules['ofm']
        calls = []
        with mock.patch.object(ofm, '_get', lambda u: calls.append(u) or b'x' * 10), mock.patch.object(ofm, '_tiles', {}), \
                mock.patch.object(ofm, '_bytes', 0), mock.patch.object(ofm, 'LIMIT_BYTES', 25), mock.patch.object(ofm.time, 'sleep'):
            ofm._tile('a'); ofm._tile('a'); ofm._tile('b'); ofm._tile('c')
            self.assertEqual(calls, ['a', 'b', 'c'])
            with self.assertRaises(OSError):
                ofm._tile('d')
