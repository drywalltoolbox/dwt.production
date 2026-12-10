/**
 * schematicMappings.js
 *
 * Cross-reference between schematic IDs (from Parts.jsx) and product names/SKUs
 * in the products catalog. This allows us to show only products that have
 * detailed schematics in the TrendingProducts component, and to link product
 * detail pages to the correct replacement-parts schematic diagram.
 */

import { PRODUCT_SCHEMATIC_LINKS } from './productSchematicLinks.generated.js';
import { getSchematicBrandIdByName } from './schematicBrands.js';
import { canonicalBrandLabel } from '../utils/catalogUrlState.js';

// Defined schematics from Parts.jsx organized by brand
export const SCHEMATIC_DEFINITIONS = {
  'Columbia Tools': [
    { id: 'columbia-matrix',                        title: 'Predator Matrix Handle',           mpn: 'CTT-MH',   category: 'Handles'               },
    { id: 'columbia-one',                           title: 'Columbia One Handle',              mpn: 'CTT-C1',   category: 'Handles'               },
    { id: 'columbia-long-extendable-handle',        title: 'Long Extendable Handle',           mpn: 'CTT-LEH',  category: 'Handles'               },
    { id: 'columbia-flat-box-handle',               title: 'Flat Box Handle',                  mpn: 'CTT-FBH',  category: 'Handles'               },
    { id: 'columbia-closet-monster-flat-box-handle',title: 'Closet Monster Handle',            mpn: 'CTT-CM',   category: 'Handles'               },
    { id: 'columbia-predator-taper',                title: 'Predator Automatic Taper',         mpn: 'CTT-PAT',  category: 'Automatic Tapers'      },
    { id: 'columbia-semi-automatic-taper',          title: 'Semi-Automatic Taper',             mpn: 'CTT-SAT',  category: 'Semi-Automatic Tapers' },
    { id: 'columbia-2-way-internal-corner',         title: '2-Way Internal Corner Applicator', mpn: 'CTT-ICA2', category: 'Applicators'           },
    { id: 'columbia-external-corner-applicator',    title: 'External Corner Applicator',       mpn: 'CTT-ECA',  category: 'Applicators'           },
    { id: 'columbia-standard-outside-corner-roller',title: 'Standard Outside Corner Roller',   mpn: 'CTT-OCR',  category: 'Corner Rollers'        },
    { id: 'columbia-inside-corner-roller',          title: 'Inside Corner Roller',             mpn: 'CTT-ICR',  category: 'Corner Rollers'        },
    { id: 'columbia-throttle-box',                  title: 'Throttle Corner Box',              mpn: 'CTT-TCB',  category: 'Corner Boxes'          },
    { id: 'columbia-automatic-flat-box',            title: 'Automatic Flat Box',               mpn: 'CTT-AFB',  category: 'Finishing Boxes'       },
    { id: 'columbia-flat-box',                      title: 'Standard Flat Box',                mpn: 'CTT-FB',   category: 'Finishing Boxes'       },
    { id: 'columbia-fat-boy-box',                   title: 'Fat Boy Flat Box',                 mpn: 'CTT-FBB',  category: 'Finishing Boxes'       },
    { id: 'columbia-angle-head',                    title: 'Angle Head Corner Finisher',       mpn: 'CTT-AH',   category: 'Angleheads'            },
    { id: 'columbia-gooseneck-adapter',             title: 'Gooseneck Adapter',                mpn: 'CTT-GNA',  category: 'Pumps'                 },
    { id: 'columbia-mud-pump',                      title: 'Mud Pump',                         mpn: 'CTT-MP',   category: 'Pumps'                 },
    { id: 'columbia-tall-boy-mud-pump',             title: 'Tall Boy Mud Pump',                mpn: 'CTT-TMP',  category: 'Pumps'                 },
    { id: 'columbia-nailspotter',                   title: 'Nailspotter',                      mpn: 'CTT-NS',   category: 'Nailspotters'          },
    { id: 'columbia-tomahawk-smoothing-blades',     title: 'Tomahawk Smoothing Blades',        mpn: 'CTT-TSB',  category: 'Smoothing Blades'      },
    { id: 'columbia-standard-corner-flusher',       title: 'Standard Corner Flusher',          mpn: 'CTT-SCF',  category: 'Corner Flushers'       },
    { id: 'columbia-direct-corner-flusher',         title: 'Direct Corner Flusher',            mpn: 'CTT-DCF',  category: 'Corner Flushers'       },
    { id: 'columbia-combo-flusher',                 title: 'Combo Corner Flusher',             mpn: 'CTT-CCF',  category: 'Corner Flushers'       },
    { id: 'columbia-compound-tube',                 title: 'Compound Tube',                    mpn: 'CTT-CT',   category: 'Compound Tubes'        },
    { id: 'columbia-cam-lock-tube',                 title: 'Cam Lock Compound Tube',           mpn: 'CTT-CLT',  category: 'Compound Tubes'        },
  ],
  'TapeTech': [
    { id: 'tapetech-07tt',    title: 'TapeTech EasyClean® Automatic Taper',      mpn: '07TT',    category: 'Automatic Tapers' },
    { id: 'tapetech-80xxtt',  title: 'TapeTech Finishing Box Handle Assemblies (80XXTT)', mpn: '80XXTT',  category: 'Handles' },
    { id: 'tapetech-81xxtt',  title: 'TapeTech EasyFinish™ Box Handle Assemblies (81XXTT)', mpn: '81XXTT',  category: 'Handles' },
    { id: 'tapetech-17tt',    title: 'Corner Roller - Outside Corner (17TT)',        mpn: '17TT',    category: 'Corner Tools' },
    { id: 'tapetech-42tt',    title: 'Corner Finisher - 2.5" (42TT)',                mpn: '42TT',    category: 'Corner Tools' },
    { id: 'tapetech-48tt',    title: 'Corner Finisher - 3" EasyRoll Adjustable (48TT)', mpn: '48TT', category: 'Corner Tools' },
    { id: 'tapetech-ca07tt',  title: '7" Corner Applicator (CA07TT)',                mpn: 'CA07TT',  category: 'Corner Tools' },
    { id: 'tapetech-ca08tt',  title: '8" Corner Applicator (CA08TT)',                mpn: 'CA08TT',  category: 'Corner Tools' },
  ],
  'Platinum Drywall Tools': [
    { id: 'platinum-compound-pump',          title: 'Compound Pump',         mpn: 'PDT-CP',  category: 'Pumps'             },
    { id: 'platinum-flat-box',               title: 'Flat Box',              mpn: 'PDT-FB',  category: 'Finishing Boxes'   },
    { id: 'platinum-outside-corner-roller',  title: 'Outside Corner Roller', mpn: 'PDT-OCR', category: 'Corner Rollers'    },
  ],
  'Dura-Stilts': [
    { id: 'dura-stilts-dura-iii', title: 'DURA III Adjustable Drywall Stilts', mpn: 'DS-DURA-III', category: 'Stilts' },
  ],
  'SurPro': [
    { id: 'surpro-s1',  title: 'SurPro S1 Stilts',  mpn: 'S1',  category: 'Stilts' },
    { id: 'surpro-s1x', title: 'SurPro S1X Stilts', mpn: 'S1X', category: 'Stilts' },
    { id: 'surpro-s2',  title: 'SurPro S2 Stilts',  mpn: 'S2',  category: 'Stilts' },
    { id: 'surpro-s2x', title: 'SurPro S2X Stilts', mpn: 'S2X', category: 'Stilts' },
  ],
  'Level5': [
    { id: 'level5-7377-cover-plate-assembly-old-style', title: 'Cover Plate Assembly (Old Style)', mpn: '7377', category: 'Automatic Tapers' },
    { id: 'level5-9333-cutter-chain-assembly',          title: 'Cutter Chain Assembly',            mpn: '9333', category: 'Automatic Tapers' },
    { id: 'level5-7097-drive-dog-assembly',             title: 'Drive Dog Assembly',               mpn: '7097', category: 'Automatic Tapers' },
    { id: 'level5-7293-gooser-assembly',                title: 'Gooser Assembly',                  mpn: '7293', category: 'Automatic Tapers' },
    { id: 'level5-7218-taper-wheel-assembly',           title: 'Taper Wheel Assembly',             mpn: '7218', category: 'Automatic Tapers' },
    { id: 'level5-4-734-3-5-corner-finisher',           title: '3.5" Corner Finisher',             mpn: '4-734', category: 'Corner Finishers' },
    { id: 'level5-corner-roller-4-707',                 title: 'Corner Roller',                    mpn: '4-707', category: 'Corner Rollers' },
    { id: 'level5-7-inch-flat-box-4-764',               title: '7" Flat Box',                      mpn: '4-764', category: 'Finishing Boxes' },
    { id: 'level5-10-inch-flat-box-4-765',              title: '10" Flat Box',                     mpn: '4-765', category: 'Finishing Boxes' },
    { id: 'level5-12-inch-flat-box-4-766',              title: '12" Flat Box',                     mpn: '4-766', category: 'Finishing Boxes' },
    { id: 'level5-7-inch-mega-flat-box-4-767',          title: '7" Mega Flat Box',                 mpn: '4-767', category: 'Finishing Boxes' },
    { id: 'level5-10-inch-mega-flat-box-4-768',         title: '10" Mega Flat Box',                mpn: '4-768', category: 'Finishing Boxes' },
    { id: 'level5-12-inch-mega-box-4-769',              title: '12" Mega Flat Box',                mpn: '4-769', category: 'Finishing Boxes' },
    { id: 'level5-compound-pump-4-771',                 title: 'Compound Pump',                    mpn: '4-771', category: 'Pumps' },
  ],
};

