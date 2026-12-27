# Trip page

The trip page is the plan: an artifact page that the traveller opens on a phone. The traveller drags items to change the order, moves items to other days, and marks items done. The page calculates the times again after each change. You read and write the same data with your db tools.

## Data

Write the data with your db write action: `db_write` (Claude Code) or `write_db` (the Claude app). Read it with `db_get`, `db_list` or `db_query` (`read_db` in the Claude app). Times are "HH:MM" (24 hours). Dates are "YYYY-MM-DD". Prices are text in local currency.

**`trip/meta`** (one document)

| Field | Meaning |
|---|---|
| `title` | "<Destination> <Mon YYYY> trip" |
| `destination` | Example: "Portugal" |
| `firstDate`, `numDays` | The first trip date and the number of days |
| `currency`, `homeCurrency` | Example: "EUR", "JPY" |
| `travellers` | Short text. Example: "2 adults" |
| `budgetStyle` | The budget style from the plan: "budget", "mid-range", "value" or "luxury". The page's "Quick change here" uses it for an item |
| `preferences` | One short line of what the traveller likes and avoids. Example: "Picnics over sit-down lunches; no early starts" |
| `pageUrl` | The page's own claude.ai link, from the publish result. "Ask in chat" puts it in a new chat's first message, so that chat can find the page |

**`days/<YYYY-MM-DD>`** (one document for each day)

| Field | Meaning |
|---|---|
| `title` | The zone or theme of the day. Example: "Sintra" |
| `base`, `baseLat`, `baseLng` | Where the traveller sleeps that night, and its position. Use the address that the traveller gave ("Rua das Flores 12, Lisbon"), or the place if only the place is known ("Airbnb, Sintra"). If the address is not known, use an approximate position. The day's map and route start at last night's stay and end at tonight's. If the traveller goes home on the last day, leave these fields out on that day |
| `baseUrl` | The traveller's own booking link for the stay. The traveller pastes the link on the Bookings tab, and the page writes it on every night of that stay. Write it only if the traveller gives you the link |
| `baseFiles` | Booking files for the stay that the traveller attached on the page: `[{id, name, type}]`. The page writes them |
| `sunrise`, `sunset` | Daylight at the base. On a travel day, at the destination |
| `start` | When the traveller leaves the base. On the first day, when the traveller arrives (example: landing time). Default "09:00" |
| `routeText` | The route, from last night's stay to tonight's. Join the stops with " → ". After the first stop, end each stop with the way there and the minutes. Then add " · " and a short note. Ways: 🚗 car, 🚶 walk, 🚕 taxi, 🚆 train, 🚌 bus, 🚇 metro, ⛴ ferry. Example: "Sintra → Pena Palace 🚗10 → Cabo da Roca 🚗25 → Sintra 🚗25 · loop". The page draws it as a line of stops |
| `cutText` | The ✂️ cut line |
| `swapText` | Weather swaps. Example: "Can swap with Wed. Needs a clear sky." |
| `dayCostText` | Example: "≈ €60 pp + dinner" |
| `backupWhen`, `backupStart`, `backupRouteText`, `backupCostText` | For a day with a backup plan: when to use it ("No snow or the lifts are shut"), when its day starts, its 🧭 route line and its day cost |
| `usePlan` | `"backup"` while the traveller has the backup plan on. The page writes this field when the traveller switches. Leave it out to show the main plan |
| `updatedBy` | "claude" when you write. When the traveller changes the day, the page writes "page" and shows the route and the day cost as "recheck" |

**`items/<id>`** (one document for each item). Use short ids that do not change, such as `d1-pena`.

