import copy
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / 'skills/trip-planner/scripts'))
import best_dates as b

NEAR = {'lat': 46.3, 'lon': 7.5}
SEARCH = {'origin': 'London', 'destinations': [{'name': 'Crans', 'airport': 'GVA', **NEAR}, {'name': 'Andermatt', 'airport': 'ZRH', **NEAR}],
          'windows': [['2027-03-19', '2027-03-23'], ['2027-03-26', '2027-03-30']], 'holidays': ['2027-03-26', '2027-03-29'],
          'currency': 'GBP', 'country': 'GB', 'adults': 2, 'leave_value': 100}


def stay(price, site='Booking.com', name='Room', rating=9, reviews=50, km=.8):
    return {'site': site, 'name': name, 'price': price, 'rating': rating, 'reviews': reviews, 'km': km}


def flight(price, out='08:00', home='20:00', scope='round_trip_total', day=19):
    a, b = f'2027-03-{day}T', f'2027-03-{day + 4}T'
    return {'price': price, 'scope': scope, 'out': a + out, 'out_lands': a + '13:00', 'home': b + home, 'home_lands': b + '22:00'}


def trip(place, day, leave, flights, booking, stays=()):
    a, b = f'2027-03-{day}', f'2027-03-{day + 4}'
    return {'place': place, 'depart': a, 'checkin': a, 'fly_home': b, 'return': b, 'out_days': 0, 'home_days': 0, 'leave': leave,
            'flights': flights, 'next_from': None, 'booking': booking, 'stays': list(stays)}


def data():
    """Real prices, 26 December 2026."""
    return {'search': copy.deepcopy(SEARCH), 'finalists': [
        trip('Crans', 19, 3, [flight(129)], [stay(413), stay(438)]),
        trip('Crans', 26, 1, [flight(386, day=26)], [stay(479)], [stay(435, 'Airbnb')]),
        trip('Andermatt', 26, 1, [flight(247, day=26)], [stay(471), stay(750)], [stay(695, 'Airbnb')])]}


class RankTest(unittest.TestCase):
    def test_fewer_leave_days_win_when_a_saved_day_costs_less_than_its_value(self):
        got = b.rank(data())
        self.assertEqual([r['total'] for r in got['rows']], [542, 718, 821])
        self.assertEqual((got['best']['place'], got['best']['depart'], got['saved'], got['per_day']), ('Andermatt', '2027-03-26', 4, 44))

    def test_the_cheapest_wins_when_a_leave_day_is_worth_less(self):
        d = data()
        d['search']['leave_value'] = 40
        self.assertEqual(b.rank(d)['best']['total'], 542)

    def test_says_when_the_backup_stay_changes_the_recommendation(self):
        got = b.rank(data())
        self.assertEqual(got['best']['backup']['price'], 695)
        self.assertEqual((got['without']['place'], got['without']['depart']), ('Crans', '2027-03-26'))
        self.assertIn('the recommendation changes to Crans 2027-03-26', b.report(data(), got))

    def test_a_room_that_goes_is_gone_for_overlapping_dates_too(self):
        d = data()
        for t in d['finalists']:
            for x in t['booking']:
                x['name'] = f"{t['place']} {x['price']}"
        d['finalists'].append(trip('Andermatt', 25, 1, [flight(283, day=25)], [stay(471, name='Andermatt 471'), stay(750)]))
        got = b.rank(d)['without']
        self.assertEqual((got['place'], got['depart'], got['total']), ('Crans', '2027-03-26', 821))

    def test_break_evens_agree_with_the_recommendation(self):
        d = data()
        d['finalists'].append(trip('Crans', 22, 2, [flight(137, day=22)], [stay(425)]))
        steps = b.rank(d)['break_evens']
        self.assertEqual([(v, t['total']) for v, t in steps], [(0, 542), (10, 562), (78, 718)])
        for value, total in [(9, 542), (11, 562), (77, 562), (79, 718)]:
            d['search']['leave_value'] = value
            self.assertEqual(b.rank(d)['best']['total'], total)

    def test_the_order_of_the_input_does_not_matter(self):
        d = data()
        d['finalists'].reverse()
        self.assertEqual(b.report(d, b.rank(d)), b.report(data(), b.rank(data())))

    def test_refuses_missing_and_from_prices(self):
        for change, text in [({'flights': None}, 'flights: not filled in'), ({'booking': None}, 'booking: not filled in'),
                             ({'flights': [flight(90, scope='round_trip_from')]}, 'round_trip_from'),
                             ({'next_from': 100}, 'not looked up'), ({'flights': [flight(90, day=20)]}, 'is not for 2027-03-19'),
                             ({'flights': [{**flight(90), 'home_lands': None}]}, 'home_lands not filled in')]:
            d = data()
            d['finalists'][0].update(change)
            with self.assertRaisesRegex(ValueError, text):
                b.rank(d)

    def test_ignores_a_flight_that_cannot_change_the_result(self):
        d = data()
        d['finalists'][1]['next_from'] = 300  # 300 + 435 is more than Andermatt's 718 for the same leave
        self.assertEqual(b.rank(d)['best']['total'], 718)
        d['finalists'][1]['next_from'] = 250
        with self.assertRaisesRegex(ValueError, 'can change the result'):
            b.rank(d)

    def test_a_flight_home_in_the_morning_is_not_used(self):
        d = data()
        d['finalists'][0]['flights'] = [flight(121, home='10:35'), flight(129)]
        self.assertEqual(b.rank(d)['cheapest']['flight']['price'], 129)

    def test_booking_com_ratings_come_from_booking_com(self):
        d = data()
        d['finalists'][0]['stays'] = [stay(391, name='8.6 on trivago', rating=8.6)]
        d['finalists'][0]['booking'].append(stay(391, name='6.6 on the site', rating=6.6))
        self.assertEqual(b.rank(d)['cheapest']['stay']['price'], 413)

    def test_reports_a_cheaper_stay_without_a_rating(self):
        d = data()
        d['finalists'][0]['stays'] = [stay(300, 'Airbnb', 'New flat', rating=None, reviews=0)]
        got = b.rank(d)
        self.assertEqual(got['cheapest']['total'], 542)
        self.assertIn('CHEAPER BUT NO RATING, so not used: Crans 2027-03-19 to 2027-03-23, New flat', b.report(d, got))

    def test_stay_limits(self):
        s = b.settings(SEARCH)
        self.assertTrue(b.allowed(s, stay(1)))
        for bad in ({'rating': 7.9}, {'reviews': 9}, {'km': 2.6}, {'km': None}, {'site': 'trivago Book & Go'}, {'rating': None}):
            self.assertFalse(b.allowed(s, stay(1, **bad)), bad)


