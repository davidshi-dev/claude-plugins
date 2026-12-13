import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';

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

test('trip-page skill holds the page and the gate', () => {
  assert.ok(existsSync(new URL('skills/trip-page/assets/trip-page.html', root)));
  assert.ok(!existsSync(new URL('skills/trip-planner/assets', root)));
  const page = read('skills/trip-page/SKILL.md');
  assert.match(page, /## Before you build/);
  assert.match(page, /unchanged/);
  assert.match(section(read('skills/trip-planner/SKILL.md'), '## 8. Trip page'), /trip-page/);
});
