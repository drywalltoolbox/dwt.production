/**
 * frontend/src/utils/schema.js
 *
 * Pure schema.org JSON-LD builder functions.
 * No side effects — every function receives data and returns a plain object.
 */

import { absoluteSiteUrl, canonicalSiteUrl, PUBLIC_SITE_URL } from './siteUrl.js';
import { productBrandRouteSlug } from './catalogUrlState.js';
import { DTB_LOGO_BLACK_URL } from './dtbLogoAssets.js';
import { getVariationRouteSlug } from './variationUrl.js';

const SITE_URL  = PUBLIC_SITE_URL;
const SITE_NAME = 'Drywall Toolbox';

/** Remove HTML tags and decode common entities for clean schema descriptions. */
export function stripHtml(html) {
  if (!html) return '';
  return html
    .replace(/<[^>]+>/g, ' ')
    .replace(/&lt;/g,   '<')
    .replace(/&gt;/g,   '>')
    .replace(/&quot;/g, '"')
    .replace(/&#039;/g, "'")
    .replace(/&nbsp;/g, ' ')
    .replace(/&amp;/g,  '&')   // must be last — prevents double-decoding of &amp;lt; etc.
    .replace(/\s{2,}/g, ' ')
    .trim();
}

/**
 * Build a schema.org/Product object.
 *
 * @param {object} product   — WooCommerce product object
 * @param {Array}  reviews   — array of review objects (optional)
 * @returns {object}
 */
export function buildProductSchema(product, reviews = [], variations = [], selectedVariation = null) {
  if (!product) return null;

  const name        = product.name        || '';
  const sku         = product.sku || '';
  const mpn         = product.mpn || product.meta_data?.find?.((m) => m.key === '_dtb_mpn')?.value || '';
  const description = stripHtml(product.description || product.short_description || '');
  const brand       = product.brand       || product.meta_data?.find?.(m => m.key === 'brand')?.value || '';
  const availabilityFor = (status) => ({
    instock: 'https://schema.org/InStock',
    outofstock: 'https://schema.org/OutOfStock',
    onbackorder: 'https://schema.org/BackOrder',
  }[String(status || '').toLowerCase()] || '');

  // Prefer the first WC image; fall back to flat `image` field.
  const imageUrl = (Array.isArray(product.images) && product.images[0])
    ? (typeof product.images[0] === 'string' ? product.images[0] : product.images[0].src)
    : (product.image || '');

  const common = {
    '@context': 'https://schema.org',
    name,
    description,
    ...(sku       && { sku }),
    ...(mpn       && { mpn }),
    ...(imageUrl  && { image: imageUrl }),
    ...(brand     && { brand: { '@type': 'Brand', name: brand } }),
  };
  const offerFor = (offerProduct, url = '') => {
    const currentPrice = offerProduct?.price?.value ?? offerProduct?.price ?? '';
    const saleEnd = offerProduct?.date_on_sale_to || offerProduct?.price?.saleEnd || '';
    const onSale = Boolean(offerProduct?.on_sale ?? offerProduct?.price?.onSale);
    const offer = {
      '@type':            'Offer',
      ...(url && { url }),
      priceCurrency:      'USD',
      ...(currentPrice !== '' && Number.isFinite(Number(currentPrice)) && { price: String(currentPrice) }),
      ...(onSale && saleEnd && { priceValidUntil: String(saleEnd).slice(0, 10) }),
      ...(availabilityFor(offerProduct?.stock_status || offerProduct?.inventory?.stockStatus)
        && { availability: availabilityFor(offerProduct?.stock_status || offerProduct?.inventory?.stockStatus) }),
      seller: {
        '@type': 'Organization',
        name:    SITE_NAME,
        url:     SITE_URL,
      },
    };
    return offer;
  };

  const productUrl = canonicalSiteUrl(product.slug ? `/products/${product.slug}` : `/products/${product.id}`);
  const variants = Array.isArray(variations) ? variations : [];
  let schema;
  if (selectedVariation?.id) {
    const variationSku = String(selectedVariation.sku || '').trim();
    const variationMpn = selectedVariation.mpn || selectedVariation.meta_data?.find?.((m) => m.key === '_dtb_mpn')?.value || '';
    const variationImage = selectedVariation.image || selectedVariation.images?.[0]?.src || selectedVariation.images?.[0] || imageUrl;
    const variationDescription = stripHtml(selectedVariation.description || selectedVariation.short_description || description);
    const variationSlug = getVariationRouteSlug(selectedVariation, variants);
    schema = {
      '@context': 'https://schema.org',
      '@type': 'Product',
      name: selectedVariation.name || name,
      ...(variationDescription && { description: variationDescription }),
      ...(variationSku && { sku: variationSku }),
      ...(variationMpn && { mpn: variationMpn }),
      ...(variationImage && { image: variationImage }),
      ...(brand && { brand: { '@type': 'Brand', name: brand } }),
      offers: offerFor(selectedVariation, variationSlug
        ? canonicalSiteUrl(`/products/${product.slug}/${encodeURIComponent(variationSlug)}`)
        : productUrl),
    };
  } else if ((product.type === 'variable' || product.is_variable || product.isVariable) && variants.length > 0) {
    schema = {
      ...common,
      '@type': 'ProductGroup',
      productGroupID: sku || String(product.id || ''),
      url: productUrl,
      hasVariant: variants.filter((variation) => variation && variation.id).map((variation) => {
        const variantName = variation.name || [name, variation.variation?.label || variation.variation_label].filter(Boolean).join(' - ');
        const variantSku = variation.sku || '';
        const variantImage = variation.image || variation.images?.[0]?.src || variation.images?.[0] || imageUrl;
        return {
          '@type': 'Product',
          name: variantName,
          ...(variantSku && { sku: variantSku }),
          ...((variation.mpn || variation.meta_data?.find?.((m) => m.key === '_dtb_mpn')?.value)
            && { mpn: variation.mpn || variation.meta_data.find((m) => m.key === '_dtb_mpn').value }),
          ...(variantImage && { image: variantImage }),
          ...(description && { description }),
          offers: offerFor(variation, getVariationRouteSlug(variation, variants)
            ? `${productUrl}/${encodeURIComponent(getVariationRouteSlug(variation, variants))}`
            : ''),
        };
      }),
    };
  } else {
    schema = {
      ...common,
      '@type': 'Product',
      offers: offerFor(product, productUrl),
    };
  }

  if (reviews && reviews.length > 0) {
    const totalRating = reviews.reduce((sum, r) => sum + Number(r.rating || 0), 0);
    const avgRating   = (totalRating / reviews.length).toFixed(1);

    schema.aggregateRating = {
      '@type':       'AggregateRating',
      ratingValue:   avgRating,
      reviewCount:   reviews.length,
      bestRating:    '5',
      worstRating:   '1',
    };

    schema.review = reviews.slice(0, 10).map(r => ({
      '@type':  'Review',
      author:   { '@type': 'Person', name: r.reviewer || r.author || 'Customer' },
      datePublished: r.date_created || r.date || '',
      reviewBody:    stripHtml(r.review || r.content || ''),
      reviewRating:  {
        '@type':       'Rating',
        ratingValue:   String(r.rating || 5),
        bestRating:    '5',
        worstRating:   '1',
      },
    }));
  }

  return schema;
}

/**
 * Build a schema.org/BreadcrumbList.
 *
 * @param {Array<{label?: string, name?: string, title?: string, path: string}>} crumbs
 * @returns {object}
 */
export function buildBreadcrumbSchema(crumbs) {
  if (!Array.isArray(crumbs) || crumbs.length === 0) return null;

  return {
    '@context':        'https://schema.org',
    '@type':           'BreadcrumbList',
    itemListElement:   crumbs
      .filter((crumb) => crumb && typeof (crumb.label || crumb.name || crumb.title) === 'string')
      .map((crumb, index) => ({
        '@type':  'ListItem',
        position: index + 1,
        name:     (crumb.label || crumb.name || crumb.title).trim(),
        item:     canonicalSiteUrl(crumb.path),
      })),
  };
}

/**
 * Build a schema.org/CollectionPage for a product category landing page.
 *
 * @param {object} category — normalized `/catalog/category` response
 *   { slug, label, description, productCount }
 * @returns {object}
 */
/**
 * `productCount` on the term-meta DTO is WordPress's native (non-descendant)
 * term count. Callers that already know the true descendant-inclusive total
 * (the product grid's pagination total) should pass it as `productCountOverride`
 * so the structured data matches what's actually rendered on the page.
 */
export function buildCategorySchema(category, productCountOverride) {
  if (!category?.slug || !category?.label) return null;

  const path = `/category/${category.slug}`;
  const itemCount = Number.isFinite(productCountOverride) ? productCountOverride : category.productCount;

  return {
    '@context':      'https://schema.org',
    '@type':         'CollectionPage',
    name:            category.label,
    ...(category.description && { description: stripHtml(category.description) }),
    url:             canonicalSiteUrl(path),
    mainEntity: {
      '@type':          'ItemList',
      name:             category.label,
      ...(Number.isFinite(itemCount) && { numberOfItems: itemCount }),
    },
  };
}

/** Build schema for the live brand directory and a brand's catalog landing page. */
export function buildBrandDirectorySchema(brands = []) {
  const entries = Array.isArray(brands)
    ? brands.filter((brand) => brand?.label && brand?.slug)
    : [];
  return {
    '@context': 'https://schema.org',
    '@type': 'CollectionPage',
    name: 'Drywall Tool Brands',
    description: 'Browse drywall tool brands and explore the products available from Drywall Toolbox.',
    url: canonicalSiteUrl('/products/brands'),
    mainEntity: {
      '@type': 'ItemList',
      itemListElement: entries.map((brand, index) => ({
        '@type': 'ListItem',
        position: index + 1,
        item: {
          '@type': 'Brand',
          name: brand.label,
          url: canonicalSiteUrl(`/products/brands/${productBrandRouteSlug(brand.slug || brand.label)}`),
        },
      })),
    },
  };
}

/** Build the crawlable manufacturer list shown on the replacement-parts landing page. */
export function buildPartsLandingSchema(brands = []) {
  const entries = Array.isArray(brands)
    ? brands.filter((brand) => brand?.name && productBrandRouteSlug(brand.slug || brand.name))
    : [];

  return {
    '@context': 'https://schema.org',
    '@type': 'CollectionPage',
    name: 'Drywall Tool Replacement Parts & Schematics',
    description: 'Find drywall tool replacement parts by brand, model, or part number. Use tool schematics to identify callouts and verify fit before ordering.',
    url: canonicalSiteUrl('/parts'),
    mainEntity: {
      '@type': 'ItemList',
      name: 'Drywall tool brands with published parts diagrams',
      itemListElement: entries.map((brand, index) => {
        const slug = productBrandRouteSlug(brand.slug || brand.name);
        return {
          '@type': 'ListItem',
          position: index + 1,
          item: {
            '@type': 'Brand',
            name: brand.name,
            url: canonicalSiteUrl(`/parts/brands/${slug}`),
          },
        };
      }),
    },
  };
}

export function buildBrandCollectionSchema(brand, options = {}) {
  const { basePath = '/products/brands', collectionLabel = 'Products', description: customDescription } = options || {};
  if (!brand?.label || !brand?.slug) return null;
  const path = `${basePath}/${brand.slug}`;
  return {
    '@context': 'https://schema.org',
    '@type': 'CollectionPage',
    name: `Shop ${brand.label} ${collectionLabel}`,
    description: customDescription || (collectionLabel === 'Replacement Parts'
      ? `Browse replacement parts for ${brand.label} tools at Drywall Toolbox.`
      : `Explore products from ${brand.label} by category at Drywall Toolbox.`),
    url: canonicalSiteUrl(path),
    about: { '@type': 'Brand', name: brand.label },
  };
}

export function buildBrandCategoryDescription(brandLabel, categoryNames = []) {
  const labels = Array.from(new Set((Array.isArray(categoryNames) ? categoryNames : [])
    .map((category) => typeof category === 'string' ? category : category?.name)
    .map((name) => String(name || '').trim())
    .filter(Boolean)))
    .slice(0, 2);

  if (labels.length === 0) {
    return `Browse ${brandLabel} by category and find replacement parts by tool model.`;
  }

  return `Browse ${brandLabel} by category: ${labels.join(', ')}. Find replacement parts by tool model.`;
}

/**
 * Build a static schema.org/Organization object for Drywall Toolbox.
 *
 * @returns {object}
 */
export function buildOrganizationSchema() {
  return {
    '@context':   'https://schema.org',
    '@type':      'Organization',
    name:         SITE_NAME,
    url:          SITE_URL,
    logo:         DTB_LOGO_BLACK_URL,
    description:  'Professional drywall tools and equipment from top brands. Shop automatic taping tools, mud boxes, finishing tools, and more.',
    contactPoint: {
      '@type':            'ContactPoint',
      contactType:        'customer service',
      email:              'info@drywalltoolbox.com',
      availableLanguage:  'English',
    },
    sameAs: [
      'https://www.facebook.com/drywalltoolbox',
      'https://www.instagram.com/drywalltoolbox',
    ],
  };
}

/**
 * Build a schema.org/WebSite with SearchAction for sitelinks search box.
 *
 * @returns {object}
 */
export function buildSiteLinksSearchBoxSchema() {
  return {
    '@context':    'https://schema.org',
    '@type':       'WebSite',
    name:          SITE_NAME,
    url:           SITE_URL,
    potentialAction: {
      '@type':       'SearchAction',
      target:        {
        '@type':      'EntryPoint',
        urlTemplate:  absoluteSiteUrl('/products?search={search_term_string}'),
      },
      'query-input': 'required name=search_term_string',
    },
  };
}
