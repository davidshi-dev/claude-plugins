import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const html = readFileSync(new URL('../skills/trip-page/assets/trip-page.html', import.meta.url), 'utf8');
const src = html.match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
const L = vm.createContext({ URLSearchParams, URL, TextEncoder });
// top-level const/let are not context properties; expose them for the tests
vm.runInContext(src + ';Object.assign(globalThis,{toMin,fmt,timeLabel,untimed,latestStart,startMatters})', L);
// values made inside the vm context have its own Array prototype; compare plain copies
const plain = v => JSON.parse(JSON.stringify(v));
const pick = (rows, k) => rows.map(r => [r.id, L.fmt(r.start), L.fmt(r.end), r[k]]);

test('items follow each other with travel, rounded up to 5 minutes', () => {
  const rows = L.layoutDay('09:00', [
    { id: 'a', durationMin: 60 },
    { id: 'b', durationMin: 30, travelMin: 12, travelFrom: 'a' },
  ]);
  assert.deepEqual(pick(rows, 'staleTravel'), [['a', '09:00', '10:00', false], ['b', '10:15', '10:45', false]]);
});

test('a reachable fixed item keeps its time with no clash', () => {
  const rows = L.layoutDay('09:00', [
    { id: 'a', durationMin: 60 },
    { id: 'p', fixedTime: '11:00', durationMin: 120, travelMin: 20, travelFrom: 'a' },
  ]);
  assert.deepEqual(pick(rows, 'clashMin')[1], ['p', '11:00', '13:00', 0]);
  assert.equal(rows[1].fixed, true);
  assert.equal(rows[1].tight, false);
});

test('a fixed item the day cannot reach in time clashes by the minutes late', () => {
  const rows = L.layoutDay('10:00', [{ id: 'p', fixedTime: '09:30', durationMin: 60 }]);
  assert.deepEqual(pick(rows, 'clashMin'), [['p', '09:30', '10:30', 30]]);
});

test('a fixed item right after the previous one at the same place is neither late nor tight', () => {
  const rows = L.layoutDay('09:00', [
    { id: 'f', fixedTime: '09:00', durationMin: 150 },
    { id: 'l', durationMin: 60 },
    { id: 'c', fixedTime: '12:30', durationMin: 30 },
  ]);
  assert.deepEqual(rows.map(r => [r.clashMin, r.tight]), [[0, false], [0, false], [0, false]]);
});

test('travel over 30 min or by car to a fixed item is tight with less than 30 min to spare', () => {
  const rows = L.layoutDay('09:00', [
    { id: 'a', durationMin: 60 },
    { id: 'p', fixedTime: '11:00', durationMin: 60, travelMin: 40, travelMode: 'car', travelFrom: 'a' },
  ]);
  assert.deepEqual([rows[1].clashMin, rows[1].tight], [0, true]);
});

test('other travel to a fixed item is tight with less than 15 min to spare', () => {
  const rows = L.layoutDay('09:00', [
    { id: 'a', durationMin: 60 },
    { id: 'p', fixedTime: '10:20', durationMin: 60, travelMin: 10, travelMode: 'walk', travelFrom: 'a' },
    { id: 'q', fixedTime: '11:50', durationMin: 30, travelMin: 10, travelMode: 'walk', travelFrom: 'p' },
  ]);
  assert.deepEqual(rows.slice(1).map(r => r.tight), [true, false]);
});

test('an item with a not-before time waits for it and is not a clash', () => {
  const rows = L.layoutDay('10:30', [
    { id: 'b', durationMin: 60 },
    { id: 'd', durationMin: 90, notBefore: '18:00' },
  ]);
  assert.deepEqual(pick(rows, 'clashMin')[1], ['d', '18:00', '19:30', 0]);
});

test('an item with a not-before time starts later when the day runs late', () => {
  const rows = L.layoutDay('17:00', [
    { id: 'b', durationMin: 90 },
    { id: 'd', durationMin: 60, notBefore: '18:00' },
  ]);
  assert.equal(L.fmt(rows[1].start), '18:30');
});

test('an item that starts after its last entry is too late', () => {
  const rows = L.layoutDay('15:00', [
    { id: 'x', durationMin: 90 },
    { id: 'c', durationMin: 60, lastStart: '16:00' },
    { id: 'k', durationMin: 60, lastStart: '18:00' },
  ]);
  assert.deepEqual(rows.map(r => r.tooLate), [false, true, false]);
});

test('travel measured from another item is stale after a reorder', () => {
  const rows = L.layoutDay('09:00', [
    { id: 'a', durationMin: 60 },
    { id: 'b', durationMin: 30, travelMin: 10, travelFrom: 'x' },
  ]);
  assert.equal(rows[1].staleTravel, true);
});

