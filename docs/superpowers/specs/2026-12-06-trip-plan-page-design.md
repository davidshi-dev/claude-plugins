# Trip plan page: replace the trip sheet with an editable artifact

Date: 2026-12-06 · Plugin: `trip-planner` · Target version: 2.0.0

## Intent

Once a plan becomes the Google Sheet, it is hard to change. Every row has a fixed date
and fixed start and end times. Moving one item means retyping every item after it.
The overview grid is a formula, so nothing can be dragged. The plan also lives twice:
day blocks in chat and rows in the sheet.

The traveller wants to stay inside Claude. The plan is published as an artifact page
that they open on their phone. There they can reorder and move items, and the times
adjust on their own. Claude reads and changes the same plan from chat. After the trip,
or at any time, the plan can be exported to a Google Doc as a record.

## Goals

- Reordering an item within a day takes one gesture on a phone. Moving it to another
  day takes at most two taps.
- Times adjust after any change. The traveller never retypes a chain of times.
- Booked items stay at their fixed time. The page warns when a change makes a booked
  item impossible to reach on time.
- There is one plan, stored once. The page and Claude in chat read and write the same data.
- Export to a Google Doc on request.
- A map of each day: the stops as numbered pins, the legs between them, and the base.
- Existing 1.x trip sheets convert to a page once. The sheet is then left alone.

## Non-goals

- The page works out no travel times, routes or opening hours by itself. Claude does
  that research.
- No calendar-style time grid.
- No offline editing. The page needs a connection to save.
- No Google Sheet, now or as a fallback. An existing sheet is read once, to convert it.
- No turn-by-turn road routes drawn on the map (see Map).

## Anti-goals (it fails even if it works)

- Edits get lost. That includes the traveller's drag being overwritten by Claude's
  write or the other way round, and an edit silently not saved.
- The phone view becomes a dense table. It has to stay a list you can read with one thumb.
- Claude has to rewrite the whole plan to change one item.

## Constraints

- The skill runs in Claude Code (artifacts through the `claude-artifacts` MCP
  server: `publish_files`/`publish_version`, `declare_capabilities`, `db_write`,
  `db_get`/`db_list`/`db_query`) and in the Claude app (the built-in Artifact tool,
  with `write_db`/`read_db` actions). SKILL.md names the actions and not one tool
  set, and tells Claude to use whichever artifact tool it has.
- Artifact data: a page reads and writes data through `claude.use("db")`. Claude
  reads and writes it from outside with the db tools. A new page is published first,
  then capabilities are declared, then the data is seeded. Seeds are never hardcoded
  in the page. The page must handle an empty or unavailable db.
- Values from the db are untrusted. They are set with `textContent`, and links are
  followed only if they start with `https://`.
- Artifacts start private to the owner. This server cannot share them. If the
  traveller shares the page with a travel partner, the default db rules let a
  Contributor edit.
- The 1.2.x and 1.3.0 SKILL.md rules for content (pacing, buffers, booking checks,
  cut line, extras, alternatives) stay. Only where the plan is stored and how it is
  shown changes.

## Approaches

Chosen by the traveller in conversation:

- **Time model.** (A, chosen) An ordered list for each day, where items have
  durations and times are derived. (B, rejected) A calendar grid with absolute times:
  fiddly on a phone, and moving one block does not move the others.
- **Storage.** (1, chosen) A fixed page template shipped in the skill, with the plan
  in the artifact's db. Claude seeds the data and edits single items. Page code is
  tested once. (2, rejected) The plan embedded in the page HTML, with the page
  republishing itself on every edit. Each drag reloads the page, concurrent edits are
  dropped as conflicts, and Claude must rewrite the page to change a time.
- **Export.** (chosen) Claude exports from chat with the Google Drive connector.
  (Not now) An Export button on the page needs the `mcp` capability and Drive access
  from the page.

## Design

### Files

