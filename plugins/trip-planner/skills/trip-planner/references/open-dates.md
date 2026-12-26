# Open dates

Use this file if the traveller has not chosen the dates. Give the cheapest dates, the dates with the least leave, one recommendation and a short trip outline. Make the day-by-day plan only after the traveller books the flights and the stay.

## 1. Intake

Ask before you search. The free search services refuse a caller that sends too many requests. Each place, month or length that you remove saves requests. Start the scout only after the traveller answers.

Use the facts in the conversation or memory. Ask for all missing facts in one message. Save the facts marked (memory).

- Origin: city or airport. Add the region if public holidays differ by region. (memory)
- Home country and currency: get them from the origin. Do not ask. (memory)
- Destinations: 4 at most. If the traveller names a region or a pass, research a short list. Let the traveller choose.
- Date range: months or weekends, and the weekdays to leave and get home. Airlines sell flights about 11 months ahead.
- One trip length. If the traveller does not know, recommend one (section 2).
- Travellers: adults, and the age of each child.
- Annual leave: the maximum for this trip, the work days (default: Monday to Friday) and who uses leave. (memory)
- School holidays: avoid, match or ignore, and the region. If a school-age child travels, match them. If there is no answer, avoid the home holidays.
- Value of one leave day for each person. Default: about 100 US dollars in their currency, rounded. State the default. If nobody uses leave, use 0. (memory)
- Value of comfort for 1 point, for each person and night (section 3). Default: about 10 US dollars in their currency, rounded. State the default. If only price matters, use 0. (memory)
- Maximum total price.
- Kind of stay (hotel, apartment, either), and what rules out a place.
- How much bad-weather or season risk the traveller accepts (section 2).
- Booking sites, status on each site and minimum guest rating. Default: all main sites, 8 out of 10. (memory)
- Flight times. Default: early out, late home. (memory)

## 2. Season and length

- **Season:** find the good months for the main interests: weather, events, closures and crowds. Seasons are opposite in the other hemisphere. Search only the good months.
- **Weather risk:** the first and last weeks of a season are not reliable. Some months bring rain, storms, heat or poor snow. Prefer dates and places that are good in a bad year. If the dates carry a risk, say so and offer safer ones.
- **Length**, if the traveller gave none: add the days for each zone, the arrival and departure days, and half a day for each change of base. After a flight of 8 hours or more, add 1 day. Give a minimum and a recommended length, and what each extra day adds. Do not shorten the trip only to save leave.
- **Holidays:** get public holidays from the official government calendar. Get school holidays from the official education site. If you have the Agent tool, send a `trip-researcher` agent.

## 3. Find the dates

`scripts/best_dates.py` finds the dates with fixed rules: the same prices give the same answer. The script selects the finalists, the totals and the winner. Do not do these yourself.

**Extra days next to days off.** If the traveller adds leave to a holiday or a weekend, do not compare the options by hand. Set `from` and `to` wider than the break. Set `days`, `holidays` and `max_leave`. The script compares all positions.

**Step 1. Write `search.json`.** Example: 2 adults and a child from New York to Tokyo or Seoul.

```json
{
  "origin": "NYC", "country": "US", "currency": "USD", "adults": 2, "children_ages": [8], "leave_value": 100, "comfort_value": 10,
  "destinations": [
    {"name": "Shinjuku, Tokyo, Japan", "airport": "TYO", "lat": 35.690, "lon": 139.700, "out_days": 1, "area": 4},
    {"name": "Myeongdong, Seoul, South Korea", "airport": "SEL", "lat": 37.563, "lon": 126.985, "out_days": 1, "area": 4}
  ],
  "from": "2027-10-01", "to": "2027-10-31", "days": [10],
  "holidays": ["2027-10-11"], "max_stops": 1
}
```

Each destination:

- `name`: the search text for the booking site, with the country.
- `airport`: an airport code, or a city code for all airports of a city. For a trip by car, train or ferry, omit `airport`. Give `travel_cost`: the group's return cost.
- `lat`, `lon`: the place that the traveller walks to each day (a main lift, a beach), or the centre. A stay counts only for the nearest destination, so give each destination its own point.
- `area`: 1 to 5 (see "Comfort"). Required if `comfort_value` is not 0.
- `out_days`: days from departure to landing in local dates. Example: 1 for an overnight flight. `home_days`: the same for the flight home. Default: 0.
- `transfer_cost`: the group's return cost by public transport from airport to stay. Get it from a `trip-researcher` agent. Default: 0. Give it if the airport is far or if you compare places. Label an estimate.
- `open`: `["first date", "last date"]` of the season, for a place that closes. Always give it for such a place. `rank` then asks for `open_until` at each stay, because one part can close early. The script drops dates and stays within `season_margin` days of a season's start or end.