test('an empty day lays out to nothing', () => {
  assert.deepEqual(L.layoutDay('09:00', []), []);
});

test('an item that needs daylight is after dark when it ends over 15 min after sunset', () => {
  const rows = L.layoutDay('14:30', [
    { id: 'w', durationMin: 75, needsDaylight: true },
    { id: 'x', durationMin: 30, needsDaylight: true },
    { id: 'd', durationMin: 60 },
  ], { sunset: '15:45' });
  assert.deepEqual(rows.map(r => r.afterDark), [false, true, false]);
});

test('nextOrder puts an item between, before or after its neighbours', () => {
  assert.equal(L.nextOrder(1, 2), 1.5);
  assert.equal(L.nextOrder(undefined, 1), 0);
  assert.equal(L.nextOrder(3), 4);
  assert.equal(L.nextOrder(), 1);
});

test('mapsDayUrl routes from the base through placed stops only', () => {
  const url = L.mapsDayUrl({ lat: 40.19, lng: -9.83 }, [
    { lat: 40.13, lng: -9.67 },
    { title: 'Rest at the base' },
    { lat: 40.2, lng: -9.8 },
    { lat: 40.3, lng: -9.9 },
  ], 'transit');
  const u = new URL(url);
  assert.equal(u.searchParams.get('origin'), '40.19,-9.83');
  assert.equal(u.searchParams.get('destination'), '40.3,-9.9');
  assert.equal(u.searchParams.get('waypoints'), '40.13,-9.67|40.2,-9.8');
  assert.equal(u.searchParams.get('travelmode'), 'transit');
});

test('mapsDayUrl ends at tonight\'s stay, with every stop as a waypoint', () => {
  const u = new URL(L.mapsDayUrl({ lat: 40.28, lng: -9.81 }, [
    { lat: 40.13, lng: -9.67 },
    { lat: 40.2, lng: -9.8 },
  ], 'driving', { lat: 38.95, lng: -9.19 }));
  assert.equal(u.searchParams.get('origin'), '40.28,-9.81');
  assert.equal(u.searchParams.get('destination'), '38.95,-9.19');
  assert.equal(u.searchParams.get('waypoints'), '40.13,-9.67|40.2,-9.8');
});

test('the trip tab has no overview map', () => {
  assert.doesNotMatch(html, /function tripMap|tripMap\(\)/);
});

test('normUrl accepts a pasted booking link and refuses anything else', () => {
  assert.equal(L.normUrl(' booking.com/abc '), 'https://booking.com/abc');
  assert.equal(L.normUrl('https://www.airbnb.co.uk/trips/v1/x'), 'https://www.airbnb.co.uk/trips/v1/x');
  assert.equal(L.normUrl('http://example.com/b'), 'https://example.com/b');
  assert.equal(L.normUrl(''), null);
  assert.equal(L.normUrl('javascript:alert(1)'), undefined);
  assert.equal(L.normUrl('my booking ref 123'), undefined);
});

test('staysOf groups the nights by stay, in date order, with its booking link', () => {
  const got = plain(L.staysOf({
    '2030-05-30': { base: 'B' },
    '2030-05-27': { base: 'A', baseUrl: 'https://a.example' },
    '2030-05-28': { base: 'A' },
    '2030-06-02': {},
  }));
  assert.deepEqual(got, [
    { base: 'A', url: 'https://a.example', files: [], days: ['2030-05-27', '2030-05-28'] },
    { base: 'B', url: null, files: [], days: ['2030-05-30'] },
  ]);
});

test('bookedOf lists booked items that are not skipped, by day and order', () => {
  const got = plain(L.bookedOf([
    { id: 'c', booking: 'Booked', day: '2030-05-29', order: 10 },
    { id: 'x', booking: 'Book now', day: '2030-05-27', order: 10 },
    { id: 's', booking: 'Booked', day: '2030-05-27', order: 30, status: 'skipped' },
    { id: 'b', booking: 'Booked', day: '2030-05-27', order: 20 },
    { id: 'a', booking: 'Booked', day: '2030-05-27', order: 10 },
  ])).map(i => i.id);
  assert.deepEqual(got, ['a', 'b', 'c']);
});

test('inPlan shows main items on the main plan and backup items on the backup plan', () => {
  assert.equal(L.inPlan({}, undefined), true);
  assert.equal(L.inPlan({ plan: 'backup' }, undefined), false);
  assert.equal(L.inPlan({ plan: 'backup' }, 'backup'), true);
  assert.equal(L.inPlan({}, 'backup'), false);
});

