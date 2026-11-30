import test from 'node:test';
import assert from 'node:assert/strict';
import { buildProductSchema } from '../src/utils/schema.js';

test('simple product uses the current offer, SKU as MPN, and only known stock', () => {
  const schema = buildProductSchema({
    id: 10, slug: 'part-a', name: 'Part A', sku: 'PA-10', price: '12.50',
    stock_status: 'instock',
  });

  assert.equal(schema['@type'], 'Product');
  assert.equal(schema.sku, 'PA-10');
  assert.equal(schema.mpn, 'PA-10');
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

test('variable product describes all variants without changing on variant selection', () => {
  const schema = buildProductSchema(
    { id: 20, slug: 'tool', type: 'variable', name: 'Tool', sku: 'TOOL', price: '15.00' },
    [],
    [
      { id: 21, name: 'Tool - 8 inch', sku: 'TOOL-8', price: 15, stock_status: 'outofstock' },
      { id: 22, name: 'Tool - 10 inch', sku: 'TOOL-10', price: 17, stock_status: 'onbackorder' },
    ],
  );

  assert.equal(schema['@type'], 'ProductGroup');
  assert.equal(schema.productGroupID, 'TOOL');
  assert.equal(schema.url.endsWith('/products/tool'), true);
  assert.equal(schema.hasVariant[0].sku, 'TOOL-8');
  assert.equal(schema.hasVariant[0].mpn, 'TOOL-8');
  assert.equal(schema.hasVariant[0].offers.url.endsWith('?variant=21'), true);
  assert.equal(schema.hasVariant[0].offers.availability, 'https://schema.org/OutOfStock');
  assert.equal(schema.hasVariant[1].offers.availability, 'https://schema.org/BackOrder');
});

test('unknown inventory remains omitted from structured data', () => {
  for (const stock_status of ['', 'unknown', null]) {
    const schema = buildProductSchema({ id: 30, name: 'Unknown stock', price: '3.00', stock_status });
    assert.equal('availability' in schema.offers, false);
  }
});