// Mapping of schematic titles/keywords to product catalog search terms
// This helps match products even if names don't match exactly
export const PRODUCT_SEARCH_MAPPINGS = {
  'Predator Taper': ['predator', 'taper', 'automatic'],
  'Predator Matrix Handle': ['matrix', 'handle', 'predator'],
  'Automatic Flat Box': ['automatic', 'flat', 'box'],
  'Flat Box': ['flat', 'box'],
  'Fat Boy Box': ['fat boy', 'box'],
  'Angle Head': ['angle', 'head'],
  'Nailspotter': ['nail', 'spotter'],
  'Tomahawk': ['tomahawk', 'smoothing', 'blade'],
  'Mud Pump': ['mud', 'pump'],
  'Tall Boy': ['tall boy', 'pump'],
  'Corner Roller': ['corner', 'roller'],
  'Throttle Box': ['throttle', 'box'],
  'Compound Tube': ['compound', 'tube'],
  'Cam Lock Tube': ['cam lock', 'tube'],
  'Semi-Automatic Taper': ['semi', 'taper'],
  'External Corner': ['external', 'corner', 'applicator'],
  'Internal Corner': ['internal', 'corner'],
  'Corner Flusher': ['corner', 'flusher'],
  'Handle': ['handle'],
  'Flat Box Handle': ['flat box', 'handle'],
  'Closet Monster': ['closet', 'monster'],
  'Columbia One': ['columbia one'],
  'Extendable Handle': ['extendable', 'handle']
};