test('dayStart uses the backup start only while the backup plan is on', () => {
  assert.equal(L.dayStart({ start: '08:55', backupStart: '10:00' }), '08:55');
  assert.equal(L.dayStart({ start: '08:55', backupStart: '10:00', usePlan: 'backup' }), '10:00');
  assert.equal(L.dayStart({ start: '08:55', usePlan: 'backup' }), '08:55');
  assert.equal(L.dayStart({}), '09:00');
});

test('staysOf carries the files attached to a stay', () => {
  const f = [{ id: 'x1', name: 'airbnb.png', type: 'image/png' }];
  assert.deepEqual(plain(L.staysOf({ '2030-05-28': { base: 'A' }, '2030-05-27': { base: 'A', baseFiles: f } }))[0].files, f);
});

test('fileKind sorts uploads into images, PDFs and refused files', () => {
  assert.equal(L.fileKind('image/png'), 'image');
  assert.equal(L.fileKind('image/heic'), 'image');
  assert.equal(L.fileKind('application/pdf'), 'pdf');
  assert.equal(L.fileKind('application/zip'), null);
  assert.equal(L.fileKind(''), null);
});

test('project fits points in the box and keeps west to east order', () => {
  const pts = L.project([{ lat: 38.95, lng: -9.19 }, { lat: 40.19, lng: -9.83 }, { lat: 39.4, lng: -9.4 }], 300, 200, 20);
  for (const p of pts) {
    assert.ok(p.x >= 20 && p.x <= 280, `x ${p.x}`);
    assert.ok(p.y >= 20 && p.y <= 180, `y ${p.y}`);
  }
  assert.ok(pts[1].x < pts[2].x && pts[2].x < pts[0].x);
  assert.ok(pts[1].y < pts[0].y, 'north is up');
});

test('bookBy lists open bookings with Book now first', () => {
  const list = L.bookBy([
    { id: 'f', booking: 'Booked' },
    { id: 'a', booking: 'Book 1 week before', bookBy: '2030-05-21', day: '2030-05-28' },
    { id: 'n', booking: 'No booking needed' },
    { id: 'b', booking: 'Book now', day: '2030-05-31' },
  ]);
  assert.deepEqual(list.map(i => i.id), ['b', 'a']);
});

test('bookBy works out the deadline from the lead time when no date is given', () => {
  const list = L.bookBy([
    { id: 'late', booking: 'Book 1 week before', day: '2030-05-31' },
    { id: 'early', booking: 'Book 1 month before', day: '2030-05-31' },
  ]);
  assert.deepEqual(list.map(i => [i.id, i.deadline]), [['early', '2030-05-01'], ['late', '2030-05-24']]);
});

test('fit returns the same projection as project, and places other points on it', () => {
  const pts = [{ lat: 38.95, lng: -9.19 }, { lat: 40.19, lng: -9.83 }];
  const f = L.fit(pts, 300, 200, 20);
  assert.deepEqual(plain(pts.map(p => f(p.lat, p.lng))), plain(L.project(pts, 300, 200, 20)));
  const mid = f(39.57, -9.51);
  assert.ok(mid.x > 20 && mid.x < 280 && mid.y > 20 && mid.y < 180);
  assert.ok(f(37, -9.5).y > 200, 'a point south of the box falls below it');
});

const items = {
  a: { id: 'a', day: '2030-05-31', kind: 'main', order: 10, status: 'planned', durationMin: 60 },
  b: { id: 'b', day: '2030-05-31', kind: 'main', order: 20, status: 'planned', durationMin: 60 },
  c: { id: 'c', day: '2030-05-31', kind: 'main', order: 30, status: 'planned', fixedTime: '20:00', durationMin: 60 },
  x: { id: 'x', day: '2030-05-31', kind: 'extra', order: 40, status: 'planned', durationMin: 60 },
};
const days = ['2030-05-31', '2030-06-01'];

test('opsToChanges turns a valid reorder into order patches for the items that moved', () => {
  const { changes, rejected } = L.opsToChanges([{ op: 'order', day: '2030-05-31', ids: ['b', 'a', 'c'] }], items, days);
  assert.deepEqual(plain(rejected), []);
  assert.deepEqual(plain(changes), [{ path: 'items/b', patch: { order: 10 } }, { path: 'items/a', patch: { order: 20 } }]);
});

test('opsToChanges applies status, duration, kind, day and notBefore ops', () => {
  const { changes, rejected } = L.opsToChanges([
    { op: 'status', id: 'a', status: 'skipped' },
    { op: 'duration', id: 'b', minutes: 45 },
    { op: 'kind', id: 'x', kind: 'main' },
    { op: 'day', id: 'b', day: '2030-06-01' },
    { op: 'notBefore', id: 'a', time: '14:00' },
  ], items, days);
  assert.deepEqual(plain(rejected), []);
  assert.deepEqual(plain(changes.map(c => c.patch)), [{ status: 'skipped' }, { durationMin: 45 }, { kind: 'main' }, { day: '2030-06-01' }, { notBefore: '14:00' }]);
});

