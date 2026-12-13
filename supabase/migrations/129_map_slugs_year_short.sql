-- Migration 129 — readable addresses: year + short name (data only)
--
-- What: re-mints `maps.slug` for 87 sheets so the address says what the year bar says,
-- year first: `sai-gon-viet-nam-city-maps-1-12-500` becomes `1968-sai-gon`,
-- `plan-topographique-du-20e-arrondissement-et-ses-environs` becomes
-- `1882-20e-arrondissement-et-environs`. The stem is the short name (migration 128) when a sheet
-- has one, else the name, reduced as `map_slug_base` does; a sheet with no year keeps the stem alone.
--
-- Which sheets: every stand-alone map (no series), the 22 AMS L909 city maps (their slugs carried
-- the series title, "viet-nam-city-maps-1-12-500"), and every series sheet that has a short name
-- (the arrondissement plates, the 1950 Bắc Việt sheets, the two KH-9 frames). Archived rows are
-- left alone. The other series sheets keep their slugs: those carry the sheet number and edition
-- (`sai-gon-l7014-6330-4-ed-3`), which is what tells a reader one sheet from the next.
--
-- The owner chose this on 13 Dec 2026 ("year + short name, old addresses redirect"). Review list:
-- `vma-snapshots/261212-ux-flow-preview/slugs/slug-plan-129.tsv` (id, status, year, old, new, name).
--
-- No link dies: migration 088's trigger moves each old slug into `map_slug_aliases`, which
-- /catalog/<old> 301s from, and /explore?map=<old> now reads too (`readExploreMap`, same PR).
-- No new slug equals any slug or alias held on 13 Dec, so no update collides with another.
-- Each update guards on the old slug: re-running changes nothing, and a sheet re-addressed by hand
-- since is left alone.
--
-- DEPLOY ORDER: deploy the app first (the Explore alias read), then push this. Reversible by
-- setting each slug back to the old one; the trigger then aliases the new one in turn.

