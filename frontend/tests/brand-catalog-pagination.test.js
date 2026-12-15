import test from 'node:test';
import assert from 'node:assert/strict';
import { buildCatalogProductParams } from '../src/services/catalogPlatformCache.js';
import { buildCatalogUrl } from '../src/utils/catalogUrlState.js';

test('brand pages request the exact taxonomy term and matching page size', () => {
  const params = buildCatalogProductParams({ brandTerm: 'columbia-tools', brands: ['Columbia Tools'], page: 2, perPage: 25 });
  assert.equal(params.brand_term, 'columbia-tools');
  assert.equal(params.page, 2);
  assert.equal(params.per_page, 25);
  assert.ok(params.brand);
});

test('brand pagination links retain the public brand route', () => {
  assert.equal(buildCatalogUrl({ page: 2 }, { brandSlug: 'columbia-tools' }), '/products/brands/columbia-tools?page=2');
  assert.equal(buildCatalogUrl({ page: 1 }, { brandSlug: 'columbia-tools' }), '/products/brands/columbia-tools');
});