test('opsToChanges rejects unknown ids, bad values and reorders that drop or add items', () => {
  const { changes, rejected } = L.opsToChanges([
    { op: 'status', id: 'zz', status: 'done' },
    { op: 'status', id: 'a', status: 'gone' },
    { op: 'duration', id: 'a', minutes: 5 },
    { op: 'day', id: 'a', day: '2030-01-01' },
    { op: 'notBefore', id: 'a', time: '25:00' },
    { op: 'order', day: '2030-05-31', ids: ['b', 'a'] },
    { op: 'fixedTime', id: 'c', time: '18:00' },
    'nonsense',
  ], items, days);
  assert.deepEqual(plain(changes), []);
  assert.equal(rejected.length, 8);
});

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

test('overview: highlights are the first 4 main, unskipped, non-food items of the main plan, with fixed times', () => {
  const days = { '2030-05-28': { title: 'Sintra', base: 'Sintra', usePlan: 'backup' } };
  const it = (id, o, x = {}) => ({ id, day: '2030-05-28', order: o, kind: 'main', status: 'planned', category: 'Activity', title: id, ...x });
  const items = [it('e', 50), it('a', 10, { fixedTime: '09:00' }), it('lunch', 20, { category: 'Food & drink' }), it('b', 30),
    it('skip', 35, { status: 'skipped' }), it('extra', 36, { kind: 'extra' }), it('bk', 15, { plan: 'backup' }), it('c', 40), it('d', 45)];
  const o = plain(L.overviewOf({}, days, items));
  assert.deepEqual(o.days[0].highlights, [{ title: 'a', time: '09:00' }, { title: 'b', time: null }, { title: 'c', time: null }, { title: 'd', time: null }]);
  assert.equal(o.days[0].backup, true);
});

test('overview: stays with nights, booking counts, open bookings per day, a food-only day', () => {
  const days = { '2030-05-27': { base: 'Sintra' }, '2030-05-28': { base: 'Sintra' }, '2030-05-29': { title: 'Eat', base: 'Lisbon' }, '2030-05-30': {} };
  const items = [
    { id: 'f', day: '2030-05-27', booking: 'Booked', title: 'Flight' },
    { id: 'r', day: '2030-05-28', booking: 'Book now', title: 'Tram tour' },
    { id: 'x', day: '2030-05-28', booking: 'Book now', status: 'skipped', title: 'Gone' },
    { id: 'l', day: '2030-05-29', category: 'Food & drink', title: 'Lunch' }];
  const o = plain(L.overviewOf({}, days, items));
  assert.deepEqual(o.stays, [{ base: 'Sintra', nights: 2 }, { base: 'Lisbon', nights: 1 }]);
  assert.equal(o.booked, 1); assert.equal(o.total, 2);
  assert.deepEqual(o.days.map(d => d.open), [0, 1, 0, 0]);
  assert.deepEqual(o.days[2].highlights, []); assert.equal(o.days[2].title, 'Eat');
  assert.equal(o.days[3].backup, false);
});

test('default tab: Days on a trip date, Overview otherwise', () => {
  assert.equal(L.defaultTab('2030-05-28', ['2030-05-27', '2030-05-28']), 'days');
  assert.equal(L.defaultTab('2030-05-13', ['2030-05-27', '2030-05-28']), 'overview');
});

test('overview: a drive with no fixed time is not a highlight; a booked train is', () => {
  const days = { '2030-06-02': {} };
  const items = [{ id: 'w', day: '2030-06-02', order: 1, category: 'Travel', title: 'Walk to the station' },
    { id: 't', day: '2030-06-02', order: 2, category: 'Travel', fixedTime: '17:00', title: 'Train' }];
  assert.deepEqual(plain(L.overviewOf({}, days, items)).days[0].highlights, [{ title: 'Train', time: '17:00' }]);
});

test('draft ops: add makes a new idea with no day, minutes kept in 15-720', () => {
  const r = plain(L.draftOpsToChanges([{ op: 'add', title: ' Port tasting ', minutes: 5000, notes: 'Belém' }, { op: 'add', title: 'Tile museum' }], {}, ['2030-05-30'], i => 'n' + i));
  assert.deepEqual(r.changes, [
    { path: 'items/n0', patch: { title: 'Port tasting', durationMin: 720, notes: 'Belém', day: null, kind: 'main', status: 'planned', category: 'Activity' } },
    { path: 'items/n1', patch: { title: 'Tile museum', durationMin: 60, notes: '', day: null, kind: 'main', status: 'planned', category: 'Activity' } }]);
  assert.deepEqual(r.rejected, []);
});

