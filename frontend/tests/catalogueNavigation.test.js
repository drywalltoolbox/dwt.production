import test from 'node:test';
import assert from 'node:assert/strict';
import {
  catalogueSpread, catalogueSpreads, parsePageJump, spreadLabel,
} from '../src/components/catalogues/catalogueNavigation.js';

test('landscape spreads match the cover and paired pages used by the flip engine', () => {
  assert.deepEqual(catalogueSpread(0, 28, 'landscape'), [0]);
  assert.deepEqual(catalogueSpread(11, 28, 'landscape'), [11, 12]);
  assert.deepEqual(catalogueSpread(12, 28, 'landscape'), [11, 12]);
  assert.deepEqual(catalogueSpread(27, 28, 'landscape'), [27]);
  assert.equal(spreadLabel([11, 12]), '12–13');
  for (const count of [1, 2, 3, 28, 110, 111]) {
    assert.deepEqual(catalogueSpreads(count, 'landscape').flat(), Array.from({ length: count }, (_, i) => i));
    assert.deepEqual(catalogueSpreads(count, 'portrait').flat(), Array.from({ length: count }, (_, i) => i));
    assert.ok(catalogueSpreads(count, 'portrait').every((spread) => spread.length === 1));
  }
});

test('page jumps accept valid pages and displayed ranges and reject invalid input', () => {
  assert.equal(parsePageJump(' 12–13 ', 28), 12);
  assert.equal(parsePageJump('110', 110), 110);
  assert.equal(parsePageJump('2-3', 28), 2);
  for (const value of ['', '0', '-1', '29', '12–29', '13–12', '2.5', '12abc']) {
    assert.equal(parsePageJump(value, 28), null, value);
  }
});
