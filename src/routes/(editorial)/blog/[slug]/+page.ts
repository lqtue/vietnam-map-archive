import { error, redirect } from '@sveltejs/kit';
import { getPost, MOVED_TO_CHANGELOG } from '../posts';
import type { PageLoad } from './$types';

export const load: PageLoad = ({ params }) => {
  const moved = MOVED_TO_CHANGELOG[params.slug];
  if (moved) throw redirect(301, `/changelog#v${moved.replace('.', '-')}`);
  const post = getPost(params.slug);
  if (!post) {
    throw error(404, `Post not found: ${params.slug}`);
  }
  return { post };
};
