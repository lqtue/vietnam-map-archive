import { expect, test } from '@playwright/test';
import { readFileSync } from 'node:fs';

/** The old tile cache grew without limit on every reader's device; `static/sw.js` only clears it. */
test('the service worker clears the old tile store, then removes itself, and nothing registers it', async () => {
  const handlers: Record<string, (e: { waitUntil: (p: Promise<unknown>) => void }) => void> = {};
  const stores = new Set(['allmaps-cache-v1', 'allmaps-cache-v2', 'someone-else']);
  let unregistered = false;
  const self = {
    addEventListener: (name: string, run: (typeof handlers)[string]) => (handlers[name] = run),
    skipWaiting: () => {},
    registration: { unregister: async () => (unregistered = true) },
  };
  const caches = {
    keys: async () => [...stores],
    delete: async (name: string) => stores.delete(name),
  };
  new Function('self', 'caches', readFileSync('static/sw.js', 'utf8'))(self, caches);
  let done: Promise<unknown> = Promise.resolve();
  handlers.activate({ waitUntil: (p) => (done = p) });
  await done;
  expect([...stores]).toEqual(['someone-else']);
  expect(unregistered).toBe(true);
  expect(handlers.fetch, 'it must not stand between the page and the network').toBeUndefined();
  expect(readFileSync('src/routes/+layout.svelte', 'utf8')).not.toContain('serviceWorker');
});