class ComfortTest(unittest.TestCase):
    def data(self, value=10):
        d = data()
        d['search']['comfort_value'] = value
        for x in d['search']['destinations']:
            x['area'] = 4
        d['finalists'] = [{**trip('Crans', 26, 1, [flight(100, day=26)], [stay(300, name='Far'), stay(400, name='Near')]), 'area': 4}]
        d['checks'] = {'Booking.com: Far': {'walk': 25, 'quality': 2}, 'Booking.com: Near': {'walk': 5, 'quality': 4}}
        return d

    def test_pays_more_for_a_better_stay_near_the_lifts(self):
        got = b.rank(self.data())
        # 2 people, 4 nights: a point is 80. Far has 1 + 3 + 4 points, Near has 1 + 1.
        self.assertEqual((got['best']['stay']['name'], got['best']['total'], got['best']['worth']), ('Near', 500, 660))
        self.assertEqual((got['cheapest']['stay']['name'], got['cheapest']['total']), ('Far', 400))
        self.assertIn('  0: Crans 2027-03-26 to 2027-03-30, Far, 400', b.report(self.data(), got))

    def test_the_cheap_stay_wins_when_comfort_has_a_low_value(self):
        self.assertEqual(b.rank(self.data(1))['best']['stay']['name'], 'Far')

    def test_a_stay_far_from_the_centre_is_checked_too(self):
        d = self.data()
        d['search']['max_km'] = 5
        d['finalists'][0]['stays'] = [stay(390 + n, 'Airbnb', f'Flat {n}', km=.7) for n in range(4)]
        d['finalists'][0]['booking'] = [stay(350, name='On the slope', km=2)]
        with self.assertRaisesRegex(ValueError, 'On the slope'):
            b.rank(d)

    def test_a_better_area_can_win(self):
        d = self.data()
        d['finalists'].append({**copy.deepcopy(d['finalists'][0]), 'place': 'Poor', 'area': 1, 'flights': [flight(50, day=26)]})
        got = b.rank(d)
        self.assertEqual((got['best']['place'], got['cheapest']['place']), ('Crans', 'Poor'))

    def test_asks_for_the_checks_and_the_area(self):
        d = self.data()
        del d['checks']['Booking.com: Near']
        with self.assertRaisesRegex(ValueError, 'checks: "Booking.com: Near"'):
            b.rank(d)
        del d['search']['destinations'][0]['area']
        with self.assertRaisesRegex(ValueError, 'Crans: give area'):
            b.rank(d)

    def test_a_fact_that_was_not_found_is_reported(self):
        d = self.data()
        d['checks']['Booking.com: Near'] = {'walk': None, 'quality': 5}
        self.assertIn('NOT CONFIRMED', b.report(d, b.rank(d)))

    def test_scout_keeps_a_better_stay_that_costs_more(self):
        near = {**place(99, 390), 'longitude': 7.5}
        search = {**SEARCH, 'comfort_value': 10, 'max_km': 5, 'destinations': [{**SEARCH['destinations'][0], 'area': 3}]}
        far = [{**place(n, 300 + n), 'longitude': 7.52} for n in range(20)]
        got = b.scout(search, sources(far + [near]))['finalists'][0]['stays']
        self.assertEqual({got[0]['name'], got[-1]['name']}, {'P0', 'P99'})


