---
name: trip-page
description: Use when a finished trip plan must go on a trip page, a trip page must change, a trip sheet must be converted or exported, or a "Validate these bookings" comment arrives from a trip page.
---

# Trip page

The trip page is a phone page for one trip. It has four tabs: Overview, Days, Bookings and Draft. The traveller rearranges the plan on it, pastes booking links and files, and asks Claude for changes. Every trip uses the same page file, `assets/trip-page.html`, so every trip page looks and works the same. All trip data goes in the page's database.

Read [references/trip-page.md](references/trip-page.md) before you make, change, convert or export a trip page. It gives the data fields and the steps.

## Before you build

Make the page only when the plan has all of these:

1. A day for every trip date.
2. A stay for every night, confirmed by the traveller: an address, or a town or area if that is all the traveller knows. Never guess a stay.
3. A time for every fixed booking: flights, trains, tours, tickets and booked tables.
4. A minimum of one main item with a duration on each day.

If one is missing, do not make the page. Ask the traveller for the missing facts in one message, and list them. A plan from the trip-planner skill that has gaps goes back to the traveller, not onto a page.

## Make the page in one go

Do these steps in order, without stopping to show drafts. Read [references/trip-page.md](references/trip-page.md) for each field.

1. **Write `trip.json`** in a scratch folder: `{"meta": {...}, "days": {...}, "items": {...}}`, the exact documents you will write.
   - Every field the reference lists for a day: title, stay with position, daylight, start, `routeText` in the route format, `cutText`, `dayCostText`, and the backup fields for a weather day.
   - Every item: a short clear title (the Overview shows it), duration, category, order, travel from the previous stop, and a position for each place.
   - Meals without a booking have no time. Booked items have `fixedTime` and `booking: "Booked"`.
2. **Get real travel times** from Google Maps for every leg (reference, "Travel times").
3. **Run the check:** `node scripts/check.mjs trip.json`. Fix every line it prints: move or shorten items, start the day earlier, or ask the traveller. Run it again until it prints OK. Do not publish a plan that fails the check.
4. **Publish** `assets/trip-page.html` unchanged: never edit it, restyle it or add trip text to it. Then declare the capabilities. Then write the documents from `trip.json`.
5. **Make the day maps** and publish them.
6. **Read the data back** and count the days and items.
7. **Give the link** with a 3-line summary: the days, what is still to book, and anything the check made you change.

The page is done when the check prints OK, the counts match, and each day has a map.

## Estimated routes

After the traveller changes a day, the page re-estimates that day's travel from the map and marks it "≈". Whenever you read the trip, replace every "≈" leg and route with Google Maps times (reference, "Travel times"), then tell the traveller which days you rechecked.

## One page for each trip

Never make a second page for the same trip. Change the data of the page that exists. To find it, search your artifacts for the title "<Destination> <Mon YYYY> trip". If you find nothing, ask for the link.

## Validate bookings

The Bookings tab has a "Validate with Claude" button. It posts a comment thread on the page that starts with "Validate these bookings against the trip plan". The thread has one line for each booking: the title, the plan's date and time, the stay that night, the traveller's link, and the ids of the files the traveller attached. When the thread comes to you:

1. Read the plan from the page's database.
2. Open each link. Read each file with your asset read tool (`read_asset`, with the id). If a link needs a login and you cannot read it, say so, and ask for a screenshot.
3. Compare the date, the time and the place on the booking with the plan.
4. Reply in the thread with one line for each booking: ✅ when it matches, or ❌ and what does not match (example: "❌ Reindeer tour: booking is 11:30, plan has 11:00").
5. Offer the fix for each ❌. Change the plan only after the traveller says yes. Then write the change as "Change the plan" in the reference says.

If no thread comes and the traveller pastes the same list into the chat, do the same steps and answer in the chat.

## No artifact tool

If you cannot make artifacts, give the plan as day blocks in the chat, and offer the export.
