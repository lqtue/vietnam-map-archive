/**
 * The refusal every prerendered page that reads the database shares.
 *
 * A static page is the file everyone is served until the next deploy, so a bad
 * day for the database must fail the build, not ship an empty page. The data
 * layer logs a failed query and returns zeros, so each page says what "complete"
 * means for its own data and passes the verdict here.
 *
 * CI builds against the local Supabase stack's address with no stack running
 * (`.env.test`); that build is never deployed, so a loopback URL may bake an
 * empty page rather than fail the check. Production and preview builds refuse.
 */

import { PUBLIC_SUPABASE_URL } from '$env/static/public';
import { building } from '$app/environment';

const LOCAL_STACK = /^https?:\/\/(127\.0\.0\.1|localhost)(:|\/|$)/;

export function refuseIncompleteBuild(complete: boolean, what: string): void {
  if (building && !LOCAL_STACK.test(PUBLIC_SUPABASE_URL) && !complete) {
    throw new Error(`${what} data is incomplete (a query failed); refusing to build it.`);
  }
}
