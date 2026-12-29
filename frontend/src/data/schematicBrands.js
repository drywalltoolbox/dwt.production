export const SCHEMATIC_BRANDS = [
  { id: 'asgard', name: 'Asgard', slug: 'asgard', aliases: ['asgard-tools'] },
  // The public brand ID is `tape-tech`, while the immutable schematic record
  // IDs retain the established `tapetech-` prefix.
  { id: 'tape-tech', name: 'TapeTech', slug: 'tape-tech', aliases: ['tapetech'], schematicIdPrefix: 'tapetech' },
  { id: 'columbia', name: 'Columbia Tools', slug: 'columbia', aliases: ['columbia-taping-tools', 'columbia-tools'] },
  { id: 'sur-pro', name: 'SurPro', slug: 'sur-pro', aliases: ['surpro'] },
  { id: 'platinum', name: 'Platinum Drywall Tools', slug: 'platinum', aliases: ['platinum-drywall-tools'] },
  { id: 'dura-stilts', name: 'Dura-Stilts', slug: 'dura-stilts', aliases: ['durastilts'] },
  { id: 'level5', name: 'Level5', slug: 'level5', aliases: ['level-5'] },
];

export const SCHEMATIC_BRAND_TO_SLUG = Object.fromEntries(
  SCHEMATIC_BRANDS.map(({ name, slug }) => [name, slug])
);

export const SCHEMATIC_SLUG_TO_BRAND = Object.fromEntries(
  SCHEMATIC_BRANDS.flatMap(({ id, name, aliases }) => [id, ...aliases].map((value) => [value, name]))
);

const PARTS_BRAND_SLUGS = {
  'tape-tech': 'tapetech-parts',
  columbia: 'columbia-tools-parts',
  'sur-pro': 'surpro-parts',
  platinum: 'platinum-drywall-tools-parts',
  'dura-stilts': 'dura-stilts-parts',
  level5: 'level5-parts',
  asgard: 'asgard-parts',
};

const HIDDEN_PARTS_BRAND_IDS = new Set(['asgard']);

export function isPartsBrandHidden(value = '') {
  const normalized = String(value || '').trim().toLowerCase();
  const routeSlug = normalized.replace(/-(?:parts|tools)$/, '');
  return HIDDEN_PARTS_BRAND_IDS.has(canonicalizeSchematicBrandId(normalized))
    || HIDDEN_PARTS_BRAND_IDS.has(canonicalizeSchematicBrandId(routeSlug));
}

const PARTS_BRAND_ID_BY_SLUG = new Map(
  Object.entries(PARTS_BRAND_SLUGS).map(([id, slug]) => [slug, id]),
);

export function getPartsBrandSlug(brandId = '') {
  const id = canonicalizeSchematicBrandId(brandId);
  return PARTS_BRAND_SLUGS[id] || '';
}

export function getPartsBrandIdFromSlug(value = '') {
  return PARTS_BRAND_ID_BY_SLUG.get(String(value).trim().toLowerCase()) || '';
}

function schematicPageSlug(page = {}) {
  const routeSlug = String(page.route_slug || '').trim().toLowerCase();
  if (routeSlug) return routeSlug;
  const label = String(page.label || '').trim().toLowerCase()
    .normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  return label && !/^page-?\d*$/.test(label) ? label : `page-${Math.max(1, Number(page.page_number) || 1)}`;
}

function pageSku(page = {}) {
  const label = String(page.label || '');
  const match = label.match(/\(([A-Z0-9][A-Z0-9.-]{1,24})\)\s*$/i);
  return match ? match[1].trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') : '';
}

function schematicVariantSlug(value = '') {
  return String(value || '').trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
}

