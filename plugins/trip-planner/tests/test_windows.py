import importlib.util
import pathlib
import subprocess
import sys
import unittest
from datetime import date

SCRIPT = pathlib.Path(__file__).parent.parent / 'skills/trip-planner/scripts/windows.py'
spec = importlib.util.spec_from_file_location('windows', SCRIPT)
windows = importlib.util.module_from_spec(spec)
spec.loader.exec_module(windows)

EASTER = {date(2027, 3, 26), date(2027, 3, 29)}  # Good Friday, Easter Monday


def d(day, month=3):
    return date(2027, month, day)


class WindowsTest(unittest.TestCase):
    def find(self, start, end, days, **kw):
        return windows.find(start, end, days, **kw)

    def test_weekend_days_cost_no_leave(self):
        self.assertEqual(self.find(d(6), d(14), [9]), [(5, d(6), d(14), 9)])

    def test_public_holidays_cost_no_leave(self):
        self.assertEqual(self.find(d(26), d(4, 4), [10], holidays=EASTER), [(4, d(26), d(4, 4), 10)])

    def test_fewest_leave_days_first_then_the_longer_trip(self):
        got = self.find(d(5), d(8), [2, 3])
        self.assertEqual([(w[0], w[3]) for w in got], [(0, 2), (1, 3), (1, 3), (1, 2), (1, 2)])

    def test_both_ends_must_be_in_the_range(self):
        self.assertEqual(len(self.find(d(1), d(10), [7])), 4)
        self.assertEqual(self.find(d(1), d(3), [7]), [])

    def test_avoid_drops_a_window_that_touches_the_dates(self):
        got = self.find(d(1), d(14), [3], avoid=[(d(5), d(10))])
        self.assertEqual({w[1] for w in got}, {d(1), d(2), d(11), d(12)})

    def test_match_keeps_only_windows_inside_the_dates(self):
        got = self.find(d(1), d(14), [3], match=[(d(5), d(8))])
        self.assertEqual({w[1] for w in got}, {d(5), d(6)})

    def test_other_work_days(self):
        self.assertEqual(self.find(d(6), d(7), [2], work_days={5, 6})[0][0], 2)

    def test_evening_departure_saves_the_departure_day(self):
        self.assertEqual(self.find(d(5), d(7), [3], evening=True)[0][0], 0)


class CliTest(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)

    def test_prints_windows(self):
        r = self.run_cli('2027-03-26', '2027-04-04', '10', '--holidays', '2027-03-26', '2027-03-29')
        self.assertEqual(r.stdout.splitlines()[1], '4\tFri 2027-03-26\tSun 2027-04-04\t10')

    def test_bad_input_is_an_error(self):
        for args in (['2027-03-10', '2027-03-01', '3'], ['2027-03-01', '2027-03-10', '0'],
                     ['2027-03-01', '2027-03-10', '3', '--avoid', '2027-03-09:2027-03-02']):
            self.assertEqual(self.run_cli(*args).returncode, 2, args)

    def test_no_window_says_so(self):
        r = self.run_cli('2027-03-01', '2027-03-03', '7')
        self.assertEqual(r.returncode, 1)
        self.assertIn('No window', r.stderr)


if __name__ == '__main__':
    unittest.main()
