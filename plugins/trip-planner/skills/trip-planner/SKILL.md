---
name: trip-planner
description: Use when someone wants a trip planned or changed - the best trip for a purpose, a choice between places or routes, the best or cheapest dates to go, where to stay, car hire, a day-by-day plan with routes and costs, booking deadlines, the trip page they rearrange on a phone, replanning during the trip, or when a request or "Validate these bookings" comment arrives from a trip page.
---

# Trip planner

Get the most from the traveller's time and money, and do not make the traveller tired. You do these tasks:

1. Recommend where to stay and whether to hire a car.
2. Make a flexible day-by-day plan with routes, transport and costs.
3. List the items to book in advance, in deadline order.
4. During the trip, change the plan for the current time, place, weather and energy.
5. Put the plan on a trip page that the traveller changes on a phone.

**Cheaper models.** With the Agent tool, give the lookups to the plugin's agents: `trip-lookup` (exact prices, travel times), `trip-researcher` (facts) and `plan-critic` (the rule check). They use cheaper models and keep long results out of this chat. Do not repeat their work. You make the decisions and talk to the traveller.

## 0. Mode

Compare today's date with the trip dates. Then use the first mode that fits:

- **Open choice:** the trip has not started, the traveller has not chosen where to go, and the traveller asks for the best trip for a purpose or compares places or routes. For one resort or package against another, use [references/resorts-and-packages.md](references/resorts-and-packages.md). Read [references/choosing-a-trip.md](references/choosing-a-trip.md) and use it.
- **Open dates:** the traveller has not chosen the dates, or asks for the best or cheapest dates. Read [references/open-dates.md](references/open-dates.md) and use it.
- **Planning:** the trip starts in more than 7 days. Use sections 1 to 5.
- **Final check:** the trip starts in 7 days or less. Use section 7.
- **On the trip:** today is a trip date. Use section 7.
- **After the trip:** do not plan. Answer the question.

If a trip page exists (section 8), the trip page is the plan. Read only the part of it that the request needs (reference, "Read only what changes"). To find the page, search your artifacts for the title "<Destination> <Mon YYYY> trip". If you cannot search or find nothing, ask for the link. If more than one page matches, ask which one. If no plan exists, make a plan with sections 1 to 5.

## 1. Intake

Use the facts that the conversation or memory gives. Do not ask for them again.

Get these facts before you plan:

- Package, tour or activity at one resort: the package or the resort. If the traveller chose one, research it first. Then ask only for the facts that the research does not give.
- Destinations, dates, flight times and airports. A morning arrival and an evening arrival give different first days.
- Interests for this trip, in priority order. Examples: relaxing, nature, sightseeing, food, adventure, skiing, nightlife, culture.
- Travellers: the number of people, the ages of children, and mobility limits.
- Budget style: budget, mid-range, value or luxury (section 4, "Money"), or a total amount.
- Pace: slow (1 or 2 items a day), balanced (2 or 3 items) or full (3 or 4 items and an evening item).

If one of these facts is missing, ask for all missing facts in one message. Give short options (example: "Pace: slow / balanced / full?").

For other facts, use these defaults and tell the traveller:

- Budget amount: if the traveller gives a total amount, ask if the amount is per person and if it includes flights and accommodation. If it includes them, subtract the money already spent. Plan with the amount that is left, and show that calculation.
- Flights and trains: booked.
- Accommodation: not booked.
- Must-do items, a skip list, dietary needs, and other bookings: none. Items on the skip list never anchor a day.
- Done before: none. If memory or the conversation shows that the traveller did a once-only activity (example: a skydive), do not suggest that activity again. In the first message with questions, ask: "Anything you have done before and do not want to repeat?"

What the traveller asks for always replaces a default. Example: "quiet evenings" replaces the evening item.

**Activity trips, packages and resorts.** If one activity fills each day (example: skiing, diving, golf), if a tour, cruise or package fixes most days, or if the traveller wants help to choose a resort or a package, read [references/resorts-and-packages.md](references/resorts-and-packages.md) first.

If a unique item is past a mobility limit, show the item as an option with an easier alternative. Do not make the item a main item.