test('draft ops: day moves a draft to the end of a trip day', () => {
  const items = { w: { id: 'w', title: 'Port' }, a: { id: 'a', day: '2030-05-30', order: 40 } };
  const r = plain(L.draftOpsToChanges([{ op: 'day', id: 'w', day: '2030-05-30' }], items, ['2030-05-30'], i => 'n' + i));
  assert.deepEqual(r.changes, [{ path: 'items/w', patch: { day: '2030-05-30', order: 50 } }]);
});

test('draft ops: only drafts change, only to trip days, and an idea needs a title', () => {
  const items = { a: { id: 'a', day: '2030-05-30', order: 10 }, w: { id: 'w' } };
  const r = L.draftOpsToChanges([{ op: 'day', id: 'a', day: '2030-05-30' }, { op: 'day', id: 'w', day: '2027-05-01' }, { op: 'day', id: 'zz', day: '2030-05-30' },
    { op: 'add', title: '  ' }, { op: 'status', id: 'w', status: 'skipped' }], items, ['2030-05-30'], i => 'n' + i);
  assert.equal(r.changes.length, 0);
  assert.equal(r.rejected.length, 5);
});

test('validate list: one line per booking and stay, with plan date, time, stay, link and file ids', () => {
  const days = { '2030-05-28': { base: 'Sintra', baseUrl: 'https://airbnb.com/t/1', baseFiles: [{ id: 'f9', name: 'airbnb.png' }] }, '2030-05-29': { base: 'Sintra' }, '2030-05-30': {} };
  const items = [
    { id: 'r', day: '2030-05-28', title: 'Tram tour', fixedTime: '11:00', booking: 'Booked', confirmUrl: 'https://x.co/r', files: [{ id: 'f1' }, { id: 'f2' }], plan: 'backup' },
    { id: 'b', day: '2030-05-28', title: 'Board', booking: 'Book 1 week before' },
    { id: 'l', day: '2030-05-28', title: 'Lunch' },
    { id: 's', day: '2030-05-29', title: 'Gone', booking: 'Booked', status: 'skipped' }];
  const lines = L.validateList(days, items).split('\n');
  assert.match(lines[0], /^Validate these bookings against the trip plan/);
  assert.deepEqual(lines.slice(1), [
    '- [r] Tram tour (backup plan) | booked | plan: 2030-05-28 11:00 | stay that night: Sintra | link: https://x.co/r | files: f1, f2',
    '- [b] Board | not booked yet | plan: 2030-05-28 any time | stay that night: Sintra | link: none | files: none',
    '- Stay: Sintra | nights 2030-05-28 to 2030-05-29, check out 2030-05-30 | link: https://airbnb.com/t/1 | files: f9']);
});

test('split parts: at most max UTF-8 bytes each, joined back to the same text, never inside a character', () => {
  const text = ['head', ...Array.from({ length: 60 }, (_, i) => '- Café ☕ ' + i + ' ' + 'é'.repeat(40)), '☕'.repeat(500)].join('\n');
  const parts = L.splitParts(text, 300);
  const bytes = s => new TextEncoder().encode(s).length;
  assert.ok(parts.length > 1);
  assert.ok(parts.every(p => bytes(p) <= 300));
  assert.equal(parts.join(''), text);
  assert.ok(parts.every(p => !p.includes('�')));
  assert.deepEqual(plain(L.splitParts('short', 300)), ['short']);
});

test('route text parses into stops with the leg before each, and the note after the dot', () => {
  const r = plain(L.parseRoute('Sintra → Pena Palace, Sintra 🚗100 → Lisbon car return 🚗80 → Miradouro 🚶10 → Rua das Flores 🚕 12 · travel day'));
  assert.deepEqual(r.stops, [
    { name: 'Sintra', mode: null, min: null },
    { name: 'Pena Palace, Sintra', mode: 'car', min: 100 },
    { name: 'Lisbon car return', mode: 'car', min: 80 },
    { name: 'Miradouro', mode: 'walk', min: 10 },
    { name: 'Rua das Flores', mode: 'taxi', min: 12 }]);
  assert.equal(r.note, 'travel day');
  assert.deepEqual(r.totals, { car: 180, walk: 10, taxi: 12 });
});

test('route text with no legs or no note still parses', () => {
  const r = plain(L.parseRoute('Rua das Flores → Fado venues'));
  assert.deepEqual(r.stops.map(s => s.name), ['Rua das Flores', 'Fado venues']);
  assert.equal(r.stops[1].min, null); assert.equal(r.note, '');
  assert.equal(L.parseRoute(''), null);
});

