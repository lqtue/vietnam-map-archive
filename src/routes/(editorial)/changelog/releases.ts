/**
 * The public version history.
 *
 * This is the reader-facing half: what changed, in plain language, one entry
 * per version. `CHANGELOG.md` at the repo root is the engineering half — the
 * same versions with the migrations, the deploy failures and the bug detail.
 * Add a release here and there together; nothing generates one from the other.
 *
 * `current: true` marks the version running now. Newest first.
 */
export interface Release {
  version: string;
  /** ISO date the version's work landed, or its first day. */
  date: string;
  /** What this version is, in a few words. */
  headline: string;
  /** Plain-language changes. Three to six is the useful length. */
  changes: string[];
  /** How the site runs, when that changed. Its own short list under the changes. */
  infrastructure?: string[];
  current?: boolean;
  /** Slug of the blog post that tells this version's story; the site banner links to it. */
  post?: string;
  /**
   * ROADMAP item names this rests on (`docs/ROADMAP.md`), so the public page and
   * the tracker cannot drift apart. `tests/work-items.spec.ts` fails on a name
   * that is neither open nor in `docs/roadmap-record.md`.
   */
  items?: string[];
  /** Set when the version lived in an earlier repository. */
  legacy?: boolean;
  /**
   * A real screenshot of that version running, or nothing.
   *
   * Only two versions have one, and that is not an omission to fill in later:
   * 3.0 through 6.0 have no deployed instance, and their code against today's
   * database renders error pages rather than that version's front page. A
   * reconstruction would be a picture of something that never shipped. Both
   * files come from `scripts/gen/gen-changelog-shots.mjs`; `src` is the 1200px cut
   * and the 600 beside it is offered as the small end of the srcset.
   */
  image?: { src: string; alt: string; caption: string };
}