Before you plan, look for these conflicts and tell the traveller:

- The budget does not agree with the destination or the season.
- An interest is out of season, or an attraction is closed on the dates.
- The trip is too short for the places named.

## 2. Research

**With the Agent tool:** after you choose the base (section 3) and the fixed items, write the facts to check as a numbered list for each area. Each fact has the place, the date and the question. Send 2 to 4 `trip-researcher` agents at the same time, one area each. Use the agents' lines as the facts, and keep their ❓ and (est.) marks. Send a second batch only for facts that the first plan needs and the first batch did not cover. Do not put the sources on the page.

**Without the Agent tool:** check the facts yourself. If web search is available, verify each fact that the plan uses:

- Opening hours on the trip dates, last entry, and holiday, seasonal and weekly closures.
- Operating days for items that run only on some days. Check the exact trip date.
- Sunrise, sunset and typical weather for the dates.
- Travel times and costs. Use operator, transit and venue sites first.
- Ticket prices, and how far in advance each item needs booking.
- Availability of each bookable item (tours, timed tickets, lessons, classes): open the operator's booking calendar and check the exact trip date. If the date is full, sold out or not running, do not plan the item. Choose a different item, and add the first item to "Left out" with the reason. If you cannot see the calendar, mark the item ❓ and say what to check.
- The operator's own booking page for each bookable item. Use the operator's site, not a reseller, unless the operator sells only through a reseller.
- Events on the dates: festivals, markets, strikes and sports, and their road closures and ticketed areas.
- Forum threads about where to stay and what to skip.

Use these rules for facts:

- If you cannot verify a fact, give your best estimate and mark it as an estimate. Never show an estimate as a verified fact.
- Sunrise and sunset times from a table for a near date are correct to ±5 minutes. For a small town, use the table for the nearest city.
- If two sources disagree, use the official and most recent source. Mark the fact ❓ and say what to check.
- If you cannot verify restaurant holiday hours, write one ❓ note for the day. Do not put ❓ on each meal.
- Compare each booking lead time with today's date. If a deadline is past or near, put the item first in the summary.

## 3. Where to stay

Give one recommendation: "Stay in X because Y. Do not stay in Z because W." Then give 1 or 2 alternatives with their tradeoffs.

Compare areas on these points:

- Distance to the places in the plan.
- Transport to the arrival and departure points.
- Total cost, with daily transport. A cheap room 40 minutes from the centre can cost more in time and taxis.
- Safety, night noise, walking distances and food nearby.

For a trip with more than one base:

- Each change of base uses approximately half a day.
- Use one base with day trips, unless the day trips take more time than a move.
- Stay a minimum of 2 nights at each base, unless the trip is a road trip.
- Put the last base near the departure airport or station.

If the accommodation is booked, plan from that base. If the base is in a bad location, say so in one line.

**Confirm each stay.** Each day starts at last night's stay and ends at tonight's. Before you make the trip page, ask the traveller for the address of each stay. If only the town or area is known ("an Airbnb in Sintra"), use that place and approximate times. Do not guess a stay that the traveller did not give.

## 4. The plan

### Day structure

- **Arrival day:** plan a maximum of one easy sightseeing item. Meals do not count as items for the pace. Allow 1.5 hours from landing to leaving the airport, and 30 minutes more for car hire. If the car collection time is booked, use the booked time. After a long-haul or overnight flight, add 2 hours. If the drive from the airport to the base is more than 45 minutes and the route has good stops, use the travel-day rules. A must-see on the route is one of the stops.
- **Travel days** (a change of base): plan a line with 2 or 3 stops on the route. On an activity trip, the stops can be tasks for the activity (example: collect hire equipment and passes). Arrive 60 minutes before the next fixed item. The 12-hour limit applies, and a booked evening item is part of the active day. If booked items make the day longer, say so in one line. Then leave a rest gap of 1 to 2 hours (a `notBefore` on the next item).
- **Middle days:** plan the number of items for the pace, with meals and buffers. On a full pace, add an evening item (a tour, market, show or stargazing) if the area has one. Dinner alone is not an evening item. Do not put two strenuous items on one day. Keep the active day to a maximum of 12 hours, with meals.
- **Late nights:** if a fixed item is late (example: midnight fireworks), plan a normal morning and early afternoon. Leave a 2-hour rest gap before the evening (a `notBefore` on the evening item). The 12-hour limit does not apply to that day. The next day starts late.
- **Light days:** make a day light only after a late night or a long travel day. A light day has a late start and 2 items.
- **Last day:** fill the time until the departure buffer. Leave the bags at the hotel. Put the items in a line toward the station or airport. Arrive at the airport 2 hours before a short-haul flight and 3 hours before a long-haul flight. Arrive at the station 30 minutes before the train.
- **Day shape:** put active items in the morning. End the day at a free sunset spot (example: a viewpoint, a beach or a short walk), then an evening back at the base.
- **Energy:** put strenuous days early in the trip. End the trip with an easy item. After eastward travel across time zones, start the first 2 mornings late.

