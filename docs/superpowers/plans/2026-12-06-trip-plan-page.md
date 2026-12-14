# Trip Plan Page Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the trip-planner's Google Sheet with an editable artifact page (ordered day lists with derived times, a map, book-by list), stored in the artifact's db, plus sheet conversion and Google Doc export. Then backtest, clean up the skill's writing, and ship 2.0.0 to the marketplace.

**Architecture:** One self-contained `index.html`, published as one document so that it works with both `publish_files` (Claude Code) and `publish_version` (Claude app). Its pure logic lives in one `<script id="logic">` block, which a node test extracts and runs. The plan data lives in the artifact db (`trip/meta`, `days/<date>`, `items/<id>`), written by Claude with the db tools and by the page with `claude.use("db")`. SKILL.md tells Claude when to publish, convert, change and export. The data schema lives in a reference file.

**Tech Stack:** Plain HTML, CSS and JS with no library. The map is inline SVG. Node 24 `node:test` and `node:vm` for tests. Artifact runtime contract 0.2.103 (`db`, `user` capabilities).

**Spec:** `docs/superpowers/specs/2026-12-06-trip-plan-page-design.md`

## Global Constraints

- Page: one HTML document, doctype first. No remote images and no fetch to other hosts. Scripts only inline. Values from the db go in with `textContent`, and links only if they start with `https://`.
- Page code reads `claude.use("db")` and `claude.use("user")`, branches on `null` (read-only view), uses a 10 s load timer, makes one write at a time per doc and only on change, and subscribes once per query.
- Declaration: `{db:{}, user:{}}`. Order for a new page: publish, then `declare_capabilities`, then `db_write`.
- Categories: `Travel`, `Activity`, `Tour / ticket`, `Food & drink`, `Accommodation`.
- Booking values: `Booked`, `No booking needed`, `Book now`, `Book 3 months before`, `Book 1 month before`, `Book 2 weeks before`, `Book 1 week before`, `Book 1 day before`.
- Buffer before a fixed item: 15 min. 30 min if travel is more than 30 min or `travelMode` is `car`.
- Times are rounded up to 5 minutes. Default day start is 09:00.
- Artifact title: "<Destination> <Mon YYYY> trip". The Google Doc export has the same name.
- Never write to a traveller's Google Sheet. Read it once, to convert it.
- `plugin.json` version 2.0.0.
- 44 px touch targets and 16 px inputs. Light and dark both read well. Nothing widens a 360 px screen.

## Review Focus

1. **Concurrent edit:** the traveller drags on the phone while Claude writes the same item from chat. Expected: the later write wins per item, the page re-renders from the snapshot, and nothing else in the day is lost. *Test: Task 1 `nextOrder` writes one item only; Task 4 backtest step "chat change while page open".*
2. **Day with no items, or only extras:** expected an empty-day message, the map showing only the base, and no crash. *Test: Task 1 `layoutDay([])`.*
3. **Item with no place (rest at base, a meal "at the base"):** expected it to be timed but left off the map and out of the Maps link. *Test: Task 1 `mapsDayUrl` skips items with no `lat`.*
4. **Item that runs past midnight, or a day start after a fixed item:** expected the times shown as they are, a clash flag on the fixed item, and no negative durations. *Test: Task 1 clash case with `dayStart` 10:00 and fixed 09:30.*
5. **db unavailable (signed out, offline, or no consent):** expected a read-only render of the last snapshot, a visible "not saved" line, and no silent loss. *Test: Task 2 manual check with the db stubbed to `null` and a rejecting `set`.*

---

### Task 1: Page logic block, with tests

**Files:**
- Create: `plugins/trip-planner/skills/trip-planner/assets/trip-page.html` (only the `<script id="logic">` block and a bare shell in this task)
- Create: `plugins/trip-planner/tests/logic.test.mjs`

**Interfaces:**
- Produces (globals defined in the logic block, all pure):
  - `toMin("HH:MM") -> number`, `fmt(min) -> "HH:MM"`
  - `layoutDay(dayStart: "HH:MM", items: Item[]) -> Row[]`. Takes items already filtered to one day, `kind:"main"`, and status not `skipped`, sorted by `order`. `Row = {id, start, end, fixed, clashMin, staleTravel, afterDark}`. `afterDark` needs `sunset` passed as a third argument `opts={sunset:"HH:MM"}`. A clash means `clashMin > 0`.
  - `nextOrder(before?: number, after?: number) -> number`: the midpoint, or ±1 at the ends, or 1 when both are absent.
  - `mapsDayUrl(base: {lat,lng}, items: Item[], mode) -> string`: the Google Maps `dir` URL, origin base, destination the last stop with a place, `waypoints` the rest joined with `|`, encoded.
  - `project(points: {lat,lng}[], w, h, pad) -> {x,y}[]`: equirectangular with a cos(mean lat) x-scale, fitted to the box.
  - `bookBy(items) -> Item[]`: items with `booking` not in {`Booked`, `No booking needed`}, sorted with `Book now` first, then by `bookBy` date, then the trip date.

