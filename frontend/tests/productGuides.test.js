import test from 'node:test';
import assert from 'node:assert/strict';
import { getProductGuides } from '../src/data/productGuides.js';

test('shows the verified guide for its exact simple product SKU', () => {
  const guides = getProductGuides({ sku: '07TT', is_variable: false });
  assert.equal(guides.length, 1);
  assert.deepEqual(guides[0].models, ['07TT', '07TT-C']);
  assert.equal(guides[0].url, 'https://tapetech.com/wp-content/uploads/2022/07/07TTC_OG.pdf');
});

test('shows the shared guide only for selected 07TT and 07TT-C variations', () => {
  const parent = { sku: 'TT-EASYCLEAN-AUTOMATIC-TAPER', is_variable: true };
  const variations = [{ sku: '07TT' }, { sku: '07TT-C' }, { sku: '03TT' }];
  assert.equal(getProductGuides(parent, variations, variations[0]).length, 1);
  assert.equal(getProductGuides(parent, variations, variations[1]).length, 1);
  assert.equal(getProductGuides(parent, variations, variations[2]).length, 0);
});

test('shows applicable model guidance before a variable model is selected', () => {
  const parent = { sku: 'TT-EASYCLEAN-AUTOMATIC-TAPER', is_variable: true };
  assert.equal(getProductGuides(parent, [{ sku: '07TT' }, { sku: '03TT' }]).length, 1);
  assert.equal(getProductGuides(parent, [{ sku: '03TT' }]).length, 0);
});
