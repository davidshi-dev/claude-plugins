# Trip page skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Overview, Days, Bookings and Draft tabs, plus a Validate handoff to the linked chat. The page and its notes move into a new `trip-page` skill that has an information gate.

**Architecture:**
- **Pure logic:** new functions go in `<script id="logic">` and are unit-tested in node vm.
  - `overviewOf`
  - `draftOpsToChanges`
  - `validateList`
  - `splitParts`
  - `defaultTab`
- **UI:** new code goes in the app script and is checked by rendering at 375 px.
- **Skill files:** they move with `git mv`.

**Tech Stack:** a single HTML file, node:test, python unittest, and the artifact capabilities db, sample, assets and comments.

**Spec:** `docs/superpowers/specs/2026-12-13-trip-page-skill-design.md`

## Global Constraints
- The version stays 1.3.0. Everything goes on the branch `trip-plan-page`.
- The page file is published unchanged for every trip.
- Comment parts are at most 3,500 bytes of UTF-8.
- **Old links:** `#trip` opens Overview and `#tray` opens Draft.
- **Tests:**
  - `node --test plugins/trip-planner/tests/`
  - `python3 -m unittest discover -s plugins/trip-planner/tests -p 'test_*.py'`

## Review Focus
- A trip with no stays, or with stays on some nights only: the Overview still renders, and the stays line skips the nights without a stay.
- A booking title with multi-byte characters, such as "Café ☕": `splitParts` never cuts inside a character.
- Draft Ask Claude returns an op for a day item: the op is rejected, because only drafts can change.
- `comments` is null or `forbidden`: the button falls back to Copy for Claude.
- A day with only food items: highlights is empty and the line still shows the title.

---

### Task 1: Move the page into a new `trip-page` skill

**Files:**
- Move: `skills/trip-planner/{assets/trip-page.html, references/trip-page.md, scripts/basemap.py}` to `skills/trip-page/…`
- Create: `skills/trip-page/SKILL.md`
- Modify:
  - `skills/trip-planner/SKILL.md` section 8, and section 3's pointer
  - `tests/logic.test.mjs` path
  - `tests/test_basemap.py` path
  - `README.md` zip line: zip both skills
- Test: `tests/checklist.test.mjs`. Add the test `trip-page skill holds the page and the gate`.

The test asserts that:
- `skills/trip-page/assets/trip-page.html` exists.
- `skills/trip-planner/assets` does not exist.
- The trip-page SKILL.md contains `## Before you build` and `unchanged`.
- trip-planner section 8 names `trip-page`.

`trip-page/SKILL.md` covers 4 things:
- **description:** "Use when a trip plan is ready to go on a trip page, a trip page must change, or a Validate bookings comment arrives from one."
- **Before you build (the gate):** the spec's 4 checks. Ask for the missing facts and never guess them.
- **Make:** publish `assets/trip-page.html` unchanged, then declare `{"db":{},"user":{},"sample":{},"assets":{},"comments":{}}`. Then write the data. Then follow `references/trip-page.md`.
- **Validate:** read each link (web fetch) and each asset (`read_asset`). Compare the date, time and place with the plan. Reply in the thread with one line for each booking: ✅ or ❌ and the reason. Write a fix only after the traveller says yes.

- [ ] Write the test, and watch it fail.
- [ ] Move the files and write the skills.
- [ ] Watch all the tests pass.
- [ ] Commit.

### Task 2: Overview tab and tab order

**Files:** `skills/trip-page/assets/trip-page.html`, `tests/logic.test.mjs`

**Interfaces, produced:**
- `overviewOf(meta, days, items)` returns:
  - `{ stays: [{ base, nights }], booked, total, days: [{ id, title, base, highlights: [{ title, time }], backup, open }] }`
  - `time` is the item's `fixedTime` or null.
  - `open` counts the items that still need a booking.
- `defaultTab(today, dayIds)` returns `'days'` when today is in `dayIds`, else `'overview'`.

**Tests:**
- Highlights:
  - They take only the first 4 main, unskipped, non-food items in plan order.
  - They skip the backup plan's items.
  - They carry the fixed time.