export const releases: Release[] = [
  {
    version: '7.7',
    date: '2026-12-25',
    headline: 'Faster, citable, open to all',
    changes: [
      'Pages open sooner: the front page and the text pages are ready-made files, sheet pages fetch in parallel, and the map loads less code before the first old map appears.',
      'Draw a box on a sheet to cite it: you get a link to exactly that piece of the scan and a citation line with maker, title, date, holder and the day you looked.',
      'Any piece of a scan can now be fetched by its box, at any size up to the full scan, so other tools and papers can point at it directly.',
      'Side by side shows exactly two maps, each with its own year arrows. The opacity button changes the map you are looking at and says which.',
      'On a phone the catalogue lists maps the way the map does: a picture, the year, a short name. Collections sit behind four tabs.',
      'A tab left open picks up a new version of the site the next time you follow a link.',
      'Anyone can help read a map, with no account: type the words in three small pictures at maparchive.vn/contribute/read. Two people must type the same thing, and staff check it, before a word enters the archive.',
      'Our first preprint is out: how 579 sheet records of the French 1:100,000 map of Indochina were placed and how far off they are. It is not yet peer reviewed (doi.org/10.31223/X54N9M). The corrected positions are on the map, and one click loads a whole series.',
      'Search finds a place under its old, English and unaccented names, puts the best match first, and opens the map in the right place.',
      'Laos, Cambodia and southern China can be picked as places in the catalogue. A sheet known or thought to sit far out of place carries a warning on the map.',
      'Share and Cite are one screen, with citations in Chicago, APA, MLA, Harvard, BibTeX or RIS, and every page now has one plain look.',
      'Sixty-seven more maps of Saigon and Chợ Lớn, from thirteen collections. The archive now has 1,416 public maps. The new ones can be read on their own pages and are not yet placed on the map.',
    ],
    infrastructure: [
      'Map images now come straight from storage. Before, each one passed through a small program with a daily limit, and on 4 December that limit ran out and took the site down. In our test visits about nine in ten image requests now skip it, so a busy day is much less likely to do that again.',
      'Every map keeps its address, so links, citations and other tools work as before.',
      'Some maps drew blurred or out of place in other IIIF viewers, such as those built on OpenSeadragon. They now draw correctly there.',
    ],
    current: true,
    post: 'faster-on-phones-citable-2026-12',
  },
  {
    version: '7.6',
    date: '2026-12-13',
    headline: 'A map that works on a phone',
    changes: [
      'On a phone the map opens straight onto the 1959 plan of Saigon. Arrows beside its name step to the same place in other years, and one bar at the bottom opens every tool as a tile.',
      'Wherever you move the map, “Find maps here” lists the maps of that spot, city plans and survey sheets together. Nothing is looked up until you ask.',
      'Opacity is one button with four steps instead of a slider that is hard to drag with a thumb. The map stays north up, and a shared link now carries every map you had open and the side-by-side view.',
      'Long titles have short names on the map, and 87 sheets have addresses with their year in front, such as maparchive.vn/catalog/1968-sai-gon. Every old address still opens the same sheet.',
      'The front page starts with a city: pick Saigon, Hà Nội or Huế, then a year. It is half as long as before.',
      'Thinner lines, no yellow on hover, and one set of page names in the menu, the footer and the search window.',
    ],
  },
  {
    version: '7.5',
    date: '2026-10-06',
    headline: 'Clearer map classifications',
    changes: [
      'Map type, subject and geographic coverage are recorded separately, making river charts and administrative maps easier to distinguish from city plans.',
      'Proposed designs and reverse-side index scans have their own labels. Original classifications and supporting notes are preserved for review.',
      'Six uncertain originals remain flagged for closer examination of their legends.',
      'In the editor, long OCR labels wrap below the scan, and box captions no longer cover the original lettering.',
    ],
  },
  {
    version: '7.4',
    date: '2026-09-15',
    headline: 'Every sheet is addressed by its name',
    changes: [
      'The catalogue’s Area filter and table include every province listed for a sheet, so maps crossing a provincial boundary can be found from either side.',
      'A sheet’s address used to be a line of 36 random characters. It is the sheet’s own name now — maparchive.vn/catalog/plan-de-la-ville-de-saigon-1799 — so a link you paste into a message says what is on the other end before anyone clicks it.',
      'Every link anyone has ever shared still works. The old addresses forward to the new ones rather than breaking, and they will keep doing so.',
      'Where two sheets share a name, both carry their year — vinh-yen-1906 and vinh-yen-1919 — rather than one of them keeping the plain name and the other being given a number. Which sheet was added first is not something a reader should have to know.',
      'Correcting a sheet’s title no longer changes its address, so a typo fixed today cannot break a link someone shared last month.',
      'Of the 153 sheets in the archive, 147 have a name unique enough to need nothing else.',
    ],
  },
  {
    version: '7.3',
    date: '2026-09-14',
    headline: 'The scan itself, on the sheet’s own page',
    changes: [
      'Every sheet’s page now carries the scan, not a picture of it: click the map and it opens where it is, tiled, down to the paper. Full screen is one more click.',
      'The picture at the top of those pages was, for some sheets, 157 pixels wide stretched across the page. It is the largest size the archive actually holds now, and falls back on its own if that one was never made.',
      'Reading a sheet used to mean leaving its record behind: the viewer was a separate page that showed the scan and nothing else — not the title, not the date, not the places on it. There is one page per sheet now, and the old viewer address sends you to it, carrying the sheet you asked for.',
      'The tools for preparing and tracing sheets are unchanged and still where they were; only the read-only viewer moved.',
    ],
  },
  {
    version: '7.2',
    date: '2026-09-13',
    headline: 'Whole surveys, and a page for every sheet in one',
    changes: [
      "Two complete map surveys go onto the map as a single layer each: the US Army's 1:50,000 of all Vietnam (1963–1989) and the French 1:25,000 of Tonkin and Thanh Hóa (1903–1927). 514 sheets, two taps.",
      'Every survey now has a page listing every sheet it contains — including the ones the archive does not have. It says how many are held, how many have a scan someone has located, and how many nobody has found anywhere.',
      'Each of those sheets has its own page too, with the patch of ground it covers and a way to open the map there. 452 sheets of the 1:50,000 were drawable on the map but appeared in no list and no search, because the archive held them as tiles rather than as records.',
      'A survey is something you can send someone: the link now carries which survey is on the map, the same way it already carried which single sheet.',
      'The map thumbnails on the catalogue were blank for 56 published sheets. They are not blank any more, and the archive stopped asking for picture sizes that were never made.',
      'The front page says what the archive holds today rather than what it held in May, and no longer stops its date range at 1968 when the newest sheets run to 1984.',
    ],
  },
  {
    version: '7.1',
    date: '2026-09-12',
    headline: 'The volunteer tools, named after the work',
    changes: [
      'The tools for working on a scanned sheet are called what they do: Prepare a sheet, Check the text, Draw shapes. No more "triage" and "OCR".',
      'Checking the text is now four jobs you can pick between — the names on the map, the printed index, the numbers, and everything else — each showing how many rows are left. Clear all four and the sheet is done.',
      'Checking the printed legend or the name list frames the table on screen and reads it as a table, in the order the paper prints it.',
      'Drawing shapes, handing a sheet to the model, and checking what it drew are one page with three tabs instead of three separate pages.',
      'Every table in the archive sorts the same way and can be sorted from the keyboard. Blank cells stay at the bottom whichever way a column points.',
      'The catalogue reads top down: the filters fold out of one line above the results instead of standing in a column down the side, so the table has the whole page and shows every column again.',
      'The catalogue can be read as a list or as a wall of map thumbnails, and it remembers which you chose.',
      'The list of maps beside the map is the same list as the catalogue, with fewer columns — and each row now shows the sheet itself. Tap the picture to put it on the map.',
      'Tabs look and behave the same everywhere, and can be used from the keyboard. There were five different sets of them.',
      'Buttons, badges and cards were drawn nine different ways across the site; now there is one of each, in a few sizes. Nothing looks different — there is just far less of it to keep in step.',
      'Every old link still works.',
    ],
  },
  {
    version: '7.0',
    date: '2026-09-01',
    headline: 'Sixteen pages instead of twenty-three, and a front page that costs nothing',
    image: {
      src: '/images/changelog/changelog-7.0.webp',
      alt: 'The archive\u2019s front page: a two-tier top bar, the 1882 Plan Cadastral of Saigon over satellite imagery, a search box, and the Today\u20131882 slider pushed to the 1882 end.',
      caption:
        'The front page with the header slider pushed to 1882. The same gesture the whole archive is about, working before any JavaScript has run.',
    },
    changes: [
      'The archive is one place again. Every tool sits behind one Tools menu, the map is at /explore and scanned sheets at /scan, and switching what you are doing no longer reloads the map.',
      'A dark theme, and one set of colours across the whole site — taken off the printed sheets themselves.',
      'The front page opens with two photographs and a slider between them. The live map is further down, so a visitor who only wants to read does not pay for it.',
      'The map viewer has two panels now: the archive on the left, the sheet you are looking at on the right. One search box drives both.',
      'Reading the names off a sheet can finally be measured. A sheet that prints its own street directory is scored against it, so a change to the reader is judged on numbers rather than on how the output looks.',
      'The basemap is ours, hosted by us, covering Hanoi to the Mekong — no third-party tile service, no API key.',
      'The previous basemap provider began stamping "API KEY REQUIRED" on its tiles and the OSM Foundation’s tiles do not cover a busy site, so the base layer is one file we host. Ten deploys failed on the way.',
    ],
  },
  {
    version: '6.0',
    date: '2026-08-02',
    headline: 'A queue, a worker, and a codebase in layers',
    changes: [
      'Publishing a map now queues its own work — mirroring, tiling, warping — instead of someone running commands by hand.',
      'The machines that read sheets hold no database password. They are given a key that can only talk to the archive.',
      'One rule about what is visible: a sheet is draft, public or featured, and nothing else decides.',
      'Stories submitted by contributors go into a review queue.',
      'About 3,100 lines of dead code deleted, and the source split into layers a tool can check.',
    ],
  },
  {
    version: '5.2',
    date: '2026-06-01',
    headline: '/explore and /trip',
    changes: [
      'The map viewer became its own page, with a guided tour and a "what covers this spot" lookup.',
      '/trip plays a story on the map — the page a printed QR code points at.',
      'Catalogue search became one engine instead of three.',
    ],
  },
  {
    version: '5.1',
    date: '2026-05-12',
    headline: 'One layer stack, and a viewer that works on a phone',
    changes: [
      'Sheets stack like layers, each with its own opacity, and the stack survives a reload.',
      'On a phone the viewer is a full-bleed map with three tabs at the bottom.',
      'Sheets can be uploaded in batches, and Scout looks for candidates in other libraries.',
      'Full-text search across the catalogue.',
    ],
  },
  {
    version: '5.0',
    date: '2026-04-04',
    headline: 'The catalogue, the tracing tools, and the first reading pipeline',
    changes: [
      'One catalogue for everything, with editing built into it for staff.',
      'Footprints can be traced by hand — buildings, roads, waterways.',
      'The first pipeline that reads the printed names off a sheet.',
      'Scans are mirrored to our own storage, so the archive does not depend on someone else keeping a file online.',
      'The US Army 1:50,000 series (500+ sheets) was finished and its code deleted. Tiles moved to our own storage, and the first reading pipeline uses Gemini.',
    ],
  },
  {
    version: '4.1',
    date: '2026-03-08',
    headline: 'Blog, export, and the first attempt at automatic tracing',
    changes: [
      'An about page and a blog.',
      'Anything traced can be exported as a data file.',
      'A first go at tracing shapes automatically, later replaced.',
      'The first monthly note. It was also the only one.',
    ],
  },
  {
    version: '4.0',
    date: '2026-02-08',
    headline: 'Accounts, a database, and stories',
    changes: [
      'Sign-in, so contributions have an author and staff have tools.',
      'The maps moved into a real database instead of a file in the repository.',
      'Stories: a route across the map with stops and text, published for anyone to play.',
      'Installable on a phone.',
    ],
  },
  {
    version: '3.4',
    date: '2026-01-18',
    headline: 'View modes',
    changes: ['Side-by-side and lens comparison between an old sheet and the city now.'],
  },
  {
    version: '3.3',
    date: '2025-12-16',
    headline: 'Undo, shareable links, and rotation',
    changes: [
      'Drawing on the map can be undone and redone.',
      'A link carries the exact view it was copied at.',
      'Sheets can be rotated to sit square with the paper.',
    ],
  },
  {
    version: '3.0',
    date: '2025-10-27',
    headline: 'Rebuilt from scratch',
    changes: [
      'The same project, written a second time — this time as a real application rather than one long HTML file.',
    ],
  },
  {
    version: '2.1',
    date: '2025-06-17',
    headline: 'A time slider',
    legacy: true,
    image: {
      src: '/images/changelog/changelog-2.1.webp',
      alt: 'The 2025 site in Vietnamese: a 1799 plan of Saigon floating over satellite imagery, with a row of years from 1799 to 1984 along the bottom as a slider.',
      caption:
        'The 2025 site, still published. The row of years along the foot is the version\u2019s one new idea, and the reason it earned a number.',
    },
    changes: ['The maps could be moved through by year, instead of picked from a list.'],
  },
  {
    version: '2.0',
    date: '2025-04-20',
    headline: 'First stable public site',
    legacy: true,
    changes: ['A welcome screen, instructions, and a written narrative alongside the maps.'],
  },
  {
    version: '1.0',
    date: '2025-04-12',
    headline: 'One page and a folder of scans',
    legacy: true,
    changes: [
      'A single hand-written page showing scanned sheets of Saigon, published on GitHub Pages.',
    ],
  },
];
