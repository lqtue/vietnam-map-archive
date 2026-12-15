/*
 * The retired tile cache, clearing itself away (Dec 2026).
 *
 * Until then this script kept a copy of every map tile a reader ever saw and never trimmed the
 * pile, so a returning visitor's browser searched an ever larger store before each tile. The image
 * server already sends `max-age=31536000, immutable`, so the browser's own cache does that job.
 *
 * Nothing registers this file any more. It stays because browsers that registered the old one ask
 * for it again on a later visit: this version empties the old store, then unregisters. Logins and
 * saved maps live elsewhere and are not touched. Do not delete it: a missing file can leave the old one running.
 */
self.addEventListener('install', () => self.skipWaiting());

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((names) =>
        Promise.all(names.filter((n) => n.startsWith('allmaps-cache-')).map((n) => caches.delete(n)))
      )
      .then(() => self.registration.unregister())
  );
});
