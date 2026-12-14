import { readFileSync } from 'node:fs';
import { test, expect } from '@playwright/test';
import config from '../svelte.config.js';
import { posts, MOVED_TO_CHANGELOG } from '../src/routes/(editorial)/blog/posts';

/**
 * The static pages are named in three places that must agree: the route's
 * `prerender = true`, `kit.prerender.entries` (svelte.config.js) and `_headers`
 * (their `frame-ancestors` header). This checks the last two against the posts,
 * so a new blog post is not shipped as a Worker page by accident.
 */
const prerender = config.kit?.prerender;
const entries = (prerender?.entries ?? []) as string[];
const headers = readFileSync('_headers', 'utf8');

test('every blog post is built in English and in Vietnamese', () => {
  for (const post of posts) {
    expect(entries).toContain(`/blog/${post.slug}`);
    expect(entries).toContain(`/vi/blog/${post.slug}`);
  }
});

test('retired post addresses are not built (they redirect from the Worker)', () => {
  for (const slug of Object.keys(MOVED_TO_CHANGELOG)) {
    expect(entries).not.toContain(`/blog/${slug}`);
  }
});

test('every built page has its own header rule, in both languages', () => {
  const rules = new Set(headers.split('\n').filter((l) => l.startsWith('/')));
  for (const path of entries.filter((p) => !p.startsWith('/blog/') && !p.startsWith('/vi/blog/'))) {
    expect(rules, path).toContain(path);
  }
  expect(rules).toContain('/blog/*');
  expect(rules).toContain('/vi/blog/*');
});

test('crawling stays off', () => {
  expect(prerender?.crawl).toBe(false);
});

test('_redirects carries every retired post address, with the changelog target', () => {
  const redirects = readFileSync('_redirects', 'utf8');
  for (const [slug, version] of Object.entries(MOVED_TO_CHANGELOG)) {
    const target = `/changelog#v${version.replace('.', '-')}`;
    expect(redirects).toContain(`/blog/${slug} ${target} 301`);
    expect(redirects).toContain(`/vi/blog/${slug} ${target} 301`);
  }
});
