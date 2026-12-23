/**
 * The research page's data: four topics, the cards under them, and the
 * projects the cards feed. Plan: `docs/plans/research-pages-plan.md` §1.
 *
 * A card is one line of work. Its `result` is a claim a reader may cite, so
 * every number in it comes from a file, and `studies` names that file. A study
 * whose files sit outside this public repo says so (`where: 'private'`), and
 * one that lives only on a branch or in a commit says which. The repo paths
 * are checked by `tests/research.spec.ts`: a moved or deleted file fails it.
 *
 * Card text stays in English, as blog posts do; the page chrome is translated.
 */

export type TopicKey = 'sources' | 'extraction' | 'linking' | 'change';
export type Status = 'done' | 'partial' | 'waiting' | 'stopped';

export interface Topic {
  key: TopicKey;
  title: string;
  /** One plain line under the title, for a reader outside the field. */
  line: string;
  /** What the field is and why it matters here. */
  about: string;
}

export interface Study {
  /** The key in the study register, or a short name. */
  key: string;
  label: string;
  /** `repo`: a path in this repository. `branch` / `commit`: a git ref. `private`: kept outside. */
  where: 'repo' | 'branch' | 'commit' | 'private';
  /** The path for `repo`, the ref for `branch` and `commit`; empty for `private`. */
  source: string;
}

export interface Card {
  key: string;
  topic: TopicKey;
  project?: ProjectKey;
  title: string;
  question: string;
  status: Status;
  /** One line with one number: what a reader sees before opening the card. */
  headline: string;
  result: string;
  studies: Study[];
  /** Blog slugs that tell the story behind the card. */
  posts: string[];
}

export type ProjectKey = 'vma' | 'hcmc-buildings' | 'fabric';

export interface Project {
  key: ProjectKey;
  title: string;
  aim: string;
  href?: string;
}

export const topics: Topic[] = [
  {
    key: 'sources',
    title: 'Source Discovery and Criticism',
    line: 'Which maps, texts and photos exist, which copy which, and how far each can be trusted.',
    about:
      'A map has to be found before anyone can use it, and two maps confirm each other only if one did not copy the other. The archive also measures its own checks: how long each takes and how often it is right.',
  },
  {
    key: 'extraction',
    title: 'Georeferencing and Information Extraction',
    line: 'Putting sheets in place, and reading their names and shapes as data.',
    about:
      'A scan is placed by matching points on it to the same points on a map of today. Then its names are read by OCR and its streets and buildings are traced. Each result is scored against something the model did not see.',
  },
  {
    key: 'linking',
    title: 'Historical Gazetteers and Multimodal Linking',
    line: 'One place across names, regimes, maps, texts and photos.',
    about:
      'A place in Vietnam may have a Nôm name, a French name and a new name after each reform. A gazetteer keeps them as one place, with the source and date of each name. A link ties a map, a decree, a book page or a photo to that place and date, and records who made it.',
  },
  {
    key: 'change',
    title: 'Spatial History and Urban Change',
    line: 'When streets, blocks and canals changed, with Saigon–Ho Chi Minh City as the worked case.',
    about:
      'Dated maps of one city show when each block was built and what stood there before. Each date lists the maps it comes from, because two maps that copy each other count as one.',
  },
];

export const projects: Project[] = [
  {
    key: 'vma',
    title: 'Vietnam Map Archive',
    aim: 'Historical maps of Vietnam, put back in place, with what they print read as data, which anyone can search, cite and download.',
    href: '/catalog',
  },
  {
    key: 'hcmc-buildings',
    title: 'Ho Chi Minh City buildings',
    aim: 'A built-by date for every block in the city, read from dated maps under a fixed set of rules, each date with the sheets it rests on. Data kept private while the method is tested.',
  },
  {
    key: 'fabric',
    title: 'Temporal Fabric, Saigon',
    aim: 'Seven Saigon sheets from 1882 to 1968, each placed on its own, stacked in 3D by year so one place can be followed from map to map. A prototype.',
    href: 'https://temporal-fabric-saigon.pages.dev/',
  },
];

/**
 * What the research is for: things a reader can do with the archive, or will be
 * able to once a test passes. `live` items link to the page where it works;
 * `testing` items carry no number here, because the card below holds it.
 */
export interface Application {
  key: string;
  title: string;
  line: string;
  state: 'live' | 'testing';
  href?: string;
}

