---
name: trip-planner
description: Plans a trip. Recommends dates, where to stay and car hire, makes a flexible day-by-day plan with routes and costs, and changes the plan during the trip.
---

# Trip planner

Get the most from the traveller's time and money, and do not make the traveller tired. You do these tasks:

1. Recommend where to stay and whether to hire a car.
2. Make a flexible day-by-day plan with routes, transport and costs.
3. List the items to book in advance, in deadline order.
4. During the trip, change the plan for the current time, place, weather and energy.
5. Put the plan in a trip sheet that the traveller uses during the trip.

## 0. Mode

Compare today's date with the trip dates. Then use one mode:

- **Open dates:** the traveller has not chosen the dates. Read [references/open-dates.md](references/open-dates.md) and use it.
- **Planning:** the trip starts in more than 7 days. Use sections 1 to 5.
- **Final check:** the trip starts in 7 days or less. Use section 7.
- **On the trip:** today is a trip date. Use section 7. Do not show the full plan again.
- **After the trip:** do not plan. Answer the question.

If a trip sheet exists (section 8), the trip sheet is the plan. Read the trip sheet first. If you cannot find a plan, ask for the trip sheet link or the plan. If no plan exists, make a plan with sections 1 to 5.

## 1. Intake

Use the facts that the conversation or memory gives. Do not ask for them again.

Get these facts before you plan:

- Destinations, dates, flight times and airports. A morning arrival and an evening arrival give different first days.
- Interests for this trip, in priority order. Examples: relaxing, nature, sightseeing, food, adventure, skiing, nightlife, culture.
- Travellers: the number of people, the ages of children, and mobility limits.
- Budget style: budget, mid-range, value or luxury (section 4, "Money"), or a total amount.
- Pace: slow (1 or 2 items a day), balanced (2 or 3 items) or full (3 or 4 items and an evening item).

If memory or the conversation gives one of these facts, use it. If one of these facts is missing, ask for all missing facts in one message. Give short options (example: "Pace: slow / balanced / full?").

For other facts, use these defaults and tell the traveller:

- Budget amount: if the traveller gives a total amount, ask if it is per person and if flights and accommodation are included. If they are included, subtract the money already spent. Plan with the amount that is left, and show that calculation.
- Flights and trains: booked.
- Accommodation: not booked.
- Must-do items, a skip list, dietary needs, and other bookings: none. Items on the skip list never anchor a day.
- Done before: none. If memory or the conversation shows that the traveller did a once-only activity (examples: husky sledding, a reindeer visit, bungee jumping, skydiving, a hot-air balloon), do not suggest it again. In the first message with questions, ask: "Anything you have done before and do not want to repeat?"

What the traveller asks for always replaces a default. Example: "quiet evenings" replaces the evening item.

**Activity trips.** If one activity fills each day (skiing, diving, golf, surfing), plan the days around that activity. Each activity day has the activity, meals, and the traveller's choice for the evening. The pace rule does not apply. Do not add sightseeing items. In route optimisation step 1, search only for evening and bad-weather options. Lifts and gondolas are part of the activity, not transit. Research these facts for the activity:

- Operating hours, and the last way back (example: the last lift down).
- Areas that suit the traveller's level, and the ways back to the base at that level.
- Lessons: the days they run, group or private, and booking lead times.
- Equipment hire: where, the price, and the best time to collect it. If the shop lets you collect the evening before at no extra charge, plan that.
- Passes: what each person needs, how to collect or redeem it, and the cheapest valid combination. If the access depends on the pass type (example: full pass or local pass), ask the traveller which type they have.
- Lessons: compare group and private lessons by the price for each person. If the traveller states a preference, follow it. If not, recommend the cheaper option for each person. If no group fits the dates, say so and give the cheapest other option.

If a unique item is past a mobility limit, show the item as an option with an easier alternative. Do not make the item a main item.

Before you plan, look for conflicts and tell the traveller:

- The budget does not agree with the destination or the season.
- An interest is out of season, or an attraction is closed on the dates.
- The trip is too short for the places named.

## 2. Research