- [ ] **Step 1: Write the failing tests** in `tests/logic.test.mjs`. The test reads the HTML, takes the text of `<script id="logic">` with a regex, and runs it in `vm.createContext({})`. Cases:
  - `layoutDay("09:00",[{id:"a",durationMin:60},{id:"b",durationMin:30,travelMin:12,travelFrom:"a"}])` gives a at 09:00–10:00, b at 10:15–10:45 (10:12 rounded up to 10:15), and b `staleTravel:false`.
  - Fixed reachable: `{id:"p",fixedTime:"11:00",durationMin:120,travelMin:20,travelFrom:"a"}` after a at 09:00–10:00 gives p at 11:00 with `clashMin:0`.
  - Clash: `layoutDay("10:00",[{id:"p",fixedTime:"09:30",durationMin:60}])` gives p at 09:30 with `clashMin` 45 (10:00 + 15 min buffer − 09:30).
  - Long travel buffer: travel 40 min, car. A fixed item at 11:00 with the previous item ending at 10:00 gives `clashMin` 10 (10:00 + 40 + 30 − 11:00 = 10).
  - Stale: b with `travelFrom:"x"` after a gives `staleTravel:true`.
  - Empty: `layoutDay("09:00",[])` gives `[]`.
  - After dark: `{outdoor:true}` ending after `opts.sunset` gives `afterDark:true`.
  - `nextOrder(1,2)===1.5`, `nextOrder(undefined,1)===0`, `nextOrder(3)===4`, `nextOrder()===1`.
  - `mapsDayUrl` skips an item with no `lat`. With 3 placed stops it contains `waypoints=` with 2 coordinates, and `travelmode=transit` for mode `transit`.
  - `project` keeps the points inside `[pad, w-pad]` and keeps west-to-east order.
  - `bookBy` puts `Book now` first and leaves out `Booked`.

- [ ] **Step 2: Run** `node --test plugins/trip-planner/tests/`. Expected: FAIL (the file or the functions are missing).
- [ ] **Step 3: Implement** the logic block in `assets/trip-page.html`.
- [ ] **Step 4: Run** `node --test plugins/trip-planner/tests/`. Expected: all pass.
- [ ] **Step 5: Commit** `trip-planner: page time layout, maps link and projection, with tests`.

### Task 2: The page UI

**Files:**
- Modify: `plugins/trip-planner/skills/trip-planner/assets/trip-page.html`