| Field | Meaning |
|---|---|
| `day` | The date, or `null` for an idea that is not on a day. The Overview lists ideas at the end |
| `order` | A number. The page sorts each day by it. Leave gaps (10, 20, 30). To put an item between two items, use the number halfway between |
| `kind` | `main`, or `extra` for the ➕ extras of the day |
| `plan` | `"backup"` for an item of the day's backup plan. Leave it out for the main plan. The page shows one plan at a time, with its own times, map and extras |
| `status` | `planned`, `done` or `skipped` |
| `title`, `reason` | The item name, and one reason to go |
| `category` | `Travel`, `Activity`, `Tour / ticket`, `Food & drink` or `Accommodation`. A `Food & drink` item with no `fixedTime` shows no time on the page. Its `durationMin` and `notBefore` still count |
| `durationMin` | Minutes at the item |
| `fixedTime` | "HH:MM", the start of a booked or timed item (🔒). For a deadline ("return the car by 12:30"), set `fixedTime` to the deadline minus the time the item takes (12:00 for a 30-minute return). The page never moves a fixed item. If the traveller cannot arrive in time, the page shows a clash. If less than the buffer is left (trip-planner skill, section 4, "Flexibility"), the page shows "Tight" |
| `notBefore` | "HH:MM" for an item that belongs to a time of day: a meal, a sunset item, an evening item, or an item after planned free time. The item never starts earlier. It starts later if the day runs late |
| `lastStart` | "HH:MM", the last entry. The page shows a warning if the item starts later |
| `travelMin`, `travelMode`, `travelText` | The journey from the previous main item of the day, or from last night's base for the first item. Do not set these fields on a `Travel` item: its duration is the journey. The page does not check the buffer after a `Travel` item. End a `Travel` item before a fixed item with the buffer still free. Mode: `walk`, `transit`, `car` or `taxi`. Text: "Train 40 min · €2.50" |
| `travelFrom` | The id of the item that the journey starts from, or `"base"`. Always write this field. The page compares it with the item above. If the order changed, the page shows the journey as "recheck" |
| `mapsQuery` | The Google Maps search for the place. The page opens it when the item has no `lat`/`lng`. The traveller can change it on the item |
| `lat`, `lng` | The position. Leave them out for an item with no place (example: dinner at the base). The page shows each placed item on the map |
| `needsDaylight` | `true` for an item that needs daylight (a walk, a viewpoint, a castle ruin). Do not set it on items made for the dark (light trails, fireworks, ghost tours). The page shows "After dark" if the item ends more than 15 minutes after sunset |
| `cost` | The cost for each person, "Free", or a band (€, €€, €€€, in the local currency) |
| `booking`, `bookBy`, `bookingUrl` | One of the 8 booking values. An exact deadline as a date, if you know it. The operator's booking link |
| `confirmUrl` | The traveller's own booking link (confirmation, ticket or reservation page), not the operator's link (`bookingUrl`). The traveller pastes the link on the item or on the Bookings tab, and the page sets `booking` to `Booked`. Write it only if the traveller gives you the link |
| `files` | Booking files the traveller attached (screenshots, photos, PDFs): `[{id, name, type}]`. The page writes them and sets `booking` to `Booked`. Do not write them |
| `backup` | The alternative or the cut. Example: "Wet: National Museum" |
| `notes` | Short. Hours to know and facts not verified ("(to confirm)") |
| `updatedBy` | "claude" |

The page has three tabs:

- **Overview:** the whole trip on one page. It shows the stays with their nights and the booking count. For each day, it shows the title, the night's stay, up to 4 highlights (main-plan items, with fixed times, without meals and unbooked travel), "Backup ready" and the number still to book. "Save offline copy" saves one HTML file that looks like the page: an Overview, a screen for each day and its backup plan with a still map, the Bookings, and a screen for each attached file. It does not update: after a change, the traveller saves it again. The Overview comes from the data, so keep the day `title` short and give each item a clear `title`.
- **Days:** the map and the list for one day. A row of dates with ‹ › and the map stay at the top. The day's title, base and daylight scroll with the list. Above the first item, a Start button changes when the day starts. The button shows the latest start that keeps every fixed time, last entry and daylight stop, "Not flexible" when there is no slack, or "Already running late". On a read-only page, the button says "view only". If no start changes the day (example: a fixed first item), the time shows without a button. A tap on an item's card zooms the map to its pin and marks the card "Tap again for details". A second tap opens the item sheet (below). A tap on a pin scrolls to its card and marks the card. The whole-day button (⤢) zooms out and clears the mark.
- **Bookings:** the open bookings by deadline, then each stay and each booked item with the traveller's booking link and files. "+ Link or file" opens a box that takes a pasted link or a pasted screenshot, and a button to attach a photo or PDF. A tap on a file opens it inside the page. "Validate with Claude" sends the list to you as a comment thread ("Validate bookings", below).