/**
 * Filter products that have corresponding schematics
 * @param {Array} allProducts - All products from the catalog
 * @param {String} brand - Optional: filter by specific brand
 * @returns {Array} Filtered products that have schematics
 */
export function filterProductsWithSchematics(allProducts, brand = null) {
  const targetBrand = canonicalBrandLabel(brand || 'Columbia Tools');
  const schematicsForBrand = SCHEMATIC_DEFINITIONS[targetBrand];

  if (!schematicsForBrand) return [];

  // Create search terms from all schematic titles
  const searchTerms = [];
  schematicsForBrand.forEach(schematic => {
    const mapping = PRODUCT_SEARCH_MAPPINGS[schematic.title];
    if (mapping) {
      searchTerms.push(...mapping);
    }
    // Also add schematic title itself
    searchTerms.push(schematic.title.toLowerCase());
  });

  // Filter products where brand matches and name/description contains search terms
  return allProducts.filter(product => {
    if (product.brand !== targetBrand) return false;

    const searchText = `${product.name} ${product.short_description || ''} ${product.description_full || ''}`.toLowerCase();

    // Check if any search term appears in product
    return searchTerms.some(term => searchText.includes(term.toLowerCase()));
  });
}

/**
 * Get all products with schematics for multiple brands
 * @param {Array} allProducts - All products from the catalog
 * @returns {Array} All products that have associated schematics
 */
