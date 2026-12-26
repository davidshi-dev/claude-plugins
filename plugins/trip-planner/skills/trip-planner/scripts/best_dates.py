#!/usr/bin/env python3
"""Find the best dates for a trip with fixed rules, so the same prices always give the same answer.

  best_dates.py scout search.json trips.json   price every window roughly, keep the finalists
  best_dates.py rank trips.json                choose from the exact prices filled in for the finalists

references/open-dates.md gives the fields of both files.
"""
import argparse
import functools
import json
import math
import os
import re
import sys
import threading
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from statistics import median

import windows

KIWI, TRIVAGO = 'https://mcp.kiwi.com', 'https://mcp.trivago.com/mcp'
TRIVAGO_PAGE = 25  # trivago never returns more places than this, and not the cheapest first
MAX_TRIPS = 60
GAP = 1  # seconds between calls to one server, so that it does not rate limit us
REQUIRED = ('origin', 'destinations', 'currency', 'country', 'adults', 'leave_value')
DEFAULTS = {
    'windows': [], 'from': None, 'to': None, 'days': [], 'holidays': [], 'avoid': [], 'match': [], 'work_days': [0, 1, 2, 3, 4], 'max_leave': None,
    'workers': None, 'children_ages': [], 'rooms': 1, 'min_rating': 8, 'min_reviews': 10, 'max_km': 2.5,
    'sites': ['booking.com', 'expedia', 'hotels.com', 'airbnb', 'vrbo', 'agoda', 'trip.com', 'hotel site', 'hotel website'],
    'comfort_value': 0, 'season_margin': 7, 'out_before': '12:00', 'after_work': None, 'home_after': '15:00', 'max_stops': 0,
}


def settings(search):
    unknown = set(search) - set(DEFAULTS) - set(REQUIRED)
    if unknown:
        raise ValueError(f'unknown fields: {", ".join(sorted(unknown))}')
    missing = [k for k in REQUIRED if search.get(k) is None]
    if missing:
        raise ValueError(f'missing fields: {", ".join(missing)}')
    s = {**DEFAULTS, **search}
    s['sites'] = [x.lower() for x in s['sites']]
    if s['workers'] is None:
        s['workers'] = s['adults']
    if s['comfort_value']:
        for d in s['destinations']:
            if d.get('area') not in (1, 2, 3, 4, 5):
                raise ValueError(f'{d["name"]}: give area, from 1 to 5, or leave out comfort_value')
    return s


# Sources

def post(url, body, session=None):
    headers = {'Accept': 'application/json, text/event-stream', 'Content-Type': 'application/json', 'User-Agent': 'trip-planner'}
    if session:
        headers['Mcp-Session-Id'] = session
    request = urllib.request.Request(url, json.dumps({'jsonrpc': '2.0', **body}).encode(), headers)
    for wait in (1, 3, None):
        try:
            with urllib.request.urlopen(request, timeout=60) as r:
                return r.headers, r.read().decode()
        except OSError:  # the servers drop a connection now and then
            if wait is None:
                raise
            time.sleep(wait)


