import type { Locale } from '../i18n';

/**
 * The position notes on the 1:100,000 sheets, in Vietnamese.
 *
 * A note is the last paragraph of `maps.description`, written in English in one of five fixed
 * sentences that use the preprint's terms (warning, not settled, two measures, not measured). It is
 * record text, not app copy, so it is matched here and not keyed in the dictionary. A description
 * that holds none of the five is returned unchanged; reword a note in the database and its pattern
 * must follow, or Vietnamese readers get the English.
 */
const D = String.raw`(\d+(?:\.\d+)? k?m)`;
const see = String.raw` See (https:\/\/doi\.org\/\S+[^\s.])\.`;

const NOTES: [RegExp, (...parts: string[]) => string][] = [
  [
    new RegExp(
      `Position warning: features on this sheet lie about ${D} from their true place \\(typical error, measured against modern rivers and relief\\)\\.${see}`
    ),
    (d, url) =>
      `Cảnh báo vị trí: thường lệch khoảng ${d} so với thực tế (đo theo sông ngòi, địa hình). Xem ${url}.`,
  ],
  [
    new RegExp(
      `Position warning: features on this sheet lie about ${D} from their true place \\(typical error, measured at points located by hand\\)\\.${see}`
    ),
    (d, url) =>
      `Cảnh báo vị trí: thường lệch khoảng ${d} so với thực tế (đo bằng tay). Xem ${url}.`,
  ],
  [
    new RegExp(
      `Position not settled: points located by hand on this sheet disagree by more than ${D}, so its error is not known\\.${see}`
    ),
    (d, url) => `Vị trí chưa chắc chắn: các điểm đo bằng tay lệch nhau hơn ${d}. Xem ${url}.`,
  ],
  [
    new RegExp(
      `Position: two measures disagree on this sheet\\. Modern rivers and relief give a typical error of about ${D}; points located by hand give about ${D}\\. Which is nearer the truth is not settled\\.${see}`
    ),
    (auto, hand, url) =>
      `Vị trí: hai cách đo không khớp, lệch khoảng ${auto} theo sông ngòi, địa hình; khoảng ${hand} theo điểm đo bằng tay. Xem ${url}.`,
  ],
  [
    new RegExp(`Position not measured: the error of this sheet could not be measured\\.${see}`),
    (url) => `Chưa đo được sai số vị trí. Xem ${url}.`,
  ],
];

/** `2.0 km` → `2,0 km`: Vietnamese writes the decimal with a comma. */
const viDistance = (part: string) => (/^\d+\.\d+ k?m$/.test(part) ? part.replace('.', ',') : part);

/** A description, or one paragraph of it, with its position note in the reader's language. */
export function localizePositionNote(text: string, locale: Locale): string {
  if (locale !== 'vi') return text;
  for (const [pattern, write] of NOTES) {
    const found = pattern.exec(text);
    if (found) return text.replace(found[0], () => write(...found.slice(1).map(viDistance)));
  }
  return text;
}
