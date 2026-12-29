import test from 'node:test';
import assert from 'node:assert/strict';
import { getProductGuides, getProductSchematics } from '../src/data/productGuides.js';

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

test('shows exact manufacturer schematic PDFs for selected 07TT-C and 03TT variations', () => {
  const parent = { sku: 'TT-EASYCLEAN-AUTOMATIC-TAPER', is_variable: true };
  const variations = [{ sku: '07TT-C' }, { sku: '03TT' }];
  assert.deepEqual(getProductSchematics(parent, variations, variations[0]).map(({ model, url }) => ({ model, url })), [
    { model: '07TT-C', url: 'https://tapetech.com/wp-content/uploads/2022/07/07TTC_SCH_v2.pdf' },
  ]);
  assert.deepEqual(getProductSchematics(parent, variations, variations[1]).map(({ model, url }) => ({ model, url })), [
    { model: '03TT', url: 'https://tapetech.com/wp-content/uploads/2022/06/03TT_SCH.pdf' },
  ]);
});

test('shows the exact 07TT page and callout reference on Keeper Wireform 052409', () => {
  const part = { sku: '052409', is_variable: false };
  assert.deepEqual(getProductSchematics(part).map(({ title, model, url }) => ({ title, model, url })), [
    {
      title: 'TapeTech 07TT assembly schematic — page 4, callout 052409',
      model: '052409',
      url: 'https://tapetech.com/wp-content/uploads/2022/06/07TT_SCH_v11.pdf',
    },
  ]);
});

test('shows only schematics for known variants before selection', () => {
  const parent = { sku: 'TT-EASYCLEAN-AUTOMATIC-TAPER', is_variable: true };
  assert.deepEqual(getProductSchematics(parent, [{ sku: '07TT-C' }, { sku: '03TT' }, { sku: 'OTHER' }]).map(({ model }) => model), [
    '07TT-C', '03TT',
  ]);
  assert.deepEqual(getProductSchematics(parent, [{ sku: 'OTHER' }]), []);
});
