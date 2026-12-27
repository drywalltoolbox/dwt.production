import test from 'node:test';
import assert from 'node:assert/strict';
import { trackViewItem, trackAddToCart, trackRemoveFromCart, trackBeginCheckout } from '../src/analytics/ecommerceEvents.js';

const item = { id: 1, sku: 'MP23', name: 'Mud Pump Seal', price: 3.87, quantity: 2, billing: { email: 'not-for-tracking' } };

test('events clear prior ecommerce, normalize quantities and emit only allowed data', () => {
  globalThis.window = { dataLayer: [] };
  try {
    assert.equal(trackViewItem(item), true);
    assert.equal(trackAddToCart(item), true);
    assert.equal(trackRemoveFromCart(item), true);
    assert.equal(trackBeginCheckout([item]), true);
    for (const [i, event] of ['view_item', 'add_to_cart', 'remove_from_cart', 'begin_checkout'].entries()) {
      assert.deepEqual(window.dataLayer[i*2], { ecommerce: null });
      const payload = window.dataLayer[i*2+1];
      assert.equal(payload.event, event);
      assert.equal(payload.ecommerce.currency, 'USD');
      assert.equal(payload.ecommerce.value, i ? 7.74 : 3.87);
      assert.equal(payload.ecommerce.items[0].item_id, 'MP23');
      assert.equal(JSON.stringify(payload).includes('not-for-tracking'), false);
    }
  } finally { delete globalThis.window; }
});

test('bad data and broken measurement are not commerce failures', () => {
  globalThis.window = { dataLayer: [] };
  try {
    assert.equal(trackAddToCart({...item, price: 'unknown'}), false);
    assert.equal(trackBeginCheckout([]), false);
    assert.equal(trackAddToCart({...item, quantity: 0}), false);
    assert.deepEqual(window.dataLayer, []);
    window.dataLayer = { push() { throw new Error('tag blocked'); } };
    assert.equal(trackAddToCart(item), false);
  } finally { delete globalThis.window; }
  assert.equal(trackAddToCart(item), false);
});
