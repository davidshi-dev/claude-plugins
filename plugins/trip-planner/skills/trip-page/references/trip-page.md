# Trip page

The trip page is the plan. It is an artifact page that the traveller opens on a phone. The traveller drags items to change the order, moves items to other days, and marks items done. The page calculates the times again after each change. You read and write the same data with your db tools.

The page code is `assets/trip-page.html`. Do not change it for a trip. All trip data goes in the page's database.

## Data

Write the data with your db write action: `db_write` (Claude Code) or `write_db` (the Claude app). Read it with `db_get`, `db_list` or `db_query` (`read_db` in the Claude app). Times are "HH:MM" (24 hours). Dates are "YYYY-MM-DD". Prices are text in local currency.

**`trip/meta`** (one document)

| Field | Meaning |
|---|---|
| `title` | "<Destination> <Mon YYYY> trip" |
| `destination` | Example: "Portugal" |
| `firstDate`, `numDays` | The first trip date and the number of days |
| `currency`, `homeCurrency` | Example: "GBP", "EUR" |
| `travellers` | Short text. Example: "2 adults" |
| `budgetStyle` | The budget style from the plan: "budget", "mid-range", "value" or "luxury". "Ask Claude" on an item uses it |
| `preferences` | One short line of what the traveller likes and avoids. Example: "Picnics over sit-down lunches; no early starts" |

**`days/<YYYY-MM-DD>`** (one document for each day)

| Field | Meaning |
|---|---|
| `title` | The zone or theme of the day. Example: "Sintra" |
| `base`, `baseLat`, `baseLng` | Where the traveller sleeps that night: the address the traveller gave ("Rua das Flores 12, Lisbon"), or the place when only that is known ("Airbnb, Sintra"). And its position, approximate if the address is not known. The day's map and route start at last night's stay and end at tonight's. Leave them out on the last day if the traveller goes home |
| `baseUrl` | The traveller's own booking link for the stay. The traveller pastes it on the Bookings tab, and the page writes it on every night of that stay. Write it only if the traveller gives you the link |
| `baseFiles` | Booking files for the stay that the traveller attached on the page: `[{id, name, type}]`. The page writes them |
| `sunrise`, `sunset` | Daylight at the base. On a travel day, at the destination |
| `start` | When the traveller leaves the base. On the first day, when the traveller arrives (example: landing time). Default "09:00" |
| `routeText` | The route, from last night's stay to tonight's: stops joined by " → ", each stop after the first ending with the way there and the minutes, then " · " and a short note. Ways: 🚗 car, 🚶 walk, 🚕 taxi, 🚆 train, 🚌 bus, 🚇 metro, ⛴ ferry. Example: "Sintra → Pena Palace 🚗10 → Cabo da Roca 🚗25 → Sintra 🚗25 · loop". The page draws it as a line of stops |
| `cutText` | The ✂️ cut line |
| `swapText` | Weather swaps. Example: "Can swap with Wed. Needs a clear sky." |
| `dayCostText` | Example: "≈ €60 pp + dinner" |
| `backupWhen`, `backupStart`, `backupRouteText`, `backupCostText` | For a day with a backup plan: when to use it ("No snow or the lifts are shut"), when its day starts, its 🧭 route line and its day cost |
| `usePlan` | `"backup"` while the traveller has the backup plan on. The page writes it when the traveller switches. Leave it out to show the main plan |
| `updatedBy` | "claude" when you write. The page writes "page" when the traveller changes the day. Then the page shows the route and the day cost as "recheck" |

**`items/<id>`** (one document for each item). Use short ids that do not change, such as `d1-pena`.

