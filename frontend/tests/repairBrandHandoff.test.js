import test from 'node:test';
import assert from 'node:assert/strict';
import { resolveOfficialRepairBrand, resolveOfficialRepairSelection } from '../src/data/repairCatalogMap.js';

test('repair brand handoff accepts only a known catalog brand', () => {
  assert.equal(resolveOfficialRepairBrand(' platinum drywall tools '), 'Platinum Drywall Tools');
  assert.equal(resolveOfficialRepairBrand('Platinum'), '');
  assert.equal(resolveOfficialRepairBrand(''), '');
  assert.equal(resolveOfficialRepairBrand('unknown brand'), '');
});

test('tool handoff uses an exact SKU from the matching brand catalog', () => {
  assert.deepEqual(resolveOfficialRepairSelection('Platinum Drywall Tools', 'PT-CP'), {
    toolBrand: 'Platinum Drywall Tools', toolCategory: 'Loading Pumps', toolModel: 'PT-CP',
  });
  assert.deepEqual(resolveOfficialRepairSelection('Platinum Drywall Tools', '76TT'), {
    toolBrand: 'Platinum Drywall Tools', toolCategory: '', toolModel: '',
  });
  assert.deepEqual(resolveOfficialRepairSelection('unknown brand', 'PT-CP'), {
    toolBrand: '', toolCategory: '', toolModel: '',
  });
});