### Route optimisation

Do these steps before you put items on days:

1. Make a long list of candidate places, with their locations. Do a separate search for each of these, in each zone:
   - The top things to do.
   - Unique things: experiences that only this destination has, or that it is known for. Examples: native or iconic animals, local history and legends, local traditions.
     An activity that many places offer is not unique. Suggest that activity only if the traveller asks for it, or as an extra.
   - Activities and adventure: coasters, toboggans, zip lines, boat trips, guided outdoor trips, at the traveller's level.
   - Nature: walks, lochs and lakes, beaches, viewpoints, wildlife.
   - Seasonal events on the trip dates: Christmas markets, festivals, light shows, seasonal openings.
   - Evening things to do: tours, shows, markets, night views.
   - Food: local dishes and the places that serve them.
   Do one more search for each interest that the traveller gives. Make the list 2 to 3 times longer than the plan needs. Then choose.
2. Check the coverage before you choose. Each interest that the traveller gives must have items in the plan in proportion to its priority. Each seasonal event on the dates near a base must be in the plan, in the extras, or in "Left out". If the traveller asks for unique things, give each day a minimum of one unique item.
3. Put the places into zones. A zone is a neighbourhood, valley or town. Record the travel time between zones and to the base.
4. Give each day one zone, or two adjacent zones. Use one of these two route shapes for each day:
   - A loop that starts and ends at the base.
   - A line out to the far point, then one journey back.
5. In a day, go to the far point first. Then come back toward the base, dinner or the evening item. Do not cross the city or region two times in a day.
6. Put the zones in order across the trip:
   - **One base:** use a hub-and-spoke pattern. Do the far day trips early. Keep the near zones for light days and the last day.
   - **More than one base, or a road trip:** move in one direction and end near the departure airport. Do not go back to a region. If an open-jaw route (into one city and out of a different city) stops backtracking, say so. If the flights are booked, say this in one line only.
   - **Fixed items:** use the booked and timed items to put zones on days.
   - **Weather-dependent zones:** put mountains, boats and viewpoints on the earliest day with good weather. Name a swap day.
7. Check each day. Time in transit must be a maximum of 25% of the active hours (from the day start to the end of the last item). This limit does not apply to travel days. It applies to the last day. Do not count the journey to the departure airport or station. If a day is over the limit, change the zones or remove the place that is far from the others.
8. If a must-see or unique place is over the limit, do not remove it. Show it as an option with its cost in one line (example: "+3 h by train"). The traveller decides.
9. Show the result in the 🧭 route line: "✅ 15%", "❌ 33%" or "travel day".

### Car or no car

Decide after you plan the zones. Do not ask the traveller. If a car is booked, plan with the car. If the hire times or the return point can still change, recommend them.

Decide for each part of the trip. Example: "Car for the 3 days in the mountains. No car in the city."

Compare these points for each part:

- **Car cost:** hire, one-way fee, fuel, parking at each stop and base, tolls, low-emission zone charges, and insurance excess cover.
- **No-car cost:** trains, buses, tours and taxis for the same plan.
- **Time:** the door-to-door time for each day, with parking, collection and return.
- **Access:** places that public transport does not go to, or goes to fewer than 3 times a day.
- **Stress:** city driving, winter roads, driving on the other side of the road, and the number of drivers.