| Field | Meaning |
|---|---|
| `day` | The date, or `null` for an idea on the Draft tab |
| `order` | A number. The page sorts each day by it. Leave gaps (10, 20, 30). To put an item between two items, use the number halfway between |
| `kind` | `main`, or `extra` for the ➕ extras of the day |
| `plan` | `"backup"` for an item of the day's backup plan. Leave it out for the main plan. The page shows one plan at a time, with its own times, map and extras |
| `status` | `planned`, `done` or `skipped` |
| `title`, `reason` | The item name, and one reason to go |
| `category` | `Travel`, `Activity`, `Tour / ticket`, `Food & drink` or `Accommodation`. A `Food & drink` item with no `fixedTime` shows no time on the page. Its `durationMin` and `notBefore` still count |
| `durationMin` | Minutes at the item |
| `fixedTime` | "HH:MM", the start of a booked or timed item (🔒). For a deadline ("return the car by 12:30"), set `fixedTime` to the deadline minus the time the item takes (12:00 for a 30-minute return). The page never moves it. If the traveller cannot arrive in time, the page shows a clash. If less than the buffer is left (section 4, "Flexibility"), the page shows "Tight" |
| `notBefore` | "HH:MM" for an item that belongs to a time of day: a meal, a sunset item, an evening item, or an item after planned free time. The item never starts earlier. It starts later if the day runs late |
| `lastStart` | "HH:MM", the last entry. The page shows a warning if the item starts later |
| `travelMin`, `travelMode`, `travelText` | The journey from the previous main item of the day, or from last night's base for the first item. Not for a `Travel` item: its duration is the journey. The page does not check the buffer after a `Travel` item, so end a `Travel` item before a fixed item with the buffer to spare. Mode: `walk`, `transit`, `car` or `taxi`. Text: "Train 40 min · £2.50" |
| `travelFrom` | The id of the item that the journey starts from, or `"base"`. Always write it: the page compares it with the item above to see that the order changed, and then shows the journey as "recheck" |
| `lat`, `lng` | The position. Leave them out for an item with no place (example: dinner at the base). The page shows each placed item on the map |
| `needsDaylight` | `true` for an item that needs daylight (a walk, a viewpoint, a castle ruin). Not for items made for the dark (light trails, fireworks, ghost tours). The page shows "After dark" if the item ends more than 15 minutes after sunset |
| `cost` | The cost for each person, "Free", or a band (£, ££, £££) |
| `booking`, `bookBy`, `bookingUrl` | One of the 8 booking values. An exact deadline as a date, if you know it. The operator's booking link |
| `confirmUrl` | The traveller's own booking link (confirmation, ticket or reservation page). Not the operator's link (`bookingUrl`). The traveller pastes it on the item or on the Bookings tab, and the page sets `booking` to `Booked`. Write it only if the traveller gives you the link |
| `files` | Booking files the traveller attached (screenshots, photos, PDFs): `[{id, name, type}]`. The page writes them and sets `booking` to `Booked`. Do not write them |
| `backup` | The alternative or the cut. Example: "Wet: National Museum" |
| `notes` | Short. Hours to know and facts not verified ("(to confirm)") |
| `updatedBy` | "claude" |

The page has four tabs:

- **Overview:** the whole trip on one page. The stays with their nights, the booking count, and for each day its title, the night's stay, up to 4 highlights (main-plan items, with fixed times, without meals and unbooked travel), "Backup ready" and the number still to book. It comes from the data: keep `title` short and give each item a clear `title`.
- **Days:** the map and the list for one day. A thin row of dates with ‹ › and the map stay at the top; the day's title, base and daylight scroll with the list. Above the first item, a Start button changes when the day starts (read-only pages say "view only"; when no start would change the day, such as a fixed first item, the time shows without a button), with the latest start that keeps every fixed time, last entry and daylight stop, "Not flexible" when there is no slack, or "Already running late". A tap on an item's card zooms the map to its pin and marks the card "Tap again for details"; a second tap opens the item. A tap on a pin scrolls to its card and marks it. The whole-day button (⤢) zooms out and clears the mark. Map labels and place names keep clear of the map's buttons, credit and scale bar. With reduced motion on, the map jumps instead of gliding.
- **Bookings:** the open bookings by deadline, then each stay and each booked item with the traveller's booking link, or a box to paste it. "Validate with Claude" sends the list to you as a comment thread (see the skill, "Validate bookings").
- **Draft:** items with `day: null`, the ideas that are not on a day yet. The traveller adds ideas, and "Ask Claude" adds ideas or puts them on days.

