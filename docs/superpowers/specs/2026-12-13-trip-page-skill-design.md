# Trip page: overview, draft, validate, and its own skill

## Why
The traveller wants one trip page that has the same look on every run, works well on a phone, and gives an overview of the whole trip at a glance. Bookings must match the plan, so dates, times and places are never planned wrongly. The planner must never make the page while it is missing facts.

## Goals
- Four tabs, in this order: **Overview · Days · Bookings · Draft**.
- **Overview:** one scrolling page for the whole trip.
  - A header shows the destination, the dates, the travellers, the stays (with the number of nights at each) and "X of Y booked".
  - Below it is a timeline with one line for each day: the date, the title, 2 to 4 highlights (with fixed times), a booking dot, and a "backup ready" badge.
  - The traveller taps a day to open it in Days.
- **Draft** replaces Unscheduled. It holds the ideas that have no day yet.
  - The traveller can add, edit or move an idea onto a day.
  - **Ask Claude** proposes new ideas, or moves ideas onto days. The page applies them only after the traveller taps Apply.
- **Validate** on Bookings sends the chat linked to the page a list of every booking: its link, its files (asset ids), and the plan's date, time and place for it.
  - The chat checks each link and file, replies in the thread with each mismatch, and fixes the plan when the traveller says yes.
  - It uses the `comments` capability:
    1. `create` posts part 1 of the list.
    2. `reply` posts each middle part.
    3. `sendToClaude` sends the last part on the same thread, so Claude starts only once.
  - If `canSendToClaude()` is not `"available"`, the button becomes **Copy for Claude** and copies the list to the clipboard.
- A new skill, **trip-page**, goes in the trip-planner plugin.
  - It owns the page file, the map script and the page notes.
  - It builds the page only when the plan passes a fact check. If the plan fails, it asks the traveller for the missing facts.
  - It publishes the page file unchanged on every run.
  - It handles the Validate threads.
- The **trip-planner** skill hands off to trip-page and does not build the page itself.

## Non-goals
- The page does not read booking sites; the CSP blocks other hosts. The chat does the reading.
- No new plugin, and no version bump (the version stays 1.3.0).
- No redesign of the Days tab.

## Constraints
- The page file stays a single HTML file, the same for every trip, and all trip data goes in the db.
- **Capability order:** declare `comments` first, then publish the page code that uses it.
- Comment text is at most 4 KiB, so split the Validate list into parts of at most 3,500 bytes.
- **Old links:** `#trip` opens Overview and `#tray` opens Draft.
- Mobile first: the layout must work at 375 px and in dark mode.

## Approaches (chosen in conversation)
- **Packaging:**
  - **Chosen:** a new skill in the same plugin. The plugin keeps one install and two skills.
  - Rejected: a separate plugin, which needs 2 installs.
  - Rejected: one bigger skill, which has a weaker gate.
- **Validate:**
  - **Chosen:** hand off to the linked chat, by the traveller's choice.
  - Rejected: `sample` on the page, because it cannot open links or PDFs.

## Decided by me (calls the traveller can correct)
- **Default tab:** Days (today) on a trip date. On any other date, Overview.
- **Highlights:** the main-plan items that are not skipped and are not untimed food. Take the first 4, in plan order.
- **Draft Ask Claude ops:** only `add {title, minutes, notes}` and `day {id, day}`, for draft ids only.
- **The gate (trip-page skill):**
  - Every trip date has a day.
  - Every night has a stay that the traveller confirmed (an address or an area).
  - Every fixed booking has a time.
  - Every day has at least 1 main item with a duration.