def place(n, price, rating='9.0', site='Airbnb'):
    return {'accommodation_id': str(n), 'accommodation_name': f'P{n}', 'review_rating': rating, 'review_count': '1,547' if rating else '',
            'latitude': 46.3, 'longitude': 7.51, 'deals': [{'currency': 'GBP', 'advertiser': site, 'price_per_stay': f'£{price}'}]}


def sources(places, fail=()):
    """Stand-ins for Kiwi and trivago. Like trivago, it gives 25 places, with the cheapest last."""
    asked = []

    def call(url, tool, q):
        asked.append(q)
        if url == b.KIWI:
            if q['flyTo'] in fail:
                raise OSError('down')
            day = lambda k, more=0: b.date.fromisoformat('-'.join(reversed(q[k].split('/')))) + b.timedelta(more)
            leg = lambda k, out, lands, more: {'departureTime': f'{day(k)}T{out}:00', 'arrivalTime': f'{day(k, more)}T{lands}:00'}
            return {'currency': 'GBP', 'itineraries': [{'price': p, 'outbound': leg('departureDate', '08:00', '11:00', a), 'inbound': leg('returnDate', home, '21:00', 0)}
                                                       for p, a, home in ((100, 0, '18:00'), (60, 0, '07:00'), (90, 1, '18:00'))]}
        cap = q.get('price_range', {}).get('maxPrice', 10**6)
        fit = [p for p in places if b.number(p['deals'][0]['price_per_stay']) <= cap]
        return {'accommodations': sorted(fit, key=lambda p: -b.number(p['deals'][0]['price_per_stay']))[:25]}
    call.asked = asked
    return call


