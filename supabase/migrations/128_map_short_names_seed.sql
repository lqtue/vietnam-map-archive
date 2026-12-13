-- Migration 128 — short display names for the maps that need one (data seed)
--
-- What: sets `maps.short_name` (added by migration 127) for 39 sheets whose full names are too
-- long for the phone's year bar: the 1881-1888 arrondissement plans, the 1950 Bắc Việt provincial
-- sheets, the two KH-9 frames, and a few others. Matched by slug, one update per sheet.
--
-- Source: the list in `vma-snapshots/261212-ux-flow-preview/short-names/short-names-draft.tsv`
-- (slug, year, name, short_name). The owner approved the list on 13 Dec 2026, with one change: the
-- two KH-9 rows read "KH-9, Saigon" with no date, because the year shows beside the name.
-- Every short name is 40 characters or fewer (the check from migration 127).
--
-- Never overwrites an edit: each update guards with `and short_name is null`, so a short name set
-- by hand in the admin editor wins and re-running this file changes nothing. A slug that matches no
-- sheet is skipped silently.
--
-- DEPLOY ORDER: after migration 127 (the column must exist). Data only; reversible with
-- `update public.maps set short_name = null where slug in (...)`.

update public.maps set short_name = 'Plan de Gia Định (Trần Văn Học)' where slug = 'plan-de-gia-dinh-et-des-environs-dresse-par-tran-van-hoc' and short_name is null;
update public.maps set short_name = 'Plan Coffyn pour Saigon' where slug = 'batiments-civils-le-plan-du-colonel-du-genie-paul-coffyn-pour-une-ville-de-500-0' and short_name is null;
update public.maps set short_name = 'Palanca Gutierrez, Huế' where slug = 'administrados-al-s-coronel-don-carlos-palanca-gutierrez-dibujado' and short_name is null;
update public.maps set short_name = 'Plan de Hanoï (Pham-Dinh-Bach)' where slug = 'hanoi-plan-dessine-par-pham-dinh-bach' and short_name is null;
update public.maps set short_name = 'Arrondissement de Baria' where slug = 'plan-topographique-de-l-arrondissement-de-baria' and short_name is null;
update public.maps set short_name = 'Arrondissement de Bien-Hoa' where slug = 'plan-topographique-de-l-arrondissement-de-bien-hoa' and short_name is null;
update public.maps set short_name = 'Arrondissement de Gocong' where slug = 'plan-topographique-de-l-arrondissement-de-gocong' and short_name is null;
update public.maps set short_name = 'Plan cadastral de Saigon' where slug = 'plan-cadastral-de-la-ville-de-saigon-cochinchine-francaise' and short_name is null;
update public.maps set short_name = 'Arrondissement de Bentre' where slug = 'plan-topographique-de-l-arrondissement-de-bentre' and short_name is null;
update public.maps set short_name = 'Arrondissement de Cholon' where slug = 'plan-topographique-de-l-arrondissement-de-cholon' and short_name is null;
update public.maps set short_name = '20e arrondissement et environs' where slug = 'plan-topographique-du-20e-arrondissement-et-ses-environs' and short_name is null;
update public.maps set short_name = 'Arrondissement de Mytho' where slug = 'plan-topographique-de-l-arrondissement-de-mytho' and short_name is null;
update public.maps set short_name = 'Arrondissement de Sa Dec' where slug = 'plan-topographique-de-l-arrondissement-de-sa-dec' and short_name is null;
update public.maps set short_name = 'Arrondissement de Saigon' where slug = 'plan-topographique-de-l-arrondissement-de-saigon' and short_name is null;
update public.maps set short_name = 'Arrondissement de Vinh Long' where slug = 'plan-topographique-de-l-arrondissement-de-vinh-long' and short_name is null;
update public.maps set short_name = 'Arrondissement de Longxuyen' where slug = 'plan-topographique-de-l-arrondissement-de-longxuyen' and short_name is null;
update public.maps set short_name = 'Arrondissement de Tan An' where slug = 'plan-topographique-de-l-arrondissement-de-tan-an' and short_name is null;
update public.maps set short_name = 'Arrondissement de Tra Vinh' where slug = 'plan-topographique-de-l-arrondissement-de-tra-vinh' and short_name is null;
update public.maps set short_name = 'Itinéraire de Huế à Tourane' where slug = 'carte-itineraire-de-hue-a-tourane' and short_name is null;
update public.maps set short_name = 'Hanoï et ses environs' where slug = 'plan-de-hanoi-et-de-ses-environs' and short_name is null;
update public.maps set short_name = 'Carte routière de Saïgon' where slug = 'carte-routiere-des-environs-de-saigon' and short_name is null;
update public.maps set short_name = 'Province de Giadinh' where slug = 'plan-topographique-de-la-province-de-giadinh' and short_name is null;
update public.maps set short_name = 'Bắc Việt: An Châu' where slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-an-chau' and short_name is null;
update public.maps set short_name = 'Bắc Việt: Bùi Chu' where slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-bui-chu' and short_name is null;
update public.maps set short_name = 'Bắc Việt: Bắc Giang' where slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-bac-giang' and short_name is null;
update public.maps set short_name = 'Bắc Việt: Hà Nội' where slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-ha-noi' and short_name is null;
update public.maps set short_name = 'Bắc Việt: Hòa Bình' where slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-hoa-binh' and short_name is null;
update public.maps set short_name = 'Bắc Việt: Hưng Yên' where slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-hung-yen' and short_name is null;
update public.maps set short_name = 'Bắc Việt: Hải Phòng' where slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-hai-phong' and short_name is null;
update public.maps set short_name = 'Bắc Việt: Ninh Bình' where slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-ninh-binh' and short_name is null;
update public.maps set short_name = 'Bắc Việt: Quảng Yên' where slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-quang-yen' and short_name is null;
update public.maps set short_name = 'Bắc Việt: Việt Trì' where slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-viet-tri' and short_name is null;
update public.maps set short_name = 'Bắc Việt: Vịnh Bắc Việt' where slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-vinh-bac-viet' and short_name is null;
update public.maps set short_name = 'Bắc Việt: bìa (cover)' where slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-bia-cover' and short_name is null;
update public.maps set short_name = 'Bắc Việt: bản ghép' where slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-ban-ghep-composite-map' and short_name is null;
update public.maps set short_name = 'Bắc Việt: bảng ghép' where slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-bang-ghep-sheet-index' and short_name is null;
update public.maps set short_name = 'Bắc Việt: chú từ (legend)' where slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-chu-tu-legend' and short_name is null;
update public.maps set short_name = 'KH-9, Saigon' where slug = 'kh-9-hexagon-saigon-4-nov-1972' and short_name is null;
update public.maps set short_name = 'KH-9, Saigon' where slug = 'kh-9-hexagon-saigon-24-feb-1976' and short_name is null;