export function getAllProductsWithSchematics(allProducts) {
  let result = [];

  Object.keys(SCHEMATIC_DEFINITIONS).forEach(brand => {
    const brandProducts = filterProductsWithSchematics(allProducts, brand);
    result = [...result, ...brandProducts];
  });

  // Remove duplicates by SKU
  const uniqueProducts = {};
  result.forEach(product => {
    if (!uniqueProducts[product.sku]) {
      uniqueProducts[product.sku] = product;
    }
  });

  return Object.values(uniqueProducts);
}

/**
 * Get a map of products by schematic ID
 * Useful for linking schematic viewer to products
 * @param {Array} allProducts - All products from the catalog
 * @returns {Object} Map of schematic ID to product
 */
export function getSchematicToProductMap(allProducts) {
  const map = {};

  Object.entries(SCHEMATIC_DEFINITIONS).forEach(([brand, schematics]) => {
    const brandProducts = filterProductsWithSchematics(allProducts, brand);

    schematics.forEach(schematic => {
      // Find first matching product for this schematic
      const matchingProduct = brandProducts.find(product => {
        const searchText = `${product.name} ${product.short_description || ''} ${product.description_full || ''}`.toLowerCase();
        const mapping = PRODUCT_SEARCH_MAPPINGS[schematic.title];

        if (mapping) {
          return mapping.some(term => searchText.includes(term.toLowerCase()));
        }

        return searchText.includes(schematic.title.toLowerCase());
      });

      if (matchingProduct) {
        map[schematic.id] = matchingProduct;
      }
    });
  });

  return map;
}

/**
 * Returns the schematic ID that best matches the given product, or null if
 * no schematic exists for it.  Covers Columbia Tools, TapeTech,
 * and more.
 *
 * Matching priority: SKU-exact match first (most reliable), then
 * more-specific keyword checks before catch-all checks for the same family.
 *
 * @param {Object} product - A product object from the catalog
 * @returns {string|null} schematic ID (e.g. 'columbia-flat-box') or null
 */
