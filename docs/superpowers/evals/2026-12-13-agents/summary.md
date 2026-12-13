# RED vs GREEN: trip-planner agents and untimed meals

RED = the skill before this change (one planner, no agents). GREEN = the new skill: 4 researchers per trip, the plan critic for up to 2 rounds, untimed meals. All scored by hand with rubric.md.

| Count | city-kids RED → GREEN | scotland RED → GREEN | road-trip RED → GREEN |
|---|---|---|---|
| A. Timed unbooked meals | 7 → **0** | 12 → **0** | 20 → **0** |
| B. Logistics as items | 5 → 2 | 5 → 3 | 10 → 3 |
| C. Alternatives that can't fail | 1 → 0 | 0 → 0 | 0 → 0 |
| D. Unbacked facts | ~6 → ~1 | ~10 → ~2 | ~10 → ~2 |
| Rule breaks (rules 1–13) | 0 → 0 | 2 → 0 | 3 → 0 (1 declared transit exception) |

No rubric line got worse.

## What the research added that RED missed
- Scotland: Cairngorm lifts closed for lack of snow on 13 Dec, a past Hogmanay closure of Calton Hill, Princes Street closed on 31 Dec afternoon, no ScotRail on 1 Jan.
- City-kids: the Oceanário price is by time slot, the airport fixed taxi fare, evening line works on the Cascais line, a Sporting home match on departure day.
- Road-trip: Mount Cook rooms sell out 4–6 months ahead (now the first booking), the Motatapu event weekend, Frankton road works on the airport day.

## Wording fixes made during the loop
1. Critic rule 4: both day-length exceptions (late night, declared travel day). Fixed a false positive.
2. Critic rule 8: report free time only under 10%.
3. Researcher: give each line in about 25 words.
4. Researcher: copy the row and column asked (it read civil twilight as sunset, 21:09 for 20:39, with a source link). Caught by me, not by the system.
5. Critic rule 10: "⚠️ book" means not booked yet, so no time. Fixed 3 false positives on road-trip. Round 2 then caught the Scotland planner adding 🔒 19:00 to unbooked dinners.
6. Critic rules 7 and 8: the 🧭 line % is the transit share, not free time. All earlier free-time findings were false positives. The Scotland planner spotted it.
7. SKILL.md: a rest gap is not a line in a day block. Planners wrote "Rest gap: …" and "(notBefore …)" lines, which make up most of the remaining B count.

Fixes 5–7 landed while GREEN was running, so the GREEN scores above are from wording partly before them.

## Cost (from the agent usage lines)
- RED: 1 agent per trip, ~100–150k tokens, 17–24 tool calls, 2.5–5 min.
- GREEN: per trip, 1 planner (~115–125k tokens) + 4 researchers (~80–120k each, 15–50 tool calls) + 2 critic rounds (~65–75k each). That's about 4–5× the tokens of RED. Wall time is similar, because the researchers run in parallel.

## Open risks
- A sourced researcher line can still be wrong (the sunset). The critic can't catch facts, only rules.
- The critic is strict. It reports real but small breaks, and planners follow it. Plans got leaner (more items moved to ➕).
- The fixes after GREEN (5–7) have been checked by reading the outputs, not by a second full GREEN run.

## After the final review
- The critic with the final wording (rules 4, 7, 8, 10 fixed) on the finished city-kids draft: **PASS, PASS** (2 runs). Before those fixes the same plan drew a free-time finding in round 2. That finding was the 🧭 transit-% misreading.
- The Claude-app fallback checklist now ships in `skills/trip-planner/references/plan-checklist.md`. A test keeps it identical to the agent's copy.
