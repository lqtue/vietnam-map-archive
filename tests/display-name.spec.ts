/**
 * Pure check of the short display name (migration 127). No browser, no network.
 */
import { test, expect } from '@playwright/test';
import { displayName } from '../src/lib/core/utils/displayName';

const FULL = 'Plan topographique du 20e arrondissement et ses environs';

test('no short name: the full name shows', () => {
  expect(displayName({ name: FULL })).toBe(FULL);
  expect(displayName({ name: FULL, short_name: null })).toBe(FULL);
});

test('a blank short name counts as none', () => {
  expect(displayName({ name: FULL, short_name: '   ' })).toBe(FULL);
  expect(displayName({ name: FULL, short_name: '' })).toBe(FULL);
});

test('a short name replaces the full name, trimmed', () => {
  expect(displayName({ name: FULL, short_name: ' Saigon 1882 ' })).toBe('Saigon 1882');
});