export function getSchematicIdForProduct(product) {
  const exactLink = getSchematicLinkForProduct(product, { allowLegacyFallback: false });
  if (exactLink) return exactLink.schematicId;

  if (!product) return null;

  const name = (product.name || '').toLowerCase();
  const sku  = (product.sku  || product.part_number || '').toUpperCase().trim();
  const brand = product.brand || '';

  // ── TapeTech ─────────────────────────────────────────────────────────────
  if (brand === 'TapeTech') {
    // SKU-exact match maps tool-level product SKUs to their schematics
    const tapeTechSkuMap = {
      '07TT':   'tapetech-07tt',
      '8034TT': 'tapetech-80xxtt',
      '8042TT': 'tapetech-80xxtt',
      '8054TT': 'tapetech-80xxtt',
      '8072TT': 'tapetech-80xxtt',
      '8134TT': 'tapetech-81xxtt',
      '8142TT': 'tapetech-81xxtt',
      '8154TT': 'tapetech-81xxtt',
      '8172TT': 'tapetech-81xxtt',
      '17TT':   'tapetech-17tt',
      '42TT':   'tapetech-42tt',
      '48TT':   'tapetech-48tt',
    };
    if (tapeTechSkuMap[sku]) return tapeTechSkuMap[sku];

    // Name-keyword fallback
    if (name.includes('07tt') || (name.includes('automatic taper') && name.includes('tapetech'))) return 'tapetech-07tt';
    if (name.includes('8034tt') || name.includes('8042tt') || name.includes('8054tt') || name.includes('8072tt')) return 'tapetech-80xxtt';
    if (name.includes('8134tt') || name.includes('8142tt') || name.includes('8154tt') || name.includes('8172tt')) return 'tapetech-81xxtt';
    if (name.includes('finishing box handle') && name.includes('tapetech')) return 'tapetech-80xxtt';
    if (name.includes('easyfinish') && name.includes('box handle')) return 'tapetech-81xxtt';
    if (name.includes('17tt')) return 'tapetech-17tt';
    if (name.includes('42tt'))   return 'tapetech-42tt';
    if (name.includes('48tt'))   return 'tapetech-48tt';
    return null;
  }

  // ── Columbia Tools ─────────────────────────────────────────────────
  if (canonicalBrandLabel(brand) !== 'Columbia Tools') return null;

  // ── Handles ──────────────────────────────────────────────────────────────
  if (name.includes('closet monster')) return 'columbia-closet-monster-flat-box-handle';
  // "Matrix Extendable" and "Short Matrix" handles are the Matrix handle system
  if (name.includes('matrix') && name.includes('handle') && !name.includes('long extendable')) return 'columbia-matrix';
  // The Long Extendable Handle (56"–76") is its own schematic
  if (name.includes('long extendable') && name.includes('handle')) return 'columbia-long-extendable-handle';
  // Flat Box Handles (180-Grip, Featherweight, Bent, or plain)
  if (name.includes('flat box handle')) return 'columbia-flat-box-handle';

  // ── Automatic Tapers ─────────────────────────────────────────────────────
  // Check for predator/automatic taper BEFORE checking "columbia one" handle
  if (name.includes('predator') && name.includes('taper')) return 'columbia-predator-taper';
  if (name.includes('carbon fiber') && name.includes('taper')) return 'columbia-predator-taper';
  if (name.includes('automatic taper')) return 'columbia-predator-taper';
  if (name.includes('sawed off') && name.includes('taper')) return 'columbia-predator-taper';
  if (name.includes('mini automatic taper')) return 'columbia-predator-taper';

  // ── Semi-Automatic Tapers ────────────────────────────────────────────────
  if (name.includes('semi-automatic') || name.includes('semi auto')) return 'columbia-semi-automatic-taper';
  if (name.includes('semi automatic')) return 'columbia-semi-automatic-taper';

  // ── Columbia One Handle (after taper checks above) ───────────────────────
  if (name.includes('columbia one') && !name.includes('taper') && !name.includes('predator')) return 'columbia-one';
  if (name.includes('one handle') && !name.includes('taper')) return 'columbia-one';
  if (name.includes('one extendable') && name.includes('handle') && !name.includes('taper')) return 'columbia-one';

  // ── Finishing Boxes ───────────────────────────────────────────────────────
  // Throttle Box (angle box) before generic flat box
  if (name.includes('throttle') || name.includes('throttlebox') || name.includes('angle box')) return 'columbia-throttle-box';
  // Inside-Track Fat Boy before generic Fat Boy
  if (name.includes('inside track') && name.includes('fat boy')) return 'columbia-fat-boy-box';
  // Automatic Assist before generic fat-boy or flat box
  if (name.includes('automatic assist') && name.includes('flat box')) return 'columbia-automatic-flat-box';
  // Fat Boy (no automatic assist) – also covers Fat Boy combos
  if (name.includes('fat boy') && (name.includes('flat box') || name.includes('finisher') || name.includes('finishing'))) return 'columbia-fat-boy-box';
  // Hinged flat finisher / plain flat box
  if (name.includes('flat box') || name.includes('flat finisher box') || name.includes('finishing box')) return 'columbia-flat-box';

  // ── Compound Tubes ────────────────────────────────────────────────────────
  if (name.includes('cam-lock') || name.includes('cam lock')) return 'columbia-cam-lock-tube';
  if (
    name.includes('compound mud tube') ||
    name.includes('compound tube') ||
    (name.includes('drywall corner finishing') && name.includes('tube'))
  ) return 'columbia-compound-tube';

  // ── Corner Applicators ────────────────────────────────────────────────────
  if (name.includes('corner cobra')) return 'columbia-corner-cobra';
  if (name.includes('inside corner applicator')) return 'columbia-inside-corner-applicator';
  if (
    name.includes('2-way internal corner') ||
    name.includes('two-way internal corner') ||
    name.includes('inside 90 applicator') ||
    name.includes('inside 90 degree mud head')
  ) return 'columbia-2-way-internal-corner';
  if (
    name.includes('external corner applicator') ||
    (name.includes('outside 90 corner') && name.includes('applicator')) ||
    name.includes('outside corner bead mud applicator') ||
    name.includes('outside 90 corner applicator head') ||
    name.includes('l-trim mud applicator') ||
    name.includes('outside corner applicator')
  ) return 'columbia-external-corner-applicator';

  // ── Corner Rollers ────────────────────────────────────────────────────────
  if (name.includes('standard outside 90 corner bead roller')) return 'columbia-standard-outside-corner-roller';
  if (name.includes('superwide outside 90')) return 'columbia-standard-outside-corner-roller';
  if (name.includes('outside bullnose corner roller')) return 'columbia-standard-outside-corner-roller';
  // "Outside Corner Bead Roller" without "applicator" text
  if (name.includes('outside') && name.includes('corner bead roller')) return 'columbia-standard-outside-corner-roller';
  if (name.includes('inside corner roller')) return 'columbia-inside-corner-roller';
  if (name.includes('corner roller')) return 'columbia-inside-corner-roller';

  // ── Corner Flushers ───────────────────────────────────────────────────────
  if (name.includes('combo flusher')) return 'columbia-combo-flusher';
  if (
    (name.includes('direct') && name.includes('corner flusher')) ||
    name.includes('widetrack direct')
  ) return 'columbia-direct-corner-flusher';
  if (name.includes('corner flusher')) return 'columbia-standard-corner-flusher';

  // ── Pumps / Loading ───────────────────────────────────────────────────────
  if (name.includes('box filler')) return 'columbia-box-filler';
  if (name.includes('tall boy') && (name.includes('pump') || name.includes('loading'))) return 'columbia-tall-boy-mud-pump';
  if (name.includes('gooseneck')) return 'columbia-gooseneck-adapter';
  if (name.includes('hot mud pump') || (name.includes('mud pump') && !name.includes('tall boy'))) return 'columbia-mud-pump';

  // ── Angle Heads ───────────────────────────────────────────────────────────
  if (name.includes('angle head')) return 'columbia-angle-head';

  // ── Nail Spotters ─────────────────────────────────────────────────────────
  if (name.includes('nail spotter') || name.includes('nailspotter')) return 'columbia-nailspotter';

  // ── Smoothing Blades ──────────────────────────────────────────────────────
  if (
    name.includes('tomahawk') ||
    name.includes('sabre smoothing blade') ||
    name.includes('smoothing blade') ||
    name.includes('tomalock')
  ) return 'columbia-tomahawk-smoothing-blades';

  return null;
}