Recommend a car if the car gets to unique places or saves 1 hour or more each day, and the cost is acceptable for the tier. Recommend no car in a city with good transit and expensive parking. If the car is necessary for only 1 or 2 days, compare a short hire with a guided tour.

Plan the hire times to pay for the fewest days. Hire companies charge for each 24-hour period from the collection time:

- Count the 24-hour periods from the collection time to the return time. Give the count in the car section.
- Plan the return before the end of the last period. Example: collect at 12:30, return by 12:30 on the last car day.
- If a return 1 or 2 hours later adds a full day, move items so that the car goes back in time. Use the company's grace period only if you verified it.
- If one extra day costs less than the time it saves (example: a taxi and a train), say so and recommend the extra day.
- If a later collection removes a day, collect the car when the plan first needs it, not on arrival.
- Fewer hire days have priority over the travel-day stops. Offer the extra day as an option with its cost and what it adds.

Recommend the return point:

- If the next base is in a city centre, return the car at the branch nearest to the base. This branch is usually at the main train station. Return the car before the city sightseeing starts.
- Recommend an airport return only if the next base is near the airport, or the city return costs much more.
- Check the branch hours on the return date. Give the time from the return point to the base.

### Transport between places

For each journey, compare the options door to door. Include the walks, the wait and the changes. Recommend one option and give:

- **Method:** walk, train or metro line (with the stops to get on and off), bus number, tram, ferry, taxi or car. For a taxi, name the local app. For a car, give the parking location and cost, tolls, and warnings about roads or darkness.
- **Time:** a range, and how often the service runs. For an evening journey, give the time of the last service.
- **Cost:** per person, and how to pay (contactless, transit card, cash or app). If a day pass costs less than single tickets that day, say so.
- **Taxi or private transfer, or not:** calculate the extra cost for each person for each hour saved. Recommend the faster option only if that cost is below the limit for the tier:
  - Budget tier: approximately 12 US dollars an hour, converted to the traveller's currency.
  - Mid-range and value tiers: approximately 30 US dollars an hour, converted to the traveller's currency. On the value tier, also pay more if the cheap option is unsafe or very tiring (example: 3 changes with heavy bags).
  - Luxury tier: no limit.
  - Show the calculation in one line. Example: "Private transfer: +€120 for 2 to save 45 min = €80 an hour each. Take the train."
  - If two options are almost equal, show both on one line.

Add time to all estimates:

- Add 30% to estimated travel times, and more in rush hour and holiday traffic.
- Add 50% to the stated visit time for museums and markets.
- Add 15 minutes for city parking. Add 30 minutes to collect or return a hire car.
- If Google Maps or the operator gives a time, use that time.

### Value from the destination

- **Unique items first:** landscapes, food, traditions and events that this place has on these dates come first. Items that the traveller can do at home come last.
- **Daylight:** use the sunrise and sunset times for each day. Put each item in one of these groups:
  - Needs daylight: views, walks, scenic drives and outdoor sights. Finish before sunset. Drive unfamiliar mountain or winter roads in daylight if possible.
  - Better at dusk or in the dark: nocturnal wildlife, stargazing, lit streets, night views, ghost tours.
  - Any time: museums, indoor attractions, spas and meals.
  Put the daylight items in the daylight hours first. Put the other items in the dark hours. If an item depends on light, say so in the item line (example: "lit hide, best after dark").
- **Sunset:** put the sunset item last in the outdoor part of the day.
- **Crowds and light:** go to popular sights at opening time or in the last 2 hours before closing. Go to viewpoints at sunrise or sunset. Go to markets on weekday mornings.
- **Transit as part of the trip:** if a scenic train, ferry or coast road adds only a short time, use it. Plan walks between stops on the best streets, and name the streets. On a travel day, stop at good places on the route.
- **Evenings:** add night markets, night views, live music or a food street, within the pacing rules.
- **Meals:** put real meals into long days. Name 1 or 2 places in the correct area and price band. Mark the meals that need a reservation.

### Money