class ScoutTest(unittest.TestCase):
    def test_lowers_the_price_limit_until_the_cheapest_stays_show(self):
        call = sources([place(n, 200 + 10 * n) for n in range(90)])
        got = b.scout(SEARCH, call)
        self.assertEqual(got['finalists'][0]['stays'][0], stay(200, 'Airbnb', 'P0', 9.0, 1547, .77))
        self.assertFalse(any('review_rating' in q for q in call.asked))

    def test_raises_the_limit_again_when_the_cheap_stays_do_not_fit(self):
        call = sources([place(n, 100 + n, rating='5.0') for n in range(20)] + [place(n, 200 + 10 * n) for n in range(20, 90)])
        self.assertEqual(b.scout(SEARCH, call)['finalists'][0]['stays'][0]['price'], 400)

    def test_keeps_a_stay_without_a_rating_and_leaves_the_exact_prices_blank(self):
        got = b.scout(SEARCH, sources([place(1, 471, rating=''), place(2, 300, rating='6.6')]))
        t = got['finalists'][0]
        self.assertEqual((t['stays'][0]['price'], t['stays'][0]['rating'], t['rough_total']), (471, None, 571))
        with self.assertRaisesRegex(ValueError, 'not filled in'):
            b.rank(got)

    def test_says_when_a_source_failed(self):
        got = b.scout(SEARCH, sources([place(1, 300)], fail=['ZRH']))
        self.assertEqual({t['place'] for t in got['finalists']}, {'Crans'})
        self.assertTrue(all(t['why'].startswith('source failed') for t in got['left_out']))
        with self.assertRaises(RuntimeError):
            b.scout(SEARCH, sources([], fail=['ZRH', 'GVA']))

    def test_finalists_have_the_cheapest_and_the_fewest_leave_days(self):
        s = b.settings(SEARCH)
        trips = [{'place': 'X', 'depart': str(n), 'leave': 5, 'rough_total': 500 + n} for n in range(9)]
        trips += [{'place': 'X', 'depart': 'a', 'leave': 3, 'rough_total': 700}, {'place': 'X', 'depart': 'b', 'leave': 1, 'rough_total': 2000}]
        self.assertEqual([t['rough_total'] for t in b.finalists(s, trips)], [500, 501, 700, 2000])

    def test_an_overnight_flight_moves_the_check_in(self):
        search = {**SEARCH, 'destinations': [{'name': 'Far', 'airport': 'HND', **NEAR, 'out_days': 1}]}
        call = sources([place(1, 300)])
        t = next(t for t in b.scout(search, call)['finalists'] if t['depart'] == '2027-03-19')
        self.assertEqual((t['depart'], t['checkin'], t['fly_home'], t['rough_flight']), ('2027-03-19', '2027-03-20', '2027-03-23', 90))
        self.assertFalse(any('dtime_to' in q for q in call.asked))
        self.assertIn(('2027-03-20', '2027-03-23'), {(q['arrival'], q['departure']) for q in call.asked if 'arrival' in q})

    def test_work_week_and_evening_departure_change_the_leave(self):
        leave = lambda **kw: [t['leave'] for t in b.list_trips(b.settings({**SEARCH, 'destinations': SEARCH['destinations'][:1], 'windows': [['2027-03-18', '2027-03-21']], **kw}))]
        self.assertEqual(leave(), [2])  # Thursday to Sunday
        self.assertEqual(leave(work_days=[6, 0, 1, 2, 3]), [2])  # Thursday and Sunday
        self.assertEqual(leave(after_work='18:00'), [1])

    def test_children_and_rooms_go_to_the_sources(self):
        call = sources([place(1, 300)])
        got = b.scout({**SEARCH, 'children_ages': [1, 8, 14], 'rooms': 2}, call)
        fly, sleep = (next(q for q in call.asked if k in q) for k in ('flyTo', 'rooms'))
        self.assertEqual((fly['adults'], fly['children'], fly['infants']), (3, 1, 1))
        self.assertEqual((sleep['adults'], sleep['children'], sleep['children_ages'], sleep['rooms']), (2, 3, '1-8-14', 2))
        self.assertIn('group_children=3&age=1&age=8&age=14', b.booking_url(b.settings(got['search']), got['finalists'][0]))

    def test_booking_link_asks_for_rated_rooms(self):
        t = {'place': 'X', 'checkin': '2027-03-19', 'fly_home': '2027-03-23'}
        self.assertTrue(b.booking_url(b.settings({**SEARCH, 'min_rating': 8.5}), t).endswith('&nflt=review_score%3D80'))

    def test_a_trip_without_a_flight(self):
        call = sources([place(1, 300)])
        got = b.scout({**SEARCH, 'destinations': [{'name': 'Near', 'travel_cost': 40, **NEAR}]}, call)
        self.assertEqual(got['finalists'][0]['rough_total'], 340)
        self.assertFalse(any('flyTo' in q for q in call.asked))

    def test_transfers_count_in_the_total(self):
        got = b.scout({**SEARCH, 'destinations': [{**SEARCH['destinations'][0], 'transfer_cost': 90}]}, sources([place(1, 300)]))
        self.assertEqual(got['finalists'][0]['rough_total'], 490)
        d = data()
        d['finalists'][2]['transfer_cost'] = 300  # Andermatt: 718 + 300 is more than the 542 and 821 trips with their leave
        self.assertEqual((b.rank(d)['best']['place'], b.rank(d)['best']['total']), ('Crans', 821))

    def test_only_dates_when_the_place_is_open(self):
        trips = lambda first, last, **kw: [t['depart'] for t in b.list_trips(b.settings(
            {**SEARCH, 'destinations': [{**SEARCH['destinations'][0], 'open': [first, last]}], **kw}))]
        self.assertEqual(trips('2026-12-01', '2027-03-31'), ['2027-03-19'])  # 30 March is too near the close
        self.assertEqual(trips('2027-03-15', '2027-04-30'), ['2027-03-26'])  # 19 March is too near the start
        self.assertEqual(trips('2027-03-19', '2027-03-30', season_margin=0), ['2027-03-19', '2027-03-26'])

    def test_refuses_the_wrong_currency(self):
        with self.assertRaisesRegex(RuntimeError, 'prices are in GBP, not JPY'):
            b.scout({**SEARCH, 'currency': 'JPY'}, sources([place(1, 300)]))

    def test_reads_prices_in_any_currency(self):
        for text, value in {'£1,120': 1120, 'Rs. 1,234.50': 1234.5, '₹1,10,161': 110161, 'SAR\xa03,430': 3430, '￥436,116': 436116,
                            '1.504€': 1504, 'R$11.855': 11855, 'Rp\xa020.054.417': 20054417, '16\xa0487\xa0kr': 16487, '9.7': 9.7, '10': 10, '1.234,50 €': 1234.5}.items():
            self.assertEqual(b.number(text), value)

    def test_has_no_home_country_or_currency(self):
        with self.assertRaisesRegex(ValueError, 'missing fields: currency, country, adults, leave_value'):
            b.settings({'origin': 'NBO', 'destinations': []})

    def test_keeps_the_best_trip_for_each_place(self):
        trips = [{'place': 'X', 'depart': str(n), 'leave': 1, 'rough_total': 500 + n} for n in range(5)]
        trips += [{'place': 'Y', 'depart': '1', 'leave': 1, 'rough_total': 900}, {'place': 'Y', 'depart': '2', 'leave': 1, 'rough_total': 901}]
        self.assertEqual([t['rough_total'] for t in b.finalists(b.settings(SEARCH), trips)], [500, 501, 502, 900])

    def test_asks_each_question_one_time(self):
        call = sources([place(1, 300)])
        b.scout({**SEARCH, 'destinations': [{'name': n, 'airport': 'GVA', **NEAR} for n in 'ABC']}, call)
        self.assertEqual(sum('flyTo' in q for q in call.asked), 2)  # one for each window

    def test_refuses_a_misspelt_field(self):
        with self.assertRaisesRegex(ValueError, 'min_ratng'):
            b.settings({**SEARCH, 'min_ratng': 9})


