/**
 * Cloudflare Turnstile: is this a person's browser? For the one endpoint that takes writes without
 * an account. The keys are built in, like the other secrets: `$env/dynamic/private` comes back empty
 * on Cloudflare Pages (docs/guides/deploy.md). They are read off the whole module, not imported by
 * name, so a build without them (Preview) still works; the endpoint then says it is closed rather
 * than letting everything in.
 */

import * as secrets from '$env/static/private';

type Keys = { TURNSTILE_SITE_KEY?: string; TURNSTILE_SECRET_KEY?: string };
// Read one by one: naming the whole module would copy every build variable into the bundle.
const siteKey = (secrets as Keys).TURNSTILE_SITE_KEY;
const secretKey = (secrets as Keys).TURNSTILE_SECRET_KEY;

export const turnstileSiteKey = (): string | null => (secretKey && siteKey ? siteKey : null);

/** True when Cloudflare accepts the token. The visitor's IP address is not sent. */
export async function turnstilePassed(token: string): Promise<boolean> {
  const res = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', {
    method: 'POST',
    body: new URLSearchParams({ secret: secretKey ?? '', response: token }),
  });
  if (!res.ok) throw new Error(`turnstile answered ${res.status}`);
  return ((await res.json()) as { success?: boolean }).success === true;
}