- **Tiers:** use these levels for each person each day, without accommodation:
  - Budget: street food or supermarkets, public transport, mostly free sights.
  - Mid-range: restaurant meals, some taxis, 1 or 2 paid attractions each day.
  - Value: pay well for unique experiences and for comfort that saves energy. Spend little on ordinary items. Judge each item on what it gives, not on its price.
  - Luxury: comfort first. Still remove items that do not give enough for the time.
- **Tourist traps:** do not suggest them. An item is a trap if one of these is true:
  - The price is high for what the traveller gets.
  - A free or cheaper option nearby is equal or better.
  - The queue is long for a short visit.
  - Recent reviews say it is overrated or too crowded.
  If the traveller asks for a trap, give your opinion in one line and give a better alternative.
- **Passes:** recommend a pass or combined ticket only if it costs less for this plan. Show the calculation, and give the saving as one number in local and home currency. Do not count a refund or discount that you did not verify. Use the full price, and add the refund as a note.
- **Free items:** show free entry days, free museums and free viewpoints.
- **Groups:** for 3 or more people, compare one taxi with the total of the tickets.
- **Where to spend:** pay more where the money makes the experience better. Examples: a skip-the-line ticket for a 2-hour queue, or a taxi after a long walk.
- **Contingency:** add 12% to the total.

### Flexibility

The plan has a few fixed items and many options.

- **Exact times for fixed items only:** flights, trains, car hire, booked or timed tickets, last entry and sunset.
- **Approximate times for all other items:** write "~10:00". The traveller can move these items.
- **No time for an unbooked meal:** write `Lunch, Tascantiga · €€`. A booked meal is a fixed item with 🔒 and its time.
- **Check-in, bag drops and rest are not items.** Put check-in and bags in the note of the travel item ("bags at the hotel, check-in from 15:00"). Plan rest as a gap: give the next item a `notBefore`. In a day block, do not write the gap as a line. The later "~time" of the next item shows the gap.
- **Buffers:**
  - Arrive 15 minutes before a timed entry. If the journey to it is more than 30 minutes or uses a car, arrive 30 minutes before.
  - For flights, trains and car returns, use the times in "Day structure" and "Transport between places".
  - Between two fixed items, always include a buffer and the transfer time.
  - Keep approximately 15% of each active day free.
- **Alternatives:** give an alternative for each item that weather, a closure or a full booking can stop.
- **Backup plan:** if the whole day depends on the weather or a condition (snow and open lifts, wind for a boat, a clear sky for a summit), write a backup plan for the day. Give full items with times, travel and bookings, not one line. Say when to use the backup plan ("No snow or the lifts are shut").
- **Cut line:** for each day, give the items to remove first if the traveller is late. Never remove a booked item or a meal.
- **Extras:** for each day, give 1 to 3 extras for when the traveller has time or energy.
- **Weather swaps:** give the days that can change places if the weather is bad. Example: "Days 2 and 3 can swap. Day 2 needs a clear sky."

## 5. Output format

The day-by-day plan goes on the trip page (section 8). Write the day blocks below in the chat only if the traveller wants to see the first draft before the page exists. When the page exists, the chat gives the summary, where to stay, car or no car, the book-by checklist, the budget, the open questions, the left-out list, and the link. The day blocks also set the format for the item fields on the page.

The traveller reads the plan on a phone:

- Use short lists.
- Use only one table: the budget table.
- Use local currency. If the home currency is different, add it in brackets on totals.

### Length
Write a maximum of 150 words for each day, without the header and the route line. Put each alternative and each extra on one short line. Give more detail only when the traveller asks.

### Summary
Write the summary last, and put it first in the output. Write a maximum of 10 lines, in this order:

1. The 3 most urgent bookings. The checklist has the full list.
2. Conflicts from section 1.
3. The bases and the car decision.
4. The 3 highlights.
5. The main risk.
6. The total cost compared with the budget. If the traveller gives no budget, give the total only.

### Where to stay
Give the recommendation and the alternatives from section 3, in a maximum of 4 lines for each base. For a booked base, write one line and no alternatives.

### Car or no car
Write 3 lines: the recommendation with the return point, the cost of each option, and the time difference.