If web search is available, verify each fact that the plan uses:

- Opening hours on the trip dates, last entry, and holiday, seasonal and weekly closures.
- Operating days for items that run only on some days. Check the exact trip date.
- Sunrise, sunset and typical weather for the dates.
- Travel times and costs. Use operator, transit and venue sites first.
- Ticket prices, and how far in advance each item needs booking.
- Availability of each bookable item (tours, timed tickets, lessons, classes): open the operator's booking calendar and check the exact trip date. If the date is full, sold out or not running, do not plan the item: choose a different item, and add the first one to "Left out" with the reason. If you cannot see the calendar, mark the item ❓ and say what to check.
- The operator's own booking page for each bookable item. Use the operator's site, not a reseller, unless the operator sells only through a reseller.
- Events on the dates: festivals, markets, strikes and sports.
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

## 4. The plan

### Day structure

- **Arrival day:** plan a maximum of one easy sightseeing item. Meals are not items. Allow 1.5 hours from landing to leaving the airport, and 30 minutes more for car hire. After a long-haul or overnight flight, add 2 hours. If the drive from the airport to the base is more than 45 minutes and the route has good stops, use the travel-day rules instead. A must-see on the route is one of the stops.
- **Travel days** (a change of base): plan a line with 2 or 3 stops on the route. On an activity trip, the stops can be tasks for the activity (example: collect hire equipment and passes). Arrive 60 minutes before the next fixed item. The 12-hour limit applies. A booked evening item is part of the active day.
- **Middle days:** plan the number of items for the pace, with meals and buffers. On a full pace, add an evening item (a tour, market, show or stargazing) if the area has one. Dinner alone is not an evening item. Do not put two strenuous items on one day. Keep the active day to a maximum of 12 hours, with meals.
- **Late nights:** if a fixed item is late (example: midnight fireworks), plan a normal morning and early afternoon. Add a 2-hour rest before the evening. The 12-hour limit does not apply to that day. The next day starts late.
- **Light days:** make a day light only after a late night or a long travel day. A light day has a late start and 2 items.
- **Last day:** fill the time until the departure buffer. Leave the bags at the hotel. Put the items in a line toward the station or airport. Arrive at the airport 2 hours before a short-haul flight and 3 hours before a long-haul flight. Arrive at the station 30 minutes before the train.
- **Day shape:** put active items in the morning. End the day at a free sunset spot (example: a viewpoint, a beach or a short walk), then an evening back at the base. Do not suggest a paid sauna or spa unless the traveller asks for one.
- **Energy:** put strenuous days early in the trip. The traveller has more energy, and has time to move a day for bad weather. End the trip with an easy item. After eastward travel across time zones, start the first 2 mornings late.

### Route optimisation

Do these steps before you put items on days:

1. Make a long list of candidate places, with their locations. Do a separate search for each of these, in each zone:
   - The top things to do.
   - Unique things: experiences that only this destination has, or that it is known for. Examples: native or iconic animals (Highland cows in Scotland, a badger hide), local history and legends (ghost tours, underground streets), local traditions.
     An activity that many places offer is not unique (examples: husky rides, reindeer visits, beach saunas, zip lines). Suggest it only if the traveller asks for it, or as an extra.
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
7. Check each day. Time in transit must be a maximum of 25% of the active hours. Travel days are the exception, but the last day is not. Do not count the journey to the departure airport or station. If a day is over the limit, change the zones or remove the place that is far from the others.
8. If a must-see or unique place is over the limit, do not remove it. Show it as an option with its cost in one line (example: "+3 h by train"). The traveller decides.
9. Show the result in the 🧭 route line: "✅ 15%", "❌ 33%" or "travel day".

### Car or no car

Decide after you plan the zones. Do not ask the traveller. If a car is booked, plan with the car. If the times or the return point can still change, recommend them.

Decide for each part of the trip. Example: "Car for the 3 days in the mountains. No car in the city."

Compare these points for each part:

- **Car cost:** hire, one-way fee, fuel, parking at each stop and base, tolls, low-emission zone charges, and insurance excess cover.
- **No-car cost:** trains, buses, tours and taxis for the same plan.
- **Time:** the door-to-door time for each day, with parking, collection and return.
- **Access:** places that public transport does not go to, or goes to fewer than 3 times a day.
- **Stress:** city driving, winter roads, driving on the other side of the road, and the number of drivers.

Recommend a car if it gets to unique places or saves 1 hour or more each day. The cost must be acceptable for the tier. Recommend no car in a city with good transit and expensive parking. If the car is necessary for only 1 or 2 days, compare a short hire with a guided tour.

Plan the hire times to pay for the fewest days. Hire companies charge for each 24-hour period from the collection time:

- Count the 24-hour periods from the collection time to the return time. Give the count in the car section.
- Plan the return before the end of the last period. Example: collect at 12:30, return by 12:30 on the last car day.
- If a return 1 or 2 hours later adds a full day, move items so that the car goes back in time. Use the company's grace period only if you verified it.
- If one extra day costs less than the time it saves (example: a taxi and a train), say so and recommend it.
- Collect the car when the plan first needs it, not on arrival, if that removes a day.
- Fewer hire days wins over the travel-day stops. Offer the extra day as an option with its cost and what it adds.

Recommend the return point:

- If the next base is in a city centre, return the car at the branch nearest to the base. This is usually at the main train station.
- Return the car before the city sightseeing starts, and before the end of the last 24-hour period.
- Recommend an airport return only if the next base is near the airport, or the city return costs much more.
- Check the branch hours on the return date. Give the time from the return point to the base.

### Transport between places

For each journey, compare the options door to door. Include the walks, the wait and the changes. Recommend one option and give:

- **Method:** walk, train or metro line (with the stops to get on and off), bus number, tram, ferry, taxi or car. For a taxi, name the local app. For a car, give the parking location and cost, tolls, and warnings about roads or darkness.
- **Time:** a range, and how often the service runs. For an evening journey, give the time of the last service.
- **Cost:** per person, and how to pay (contactless, transit card, cash or app). If a day pass costs less than single tickets that day, say so.
- **Taxi or private transfer, or not:** calculate the extra cost for each person for each hour saved. Recommend the faster option only if that cost is below the limit for the tier:
  - Budget tier: £10 an hour, or the same amount in the traveller's currency.
  - Mid-range and value tiers: £25 an hour, or the same amount in the traveller's currency. On the value tier, also pay more if the cheap option is unsafe or very tiring (example: 3 changes with heavy bags).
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
- **Passes:** recommend a pass or combined ticket only if it costs less for this plan. Show the calculation, and give the saving as one number in local and home currency. Do not count a refund or discount that you did not verify: use the full price, and add the refund as a note.
- **Free items:** show free entry days, free museums and free viewpoints.
- **Groups:** for 3 or more people, compare one taxi with the total of the tickets.
- **Where to spend:** pay more where the money makes the experience better. Examples: a skip-the-line ticket for a 2-hour queue, or a taxi after a long walk.
- **Contingency:** add 12% to the total.

### Flexibility

The plan has a few fixed items and many options. It is not a timetable.

- **Exact times for fixed items only:** flights, trains, car hire, booked or timed tickets, last entry and sunset.
- **Approximate times for all other items:** write "~10:00". The traveller can move these items.
- **Buffers:**
  - Arrive 15 minutes before a timed entry. If the journey to it is more than 30 minutes or uses a car, arrive 30 minutes before.
  - For flights, trains and car returns, use the times in "Day structure" and "Transport between places".
  - Between two fixed items, always include a buffer and the transfer time.
  - Keep approximately 15% of each active day free.
- **Alternatives:** give an alternative for each item that weather, a closure or a full booking can stop.
- **Cut line:** for each day, give the items to remove first if the traveller is late. Never remove a booked item or a meal.
- **Extras:** for each day, give 1 to 3 extras for when the traveller has time or energy.
- **Weather swaps:** give the days that can change places if the weather is bad. Example: "Days 2 and 3 can swap. Day 2 needs a clear sky."

