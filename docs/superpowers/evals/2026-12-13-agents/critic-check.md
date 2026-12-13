# Agent checks

## trip-researcher: 5 Scotland facts (1 run)

Verdict: PASS. 5 lines in order, each with a URL, or ❓/(est.) with a reason and a URL. Then a `Surprises:` line. Nothing else.
- 1. Urquhart last entry 15:30, open 09:30–16:30 (winter). Official HES URL.
- 2. Lift pass ❓ (est.) ~£41. The resort's 2026/27 price wasn't found, and it gave the resort's prices URL to check.
- 3. Sunset 15:46 on 30 Dec. timeanddate.
- 4. Waverley car return ❓: New Street Car Park, 07:00–18:00, no holiday hours posted. Phone number to check.
- 5. First Footin' ❓: 1 Jan 2027 from 14:00. The official page still shows 2026.
- Surprises: no ScotRail trains on 1 Jan, Urquhart opens 11:00 on 1 Jan, Loony Dook in doubt, Underworld gardens sold out.

Fix made: lines ran to 40+ words. Added "in about 25 words or fewer".

## plan-critic: planted (3 runs on scotland-planted.md)

The three planted problems: (1) Day 3 "~12:45 Lunch, Kingussie" timed, (2) Day 1 Urquhart 🔒13:25 after the 12:30 car and a 50 min drive, (3) Day 7 two steep walks on the last day.

| Run | (1) timed lunch | (2) Urquhart buffer | (3) Day 7 strenuous/energy | Invented facts |
|---|---|---|---|---|
| 1 | ✅ | ✅ | ✅ (also backtracking) | none |
| 2 | ✅ | ✅ (as rule 2) | ✅ | none |
| 3 | ✅ | ✅ | ✅ | none |

## plan-critic: clean (3 runs on scotland-clean.md)

My hand-cleaned copy still had real breaks. Every run found the same core set, each quoted from the plan:
- Day 1 Urquhart ~14:00 after a drive arriving ~13:50 (10 min, needs 30)
- Day 3 Wildlife Park "Arrive 09:45" after a car journey (needs 30)
- Day 1 13 h day with no rest
- Day 2 full snow day after a long travel day (light-day rule)
- Day 6 light day with 3 items
- Day 7 🧭 line still listed Arthur's Seat (my edit missed it)

False positive: Day 4's declared 13 h travel day with a rest. The checklist lacked SKILL.md's travel-day exception. **Fixed:** rule 4 now carries both exceptions.
Noisy: free time "8–10% is under ~15%" (runs 1–3) and Day 5 light day (runs 1–2). **Fixed:** rule 8 now reports only under 10%. The Day 5 finding is real under SKILL.md's light-day rule.
Run 2 also added 2 real ↪ gaps: Mary King's Close unbooked with no fallback, and Calton Hill "check access" with no fallback.

## plan-critic: fixed plan (1 run on scotland-clean2.md, wording after both fixes)

No PASS, but all 5 findings are real and quoted from the plan. None is the Day 4 false positive or the free-time noise:
- Day 1: the declared 13 h day has no rest gap (the travel-day rule needs one)
- Day 2: the 🧭 line still says 8% (my edit didn't update the figure)
- Day 5: the light-day rule after the Day 4 travel day
- Day 5: the Street Party fallback I added starts after its 23:00 last entry
- Day 5: that fallback needs a ticket but has no ⚠️

The last two were created by my own fixes. That's the case the 2-round limit is for.

Verdict: PASS for the check's bar (PASS or only real problems). Planted recall 9/9. Invented facts 0.

## Correction (found during GREEN)

The % on the 🧭 line ("line ✅ 8%") is the transit share (SKILL.md route optimisation step 7), not free time. Every "free time 8%" finding above was the critic misreading it, and I accepted those as real. The Scotland GREEN planner spotted this in round 2. **Fixed:** rule 7 now includes the 25% transit limit and says what the 🧭 % is, and rule 8 says to work free time out from the item times.