function getMetaValue(product, key) {
  if (!Array.isArray(product?.meta_data)) return '';
  const entry = product.meta_data.find((item) => item?.key === key);
  return entry?.value == null ? '' : String(entry.value).trim();
}

/**
 * Resolve a product to its exact, catalog-synchronized schematic route.
 * Variation SKU metadata/generated mappings take precedence over legacy
 * name-based matching, which remains only as a compatibility fallback.
 */
export function getSchematicLinkForProduct(product, { allowLegacyFallback = true } = {}) {
  if (!product) return null;

  const sku = String(product.sku || product.part_number || '').trim();
  const generated = sku
    ? (PRODUCT_SCHEMATIC_LINKS[sku] || PRODUCT_SCHEMATIC_LINKS[sku.toUpperCase()])
    : null;
  const metaId = getMetaValue(product, '_dtb_schematic_id');
  const schematicId = metaId || generated?.schematicId || '';

  if (schematicId) {
    const definition = Object.values(SCHEMATIC_DEFINITIONS)
      .flat()
      .find((item) => item.id === schematicId);
    const page = getMetaValue(product, '_dtb_schematic_page') || generated?.page || null;
    const variant = getMetaValue(product, '_dtb_schematic_variant') || generated?.variant || null;
    const category = getMetaValue(product, '_dtb_schematic_category')
      || generated?.category
      || definition?.category
      || '';
    // Always rebuild the route from canonical identity. Stored/generated URLs
    // may contain legacy brand aliases even when the schematic ID is current.
    const url = buildSchematicsUrl(schematicId, { category, page, variant });

    return {
      schematicId,
      title: generated?.title || definition?.title || 'View schematic diagram',
      brand: canonicalBrandLabel(generated?.brand || SCHEMATIC_ID_TO_BRAND[schematicId] || product.brand || ''),
      category,
      page: page ? Number(page) : null,
      variant: variant || null,
      url,
      exact: true,
    };
  }

  if (!allowLegacyFallback) return null;
  const legacyId = getSchematicIdForProduct(product);
  if (!legacyId) return null;
  const definition = Object.values(SCHEMATIC_DEFINITIONS)
    .flat()
    .find((item) => item.id === legacyId);
  return {
    schematicId: legacyId,
    title: definition?.title || 'View schematic diagram',
    brand: SCHEMATIC_ID_TO_BRAND[legacyId] || product.brand || '',
    category: definition?.category || '',
    page: null,
    variant: null,
    url: buildSchematicsUrl(legacyId, { category: definition?.category || '' }),
    exact: false,
  };
}

