import { expect, test } from '@playwright/test';
import { parseWordRound, roundCounts, wordKey } from '../src/lib/server/wordRound';

/**
 * The rules behind /contribute/read. They decide whose reading counts, and a slip in any of them
 * looks like bad readers rather than a bug.
 */

const NOW = 1_800_000_000_000;
const V = '11111111-1111-4111-8111-111111111111';
const R = '22222222-2222-4222-8222-222222222222';
const ans = (over = {}) => ({
  item_id: 'a',
  bound: 'b',
  text: 'Rue',
  shown_at: NOW - 5000,
  decided_at: NOW,
  ...over,
});
const body = (over = {}) => ({ visitor: V, round: R, token: 't', answers: [ans()], ...over });

test('readings match without accents, case, spaces or punctuation', () => {
  expect(wordKey('Vge de Tân An')).toBe(wordKey('vge. de tan an'));
  expect(wordKey('N° 19')).toBe(wordKey('No 19'));
  expect(wordKey('Đồng Ông Tố')).toBe('dongongto');
  expect(wordKey('MANŒUVRES')).toBe(wordKey('Manoeuvres'));
  expect(wordKey('Tân An')).not.toBe(wordKey('Tân Am'));
});

test('a round counts only with its known word answered and right', () => {
  const g = (text: string | null) => ({ text, gold: { accept: ['Mairie'] } });
  const unread = { text: 'x', gold: null };
  expect(roundCounts([unread, g('MAIRIE'), unread])).toBe(true);
  expect(roundCounts([unread, g('x'), unread])).toBe(false);
  expect(roundCounts([unread, g(null), unread])).toBe(false);
  // Leaving the known word out of the round must not get round the check.
  expect(roundCounts([unread, unread])).toBe(false);
});

test('a badly shaped round is refused', () => {
  expect(parseWordRound(body(), NOW).answers[0].text).toBe('Rue');
  expect(parseWordRound(body({ answers: [ans({ text: null })] }), NOW).answers[0].text).toBeNull();
  for (const bad of [
    null,
    body({ visitor: 'me' }),
    body({ token: '' }),
    body({ answers: [] }),
    body({ answers: Array.from({ length: 4 }, (_, i) => ans({ item_id: `i${i}` })) }),
    body({ answers: [ans(), ans()] }),
    body({ answers: [ans({ text: ' ?! ' })] }),
    body({ answers: [ans({ text: 'x'.repeat(201) })] }),
    body({ answers: [ans({ decided_at: NOW - 9000 })] }),
    body({ answers: [ans({ decided_at: NOW + 60_000 })] }),
    body({ answers: [ans({ shown_at: '5' })] }),
  ])
    expect(() => parseWordRound(bad, NOW), JSON.stringify(bad)?.slice(0, 80)).toThrow();
});
