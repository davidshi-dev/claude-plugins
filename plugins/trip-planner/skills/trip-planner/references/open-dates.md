# Open dates

Use this file when the traveller has not chosen the dates. The result is 2 or 3 date windows, a recommended trip length, and flight prices. When the traveller chooses a window, plan the trip with SKILL.md sections 1 to 5.

## Intake

Get these facts. Use facts that the conversation or memory already gives.

- Origin city and region. Public holidays can change by region (example: England and Scotland have different bank holidays).
- Destination, or a list of destinations to compare.
- The date range to search (example: "March to May 2027"), or "any time in the next 12 months".
- Annual leave: the number of days available for this trip, and the traveller's work days (default: Monday to Friday).
- Fixed dates to avoid: work events, weddings, school terms.
- Cabin: on the value tier, compare economy and business on flights of 6 hours or more.

If origin or annual leave is missing, ask for both in one message.

## 1. Find the best season

For the destination and the interests, find the good and bad months:

- Weather for the interests (example: snow depth for skiing, rain season, daylight hours).
- Events and festivals that add value, and events that make prices high.
- Seasonal closures (example: mountain passes, island ferries, attractions closed in winter).
- Crowds and prices: peak, shoulder and low season. Shoulder season is usually the best value.
- If the travellers have no school-age children, avoid the origin's school holidays. Prices are higher then.

Keep only the months that are good for the main interests.

## 2. Recommend a trip length

Use the route optimisation in SKILL.md section 4. List the zones that match the interests. Then:

- Give each zone the number of days it needs at the traveller's pace.
- Add the travel days: arrival, departure and each change of base.
- If the flight is 8 hours or more, or crosses 5 or more time zones, add 1 day for recovery.
- Give 3 lengths: minimum (only the top zones), recommended, and ideal (all the zones without rush).

Do not recommend a length that is shorter than the recommended length only to use less annual leave. Say what each extra day adds (example: "+1 day: Isle of Skye").

## 3. Use public holidays to save annual leave

1. Get the official public holiday calendar for the origin region in the search range (example: gov.uk/bank-holidays for the UK).
2. Make candidate windows of the recommended length. Use windows that include weekends and public holidays.
3. For each window, count:
   - Trip days: from the departure day to the return day.
   - Leave days: work days in the window that are not public holidays.
   - Days per leave day: trip days ÷ leave days.
4. Use departure times to save leave. An evening flight after work on a work day can use a half day or no leave. A return flight that lands early on a Saturday saves a day. Say which assumption you use.
5. Keep the windows with the highest days per leave day. Remove windows in bad weeks from step 1.

## 4. Find flight prices

Search Google Flights, Skyscanner and Momondo for each candidate window:

- Use the flexible date or month view to find the cheapest days near each window.
- Check all the airports near the origin and the destination. Check open-jaw routes (into one city, out of another) if the trip moves in one direction.
- Compare direct flights and flights with 1 stop. Count the total time door to door, the connection risk and the bag fees.
- On the value tier, show the business price for flights of 6 hours or more. Recommend business if the price difference is worth the saved energy (example: a lie-flat seat on a night flight saves a recovery day).
- Write the date and time when you checked the prices. Prices change.
- Check the accommodation price for each window. A cheap flight in an expensive event week is not good value.

If you cannot get a live price from a site, give your best estimate with "~" and give a search link for each window:

- Google Flights: `https://www.google.com/travel/flights?q=Flights+from+<ORIGIN>+to+<DEST>+on+<YYYY-MM-DD>+returning+<YYYY-MM-DD>`
- Skyscanner: `https://www.skyscanner.net/transport/flights/<origin>/<dest>/<yymmdd>/<yymmdd>/`

## 5. Output

Keep the output short. Use this form for each window:

```
**Option A · Thu 1 Apr – Mon 12 Apr 2027 · 12 days · 4 leave days (3.0 days/leave day)**
Uses Good Friday and Easter Monday. Shoulder season: ~16°C, few crowds.
✈️ LHR → KIX direct · ~£780 economy · ~£2,900 business (lie-flat, night flight) · checked 5 Dec 18:00
🏨 Hotels ~normal price · Cherry blossom peak ~3–10 Apr
Verdict: best value. Business worth it on the way out (night flight, saves day 1).
```

Then give:

- The recommended trip length with the 3 lengths and what each extra day adds.
- One recommendation: "Go in Option A because …".
- The next step: "Book the flights, then I plan the trip." When the traveller confirms the dates, continue with SKILL.md section 1.
