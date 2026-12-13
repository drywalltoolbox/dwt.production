/**
 * frontend/src/hooks/useSchematicCatalog.js
 *
 * Fetches the authoritative schematics collection endpoint and derives the
 * brand / category / tool navigation structure the catalog UI needs.
 *
 * Owns: catalog fetch, loading/error/empty state, brand+category derivation.
 * Does NOT own: URL state (see useSchematicRouteState) or per-schematic detail.
 */

import { useEffect, useMemo, useRef, useState } from 'react';
import { fetchSchematicsCollection, SchematicApiError } from '../api/schematicsApi.js';
import { PRODUCT_SCHEMATIC_LINKS } from '../data/productSchematicLinks.generated.js';
import { humanizeLabel, humanizeSchematicCategoryLabel } from '../utils/string.js';
import { canonicalBrandLabel } from '../utils/catalogUrlState.js';
import { canonicalizeSchematicBrandId } from '../data/schematicBrands.js';

// Temporary storefront suppression while Asgard schematic data is incomplete.
const HIDDEN_SCHEMATIC_BRAND_IDS = new Set(['asgard']);

// User-supplied product photos are the canonical selector previews for these
// two handle families; keep this presentation override in the storefront.
const TOOL_PREVIEW_OVERRIDES = new Map([
  ['tapetech-80xxtt', {
    url: 'https://drywalltoolbox.com/wp/wp-content/uploads/2026/12/tapetech-80xxtt-feature-v2.webp',
    source: 'selector_override',
  }],
  ['tapetech-81xxtt', {
    url: 'https://drywalltoolbox.com/wp/wp-content/uploads/2026/12/tapetech-81xxtt-feature-v2.webp',
    source: 'selector_override',
  }],
]);

const CATEGORY_PREVIEW_OVERRIDES = new Map([
  [
    'columbia::compound-tubes',
    {
      url: 'https://drywalltoolbox.com/wp/wp-content/uploads/2026/media/columbia_tools_cmt24_01.webp',
      source: 'category_override',
    },
  ],
  [
    'columbia::pumps',
    {
      url: 'https://drywalltoolbox.com/wp/wp-content/uploads/2026/media/columbia_tools_hmp_01.webp',
      source: 'category_override',
    },
  ],
  [
    'tape-tech::pumps',
    {
      url: 'https://drywalltoolbox.com/wp/wp-content/uploads/2026/media/tapetech_76tt_01.webp?v=v79',
      source: 'category_override',
    },
  ],
  [
    'tape-tech::corner-tools',
    {
      url: 'https://drywalltoolbox.com/wp/wp-content/uploads/2026/media/tapetech_15tte_01.webp',
      source: 'category_override',
    },
  ],
]);

/**
 * @typedef {'loading'|'success'|'empty'|'error'} SchematicCatalogStatus
 */

/** Model numbers match case-insensitively, ignoring spaces and hyphens ("2 AH" = "2AH"). */
function normalizeModelSku(value) {
  return String(value || '').trim().toUpperCase().replace(/[\s-]+/g, '');
}

