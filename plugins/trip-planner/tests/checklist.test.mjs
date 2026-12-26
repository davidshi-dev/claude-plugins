import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync, readdirSync } from 'node:fs';

const root = new URL('../', import.meta.url);
const read = p => readFileSync(new URL(p, root), 'utf8');
const section = (md, head) => md.split(head)[1].split(/\n## /)[0].trim();

test('the plan checklist ships inside the skill folder, so the Claude app zip has it', () => {
  const skill = read('skills/trip-planner/SKILL.md');
  assert.match(skill, /\(references\/plan-checklist\.md\)/);
  assert.doesNotMatch(skill, /\.\.\/\.\.\/agents\//);
  assert.ok(existsSync(new URL('skills/trip-planner/references/plan-checklist.md', root)));
});

test('the plan-critic agent carries the same checklist as the skill', () => {
  const agent = section(read('agents/plan-critic.md'), '## Checklist');
  const ref = section(read('skills/trip-planner/references/plan-checklist.md'), '## Checklist');
  assert.equal(agent, ref);
});

test('trip-planner skill holds the page and the gate', () => {
  assert.ok(existsSync(new URL('skills/trip-planner/assets/trip-page.html', root)));
  assert.ok(!existsSync(new URL('skills/trip-page', root)));
  const plan = section(read('skills/trip-planner/SKILL.md'), '## 8. Trip page');
  assert.match(plan, /### Before you build/);
  assert.match(plan, /unchanged/);
});

test('every file that the skill and its agents name exists', () => {
  const dir = 'skills/trip-planner/';
  const docs = ['SKILL.md', ...readdirSync(new URL(dir + 'references', root)).map(f => 'references/' + f)];
  for (const doc of docs)
    for (const [, link] of read(dir + doc).matchAll(/\]\(((?!http)[^)]+\.md)\)/g))
      assert.ok(existsSync(new URL(link, new URL(dir + doc, root))), `${doc} links to ${link}`);
  for (const f of readdirSync(new URL('agents', root)))
    for (const [, path] of read('agents/' + f).matchAll(/\$\{CLAUDE_PLUGIN_ROOT\}\/([^`]+)/g))
      assert.ok(existsSync(new URL(path, root)), `${f} names ${path}`);
});
