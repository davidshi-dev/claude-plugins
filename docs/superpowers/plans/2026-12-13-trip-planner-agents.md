# Trip planner agents and untimed meals Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Unbooked meals show no time, check-in and rest stop being items, and the planner gets parallel research agents and a plan critic, proven by a before/after test loop.

**Architecture:** A pure `timeLabel` helper in the page's logic script decides the shown time. Two plugin agents (`agents/*.md`) are dispatched by SKILL.md: researchers between anchors and layout, the critic before publish. Evals live under `docs/`, not in the shipped plugin.

**Tech Stack:** Markdown skill and agent files, a single-file HTML page (vanilla JS), `node --test`, `python3 -m unittest`.

**Spec:** `docs/superpowers/specs/2026-12-13-trip-planner-agents-design.md`

## Global Constraints

- Version stays `1.3.0` in `plugins/trip-planner/.claude-plugin/plugin.json`. No bump.
- All work on branch `trip-plan-page` in `.worktrees/trip-plan-page`.
- Writing style: the skill's plain style (short sentences, "Do not …", no jargon), matching the SKILL.md as it is.
- Agents: `trip-researcher` (tools: WebSearch, WebFetch), `plan-critic` (no tools).
- Critic: at most 2 rounds. It returns `PASS` or lines `Day n · rule · problem · fix`.
- Researcher returns `n. value · source URL` or `n. (est.) value · why`, then `Surprises:`.
- Without the Agent tool, the planner researches inline and checks the plan against `agents/plan-critic.md` itself.
- Test runs never publish pages, except one Scotland page at the end.
- Tests: `node --test 'plugins/trip-planner/tests/*.test.mjs'` and `python3 -m unittest discover -s plugins/trip-planner/tests -p 'test_*.py'` must pass after every task.

## Review Focus

- A booked dinner (`fixedTime` set, `Food & drink`) still shows 🔒 and its time: test in Task 2.
- An unbooked meal with `notBefore` still waits for that time in the layout (only the label changes): test in Task 2.
- Live drag relabel (`trip-page.html` drag handler) uses the same label as the list, so a meal doesn't regain "~13:00" mid-drag: Task 2 Step 3 changes both call sites.
- The critic invents violations on a clean plan: Task 3 runs it on a clean plan and expects `PASS`.
- A researcher marks a fact verified with no URL: Task 3 checks each returned line has a URL or "(est.)".

---

### Task 1: RED baseline on the current skill

**Files:**
- Create: `docs/superpowers/evals/2026-12-13-agents/scenarios.md`
- Create: `docs/superpowers/evals/2026-12-13-agents/rubric.md`
- Create: `docs/superpowers/evals/2026-12-13-agents/red-<scenario>.md` (3 files, run outputs + scores)

**Interfaces:**
- Produces: `rubric.md`, the scoring list Tasks 3 and 5 reuse, and the RED scores Task 5 compares against.

- [ ] **Step 1: Write `scenarios.md`** with three briefs, each a complete intake so no questions are needed:
  - `scotland`: 2 adults, 27 Dec 2026–2 Jan 2027, fly London→Inverness Sun 27 Dec 09:00 lands ~11:00, car pick-up 12:30 returned at Edinburgh Waverley by 12:30 on 30 Dec. Booked: Urquhart Castle 27 Dec, Highland Wildlife Park 29 Dec, Johnnie Walker Experience 30 Dec 19:30, Edinburgh Castle 31 Dec 10:00, gastropub 31 Dec 20:30, train to London 2 Jan 17:00. Interests: snowboarding (28 Dec Cairngorm), scenery, Hogmanay fireworks. Mid-range, balanced pace. Bases: Aviemore, then Edinburgh.
  - `city-kids`: 2 adults + kids aged 4 and 7, Lisbon, 4 days in May 2027, no car, mid-range, slow pace, no bookings.
  - `road-trip`: 2 adults, 12 days in New Zealand South Island, Mar 2027, car, 4+ bases, mid-range, nature and food first.
- [ ] **Step 2: Write `rubric.md`**: the critic checklist from the spec (buffers, chained fixed items, two strenuous items in a day, 12-hour day, light days, energy curve, backtracking, alternatives only where weather or closure is a risk, leg handoffs, needs-daylight after sunset, last entry, book-by order, budget), plus 4 counts: timed unbooked meals, logistics items (check-in, bag drop, rest), alternatives on items that can't fail, facts with no source or "(est.)".
- [ ] **Step 3: Run each scenario once** by sending a general-purpose subagent: "Read `plugins/trip-planner/skills/trip-planner/SKILL.md` and follow it for this trip: <brief>. Today is 2026-12-13. Do not publish a page and do not ask questions: write the summary and all day blocks in the section 5 format to <red-file>." Send all 3 at once.
- [ ] **Step 4: Score** each output against `rubric.md` by hand. Append the scores and quoted examples to each red file.
- [ ] **Step 5: Commit**: `git add docs/superpowers/evals && git commit -m "Evals: RED baseline for trip-planner agents"`

