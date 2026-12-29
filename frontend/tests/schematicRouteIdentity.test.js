import test from 'node:test';
import assert from 'node:assert/strict';
import {
  buildSchematicDetailPath,
  canonicalizeSchematicBrandId,
  getSchematicIdFromRoute,
  getSchematicIdPrefix,
  getSchematicToolSlug,
  parseToolPartsPath,
} from '../src/data/schematicBrands.js';

test('TapeTech route identity maps the public brand ID to its established record prefix', () => {
  assert.equal(canonicalizeSchematicBrandId('tapetech'), 'tape-tech');
  assert.equal(getSchematicIdPrefix('tape-tech'), 'tapetech');
  assert.equal(getSchematicIdFromRoute('tape-tech', '76tt'), 'tapetech-76tt');
  assert.equal(getSchematicToolSlug('tapetech-76tt', 'tape-tech'), '76tt');
  assert.equal(buildSchematicDetailPath('tapetech-76tt', 'tape-tech'), '/parts/schematics/tape-tech/76tt');
  assert.equal(buildSchematicDetailPath('tapetech-80xxtt', 'tape-tech', '8034TT'), '/parts/schematics/tape-tech/80xxtt/8034tt');
});

test('legacy full-ID tool segments resolve to the same canonical record and short route slug', () => {
  const id = getSchematicIdFromRoute('tapetech', 'tapetech-76tt');
  assert.equal(id, 'tapetech-76tt');
  assert.equal(getSchematicToolSlug(id, 'tape-tech'), '76tt');
    assert.equal(buildSchematicDetailPath(id, 'tapetech'), '/parts/schematics/tape-tech/76tt');
});

test('TapeTech taper sheets resolve the canonical 07TT API identity before catalog hydration', () => {
  assert.deepEqual(
    parseToolPartsPath('/parts/tapetech-parts/automatic-tapers/tapetech-taper-body-parts'),
    { brandId: 'tape-tech', schematicId: 'tapetech-07tt', page: 1, variant: null },
  );
  assert.deepEqual(
    parseToolPartsPath('/parts/tapetech-parts/automatic-tapers/tapetech-taper-header-parts'),
    { brandId: 'tape-tech', schematicId: 'tapetech-07tt', page: 2, variant: null },
  );
});

test('all currently published TapeTech IDs round-trip through canonical tool routes', () => {
  const ids = [
    'tapetech-xhtt', 'tapetech-quickbox-qsx', 'tapetech-maxxbox-ehc', 'tapetech-90t',
    'tapetech-88tte', 'tapetech-85t', 'tapetech-80xxtt', 'tapetech-76tt',
    'tapetech-48tt', 'tapetech-42tt', 'tapetech-17tt',
  ];
  for (const id of ids) {
    const toolSlug = getSchematicToolSlug(id, 'tape-tech');
    assert.ok(toolSlug, `${id} should have a route tool segment`);
    assert.equal(getSchematicIdFromRoute('tape-tech', toolSlug), id);
    assert.equal(buildSchematicDetailPath(id, 'tape-tech'), `/parts/schematics/tape-tech/${toolSlug}`);
  }
});

test('brands whose route and record prefixes match retain their existing route identity', () => {
  assert.equal(getSchematicIdPrefix('columbia'), 'columbia');
  assert.equal(getSchematicIdFromRoute('columbia', 'angle-head'), 'columbia-angle-head');
  assert.equal(getSchematicToolSlug('columbia-angle-head', 'columbia'), 'angle-head');
  assert.equal(buildSchematicDetailPath('columbia-angle-head', 'columbia', '2.5AH'), '/parts/schematics/columbia/angle-head/2-5ah');
});

test('established category-page routes resolve exact tool identity despite a stale category slug', () => {
  const catalog = [{
    id: 'columbia-angle-head',
    brand: { id: 'columbia' },
    category: { id: 'angleheads' },
    pages: [{ page_number: 1, label: '3.5AH', route_slug: '3-5ah' }],
    variant_options: [{ sku: '3.5AH', key: '3.5AH' }],
  }];

  assert.deepEqual(
    parseToolPartsPath('/parts/columbia-tools-parts/automatic-tapers/angle-head-parts/3-5ah', catalog),
    { brandId: 'columbia', schematicId: 'columbia-angle-head', page: 1, variant: '3-5ah' },
  );
});

test('multi-page tool routes continue to resolve their page when the category slug differs', () => {
  const catalog = [{
    id: 'columbia-predator-taper',
    brand: { id: 'columbia' },
    category: { id: 'automatic-tapers' },
    pages: [
      { page_number: 1, label: 'Predator Taper Body', route_slug: 'predator-taper-body' },
      { page_number: 2, label: 'Predator Taper Head', route_slug: 'predator-taper-head' },
    ],
  }];

  assert.deepEqual(
    parseToolPartsPath('/parts/columbia-tools-parts/old-category/predator-taper-parts/predator-taper-head', catalog),
    { brandId: 'columbia', schematicId: 'columbia-predator-taper', page: 2, variant: null },
  );
});