`from`, `to` and `days` count from the day the traveller leaves home to the day they get home. Write other fields only if the default is wrong:

| Field | Default | Meaning |
|---|---|---|
| `windows` | none | exact `[leave home, get home]` dates, instead of `from`, `to` and `days` |
| `avoid`, `match` | none | lists of `[from, to]` dates to avoid, or to stay inside |
| `work_days` | `[0,1,2,3,4]` | 0 is Monday. Example: `[6,0,1,2,3]` is Sunday to Thursday |
| `workers`, `max_leave` | all adults, none | travellers who use leave, and the limit for each |
| `rooms` | 1 | number of rooms |
| `sites` | all main sites | booking sites to use |
| `min_rating`, `min_reviews`, `max_km` | 8, 10, 2.5 | rules for a stay |
| `season_margin` | 7 | days between the trip and each end of an `open` season. Lower it only if the traveller accepts the risk |
| `out_before`, `home_after` | 12:00, 15:00 | latest flight out and earliest flight home. Not for overnight journeys |
| `after_work` | none | earliest flight out after work (example: `"18:00"`). The departure day then costs no leave |
| `max_stops` | 0 | use 1 if the flight is over 5 hours or no direct flight exists |

If a source does not support the currency, search in US dollars or euros and say so.

**Comfort.** `comfort_value` is the price of 1 point for each person and night. A trip gets 1 point for each step below 5 for area, and for stay quality. It also gets 1 point for each 5 minutes of walk after the first 5 (4 at most). The script adds the price of these points to the total. Default: 0.

Get `area` from one `trip-researcher` agent for all places, so that one scale applies. Use the operator's site and 2 or more independent reviews from the last 2 seasons:

| `area` | Meaning |
|---|---|
| 1 | run down: old or closed facilities, many recent complaints |
| 2 | works, but dated or ugly |
| 3 | pleasant and ordinary |
| 4 | attractive, modern, good places to eat |
| 5 | exceptional in all of these |

**Step 2. Scout.** Run `python3 scripts/best_dates.py scout search.json trips.json` in the background. One month and two places take about 2 minutes. Run one scout at a time: separate runs do not share the pause between requests. The limit is 60 trips (places times date windows). The script gets rough prices from Kiwi and trivago. It keeps 6 finalists at most, plus the best trip for each other place. Do not show rough prices. If it prints a warning, correct `search.json` and use a new output name.

**Step 3. Get exact prices.** If you have the Agent tool, send one `trip-lookup` agent the path of `trips.json` and all the script output. Do not repeat its lookups. If not, follow [exact-prices.md](exact-prices.md).

**Step 4. Rank.** Run `python3 scripts/best_dates.py rank trips.json`. If the script names a missing price or check, send only that line to the same agent. Then run `rank` again. Never write an estimate in the file. The lowest price plus leave and comfort values wins.

**If a price, the leave value or the comfort value changes,** edit `trips.json` and run `rank` again. Check a new price at its source first. Change the recommendation only if the script does, and state the changed fact.

The script does not do open-jaw flights, more than one base or business class. Do these for the recommended dates only, and say so.

**A second stop.** If a place on the route to or from the destination is worth a night, offer it. If the traveller accepts, price both stays with the same rules and show the combined total.

**If the script has no network access,** read "Without the script's network access" in [exact-prices.md](exact-prices.md).

## 4. Answer

First, check the recommended flight on the airline's own site, with the bags that the traveller needs. If the traveller has booking-site status and a logged-in browser, read the member price. Do not log in, book, pay or change an account.

Keep the answer short:

1. **One recommendation:** "Go on … because …".
2. **A table** of the cheapest trip and the fewest-leave trip. Give dates, leave days, flight times, group total and check time. For each stay, give name, rating, reviews, cancellation and rooms left. Add the bathroom if shared or not stated. If comfort counts, say what the extra money buys.
3. **The break-even** that the script prints, and the backup stay. Example: "If a leave day is worth less than 44 to you, take the cheapest". If comfort counts, add the "IF A COMFORT POINT IS WORTH MORE OR LESS" lines.
4. Each script line that starts with "CHEAPER BUT NO RATING", "NOT CONFIRMED", "OPENING NOT CONFIRMED" or "NOT PRICED".
5. **What is possible:** one line for each base, with nights and reasons to go. One line for the area to stay in.
6. **Next step:** book the flights and the stay, then send dates, times and address for the day-by-day plan.

After the traveller chooses, give 2 lines of tips. Check the hotel's own site for the same room. If cancellation is free, watch for higher cashback on a cashback site. Do not count cashback in a total.