update public.maps set slug = '1791-plan-de-la-riviere-de-saigon' where id = '787439c7-8015-496d-a458-df61b89a4391' and slug = 'plan-de-la-riviere-de-saigon';
update public.maps set slug = '1799-plan-de-la-ville-de-saigon' where id = '603210b8-8b1f-4ed6-b421-d43b960c39db' and slug = 'plan-de-la-ville-de-saigon-1799';
update public.maps set slug = '1815-plan-de-gia-dinh-tran-van-hoc' where id = 'b93e2b4b-45c4-4f0d-806e-5868bffcb742' and slug = 'plan-de-gia-dinh-et-des-environs-dresse-par-tran-van-hoc';
update public.maps set slug = '1819-plan-de-la-riviere-de-hue' where id = '6b344960-0b67-4240-8274-84983a0c7ede' and slug = 'plan-de-la-riviere-de-hue';
update public.maps set slug = '1862-plan-coffyn-pour-saigon' where id = 'f9b3c9b2-5a11-4e8a-8b11-c988b28ae6d3' and slug = 'batiments-civils-le-plan-du-colonel-du-genie-paul-coffyn-pour-une-ville-de-500-0';
update public.maps set slug = '1863-palanca-gutierrez-hue' where id = '876dc3c6-2709-4b80-bece-32ada0dfff76' and slug = 'administrados-al-s-coronel-don-carlos-palanca-gutierrez-dibujado';
update public.maps set slug = '1863-plan-du-port-de-saigon' where id = 'e0aaf392-ea00-4838-b461-8e49d34dd939' and slug = 'plan-du-port-de-saigon';
update public.maps set slug = '1864-saigon-port-plan' where id = '3926cf82-dc2b-437a-95b2-cdc119a9b318' and slug = 'saigon-port-plan';
update public.maps set slug = '1873-plan-de-hanoi-pham-dinh-bach' where id = '571b1f3d-62f2-4802-b3c2-b5727290bf55' and slug = 'hanoi-plan-dessine-par-pham-dinh-bach';
update public.maps set slug = '1878-plan-de-la-ville-de-saigon' where id = 'dc2eda7d-a4c7-47ff-81b0-af6ec07dd012' and slug = 'plan-de-la-ville-de-saigon-1878';
update public.maps set slug = '1880-plan-annamite-d-hanoi' where id = '6d4a78d2-6e06-47be-a2eb-b39bc9c642bf' and slug = 'plan-annamite-d-hanoi';
update public.maps set slug = '1881-arrondissement-de-baria' where id = 'd3ddd9b3-9276-4212-b51e-3f09606ec387' and slug = 'plan-topographique-de-l-arrondissement-de-baria';
update public.maps set slug = '1881-arrondissement-de-bien-hoa' where id = '48525b89-857b-4f66-96cb-7c94d98c473a' and slug = 'plan-topographique-de-l-arrondissement-de-bien-hoa';
update public.maps set slug = '1881-arrondissement-de-gocong' where id = '62a29997-a0d3-433d-aeab-a40552d3f2b3' and slug = 'plan-topographique-de-l-arrondissement-de-gocong';
update public.maps set slug = '1881-saigon-d-apres-nature' where id = '564e7cfd-655b-46ee-9e08-9f09e2cb8320' and slug = 'saigon-d-apres-nature-1881';
update public.maps set slug = '1882-plan-cadastral-de-saigon' where id = '0e02b9d9-9d40-4cca-8e41-8c8373d54d3b' and slug = 'plan-cadastral-de-la-ville-de-saigon-cochinchine-francaise';
update public.maps set slug = '1882-20e-arrondissement-et-environs' where id = '3d065384-bb09-4b8c-b46b-bf006d0c3ba3' and slug = 'plan-topographique-du-20e-arrondissement-et-ses-environs';
update public.maps set slug = '1882-arrondissement-de-cholon' where id = '2202a5ba-44d9-4fe2-ac0a-d1885b909c97' and slug = 'plan-topographique-de-l-arrondissement-de-cholon';
update public.maps set slug = '1882-arrondissement-de-bentre' where id = 'e9fc1c66-a004-414e-8e17-4599445662fd' and slug = 'plan-topographique-de-l-arrondissement-de-bentre';
update public.maps set slug = '1885-plan-de-la-citadelle-de-hue' where id = 'cabea3d4-92ff-4989-acc2-e9a4b351c16c' and slug = 'plan-de-la-citadelle-de-hue';
update public.maps set slug = '1885-arrondissement-de-saigon' where id = 'f680349a-9970-48cb-ad0b-420bf7ff3365' and slug = 'plan-topographique-de-l-arrondissement-de-saigon';
update public.maps set slug = '1885-arrondissement-de-mytho' where id = 'ff6489cd-b5fe-4dea-9513-5468f5972eb3' and slug = 'plan-topographique-de-l-arrondissement-de-mytho';
update public.maps set slug = '1885-arrondissement-de-vinh-long' where id = '8653da35-0366-49d3-b8e5-3f2512dcc84b' and slug = 'plan-topographique-de-l-arrondissement-de-vinh-long';
update public.maps set slug = '1885-arrondissement-de-sa-dec' where id = 'c110cf97-f0ba-4e55-97fa-f2241f8696b7' and slug = 'plan-topographique-de-l-arrondissement-de-sa-dec';
update public.maps set slug = '1886-arrondissement-de-longxuyen' where id = '2594e8c4-279f-4492-910d-be93f3bdbbf7' and slug = 'plan-topographique-de-l-arrondissement-de-longxuyen';
update public.maps set slug = '1887-arrondissement-de-tan-an' where id = 'bfc043c5-9023-4182-aa4e-807f4bffe762' and slug = 'plan-topographique-de-l-arrondissement-de-tan-an';
update public.maps set slug = '1888-cochinchine-francaise' where id = '2b5b399c-9a8c-4efc-b145-19557ab66363' and slug = 'cochinchine-francaise';
update public.maps set slug = '1888-arrondissement-de-tra-vinh' where id = '2f1e6b96-249f-422c-82cf-151e6c2e9cbc' and slug = 'plan-topographique-de-l-arrondissement-de-tra-vinh';
update public.maps set slug = '1889-itineraire-de-hue-a-tourane' where id = '9136b3ca-f73c-46a4-8acf-6d36920b6d89' and slug = 'carte-itineraire-de-hue-a-tourane';
update public.maps set slug = '1891-hanoi-et-ses-environs' where id = '9179d0ea-8e9e-4227-b82c-27671db5c525' and slug = 'plan-de-hanoi-et-de-ses-environs';
update public.maps set slug = '1895-plan-des-environs-de-saigon' where id = 'f08aa539-e46e-48f4-8689-dee80bd66ec9' and slug = 'plan-des-environs-de-saigon';
update public.maps set slug = '1898-saigon-plan' where id = '20ec4f9a-16bd-4895-a593-40c6ed9c9555' and slug = 'saigon-plan';
update public.maps set slug = '1900-environs-de-saigon' where id = 'e0193e00-8fd0-412c-92d1-46bbd1ef3d0d' and slug = 'environs-de-saigon';
update public.maps set slug = '1902-ville-de-saigon' where id = '7c2284f4-a329-450b-b769-a0e76202bcd4' and slug = 'ville-de-saigon-1902';
update public.maps set slug = '1909-map-of-imperial-city-of-hue' where id = '08369651-7d3d-4a8f-9b4d-390a6d0defd6' and slug = 'map-of-imperial-city-of-hue';
update public.maps set slug = '1909-province-de-thua-thien' where id = '5b07fabe-276e-4e1b-b031-5f414384b19b' and slug = 'province-de-thua-thien';
update public.maps set slug = '1912-saigon-cholon-et-environs' where id = '9249c588-678c-4292-be5b-7d47bbd9f6a2' and slug = 'saigon-cholon-et-environs';
update public.maps set slug = '1920-cochinchine-administrative' where id = '76cc876f-6c43-4e4c-b65a-595094db0017' and slug = 'cochinchine-administrative';
update public.maps set slug = '1921-plan-de-la-ville-de-saigon' where id = '9ba6f248-8aba-404a-b784-8dd5a546b720' and slug = 'plan-de-la-ville-de-saigon-1921';
update public.maps set slug = '1922-carte-routiere-de-saigon' where id = 'ffb0f3f0-12f9-4c19-a3bf-aba291c77c9d' and slug = 'carte-routiere-des-environs-de-saigon';
update public.maps set slug = '1923-saigon-cholon' where id = '1bce28f0-aa82-48eb-8e33-8f0b07182c2f' and slug = 'saigon-cholon';
update public.maps set slug = '1929-plan-de-la-ville-de-hanoi' where id = 'b37a4367-634c-4392-b8d8-132de67adbed' and slug = 'plan-de-la-ville-de-hanoi-1929';
update public.maps set slug = '1930-hue-et-ses-environs' where id = '6933c7a4-48c9-4dba-bfb6-dff7cd956cbb' and slug = 'hue-et-ses-environs';
update public.maps set slug = '1930-province-de-giadinh' where id = '9bc7ce55-8302-49e0-88bb-56de33b54884' and slug = 'plan-topographique-de-la-province-de-giadinh';
update public.maps set slug = '1942-plan-de-la-ville-de-hanoi' where id = '646e2363-372c-4825-9851-d5a2086ef078' and slug = 'plan-de-la-ville-de-hanoi-1942';
update public.maps set slug = '1942-plan-de-cholon' where id = '8c605819-a8c3-4b2f-aa4a-6fad12893eab' and slug = 'plan-de-cholon';
update public.maps set slug = '1942-plan-de-saigon' where id = '6989a04e-0f51-439e-9390-a6678aff374c' and slug = 'plan-de-saigon';
update public.maps set slug = '1945-town-plan-of-hue' where id = '6b91f382-450b-4324-bdef-b437f9a35e1f' and slug = 'town-plan-of-hue';
update public.maps set slug = '1950-bac-viet-bia-cover' where id = 'bd14c2ba-7570-402a-b7fd-904d1770d2b9' and slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-bia-cover';
update public.maps set slug = '1950-bac-viet-bang-ghep' where id = '9f5f4971-48a0-4331-a89d-c0c27a80f950' and slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-bang-ghep-sheet-index';
update public.maps set slug = '1950-bac-viet-an-chau' where id = 'e40584a2-08d7-4ffe-b718-3d2fea6f34bf' and slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-an-chau';
update public.maps set slug = '1950-bac-viet-bac-giang' where id = '58e70e52-8de0-46ff-904a-739e9cca7749' and slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-bac-giang';
update public.maps set slug = '1950-bac-viet-bui-chu' where id = '5c0eb469-7fa3-4666-8816-75da6a852c27' and slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-bui-chu';
update public.maps set slug = '1950-bac-viet-ha-noi' where id = 'ac95a63b-8a3c-4cde-8814-4431ac319e5c' and slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-ha-noi';
update public.maps set slug = '1950-bac-viet-hai-phong' where id = '1b8f2e92-c73b-43e9-9978-c9b913fbe0ed' and slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-hai-phong';
update public.maps set slug = '1950-bac-viet-hoa-binh' where id = 'f35a6a76-c520-497e-9a57-204699185118' and slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-hoa-binh';
update public.maps set slug = '1950-bac-viet-hung-yen' where id = '3e37c90d-67f0-47d6-a734-f5fb42016e4e' and slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-hung-yen';
update public.maps set slug = '1950-bac-viet-ninh-binh' where id = '8f5c901a-1b74-4107-a0cf-d48f9aea53dd' and slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-ninh-binh';
update public.maps set slug = '1950-bac-viet-quang-yen' where id = 'f0153ae6-4b5d-4f62-985b-c973aa7fdbac' and slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-quang-yen';
update public.maps set slug = '1950-bac-viet-viet-tri' where id = '3d1abe3b-4f8b-4b52-ac3c-f940ad96406b' and slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-viet-tri';
update public.maps set slug = '1950-bac-viet-vinh-bac-viet' where id = 'fc85abf6-f8e6-4025-97da-63e7ccc59ef2' and slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-vinh-bac-viet';
update public.maps set slug = '1950-bac-viet-chu-tu-legend' where id = '5b36aebe-b2b3-4cfa-a02d-782c59023812' and slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-chu-tu-legend';
update public.maps set slug = '1950-bac-viet-ban-ghep' where id = '440ddac1-a822-4e2a-b50b-e07a277ef6e4' and slug = 'ban-do-hanh-chinh-cac-tinh-trung-chau-bac-viet-ban-ghep-composite-map';
update public.maps set slug = '1951-hanoi-economique' where id = 'd0a9dba7-d7cd-492e-9ac1-087a9e62075f' and slug = 'hanoi-economique';
update public.maps set slug = '1958-carte-du-sud-vietnam' where id = 'f6b0e6e3-d6e8-428b-82f9-3228c78473ba' and slug = 'carte-du-sud-vietnam';
update public.maps set slug = '1959-do-thanh-sai-gon' where id = '34d4edb2-f7df-4c47-a65a-f6b471400396' and slug = 'do-thanh-sai-gon';
update public.maps set slug = '1963-da-lat-dalat' where id = '31cb3948-c472-4038-97ca-39ba3f7b5243' and slug = 'da-lat-dalat';
update public.maps set slug = '1966-quang-ngai' where id = '53dba25c-214c-43ea-83aa-fa4d47771d60' and slug = 'quang-ngai-1966';
update public.maps set slug = '1966-vinh-long' where id = '7b61354e-c6d1-4269-8b31-265a18d50251' and slug = 'vinh-long';
update public.maps set slug = '1968-ha-noi' where id = '0a8b92dc-4ad9-47b2-8072-ad570b73e327' and slug = 'ha-noi-viet-nam-city-maps-1-12-500';
update public.maps set slug = '1968-hue' where id = '1979d85d-cb9a-4a25-932f-9fefd22a1663' and slug = 'hue-viet-nam-city-maps-1-12-500';
update public.maps set slug = '1968-sai-gon' where id = '3a446d85-25a8-4e81-9cfc-8de357c3a5df' and slug = 'sai-gon-viet-nam-city-maps-1-12-500';
update public.maps set slug = '1968-bien-hoa' where id = '89678690-b373-40dd-8cfe-3f30eda78cd4' and slug = 'bien-hoa';
update public.maps set slug = '1968-chu-lai-and-vicinity' where id = '5c3efaaa-7a2a-48c6-bf56-00f40a86834f' and slug = 'chu-lai-and-vicinity';
update public.maps set slug = '1968-dong-hoi' where id = '92322b7a-04bb-47cc-91e2-7849697d1668' and slug = 'dong-hoi';
update public.maps set slug = '1968-hon-gay' where id = '0019a72f-4f79-4c09-8994-a8e53e6c65f5' and slug = 'hon-gay';
update public.maps set slug = '1968-hai-phong' where id = 'be4f52b0-3de1-4173-b0da-dc67664f53de' and slug = 'hai-phong-1968';
update public.maps set slug = '1968-nha-trang-verso' where id = 'e2c47c72-c351-47c7-8fe6-988d63351cc3' and slug = 'nha-trang-verso';
update public.maps set slug = '1968-nha-trang' where id = 'bcd9e4af-ed45-4f38-b9aa-d7d74d582ef4' and slug = 'nha-trang';
update public.maps set slug = '1968-phu-lang-thuong' where id = '85e5453a-e522-4409-a02b-6b296192f5c8' and slug = 'phu-lang-thuong-1968';
update public.maps set slug = '1968-tuy-hoa' where id = '4e080cb5-e23d-4c14-985c-214479dfdcae' and slug = 'tuy-hoa-1968';
update public.maps set slug = '1969-da-nang-tourane' where id = 'b8f45a79-7c9a-4277-ba97-395a18cd044f' and slug = 'da-nang-tourane';
update public.maps set slug = '1970-can-tho' where id = '06bffbae-020b-4cf1-b3c0-fcccb3d82c01' and slug = 'can-tho';
update public.maps set slug = '1970-vinh-and-ben-thuy' where id = '246f3a65-5af1-4ccf-96a3-ddc016e24ab5' and slug = 'vinh-and-ben-thuy';
update public.maps set slug = '1971-my-tho' where id = '09d5cdcd-a8e1-426a-be6e-90c37703c6a7' and slug = 'my-tho';
update public.maps set slug = '1972-kh-9-saigon' where id = 'b5abbe7a-5bf6-46a9-a3fa-76b490699960' and slug = 'kh-9-hexagon-saigon-4-nov-1972';
update public.maps set slug = '1976-kh-9-saigon' where id = 'c8956027-55f9-4655-9408-338e3045a1a9' and slug = 'kh-9-hexagon-saigon-24-feb-1976';