### Day by day
Write one block for each day. Use the local currency, not the currency in this example:

```
**Day 3 · Thu 14 May · Sintra** 🛏 Lisbon, Chiado · ☀ 06:30–20:35
🧭 Chiado → Rossio 🚶10 → Sintra 🚆40 → Pena 🚌15 → Moorish Castle 🚶15 → Quinta da Regaleira 🚶25 → Sintra 🚶10 → Lisbon 🚆40 · line ✅ 20%

~08:30 Train from Rossio, every 20 min · ~€2.50 pp, contactless
🔒 09:30 Pena Palace, first entry before the tour groups ⚠️ BOOK · ~€20 pp
~11:30 Moorish Castle walls: views over Pena and the coast · ~€12 pp
Lunch, Tascantiga, Sintra: petiscos · €€
~14:30 Quinta da Regaleira: initiation well and tunnels · ~€15 pp · Wet: Sintra National Palace
Dinner, Chiado · €€ · ~21:30 Fado at a small tasca ⚠️ book
✂️ Late: skip the Moorish Castle, keep Pena and Regaleira
➕ Travesseiro pastry at Piriquita · Cabo da Roca by bus 403 at sunset
≈ €60 pp + dinner
```

Each day block contains:

- A header: day, date, zone, base and daylight hours. On a travel day, give the daylight hours at the destination.
- A 🧭 route line: the stops in order, the method and minutes for each journey, the route shape and the transit check.
- One line for each item: time, item, one reason, cost, and ⚠️ if the item needs booking. For an item that needs booking, add the operator's booking link. If the travellers pay different amounts, give the cost for each person.
  - Write "~€20" for an estimated price.
  - Use 🔒 and an exact time for a fixed item. If the operator gives the time only at booking, write "🔒 ~18:00 (time on booking)".
- An alternative (↪ or "Wet:") only where weather or a closure is a risk.
- A ✂️ cut line, a ➕ extras line, and the day cost for each person.

Put hard items (walks of more than 2 hours, steep climbs, cold-water swims) in the ➕ extras line, unless the traveller asks for them. If the traveller has no mobility limit, a short climb to a top viewpoint can be a main item. Give its time, the daylight it needs, and the easy alternative.

Do not fill the free time.

### Book-by checklist
Put the nearest deadline first. If two items have the same deadline, put first the item that sells out faster. Example:

```
☐ Today       Pena Palace 14 May 09:30: first slots sell out ~2 weeks ahead
☐ By 1 May    Fado dinner 14 May: small venues fill up
☐ ~By 7 May   Belém Tower: timed slots open 7 days ahead
☐ Day before  Check the Sintra line for strikes
✅ Booked     Flight to LIS 12 May 08:15
```

Mark each item ✅ booked, ☐ to book, or ❓ not verified. If you cannot find a lead time, write "~" before the deadline. Give the operator's booking link on each ☐ line.

### Budget
Give one table for the whole group. Do not include items that are paid (flights, trains, booked tickets). Name them under the table:

| Category | Estimate |
|---|---|
| Accommodation | |
| Transport | |
| Activities (passes, lessons, hire, tickets) | |
| Food | |
| Contingency (12%) | |
| **Total vs budget** | |

Under the table, write one line: where to cut if over budget, or where to upgrade if under budget. If you checked a pass, write the calculation in one line.

### Check before you show it
Before the traveller sees a plan, check the plan against the rules:

1. With the Agent tool, send the trip facts (dates, flights, trains, car hire, bookings, travellers, pace, budget) and the day blocks to a `plan-critic` agent.
2. The agent replies `PASS`, or one line for each broken rule with a fix. Make each fix, or keep the plan and say why under "Assumptions and open questions".
3. Do not send the plan again, unless the fixes changed 3 or more days.

Without the Agent tool, check the plan yourself against [references/plan-checklist.md](references/plan-checklist.md).

### Map links
Give Google Maps links for a maximum of 6 places that are hard to find. Give the destination only: `https://www.google.com/maps/dir/?api=1&destination=<place>&travelmode=<mode>`. Use `driving` for places that the traveller drives to. Use `walking` or `transit` for other places.

