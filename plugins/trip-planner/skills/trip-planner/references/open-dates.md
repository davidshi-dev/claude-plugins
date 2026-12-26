# Open dates

Use this file when the traveller has not chosen the dates. Give the cheapest dates, the dates that use the least annual leave, one recommendation, and a short outline of the trip. Do not make a day-by-day plan until the traveller books the flights and the accommodation.

## 1. Intake

Use the facts that the conversation or memory gives. Ask for all the missing facts in one message. Save the facts marked (memory), so that you ask only one time.

- Origin: the city or airport, and the region if public holidays change by region. (memory)
- Home country and currency. Get them from the origin. Do not ask. (memory)
- Destination, or a list of destinations to compare.
- The date range. Airlines sell flights approximately 11 months ahead, so do not search later dates.
- Trip length. If the traveller does not know, recommend one (section 2).
- Travellers: adults, and the age of each child.
- Annual leave: the maximum for this trip, the work days (default: Monday to Friday), and who uses leave. (memory)
- School holidays: avoid, match or ignore, and for which region. If a school-age child travels, match them. If the traveller does not answer, avoid them at home.
- The value of one leave day, for each person. The traveller decides. If the traveller does not answer, use approximately 100 US dollars, converted to their currency and rounded, and say so. If nobody uses leave, use 0. (memory)
- The value of comfort: how much more the traveller pays, for each person and night, for 1 comfort point: a nicer area, a better room, or 5 minutes less to walk (section 3). The traveller decides. If the traveller does not answer, use approximately 10 US dollars, converted and rounded, and say so. If only the price matters, use 0. (memory)
- Booking sites, status on each site, and minimum guest rating. Default: all the main sites, and 8 out of 10. (memory)
- Flight times: early out and late home, unless the traveller wants something different. (memory)

## 2. Season and length

- **Season:** find the months that are good for the main interests: weather, events, seasonal closures, crowds. Remember that the seasons are opposite in the other hemisphere. Search only these months.
- **Length**, only if the traveller did not give one: add the days that each zone needs, the arrival and departure days, half a day for each change of base, and 1 day for recovery after a flight of 8 hours or more. Give a minimum and a recommended length, and say what each extra day adds. Do not make the trip shorter only to save leave.
- **Holidays:** get the public holidays from the official government calendar of the origin region, and the school holidays from the official education site. Send this to a `trip-researcher` agent if you have the Agent tool.

## 3. Find the dates

`scripts/best_dates.py` finds the dates with fixed rules, so the same prices always give the same answer. Do not select the finalists, calculate the totals or choose the winner yourself.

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

- `name`: the search text for the booking site. Include the country.
- `airport`: an airport code, or a city code for all the airports of the city. For a trip by car, train or ferry, leave it out and give `travel_cost`: the return cost for the whole group.
- `lat`, `lon`: the point to stay near. Use the thing that the traveller walks to each day (the main lift, the beach), or the centre.
- `area`: how nice the place is, from 1 to 5. Necessary if `comfort_value` is not 0. See "Comfort" below.
- `out_days`: the number of days from the departure to the landing, in local dates. Example: 1 for an overnight flight, 0 for a flight that lands on the same date. `home_days`: the same for the journey home. The defaults are 0. They set the check-in date and the date of the flight home.
- `transfer_cost`: the return cost from the airport to the stay for the whole group, by public transport. Get it from a `trip-researcher` agent. The default is 0, so always give it if the airport is far from the stay or if you compare places. Say in the answer if it is an estimate.
- `open`: `["first date", "last date"]` of the season, for a place that closes (ski lifts, islands, parks).

`from`, `to` and `days` count from the day the traveller leaves home to the day they get home. Write the other fields only if the default is wrong:

| Field | Default | Meaning |
|---|---|---|
| `windows` | none | exact `[leave home, get home]` dates, in place of `from`, `to` and `days` |
| `avoid`, `match` | none | lists of `[from, to]` dates to avoid, or to stay inside |
| `work_days` | `[0,1,2,3,4]` | 0 is Monday. Example: `[6,0,1,2,3]` for Sunday to Thursday |
| `workers`, `max_leave` | all adults, none | how many travellers use leave, and the limit for each |
| `rooms` | 1 | the number of rooms |
| `sites` | all the main sites | the booking sites to use |
| `min_rating`, `min_reviews`, `max_km` | 8, 10, 2.5 | the rules for a stay |
| `out_before`, `home_after` | 12:00, 15:00 | the latest flight out and the earliest flight home. Not used for the overnight journeys |
| `after_work` | none | the earliest flight out after work (example: `"18:00"`). The departure day then costs no leave |
| `max_stops` | 0 | use 1 if the flight is longer than 5 hours or no direct flight exists |

If a source does not support the traveller's currency, use US dollars or euros for the search, and say so.

**Comfort.** `comfort_value` is the price of 1 comfort point for each person and night. The script adds this price for each point that a trip lacks: each step below 5 for the area, each step below 5 for the stay, and each 5 minutes of walk after the first 5 (a maximum of 4 points). A nicer trip then wins only if it costs less than the comfort is worth. The default is 0: only price and leave days count.

Get `area` from a `trip-researcher` agent, all places in one request so that one agent uses the same scale. Use the condition now, from the operator's site and 2 or more independent reviews from the last 2 seasons:

| `area` | Meaning |
|---|---|
| 1 | run down: old or closed facilities, many recent complaints |
| 2 | works, but dated or ugly |
| 3 | pleasant and ordinary |
| 4 | attractive, modern facilities, good places to eat |
| 5 | exceptional in all of these |

**Step 2. Scout:** run `python3 scripts/best_dates.py scout search.json trips.json` in the background. One month and two places take approximately 2 minutes. The script counts the leave, gets rough prices from Kiwi and trivago, and keeps a maximum of 6 finalists, plus the best trip for each other place. Do not show the rough prices. If it gives a warning, correct `search.json` and use a new output name.

**Step 3. Get the exact prices.** With the Agent tool, send one `trip-lookup` agent the path of `trips.json` and everything that the script printed. It fills in the file. Do not repeat its lookups. Without the Agent tool, follow [exact-prices.md](exact-prices.md) yourself.

**Step 4. Rank:** `python3 scripts/best_dates.py rank trips.json`. If the script names a missing price, send only that line to the same agent, then run it again. Never write an estimate in the file. The rule is: price, plus leave days and missing comfort at the traveller's values. The lowest result wins. If the script asks for more `checks`, send them to the agent too: a cheap stay can lose its place when its facts are known.

**If prices, the leave value or the comfort value change,** write them in `trips.json` and run `rank` again. Check a new price at its source first. Change the recommendation only if the script does, and say which fact changed.

The script does not do open-jaw flights, more than one base, or business class. Do these for the recommended dates only, and say so.

**If the script has no network access,** read "Without the script's network access" in [exact-prices.md](exact-prices.md).

## 4. Answer

Before you answer, check only the recommended trip: the flight price on the airline's own site, with the bags that the traveller needs. If the traveller has status with a booking site and a browser where they are logged in, read the member price. Do not log in, book, pay or change an account.

Keep the answer short:

1. **One recommendation:** "Go on … because …".
2. **A table** with the cheapest trip and the trip with the fewest leave days: dates, leave days, flights with times, the stay (name, rating, reviews, cancellation, rooms left, bathroom if shared or not stated), the total for the group. If comfort counts, add one line that says what the extra money buys (the area, the room, the walk). Say when you checked the prices.
3. **The break-even** that the script prints (example: "If a leave day is worth less than 44 to you, take the cheapest"), and the backup if the room goes. If comfort counts, also the lines of "IF A COMFORT POINT IS WORTH MORE OR LESS".
4. Each script line that starts with "CHEAPER BUT NO RATING", "NOT CONFIRMED" or "NOT PRICED".
5. **What is possible:** one line for each base, with the nights and the main reasons to go. One line for the area to stay in.
6. **Next step:** book the flights and the accommodation, then send the booked dates, times and address to get the day-by-day plan.

After the traveller chooses, give these tips in 2 lines: look at the hotel's own site for the same room, and if the room has free cancellation, look for a day with higher cashback on a cashback site in their country. Do not include cashback in a total.
