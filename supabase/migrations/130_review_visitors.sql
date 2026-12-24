-- Migration 130 — review tasks anyone can answer, without an account
--
-- /contribute/read asks a visitor to type the words in three small crops of a map. Two are unread;
-- one has a known answer (`review_items.gold`), mixed in and not marked. A reading goes forward
-- only when two visitors who passed their known word typed the same thing, and staff still decide.
--
-- * review_tasks.audience gains 'anyone'. The staff review page and its API do not offer such tasks.
-- * review_events gains `visitor` (a random id the browser keeps; no name, no IP address) and `round`
--   (the answers sent together). An event has a reviewer or a visitor, never both. One visitor
--   answers an item once; that unique index is also what makes a resent round store nothing twice.
-- * review_round() picks the crops. Items one visitor has answered come first, so that pairs complete
--   instead of every item ending with one reading. An item leaves the pool when two counted answers
--   agree (`verdicts.key`, the folded text; '' is "can't read") or after four counted answers.
--
-- `verdicts` on these events: { text, key, counts }. `counts` is the server's: the visitor got the
-- known word right in that round.
--
-- Deploy order: push this before the app that has /api/contribute/words. Additive; no older code
-- reads the new columns.

alter table public.review_tasks drop constraint if exists review_tasks_audience_check;
alter table public.review_tasks add constraint review_tasks_audience_check
  check (audience in ('staff', 'signed_in', 'anyone'));
comment on column public.review_tasks.audience is
  'Who may answer: staff (admin/mod), any signed-in user, or anyone (no account; /contribute/read).';

alter table public.review_events add column if not exists visitor uuid;
alter table public.review_events add column if not exists round uuid;
alter table public.review_events drop constraint if exists review_events_one_author;
alter table public.review_events add constraint review_events_one_author
  check (reviewer is null or visitor is null);
comment on column public.review_events.visitor is
  'Random id kept in the browser of someone without an account. Not a person: a second device is a second id.';
comment on column public.review_events.round is
  'The answers a visitor sent together. Known words are judged per round.';

create unique index if not exists review_events_visitor_item_idx
  on public.review_events (task, visitor, item_id) where visitor is not null;

create or replace function public.review_round(
  p_task text, p_visitor uuid, p_unread integer, p_known integer
) returns table (item_id text, bound text, payload jsonb, known boolean)
language sql volatile security definer set search_path = '' as $$
  with mine as (
    select e.item_id from public.review_events e
    where e.task = p_task and e.visitor = p_visitor
  ), per_key as (
    select e.item_id, e.verdicts->>'key' as k, count(*) as n
    from public.review_events e
    where e.task = p_task and e.visitor is not null and e.verdicts->>'counts' = 'true'
    group by 1, 2
  ), tally as (
    select p.item_id, sum(p.n) as answers, max(p.n) as agreeing from per_key p group by 1
  ), free as (
    select i.item_id, i.bound, i.payload, i.gold is not null as known,
           coalesce(t.answers, 0) as answers, coalesce(t.agreeing, 0) as agreeing
    from public.review_items i left join tally t using (item_id)
    where i.task = p_task and i.active and i.item_id not in (select m.item_id from mine m)
  ), unread as (
    select f.item_id, f.bound, f.payload, f.known from free f
    where not f.known and f.agreeing < 2 and f.answers < 4
    order by (f.answers > 0) desc, random() limit p_unread
  ), answered as (
    select f.item_id, f.bound, f.payload, f.known from free f
    where f.known order by random() limit p_known
  )
  select r.item_id, r.bound, r.payload, r.known
  from (select * from unread union all select * from answered) r
  order by random();
$$;
comment on function public.review_round(text, uuid, integer, integer) is
  'The crops for one visitor''s round on an open-to-anyone task, known ones mixed in. `known` is for the server only: never send it to the page. Migration 130.';
revoke all on function public.review_round(text, uuid, integer, integer) from public, anon, authenticated;
grant execute on function public.review_round(text, uuid, integer, integer) to service_role;
