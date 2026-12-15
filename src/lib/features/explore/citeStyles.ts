/**
 * A sheet, or a box on it, as a citation in the styles people are asked for. Pure: the record
 * goes in, text comes out, so a test can read every style.
 *
 * Two rules hold for all of them. A part the record lacks is left out, never guessed. And the
 * style's own words stay English ("Map", "Accessed"), because that is how the style prints them;
 * only `plain` (`citationText`) follows the reader's language.
 */
import type { PixelBox } from '$lib/core/iiif/cropLink';
import { citationText, sheetPage, type CiteSource } from './citeBox';

export const CITE_STYLES = [
  { id: 'plain', label: 'Plain text' },
  { id: 'chicago', label: 'Chicago' },
  { id: 'apa', label: 'APA' },
  { id: 'mla', label: 'MLA' },
  { id: 'harvard', label: 'Harvard' },
  { id: 'bibtex', label: 'BibTeX' },
  { id: 'ris', label: 'RIS (Zotero, EndNote)' },
] as const;
export type CiteStyle = (typeof CITE_STYLES)[number]['id'];

export const isCiteStyle = (v: unknown): v is CiteStyle => CITE_STYLES.some((s) => s.id === v);

/** A run of text; `italic` is kept for the page and for a paste into a word processor. */
export interface CitePart {
  text: string;
  italic?: boolean;
}

export interface CiteInput {
  src: CiteSource;
  /** The boxed part and its crop link; null cites the whole sheet. */
  box: { box: PixelBox; link: string } | null;
  origin: string;
  accessed: Date;
  words: { detail: string; heldBy: string; via: string; accessed: string };
  locale: string;
}

const SITE = 'Vietnam Map Archive';
const MONTHS =
  'January February March April May June July August September October November December'.split(
    ' '
  );
/** MLA shortens every month longer than four letters. */
const MLA_MONTHS = 'Jan. Feb. Mar. Apr. May June July Aug. Sept. Oct. Nov. Dec.'.split(' ');

const stop = (s: string) => (/[.?!]$/.test(s) ? s : `${s}.`);
const pad = (n: number) => String(n).padStart(2, '0');

export function cite(style: CiteStyle, input: CiteInput): CitePart[] {
  const { src, box, origin, accessed: at } = input;
  if (style === 'plain') {
    return [
      {
        text: citationText(
          src,
          box?.box ?? null,
          box?.link ?? null,
          origin,
          at,
          input.words,
          input.locale
        ),
      },
    ];
  }
  const maker = [src.creator, src.publisher].map((s) => s?.trim()).find(Boolean) ?? '';
  const date = src.yearLabel?.trim() || (src.year ? String(src.year) : '');
  const title: CitePart = { text: src.name.trim(), italic: true };
  const holder = src.holder?.trim() ?? '';
  const url = sheetPage(src, origin);
  const [d, m, y] = [at.getDate(), at.getMonth(), at.getFullYear()];
  // The crop link carries the box's pixels in its own address, so the box is said once.
  const detail = box ? ` Detail: ${box.link}` : '';
  const t = (text: string): CitePart => ({ text });

  switch (style) {
    case 'chicago':
      return [
        t(maker ? `${stop(maker)} ` : ''),
        title,
        t(
          `. Map. ${stop(date || 'n.d.')} ${holder ? `${stop(holder)} ` : ''}${SITE}. ` +
            `Accessed ${MONTHS[m]} ${d}, ${y}. ${url}.${detail}`
        ),
      ];
    case 'apa': {
      const when = `(${date || 'n.d.'}).`;
      return [
        t(maker ? `${stop(maker)} ${when} ` : ''),
        title,
        t(
          ` [Map].${maker ? '' : ` ${when}`} ${holder ? `${holder}; ` : ''}${SITE}. ${url}${detail}`
        ),
      ];
    }
    case 'mla':
      return [
        t(maker ? `${stop(maker)} ` : ''),
        title,
        t(`. ${date ? `${stop(date)} ` : ''}${holder ? `${stop(holder)} ` : ''}`),
        { text: SITE, italic: true },
        t(`, ${url}. Accessed ${d} ${MLA_MONTHS[m]} ${y}.${detail}`),
      ];
    case 'harvard': {
      const when = `(${date || 'n.d.'})`;
      return [
        t(maker ? `${maker} ${when} ` : ''),
        title,
        t(
          `${maker ? '' : ` ${when}`} [Map]. ${holder ? `${stop(holder)} ` : ''}` +
            `Available at: ${url} (Accessed: ${d} ${MONTHS[m]} ${y}).${detail}`
        ),
      ];
    }
    case 'bibtex': {
      const key = (src.slug || `vma-${src.sheetId}`).replace(/[^A-Za-z0-9-]/g, '');
      // Doubled braces: a survey office is one name, not a surname and forenames.
      const fields: [string, string][] = [
        ['author', maker && `{${tex(maker)}}`],
        ['title', `{${tex(src.name.trim())}}`],
        ['year', src.year ? String(src.year) : tex(date)],
        ['howpublished', `Map. ${SITE}`],
        [
          'note',
          [holder && `Original held by ${tex(holder)}`, box && `Detail: \\url{${box.link}}`]
            .filter(Boolean)
            .join('. '),
        ],
        ['url', url],
        ['urldate', `${y}-${pad(m + 1)}-${pad(d)}`],
      ];
      const body = fields.filter(([, v]) => v).map(([k, v]) => `  ${k} = {${v}}`);
      return [t(`@misc{${key},\n${body.join(',\n')}\n}`)];
    }
    case 'ris': {
      const lines: [string, string][] = [
        ['TY', 'MAP'],
        ['AU', maker],
        ['TI', src.name.trim()],
        ['PY', src.year ? String(src.year) : ''],
        ['DA', src.year && date !== String(src.year) ? date : ''],
        ['AV', holder],
        ['DP', SITE],
        ['UR', url],
        ['Y2', `${y}/${pad(m + 1)}/${pad(d)}`],
        ['N1', box ? `Detail: ${box.link}` : ''],
      ];
      const body = lines.filter(([, v]) => v).map(([k, v]) => `${k}  - ${v}`);
      return [t(`${body.join('\n')}\nER  - `)];
    }
  }
}

/** The characters BibTeX would read as commands. */
const TEX: Record<string, string> = {
  '\\': '\\textbackslash{}',
  '~': '\\textasciitilde{}',
  '^': '\\textasciicircum{}',
};
const tex = (s: string) => s.replace(/[\\{}&%$#_~^]/g, (c) => TEX[c] ?? `\\${c}`);

export const partsText = (parts: CitePart[]): string => parts.map((p) => p.text).join('');

const escape = (s: string) =>
  s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
/** The same line with its italics, for the clipboard's rich half. */
export const partsHtml = (parts: CitePart[]): string =>
  parts.map((p) => (p.italic ? `<i>${escape(p.text)}</i>` : escape(p.text))).join('');
