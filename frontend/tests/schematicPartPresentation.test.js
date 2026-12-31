import test from 'node:test';
import assert from 'node:assert/strict';
import { schematicPartLookupSku, schematicPartReference, schematicPartStatus } from '../src/utils/schematicPartPresentation.js';

test('unresolved drawing numbers never become product lookup identities', () => {
  const part = { resolution_state: 'unresolved', part_ref: '17', sku: '17', mpn: '17', orderable: false };
  assert.equal(schematicPartLookupSku(part, false), null);
  assert.deepEqual(schematicPartReference(part), { label: 'Diagram callout', value: '17' });
  assert.equal(schematicPartStatus(part), 'Part match not verified');
});

test('only resolved relationships may use the legacy exact SKU lookup', () => {
  const part = { resolution_state: 'resolved', sku: 'CP-11', orderable: false };
  assert.equal(schematicPartLookupSku(part, false), 'CP-11');
  assert.equal(schematicPartLookupSku(part, true), null);
  assert.equal(schematicPartLookupSku({ ...part, resolution_state: 'not_sold' }, false), null);
  assert.equal(schematicPartStatus(part), 'Not currently available online');
  assert.equal(schematicPartStatus({ resolution_state: 'not_sold' }), 'Not sold online');
});