export function useSchematicCatalog() {
  const [status, setStatus] = useState('loading');
  const [items, setItems] = useState([]);
  const [error, setError] = useState(null);
  const [catalogVersion, setCatalogVersion] = useState(null);
  const abortRef = useRef(null);

  useEffect(() => {
    const controller = new AbortController();
    abortRef.current = controller;

    fetchSchematicsCollection({ signal: controller.signal })
      .then((body) => {
        if (controller.signal.aborted) return;
        const normalizedItems = Array.isArray(body.items)
          ? body.items
            .filter((item) => !HIDDEN_SCHEMATIC_BRAND_IDS.has(
              canonicalizeSchematicBrandId(item?.brand?.id || ''),
            ))
            .map((item) => ({
              ...item,
              preview: TOOL_PREVIEW_OVERRIDES.get(item?.id) || item.preview,
              title: humanizeLabel(item?.title, item?.id),
              brand: item?.brand
                ? { ...item.brand, name: canonicalBrandLabel(humanizeLabel(item.brand.name, item.brand.id)) }
                : item?.brand,
              category: item?.category
                ? {
                    ...item.category,
                    name: humanizeSchematicCategoryLabel(item.category.name, item.category.id),
                  }
                : item?.category,
            }))
          : [];
        setItems(normalizedItems);
        setCatalogVersion(body.catalog_version ?? null);
        setStatus(normalizedItems.length > 0 ? 'success' : 'empty');
        setError(null);
      })
      .catch((err) => {
        if (err?.name === 'AbortError') return;
        const message =
          err instanceof SchematicApiError
            ? err.message
            : 'The schematics catalog could not be loaded.';
        setError(message);
        setStatus('error');
      });

    return () => controller.abort();
  }, []);

  const brands = useMemo(() => {
    const map = new Map();
    items.forEach((item) => {
      const brand = item.brand;
      if (!brand?.id) return;
      if (!map.has(brand.id)) map.set(brand.id, { id: brand.id, name: canonicalBrandLabel(humanizeLabel(brand.name, brand.id)), count: 0 });
      map.get(brand.id).count += 1;
    });
    return Array.from(map.values()).sort((a, b) => a.name.localeCompare(b.name));
  }, [items]);

  const categoriesByBrand = useMemo(() => {
    const map = new Map();
    items.forEach((item) => {
      const brandId = item.brand?.id;
      const category = item.category;
      if (!brandId || !category?.id) return;
      if (!map.has(brandId)) map.set(brandId, new Map());
      const catMap = map.get(brandId);
      if (!catMap.has(category.id)) {
        catMap.set(category.id, {
          id: category.id,
          name: humanizeSchematicCategoryLabel(category.name, category.id),
          count: 0,
          preview: CATEGORY_PREVIEW_OVERRIDES.get(`${brandId}::${category.id}`) || null,
        });
      }
      const entry = catMap.get(category.id);
      entry.count += 1;
      // Representative preview image for the category tile — first item in
      // the group that actually has a usable preview URL. Purely a UI
      // derivation over already-fetched items; no extra fetch.
      if (!entry.preview && item.preview?.url) {
        entry.preview = item.preview;
      }
    });
    const result = new Map();
    map.forEach((catMap, brandId) => {
      result.set(brandId, Array.from(catMap.values()).sort((a, b) => a.name.localeCompare(b.name)));
    });
    return result;
  }, [items]);

  const toolsByBrandCategory = useMemo(() => {
    const map = new Map();
    items.forEach((item) => {
      const brandId = item.brand?.id;
      const categoryId = item.category?.id;
      if (!brandId || !categoryId) return;
      const key = `${brandId}::${categoryId}`;
      if (!map.has(key)) map.set(key, []);
      map.get(key).push(item);
    });
    map.forEach((list) => list.sort((a, b) => (a.title || '').localeCompare(b.title || '')));
    return map;
  }, [items]);

  // Model SKUs (e.g. C1PTAPER, 2AH) resolve to schematics through the
  // generated product→schematic map — but only for schematics the API
  // actually publishes. The collection stays the authority on what exists,
  // so a SKU whose diagram is not published (e.g. 07TT) resolves to nothing.
  const modelSkusBySchematicId = useMemo(() => {
    const publishedIds = new Set(items.map((item) => String(item.id)));
    const map = new Map();
    Object.entries(PRODUCT_SCHEMATIC_LINKS).forEach(([sku, link]) => {
      const schematicId = String(link?.schematicId || '');
      if (!schematicId || !publishedIds.has(schematicId)) return;
      if (!map.has(schematicId)) map.set(schematicId, []);
      map.get(schematicId).push(String(sku));
    });
    return map;
  }, [items]);

  function getModelSkus(schematicId) {
    return modelSkusBySchematicId.get(String(schematicId)) || [];
  }

  function getCategoriesForBrand(brandId) {
    return categoriesByBrand.get(brandId) || [];
  }

  function getToolsForBrandCategory(brandId, categoryId) {
    return toolsByBrandCategory.get(`${brandId}::${categoryId}`) || [];
  }

  function findItem(schematicId) {
    return items.find((item) => String(item.id) === String(schematicId)) || null;
  }

  /** Simple client-side search across title/brand/category/variant/model SKU — collection is small. */
  function search(query) {
    const q = query.trim().toLowerCase();
    const qn = normalizeModelSku(query);
    if (!q) return [];
    return items.filter((item) => {
      const skus = getModelSkus(item.id);
      const haystack = `${item.title || ''} ${item.brand?.name || ''} ${item.category?.name || ''} ${item.variant_label || ''} ${skus.join(' ')}`.toLowerCase();
      if (haystack.includes(q)) return true;
      if (!qn) return false;
      return skus.some((sku) => normalizeModelSku(sku).includes(qn));
    });
  }

  /** Exact model-number match (e.g. C1PTAPER, 2AH) -> that tool's schematic, or null. */
  function findByModelSku(query) {
    const qn = normalizeModelSku(query);
    if (!qn) return null;
    return items.find((item) => getModelSkus(item.id).some((sku) => normalizeModelSku(sku) === qn)) || null;
  }

  return {
    status,
    items,
    error,
    catalogVersion,
    brands,
    getCategoriesForBrand,
    getToolsForBrandCategory,
    findItem,
    search,
    findByModelSku,
  };
}
