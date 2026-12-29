const PRODUCT_GUIDES = Object.freeze([
  Object.freeze({
    id: 'tapetech-easyclean-operation-maintenance',
    title: 'TapeTech EasyClean Automatic Taper Operation and Maintenance Guide',
    models: Object.freeze(['07TT', '07TT-C']),
    url: 'https://tapetech.com/wp-content/uploads/2022/07/07TTC_OG.pdf',
  }),
]);

const PRODUCT_SCHEMATICS = Object.freeze([
  Object.freeze({
    id: 'tapetech-052409-schematic-reference',
    title: 'TapeTech 07TT assembly schematic — page 4, callout 052409',
    model: '052409',
    url: 'https://tapetech.com/wp-content/uploads/2022/06/07TT_SCH_v11.pdf',
  }),
  Object.freeze({
    id: 'tapetech-07tt-c-schematic',
    title: 'TapeTech 07TT-C Carbon Fiber Auto Taper Schematic',
    model: '07TT-C',
    url: 'https://tapetech.com/wp-content/uploads/2022/07/07TTC_SCH_v2.pdf',
  }),
  Object.freeze({
    id: 'tapetech-03tt-schematic',
    title: 'TapeTech 03TT Mini-Taper Schematic',
    model: '03TT',
    url: 'https://tapetech.com/wp-content/uploads/2022/06/03TT_SCH.pdf',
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

/** Return manufacturer schematics that exactly match the selected or available model SKUs. */
export function getProductSchematics(product, variations = [], selectedVariation = null) {
  const selectedSku = normalizeSku(selectedVariation?.sku || (product?.is_variable ? '' : product?.sku));
  const candidateSkus = selectedSku
    ? new Set([selectedSku])
    : new Set((Array.isArray(variations) ? variations : []).map((variation) => normalizeSku(variation?.sku)).filter(Boolean));

  return PRODUCT_SCHEMATICS
    .filter((schematic) => candidateSkus.has(schematic.model))
    .map((schematic) => ({ ...schematic }));
}