test('itemOpsToChanges edits one item: new name drops the old map point, place becomes the maps search', () => {
  const it = { id: 'd1-lunch', title: 'Lunch at the airport', durationMin: 45, category: 'Food & drink', lat: 40.54, lng: -10.05 };
  const { changes, rejected } = L.itemOpsToChanges([
    { op: 'edit', title: 'Picnic in the car: supermarket lunch', minutes: 10, notes: 'Buy at Pingo Doce', cost: '€4 each', place: 'Pingo Doce Lisbon', category: 'Food & drink' },
    { op: 'edit', id: 'other', title: 'x' }, { op: 'delete' }], it);
  assert.deepEqual(plain(changes), [{ path: 'items/d1-lunch', patch: { title: 'Picnic in the car: supermarket lunch', durationMin: 10, notes: 'Buy at Pingo Doce', cost: '€4 each', mapsQuery: 'Pingo Doce Lisbon', category: 'Food & drink', lat: null, lng: null } }]);
  assert.equal(rejected.length, 2);
});

test('itemOpsToChanges corrects a booked item to match the booking, with its new map point', () => {
  const it = { id: 'f', title: 'Gastropub', durationMin: 75, fixedTime: '20:30', booking: 'Booked', mapsQuery: 'Gastropub Calton Hill', lat: 55.956, lng: -3.188 };
  const r = L.itemOpsToChanges([{ op: 'edit', title: 'The Scran & Scallie', fixedTime: '20:45', place: 'The Scran & Scallie, Edinburgh', lat: 55.9589, lng: -3.2113, notBefore: '19:00' }], it);
  assert.deepEqual(plain(r.changes), [{ path: 'items/f', patch: { title: 'The Scran & Scallie', mapsQuery: 'The Scran & Scallie, Edinburgh', fixedTime: '20:45', lat: 55.9589, lng: -3.2113 } }]);
  assert.equal(r.rejected.length, 1); // notBefore does not apply to a fixed item
  assert.equal(r.booked, true);
  assert.equal(L.itemOpsToChanges([{ op: 'edit', notes: 'Ref B3' }], it).booked, false);
});

test('itemOpsToChanges: a new place without a position drops the old map point', () => {
  const it = { id: 'a', title: 'Cafe', mapsQuery: 'Cafe A', lat: 1, lng: 2 };
  assert.deepEqual(plain(L.itemOpsToChanges([{ op: 'edit', place: 'Cafe B' }], it).changes[0].patch), { mapsQuery: 'Cafe B', lat: null, lng: null });
  assert.equal(L.itemOpsToChanges([{ op: 'edit', place: 'Cafe B', lat: 'x', lng: 2 }], it).rejected.length, 1);
});

test('itemOpsToChanges clamps minutes and checks times and categories', () => {
  const it = { id: 'a', title: 'Walk', durationMin: 60 };
  const { changes } = L.itemOpsToChanges([{ op: 'edit', minutes: 2000, notBefore: '25:00', category: 'Spa' }, { op: 'edit', notBefore: '12:30' }], it);
  assert.deepEqual(plain(changes), [{ path: 'items/a', patch: { durationMin: 720, notBefore: '12:30' } }]);
});

test('estLeg: walking for short hops, driving padded for longer ones', () => {
  assert.equal(L.estLeg(0.5, 'walk'), 10);
  assert.equal(L.estLeg(14.5, 'car'), 26);
  assert.equal(L.estLeg(81.3, 'car'), 96);
});

test('retravel re-estimates only the legs whose previous stop changed, from the map', () => {
  const base = { lat: 40.2814, lng: -9.8138 };
  const items = [
    { id: 'mor', lat: 40.1667, lng: -9.7005, travelFrom: 'cg', travelMin: 9, travelMode: 'car' },
    { id: 'cg', lat: 40.1336, lng: -9.6705, travelFrom: 'base', travelMin: 34, travelMode: 'car' },
    { id: 'shop', title: 'No place', travelFrom: 'mor' }];
  const out = plain(L.retravel(base, items));
  assert.deepEqual(out.map(c => c.id), ['mor', 'cg']);
  assert.equal(out[0].patch.travelFrom, 'base');
  assert.equal(out[0].patch.travelMode, 'car');
  assert.match(out[0].patch.travelText, /^≈ Drive \d+ min/);
  assert.equal(out[1].patch.travelFrom, 'mor');
  assert.equal(out[1].patch.travelMin, L.estLeg(L.kmBetween(items[0], items[1]), 'car'));
});