### Task 2: Unbooked meals show no time on the page

**Files:**
- Modify: `plugins/trip-planner/skills/trip-planner/assets/trip-page.html` (logic script near `layoutDay` ~line 111; `itemRow` ~line 441; drag relabel ~line 576)
- Modify: `plugins/trip-planner/skills/trip-planner/references/trip-page.md` (`category` row)
- Test: `plugins/trip-planner/tests/logic.test.mjs`

**Interfaces:**
- Produces: `timeLabel(row, item) -> string` in the `<script id="logic">` block. `''` for an untimed meal, `fmt(row.start)` for a fixed item, `'~' + fmt(row.start)` otherwise. Also `untimed(item) -> boolean`: `item.category === 'Food & drink' && !item.fixedTime`.

- [ ] **Step 1: Write the failing tests** (add `timeLabel`, `untimed` to the `Object.assign` export line at the top of the test file):

```js
test('an unbooked meal shows no time but still takes its place in the day', () => {
  const items = [
    { id: 'a', durationMin: 120 },
    { id: 'l', category: 'Food & drink', durationMin: 60, notBefore: '12:30' },
    { id: 'b', durationMin: 60 },
  ];
  const rows = L.layoutDay('09:00', items);
  assert.equal(L.timeLabel(rows[1], items[1]), '');
  assert.equal(L.fmt(rows[1].start), '12:30');
  assert.equal(L.timeLabel(rows[2], items[2]), '~13:30');
});

test('a booked meal keeps its fixed time', () => {
  const it = { id: 'd', category: 'Food & drink', fixedTime: '20:30', durationMin: 60 };
  const rows = L.layoutDay('09:00', [it]);
  assert.equal(L.timeLabel(rows[0], it), '20:30');
  assert.equal(L.untimed(it), false);
});
```

- [ ] **Step 2: Run** `node --test 'plugins/trip-planner/tests/*.test.mjs'`. Expected: the 2 new tests FAIL (`timeLabel is not defined`).
- [ ] **Step 3: Implement** `untimed` and `timeLabel` in the logic script. In `itemRow`, use `timeLabel(r, it)` for the `.t` span, and drop the "after …" small label when `untimed(it)`. In the drag handler, use `timeLabel(rows[i], items[i])`.
- [ ] **Step 4: Run both test commands.** Expected: all pass (23 node, 7 python).
- [ ] **Step 5: Update `references/trip-page.md`**: add to the `category` row: "A `Food & drink` item with no `fixedTime` shows no time on the page. Its `durationMin` and `notBefore` still count."
- [ ] **Step 6: Phone check:** headless Chrome at 375 px on the page with a seeded day holding a lunch and a booked dinner. Expected: no time beside the lunch, "🔒 20:30" style fixed time beside the dinner.
- [ ] **Step 7: Commit**: `trip-planner: unbooked meals show no time on the page`

### Task 3: The two agents

**Files:**
- Create: `plugins/trip-planner/agents/trip-researcher.md`
- Create: `plugins/trip-planner/agents/plan-critic.md`
- Create: `docs/superpowers/evals/2026-12-13-agents/critic-check.md`

**Interfaces:**
- Produces: agent names `trip-researcher` and `plan-critic` (frontmatter `name`). The input and output formats in Global Constraints. `plan-critic.md` holds the checklist under the heading `## Checklist`, which SKILL.md (Task 4) points to for the no-subagent fallback.