**Interfaces:**
- Consumes: Task 1 globals.
- Data read and written (the same shapes as the spec's Data section): `trip/meta`, `days/<YYYY-MM-DD>`, `items/<id>`. The page writes only `items/*` (order, day, durationMin, fixedTime, status, kind, title, notes, `updatedBy:"page"`, `updatedAt`) and `days/*.start`.

- [ ] **Step 1: Build the page.** Follow the spec's "Page (phone first)" and "Map" sections. Header with the day and day chips. SVG map (numbered pins, house pin, legs styled by mode with minute labels, stale legs faded). "Open route in Google Maps" link. The item list with the ≡ handle (pointer-event drag, times re-lay live), cut line, ➕ extras, day cost, route text with "~ recheck" once the day has changed since Claude wrote it (`days.updatedBy !== "claude"`). An item sheet (a dialog built into the page, not `confirm()`) with: move to day…, to tray, duration ±15, set or clear fixed time, done, skipped, edit, delete with an undo toast. One-level undo. Tabs: Days, Trip (overview map of bases), Book-by, Unscheduled. A save status mark. An empty state when the db has no `trip/meta`. Read-only when the db is `null`. The `<style>` opens with the five-line design comment from the artifacts guide.
- [ ] **Step 2: Verify the logic still passes:** `node --test plugins/trip-planner/tests/`. Expected: pass.
- [ ] **Step 3: Manual check.** Publish to a scratch artifact titled "Trip page test" with `publish_files`, declare `{db:{},user:{}}`, and `db_write` a 2-day sample with 5 items (one fixed, one with no place, one extra). Read back with `db_list`. Ask the traveller to open the link on their phone and confirm: drag, move day, fixed clash flag, map redraw, Maps link. Then stub the db as unavailable (publish a copy with the declaration removed) and confirm that the page is read-only with a note. Delete the scratch artifact only if the traveller says so.
- [ ] **Step 4: Commit** `trip-planner: trip page UI with map, drag reorder and item actions`.

### Task 3: Skill text, schema reference and version

**Files:**
- Create: `plugins/trip-planner/skills/trip-planner/references/trip-page.md` (the data schema with every field and its type and meaning, as in the spec. The publish steps. The conversion steps from the spec's "Converting a 1.x sheet". The export steps)
- Modify: `plugins/trip-planner/skills/trip-planner/SKILL.md`: the task list at the top (item 5), section 0 (the page is the plan: find it by title, else ask for the link; a 1.x sheet link means convert), section 5 (the chat no longer has day blocks once the page exists; fallback to day blocks when there is no artifact tool), section 6 (read first, write only the changed items, recheck travel and set `travelFrom`), section 7 (read and write the page data, not the sheet), section 8 (replaced by "Trip page", which links to the reference)
- Delete: `plugins/trip-planner/skills/trip-planner/assets/trip-sheet-template.xlsx`
- Modify: `plugins/trip-planner/.claude-plugin/plugin.json` (2.0.0, description mentions the page), `.claude-plugin/marketplace.json` (the same description)

- [ ] **Step 1: Write the reference and edit SKILL.md.** Name actions, not tools ("publish the page with your artifact tool", "write the data with the db write action": `db_write` here, `write_db` in the Claude app). Keep the existing plain style.
- [ ] **Step 2: Check:** `grep -n -i "sheet\|xlsx" plugins/trip-planner -r`. Expected: only conversion mentions.
- [ ] **Step 3: Commit** `trip-planner 2.0.0: the plan is an editable artifact page; the trip sheet is removed`.

### Task 4: Backtest A, convert the Scotland sheet

Sheet: `14Mq2GN3BmVrm48nye5PQgTN9GNVil6ZlYBzx2ZzgNAQ` ("Dec 26 Scotland"). Read-only.

- [ ] **Step 1:** Follow `references/trip-page.md` conversion exactly as written, with no knowledge from outside the skill. Publish "Scotland Dec 2026 trip", declare, write, and read back.
- [ ] **Step 2:** Check that the row count in the sheet equals the item count, and that each day's derived times are within 30 min of the sheet's times. List the differences.
- [ ] **Step 3:** Scenarios, each checked by reading the db back and viewing the page: reorder within a day, move an item to another day, change a booked time to cause a clash, a change from chat while the page is open ("swap Tue and Wed dinners"), an on-the-trip replan ("it's 14:00 on 31 Dec, raining, we're tired"), and export to a Google Doc.
- [ ] **Step 4:** Fix each problem in the skill or the page (with a test for a logic bug). Commit each fix. Re-run the affected scenario.

### Task 5: Backtest B, plan from scratch

- [ ] **Step 1:** Dispatch a fresh subagent with only the skill folder and the trip facts taken from the sheet (dates, bases, travellers, the items the traveller chose). It runs the skill end to end to a published page "Scotland Dec 2026 trip (fresh)".
- [ ] **Step 2:** Compare with Backtest A and the sheet: coverage of the traveller's items, pacing, fixed items, booking links, map data present. Fix gaps in the skill. Commit.

### Task 6: Writing clean-up

- [ ] **Step 1:** Run superpowers:writing-skills over SKILL.md and the references. Remove rules that are overly specific (named venues, one-off examples written as rules, rules that only one past trip needed). Keep the existing Simplified Technical English style (writing-skills:asd-ste100). List each removed rule in the commit message.
- [ ] **Step 2:** `node --test plugins/trip-planner/tests/` passes. Re-run one scenario from Task 4 on the cleaned skill.
- [ ] **Step 3: Commit** `trip-planner 2.0.0: writing clean-up`.

### Task 7: Ship to the marketplace

- [ ] **Step 1:** Run the whole-branch review. Merge `trip-plan-page` into `main` (fast-forward) and push `origin main`.
- [ ] **Step 2:** Build the Claude app zip: `cd plugins/trip-planner/skills && zip -r ~/Downloads/trip-planner.zip trip-planner`. Tell the traveller how to update: `/plugin marketplace update davidshi-dev` in Claude Code, and upload the zip at Customize > Skills in the Claude app.
- [ ] **Step 3:** Remove the merged worktree and branch. Ask before removing the old `trip-planner-booking-checks` worktree, whose changes are now in this branch.