/** Canonical brand → category → tool or exact-sheet URL. */
export function buildToolPartsPath(schematicId = '', brandId = '', pageNumber = 1, pages = [], categoryId = '', variant = '') {
  const id = String(schematicId).trim().toLowerCase();
  const candidates = [...SCHEMATIC_BRANDS].sort(
    (a, b) => getSchematicIdPrefix(b.id).length - getSchematicIdPrefix(a.id).length,
  );
  const canonicalBrandId = brandId
    ? canonicalizeSchematicBrandId(brandId)
    : candidates.find(({ id: candidate }) => getSchematicToolSlug(id, candidate) !== null)?.id || '';
  const prefix = getSchematicIdPrefix(canonicalBrandId);
  const brandSlug = getPartsBrandSlug(canonicalBrandId);
  if (!brandSlug || !id.startsWith(`${prefix}-`)) return '';

  const toolSlug = id.slice(prefix.length + 1);
  const categorySlug = String(categoryId || '').trim().toLowerCase()
    .normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  if (!categorySlug) return '';
  const publicPages = Array.isArray(pages) ? pages.filter((page) => page && Number(page.page_number) > 0) : [];
  // TapeTech 07TT is a single tool with two independently named sheets. Keep
  // its established public sheet paths aligned with the PHP route renderer.
  if (id === 'tapetech-07tt') {
    if (![1, 2].includes(Number(pageNumber))) return '';
    const sheetSlug = Number(pageNumber) === 1
      ? 'tapetech-taper-body-parts'
      : 'tapetech-taper-header-parts';
    return `/parts/${brandSlug}/${encodeURIComponent(categorySlug)}/${sheetSlug}`;
  }
  if (publicPages.length > 1) {
    const page = publicPages.find((candidate) => Number(candidate.page_number) === Number(pageNumber));
    if (!page) return '';
    const sku = pageSku(page) || schematicVariantSlug(variant);
    if (sku) return `/parts/${brandSlug}/${encodeURIComponent(categorySlug)}/${encodeURIComponent(sku)}`;

    // A page label such as "Page 1" has no identity by itself. Include the
    // schematic slug so different diagrams in the same brand/category cannot
    // collide, and so PHP can resolve the direct request without guessing.
    const pageSlug = schematicPageSlug(page);
    return `/parts/${brandSlug}/${encodeURIComponent(categorySlug)}/${encodeURIComponent(`${toolSlug}-parts`)}/${encodeURIComponent(pageSlug)}`;
  }
  const sheetSlug = `${toolSlug}-parts`;
  return `/parts/${brandSlug}/${encodeURIComponent(categorySlug)}/${encodeURIComponent(sheetSlug)}`;
}

export function buildToolPartsVariantPath(schematicId = '', brandId = '', pageNumber = 1, pages = [], variant = '', categoryId = '') {
  const base = buildToolPartsPath(schematicId, brandId, pageNumber, pages, categoryId, variant);
  if (!base || (Array.isArray(pages) && pages.filter((page) => Number(page?.page_number) > 0).length > 1)) return base;
  const variantSlug = String(variant || '').trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  return variantSlug ? `${base}/${encodeURIComponent(variantSlug)}` : base;
}

