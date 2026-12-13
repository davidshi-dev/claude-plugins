import importlib.util
import math
import pathlib
import unittest

SCRIPT = pathlib.Path(__file__).parent.parent / 'skills/trip-planner/scripts/basemap.py'
spec = importlib.util.spec_from_file_location('basemap', SCRIPT)
basemap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(basemap)


def g(*pts):
    return [{'lat': a, 'lon': b} for a, b in pts]


class BboxTest(unittest.TestCase):
    def test_one_point_gets_at_least_2_km_each_way(self):
        s, w, n, e = basemap.bbox_for([[55.95, -3.19]])
        self.assertTrue(s < 55.95 < n and w < -3.19 < e)
        self.assertGreaterEqual((n - s) * 111, 2)
        self.assertGreaterEqual((e - w) * 111 * math.cos(math.radians(55.95)), 2)

    def test_points_are_padded_by_15_percent(self):
        s, w, n, e = basemap.bbox_for([[57.0, -4.0], [57.5, -1.0]])
        self.assertAlmostEqual(s, 57.0 - 0.075)
        self.assertAlmostEqual(n, 57.5 + 0.075)
        self.assertAlmostEqual(w, -4.0 - 0.45)
        self.assertAlmostEqual(e, -1.0 + 0.45)

    def test_a_tall_area_is_widened_to_fill_a_wide_screen(self):
        s, w, n, e = basemap.bbox_for([[55.90, -3.20], [55.96, -3.19]])
        k = math.cos(math.radians((s + n) / 2))
        self.assertGreaterEqual((e - w) * k, 2 * (n - s) * 0.999)
        self.assertAlmostEqual((w + e) / 2, -3.195)

    def test_small_areas_ask_for_minor_roads_and_large_areas_do_not(self):
        self.assertIn('residential', basemap.query((55.94, -3.21, 55.96, -3.17)))
        self.assertNotIn('residential', basemap.query((56.5, -4.5, 57.6, -3.0)))


class ConvertTest(unittest.TestCase):
    def test_features_are_sorted_rounded_and_stitched(self):
        osm = {'elements': [
            {'type': 'way', 'tags': {'highway': 'primary'}, 'geometry': g((55.950011, -3.190011), (55.950012, -3.190012), (55.96, -3.2))},
            {'type': 'way', 'tags': {'highway': 'residential'}, 'geometry': g((55.95, -3.19), (55.951, -3.191))},
            {'type': 'way', 'tags': {'natural': 'water'}, 'geometry': g((55.0, -3.0), (55.0, -3.1), (55.1, -3.1), (55.0, -3.0))},
            {'type': 'relation', 'tags': {'natural': 'water', 'name': 'Loch Test'}, 'members': [
                {'type': 'way', 'role': 'outer', 'geometry': g((56.0, -4.0), (56.0, -4.1), (56.1, -4.1))},
                {'type': 'way', 'role': 'outer', 'geometry': g((56.0, -4.0), (56.1, -4.0), (56.1, -4.1))},
                {'type': 'way', 'role': 'inner', 'geometry': g((56.05, -4.05), (56.06, -4.05), (56.05, -4.05))},
            ]},
            {'type': 'way', 'tags': {'natural': 'coastline'}, 'geometry': g((55.98, -3.3), (55.99, -3.1))},
            {'type': 'way', 'tags': {'railway': 'rail'}, 'geometry': g((55.95, -3.3), (55.95, -3.1))},
            {'type': 'way', 'tags': {'leisure': 'park'}, 'geometry': g((55.94, -3.2), (55.94, -3.19), (55.945, -3.19), (55.94, -3.2))},
            {'type': 'node', 'tags': {'place': 'town', 'name': 'Testtown'}, 'lat': 55.97, 'lon': -3.18},
            {'type': 'node', 'tags': {'place': 'hamlet'}, 'lat': 55.97, 'lon': -3.18},
        ]}
        out = basemap.convert(osm, (55.0, -4.2, 56.2, -3.0))
        self.assertEqual(out['v'], 1)
        self.assertEqual(out['major'], [[[55.95, -3.19], [55.96, -3.2]]])
        self.assertEqual(out['minor'], [[[55.95, -3.19], [55.951, -3.191]]])
        self.assertEqual(len(out['water']), 2)
        loch = out['water'][1]
        self.assertEqual(loch[0], loch[-1])
        self.assertEqual(len(loch), 5)
        self.assertEqual(len(out['coast']), 1)
        self.assertEqual(len(out['rail']), 1)
        self.assertEqual(len(out['parks']), 1)
        self.assertEqual(out['places'], [['Testtown', 55.97, -3.18, 2]])
        self.assertEqual(out['bbox'], [55.0, -4.2, 56.2, -3.0])

    def test_lines_far_outside_the_area_are_cut_off(self):
        osm = {'elements': [{'type': 'way', 'tags': {'highway': 'trunk'}, 'geometry': g((50.0, -3.0), (55.5, -3.5), (55.6, -3.5), (60.0, -3.0))}]}
        out = basemap.convert(osm, (55.0, -4.0, 56.0, -3.0))
        self.assertEqual(out['major'], [[[55.5, -3.5], [55.6, -3.5]]])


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


if __name__ == '__main__':
    unittest.main()
