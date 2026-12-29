const PRODUCT_GUIDES = Object.freeze([
  Object.freeze({
    id: 'tapetech-easyclean-operation-maintenance',
    title: 'TapeTech EasyClean Automatic Taper Operation and Maintenance Guide',
    models: Object.freeze(['07TT', '07TT-C']),
    url: 'https://tapetech.com/wp-content/uploads/2022/07/07TTC_OG.pdf',
  }),
]);

function normalizeSku(value) {
  return String(value || '').trim().toUpperCase();
}

/** Return only manufacturer guides whose exact model identifiers match the current product context. */
export function getProductGuides(product, variations = [], selectedVariation = null) {
  const selectedSku = normalizeSku(selectedVariation?.sku || (product?.is_variable ? '' : product?.sku));
  const candidateSkus = selectedSku
    ? new Set([selectedSku])
    : new Set((Array.isArray(variations) ? variations : []).map((variation) => normalizeSku(variation?.sku)).filter(Boolean));

  return PRODUCT_GUIDES
    .filter((guide) => guide.models.some((model) => candidateSkus.has(model)))
    .map((guide) => ({ ...guide, models: [...guide.models] }));
}

