import test from 'node:test';
import assert from 'node:assert/strict';
import { getProductPurchaseState } from '../src/utils/productPurchaseState.js';

test('purchase state reflects selection, loading, stock and explicit purchasability', () => {
  const base = { needsVariation: true, hasCompleteSelection: true, hasMatchingVariation: true, isPurchasable: true };
  assert.deepEqual(getProductPurchaseState(base), { label: 'Add to Cart', allowed: true });
  assert.deepEqual(getProductPurchaseState({ ...base, isPurchasable: false }), { label: 'Unavailable', allowed: false });
  assert.deepEqual(getProductPurchaseState({ ...base, isOutOfStock: true }), { label: 'Out of Stock', allowed: false });
  assert.deepEqual(getProductPurchaseState({ ...base, hasCompleteSelection: false }), { label: 'Select Options', allowed: false });
  assert.deepEqual(getProductPurchaseState({ ...base, hasMatchingVariation: false, variationsLoading: true }), { label: 'Checking options…', allowed: false });
  assert.deepEqual(getProductPurchaseState({ ...base, hasMatchingVariation: false }), { label: 'Unavailable', allowed: false });
  assert.deepEqual(getProductPurchaseState({ needsVariation: false, isPurchasable: false }), { label: 'Unavailable', allowed: false });
});