- `stays` groups consecutive nights.
- A day with only food has `highlights: []`.
- `defaultTab` returns `'days'` for a trip date and `'overview'` otherwise.

**UI:**
- **Tabs:** `overview, days, book, draft`, labelled "Overview · Days · Bookings · Draft".
- **Routes:** `#trip` goes to `overview` and `#tray` goes to `draft`.
- `viewOverview`:
  - A header card in accent green with the title, dates, travellers, stays and booked count.
  - A timeline list: a left rail, a dot per day, the title, the highlights as chips, and a "Backup ready" badge.
  - It must fit 375 px.

- [ ] Write the test, and watch it fail.
- [ ] Write the code until the test passes.
- [ ] Render the page at 375 px, in light and dark.
- [ ] Commit.

### Task 3: Draft tab with Ask Claude

**Interfaces, produced:**
- `draftOpsToChanges(ops, items, dayIds, newId)` returns `{ changes: [{ path, patch }], rejected }`.
- `add` makes `items/<newId(i)>` with these fields:
  - `title`, at most 120 characters
  - `durationMin`, clamped to 15–720 (60 by default)
  - `notes`
  - `day: null`, `kind: 'main'`, `status: 'planned'`, `category: 'Activity'`
- `day` moves a draft id onto a date in `dayIds`. It rejects these cases:
  - an id with a day, so it is not a draft
  - an unknown date
  - a missing title

**Tests:**
- Each op kind, accepted.
- Each rejection.

**UI:**
- `viewDraft`: idea cards in the `.cards` grid, "+ Add idea" with no day, and an "Ask Claude about ideas" dialog.
  - The dialog prompt carries the drafts, the trip days and the day titles. The model answers `{reply, ops}`.
  - The page applies the ops through `act` after Apply.
- The item sheet's day select says "Draft" in place of "Unscheduled". So does the move toast.

- [ ] Write the test, and watch it fail.
- [ ] Write the code until the test passes.
- [ ] Render the page and check it.
- [ ] Commit.

### Task 4: Validate on Bookings

**Interfaces, produced:**
- `validateList(days, items)` returns a string with one line for each booked item, each stay and each open item:
  - `- <title> | plan: <day label> <time or 'any time'> | place: <base of that day> | link: <url or none> | files: <asset ids or none>`
  - The header line is `Validate these bookings against the trip plan. Open each link and file; list every date, time or place that does not match, and offer the fix.`
- `splitParts(text, max=3500)` returns string[]:
  - It splits at line ends.
  - Each part is at most `max` UTF-8 bytes.
  - A single line that is too long is cut at a code-point boundary.

**Tests:**
- A stay line shows its nights.
- File ids are listed.
- Parts stay at most 3,500 bytes with "Café ☕" lines.
- Joining the parts gives the original text back.

**UI:**
- A "Validate with Claude" button in the `.bsum` card.
- On click:
  1. Get `comments` from `claude.use('comments')`.
  2. If `canSendToClaude()` returns `'available'`:
     1. Call `create({anchor: await anchorFor(btn), text: parts[0]})`.
     2. Reply with the middle parts.
     3. Call `sendToClaude({threadId, text: last})`. If there is one part, send it with `{anchor, text}`.
     4. Toast "Sent to Claude. The answer comes in the comment thread."
  3. Otherwise: `navigator.clipboard.writeText(text)`, then toast "Copied. Paste it into the chat with Claude."
- Errors keep the list. They map these codes to a short toast:
  - `consent_required`
  - `claude_unavailable`
  - `thread_limit`
  - `rate_limited`
- Update the declare line in `references/trip-page.md`.

- [ ] Write the test, and watch it fail.
- [ ] Write the code until the test passes.
- [ ] Render the page and check it.
- [ ] Commit.

### Task 5: Scotland page

- Declare the capabilities with `comments` on slug `3136d9ef-dc32-400e-b810-1088c8ce73d4`.
- Then publish the new page file (`base_version` = live).
- Check that `read_declaration` shows comments.
- Leave the data unchanged.