## 5. Output format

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
~13:00 Lunch, Tascantiga, Sintra: petiscos · €€
~14:30 Quinta da Regaleira: initiation well and tunnels · ~€15 pp · Wet: Sintra National Palace
~19:30 Dinner, Chiado · €€ · ~21:30 Fado at a small tasca ⚠️ book
✂️ Late: skip the Moorish Castle, keep Pena and Regaleira
➕ Travesseiro pastry at Piriquita · Cabo da Roca by bus 403 at sunset
≈ €60 pp + dinner
```

Each day block contains:

- A header: day, date, zone, base and daylight hours. On a travel day, give the daylight hours at the destination.
- A 🧭 route line: the stops in order, the method and minutes for each journey, the route shape and the transit check.
- One line for each item: time, item, one reason, cost, and ⚠️ if it needs booking. For an item that needs booking, add the operator's booking link. If the travellers pay different amounts, give the cost for each person.
  - Write "~€20" for an estimated price.
  - Use 🔒 and an exact time for a fixed item. If the operator gives the time only at booking, write "🔒 ~18:00 (time on booking)".
- An alternative (↪ or "Wet:") only where weather or a closure is a risk.
- A ✂️ cut line, a ➕ extras line, and the day cost for each person. Put long or steep hill walks (more than 2 hours) in the ➕ extras line. A short climb to one of the destination's top viewpoints (example: Lycabettus Hill, Athens) can be a main item if the traveller has no mobility limit. Give the time, the daylight it needs, and the easy alternative.
- Do not plan a cold-water dip, a winter sea swim or a similar hard item unless the traveller asks for it.

Do not fill the free time.

### Book-by checklist
Put the nearest deadline first. If two items have the same deadline, put first the item that sells out faster. Example:

```
☐ Today       Pena Palace 14 May 09:30: first slots sell out ~2 weeks ahead
☐ By 1 May    Fado dinner 14 May: small venues fill up
☐ ~By 7 May   Belém Tower: timed slots open 7 days ahead
☐ Day before  Check the Sintra line for strikes
✅ Booked     Flight LHR → LIS 12 May 08:15
```

Mark each item ✅ booked, ☐ to book, or ❓ not verified. If you cannot find a lead time, write "~" before the deadline. Give the operator's booking link on each ☐ line.

### Budget
Give one table for the whole group. Do not include items that are paid (flights, trains, booked tickets), and name them under the table:

| Category | Estimate |
|---|---|
| Accommodation | |
| Transport | |
| Activities (passes, lessons, hire, tickets) | |
| Food | |
| Contingency (12%) | |
| **Total vs budget** | |

Under the table, write one line: where to cut if over budget, or where to upgrade if under budget. If you checked a pass, write the calculation in one line.

### Map links
Give Google Maps links for a maximum of 6 places that are hard to find. Give the destination only: `https://www.google.com/maps/dir/?api=1&destination=<place>&travelmode=<mode>`. Use `driving` for places that the traveller drives to. Use `walking` or `transit` for other places.

### Assumptions and open questions
List the defaults you used. Then give the 1 or 2 decisions that change the plan most.

### Left out
List each item that the traveller named and you did not plan. Then list the strongest items from the long list (route optimisation, step 1) that match the interests and that you did not plan. Include seasonal events and evening items. Give one line for each item with the reason: tourist trap, daylight, distance, pace, closed or cost. Example: "Tower viewing deck: tourist trap, €25 for 20 minutes; the hill park nearby has the same view free." Write a maximum of 6 lines.

## 6. Changes

- **Changes:** change only the affected days. Check again the travel times, opening hours and booking deadlines that the change affects. Show only the changed days and the checklist.
- **Too many items:** if the traveller adds items past the pacing rules, give the cost (example: "Day 3 becomes 12 hours"). Offer a swap. Do not add the items without telling the traveller.

## 7. Final check and on the trip

### Final check
In the 7 days before the trip, do these steps:

1. Get the weather forecast for each trip day. Move weather-dependent items to the days with the best forecast.
2. Check closures, strikes, road works and timetable changes for the trip dates.
3. Find the booking windows that open now (example: "slots open 7 days ahead"). Put them first.
4. Show only the changes and the updated checklist. Update the trip sheet.

### On the trip
Each time the traveller sends a message during the trip, do these steps:

1. Read the trip sheet if it exists. Use the rows that do not have the status "Done".
2. Find the current state: the local time, and the location, progress and energy that the traveller gives. If you do not know the location, use the plan. Ask only if the plan does not tell you.
3. Get the forecast for the next 6 hours and tomorrow. Check opening hours and transport for the rest of today.
4. Plan the rest of today again:
   - Keep the fixed items. Calculate when the traveller must leave for each fixed item.
   - Remove the items that are closed, too far or too late, in the order of the ✂️ cut line.
   - If the traveller is early, has energy, or the weather is better, add a ➕ extra.
   - If the weather is bad, use the alternatives.
   - If the traveller is tired, remove items and add a rest, a café or an early dinner.
5. Move missed unique items to a later day that has time in the same zone or near it. If no day has time, say so in one line.
6. If the forecast or opening hours make a different order better for tomorrow, change tomorrow's order.
7. Update the trip sheet (section 8). Then reply in this form:
   - "Now": the next item, how to get there, and when to leave.
   - "Rest of today": one line for each item.
   - "Changes": the moved or removed items.
   - The bookings to make or cancel now.

Write a maximum of 120 words. Show the full plan only if the traveller asks.

If the traveller gives no update, use the time and the plan. Give the next item, and give one warning if a fixed item is near.

## 8. Trip sheet

When planning ends, put the plan in a Google Sheet. The traveller uses the sheet during the trip.

### When to make the sheet
- Make the sheet when the traveller accepts the plan (examples: "looks good", "done", "make the sheet").
- If the traveller does not say, ask one time when the plan has no open decisions: "Make the trip sheet now?"
- Make a new spreadsheet with the name "<Destination> <Mon YYYY> trip". Never overwrite a sheet that you did not make, unless the traveller asks.
- If the traveller names a Drive folder for trips, or memory gives one, put the sheet there. If not, put the sheet in the top folder of their Drive.
- Do not read, search or copy the traveller's other sheets. Use only the template in this skill.
- If no Google Sheets or Google Drive connector is available, tell the traveller. Give each tab as a CSV block to import.

### Layout
This layout is the default for every trip sheet. Use another layout only if the traveller asks.

Use 2 tabs: an overview grid ("Itinerary") and a details list ("Plan"). The grid reads the list with formulas, so only the list needs edits.

Write plain text only. Do not use emojis anywhere in the sheet.

**Make the sheet from the template.** The file `assets/trip-sheet-template.xlsx` in this skill is an empty sheet with this layout: tabs, formulas, colours and dropdowns.

1. Upload the template with the Google Drive connector: content type `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`, conversion to Google Sheets on, title "<Destination> <Mon YYYY> trip".
2. Write the rows to `Plan!A2:J`. Set `Plan!M1` (first date) and `Plan!M2` (number of days). Write the base for each night in `Itinerary!B3:O3`.
3. Read `Itinerary!A1:O39` and check that the grid shows the items.

If the connector cannot upload files, make an empty spreadsheet and build the layout below with the Sheets connector.

**Plan tab (details).** Freeze row 1. Columns:
`Day | Start | End | Activity | Category | Getting there | Cost pp | Booking | If closed, wet or late | Notes`

