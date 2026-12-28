import test from 'node:test';
import assert from 'node:assert/strict';
import { buildProductSchema } from '../src/utils/schema.js';
import { toLegacyProductCardDTO, toLegacyVariationDTO } from '../src/utils/catalogDtoAdapters.js';

test('simple product uses the current offer, supplied MPN, and only known stock', () => {
  const schema = buildProductSchema({
    id: 10, slug: 'part-a', name: 'Part A', sku: 'PA-10', mpn: 'MFR-10', price: '12.50',
    stock_status: 'instock',
  });

  assert.equal(schema['@type'], 'Product');
  assert.equal(schema.sku, 'PA-10');
  assert.equal(schema.mpn, 'MFR-10');
  assert.equal(schema.offers.price, '12.50');
  assert.equal(schema.offers.availability, 'https://schema.org/InStock');
  assert.equal('priceValidUntil' in schema.offers, false);
});

test('sale end is emitted only from a supplied authoritative date', () => {
  const base = { id: 11, slug: 'part-b', name: 'Part B', price: '9.00', on_sale: true };
  assert.equal('priceValidUntil' in buildProductSchema(base).offers, false);
  assert.equal(
    buildProductSchema({ ...base, date_on_sale_to: '2026-12-31T23:59:59' }).offers.priceValidUntil,
    '2026-12-31',
  );
});

test('variable product describes all variants with stable SKU-derived URLs', () => {
  const schema = buildProductSchema(
    { id: 20, slug: 'tool', type: 'variable', name: 'Tool', sku: 'TOOL', price: '15.00' },
    [],
    [
      { id: 21, name: 'Tool - 8 inch', sku: 'TOOL-8', mpn: 'MFR-8', price: 15, stock_status: 'outofstock' },
      { id: 22, name: 'Tool - 10 inch', sku: 'TOOL-10', price: 17, stock_status: 'onbackorder' },
    ],
  );

  assert.equal(schema['@type'], 'ProductGroup');
  assert.equal(schema.productGroupID, 'TOOL');
  assert.equal(schema.url.endsWith('/products/tool'), true);
  assert.equal(schema.hasVariant[0].sku, 'TOOL-8');
  assert.equal(schema.hasVariant[0].mpn, 'MFR-8');
  assert.equal('mpn' in schema.hasVariant[1], false);
  assert.equal(schema.hasVariant[0].offers.url.endsWith('/products/tool/tool-8'), true);
  assert.equal(schema.hasVariant[0].offers.availability, 'https://schema.org/OutOfStock');
  assert.equal(schema.hasVariant[1].offers.availability, 'https://schema.org/BackOrder');
});

test('a selected SKU variation gets its own Product schema and canonical offer URL', () => {
  const product = { id: 23, slug: 'tool', type: 'variable', name: 'Tool', sku: 'TOOL' };
  const variations = [
    { id: 24, name: 'Tool - 8 inch', sku: 'TOOL-8', price: '15.00', stock_status: 'instock' },
    { id: 25, name: 'Tool - 10 inch', sku: 'TOOL-10', price: '17.00', stock_status: 'outofstock' },
  ];
  const schema = buildProductSchema(product, [], variations, variations[1]);

  assert.equal(schema['@type'], 'Product');
  assert.equal(schema.name, 'Tool - 10 inch');
  assert.equal(schema.sku, 'TOOL-10');
  assert.equal(schema.offers.price, '17.00');
  assert.equal(schema.offers.url.endsWith('/products/tool/tool-10'), true);
  assert.equal(schema.offers.availability, 'https://schema.org/OutOfStock');
});

test('catalog adapters preserve supplied MPNs through schema generation', () => {
  const product = toLegacyProductCardDTO({
    id: 40, slug: 'tool', name: 'Tool', type: 'variable',
    sku: 'STORE-40', mpn: 'MFR-40', price: { value: 20 },
  });
  const variant = toLegacyVariationDTO({
    id: 41, sku: 'STORE-41', mpn: 'MFR-41', price: { value: 20 },
  }, product);
  const schema = buildProductSchema(product, [], [variant]);
  assert.equal(schema.mpn, 'MFR-40');
  assert.equal(schema.hasVariant[0].mpn, 'MFR-41');
  const missing = toLegacyVariationDTO({ id: 42, sku: 'STORE-42' }, product);
  assert.equal('mpn' in buildProductSchema(product, [], [missing]).hasVariant[0], false);
});

test('a variation without a SKU does not inherit its parent identity', () => {
  const parent = { id: 40, sku: 'PARENT', name: 'Tool' };
  const variant = toLegacyVariationDTO({ id: 41, price: { value: 20 } }, parent);
  assert.equal(variant.sku, '');
  assert.equal(variant.part_number, '');
  assert.equal('sku' in buildProductSchema(parent, [], [variant], variant), false);
});

test('unknown inventory remains omitted from structured data', () => {
  for (const stock_status of ['', 'unknown', null]) {
    const schema = buildProductSchema({ id: 30, name: 'Unknown stock', price: '3.00', stock_status });
    assert.equal('availability' in schema.offers, false);
  }
});
