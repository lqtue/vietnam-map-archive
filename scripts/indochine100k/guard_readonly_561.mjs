// Preload for a read-only run:  node --import <this file> ...
// Refuses every request that is not GET/HEAD, and sends the writer's info.json size check to the R2 tile
// host instead of the Worker (no Worker quota; any other Worker request is refused). Prints a count at exit.
// For an approved apply: VMA_ALLOW_WRITES=1 lets writes through and keeps the redirect.
const real = globalThis.fetch;
const seen = {};
globalThis.fetch = (input, init = {}) => {
  let url = typeof input === 'string' ? input : (input.url ?? String(input));
  const method = String(init.method ?? input.method ?? 'GET').toUpperCase();
  if (method !== 'GET' && method !== 'HEAD' && process.env.VMA_ALLOW_WRITES !== '1') throw new Error(`read-only guard: refused ${method} ${url}`);
  const worker = 'https://iiif.maparchive.vn/iiif/';
  if (url.startsWith('https://iiif.maparchive.vn/')) {
    if (!(url.startsWith(worker) && url.endsWith('/info.json')))
      throw new Error(`read-only guard: refused Worker request ${url}`);
    url = 'https://tiles.maparchive.vn/tiles/' + url.slice(worker.length);
    input = url;
  }
  const host = new URL(url).host;
  seen[host] = (seen[host] ?? 0) + 1;
  return real(input, init);
};
process.on('exit', () => console.error(`guard (writes ${process.env.VMA_ALLOW_WRITES === '1' ? 'ALLOWED' : 'refused'}), requests by host:`, JSON.stringify(seen)));
