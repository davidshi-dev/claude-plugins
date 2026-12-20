---
name: trip-page
description: Use when a finished trip plan must go on a trip page, a trip page must change, a trip sheet must be converted or exported, or a "Validate these bookings" comment arrives from a trip page.
---

# Trip page

The trip page is a phone page for one trip. It has four tabs: Overview, Days, Bookings and Draft. On the page, the traveller rearranges the plan, pastes booking links and files, and asks Claude for changes. Every trip uses the same page file, `assets/trip-page.html`. All trip data goes in the page's database.

Before you make, change, convert or export a trip page, read [references/trip-page.md](references/trip-page.md). The reference gives the data fields and the steps.

## Before you build

Make the page only when the plan has all of these:

1. A day for every trip date.
2. A stay for every night, confirmed by the traveller: an address, or a town or area if that is all the traveller knows. Never guess a stay.
3. A time for every fixed booking: flights, trains, tours, tickets and booked tables.
4. A minimum of one main item with a duration on each day.

If one is missing, do not make the page. Ask the traveller for the missing facts in one message, and list them. This rule also applies to a plan from the trip-planner skill.

## Make the page in one go

Do these steps in order. Do not stop to show drafts.

1. **Write `trip.json`** in a scratch folder: `{"meta": {...}, "days": {...}, "items": {...}}`. These are the exact documents that you write to the page.
   - Every field the reference lists for a day: title, stay with position, daylight, start, `routeText` in the route format, `cutText`, `dayCostText`, and the backup fields for a weather day.
   - Every item: a short clear title (the Overview shows it), duration, category, order, travel from the previous stop, and a position for each place.
   - Meals without a booking have no time. Booked items have `fixedTime` and `booking: "Booked"`.
2. **Get real travel times** from Google Maps for every leg (reference, "Travel times").
3. **Run the check:** `node scripts/check.mjs trip.json`. Fix every line that the check prints: move or shorten items, start the day earlier, or ask the traveller. Run the check again until it prints OK. Do not publish a plan that fails the check.
4. **Publish** `assets/trip-page.html` unchanged. Never edit the file, restyle it or add trip text to it. Then declare the capabilities. Then write the documents from `trip.json`.
5. **Make the day maps** and publish them.
6. **Read the data back** and count the days and items.
7. **Give the link** with a 3-line summary: the days, what is still to book, and the changes that the check caused. Tell the traveller that this chat answers "Validate with Claude". For a page made in Claude Code, see "Validate bookings". Tell the traveller that this chat is the trip's chat: "✨ Ask Claude", then "Ask in chat", on any tab sends a request here. "Quick change here" does one small change on the page itself.

The page is done when the check prints OK, the counts match, and each day has a map.

## Estimated routes

After the traveller changes a day, the page re-estimates the travel of that day from the map and marks the estimates "≈". Each time you read the trip, replace every "≈" leg and route with Google Maps times (reference, "Travel times"). Then tell the traveller which days you rechecked.

## The trip's chat

Make the page in the chat that the traveller will keep using for the trip: a chat in the Claude app, or a cloud session. That chat is the page's chat. The traveller makes most changes after the page is made there:

- On the page, "✨ Ask Claude", then "Ask in chat", sends the request to this chat as a comment thread. The thread starts with the request and ends with "(About: …)": the day, item, ideas or whole trip that the traveller had open. Make the change in the page's data, then reply in the thread with what changed.
- A comment that the traveller sends to Claude goes first to the page: the page makes a small change to the open day itself. Anything else comes to this chat.
- "Quick change here" asks Claude on the page itself for one small change, with Apply and Undo. It has no memory and does not reach this chat.

A page made in Claude Code on a computer has no chat that answers. There, "Ask in chat" starts a new Claude chat whose first message has the page's link (`pageUrl`) and the request. In such a chat, open the page from the link, read its data and make the change.

## Improve the page itself

A request can be about the page itself and not about the trip: the layout, a control, the wording, a bug. Such a change helps every trip, so do it in the template and offer it to the marketplace:

1. Change a copy of `assets/trip-page.html`. Put no trip data in the file: no names, places, links, booking references or dates of this trip. Run the plugin's tests (`node --test tests/*.test.mjs`). Publish the file to this page, and check it on a phone-width screen.
2. Raise a pull request on the marketplace repository `davidshi-dev/claude-plugins`, with your GitHub tool (`gh` in Claude Code, or a GitHub connector). Use a new branch. Change `plugins/trip-planner/skills/trip-page/assets/trip-page.html`, add a test for new logic, and add 1 to the patch number of the version in `plugins/trip-planner/.claude-plugin/plugin.json`. Describe what the traveller saw and what changed. Put no trip data in the pull request.
3. Give the traveller the pull request link. If you cannot raise it (no GitHub access), say so, and give a short description of the change that the traveller can send to the plugin's author.

Never merge the pull request yourself.

## One page for each trip

Never make a second page for the same trip. Change the data of the page that exists. To find the page, search your artifacts for the title "<Destination> <Mon YYYY> trip". If you find nothing, ask for the link.

## Validate bookings

The Bookings tab has a "Validate with Claude" button. The button posts a comment thread on the page that starts with "Validate these bookings against the trip plan". The thread has one line for each booking: the title, the plan's date and time, the stay that night, the traveller's link, and the ids of the files that the traveller attached. When the thread comes to you:

1. Read the plan from the page's database.
2. Read each file with your asset read tool (`read_asset`, with the id). Open a public link. A link to the traveller's own order is private (the link holds an order token, such as `order?x=...`). Open a private link only with a browser that you control. Never send a private link to an outside fetch or scrape service, unless the traveller says yes. If you cannot read a link, say so, and ask for a screenshot.
3. Compare the date, the time and the place on the booking with the plan. Check the exact start (a 09:20 flight is not 09:00), the end (train arrival), the place (terminal, desk, car park, entrance), and rules that change the day: arrive early, no late entry, a shuttle bus, opening hours, luggage.
4. Reply in the thread with one line for each booking: ✅ when it matches, or ❌ and what does not match (example: "❌ Tram tour: booking is 11:30, plan has 11:00").
5. Offer the fix for each ❌. Change the plan only after the traveller says yes. Then write the change as the reference section "Change the plan" says. Set `fixedTime` and `durationMin` from the booking, and put the booking facts the traveller needs on the day in `notes` (reference number, seats, ticket collection number, entrance, arrive-by time). Never put card numbers or passwords in notes.
6. Check the changed days with the page's timing rules (`scripts/check.mjs` on the changed documents). Tell the traveller each new clash or tight gap.

The thread wakes only a chat in the Claude app or a cloud session. A page published from Claude Code on a computer gets the thread, but nothing answers the thread. When you give the link of such a page, tell the traveller to ask in that same session to validate. If the traveller says nothing happened after Validate, read the page's comment threads (`read_all_comments`). Take the newest "Validate these bookings" thread, and do the steps above in the chat.

## No artifact tool

If you cannot make artifacts, give the plan as day blocks in the chat, and offer the export.