- [ ] **Step 1: Write `trip-researcher.md`**: frontmatter `name`, `description` ("Use when the trip-planner skill needs a batch of trip facts verified…"), `tools: WebSearch, WebFetch`. Body: the input (area, dates, numbered facts), the source order from SKILL.md section 2 (operator, transit and venue sites first; official and newest wins; disagreement → ❓), the exact return format, nothing else in the reply.
- [ ] **Step 2: Write `plan-critic.md`**: frontmatter that gives it no tools (check the Claude Code agent docs for how to say none; if it can't be none, give only `Read`). Body: the input, `## Checklist` (the rubric's rule list, each line with the SKILL.md value: 15/30 min buffers, 12-hour day, 15% free, etc.), the return format, and "Do not suggest new sights. Do not restyle. Only rules."
- [ ] **Step 3: Critic check, planted.** Take the Scotland RED output from Task 1. Plant 3 violations (a timed unbooked lunch, a fixed item 5 min after a 40 min drive, two strenuous items on one day). Send `plan-critic` 3 times. Expected: each run lists all 3 and invents none that aren't real. Read every line.
- [ ] **Step 4: Critic check, clean.** Fix the RED plan's real violations by hand and send it 3 times. Expected: `PASS`, or only real violations.
- [ ] **Step 5: Researcher check.** Send `trip-researcher` 5 Scotland facts (Urquhart Castle last entry 27 Dec, Cairngorm lift pass price, Edinburgh sunset 30 Dec, Waverley car return location, First Footin' 2027 dates). Expected: 5 lines in the format, each with a URL or "(est.)", then `Surprises:`.
- [ ] **Step 6:** Record the outputs and verdicts in `critic-check.md`. Fix the agent wording and re-run any step that failed.
- [ ] **Step 7: Commit**: `trip-planner: trip-researcher and plan-critic agents`

### Task 4: SKILL.md uses the agents and drops logistics times

**Files:**
- Modify: `plugins/trip-planner/skills/trip-planner/SKILL.md`: section 2 (Research, line ~68), 4 "Day structure" (lines ~115 and ~117: rest → `notBefore` gap), 4 "Flexibility" (line ~243), 5 "Day by day" (example lines ~293 and ~295, the list of what each block contains), 6 Changes, 8 Trip page.
- Modify: `README.md` (Claude app line)

**Interfaces:**
- Consumes: agent names and formats from Task 3. `## Checklist` in `agents/plan-critic.md`.

- [ ] **Step 1: Section 2:** add at the top: "With the Agent tool, after you choose the base and the anchors (section 3 and the fixed items), write the facts to check as a numbered list for each area. Send 2 to 4 `trip-researcher` agents at once, one area each. Use their lines as the facts. Without the Agent tool, check the facts yourself."
- [ ] **Step 2: Logistics:** the Flexibility bullet becomes: approximate times for activities, no time for an unbooked meal, a booked meal is fixed. Add: "Check-in, bag drops and rest are not items. Put them in the note of the travel item. Plan rest as a gap: give the next item a `notBefore`." Change lines ~115 and ~117 to that gap. Example lines become `Lunch, Tascantiga, Sintra: petiscos · €€` and `Dinner, Chiado · €€ · ~21:30 Fado at a small tasca ⚠️ book`.
- [ ] **Step 3: Critic step:** a new subsection at the end of section 5, "Check before you show it": send the day blocks and trip facts to `plan-critic`, fix each line, send again, maximum 2 rounds, put what is left under "Assumptions and open questions". Without the Agent tool, check the plan against `## Checklist` in `../../agents/plan-critic.md` yourself.
- [ ] **Step 4: Section 6:** "A change that touches 2 or more days or moves a fixed item goes through the critic again."
- [ ] **Step 5: README:** add a line that the zip has no agents, so the Claude app does the research and the check in the one chat.
- [ ] **Step 6: Grep** SKILL.md for `~1[0-9]:[0-9][0-9] (Lunch|Dinner)` and `check-in` used as an item. Expected: none.
- [ ] **Step 7: Run both test commands.** Expected: all pass.
- [ ] **Step 8: Commit**: `trip-planner: research agents, critic check, untimed meals in the skill`

### Task 5: GREEN run and the Scotland page

**Files:**
- Create: `docs/superpowers/evals/2026-12-13-agents/green-<scenario>.md` (3 files)
- Create: `docs/superpowers/evals/2026-12-13-agents/summary.md`

- [ ] **Step 1: Run each scenario** with the new skill. The main session plays the planner and follows SKILL.md. `trip-researcher` and `plan-critic` run as real subagents. Do not publish. Write the output to the green file.
- [ ] **Step 2: Score** with `rubric.md`. Expected for each scenario: 0 timed unbooked meals, 0 logistics items, every fact sourced or "(est.)", and no rubric rule worse than RED.
- [ ] **Step 3:** If a scenario fails, fix the skill or agent wording, re-run that scenario, and note what changed in `summary.md`.
- [ ] **Step 4: Scotland page:** publish the GREEN Scotland plan as one private page "Scotland Dec 2026 trip (agents run)" for the traveller to compare. Give the link.
- [ ] **Step 5: Write `summary.md`:** a RED vs GREEN table per scenario and rubric line, plus the cost (subagent count and tokens per run).
- [ ] **Step 6: Commit**: `Evals: GREEN run for trip-planner agents`