/**
 * Builds the URL path for the Parts page pre-selected to a given schematic.
 *
 * @param {string} schematicId  - e.g. 'columbia-flat-box'
 * @returns {string} URL path   - e.g. '/parts?schematic=columbia-flat-box'
 */
export function buildPartsUrl(schematicId) {
  if (!schematicId) return '/parts';
  return `/parts?schematic=${encodeURIComponent(schematicId)}`;
}

// Reverse-lookup: schematic ID → brand name (built once from SCHEMATIC_DEFINITIONS)
const SCHEMATIC_ID_TO_BRAND = (() => {
  const map = {};
  Object.entries(SCHEMATIC_DEFINITIONS).forEach(([brand, entries]) => {
    entries.forEach(({ id }) => { map[id] = brand; });
  });
  return map;
})();

/**
 * Builds a Replacement Parts URL with the requested schematic pre-selected.
 *
 * @param {string} schematicId  - e.g. 'tapetech-07tt'
 * @returns {string} URL path   - e.g. '/parts?schematic_brand=tape-tech&schematic=tapetech-07tt'
 */
export function buildSchematicsUrl(schematicId, { category = '', page = null, variant = null } = {}) {
  if (!schematicId) return '/parts';
  const brand = SCHEMATIC_ID_TO_BRAND[schematicId] || '';
  const brandId = getSchematicBrandIdByName(brand);
  const params = new URLSearchParams();
  if (brandId) params.set('schematic_brand', brandId);
  if (category) {
    params.set('schematic_category', category.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''));
  }
  params.set('schematic', schematicId);
  if (variant) params.set('variant', variant);
  if (page) params.set('page', String(page));
  return `/parts?${params.toString()}`;
}

