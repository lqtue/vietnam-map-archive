-- Migration 127 — an optional short display name for a map
--
-- What: `maps.short_name`, nullable. A name short enough for tight places: the phone's year bar
-- and the phone's rows, where "Plan topographique du 20e arrondissement et ses environs" takes
-- the whole screen. Null means "use `name`".
--
-- Why: the owner chose a second, optional name over truncating the full one. The full `name`
-- stays canonical for search (`search_vector`, `explore_search_vector`), the slug (migration 088)
-- and the catalogue page. `short_name` feeds none of those: the slug triggers
-- (`maps_assign_slug`, `maps_demote_bare_slug`) read `name` and `year` only, and the search
-- vectors are built from `name` and the other long fields, so a short name cannot move an address
-- or a search hit.
--
-- The check: null, or 1-40 characters once trimmed. The app trims and turns "" into null before it
-- writes (`orNull` in `mapFields.ts`), so the check is a backstop, not the first line.
--
-- Explore: `explore_maps_page` (migration 126) returns each page row as `to_jsonb(m)` minus a few
-- long columns, so `short_name` rides along with no change to the function. The
-- `jsonb_build_object('id', m.id, 'name', m.name, ...)` in its first CTE only feeds filtering and
-- paging; nothing reads `short_name` there, so the function is NOT re-created here. The app side
-- is `MAP_BASE_COLUMNS` (lists, /api/search) and `fields` in `server/exploreMaps.ts` (which
-- spreads `MAP_BASE_COLUMNS`).
--
-- DEPLOY ORDER: push 127 BEFORE deploying the app code that selects `short_name`. Until the
-- column exists every list query naming it fails (the migration 104 lesson). Additive and
-- reversible: `alter table public.maps drop column short_name`.

alter table public.maps
  add column if not exists short_name text;

alter table public.maps
  drop constraint if exists maps_short_name_length;

alter table public.maps
  add constraint maps_short_name_length
  check (short_name is null or char_length(btrim(short_name)) between 1 and 40);

comment on column public.maps.short_name is
  'Optional short display name for tight places (the phone year bar, phone rows). The full `name` stays canonical for search, the slug and the catalogue page. Never feeds the slug (migration 088). Migration 127.';
