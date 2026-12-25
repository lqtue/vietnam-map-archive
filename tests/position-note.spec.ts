import { expect, test } from '@playwright/test';
import { localizePositionNote } from '../src/lib/core/utils/positionNote';

const SEE = ' See https://doi.org/10.31223/X54N9M.';
// One of each sentence the records hold (25 Dec 2026), with what must survive translation.
const NOTES: [string, string, string[]][] = [
  [
    'Position warning: features on this sheet lie about 2.0 km from their true place (typical error, measured against modern rivers and relief).',
    'Cảnh báo vị trí:',
    ['2,0 km', 'sông ngòi'],
  ],
  [
    'Position warning: features on this sheet lie about 720 m from their true place (typical error, measured at points located by hand).',
    'Cảnh báo vị trí:',
    ['720 m', 'bằng tay'],
  ],
  [
    'Position not settled: points located by hand on this sheet disagree by more than 600 m, so its error is not known.',
    'Vị trí chưa chắc chắn:',
    ['600 m'],
  ],
  [
    'Position: two measures disagree on this sheet. Modern rivers and relief give a typical error of about 100 m; points located by hand give about 4.4 km. Which is nearer the truth is not settled.',
    'Vị trí:',
    ['khoảng 100 m theo sông ngòi', 'khoảng 4,4 km theo điểm đo bằng tay'],
  ],
  [
    'Position not measured: the error of this sheet could not be measured.',
    'Chưa đo được sai số vị trí.',
    [],
  ],
];

test('each position note reads in Vietnamese, with its numbers and link kept', () => {
  for (const [en, opening, kept] of NOTES) {
    const text = `Sheet at 1:100,000.\n\n${en}${SEE}`;
    const vi = localizePositionNote(text, 'vi');
    expect(vi.startsWith(`Sheet at 1:100,000.\n\n${opening}`), vi).toBe(true);
    for (const part of [...kept, 'Xem https://doi.org/10.31223/X54N9M.'])
      expect(vi).toContain(part);
    expect(vi).not.toMatch(/Position|sheet disagree|See /);
    expect(localizePositionNote(text, 'en')).toBe(text);
  }
});

test('text without a known note is left as written', () => {
  for (const text of ['A plan of Saigon.', 'Position warning: some other wording.', ''])
    expect(localizePositionNote(text, 'vi')).toBe(text);
});
