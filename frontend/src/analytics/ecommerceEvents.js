/** Observation only: the canonical WooCommerce cart/payment state owns commerce. */
const DEFAULT_CURRENCY = 'USD'; // DTB storefront currently sells in USD.
const text = (value) => typeof value === 'string' || typeof value === 'number'
  ? String(value).trim().slice(0, 100) : '';

function normalizeItem(item) {
  if (!item || typeof item !== 'object') return null;
  const id = text(item.sku || item.part_number || item.id);
  const name = text(item.name);
  const price = item.price == null || item.price === '' ? NaN : Number(item.price);
  const quantity = Number(item.quantity ?? 1);
  if ((!id && !name) || !Number.isFinite(price) || price < 0 || !Number.isFinite(quantity) || quantity <= 0) return null;
  const result = { item_id: id, item_name: name, price, quantity };
  const brand = text(item.brand?.label || item.brandLabel || item.brand);
  const category = text(item.category?.name || item.category || item.display_category);
  const variant = text(item.variation_name || (Array.isArray(item.variation_attribute_values)
    ? item.variation_attribute_values.map((a) => text(a.option)).filter(Boolean).join(' / ') : ''));
  if (brand) result.item_brand = brand;
  if (category) result.item_category = category;
  if (variant) result.item_variant = variant;
  return result;
}

function emitItems(event, items, extra = {}) {
  try {
    if (typeof window === 'undefined') return false;
    const normalized = items.map(normalizeItem);
    if (!normalized.length || normalized.some((item) => !item)) return false;
    const ecommerce = {
      currency: DEFAULT_CURRENCY,
      value: Math.round(normalized.reduce((sum, item) => sum + item.price * item.quantity, 0) * 100) / 100,
      items: normalized,
      ...extra,
    };
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push({ ecommerce: null });
    window.dataLayer.push({ event, ecommerce });
    return true;
  } catch {
    // Measurement must never fail or roll back a successful cart mutation.
    return false;
  }
}

export const trackViewItem = (item) => emitItems('view_item', [{ ...item, quantity: 1 }]);
export const trackSelectItem = (item, context = {}) => emitItems('select_item', [item], { item_list_name: text(context.listName) });
export const trackSelectVariant = (product, variation) => emitItems('select_variant', [{ ...product, ...variation }]);
export const trackAddToCart = (item) => emitItems('add_to_cart', [item]);
export const trackRemoveFromCart = (item) => emitItems('remove_from_cart', [item]);
export const trackBeginCheckout = (items = []) => emitItems('begin_checkout', items);
// Purchase is deliberately not emitted by the SPA. Native Woo order receipt owns it.