@functools.cache
def session(url):
    got, _ = post(url, {'id': 1, 'method': 'initialize', 'params': {
        'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'trip-planner', 'version': '1'}}})
    found = got.get('Mcp-Session-Id')
    post(url, {'method': 'notifications/initialized'}, found)
    return found


_slots, _slots_lock = {}, threading.Lock()


def pace(url, now=time.monotonic, sleep=time.sleep):
    """Wait for this server's next free slot."""
    with _slots_lock:
        at = max(now(), _slots.get(url, 0))
        _slots[url] = at + GAP
    sleep(at - now() if at > now() else 0)


def call(url, tool, arguments):
    """Call one tool of a public MCP server and return its data. Kiwi refuses for a time after too many calls, so wait and try again."""
    for wait in (5, 15, None):
        got = call_once(url, tool, arguments)
        if not got.get('error'):
            return got
        if wait is None:
            raise RuntimeError(str(got['error'])[:200])
        time.sleep(wait)


def call_once(url, tool, arguments):
    pace(url)
    _, text = post(url, {'id': 2, 'method': 'tools/call', 'params': {'name': tool, 'arguments': arguments}}, session(url))
    lines = [x.removeprefix('data:').strip() for x in text.splitlines()]
    reply = next(m for m in (json.loads(x) for x in lines if x.startswith('{')) if m.get('id') == 2)
    if 'error' in reply or reply['result'].get('isError'):
        raise RuntimeError(str(reply.get('error') or reply['result'])[:200])
    result = reply['result']
    return result.get('structuredContent') or json.loads(result['content'][0]['text'])


def number(text):
    """The amount in a price. Each market writes 1234 in its own way: "£1,234", "1.234€", "1 234 kr"."""
    whole, decimals = re.search(r"(\d(?:[\d.,'’\s]*\d)?)", text)[0], ''
    if m := re.search(r'[.,]\d{1,2}$', whole):
        whole, decimals = whole[:m.start()], m[0][1:]
    return float(re.sub(r'\D', '', whole) + '.' + (decimals or '0'))


def km(lat, lon, lat2, lon2):
    a, b = math.radians(lat), math.radians(lat2)
    h = math.sin((b - a) / 2) ** 2 + math.cos(a) * math.cos(b) * math.sin(math.radians(lon2 - lon) / 2) ** 2
    return round(12742 * math.asin(math.sqrt(h)), 2)


def right_currency(s, got):
    if got != s['currency']:
        raise ValueError(f'prices are in {got}, not {s["currency"]}: use a currency that the source supports')


def rough_flight(s, trip, call=call):
    """Kiwi adds its own markup, so this price only selects the finalists."""
    if not trip['airport']:
        return trip['travel_cost']
    day = lambda iso: date.fromisoformat(iso).strftime('%d/%m/%Y')
    ages = s['children_ages']
    query = {'flyFrom': s['origin'], 'flyTo': trip['airport'], 'departureDate': day(trip['depart']), 'returnDate': day(trip['fly_home']),
             'adults': s['adults'] + sum(a >= 12 for a in ages), 'children': sum(2 <= a < 12 for a in ages), 'infants': sum(a < 2 for a in ages),
             'currency': s['currency'], 'max_sector_stopovers': s['max_stops'], 'allow_self_transfer': False, 'sort': 'price'}
    # Kiwi gives only the 15 cheapest, so it must filter the times itself.
    first, last, home = limits(s, trip)
    query.update({k: int(v[:2]) for k, v in (('dtime_from', first), ('dtime_to', last), ('ret_dtime_from', home)) if v})
    got = call(KIWI, 'search-flight', query)
    right_currency(s, got.get('currency'))
    prices = [i['price'] for i in got.get('itineraries') or [] if i.get('inbound') and fits(s, trip, {
        'out': i['outbound']['departureTime'], 'out_lands': i['outbound']['arrivalTime'],
        'home': i['inbound']['departureTime'], 'home_lands': i['inbound']['arrivalTime']})]
    return min(prices, default=None)


def find_stays(s, trip, call=call, cap=None):
    """The stays that fit, cheapest first, with no rating filter: that filter also hides places trivago has no rating for.

    A full page can hide cheaper places, so change the price limit until a page that is not full has 2 stays that fit.
    """
    seen, low, high = {}, 0, None  # low: the highest limit with a complete page. high: the lowest limit with a full page.
    for _ in range(8):
        query = {'latitude': trip['lat'], 'longitude': trip['lon'], 'arrival': trip['checkin'], 'departure': trip['fly_home'],
                 'adults': s['adults'], 'rooms': s['rooms'], 'country': s['country'], 'currency': s['currency'], 'language': 'EN_GB'}
        if s['children_ages']:
            query.update(children=len(s['children_ages']), children_ages='-'.join(map(str, s['children_ages'])))
        if cap:
            query['price_range'] = {'budgetType': 'PRICE_PER_STAY', 'maxPrice': cap}
        places = [p for p in call(TRIVAGO, 'trivago-accommodation-radius-search', query).get('accommodations') or [] if p.get('deals')]
        for p in places:
            away = km(trip['lat'], trip['lon'], p['latitude'], p['longitude'])
            # A stay counts only for its nearest destination, or it takes the area score of another place.
            if any(km(x['lat'], x['lon'], p['latitude'], p['longitude']) < away for x in s['destinations']):
                continue
            for d in p['deals']:
                right_currency(s, d['currency'])
                seen[p['accommodation_id'], d['advertiser']] = {
                    'site': d['advertiser'], 'name': p['accommodation_name'], 'price': number(d['price_per_stay']),
                    'rating': number(p['review_rating']) if p.get('review_rating') else None,
                    'reviews': int(number(p.get('review_count') or '0')), 'km': away}
        fit = sorted((x for x in seen.values() if allowed(s, x, unrated=True)), key=lambda x: (x['price'], x['name'], x['site']))
        if len(places) < TRIVAGO_PAGE:
            if cap is None or sum(x['price'] <= cap for x in fit) >= 2:
                break
            low = cap
            cap = (low + high) // 2 if high else None
        else:
            cheapest = [min(number(d['price_per_stay']) for d in p['deals']) for p in places]
            high = cap or int(max(cheapest))
            middle = int(median(cheapest))
            cap = middle if low < middle < high else (low + high) // 2
        if high and high - low <= high * .02:
            break
    return fit


# Rules

def limits(s, trip):
    """The earliest and latest time out, and the earliest time home. The time does not matter on the end of the trip with an overnight flight."""
    return (s['after_work'], None if s['after_work'] or trip['out_days'] else s['out_before'], None if trip['home_days'] else s['home_after'])


def fits(s, trip, f):
    """The flight leaves at a good time, lands on the check-in day, and is home on time."""
    first, last, home = limits(s, trip)
    out, back = f['out'][11:16], f['home'][11:16]
    return ((not first or out >= first) and (not last or out <= last) and (not home or back >= home)
            and f['out_lands'][:10] == trip['checkin'] and f['home_lands'][:10] <= trip['return'])


def allowed(s, stay, unrated=False):
    if not any(site in stay['site'].lower() for site in s['sites']):
        return False
    if stay['km'] is None or stay['km'] > s['max_km']:
        return False
    if stay['rating'] is None:
        return unrated
    return stay['rating'] >= s['min_rating'] and stay['reviews'] >= s['min_reviews']


def check_key(stay):
    return f'{stay["site"]}: {stay["name"]}'


def shift(day, days):
    return (date.fromisoformat(day) + timedelta(days)).isoformat()


def closed(s, trip, stay, checks):
    """What the traveller goes for closes too soon near this stay, even if the destination as a whole is open."""
    until = (checks.get(check_key(stay)) or {}).get('open_until')
    return until is not None and until < shift(trip['fly_home'], s['season_margin'])


def comfort(s, trip, stay, checks={}):
    """The price of what this trip lacks: 1 point for each step below 5 for the area and the stay, and for each 5 minutes of walk after the first 5.

    Until a stay is checked, its quality counts as 3 and its walk comes from the distance. Booking.com's own page measures
    from the centre and not from the lift or the beach, so those stays get 10 minutes.
    """
    if not s['comfort_value']:
        return 0
    known = checks.get(check_key(stay)) or {}
    walk = known['walk'] if known.get('walk') is not None else 10 if stay.get('from_centre') else stay['km'] * 16  # straight line, at walking speed, with bends
    points = (5 - trip['area']) + (5 - (known.get('quality') or 3)) + min(4, max(0, math.ceil((walk - 5) / 5)))
    nights = (date.fromisoformat(trip['fly_home']) - date.fromisoformat(trip['checkin'])).days
    return points * s['comfort_value'] * (s['adults'] + len(s['children_ages'])) * nights


def list_trips(s):
    span = lambda x: tuple(date.fromisoformat(d) for d in x)
    rules = {'holidays': {date.fromisoformat(d) for d in s['holidays']}, 'work_days': s['work_days'], 'evening': bool(s['after_work'])}
    if s['windows']:
        found = [windows.find(*span(w), [(span(w)[1] - span(w)[0]).days + 1], **rules)[0] for w in s['windows']]
    else:
        if not (s['from'] and s['to'] and s['days']):
            raise ValueError('missing fields: from, to and days, or windows')
        found = windows.find(*span((s['from'], s['to'])), s['days'], **rules,
                             avoid=[span(x) for x in s['avoid']], match=[span(x) for x in s['match']])
    out = []
    for d in s['destinations']:
        if not d.get('airport') and d.get('travel_cost') is None:
            raise ValueError(f'{d["name"]}: give airport, or travel_cost for a trip without a flight')
        # The start and the end of a season are not reliable (weather, partial opening), so stay away from both.
        opens, closes = d.get('open', ['', '9999'])
        if d.get('open'):
            opens, closes = shift(opens, s['season_margin']), shift(closes, -s['season_margin'])
        for leave, first, last, _ in found:
            checkin, fly_home = first + timedelta(d.get('out_days', 0)), last - timedelta(d.get('home_days', 0))
            if checkin < fly_home and opens <= checkin.isoformat() and fly_home.isoformat() <= closes and (s['max_leave'] is None or leave <= s['max_leave']):
                out.append({'place': d['name'], 'airport': d.get('airport'), 'travel_cost': d.get('travel_cost'), 'transfer_cost': d.get('transfer_cost', 0), 'area': d.get('area'), 'lat': d['lat'], 'lon': d['lon'],
                            'out_days': d.get('out_days', 0), 'home_days': d.get('home_days', 0), 'leave': leave, 'depart': first.isoformat(),
                            'checkin': checkin.isoformat(), 'fly_home': fly_home.isoformat(), 'return': last.isoformat()})
    return out


def cost(s, total, leave):
    """The price once each leave day has its value."""
    return total + leave * s['workers'] * s['leave_value']


def finalists(s, trips):
    """The 2 cheapest, the 3 cheapest once leave and comfort have their value, the cheapest with the fewest leave days, and the best for each place."""
    priced = sorted((t for t in trips if t['rough_total'] is not None), key=lambda t: (t['rough_total'], t['leave'], t['depart'], t['place']))
    fewest = [t for t in priced if t['leave'] == min(x['leave'] for x in priced)]
    by_value = sorted(priced, key=lambda t: cost(s, t.get('rough_worth', t['rough_total']), t['leave']))
    keep = priced[:2] + by_value[:3] + fewest[:1] + list({t['place']: t for t in reversed(by_value)}.values())
    return [t for t in priced if any(t is k for k in keep)]


def scout(search, call=call):
    s = settings(search)
    trips = list_trips(s)
    if not trips:
        raise ValueError('no window fits: widen the range, shorten the trip, relax the holidays or move away from the ends of the season')
    if len(trips) > MAX_TRIPS:
        raise ValueError(f'{len(trips)} trips to price, the limit is {MAX_TRIPS}: ask the traveller to choose fewer places, months, weekdays or lengths, or a max_leave')

    caps, answers = {}, {}

    def ask(url, tool, query):
        # Places near the same airport share the flights, and two airports for one place share the stays.
        key = url + json.dumps(query, sort_keys=True)
        if key not in answers:
            answers[key] = call(url, tool, query)
        return answers[key]

    def price(t):
        try:
            t['rough_flight'] = rough_flight(s, t, ask)
            ok = find_stays(s, t, ask, caps.get(t['place'])) if t['rough_flight'] is not None else []
        except Exception as e:
            t.update(rough_total=None, why=f'source failed: {e}')
            return
        worth = lambda x: x['price'] + comfort(s, t, x)
        best = sorted(ok, key=worth)[:8]
        t['stays'] = [x for x in ok if x in best or x in ok[:2]]
        # The limit for the other dates must not hide a better stay that costs more.
        t['cap'] = int(max(ok[:5][-1]['price'], best[0]['price'])) + 1 if ok else None
        t['rough_total'] = t['rough_flight'] + t['transfer_cost'] + ok[0]['price'] if ok else None
        t['rough_worth'] = t['rough_total'] - ok[0]['price'] + worth(best[0]) if ok else None
        if not ok:
            t['why'] = 'no flight fits the times' if t['rough_flight'] is None else 'no stay fits'

    with ThreadPoolExecutor(6) as pool:
        # The first trip to each place gives a price limit for the others, which saves slow lookups.
        first = list({t['place']: t for t in reversed(trips)}.values())
        list(pool.map(price, first))
        caps.update({t['place']: t['cap'] for t in first if t.get('cap')})
        list(pool.map(price, [t for t in trips if not any(t is f for f in first)]))
    if all(t.get('why', '').startswith('source failed') for t in trips):
        raise RuntimeError(f'no source answered ({trips[0]["why"]})')
    keep = finalists(s, trips)
    for t in keep:
        t.update(flights=None, next_from=None, booking=None)
    out = [{k: t[k] for k in ('place', 'depart', 'return', 'leave', 'rough_total')} | {'why': t.get('why', 'not a finalist')}
           for t in trips if not any(t is k for k in keep)]
    return {'search': search, 'finalists': keep, 'checks': {}, 'left_out': out}


def booking_url(s, t):
    return 'https://www.booking.com/searchresults.en-gb.html?' + urllib.parse.urlencode([
        ('ss', t['place']), ('checkin', t['checkin']), ('checkout', t['fly_home']), ('group_adults', s['adults']), ('no_rooms', s['rooms']),
        ('group_children', len(s['children_ages'])), *(('age', a) for a in s['children_ages']), ('selected_currency', s['currency']), ('order', 'price'),
        # Without this filter, the cheap rooms with no rating can fill the first page. Booking.com has steps of 10.
        ('nflt', f'review_score={int(s["min_rating"]) * 10}')])


def problems(s, t):
    """What is still missing before this trip can be compared."""
    if t.get('flights') is None:
        return ['flights: not filled in']
    if t.get('booking') is None:
        return ['booking: not filled in ([] if the page has no match)']
    bad = []
    for f in t['flights']:
        empty = [k for k in ('price', 'out', 'out_lands', 'home', 'home_lands') if not f.get(k)]
        if empty:
            bad.append(f'flights: {", ".join(empty)} not filled in')
        elif f.get('scope') != 'round_trip_total':
            bad.append(f'flights: {f["price"]} is "{f.get("scope")}", not a price for both journeys together')
        elif (f['out'][:10], f['home'][:10]) != (t['depart'], t['fly_home']):
            bad.append(f'flights: {f["price"]} is not for {t["depart"]} and {t["fly_home"]}')
    if not bad and t.get('next_from') is not None and not any(fits(s, t, f) for f in t['flights']):
        bad.append(f'flights: no flight fits the times yet, and an outbound from {t["next_from"]} is not looked up')
    return bad


def options(s, t, checks):
    """The cheapest usable flight, and the open stays that fit, best value first."""
    flights = sorted((f for f in t['flights'] if fits(s, t, f)), key=lambda f: (f['price'], f['out']))
    # Booking.com's own page replaces what trivago says about Booking.com: the ratings differ.
    stays = [x for x in t.get('stays', []) if 'booking.com' not in x['site'].lower()] + [{'site': 'Booking.com', 'from_centre': True, **x} for x in t['booking']]
    stays = sorted((x for x in stays if allowed(s, x) and not closed(s, t, x, checks)), key=lambda x: (x['price'] + comfort(s, t, x, checks), x['price'], x['name']))
    return (flights[0] if flights else None), stays


def unchecked(s, trip, stays, checks):
    """The stays to check before this trip can be compared: the best one, and enough others to have 4 checked."""
    todo = [x for x in stays if check_key(x) not in checks]
    if not s['comfort_value'] or not todo:
        return []
    need = max(4 - (len(stays) - len(todo)), 0)
    return todo[:need] or [x for x in stays[:1] if x in todo]


def with_stay(s, row, stay, checks):
    """The row with this stay. `worth` is the total plus the price of the comfort that is missing."""
    total = row['flight']['price'] + row['transfer'] + stay['price']
    return {**row, 'stay': stay, 'total': total, 'worth': total + comfort(s, row, stay, checks)}


def choose(s, rows):
    """The lowest price once leave days and comfort have their value. On a tie, the cheaper trip."""
    return min(rows, key=lambda r: (cost(s, r['worth'], r['leave']), r['total'], r['depart'], r['place']))


def break_evens(s, rows):
    """Each trip that can win as a leave day gets more valuable, with the value it starts to win at."""
    now = min(rows, key=lambda r: (r['worth'], r['leave'], r['depart'], r['place']))
    steps = [(0, now)]
    while less := [r for r in rows if r['leave'] < now['leave']]:
        value = lambda r: (r['worth'] - now['worth']) / ((now['leave'] - r['leave']) * s['workers'])
        step = min(less, key=lambda r: (value(r), r['leave'], r['depart'], r['place']))
        steps.append((value(step), step))
        now = step
    return steps


def rank(data):
    s = settings(data['search'])
    missing = [f'{t["place"]} {t["depart"]}: {p}' for t in data['finalists'] for p in problems(s, t)]
    if missing:
        raise ValueError('not ready to compare:\n  ' + '\n  '.join(missing))
    checks = data.get('checks', {})
    seasonal = {d['name'] for d in s['destinations'] if d.get('open')}
    rows, plain, dropped = [], [], []
    for t in data['finalists']:
        flight, stays = options(s, t, checks)
        if not flight or not stays:
            why = 'no flight fits the times' if not flight else 'no stay fits'
            if flight and options(s, t, {})[1]:
                why = f'the season at every stay that fits ends less than {s["season_margin"]} days after these dates'
            dropped.append(f'{t["place"]} {t["depart"]}: {why}')
            continue
        missing += [f'checks: "{check_key(x)}" ({t["place"]}) is not filled in' for x in unchecked(s, t, stays, checks)]
        if t['place'] in seasonal:
            # The stays that the answer can name: the best, the backup and the cheapest.
            named = stays[:2] + [min(stays, key=lambda x: (x['price'], x['name']))]
            missing += [f'checks: "{check_key(x)}" ({t["place"]}): open_until is not filled in' for x in named
                        if 'open_until' not in (checks.get(check_key(x)) or {})]
        row = {**{k: t[k] for k in ('place', 'depart', 'checkin', 'fly_home', 'return', 'leave')}, 'flight': flight, 'area': t.get('area'),
               'unrated': [x for x in t.get('stays', []) if x['rating'] is None and x['price'] < stays[0]['price']
                           and 'booking.com' not in x['site'].lower()],
               'backup': stays[1] if len(stays) > 1 else None, 'next_from': t.get('next_from'), 'transfer': t.get('transfer_cost', 0)}
        rows.append(with_stay(s, row, stays[0], checks))
        plain.append(with_stay(s, row, min(stays, key=lambda x: (x['price'], x['name'])), checks))
    if missing:
        raise ValueError('not ready to compare:\n  ' + '\n  '.join(dict.fromkeys(missing)))
    if not rows:
        raise ValueError('no finalist has a flight and a stay that fit:\n  ' + '\n  '.join(dropped))
    by_price = lambda r: (r['total'], r['leave'], r['depart'], r['place'])
    rows.sort(key=by_price)
    best, cheapest = choose(s, rows), min(plain, key=by_price)
    fewest = min(rows, key=lambda r: (r['leave'], r['worth']))
    for r in rows:
        # A lookup costs credits, so ask for it only if the saving is more than 10% and could change a winner.
        if r['next_from'] is not None and r['next_from'] < r['flight']['price'] * .9:
            less = r['flight']['price'] - r['next_from']
            low = next(p['total'] for p in plain if (p['place'], p['depart'], p['flight']) == (r['place'], r['depart'], r['flight'])) - less
            if (low < cheapest['total'] or cost(s, r['worth'] - less, r['leave']) < cost(s, best['worth'], best['leave'])
                    or r['leave'] == fewest['leave'] and r['worth'] - less < fewest['worth']):
                missing.append(f'{r["place"]} {r["depart"]}: flights: an outbound from {r["next_from"]} is not looked up, and it can change the result')
    if missing:
        raise ValueError('not ready to compare:\n  ' + '\n  '.join(missing))
    saved = (cheapest['leave'] - best['leave']) * s['workers']
    without = None
    if best['backup']:
        # If the room goes, it also goes for the other trips that share a night with this one.
        gone = lambda r: (all(r['stay'][k] == best['stay'][k] for k in ('site', 'name'))
                          and r['checkin'] < best['fly_home'] and best['checkin'] < r['fly_home'])
        without = choose(s, [with_stay(s, r, r['backup'], checks) if gone(r) else r for r in rows if r['backup'] or not gone(r)])
    return {'rows': rows, 'dropped': dropped, 'best': best, 'cheapest': cheapest,
            'fewest_leave': fewest, 'break_evens': break_evens(s, rows),
            'saved': saved, 'per_day': (best['total'] - cheapest['total']) / saved if saved else None, 'without': without}


def report(data, r):
    s = settings(data['search'])
    money = lambda x: f'{x:,.0f}'
    name = lambda t: f'{t["place"]} {t["depart"]} to {t["return"]}'
    party = f'{s["adults"]} adults' + (f' and {len(s["children_ages"])} children' if s['children_ages'] else '')
    times = f'leave after {s["after_work"]}' if s['after_work'] else f'leave by {s["out_before"]}'
    lines = [f'Prices in {s["currency"]} for {party}. Rules: rating {s["min_rating"]}+ from {s["min_reviews"]}+ reviews, '
             f'{s["max_km"]} km or less, {times}, fly home after {s["home_after"]} (not for overnight flights), a leave day is worth {s["leave_value"]}, '
             f'a comfort point is worth {s["comfort_value"]} for each person and night.', '',
             '| Trip | Leave each | Travel | Transfer | Stay | Total | Total with missing comfort |', '|---|---|---|---|---|---|---|']
    for t in r['rows']:
        lines.append(f'| {name(t)} | {t["leave"]} | {money(t["flight"]["price"])} | {money(t["transfer"])} | {money(t["stay"]["price"])} | {money(t["total"])} | {money(t["worth"])} |')
    b = r['best']
    lines += ['', f'CHEAPEST: {name(r["cheapest"])}, {money(r["cheapest"]["total"])}, {r["cheapest"]["leave"]} leave days each',
              f'FEWEST LEAVE DAYS: {name(r["fewest_leave"])}, {money(r["fewest_leave"]["total"])}, {r["fewest_leave"]["leave"]} leave days each',
              f'RECOMMENDED: {name(b)}, {money(b["total"])}, {b["leave"]} leave days each']
    if s['comfort_value']:
        checks = data.get('checks', {})
        facts = lambda t: f'area {t["area"]} of 5, ' + json.dumps(checks.get(check_key(t['stay'])), ensure_ascii=False)
        lines += [f'  Comfort: {facts(b)}', f'  Comfort of the cheapest: {facts(r["cheapest"])}, {r["cheapest"]["stay"]["name"]}',
                  'IF A COMFORT POINT IS WORTH MORE OR LESS:']
        for value in (0, s['comfort_value'] / 2, s['comfort_value'] * 2):
            other = {**s, 'comfort_value': value}
            picks = []
            for t in data['finalists']:
                flight, stays = options(other, t, checks)
                if flight and stays:
                    picks.append(with_stay(other, {**t, 'flight': flight, 'transfer': t.get('transfer_cost', 0)}, stays[0], checks))
            x = choose(other, picks)
            lines.append(f'  {value:g}: {name(x)}, {x["stay"]["name"]}, {money(x["total"])}')
        lines += [f'NOT CONFIRMED, so quality counts as 3 and the walk is an estimate: {check_key(t["stay"])}' for t in (b, r['cheapest'])
                  if any((checks.get(check_key(t['stay'])) or {}).get(k) is None for k in ('walk', 'quality'))]
    if r['saved'] and not s['comfort_value']:
        lines.append(f'  {money(b["total"] - r["cheapest"]["total"])} more than the cheapest, saves {r["saved"]} leave days in all, {money(r["per_day"])} for each')
    elif r['saved'] or b['total'] != r['cheapest']['total']:
        lines.append(f'  {money(b["total"] - r["cheapest"]["total"])} more than the cheapest, saves {r["saved"]} leave days in all')
    if len(r['break_evens']) > 1:
        lines.append('BREAK-EVEN, the trip that wins when a leave day is worth:')
        lines += [f'  {money(v)} or more: {name(t)}, {money(t["total"])}, {t["leave"]} leave days each' for v, t in r['break_evens']]
    f = b['flight']
    lines += [f'  Travel: {f.get("route", "")} out {f["out"]}, home {f["home"]}, {money(f["price"])}', '  Stay: ' + json.dumps(b['stay'], ensure_ascii=False)]
    if b['backup']:
        same = r['without'] is not None and name(r['without']) == name(b)
        lines += ['  Backup stay: ' + json.dumps(b['backup'], ensure_ascii=False),
                  '  Without the first stay, ' + ('the recommendation is the same' if same else f'the recommendation changes to {name(r["without"])}')]
    else:
        lines.append('  No backup stay fits')
    seasonal = {d['name'] for d in s['destinations'] if d.get('open')}
    unconfirmed = [f'OPENING NOT CONFIRMED: {check_key(t["stay"])}, check that the season there runs past {t["fly_home"]}'
             for t in (b, r['cheapest']) if t['place'] in seasonal and data['checks'][check_key(t['stay'])]['open_until'] is None]
    lines += list(dict.fromkeys(unconfirmed))
    notes = [f'CHEAPER BUT NO RATING, so not used: {name(t)}, {x["name"]}, {x["site"]}, {money(x["price"])}' for t in r['rows'] for x in t['unrated']]
    unpriced = [f'NOT PRICED, so not compared: {name(t)}' for t in data.get('left_out', []) if t['why'].startswith('source failed')]
    return '\n'.join(lines + [f'LEFT OUT: {x}' for x in r['dropped']] + notes + unpriced)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='step', required=True)
    a = sub.add_parser('scout')
    a.add_argument('search')
    a.add_argument('trips')
    sub.add_parser('rank').add_argument('trips')
    a = p.parse_args()
    try:
        if a.step == 'rank':
            with open(a.trips) as f:
                data = json.load(f)
            print(report(data, rank(data)))
            return
        if os.path.exists(a.trips):  # it can have exact prices in it
            sys.exit(f'{a.trips} exists: use a new name')
        with open(a.search) as f:
            data = scout(json.load(f))
        with open(a.trips, 'x') as f:
            json.dump(data, f, indent=1, ensure_ascii=False)
    except (OSError, ValueError, RuntimeError, KeyError) as e:
        sys.exit(f'{type(e).__name__}: {e}')
    s = settings(data['search'])
    print(f'{len(data["finalists"])} finalists, {len(data["left_out"])} left out. Fill in flights, next_from and booking for each.\n'
          f'Rules for booking.js: {{ rating: {s["min_rating"]}, reviews: {s["min_reviews"]}, km: {s["max_km"]} }}')
    for t in data['finalists']:
        print(f'\n{t["place"]} {t["depart"]} to {t["return"]}, {t["leave"]} leave days\n  flights: {s["origin"]} to {t["airport"] or "(no flight)"}, '
              f'out {t["depart"]}, home {t["fly_home"]}\n  booking: {booking_url(s, t)}')
    failed = [t for t in data['left_out'] if t['why'].startswith('source failed')]
    if failed:
        print(f'\nWARNING: {len(failed)} trips have no price because a source failed. Example: {failed[0]["why"]}')
    for d in s['destinations']:
        why = [t['why'] for t in data['left_out'] if t['place'] == d['name'] and t['rough_total'] is None]
        if why and not any(t['place'] == d['name'] and t['rough_total'] is not None for t in data['finalists'] + data['left_out']):
            print(f'\nWARNING: no price for {d["name"]} on any date ({why[0]}). For flights, change max_stops, out_days, home_days or the times.'
                  ' For stays, change sites, max_km or min_rating.')


if __name__ == '__main__':
    main()