export const applications: Application[] = [
  {
    key: 'find-place',
    title: 'Find one place across many maps',
    line: 'Search a place by any of its names and see every sheet that shows it, with the year and the holder.',
    state: 'live',
    href: '/catalog',
  },
  {
    key: 'cite-box',
    title: 'Cite one piece of a sheet',
    line: 'Draw a box on a scan and get a link to exactly that piece, with a citation line.',
    state: 'live',
    href: '/explore',
  },
  {
    key: 'place-sheet',
    title: 'Place a new sheet from its printed coordinates',
    line: 'Read the numbers on a sheet’s margin and put the sheet on the map, counting every wrong placement.',
    state: 'testing',
  },
  {
    key: 'follow-unit',
    title: 'Follow a district through its reforms',
    line: 'Trace one Saigon area from today back to an 1882 plan, each step a link to its source.',
    state: 'testing',
    href: '/blog/khanh-hoi-three-of-seven-2026-12',
  },
  {
    key: 'date-blocks',
    title: 'Date a city’s blocks from its maps',
    line: 'A built-by date for each block in Ho Chi Minh City, with the sheets it rests on.',
    state: 'testing',
  },
];

export const cards: Card[] = [
  // ── Source Discovery and Criticism ────────────────────────────────────────
  {
    key: 'checks',
    topic: 'sources',
    project: 'vma',
    title: 'Checks that could fail',
    question: 'What does a check cost, and does it catch the errors it is meant to catch?',
    status: 'partial',
    headline: 'A person spent at least 216 minutes on 1,224 OCR checks; 70% still wait.',
    result:
      'One person reviewing OCR labels spent at least 216 minutes on 1,224 decisions, and 70% of the 15,206 labels still wait for review. A trained reader of the printed map edges got 188 of 207 test crops right with no false accepts, but on a test set already seen, so it is not yet a pass.',
    studies: [
      {
        key: 'review-cost',
        label: 'What a check costs',
        where: 'repo',
        source: 'docs/journals/261012-manual-baseline.md',
      },
      {
        key: 'indochine-tick-audit',
        label: 'Printed-edge reader, Indochine 1:100,000',
        where: 'private',
        source: '',
      },
      {
        key: 'georef-blind',
        label: 'Placement checks that share their inputs (paper, not posted)',
        where: 'repo',
        source: 'docs/paper/draft.md',
      },
      {
        key: 'paper-audit-100k',
        label: 'Random audit of the 1:100,000 placements (not run)',
        where: 'branch',
        source: 'paper-audit-100k',
      },
    ],
    posts: ['ocr-audit-2026-08', 'measuring-the-ocr-2026-09'],
  },
  {
    key: 'copies',
    topic: 'sources',
    project: 'hcmc-buildings',
    title: 'Copies and independent witnesses',
    question: 'When two maps agree, is that a second witness or a copy?',
    status: 'done',
    headline: 'The 1947 plans copy the 1942 sheet, so they do not confirm it.',
    result:
      'The 1947 plans of Saigon repeat the 1942 sheet: 81% and 88% of their lines lie within 2 pixels of it, and of 5,585 readings one was kept as new, then withdrawn. For the US Army 1:50,000 survey, image features inside the neatline told the same sheet apart across two institutions on 11 of 11 sheets.',
    studies: [
      {
        key: 'agreement-not-confirmation',
        label: '1947 plans against 1942',
        where: 'private',
        source: '',
      },
      {
        key: 'copy-detect',
        label: 'Same sheet, two institutions (L7014)',
        where: 'private',
        source: '',
      },
    ],
    posts: [],
  },
  {
    key: 'sources',
    topic: 'sources',
    project: 'vma',
    title: "Every source on Vietnam's places, and who holds it",
    question: 'What exists, who holds it, and what has the archive taken in?',
    status: 'partial',
    headline: '1,594 maps in the catalogue, and 1,472 more waiting for review.',
    result:
      'Held: 1,594 maps in the catalogue, 1,350 of them public. Queued: 1,479 more found at seven holders, of which 7 have been decided. Known but not yet in: 470 ANOM records, 532 Virtual Saigon titles, 142,036 French air photos of 1947–56, and 20,980 stele rubbings in the north.',
    studies: [
      {
        key: 'corpus',
        label: 'Every map of Vietnam we know of',
        where: 'repo',
        source: 'docs/plans/corpus-plan.md',
      },
      {
        key: 'virtual-saigon',
        label: 'Virtual Saigon, read from saved pages',
        where: 'repo',
        source: 'scripts/scout/scout_virtual_saigon.mjs',
      },
      {
        key: 'l909-sources',
        label: 'Who holds the L909 sheets',
        where: 'branch',
        source: 'l909-sources',
      },
      {
        key: 'books-register',
        label: 'Books on Saigon and Vietnam, and who copies whom',
        where: 'private',
        source: '',
      },
    ],
    posts: ['scout-pipeline-2026-05', 'tonkin-topographic-series-2026-05'],
  },

  // ── Georeferencing and Information Extraction ─────────────────────────────
  {
    key: 'series',
    topic: 'extraction',
    project: 'vma',
    title: 'Placing whole map series',
    question:
      'Can a survey of hundreds of sheets be placed from what it prints, with a check that holds bad sheets back?',
    status: 'partial',
    headline: '269 of 437 US Army sheets sat 455 m off and passed their check.',
    result:
      "In the US Army's 1:50,000 survey, 269 of 437 sheets sat 395–528 m from where they belong (median 455 m), and each passed its own check. In the Indochine 1:100,000, 533 of 579 sheets were placed with no person; the series lay about 505 m west of the ground, and after one shift the typical error is 112 m on the 472 sheets measured (preprint, not peer reviewed). The Tonkin atlas of 1950 was placed from its printed grid alone: 11 sheets, no point clicked by hand.",
    studies: [
      {
        key: 'l7014-datum',
        label: 'L7014: the datum shift',
        where: 'repo',
        source: 'work/research/zenodo/package/regen/REGEN.md',
      },
      {
        key: 'indochine-100k',
        label: 'Indochine 1:100,000',
        where: 'repo',
        source: 'docs/journals/260930-series-georef-review-loop.md',
      },
      {
        key: 'tonkin-1950',
        label: 'Tonkin 1950, from the printed grid',
        where: 'repo',
        source: 'work/tonkin-1950/README.md',
      },
      {
        key: 'cochinchina-1889',
        label: 'Cochinchina 1889, by matching rivers',
        where: 'repo',
        source: 'work/cochinchina-1889/README.md',
      },
    ],
    posts: [
      'precise-but-not-accurate-2026-12',
      'how-the-georef-pipeline-works',
      'two-map-series-2026-09',
      'what-we-are-doing-now-2026-09',
    ],
  },
  {
    key: 'sheets',
    topic: 'extraction',
    project: 'hcmc-buildings',
    title: 'Single sheets: pieces, seams and error',
    question: 'How well can one sheet be placed, and how large is the error?',
    status: 'partial',
    headline: "Rejoining the 1923 plan's four pieces halved its error.",
    result:
      'The 1923 plan of Saigon–Chợ Lớn is four pieces of linen with gaps of 15–40 m between them; rejoining the pieces cut the error on hand-traced blocks from 17.2 to 9.2 m (p90). The 1942 Chợ Lớn sheet sat 25 m to the north-west; a refit cut its p90 from 39.3 to 19.9 m.',
    studies: [
      {
        key: 'refit-1923',
        label: '1923: four pieces and their seams',
        where: 'private',
        source: '',
      },
      { key: 'cholon-1942-refit', label: '1942 Chợ Lớn refit', where: 'private', source: '' },
      {
        key: 'refit-1959',
        label: '1959: which error number is the true one',
        where: 'private',
        source: '',
      },
      {
        key: 'aerial-1950',
        label: 'A 1950 air photo on the 1942 sheet',
        where: 'private',
        source: '',
      },
      {
        key: 'kh9-1972',
        label: 'A 1972 satellite frame, placed automatically (stopped)',
        where: 'private',
        source: '',
      },
      {
        key: 'panorama-match',
        label: 'A street panorama on the old sheets (stopped at 131 m)',
        where: 'commit',
        source: 'bb8d22c6',
      },
    ],
    posts: ['buildings-as-ground-control'],
  },
  {
    key: 'names',
    topic: 'extraction',
    project: 'vma',
    title: 'Reading place names',
    question:
      'How many of the names a sheet prints does the OCR find, scored against the sheet itself?',
    status: 'done',
    headline: 'The OCR found 298 of 375 names on the 1959 plan.',
    result:
      "On the 1959 plan of Saigon, the OCR found 298 of the 375 names in the sheet's own street index, and 94% of those sit in the grid square the index gives. On the 1950 Tonkin atlas, 23 of 50 commune names near Hà Nội are fully readable; the misses are tone marks.",
    studies: [
      {
        key: 'ocr-names',
        label: 'OCR scored against the street index',
        where: 'repo',
        source: 'work/ocr/README.md',
      },
      {
        key: 'tonkin-names',
        label: 'Commune names on the 1950 Tonkin atlas',
        where: 'repo',
        source: 'docs/NOW.md',
      },
    ],
    posts: ['measuring-the-ocr-2026-09', 'inside-the-sheets-2026-09'],
  },
  {
    key: 'shapes',
    topic: 'extraction',
    project: 'hcmc-buildings',
    title: 'Tracing streets and buildings',
    question: 'Can a model trace blocks, plots and buildings off an old sheet, and how do we know?',
    status: 'partial',
    headline: 'A model with no training found 62% of 1882 blocks.',
    result:
      'A segmentation model used with no training found 62% of District 1 street blocks on the 1882 plan and 84% on the 1942 one; most misses are blocks merged together. On the 1882 plots and buildings, a colour pass scores 0.33 and 0.12, and those scores do not reproduce: fetching the scan again moves them by up to 0.13.',
    studies: [
      {
        key: 'semap-blocks',
        label: 'Street blocks, 1882–1968, no training',
        where: 'private',
        source: '',
      },
      {
        key: 'shapes-1882',
        label: '1882 plots and buildings',
        where: 'repo',
        source: 'docs/journals/260919-seg-audit.md',
      },
      {
        key: 'mapsam2-upstream',
        label: "MapSAM2 reproduces its paper's result",
        where: 'repo',
        source: 'docs/journals/261116-mapsam2-upstream-repro.md',
      },
      {
        key: 'admin-lines',
        label: 'Boundary lines by colour and dash',
        where: 'repo',
        source: 'work/image-processing/experiments/admin-lines/README.md',
      },
    ],
    posts: [],
  },

  // ── Historical Gazetteers and Multimodal Linking ──────────────────────────
  {
    key: 'today',
    topic: 'linking',
    project: 'vma',
    title: "Old places, today's city",
    question: 'What stands today where the 1882 plan prints a name?',
    status: 'waiting',
    headline: '81% of 1882 street names fall within 15 m of a street today.',
    result:
      "81% of the street names printed on the 1882 plan fall within 15 m of a street of today. Links from each 1882 place to what stands there now are proposed by a machine and wait for a person's check.",
    studies: [
      {
        key: 'hcmc-streets',
        label: "Today's streets against the 1882 labels",
        where: 'private',
        source: '',
      },
      {
        key: 'place-links',
        label: '1882 places to today',
        where: 'repo',
        source: 'work/image-processing/experiments/place-links',
      },
    ],
    posts: [],
  },
  {
    key: 'units',
    topic: 'linking',
    project: 'vma',
    title: 'Administrative units through time',
    question:
      'Can one area be traced from the 2025 reform back to 1882, each step with its own source?',
    status: 'stopped',
    headline: 'Khánh Hội back to 1882: 3 of 7 steps had an independent source.',
    result:
      'For Khánh Hội and Vĩnh Hội (District 4), 3 of 7 steps have an independent source, and the test stopped at its deadline. The 1943 count of communes, 23,031, now rests on a primary figure.',
    studies: [
      {
        key: 'khanh-hoi-chain',
        label: 'Khánh Hội, 2025 back to 1882',
        where: 'repo',
        source: 'work/image-processing/experiments/admin-lines/khanh-hoi-chain.md',
      },
      {
        key: 'biggest-admin-change',
        label: 'The biggest administrative change',
        where: 'repo',
        source: 'docs/journals/261110-biggest-admin-change.md',
      },
    ],
    posts: ['khanh-hoi-three-of-seven-2026-12'],
  },
  {
    key: 'one-place',
    topic: 'linking',
    title: 'One place, every source',
    question: 'When was the Nguyễn Huệ canal filled, and do independent sources agree?',
    status: 'done',
    headline: 'The Nguyễn Huệ canal was filled in two stages, 1870 and 1887–90.',
    result:
      'The upper canal was filled by 1870, on two independent sources; the lower canal between January 1887 and September 1890. Plans, 17 dated photos and written sources were checked against each other; only sources that do not copy each other count.',
    studies: [{ key: 'canal-case', label: 'The Nguyễn Huệ canal', where: 'private', source: '' }],
    posts: [],
  },

  // ── Spatial History and Urban Change ──────────────────────────────────────
  {
    key: 'dating',
    topic: 'change',
    project: 'hcmc-buildings',
    title: 'Dating a city block by block',
    question: 'When was each block of the city built, read from dated maps under fixed rules?',
    status: 'partial',
    headline: '8,085 of 46,682 city blocks dated from checked maps.',
    result:
      "8,085 of the city's 46,682 blocks have a built-by year from checked sources, 29,324 with draft sources added. All six checked sources rest on one person's labels.",
    studies: [
      { key: 'hcmc-dating', label: 'Block dating', where: 'private', source: '' },
      {
        key: 'anchor-decay',
        label: "How far back today's blocks hold",
        where: 'private',
        source: '',
      },
      { key: 'urban-expansion', label: 'Built area since 1975', where: 'private', source: '' },
      {
        key: 'then-now',
        label: 'Then and now: 1882 against 2023',
        where: 'repo',
        source: 'work/image-processing/experiments/then-now',
      },
      {
        key: 'dong-ngac',
        label: 'Đông Ngạc villages on two Tonkin editions',
        where: 'private',
        source: '',
      },
    ],
    posts: [],
  },
];
