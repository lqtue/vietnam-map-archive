/**
 * Pure check: every file a research card cites still exists.
 *
 * A card's result is a claim a reader may cite, and `studies` names the file
 * it comes from. A moved or deleted file would leave the card pointing at
 * nothing, and the page would still render, so nothing else would notice.
 * Private studies carry no path; branch and commit refs are checked by git.
 */
import { test, expect } from '@playwright/test';
import { existsSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { cards, topics, projects } from '../src/routes/(editorial)/research/cards';
import { posts } from '../src/routes/(editorial)/blog/posts';

/** CI clones one commit deep: no other branch, no old commit. Those two checks run on a full clone. */
const shallow =
  execFileSync('git', ['rev-parse', '--is-shallow-repository']).toString().trim() === 'true';

const studies = cards.flatMap((c) => c.studies.map((s) => [c.key, s] as const));

test('every repo path a card cites exists', () => {
  const missing = studies
    .filter(([, s]) => s.where === 'repo' && !existsSync(s.source))
    .map(([c, s]) => `${c}: ${s.source}`);
  expect(missing).toEqual([]);
});

test('every commit a card cites is known to git', () => {
  test.skip(shallow, 'shallow clone');
  const unknown = studies
    .filter(([, s]) => s.where === 'commit')
    .filter(([, s]) => {
      try {
        execFileSync('git', ['cat-file', '-e', `${s.source}^{commit}`], { stdio: 'ignore' });
        return false;
      } catch {
        return true;
      }
    })
    .map(([c, s]) => `${c}: ${s.source}`);
  expect(unknown).toEqual([]);
});

test('every branch a card cites is on origin, so its link opens', () => {
  test.skip(shallow, 'shallow clone');
  const missing = studies
    .filter(([, s]) => s.where === 'branch')
    .filter(([, s]) => {
      try {
        execFileSync('git', ['rev-parse', '--verify', `refs/remotes/origin/${s.source}`], {
          stdio: 'ignore',
        });
        return false;
      } catch {
        return true;
      }
    })
    .map(([c, s]) => `${c}: ${s.source}`);
  expect(missing).toEqual([]);
});

test('a private study carries no path, and a public one does', () => {
  const wrong = studies
    .filter(([, s]) => (s.where === 'private') !== (s.source === ''))
    .map(([c, s]) => `${c}: ${s.key}`);
  expect(wrong).toEqual([]);
});

test('every card names a known topic, project and post', () => {
  const topicKeys = new Set(topics.map((t) => t.key));
  const projectKeys = new Set(projects.map((p) => p.key));
  const slugs = new Set(posts.map((p) => p.slug));
  const bad = cards.flatMap((c) => [
    ...(topicKeys.has(c.topic) ? [] : [`${c.key}: topic ${c.topic}`]),
    ...(c.project && !projectKeys.has(c.project) ? [`${c.key}: project ${c.project}`] : []),
    ...c.posts.filter((s) => !slugs.has(s)).map((s) => `${c.key}: post ${s}`),
  ]);
  expect(bad).toEqual([]);
});

test('every topic has at least one card, and card keys are unique', () => {
  expect(topics.filter((t) => !cards.some((c) => c.topic === t.key)).map((t) => t.key)).toEqual([]);
  expect(new Set(cards.map((c) => c.key)).size).toBe(cards.length);
});
