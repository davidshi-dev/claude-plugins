// Check a trip before it goes on the page: node scripts/check.mjs trip.json
// trip.json: {"meta": {...}, "days": {"YYYY-MM-DD": {...}}, "items": {"id": {...}}}, the documents you will write.
// It runs the page's own timing code, so what passes here shows no Clash, Tight, After dark or late entry on the page.
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const html = readFileSync(new URL('../assets/trip-page.html', import.meta.url), 'utf8');
const L = vm.createContext({ URLSearchParams, URL, TextEncoder });
vm.runInContext(html.match(/<script id="logic">([\s\S]*?)<\/script>/)[1], L);

const trip = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const days = trip.days || {}, items = Object.entries(trip.items || {}).map(([id, v]) => ({ ...v, id }));
const ids = Object.keys(days).sort(), problems = [];
const say = (day, msg) => problems.push(day + ': ' + msg);
const HHMM = /^([01]\d|2[0-3]):[0-5]\d$/;

for (const k of ['title', 'destination', 'firstDate', 'numDays', 'budgetStyle']) if (!(trip.meta || {})[k]) problems.push('trip/meta: no ' + k);
if (trip.meta && trip.meta.numDays && trip.meta.numDays !== ids.length) problems.push(`trip/meta: numDays is ${trip.meta.numDays}, but there are ${ids.length} days`);

for (const [n, id] of ids.entries()) {
  const d = days[id];
  if (!d.title) say(id, 'no title');
  if (n < ids.length - 1 && !(d.base && typeof d.baseLat === 'number' && typeof d.baseLng === 'number')) say(id, 'no stay (base, baseLat, baseLng) for the night');
  for (const [key, text] of [['routeText', d.routeText], ['backupRouteText', d.backupRouteText]]) {
    if (!text) continue;
    const r = L.parseRoute(text);
    if (!r || r.stops.length < 2 || r.stops.slice(1).some(s => s.min == null)) say(id, `${key} is not a route the page can draw: "${text}". Use "A → B 🚗35 → C 🚶10 · note"`);
  }
  const day = items.filter(i => i.day === id);
  const plans = [['main', d.start]];
  if (day.some(i => i.plan === 'backup')) plans.push(['backup', d.backupStart || d.start]);
  for (const [plan, start] of plans) {
    const m = day.filter(i => L.inPlan(i, plan) && i.kind !== 'extra' && i.status !== 'skipped').sort((a, b) => (a.order || 0) - (b.order || 0));
    const rows = L.layoutDay(start || '09:00', m, { sunset: d.sunset });
    const tag = plan === 'backup' ? 'backup plan, ' : '';
    m.forEach((it, i) => {
      const r = rows[i], at = String(Math.floor(r.start / 60)).padStart(2, '0') + ':' + String(r.start % 60).padStart(2, '0');
      if (r.clashMin > 0) say(id, `${tag}${it.title}: clash, ${r.clashMin} min late for ${it.fixedTime}`);
      if (r.tight) say(id, `${tag}${it.title}: tight, less than the buffer before ${at}`);
      if (r.tooLate) say(id, `${tag}${it.title}: starts ${at}, after last entry ${it.lastStart}`);
      if (r.afterDark) say(id, `${tag}${it.title}: after dark (sunset ${d.sunset})`);
    });
  }
}
for (const it of items) {
  if (it.day && !days[it.day]) problems.push(`items/${it.id}: day ${it.day} is not a trip day`);
  if (!it.title) problems.push(`items/${it.id}: no title`);
  if (!(it.durationMin >= 5)) problems.push(`items/${it.id} (${it.title}): no durationMin`);
  for (const k of ['fixedTime', 'notBefore', 'lastStart']) if (it[k] && !HHMM.test(it[k])) problems.push(`items/${it.id} (${it.title}): ${k} "${it[k]}" is not HH:MM`);
  if (it.booking === 'Booked' && it.category !== 'Food & drink' && !it.fixedTime && it.kind !== 'extra') problems.push(`items/${it.id} (${it.title}): booked, but no fixedTime`);
}

if (problems.length) { console.log(problems.join('\n')); process.exit(1); }
console.log(`OK: ${ids.length} days, ${items.length} items. No clash, tight gap, late entry or after-dark item.`);