Booking values: `Booked`, `No booking needed`, `Book now`, `Book 3 months before`, `Book 1 month before`, `Book 2 weeks before`, `Book 1 week before`, `Book 1 day before`. The page makes the book-by list from these values.

Leave a field out when it has nothing useful. Do not write "-", "n/a" or "None".

## Make the page

1. Read `assets/trip-page.html`. Publish it as a new artifact. Title: "<Destination> <Mon YYYY> trip". Icon: "map". In Claude Code, publish the file with `publish_files`. In the Claude app, publish the file contents with the Artifact tool.
2. Declare the capabilities `{"db": {}, "user": {}, "sample": {}, "assets": {}, "comments": {}}` on the new artifact. The publish in step 1 warns that the page uses `db` without a declaration: this step is the answer. The default access rules are correct. `sample` gives the page its "Ask Claude to change this day" button. `assets` lets the traveller attach booking files and screenshots. `comments` lets the Validate button send the bookings to you. For a page that exists, declare a new capability before you publish the page code that uses it.
3. Write `trip/meta`, then each `days/…` document, then the items, from the `trip.json` that passed `scripts/check.mjs`. Put many documents in one write call (50 at most), and wait 2 seconds between calls.
4. Read `items` and `days` back. Check that the number of items and days is correct.
5. Make the day maps (below).
6. Give the link. Tell the traveller to save the link on the phone. The budget table stays in the chat and in the export: the page has no budget.

## Day maps

Each day's map shows roads, water, railways, place names and country borders under the pins, and each walking or driving leg follows the real path. The traveller zooms with two fingers, the + and − buttons or a double tap, and can open the map full screen; one finger still scrolls the page. Pins that sit close together join one badge ("4–7"); a tap on it zooms in. Walks and drives follow their path; a train, bus, ferry, flight, a leg whose mode is unknown, or any leg without a path, is drawn as an arc. The map never draws a straight line. Each leg has its own colour, and its label in that colour gives the vehicle ("🚆 Train") and the plan's time for it: `travelMin`, or a `Travel` item's `durationMin`. A leg the plan gives no time, such as the walk back to the stay, shows an estimate marked "≈". So name the vehicle in each `Travel` item's title ("Train to Porto", "Taxi to the hotel", "Flight to Lisbon"): the map reads it from there. A `Travel` item is a journey only when its title says where to ("… to …"): pin it where the journey ends. A task such as "Car drop off" or "Check-in" names no leg, and a journey that leaves the map (the flight home) has no `lat`/`lng`. Build one trip at a time: OpenFreeMap allows at most 3000 tiles and 50 MB a download, and the script stops below that and uses Overpass. The page loads the maps from `maps/YYYY-MM-DD.json`, files beside the page. A day without a file still gets a map: the page draws country borders and coastlines from Natural Earth, with no streets.

