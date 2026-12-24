/**
 * Cloudflare Turnstile: is this a person's browser? For the one endpoint that takes writes without
 * an account. The keys are read at request time, so a build without them works; the endpoint then
 * says it is closed rather than letting everything in.
 */

import { env } from '$env/dynamic/private';

export const turnstileSiteKey = (): string | null =>
  env.TURNSTILE_SECRET_KEY && env.TURNSTILE_SITE_KEY ? env.TURNSTILE_SITE_KEY : null;

/** True when Cloudflare accepts the token. The visitor's IP address is not sent. */
export async function turnstilePassed(token: string): Promise<boolean> {
  const res = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', {
    method: 'POST',
    body: new URLSearchParams({ secret: env.TURNSTILE_SECRET_KEY ?? '', response: token }),
  });
  if (!res.ok) throw new Error(`turnstile answered ${res.status}`);
  return ((await res.json()) as { success?: boolean }).success === true;
}