- `skills/trip-planner/assets/trip-page/index.html`: the page. One file with inline
  CSS and JS, or with a small `schedule.js` for the time layout so that it can be
  tested (builder's call).
- A test for the time layout that runs with `node` and needs no browser (see Testing).
- Remove `assets/trip-sheet-template.xlsx`.
- SKILL.md: rewrite section 8 as "Trip page". Update section 0, the list of tasks at
  the top, section 5 (what goes in chat), section 6 (changes) and section 7 (final
  check and on the trip) to read and write the page data in place of the sheet. Add
  export.
- `plugin.json` 2.0.0. The trip sheet is removed, so this is a breaking change.
- `README.md` if it mentions the sheet.

### Data (db layout)

One artifact for each trip, titled "<Destination> <Mon YYYY> trip".

- `trip/meta` (doc): destination, currency, home currency, travellers, the first date,
  the number of days, `version`.
- `days/<YYYY-MM-DD>` (doc, one for each day): base for the night, daylight
  (sunrise and sunset), base `lat`/`lng`, day start time (default 09:00, editable), a weather-swap note,
  the cut line as text, `routeText` (the 🧭 route line with its transit check) and
  `dayCostText` ("≈ €60 pp + dinner"). Claude writes both. The page shows them, marks
  them "~ recheck" after any change to the day, and does not total costs itself
  (item costs are free text). *(Builder-check answer, my call.)*
- `items/<id>` (doc, one for each item):
  - `day`: an ISO date, or `null` for the unscheduled tray.
  - `order`: a number within the day. Fractional, so that a move writes one doc only.
  - `title`, `category` (Travel, Activity, Tour / ticket, Food & drink,
    Accommodation), `reason`.
  - `durationMin`.
  - `fixedTime`: "HH:MM" or null. Set means booked or timed (🔒), never moved by the layout.
  - `fixedApprox`: true when the time is known only at booking ("~18:00 (time on booking)").
  - `lat`, `lng`: Claude finds them during research or conversion. Items with
    no place (a rest at the base) have none and are left off the map.
  - `outdoor` (true or false), for the after-dark flag.
  - `travelMode` (walk, transit, car, taxi), `travelMin` and `travelText` from the previous stop ("Train 40 min · €2.50").
    `travelFrom`: the id of the item the travel was measured from.
  - `cost` (text, local currency), `booking` (one of the 8 values from 1.2.1),
    `bookingUrl` (the operator's link), `bookBy` (date or text).
  - `backup` ("Wet: …", "Late: skip, keep …"), `notes`, `mapsQuery`.
  - `kind`: `main` or `extra`. Extras are shown in the day's ➕ list and not timed
    until the traveller drags them into the day.
  - `status`: `planned`, `done` or `skipped`.
  - `updatedBy`: `page` or `claude`, and `updatedAt`.
- `bookby/<id>`: not stored. The book-by list is derived from the items whose
  `booking` is not `Booked` or `No booking needed`.

### Time layout (pure function)

`layoutDay(dayStart, items)`, with items sorted by `order`, kind `main`, status not `skipped`:

- cursor = day start. For each item: travel = `travelMin` (0 for the first item).
  start = cursor + travel, rounded up to 5 minutes. If the item is fixed: start =
  `fixedTime`. If cursor + travel + buffer > fixedTime, flag a **clash** on that item
  and show how many minutes late it is. The buffer is 15 min, or 30 min if travel is
  more than 30 min or by car, as in "Flexibility".
- end = start + `durationMin`. cursor = end.
- Flags: **stale travel** when `travelFrom` is not the id of the previous item
  (after a reorder, the old minutes are still used but marked "~ recheck"). **After
  dark** when an outdoor Activity ends after sunset. **Long day** when the last end
  minus day start is more than 12 h (the late-night rule is Claude's to apply, not
  the page's).
- Order is the traveller's. The layout never re-sorts fixed items into time order.
  If a free item sits before a fixed item and does not fit, the fixed item gets the
  clash flag and the free item keeps its place. *(My call.)*
- Times on the page show "~" for derived times and 🔒 for fixed times, as in the
  chat format today.

### Page (phone first)

```
‹  Day 3 · Thu 14 May · Sintra  ›        ☀ 06:30–20:35
   🛏 Lisbon, Chiado        start 08:30 ✎
 ≡ ~08:30  Train from Rossio          40m   €2.50
 ≡ 🔒09:30 Pena Palace     ⚠ BOOK ↗   2h    ~€20
 ≡ ~11:50  Moorish Castle             1h30  ~€12
           🚶15 ~ recheck
 ≡ ~13:35  Lunch, Tascantiga          1h    €€
 ✂ Late: skip the Moorish Castle
 ➕ Piriquita pastry · Cabo da Roca at sunset
 ≈ €60 pp + dinner
 [ Days ] [ Book-by ] [ Unscheduled 2 ]
```

- One day at a time, with ‹ › and swipe between days, and a strip of day chips to jump.
- Long-press the ≡ handle and drag to reorder within the day. The times re-lay as you drag.
- Tap an item to open a sheet with: move to day…, move to the unscheduled tray,
  duration −/+ 15 min, set or clear a fixed time, done, skipped, edit the title and
  notes, delete (with an undo toast).
- Moving a fixed (booked) item to another day or to the tray asks for confirmation
  first ("This is booked for 09:30 on Thu 14 May"). It is not blocked. *(My call.)*
- Drag a ➕ extra into the day to make it a main item. Drag a main item onto ➕ to
  make it an extra.
- Add an item: title and duration. Claude fills the rest when asked.
- Undo for the last change (one level is enough).
- A map above each day's list (see Map). Tap a pin to scroll to that item.
- Tabs: Days, Book-by (derived, nearest deadline first, with links), Unscheduled.
- A small "saved" or "not saved, retry" mark. The page subscribes to the db
  (`onSnapshot`), so changes from chat appear without reloading.
- If the db is unavailable, the page shows the data read-only with a line that says so.
- No emojis in place of labels for screen readers. Each icon has a text label.

### Map

The page's security rules allow scripts and stylesheets from a few CDNs, but no
remote images and no network requests to other hosts. So there are no map tiles
from OpenStreetMap or Google, and no routing service from the page.

- Draw the map from data the page has: Leaflet (from cdnjs, pinned) with no tile
  layer, or plain SVG (builder's call). Show numbered pins in day order, the base as
  a house pin, and a leg between each pair of stops. Style each leg by
  `travelMode` (walk dotted, transit dashed, car solid) and label it with its minutes.
  Legs are straight lines: the page has no road data.
- Pins and legs redraw at once when the day is reordered. Stale legs are drawn faded.
- An "Open route in Google Maps" link for each day, built from the stops in order
  (`https://www.google.com/maps/dir/?api=1&origin=…&destination=…&waypoints=…&travelmode=…`).
  This gives real roads and navigation on the phone. A link for each item opens
  that place.
- A trip overview map (all bases and day clusters) on a "Trip" tab.
- Land outline behind the pins: only if a coastline dataset can be shipped as one of
  the page's own files and loaded from there. If not, a plain background with a
  scale bar. *(My call: a plain background is acceptable for the first version.)*

### Converting a 1.x sheet

When the traveller gives a trip sheet link, or section 0 finds a sheet and no page:

1. Read `Plan!A1:M` once. Never write to the sheet.
2. For each row: `day` from Day (a date, or text such as "Mon 28 Dec" with the year
   from `M1`), `durationMin` from End − Start, `title`, `category`, `cost`, `booking`
   and `backup` as they are. "Getting there" goes to `travelText`, with `travelMin`
   and `travelMode` parsed from it where possible. Notes go to `notes`, and a link in
   them goes to `bookingUrl`.
3. `fixedTime` = Start for rows with Booking "Booked" or with a timed note. All other
   times become order only.
4. Order within each day by Start. Look up `lat`/`lng` for each place, and the
   daylight and base for each day (`Itinerary!B3:O3`).
5. Publish the page, write the data, read it back, and check that each day's derived
   times are within 30 minutes of the sheet's times. List the ones that are not.
6. Give the link. Say that the sheet is no longer updated.

### Claude's side (SKILL.md)

- **When to publish.** When the first full plan is ready, publish the page, declare
  `{db:{}, user:{}}`, write the data, and read it back to check. The chat reply then
  gives the summary, where to stay, car or no car, the book-by list, the budget,
  assumptions, left out, and the link. The day-by-day blocks are not written in chat
  once the page exists. If no artifact tool is available, write the day blocks in
  chat as today, and offer the Google Doc export.
- **Finding the page later (section 0).** In a new conversation, search the
  artifacts for the title "<Destination> <Mon YYYY> trip". If the tool cannot search,
  or finds nothing, ask for the link. When the page is first published, tell the
  traveller to save the link on their phone. *(My call.)*
- **Changes from chat (section 6).** Read the current items first, because the
  traveller's edits win. Write only the changed items. When an item moved, recheck
  the travel from the new previous stop and set `travelMin`, `travelText` and
  `travelFrom` again (this clears "~ recheck"). Reply with the changed day as a short
  list and the link.
- **On the trip (section 7).** Read the page data in place of the sheet. Mark items
  `done` or `skipped` and move items as section 7 says. The 120-word reply stays.
- **Final check.** Same steps, written to the page data.
- **Export.** When the traveller asks ("export", "save as a doc"), read the data and
  create a Google Doc named "<Destination> <Mon YYYY> trip" with the Drive connector.
  Put it in the trips folder from the conversation or memory, if there is one. It
  contains the summary, the day blocks in the section 5 format with the current
  times, the book-by list and the budget. Plain text, readable. If there is no Drive
  connector, give the text in chat.

## Testing

- `layoutDay` covers: order and travel, a fixed item that is reachable, a clash, the
  long-travel buffer, stale travel after a reorder, skipped and extra items left out,
  and an empty day.
- Backtest: convert the traveller's Scotland sheet (Dec 2026). Then do a reorder,
  a move to another day, a changed booked time, a change from chat, an on-the-trip
  replan, and an export. Compare with the sheet's data. The sheet stays untouched.
- A manual check of the page at phone width: reorder, move day, a change written by
  Claude appears live, offline shows "not saved".

## Left to the builder

- One file or `index.html` plus `schedule.js`. The drag library or plain pointer
  events: no new dependency if pointer events do the job.
- Visual style, within "phone first, one thumb".
- The exact wording of the new SKILL.md sections, in the skill's existing plain style.

## Open dependency

The uncommitted 1.3.0 work in `.worktrees/trip-planner-booking-checks` (booking
availability and links) edits the same SKILL.md sections, including the sheet's Notes
column. Commit and merge it before this work starts, and build this work on top of it
(`bookingUrl` comes from that change).
