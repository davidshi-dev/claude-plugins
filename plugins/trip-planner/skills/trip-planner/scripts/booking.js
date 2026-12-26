// Run this in a Booking.com results page. It gives the 15 cheapest rooms that fit, in the form that best_dates.py reads.
// Use the rules that `best_dates.py scout` prints. The page must be in English (the printed link is).
// `price` is what a traveller pays without a login. `member_price` is there only if a login makes it lower.
{ const rules = { rating: 8, reviews: 10, km: 2.5 }
JSON.stringify([...document.querySelectorAll('[data-testid="property-card"]')].map(card => {
  const text = card.innerText
  const num = s => s ? Number(s.match(/\d[\d,]*(?:\.\d+)?/)[0].replaceAll(',', '')) : null
  const away = text.match(/([\d.,]+)\s*(miles?|yards|feet|km|m) from centre/)
  const unit = { mile: 1.609, miles: 1.609, yards: 0.000914, feet: 0.000305, km: 1, m: 0.001 }
  const now = num(text.match(/(?:Current price|Price)\s+([^\d\s]*\s?[\d.,]*\d)/)?.[1])
  const before = num(text.match(/Original price\s+([^\d\s]*\s?[\d.,]*\d)/)?.[1])
  const member = /members-only price/i.test(text)
  return {
    name: card.querySelector('[data-testid="title"]')?.innerText,
    price: member ? before : now,
    ...(member && { member_price: now }),
    rating: num(text.match(/Scored ([\d.]+)/)?.[1]),
    reviews: num(text.match(/([\d,]+) reviews?\b/)?.[1]) ?? 0,
    km: away ? Math.round(num(away[1]) * unit[away[2]] * 100) / 100 : null,
    free_cancellation: /Free cancellation/.test(text),
    left: num(text.match(/We have (\d+) left/)?.[1]),
    bathroom: /shared bathroom/i.test(text) ? 'shared' : /private bathroom|• 1 bathroom|• \d bathrooms/i.test(text) ? 'private' : 'not stated',
  }
}).filter(x => x.price && x.rating >= rules.rating && x.reviews >= rules.reviews && x.km !== null && x.km <= rules.km)
  .sort((a, b) => a.price - b.price).slice(0, 15)) }