On every tab, a "✨ Ask Claude" button in the corner opens a request box about the open day, the item it was opened from, or the whole trip. It has two buttons:

- **Ask in chat:** sends the request to the trip's Claude chat as a comment thread, when the page has a chat that answers. Otherwise it starts a new Claude chat whose first message has the page's link and the request (on iPhone it copies that message to paste). See "The trip's chat", below.
- **Quick change here:** asks Claude on the page for one small change. Claude's changes show as a list with Apply; nothing changes before Apply, and Undo takes a change back. It has no memory between requests.

The item sheet opens from an item on the Days tab, the Bookings tab or the Overview's ideas. It shows:

- The title, the item's time on its day, the category, and chips: 🔒 fixed time, booked or to book, done or skipped.
- Booking: the booking value, the operator's link (`bookingUrl`), the traveller's link (`confirmUrl`) and the files. The same paste box and attach button as the Bookings tab. A link or a file sets `booking` to `Booked`.
- Details: the name, minutes, not before (or the fixed time, if the item has one), cost, place (`mapsQuery`) and notes. Each change saves at once on this item only, with Undo.
- Plan: done, skip or back to planned, extra or main, main or backup plan, another day, and delete.
- "✨ Ask Claude about this": asks Claude about this item only.

Booking values: `Booked`, `No booking needed`, `Book now`, `Book 3 months before`, `Book 1 month before`, `Book 2 weeks before`, `Book 1 week before`, `Book 1 day before`. The page makes the book-by list from these values.

Leave a field out when it has nothing useful. Do not write "-", "n/a" or "None".

## Make the page

1. Read `assets/trip-page.html`. Publish it as a new artifact. Title: "<Destination> <Mon YYYY> trip". Icon: "map". In Claude Code, publish the file with `publish_files`. In the Claude app, publish the file contents with the Artifact tool.
2. Declare the capabilities `{"db": {}, "user": {}, "sample": {}, "assets": {}, "comments": {}, "downloads": true}` on the new artifact. The publish in step 1 warns that the page uses `db` without a declaration: this step is the answer. The default access rules are correct. `sample` gives the page "Quick change here". `assets` lets the traveller attach booking files and screenshots. `downloads` gives the Overview its "Save offline copy" button. `comments` lets the Validate button and "Ask in chat" send requests to you, and lets the page answer a comment that the traveller sends to Claude, about the open day or else the whole trip: the page applies a small change itself, with Undo, and shows it in the chat. A comment it cannot do as a small change goes on to you. For a page that exists, declare a new capability before you publish the page code that uses it.
3. Write `trip/meta` with `pageUrl` set to the link from step 1, then each `days/…` document, then the items, from the `trip.json` that passed `scripts/check.mjs`. Put many documents in one write call (50 at most), and wait 2 seconds between calls.
4. Read `items` and `days` back. Check that the number of items and days is correct.
5. Make the day maps (below).
6. Give the link. Tell the traveller to save the link on the phone. The budget table stays in the chat: the page has no budget.

## Day maps

Each day's map shows roads, water, railways, place names and country borders under the pins. The traveller zooms with two fingers, the + and − buttons or a double tap, and can open the map full screen. One finger scrolls the page. Pins that are close together join one badge ("4–7"). A tap on the badge zooms in.