/** Resolve a canonical tool-parts route to immutable schematic identity. */
export function parseToolPartsPath(pathname = '', catalogItems = []) {
  const categoryVariantMatch = String(pathname).match(/^\/parts\/([^/]+)\/(?:categories\/)?([^/]+)\/([^/]+)\/variant\/([^/]+)\/?$/);
  if (categoryVariantMatch) {
    const brandId = getPartsBrandIdFromSlug(categoryVariantMatch[1]);
    if (!brandId) return null;
    const [, , , toolPartsSlug, variantSlug] = categoryVariantMatch;
    if (!toolPartsSlug.endsWith('-parts')) return null;
    const schematicId = `${getSchematicIdPrefix(brandId)}-${toolPartsSlug.slice(0, -6)}`;
    if (catalogItems.length === 0) {
      return { brandId, schematicId, page: 1, variant: decodeURIComponent(variantSlug) };
    }
    // Tool identity comes from the exact brand-prefixed `*-parts` slug. Older
    // public links can carry a stale category segment, so do not let that
    // secondary route label hide an otherwise exact schematic record.
    const item = catalogItems.find((candidate) => String(candidate?.id).toLowerCase() === schematicId);
    return item ? { brandId, schematicId, page: 1, variant: decodeURIComponent(variantSlug) } : null;
  }
  const categoryPageMatch = String(pathname).match(/^\/parts\/([^/]+)\/(?:categories\/)?([^/]+)\/([^/]+-parts)\/([^/]+)\/?$/);
  if (categoryPageMatch) {
    const brandId = getPartsBrandIdFromSlug(categoryPageMatch[1]);
    if (!brandId) return null;
    const [, , , toolPartsSlug, pageSlug] = categoryPageMatch;
    const schematicId = `${getSchematicIdPrefix(brandId)}-${toolPartsSlug.slice(0, -6)}`;
    // Resolve by the exact tool identity first; category slugs in established
    // links may predate the catalog's current category assignment.
    const item = catalogItems.find((candidate) => String(candidate?.id).toLowerCase() === schematicId);
    if (!item && catalogItems.length === 0) {
      const normalizedSlug = decodeURIComponent(pageSlug).toLowerCase();
      const pageMatch = normalizedSlug.match(/^page-?(\d+)$/);
      return { brandId, schematicId, page: pageMatch ? Number(pageMatch[1]) : 1, variant: null };
    }
    if (!item) return null;
    const normalizedSlug = decodeURIComponent(pageSlug).toLowerCase();
    // A one-sheet schematic may use a final path segment for its selected
    const pages = Array.isArray(item.pages) ? item.pages.filter((candidate) => Number(candidate?.page_number) > 0) : [];
    const options = Array.isArray(item.variant_options) ? item.variant_options : [];
    const matches = options.filter((option) => [option?.sku, option?.key].some((value) => (
      String(value || '').trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') === normalizedSlug
    )));
    if (matches.length === 1) {
      return { brandId, schematicId, page: pages[0] ? Number(pages[0].page_number) : 1, variant: normalizedSlug };
    }
    if (matches.length > 1) return null;

    // If the same segment is also a SKU, the exact catalog variant takes
    // precedence; otherwise resolve the semantic page slug.
    const page = pages.find((candidate) => schematicPageSlug(candidate) === normalizedSlug);
    return page ? { brandId, schematicId, page: Number(page.page_number), variant: null } : null;
  }
  const categoryMatch = String(pathname).match(/^\/parts\/([^/]+)\/(?:categories\/)?([^/]+)\/([^/]+)\/?$/);
  if (categoryMatch) {
    const brandId = getPartsBrandIdFromSlug(categoryMatch[1]);
    if (!brandId) return null;
    const [, , categorySlug, targetSlug] = categoryMatch;
    const normalizedTarget = decodeURIComponent(targetSlug).toLowerCase();
    if (catalogItems.length === 0 && normalizedTarget.endsWith('-parts')) {
      if (brandId === 'tape-tech' && normalizedTarget === 'tapetech-taper-body-parts') {
        return { brandId, schematicId: 'tapetech-07tt', page: 1, variant: null };
      }
      if (brandId === 'tape-tech' && normalizedTarget === 'tapetech-taper-header-parts') {
        return { brandId, schematicId: 'tapetech-07tt', page: 2, variant: null };
      }
      return {
        brandId,
        schematicId: `${getSchematicIdPrefix(brandId)}-${normalizedTarget.slice(0, -6)}`,
        page: 1,
        variant: null,
      };
    }
    const items = catalogItems.filter((item) => String(item?.brand?.id || '').toLowerCase() === brandId
      && String(item?.category?.id || '').toLowerCase() === decodeURIComponent(categorySlug).toLowerCase());
    const skuPageMatches = [];
    for (const item of items) {
      const id = String(item?.id || '').toLowerCase();
      const pages = Array.isArray(item?.pages) ? item.pages : [];
      const skuPage = pages.find((candidate) => pageSku(candidate) === normalizedTarget);
      if (skuPage) skuPageMatches.push({ brandId, schematicId: id, page: Number(skuPage.page_number), variant: normalizedTarget });
    }
    if (skuPageMatches.length === 1) return skuPageMatches[0];
    if (skuPageMatches.length > 1) return null;

    for (const item of items) {
      const id = String(item?.id || '').toLowerCase();
      if (id === 'tapetech-07tt') {
        const pageNumber = normalizedTarget === 'tapetech-taper-header-parts' ? 2
          : normalizedTarget === 'tapetech-taper-body-parts' ? 1 : 0;
        if (pageNumber) return { brandId, schematicId: id, page: pageNumber, variant: null };
      }
      const toolSlug = getSchematicToolSlug(id, brandId);
      if (normalizedTarget === `${toolSlug}-parts`) return { brandId, schematicId: id, page: 1, variant: null };
    }

    // Accept old compact semantic sheet paths only when they resolve to one
    // exact page. Generic page-N slugs are deliberately excluded because
    // they are shared by unrelated schematics.
    if (!/^page-?\d*$/i.test(normalizedTarget)) {
      const pageMatches = items.flatMap((item) => {
        const page = (Array.isArray(item?.pages) ? item.pages : []).find(
          (candidate) => schematicPageSlug(candidate) === normalizedTarget,
        );
        return page ? [{
          brandId,
          schematicId: String(item.id),
          page: Number(page.page_number),
          variant: null,
        }] : [];
      });
      if (pageMatches.length === 1) return pageMatches[0];
    }
    return null;
  }
  const match = String(pathname).match(/^\/parts\/([^/]+)\/([^/]+)(?:\/(?!variant\/)([^/]+))?(?:\/variant\/([^/]+))?\/?$/);
  if (!match) return null;
  const brandId = getPartsBrandIdFromSlug(match[1]);
  if (!brandId) return null;
  const toolSlug = decodeURIComponent(match[2]).toLowerCase();
  if (brandId === 'tape-tech' && toolSlug === 'tapetech-taper-body-parts') {
    return { brandId, schematicId: 'tapetech-07tt', page: 1, variant: match[4] ? decodeURIComponent(match[4]) : null };
  }
  if (brandId === 'tape-tech' && toolSlug === 'tapetech-taper-header-parts') {
    return { brandId, schematicId: 'tapetech-07tt', page: 2, variant: match[4] ? decodeURIComponent(match[4]) : null };
  }
  if (!toolSlug.endsWith('-parts')) return null;
  const prefix = getSchematicIdPrefix(brandId);
  const id = `${prefix}-${toolSlug.slice(0, -6)}`;
  if (match[3]) {
    const item = catalogItems.find((candidate) => String(candidate?.id) === id);
    const pages = Array.isArray(item?.pages) ? item.pages : [];
    const page = pages.find((candidate) => {
      const base = schematicPageSlug(candidate);
      return match[3] === base || match[3] === `${base}-page-${Number(candidate.page_number)}`;
    });
    return page ? { brandId, schematicId: id, page: Number(page.page_number), variant: match[4] ? decodeURIComponent(match[4]) : null } : null;
  }
  return { brandId, schematicId: id, page: 1, variant: match[4] ? decodeURIComponent(match[4]) : null };
}

