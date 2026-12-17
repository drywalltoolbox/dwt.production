import {
  findMatchingVariation,
  getVariationSelectionMap,
  normalizeAttributeKey,
} from './variationSelection.js';

/**
 * frontend/src/utils/variationUrl.js
 *
 * URL helpers for stable, SKU-derived product variation routes.
 *
 * Contract:
 *   /products/:slug                  — product family
 *   /products/:slug/:variationSlug   — published child variation
 *
 * These helpers are pure functions with no React import so they can be used
 * in hooks, pages, and tests without any React context.
 */

/**
 * Read the current ?variant= value from a URLSearchParams or URL string.
 *
 * @param {URLSearchParams|string|null} search  URLSearchParams instance, a
 *   raw query string such as "?variant=123", or null.
 * @returns {number|null}  Parsed variation ID, or null when absent/invalid.
 */
export function getVariantParam(search) {
  let params;
  if (!search) return null;
  if (typeof search === 'string') {
    params = new URLSearchParams(search);
  } else {
    params = search;
  }
  const raw = params.get('variant');
  if (!raw) return null;
  const id = parseInt(raw, 10);
  return Number.isFinite(id) && id > 0 ? id : null;
}

/** Return a stable public route key only when the variation has a SKU. */
export function getVariationRouteSlug(variation, variations = null) {
  const sku = String(variation?.sku || '').trim();
  const slug = sku.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  if (!slug) return '';
  if (Array.isArray(variations) && variations.filter((candidate) => (
    String(candidate?.sku || '').trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') === slug
  )).length !== 1) return '';
  return slug;
}

/** Resolve a clean SKU slug to exactly one catalog variation. */
export function resolveVariationSlug(variationSlug, variations) {
  const wanted = String(variationSlug || '').trim().toLowerCase();
  if (!wanted || !Array.isArray(variations)) return null;
  const matches = variations.filter((variation) => getVariationRouteSlug(variation, variations) === wanted);
  return matches.length === 1 ? matches[0] : null;
}

/**
 * Read legacy WooCommerce variation attributes such as `attribute_pa_model`
 * from a query string. These are retained by the `/product/` permanent
 * redirect and must resolve to a real child variation before selecting one.
 *
 * @param {URLSearchParams|string|null} search
 * @returns {Object<string,string>}
 */
export function getLegacyVariationAttributes(search) {
  const params = search instanceof URLSearchParams
    ? search
    : (typeof search === 'string' ? new URLSearchParams(search) : null);
  if (!params) return {};

  return Object.fromEntries(
    [...params.entries()].filter(([key, value]) => (
      /^attribute_(?:pa_)?/i.test(key) && String(value || '').trim() !== ''
    ))
  );
}

/**
 * Build a URLSearchParams with ?variant=<id> set (or removed when id is null).
 *
 * Preserves unrelated query params and removes legacy attribute selectors once
 * they have been replaced by the stable variation ID.
 *
 * @param {URLSearchParams|string|null} currentSearch  Existing query string.
 * @param {number|null} variationId  New variation ID, or null to clear.
 * @returns {string}  New query string (e.g. "?variant=12345") — empty string
 *   when all params were cleared.
 */
export function buildVariantSearch(currentSearch, variationId) {
  const params = new URLSearchParams(
    typeof currentSearch === 'string' ? currentSearch : (currentSearch?.toString() ?? '')
  );

  [...params.keys()].forEach((key) => {
    if (key === 'variant' || /^attribute_(?:pa_)?/i.test(key)) params.delete(key);
  });

  if (variationId != null && Number.isFinite(variationId) && variationId > 0) {
    params.set('variant', String(variationId));
  }

  const qs = params.toString();
  return qs ? `?${qs}` : '';
}

/**
 * Resolve an explicitly requested variation on initial load.
 *
 * Resolution order (matches the system contract):
 *   1. ?variant=<id> query param — if it belongs to this parent
 *   2. A complete legacy attribute query — only when it uniquely resolves to
 *      a variation from this parent
 *   3. null — parent context remains active until the shopper chooses
 *
 * @param {number|null}  variantParam   Parsed ?variant= value.
 * @param {Array}        variations     All child variations.
 * @param {Object<string,string>} legacyAttributes Legacy WooCommerce query attributes.
 * @returns {Object|null}              The resolved variation object, or null.
 */
export function resolveInitialVariation(variantParam, variations, legacyAttributes = {}) {
  if (!Array.isArray(variations) || variations.length === 0) return null;

  if (variantParam != null) {
    return variations.find((v) => Number(v.id) === Number(variantParam)) || null;
  }

  const legacyEntries = Object.entries(legacyAttributes || {}).filter(([, value]) => (
    String(value || '').trim() !== ''
  ));
  if (legacyEntries.length === 0) return null;

  const expectedKeys = new Set(variations
    .flatMap((variation) => Object.keys(getVariationSelectionMap(variation)))
    .map(normalizeAttributeKey)
    .filter(Boolean));
  const suppliedKeys = new Set(legacyEntries
    .map(([key]) => normalizeAttributeKey(key))
    .filter(Boolean));
  if (expectedKeys.size === 0 || [...expectedKeys].some((key) => !suppliedKeys.has(key))) return null;

  return findMatchingVariation(variations, Object.fromEntries(legacyEntries));
}