Walks and drives follow their real path. The map draws a train, bus, ferry, flight, a leg with an unknown mode, or a leg without a path as an arc. The map never draws a straight line. Each leg has its own colour. The label of the leg, in that colour, gives the vehicle ("🚆 Train") and the plan's time: `travelMin`, or a `Travel` item's `durationMin`. If the plan gives a leg no time (example: the walk back to the stay), the label shows an estimate marked "≈".

- Name the vehicle in each `Travel` item's title ("Train to Porto", "Taxi to the hotel", "Flight to Lisbon"). The map reads the vehicle from the title.
- A `Travel` item is a journey only when its title says where to ("… to …"). Pin the journey where it ends.
- A task such as "Car drop off" or "Check-in" names no leg.
- A journey that leaves the map (the flight home) has no `lat`/`lng`.
- A journey's `lat`/`lng` is where it ends. If the next item has no travel to it, the next item is at that place: give both the same `lat`/`lng` (example: "Drive to the city" and "Car drop off at the station" both use the drop-off point).
- Build one trip at a time. OpenFreeMap allows a maximum of 3000 tiles and 50 MB a download. The script stops below that limit and uses Overpass.

The page loads the maps from `maps/YYYY-MM-DD.json`, files beside the page. A day without a file still gets a map with no streets: the page draws country borders and coastlines from Natural Earth.

1. Run `python3 scripts/basemap.py trip.json maps`, with the `trip.json` that passed the check. On a later change, write `trip.json` from the page's `days` and `items`. For each day, the script reads map tiles from OpenFreeMap (Overpass if that fails), adds street detail around each group of stops on a big day, and adds borders. It gets the path of each walk and drive from routing.openstreetmap.de, and writes `maps/YYYY-MM-DD.json`. The script skips a day that already has a file. To make the file again, delete it. If a source fails, the script leaves it out and continues. Read what the script prints, and tell the traveller which days have no streets.
2. Publish the files with `publish_files`, `as` "maps/YYYY-MM-DD.json", in patch mode, so the page and its data stay.
3. If you cannot run code or publish files (for example, in the Claude app without code execution), skip steps 1 and 2. Tell the traveller that the map shows borders only, and that a session that can run code can add the streets.

A leg's path matches its two pins. When the traveller moves an item, the changed legs are drawn as arcs until you make that day's map again. The map file holds the legs of both plans, main and backup. When an item moves to a place outside its day's map, the page shows "Map out of date". Make that day's map again.

## Travel times

Look up Google Maps times only for drives, taxis, transit and walks over 2 km. With the Agent tool, send all these legs in one numbered list to a `trip-lookup` agent. Open `https://www.google.com/maps/dir/<lat>,<lng>/<lat>,<lng>/data=!4m2!4m1!3e<mode>?hl=en` (mode 0 drive, 2 walk, 3 transit) with a scrape tool that runs the page's scripts. Read the first "N min" and the distance under "Leave now". Put the minutes in the item's `travelMin` and `routeText`, and the distance in `travelText`. Add " · times from Google Maps" to the route note. The time is for the traffic now. In snow or holiday traffic, keep the buffer. If you cannot open the page, estimate and add 30%.

A walk of 2 km or less needs no lookup: estimate it at 4 km/h along the straight line plus 30%, round up to 5 minutes, and start its `travelText` with "≈" (example: "≈ Walk 10 min").

When the traveller changes a day on the page, the page re-estimates the changed legs from the map. Their `travelText` starts with "≈", and the day's `routeText` ends with "≈ times from the map". When you read such a day for a change, put in Google Maps times (above) for its legs over 2 km, in the same route format.

## Read only what changes

A change needs only the documents it touches. Do not read the whole trip.

- One item: `db_get` `items/<id>`. The request from the page names the item or day after "About:".
- One day: `db_get` `days/<date>`, and `db_query` `items` with `where` `{"day": "<date>"}`. Also read the last item of the day before only when the first leg changes.
- Bookings: `db_query` `items` with `where` `{"booking": "Booked"}`.
- The whole trip: read `trip/meta`, `days` and `items` only for a question about the whole trip, or a change on 3 or more days.