const SCHEMATIC_BRAND_ID_BY_ALIAS = new Map(
  SCHEMATIC_BRANDS.flatMap(({ id, aliases }) => [id, ...aliases].map((value) => [value, id]))
);

/** Resolve public/legacy route aliases to the canonical schematic API brand ID. */
export function canonicalizeSchematicBrandId(value = '') {
  const key = String(value).trim().toLowerCase();
  return SCHEMATIC_BRAND_ID_BY_ALIAS.get(key) || key;
}

/** Return the immutable schematic ID prefix for a public brand route. */
export function getSchematicIdPrefix(brandId = '') {
  const canonicalBrandId = canonicalizeSchematicBrandId(brandId);
  const brand = SCHEMATIC_BRANDS.find(({ id }) => id === canonicalBrandId);
  return brand?.schematicIdPrefix || canonicalBrandId;
}

/** Extract the route tool slug from a canonical schematic ID for its brand. */
export function getSchematicToolSlug(schematicId = '', brandId = '') {
  const id = String(schematicId).trim().toLowerCase();
  const prefix = getSchematicIdPrefix(brandId);
  if (!prefix || !id.startsWith(`${prefix}-`)) return null;
  return id.slice(prefix.length + 1) || null;
}

/** Resolve both canonical tool slugs and legacy full-ID route segments. */
export function getSchematicIdFromRoute(brandId = '', toolSlug = '') {
  const prefix = getSchematicIdPrefix(brandId);
  const tool = String(toolSlug).trim().toLowerCase();
  if (!prefix || !tool) return null;
  return tool.startsWith(`${prefix}-`) ? tool : `${prefix}-${tool}`;
}

/** Build the canonical shareable path, retaining only validated route identity. */
export function buildSchematicDetailPath(schematicId = '', explicitBrandId = '', variantSku = '') {
  const id = String(schematicId).trim().toLowerCase();
  const candidates = [...SCHEMATIC_BRANDS].sort(
    (a, b) => getSchematicIdPrefix(b.id).length - getSchematicIdPrefix(a.id).length,
  );
  const brandId = explicitBrandId
    ? canonicalizeSchematicBrandId(explicitBrandId)
    : candidates.find(({ id: candidate }) => getSchematicToolSlug(id, candidate) !== null)?.id;
  const toolSlug = brandId ? getSchematicToolSlug(id, brandId) : null;
  if (!toolSlug) return null;

  const variant = String(variantSku).trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  return `/parts/schematics/${encodeURIComponent(brandId)}/${encodeURIComponent(toolSlug)}${variant ? `/${encodeURIComponent(variant)}` : ''}`;
}

/** Resolve a customer-facing brand label to its canonical schematic API ID. */
export function getSchematicBrandIdByName(name = '') {
  const normalizedName = String(name).trim().toLowerCase();
  const canonicalName = normalizedName === 'columbia taping tools' ? 'columbia tools' : normalizedName;
  return SCHEMATIC_BRANDS.find(({ name: candidate }) => candidate.toLowerCase() === canonicalName)?.id || '';
}
