import test from 'node:test';
import assert from 'node:assert/strict';
import { toLegacyProductCardDTO } from '../src/utils/catalogDtoAdapters.js';

test('preserves the authoritative brand term slug separately from its label', () => {
  const product = toLegacyProductCardDTO({
    id: 1,
    brand: { label: 'Columbia Taping Tools', slug: 'columbia-taping-tools', taxonomy_slug: 'columbia-tools' },
  });
  assert.equal(product.brand, 'Columbia Taping Tools');
  assert.equal(product.brand_taxonomy_slug, 'columbia-tools');
});

test('does not invent a taxonomy destination when the term slug is missing', () => {
  const product = toLegacyProductCardDTO({ id: 2, brand: { label: 'Unknown Brand', slug: 'unknown-brand' } });
  assert.equal(product.brand_taxonomy_slug, '');
});
