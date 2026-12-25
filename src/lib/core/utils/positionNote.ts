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
      `Cảnh báo vị trí: các đối tượng trên bản đồ này nằm cách vị trí thật khoảng ${d} (sai số điển hình, đo theo sông ngòi và địa hình ngày nay). Xem ${url}.`,
  ],
  [
    new RegExp(
      `Position warning: features on this sheet lie about ${D} from their true place \\(typical error, measured at points located by hand\\)\\.${see}`
    ),
    (d, url) =>
      `Cảnh báo vị trí: các đối tượng trên bản đồ này nằm cách vị trí thật khoảng ${d} (sai số điển hình, đo tại các điểm định vị bằng tay). Xem ${url}.`,
  ],
  [
    new RegExp(
      `Position not settled: points located by hand on this sheet disagree by more than ${D}, so its error is not known\\.${see}`
    ),
    (d, url) =>
      `Vị trí chưa kết luận được: các điểm định vị bằng tay trên bản đồ này lệch nhau hơn ${d}, nên chưa biết sai số của bản đồ. Xem ${url}.`,
  ],
  [
    new RegExp(
      `Position: two measures disagree on this sheet\\. Modern rivers and relief give a typical error of about ${D}; points located by hand give about ${D}\\. Which is nearer the truth is not settled\\.${see}`
    ),
    (auto, hand, url) =>
      `Vị trí: hai cách đo trên bản đồ này không khớp nhau. Đo theo sông ngòi và địa hình ngày nay, sai số điển hình khoảng ${auto}; đo tại các điểm định vị bằng tay, khoảng ${hand}. Chưa kết luận được cách nào gần đúng hơn. Xem ${url}.`,
  ],
  [
    new RegExp(`Position not measured: the error of this sheet could not be measured\\.${see}`),
    (url) => `Vị trí chưa đo được: không đo được sai số của bản đồ này. Xem ${url}.`,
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