class SeasonTest(unittest.TestCase):
    """A destination can stay open after the season has ended near one stay."""
    def data(self, **checks):
        d = data()
        d['search']['destinations'][0]['open'] = ['2026-12-01', '2027-04-18']
        d['finalists'] = [trip('Crans', 26, 1, [flight(100, day=26)], [stay(300, name='Low'), stay(400, name='High')])]
        d['checks'] = {f'Booking.com: {k}': v for k, v in checks.items()}
        return d

    def test_asks_when_the_season_ends_at_each_stay(self):
        with self.assertRaisesRegex(ValueError, '"Booking.com: Low".*open_until'):
            b.rank(self.data())

    def test_a_stay_whose_season_has_ended_is_not_used(self):
        got = b.rank(self.data(Low={'open_until': '2027-04-05'}, High={'open_until': '2027-04-06'}))
        self.assertEqual((got['best']['stay']['name'], got['cheapest']['stay']['name']), ('High', 'High'))

    def test_says_when_the_season_has_ended_at_every_stay(self):
        with self.assertRaisesRegex(ValueError, 'season at every stay'):
            b.rank(self.data(Low={'open_until': '2027-03-30'}, High={'open_until': '2027-03-30'}))

    def test_the_traveller_can_accept_the_end_of_the_season(self):
        d = self.data(Low={'open_until': '2027-03-30'}, High={'open_until': '2027-04-18'})
        d['search']['season_margin'] = 0
        self.assertEqual(b.rank(d)['best']['stay']['name'], 'Low')

    def test_reports_a_closing_date_that_was_not_found(self):
        d = self.data(Low={'open_until': None}, High={'open_until': '2027-04-18'})
        self.assertIn('OPENING NOT CONFIRMED: Booking.com: Low', b.report(d, b.rank(d)))


class PaceTest(unittest.TestCase):
    def test_leaves_a_gap_between_calls_to_one_server(self):
        clock, waits = [100.0], []

        def sleep(n):
            waits.append(n)
            clock[0] += n
        for url in ('a', 'a', 'a', 'b'):
            b.pace(url, lambda: clock[0], sleep)
        self.assertEqual(waits, [0, b.GAP, b.GAP, 0])


class NearestPlaceTest(unittest.TestCase):
    def test_a_stay_counts_only_for_the_nearest_place(self):
        places = [{**place(1, 300), 'longitude': 7.5}, {**place(2, 200), 'longitude': 7.52}]
        search = {**SEARCH, 'destinations': [{'name': 'Low', 'airport': 'GVA', 'lat': 46.3, 'lon': 7.5},
                                             {'name': 'High', 'airport': 'GVA', 'lat': 46.3, 'lon': 7.52, 'open': ['2026-12-01', '2027-03-01']}]}
        got = b.scout(search, sources(places))
        # High is closed on these dates. Its stay must not move to Low.
        self.assertEqual({x['name'] for t in got['finalists'] for x in t['stays']}, {'P1'})


if __name__ == '__main__':
    unittest.main()