test('routeLine draws the day from the stops on the map, back to the night base', () => {
  const t = L.routeLine({ name: 'Sintra', lat: 40.2814, lng: -9.8138 }, [
    { title: 'Pena Palace: gardens, half day', lat: 40.1336, lng: -9.6705, travelMin: 34, travelMode: 'car' },
    { title: 'Lunch', travelMin: 5 },
    { title: 'Cabo da Roca', lat: 40.1667, lng: -9.7005, travelMin: 9, travelMode: 'car' }],
    { name: 'Sintra', lat: 40.2814, lng: -9.8138 });
  assert.equal(t, `Sintra → Pena Palace 🚗34 → Cabo da Roca 🚗9 → Sintra 🚗${L.estLeg(L.kmBetween({ lat: 40.1667, lng: -9.7005 }, { lat: 40.2814, lng: -9.8138 }), 'car')} · ≈ times from the map`);
  const r = L.parseRoute(t);
  assert.equal(r.stops.length, 4);
});

test('retravel estimates an idea put on a day that has no travel yet, and leaves a leg Claude wrote alone', () => {
  const base = { lat: 38.9478, lng: -9.1921 };
  const out = plain(L.retravel(base, [
    { id: 'a', lat: 38.9486, lng: -9.1999, travelMin: 12, travelMode: 'walk' },
    { id: 'idea', lat: 38.9525, lng: -9.218 }]));
  assert.deepEqual(out.map(c => c.id), ['idea']);
  assert.equal(out[0].patch.travelMode, 'walk');
});

test('routeLine gives nothing when fewer than 2 stops are on the map, so the old route stays', () => {
  assert.equal(L.routeLine(null, [{ title: 'A', lat: 1, lng: 1 }, { title: 'B' }], null), null);
});

test('addOpToPatch makes a new item for the day from a Claude add op, or refuses it', () => {
  assert.deepEqual(plain(L.addOpToPatch({ op: 'add', title: 'Drop bags at the hotel', minutes: 20, category: 'Accommodation', notBefore: '14:00', place: 'Rua das Flores 12, Lisbon', notes: 'Ask about early check-in', after: 'x' }, '2030-05-30', 'main')),
    { title: 'Drop bags at the hotel', durationMin: 20, category: 'Accommodation', notBefore: '14:00', mapsQuery: 'Rua das Flores 12, Lisbon', notes: 'Ask about early check-in', day: '2030-05-30', kind: 'main', status: 'planned' });
  assert.equal(L.addOpToPatch({ op: 'add', title: ' ' }, '2030-05-30', 'main'), null);
  const b = plain(L.addOpToPatch({ op: 'add', title: 'Museum', minutes: 1, category: 'Spa', notBefore: '9am' }, '2030-05-30', 'backup'));
  assert.deepEqual(b, { title: 'Museum', durationMin: 5, category: 'Activity', day: '2030-05-30', kind: 'main', status: 'planned', plan: 'backup' });
});

test('the way to an item: road modes are paths, vehicles named in a Travel title are arcs', () => {
  const J = x => JSON.parse(JSON.stringify(x)); // objects from the vm context have another prototype
  assert.deepEqual(J(L.wayOf({ travelMode: 'walk', title: 'Train museum' })), { mode: 'walk' });
  assert.deepEqual(J(L.wayOf({ category: 'Travel', title: 'Taxi to the station' })), { mode: 'car' });
  assert.deepEqual(J(L.wayOf({ category: 'Travel', title: 'Collect bags, walk to the station' })), { mode: 'walk' });
  assert.deepEqual(J(L.wayOf({ category: 'Travel', title: 'Train to Porto' })), { way: { icon: '🚆', name: 'Train' } });
  assert.equal(L.wayOf({ category: 'Travel', title: 'Flight to Lisbon, car park after' }).way.name, 'Flight');
  assert.equal(L.wayOf({ category: 'Activity', travelMode: 'transit', travelText: 'Bus 20 min · £2' }).way.name, 'Bus');
  assert.deepEqual(J(L.wayOf({ category: 'Activity', title: 'Old car show' })), {}); // no road mode, no vehicle: an arc with its time only
});

test('a Travel item is a journey only when its title says where to; retravel keeps its time', () => {
  assert.equal(L.wayOf({ category: 'Travel', title: 'Car drop off' }).mode, undefined);
  assert.equal(L.wayOf({ category: 'Travel', title: 'Check-in & flight home' }).way, undefined);
  assert.equal(L.wayOf({ category: 'Activity', travelMode: 'transit', travelText: 'Bus 20 min, then walk 5 min' }).way.name, 'Bus');
  const t = { id: 't', category: 'Travel', title: 'Train to Porto', lat: 41.15, lng: -8.61, durationMin: 45 };
  assert.deepEqual(plain(L.retravel({ lat: 38.71, lng: -9.14 }, [t])), []);
});

