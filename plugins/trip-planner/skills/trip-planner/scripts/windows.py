#!/usr/bin/env python3
"""List every trip window in a date range, with the annual leave each one uses.

  windows.py 2027-03-01 2027-04-30 7 8 9 --holidays 2027-03-26 2027-03-29 \
      --avoid 2027-03-27:2027-04-11 --limit 20

Days are trip days: the departure day and the return day both count.
"""
import argparse
from datetime import date, timedelta


def find(start, end, lengths, holidays=(), avoid=(), match=(), work_days=range(5), evening=False):
    """Return (leave, departure, return, days), least leave first, then the longer trip, then the earlier."""
    out = []
    for n in set(lengths):
        for i in range((end - start).days + 2 - n):
            first = start + timedelta(i)
            last = first + timedelta(n - 1)
            if any(first <= b and last >= a for a, b in avoid):
                continue
            if match and not any(a <= first and last <= b for a, b in match):
                continue
            days = [first + timedelta(k) for k in range(1 if evening else 0, n)]
            leave = sum(x.weekday() in work_days and x not in holidays for x in days)
            out.append((leave, first, last, n))
    return sorted(out, key=lambda w: (w[0], -w[3], w[1]))


def span(text):
    a, _, b = text.partition(':')
    a, b = date.fromisoformat(a), date.fromisoformat(b or a)
    if a > b:
        raise ValueError
    return a, b


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('start', type=date.fromisoformat)
    p.add_argument('end', type=date.fromisoformat)
    p.add_argument('days', type=int, nargs='+', help='trip lengths to try')
    p.add_argument('--holidays', type=date.fromisoformat, nargs='*', default=[], help='public holidays')
    p.add_argument('--avoid', type=span, nargs='*', default=[], metavar='FROM:TO')
    p.add_argument('--match', type=span, nargs='*', default=[], metavar='FROM:TO')
    p.add_argument('--work-days', type=int, nargs='+', default=range(5), choices=range(7), help='0 is Monday')
    p.add_argument('--evening-departure', action='store_true', help='leave after work: the departure day is free')
    p.add_argument('--limit', type=int, default=30)
    a = p.parse_args()
    if a.end < a.start or min(a.days) < 1:
        p.error('the end must not be before the start, and a trip is at least 1 day')
    found = find(a.start, a.end, a.days, a.holidays, a.avoid, a.match, a.work_days, a.evening_departure)
    if not found:
        p.exit(1, 'No window fits. Widen the range, shorten the trip or relax the holidays.\n')
    print('leave\tdepart\treturn\tdays')
    for leave, first, last, n in found[:a.limit]:
        print(f'{leave}\t{first:%a %Y-%m-%d}\t{last:%a %Y-%m-%d}\t{n}')


if __name__ == '__main__':
    main()