Never read the day maps or `index.html` for a change to the plan. Read the template only to improve the page itself.

## Change the plan

The traveller can change the page at any time. The page is always correct.

1. Read the documents that you change (above). Every write to a document that exists needs its version from your read. If the db refuses the write, the traveller changed the document. Read the document again, and make your change on the new data.
2. Write only the documents that change. Use `merge` and set `updatedBy` to "claude".
3. If the order of a day changed, check the journeys again from the new previous item. Set `travelMin`, `travelMode`, `travelText` and `travelFrom` again. Write the day's `routeText` and `dayCostText` again, with `updatedBy: "claude"`. The page then removes "recheck".
4. To move an item to another day, set `day` and an `order` after the last item of that day.
5. If a day now has a place outside its map, make that day's map again (Day maps, above).

Changes from the page's "Quick change here" have `updatedBy: "page"` and no new travel times. When you next read such a day, recheck it as in step 3.

## Estimated routes

After the traveller changes a day, the page re-estimates the travel of that day from the map and marks the estimates "≈". When you read a day for a change, replace its "≈" legs over 2 km with Google Maps times ("Travel times", above). Then tell the traveller which days you rechecked.

## The trip's chat

Make the page in the chat that the traveller will keep using for the trip: a chat in the Claude app, or a cloud session. That chat is the page's chat. The traveller makes most changes after the page is made there:

- On the page, "✨ Ask Claude", then "Ask in chat", sends the request to this chat as a comment thread. The thread starts with the request and ends with "(About: …)": the day, item, ideas or whole trip that the traveller had open. Make the change in the page's data, then reply in the thread with what changed.
- A comment that the traveller sends to Claude goes first to the page: the page makes a small change to the open day itself. Anything else comes to this chat.
- "Quick change here" asks Claude on the page itself for one small change, with Apply and Undo. It has no memory and does not reach this chat.

A page made in Claude Code on a computer has no chat that answers. There, "Ask in chat" starts a new Claude chat whose first message has the page's link (`pageUrl`) and the request. In such a chat, open the page from the link, read its data and make the change.

## Validate bookings

The Bookings tab has a "Validate with Claude" button. The button posts a comment thread on the page that starts with "Validate these bookings against the trip plan". The thread has one line for each booking: the title, the plan's date and time, the stay that night, the traveller's link, and the ids of the files that the traveller attached. When the thread comes to you:

1. Read the booked items from the page's database ("Read only what changes", above), and the days of those items.
2. Read each file with your asset read tool (`read_asset`, with the id). Open a public link. A link to the traveller's own order is private (the link holds an order token, such as `order?x=...`). Open a private link only with a browser that you control. Never send a private link to an outside fetch or scrape service, unless the traveller says yes. If you cannot read a link, say so, and ask for a screenshot.
3. Compare the date, the time and the place on the booking with the plan. Check the exact start (a 09:20 flight is not 09:00), the end (train arrival), the place (terminal, desk, car park, entrance), and rules that change the day: arrive early, no late entry, a shuttle bus, opening hours, luggage.
4. Reply in the thread with one line for each booking: ✅ when it matches, or ❌ and what does not match (example: "❌ Tram tour: booking is 11:30, plan has 11:00").
5. Offer the fix for each ❌. Change the plan only after the traveller says yes. Then write the change as "Change the plan" says, above. Set `fixedTime` and `durationMin` from the booking, and put the booking facts the traveller needs on the day in `notes` (reference number, seats, ticket collection number, entrance, arrive-by time). Never put card numbers or passwords in notes.
6. Check the changed days with the page's timing rules (`scripts/check.mjs` on the changed documents). Tell the traveller each new clash or tight gap.

The thread wakes only a chat in the Claude app or a cloud session. A page published from Claude Code on a computer gets the thread, but nothing answers the thread. When you give the link of such a page, tell the traveller to ask in that same session to validate. If the traveller says nothing happened after Validate, read the page's comment threads (`read_all_comments`). Take the newest "Validate these bookings" thread, and do the steps above in the chat.
