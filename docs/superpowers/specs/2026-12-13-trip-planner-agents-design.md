# Trip planner: research agents, a plan critic, and untimed meals

Date: 2026-12-13 · Plugin: `trip-planner` · Builds on the trip plan page, same branch · Version stays 1.3.0

## Intent

Two things the traveller wants on top of the trip page:

1. **Less detail.** Meals, check-in and rest do not need a time slot. On the page today
   every item gets a derived time ("~13:00 Lunch", "~19:30 Dinner"). In the 1.x sheet
   "Check in + Dinner 17:30–21:30" was a block. Neither earns its place.
2. **Subagents where they help.** One planner keeps the whole trip, because most
   planning mistakes happen where legs meet, and pacing, the rest day and the budget
   cover the whole trip. Subagents take on the two jobs where a fresh context helps:
   checking facts in parallel (faster, and it keeps search results out of the
   planner's context), and an unbiased review of the finished plan.

## Goals

- Meals show as a line with no time unless they are booked. Check-in, bag drop and rest are not items.
- Each fact the plan depends on is checked by a research agent, with a source, or is marked (est.).
- Every first plan and every big change passes a critic before the traveller sees it.
- With no subagent tool (the Claude app), the planner does both jobs itself, as the skill does today.

## Non-goals

- One planner per leg (see Approaches).
- Agents talking to each other directly. The planner passes everything between them.
- Any change to the page's drag, map or db model beyond the meal display.

## Anti-goals

- The plan reads as written by several authors, or breaks where two legs meet.
- Agents return more detail and it leaks onto the page.
- The critic loops: more than 2 rounds, or rewriting the plan's taste in place of finding broken rules.

## Approaches

1. **Split by leg:** one planner per part of the trip, coordinating where legs meet. Rejected:
   the hardest problems sit in the handoffs and the trip-wide rules, and you pay for
   several cold starts. Only worth it for 2+ week trips with many bases.
2. **One planner, with research agents and a critic (chosen by the traveller).**
3. **One planner, no subagents:** the skill today. Research floods the context, and nothing checks the plan independently.

For meals: (a, chosen, my call) a Food & drink item with no `fixedTime` shows no time on the
page and in chat, but its duration still counts in the layout, because lunch takes an hour.
(b, rejected) Taking meals out of the item list: then the later times ignore lunch, and a
booked dinner can't be a fixed item.

## Design

### Files

```
plugins/trip-planner/
  .claude-plugin/plugin.json              stays 1.3.0
  agents/trip-researcher.md               new
  agents/plan-critic.md                   new
  skills/trip-planner/SKILL.md            research step, critic step, meal rule
  skills/trip-planner/assets/trip-page.html   untimed meal display
  skills/trip-planner/references/trip-page.md untimed meal display
  tests/logic.test.mjs                    a case for the untimed meal
```

### Meals and logistics

- Page: an item with category `Food & drink` and no `fixedTime` shows no time label. The
  layout still adds its `durationMin`, and `notBefore` still applies (so dinner stays in
  the evening). A booked meal keeps 🔒 and its time.
- SKILL.md: meals are written `Lunch, Tascantiga: petiscos · €€` with no "~13:00", in both
  the chat day block and the example. Check-in, bag drop and rest are not items. Put them in
  the travel item's note ("bags at the hotel, check-in from 15:00").
- A dinner at the end of the day needs no duration (0). The 12-hour day still counts meals.

### trip-researcher (agent)

- Input from the planner: one area, the dates, and a numbered list of facts. Each fact has
  the place, the date and the question (hours on that date, last entry, price, lead time,
  availability on the date, the operator's booking link, a travel time A→B, sunrise and
  sunset, events, closures).
- Returns one line per fact: `n. value · source URL`, or `n. (est.) value · why`. Then
  "Surprises:" for closures, events or strikes it hit and wasn't asked about. Nothing else.
- Tools: web search and web fetch.
- The planner sends 2–4 researchers at once, grouped by area, after choosing the base and
  fixing the anchors, and before laying out the days.

### plan-critic (agent)

- Input: the plan (the day blocks in the chat format, with the times the page derives) and
  the trip facts (dates, flights, bookings, who's going, pace).
- Checklist, from the SKILL.md rules: buffers before fixed items, chained fixed items, two
  strenuous items in one day, the 12-hour day, light days, the energy curve, backtracking,
  timed meals or logistics as items, alternatives only where weather or a closure is a risk,
  handoffs where legs meet (car return, base change, arrival and departure buffers),
  needs-daylight items after sunset, last entry, book-by order, the budget against the target.
- Returns `PASS`, or one line per violation: `Day n · rule · the problem · the fix`.
  It does not suggest new sights or restyle the plan.
- Tools: none. It reads only what it's given.
- The planner fixes and re-sends. After 2 rounds, it lists what's left under "Assumptions".
  The traveller sees the plan only after it passes, or after 2 rounds.

### SKILL.md flow

Intake → base and anchors → fact list → researchers (parallel) → lay out the days → critic
(≤2 rounds) → publish the page and write the data. Changes from chat that touch 2+ days or
move a fixed item go back through the critic. Smaller ones don't.

If the Agent tool is not available, research inline and check the plan against the critic's
checklist yourself (SKILL.md points to `agents/plan-critic.md` for the list).

## Testing (subagent loop)

- **Scenarios:**
  - Scotland, 27 Dec–2 Jan (the traveller's real trip, with its bookings)
  - a 4-day city trip with two young children
  - a 12-day road trip with 4+ bases
- **RED:** run each scenario with the skill as it is now. Score it with the critic checklist plus:
  timed meals or logistics, extra alternatives, broken handoffs, facts with no source.
- **GREEN:** run with the new skill. Subagents can't start their own subagents, so I'll run the
  planner myself, and the researchers and critic as real subagents. For the critic, also
  plant 3 known violations in a plan and check that it catches all of them and invents none.
- Page: `node --test` for the untimed meal case. A 375 px headless check that meals show no time.
- Test pages stay local (not published), except one Scotland page the traveller can open to compare.

## Left to the builder

- The exact agent prompt wording, in the skill's plain style. Batch sizes per researcher.
- Whether SKILL.md sends the critic the db JSON or the chat-format blocks (proposal: blocks, because they're shorter and the rules are written for them).

## Branch housekeeping

- All of this goes on `trip-plan-page` with the trip page, as one branch, at version 1.3.0.
- The `trip-planner-booking-checks` worktree's uncommitted changes match commit `1dd82ee`
  (1.3.0) on this branch line for line. Its branch has no commits of its own. Remove it once the traveller agrees.