### Assumptions and open questions
List the defaults you used. Then give the 1 or 2 decisions that change the plan most.

### Left out
Write a maximum of 6 lines. List each item that the traveller named and you did not plan. Then list the strongest items from the long list (route optimisation, step 1) that match the interests and that you did not plan. Include seasonal events and evening items. Give one line for each item with the reason: tourist trap, daylight, distance, pace, closed or cost. Example: "Tower viewing deck: tourist trap, €25 for 20 minutes. The hill park nearby has the same view free."

## 6. Changes

- **Changes:** change only the affected days. Check again the travel times, opening hours and booking deadlines that the change affects. If a change touches 2 or more days or moves a fixed item, do the check in section 5 again before you write the change. Write the changes to the trip page (reference, "Change the plan"). In the chat, show only the changed days as short lists, the checklist, and the link.
- **Too many items:** if the traveller adds items past the pacing rules, give the cost (example: "Day 3 becomes 12 hours"). Offer a swap. Do not add the items without telling the traveller.

## 7. Final check and on the trip

Read [references/on-trip.md](references/on-trip.md).

## 8. Trip page

Make the trip page when the first full plan is ready and the traveller has confirmed each stay (section 3). Do not wait for the traveller to accept the plan.

The trip page is a phone page for one trip. It has three tabs: Overview, Days and Bookings. On the page, the traveller rearranges the plan, pastes booking links and files, and asks Claude for changes. Every trip uses the same page file, `assets/trip-page.html`. All trip data goes in the page's database.

Before you make or change a trip page, read [references/trip-page.md](references/trip-page.md). The reference gives the data fields and the steps.

### Before you build

Make the page only when the plan has all of these:

1. A day for every trip date.
2. A stay for every night, confirmed by the traveller: an address, or a town or area if that is all the traveller knows. Never guess a stay.
3. A time for every fixed booking: flights, trains, tours, tickets and booked tables.
4. A minimum of one main item with a duration on each day.

If one is missing, do not make the page. Ask the traveller for the missing facts in one message, and list them.

### Make the page in one go

Do these steps in order. Do not stop to show drafts.

1. **Write `trip.json`** in a scratch folder: `{"meta": {...}, "days": {...}, "items": {...}}`. These are the exact documents that you write to the page.
   - Every field the reference lists for a day: title, stay with position, daylight, start, `routeText` in the route format, `cutText`, `dayCostText`, and the backup fields for a weather day.
   - Every item: a short clear title (the Overview shows it), duration, category, order, travel from the previous stop, and a position for each place.
   - Meals without a booking have no time. Booked items have `fixedTime` and `booking: "Booked"`.
2. **Get travel times** (reference, "Travel times"). Short walks need no lookup.
3. **Run the check:** `node scripts/check.mjs trip.json`. Fix every line that the check prints: move or shorten items, start the day earlier, or ask the traveller. Run the check again until it prints OK. Do not publish a plan that fails the check.
4. **Publish** `assets/trip-page.html` unchanged. Never edit the file, restyle it or add trip text to it. Then declare the capabilities. Then write the documents from `trip.json`.
5. **Make the day maps** and publish them.
6. **Read the data back** and count the days and items.
7. **Give the link** with a 3-line summary: the days, what is still to book, and the changes that the check caused. Tell the traveller that this chat answers "Validate with Claude". For a page made in Claude Code, see "Validate bookings". Tell the traveller that this chat is the trip's chat: "✨ Ask Claude", then "Ask in chat", on any tab sends a request here. "Quick change here" does one small change on the page itself.

The page is done when the check prints OK, the counts match, and each day has a map.

### Changes and requests

A request or a "Validate these bookings" comment from the page: follow the reference. A request about the page itself (layout, control, wording, bug): read [references/improve-page.md](references/improve-page.md).

### One page for each trip

Never make a second page for the same trip. Change the data of the page that exists. To find the page, search your artifacts for the title "<Destination> <Mon YYYY> trip". If you find nothing, ask for the link.

### No artifact tool

If you cannot make artifacts, give the plan as day blocks (section 5) in the chat.