1. Run `python3 scripts/basemap.py trip.json maps`, with the `trip.json` that passed the check (on a later change, write it from the page's `days` and `items`). For each day it reads map tiles from OpenFreeMap (Overpass if that fails), adds street detail around each group of stops on a big day, adds borders, and asks routing.openstreetmap.de for the path of each walk and drive. It writes `maps/YYYY-MM-DD.json`. It skips a day whose file is already there: delete the file to make it again. A source that fails is left out and the run goes on: read what it prints, and tell the traveller which days have no streets.
2. Publish the files with `publish_files`, `as` "maps/YYYY-MM-DD.json", in patch mode, so the page and its data stay.
3. If you cannot run code or publish files (for example, in the Claude app without code execution), skip this. Tell the traveller the map shows borders only, and that a session that can run code can add the streets.

A leg's path matches its two pins. When the traveller moves an item, the changed legs are drawn as arcs until you make that day's map again. The map file holds the legs of both plans, main and backup. When an item moves to a place outside its day's map, the page shows "Map out of date". Make that day's map again.

## Travel times

Take each leg's time from Google Maps when you can open web pages: open `https://www.google.com/maps/dir/<lat>,<lng>/<lat>,<lng>/data=!4m2!4m1!3e<mode>?hl=en` (mode 0 drive, 2 walk, 3 transit), with a scrape tool that runs the page's scripts. Read the first "N min" and the distance under "Leave now". Put the minutes in the item's `travelMin` and `routeText`, and the distance in `travelText`. Add " · times from Google Maps" to the route note. The time is for traffic now: in snow or holiday traffic, keep the buffer. If you cannot open the page, estimate and add 30%.

When the traveller changes a day on the page, the page re-estimates the changed legs from the map: their `travelText` starts with "≈" and the day's `routeText` ends with "≈ times from the map". Each time you work on the trip, find those days and put in Google Maps times (above), in the same route format.

## Change the plan

The traveller can change the page at any time. The page is always correct.

1. Read the documents that you will change. Every write to a document that exists needs its version from your read. If the write is refused, the traveller changed the document: read it again, and make your change on the new data.
2. Write only the documents that change. Use `merge` and set `updatedBy` to "claude".
3. If the order of a day changed, check the journeys again from the new previous item. Set `travelMin`, `travelMode`, `travelText` and `travelFrom` again. Write the day's `routeText` and `dayCostText` again, with `updatedBy: "claude"`. This removes "recheck" from the page.
4. To move an item to another day, set `day` and an `order` after the last item of that day.
5. If a day now has a place outside its map, make that day's map again (Day maps, above).

Changes made with the page's "Ask Claude" button come with `updatedBy: "page"` and no new travel times. When you next read the plan, recheck those days as in step 3.

## Convert a trip sheet

Version 1 of this skill put the plan in a Google Sheet. If the traveller gives a trip sheet link, or a sheet exists and no page exists, convert the sheet one time:

1. Read `Plan!A1:M` and `Itinerary!A1:O3`. Never write to the sheet.
2. Make one item for each row:
   - `day`: the date in Day. If Day is text such as "Fri 1 Jan", get the year from `M1` ("Trip starts"). If the month is before the month in `M1`, use the next year.
   - `durationMin`: End minus Start.
   - `title`, `category`, `cost`, `booking` and `backup`: copy them.
   - `travelText`: Getting there. Get `travelMin` and `travelMode` from it if you can (example: "Drive 15 min" gives 15 and `car`). For a `Travel` row, put Getting there in `notes`, and do not set `travelMin`.
   - `notes`: Notes. A booking link in Notes goes to `bookingUrl`. An exact deadline ("Book by 12 Dec") goes to `bookBy`.
   - `fixedTime`: Start, if Booking is `Booked` or the item has a set start (a slot, a tour, a show, a departure). Restaurants are fixed only when booked.
   - `notBefore`: Start, for meals, sunset items, evening items, and items that start 30 minutes or more after the previous item ends (the sheet planned free time).
   - `lastStart`: from "Last entry" in Notes.
   - `order`: 10, 20, 30… for each day, in Start order. `travelFrom`: the id of the previous item of the day, or "base".
3. Find `lat` and `lng` for each place. Make one `days` document for each day: the base from `Itinerary` row 3, the daylight, and `start` from the first Start of the day.
4. Make the page (above). Then compare: for each day, the page's times must be within 30 minutes of the sheet's times. Tell the traveller each difference, and why (example: "the sheet had no time for the drive"). Also tell the traveller each clash, "Tight" and "After dark" that the page shows: these are problems in the old plan.
5. Tell the traveller that the sheet is not updated from now on.

## Export

When the traveller asks to export or save the plan as a document:

1. Read `trip/meta`, `days` and `items`.
2. Make a Google Doc with the Google Drive connector, named "<Destination> <Mon YYYY> trip". If the traveller gave a folder for trips, or memory gives one, put the document there.
3. Write in it: the summary, one day block for each day in the section 5 format with the times as the page shows them, the book-by list, and the budget. Mark items done or skipped. Do not use tables except the budget table.
4. If there is no Google Drive connector, give the text in the chat.
