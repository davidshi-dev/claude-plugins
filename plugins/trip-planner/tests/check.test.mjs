import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const script = new URL('../skills/trip-planner/scripts/check.mjs', import.meta.url).pathname;
const run = data => {
  const f = join(mkdtempSync(join(tmpdir(), 'tp-')), 'trip.json');
  writeFileSync(f, JSON.stringify(data));
  try { return { code: 0, out: execFileSync('node', [script, f], { encoding: 'utf8' }) }; }
  catch (e) { return { code: e.status, out: e.stdout + e.stderr }; }
};
const good = () => ({
  meta: { title: 'Test May 2030 trip', destination: 'Test', firstDate: '2030-05-28', numDays: 2, budgetStyle: 'value' },
  days: {
    '2030-05-28': { title: 'Day one', base: 'Hotel', baseLat: 38.9, baseLng: -9.1, start: '09:00', sunset: '20:40', routeText: 'Hotel → Castle 🚶12 → Hotel 🚶12 · loop' },
    '2030-05-29': { title: 'Home', start: '09:00', routeText: 'Hotel → Station 🚶10' } },
  items: {
    a: { title: 'Castle', day: '2030-05-28', order: 10, kind: 'main', status: 'planned', category: 'Tour / ticket', durationMin: 120, fixedTime: '10:00', booking: 'Booked', travelMin: 12, travelMode: 'walk', travelFrom: 'base' },
    t: { title: 'Train', day: '2030-05-29', order: 10, kind: 'main', status: 'planned', category: 'Travel', durationMin: 240, fixedTime: '11:00', booking: 'Booked', travelFrom: 'base' } },
});

test('a trip that fits passes the check', () => {
  const r = run(good());
  assert.equal(r.code, 0, r.out);
  assert.match(r.out, /OK/);
});

test('the check names a clash, a missing stay and a route the page cannot draw', () => {
  const d = good();
  d.items.a.fixedTime = '09:05';
  delete d.days['2030-05-28'].base;
  d.days['2030-05-28'].routeText = 'Hotel, then the castle, then back';
  const r = run(d);
  assert.equal(r.code, 1);
  assert.match(r.out, /2030-05-28.*Castle.*clash/i);
  assert.match(r.out, /2030-05-28.*no stay/i);
  assert.match(r.out, /2030-05-28.*route/i);
});

test('the check flags a backup plan that clashes', () => {
  const d = good();
  d.days['2030-05-28'].backupStart = '10:00';
  d.items.b = { title: 'Museum', day: '2030-05-28', plan: 'backup', order: 10, kind: 'main', status: 'planned', durationMin: 60, fixedTime: '10:00', travelMin: 30, travelMode: 'walk', travelFrom: 'base' };
  const r = run(d);
  assert.equal(r.code, 1);
  assert.match(r.out, /backup.*Museum.*clash/i);
});

test('the check flags an item that is not where the one before it ends', () => {
  const d = good();
  Object.assign(d.items.t, { title: 'Train to Porto', lat: 41.15, lng: -8.61 });
  d.items.u = { title: 'Car pick up at the station', day: '2030-05-29', order: 20, kind: 'main', status: 'planned', category: 'Travel', durationMin: 30, lat: 41.16, lng: -8.60 };
  const r = run(d);
  assert.equal(r.code, 1);
  assert.match(r.out, /Car pick up.*not at the end of Train to Porto/);
  d.items.u.lat = 41.15; d.items.u.lng = -8.61;
  assert.equal(run(d).code, 0, run(d).out);
});