test('latestStart: the last start that keeps fixed times, last entries and daylight', () => {
  const items = [
    { id: 'a', durationMin: 60 },
    { id: 'p', fixedTime: '12:00', durationMin: 60, travelMin: 30, travelFrom: 'a' },
  ];
  assert.equal(L.latestStart('09:00', items), '10:30');
  assert.equal(L.latestStart('10:30', items), '10:30'); // no slack left
  assert.equal(L.latestStart('11:00', items), null); // already late
  assert.equal(L.latestStart('09:00', [{ id: 'a', durationMin: 60 }]), undefined); // nothing limits it
  assert.equal(L.latestStart('09:00', [{ id: 'm', durationMin: 60, lastStart: '10:00' }]), '10:00');
  assert.equal(L.latestStart('09:00', [{ id: 'w', durationMin: 120, needsDaylight: true }], { sunset: '16:00' }), '14:15');
});

test('latestStart ignores problems no start can fix; startMatters is false when a fixed first item sets the day', () => {
  const items = [
    { id: 'f', fixedTime: '09:20', durationMin: 100 },
    { id: 's', durationMin: 400, needsDaylight: true, travelFrom: 'f' },
  ];
  assert.equal(L.latestStart('09:00', items, { sunset: '15:37' }), '09:20');
  assert.equal(L.startMatters('09:00', items, { sunset: '15:37' }), false);
  assert.equal(L.startMatters('09:00', [{ id: 'a', durationMin: 60 }]), true);
  assert.equal(L.startMatters('11:00', [{ id: 'a', durationMin: 60 }, { id: 'p', fixedTime: '10:30', durationMin: 30, travelFrom: 'a' }]), true); // late: an earlier start helps
});

test('chatScope: an item, an open day, the ideas, else the whole trip', () => {
  assert.deepEqual(plain(L.chatScope('days', '2026-12-29', 'x1')), { kind: 'item', id: 'x1' });
  assert.deepEqual(plain(L.chatScope('days', '2026-12-29')), { kind: 'day', day: '2026-12-29' });
  assert.deepEqual(plain(L.chatScope('draft', '2026-12-29')), { kind: 'ideas' });
  assert.deepEqual(plain(L.chatScope('book', '2026-12-29')), { kind: 'trip' });
  assert.deepEqual(plain(L.chatScope('overview', null)), { kind: 'trip' });
});

test('chatMessages starts and ends on the traveller and joins turns in a row', () => {
  assert.deepEqual(plain(L.chatMessages([], 'P')), [{ role: 'user', content: 'P' }]);
  const hist = [{ role: 'assistant', content: 'hi' }, { role: 'user', content: 'a' }, { role: 'assistant', content: 'b' }, { role: 'user', content: 'c' }, { role: 'assistant', content: '' }];
  assert.deepEqual(plain(L.chatMessages(hist, 'P')), [{ role: 'user', content: 'a' }, { role: 'assistant', content: 'b' }, { role: 'user', content: 'c\n\nP' }]);
  const long = Array.from({ length: 30 }, (_, n) => ({ role: n % 2 ? 'assistant' : 'user', content: String(n) }));
  const out = L.chatMessages(long, 'P', 4);
  assert.deepEqual(plain(out), [{ role: 'user', content: '26' }, { role: 'assistant', content: '27' }, { role: 'user', content: '28' }, { role: 'assistant', content: '29' }, { role: 'user', content: 'P' }]);
});

test('editPatch: one field of the item sheet, refused when it does not fit, null when nothing changes', () => {
  const it = { title: 'Museum', durationMin: 60, notes: 'Free', fixedTime: '10:00' };
  assert.deepEqual(plain(L.editPatch(it, 'title', ' Castle ')), { title: 'Castle' });
  assert.equal(L.editPatch(it, 'title', '  '), undefined);
  assert.deepEqual(plain(L.editPatch(it, 'durationMin', '92')), { durationMin: 90 });
  assert.deepEqual(plain(L.editPatch(it, 'durationMin', '2000')), { durationMin: 720 });
  assert.equal(L.editPatch(it, 'durationMin', 'abc'), undefined);
  assert.equal(L.editPatch(it, 'durationMin', '60'), null);
  assert.deepEqual(plain(L.editPatch(it, 'notes', '')), { notes: null });
  assert.equal(L.editPatch(it, 'cost', ''), null);
  assert.deepEqual(plain(L.editPatch(it, 'notBefore', '18:30')), { notBefore: '18:30' });
  assert.equal(L.editPatch(it, 'fixedTime', '25:00'), undefined);
  assert.deepEqual(plain(L.editPatch(it, 'fixedTime', '')), { fixedTime: null });
});
