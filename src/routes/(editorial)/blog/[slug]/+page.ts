import { error, redirect } from '@sveltejs/kit';
import { getPost, MOVED_TO_CHANGELOG } from '../posts';
import type { PageLoad } from './$types';

/**
 * Every post in `posts.ts` is built at deploy (`svelte.config.js` lists them);
 * the retired addresses and unknown slugs are not, and still answer from the
 * Worker with their 301 and 404.
 */
export const prerender = true;

export const load: PageLoad = ({ params }) => {
  const moved = MOVED_TO_CHANGELOG[params.slug];
  if (moved) throw redirect(301, `/changelog#v${moved.replace('.', '-')}`);
  const post = getPost(params.slug);
  if (!post) {
    throw error(404, `Post not found: ${params.slug}`);
  }
  return { post };
};