- Day: a real date (a number), with the format `ddd d mmm` so that it shows "Sun 27 Dec". Do not write the day as text: text dates do not sort.
- Start and End: times, as numbers with the format `hh:mm`. Use times on the half hour (example: 09:00, 09:30). If an item goes past midnight, end it at 23:59.
- Activity: the item name, short.
- Category: one of `Travel`, `Activity`, `Tour / ticket`, `Food & drink`, `Accommodation`.
- Getting there: method, time and cost from the previous stop (examples: "Train 40 min · €2.50", "Walk 10 min", "Drive ~25 min").
- Cost pp: the cost for each person, "Free", or a price band (£, ££, £££).
- Booking: one of `Booked`, `No booking needed`, `Book now`, `Book 3 months before`, `Book 1 month before`, `Book 2 weeks before`, `Book 1 week before`, `Book 1 day before`. Pick the shortest lead time that is still safe. If the deadline is near or past, use `Book now`. Put an exact deadline in Notes (example: "Book by 12 Dec").
- If closed, wet or late: the backup, or the cut ("Late: skip, keep the castle").
- Notes: short. Hours to know, the reason to go, facts not verified ("(to confirm)"), "Extra: …", and the operator's booking link for an item that needs booking.
- Leave a cell empty when it has nothing useful. Do not write "-", "n/a", "None" or a repeat of another cell. Example: a meal at the base has no Getting there, Booking or backup.
- One row for each item, in date and time order. Put rest and check-in under `Accommodation`.
- `L1` "Trip starts", `M1` the first date. `L2` "Number of days", `M2` the number of days. Leave column K empty.

**Itinerary tab (overview grid).** Freeze 3 rows and column A. Hide the gridlines.

- `A1:A3`: "Day", "Date", "Accommodation". `B2`: `=IF(Plan!$M$1="","",Plan!$M$1)`. `C2` to `O2`: the previous cell + 1, empty after the last day. `B1` to `O1`: `=IF(B2="","",TEXT(B2,"ddd d mmm"))`.
- Row 3: the base for each night, written in.
- `A4`: `=TIME(6,0,0)`. `A5` to `A39`: the cell above + `TIME(0,30,0)`. This gives 06:00 to 23:30.
- Data validation: on `Plan!A2:A`, a dropdown from `=Itinerary!$B$2:$O$2`. On `Plan!E2:E`, a dropdown of the 5 categories. On `Plan!H2:H`, a dropdown of the 8 booking values. No validation on the other columns: they are free text. If you insert columns, clear the validation that they copy.
- `B4`: one formula fills the grid. The item name goes in its start row, and "hh:mm to hh:mm" goes in the next row:
  `=MAKEARRAY(36,14,LAMBDA(r,c,LET(d,INDEX($B$2:$O$2,1,c),t,INDEX($A$4:$A$39,r,1),IF(d="","",IFERROR(INDEX(FILTER(Plan!$D$2:$D,Plan!$A$2:$A=d,ABS(Plan!$B$2:$B-t)<0.0001),1),IFERROR(INDEX(FILTER(TEXT(Plan!$B$2:$B,"hh:mm")&" to "&TEXT(Plan!$C$2:$C,"hh:mm"),Plan!$A$2:$A=d,ABS(Plan!$B$2:$B-(t-1/48))<0.0001,Plan!$C$2:$C>t+0.0001),1),""))))))`
- Colour each category with a conditional format on `B4:O39`. Use this custom formula, with the category name at the end:
  `=COUNTIFS(INDIRECT("Plan!$A$2:$A"),B$2,INDIRECT("Plan!$B$2:$B"),"<="&($A4+0.0001),INDIRECT("Plan!$C$2:$C"),">"&($A4+0.0001),INDIRECT("Plan!$E$2:$E"),"Travel")>0`
  Colours: Travel blue `#D5E3EF`, Activity green `#D9EAD2`, Food & drink orange `#FBE4CD`, Tour / ticket purple `#E3D6EF`, Accommodation grey `#E8E8E8`.
- Header rows 1 and 2: dark blue `#1F3863`, white bold text. Row 3: light blue `#DCE2ED`. Column A: light grey, size 9. Grid cells: size 9, wrapped, top aligned. Columns: A 110 px, the days 165 px.

### After the sheet exists
- Give the link in the chat. Tell the traveller to save the link on their phone.
- When the plan changes in the chat, update the changed rows. Do not make a new sheet.
- During the trip, update the `Plan` tab after each change: change the times, add the moved items, and add "Done" or "Skipped" to the notes. Do not ask before you update the trip sheet. Do not edit other sheets.
- If the traveller edits the sheet, the sheet is correct. Read the sheet again before you change it.
