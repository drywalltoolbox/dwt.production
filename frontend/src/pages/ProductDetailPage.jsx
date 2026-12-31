import SmartBackButton from '../components/navigation/SmartBackButton.jsx';
/**
 * frontend/src/pages/ProductDetailPage.jsx
 *
 * Route-level product detail page — /products/:slug
 *
 * Architecture:
 *   - useProductDetail(slug)       → fetches parent + variations + computed
 *   - URL-derived explicit variant → seeds the PDP only when requested
 *   - ProductMediaGallery          → variation-aware gallery
 *   - ProductPrice                 → price with From/sale
 *   - ProductSkuBlock              → SKU / MPN
 *   - ProductAvailabilityNotice    → stock status badge
 *   - ProductPurchasePanel         → variant selector + qty + add-to-cart
 *   - ProductDescriptionAccordion  → description/specs/shipping
 *
 * URL contract:
 *   /products/:slug                — parent context; no variation selected
 *   /products/:slug?variant=12345  — pre-select variation 12345
 *
 * Full-page variation changes are intentionally handled in local component state
 * and mirrored into the address bar with history.replaceState. This preserves a
 * copyable variant URL without notifying React Router, which prevents the route
 * transition shell from remounting the full PDP on each size click.
 */

import { useParams, Link, useLocation, useNavigate } from 'react-router-dom';
import { useCart } from '../context/CartContext';
import useCatalogProductDetail from '../hooks/useCatalogProductDetail.js';
import useCompatibleParts from '../hooks/useCompatibleParts.js';
import useCompatibleTools from '../hooks/useCompatibleTools.js';
import { getVariationSelectionMap } from '../utils/variationSelection';
import { buildBreadcrumbSchema, buildProductSchema, stripHtml } from '../utils/schema';
import ProductDetail from '../components/product/ProductDetail';
import SEOHead, { compactSeoTitle } from '../components/shared/SEOHead';
import Toast from '../components/ui/Toast';
import ProductRelatedProducts from '../components/product/ProductRelatedProducts.jsx';
import RecentlyViewedProducts from '../components/product/RecentlyViewedProducts.jsx';
import { hasOfficialRepairModel, resolveOfficialRepairSelection } from '../data/repairCatalogMap.js';
import { useState, useEffect, useCallback, useMemo } from 'react';
import {
  buildVariantSearch,
  getLegacyVariationAttributes,
  getVariantParam,
  getVariationRouteSlug,
  resolveVariationSlug,
  resolveInitialVariation,
} from '../utils/variationUrl.js';
// Full-page-only calibration intentionally stays out of the Quick View chunk.
import '../styles/product-detail-page-desktop.css';

function getVariationDisplayName(product, selectedVariation, effectiveVariationName) {
  const variationName = `${selectedVariation?.name || ''}`.trim();
  const parentName = `${product?.name || ''}`.trim();
  if (variationName && variationName.toLowerCase() !== parentName.toLowerCase()) {
    return variationName;
  }
  return [parentName, effectiveVariationName].filter(Boolean).join(' — ');
}

function resolveImageSource(image) {
  if (typeof image === 'string') return image.trim();
  if (!image || typeof image !== 'object') return '';

  for (const key of ['src', 'url', 'full', 'large', 'thumbnail']) {
    if (typeof image[key] === 'string' && image[key].trim()) return image[key].trim();
  }

  return '';
}

function mergeRelatedProductSources(sources, currentSlug) {
  const current = String(currentSlug || '').trim().toLowerCase();
  const seen = new Set(current ? [`slug:${current}`] : []);
  const merged = [];

  for (const source of sources) {
    if (!Array.isArray(source)) continue;
    for (const item of source) {
      if (!item || typeof item !== 'object') continue;
      const card = item.cardProduct && typeof item.cardProduct === 'object' ? item.cardProduct : item;
      const slug = String(item.slug || card.slug || '').trim().toLowerCase();
      const sku = String(item.sku || card.sku || '').trim().toLowerCase();
      const id = String(item.id ?? card.id ?? '').trim();
      const key = slug ? `slug:${slug}` : (sku ? `sku:${sku}` : (id ? `id:${id}` : ''));
      if (!key || seen.has(key)) continue;
      seen.add(key);
      merged.push(item);
      if (merged.length >= 10) return merged;
    }
  }

  return merged;
}

export default function ProductDetailPage() {
  const { slug, variationSlug } = useParams();
  const location = useLocation();
  const navigate  = useNavigate();
  const { addToCart } = useCart();

  const [toast, setToast] = useState(null);
  const [locallySelectedVariation, setLocallySelectedVariation] = useState(null);

  const { product, variations, relatedProducts, familyRelatedProducts, categoryRelatedProducts, brandRelatedProducts, relatedProductsByVariation, computed, status, error } = useCatalogProductDetail(slug);

  const urlVariantId = useMemo(() => getVariantParam(location.search), [location.search]);
  const legacyVariationAttributes = useMemo(
    () => getLegacyVariationAttributes(location.search),
    [location.search],
  );

  const resolvedInitialVariation = useMemo(
    () => resolveVariationSlug(variationSlug, variations)
      || resolveInitialVariation(urlVariantId, variations, legacyVariationAttributes),
    [legacyVariationAttributes, urlVariantId, variationSlug, variations]
  );

  useEffect(() => {
    if (!resolvedInitialVariation?.id || !product?.slug) return;
    const routeSlug = getVariationRouteSlug(resolvedInitialVariation, variations);
    const nextPath = routeSlug ? `/products/${product.slug}/${encodeURIComponent(routeSlug)}` : `/products/${product.slug}`;
    const nextSearch = buildVariantSearch(location.search, null);
    if (location.pathname !== nextPath || location.search !== nextSearch) {
      navigate({ pathname: nextPath, search: nextSearch }, { replace: true, state: location.state });
    }
  }, [legacyVariationAttributes, location.pathname, location.search, location.state, navigate, product?.slug, resolvedInitialVariation, variations, urlVariantId]);

  useEffect(() => {
    let cancelled = false;
    window.queueMicrotask(() => {
      if (cancelled) return;
      if (!Array.isArray(variations) || variations.length === 0) {
        setLocallySelectedVariation(null);
        return;
      }

      setLocallySelectedVariation((previous) => {
        if (urlVariantId != null) return resolvedInitialVariation;
        if (previous?.id) {
          const stillValid = variations.find((variation) => variation.id === previous.id);
          if (stillValid) return stillValid;
        }
        return resolvedInitialVariation;
      });
    });
    return () => { cancelled = true; };
  }, [product?.id, resolvedInitialVariation, urlVariantId, variations]);

  const selectedVariation = locallySelectedVariation || resolvedInitialVariation;
  const diagramOrigin = location.state?.diagramOrigin;
  const diagramReturnPath = typeof diagramOrigin?.path === 'string'
    && /^\/parts(?:\/|\?|$)/.test(diagramOrigin.path)
    && diagramOrigin.sku
    && String(diagramOrigin.sku).toLowerCase() === String(product?.sku || '').toLowerCase()
    ? diagramOrigin.path
    : '';
  const repairSku = product?.is_variable
    ? (selectedVariation?.sku || '')
    : (selectedVariation?.sku || product?.sku || '');
  const repairServiceAvailable = product?.product_kind === 'tool'
    && (repairSku
      ? hasOfficialRepairModel(product?.brand, repairSku)
      : product?.is_variable && variations.some((variation) =>
        hasOfficialRepairModel(product?.brand, variation?.sku)
      ));
  const repairSelection = resolveOfficialRepairSelection(product?.brand, repairSku);
  const repairRequestUrl = repairSelection.toolModel
    ? `/repairs/start?${new URLSearchParams({ brand: repairSelection.toolBrand, model: repairSelection.toolModel })}`
    : '';
  const selectedVariationRelatedProducts = selectedVariation?.id
    ? relatedProductsByVariation?.[String(selectedVariation.id)]
    : null;
  const displayedRelatedProducts = Array.isArray(selectedVariationRelatedProducts)
    ? selectedVariationRelatedProducts
    : relatedProducts;
  const hasIncludedComponents = computed?.relatedProductsContext === 'included_components';
  const includedComponents = hasIncludedComponents ? displayedRelatedProducts : [];
  const recommendedProducts = useMemo(
    () => mergeRelatedProductSources(
      [hasIncludedComponents ? [] : displayedRelatedProducts, familyRelatedProducts, categoryRelatedProducts, brandRelatedProducts],
      product?.slug,
    ),
    [brandRelatedProducts, categoryRelatedProducts, displayedRelatedProducts, familyRelatedProducts, hasIncludedComponents, product?.slug],
  );
  const compatiblePartsSku = product?.product_kind === 'part'
    ? ''
    : (selectedVariation?.sku || product?.sku || '');
  const { products: compatibleParts } = useCompatibleParts(compatiblePartsSku);
  const compatibleToolsSku = product?.product_kind === 'part'
    ? (selectedVariation?.sku || product?.sku || '')
    : '';
  const { products: compatibleTools } = useCompatibleTools(compatibleToolsSku);

  const handleAddToCart = async (prod, qty = 1) => {
    try {
      await addToCart(prod, qty);
    } catch (err) {
      setToast({ message: err.message || 'Failed to add to cart.', type: 'error' });
      throw err;
    }
  };

  const handleVariationChange = useCallback((variation) => {
    setLocallySelectedVariation(variation || null);
    const base = `/products/${product?.slug || slug}`;
    const routeSlug = getVariationRouteSlug(variation, variations);
    const nextPath = routeSlug ? `${base}/${encodeURIComponent(routeSlug)}` : base;
    const search = buildVariantSearch(location.search, null);
    if ((location.pathname === base || location.pathname.startsWith(`${base}/`))
      && (location.pathname !== nextPath || location.search !== search)) {
      navigate({ pathname: nextPath, search }, { replace: true, state: location.state });
    }
  }, [location.pathname, location.search, location.state, navigate, product?.slug, slug, variations]);

  const productSchema = useMemo(
    () => product ? buildProductSchema(product, [], variations, selectedVariation) : null,
    [product, selectedVariation, variations],
  );

  useEffect(() => {
    const existing = document.getElementById('dtb-product-structured-data');
    if (!productSchema) {
      return undefined;
    }

    const script = existing || document.createElement('script');
    script.id = 'dtb-product-structured-data';
    script.type = 'application/ld+json';
    script.textContent = JSON.stringify(productSchema);
    if (!existing) document.head.appendChild(script);
    return () => script.remove();
  }, [productSchema]);

  if (status === 'loading' || status === 'idle') {
    return (
      <div className="min-h-screen page-wrapper product-detail-page">
        <div className="dtb-product-page-shell dtb-container dtb-container--wide dtb-pdp-loading py-6 sm:py-8" role="status" aria-label="Loading product details" aria-busy="true">
          <span className="sr-only">Loading product details</span>
          <div className="dtb-pdp-loading__gallery" aria-hidden="true" />
          <div className="dtb-pdp-loading__summary" aria-hidden="true">
            <i /><i /><i /><i /><i />
          </div>
        </div>
      </div>
    );
  }

  if (status === 'error') {
    return (
      <div className="min-h-screen dtb-container dtb-container--wide py-16">
        <div className="text-center">
          <h2 className="text-2xl font-bold mb-4">Unable to load product</h2>
          <p className="text-gray-600 mb-6">{error || 'Something went wrong.'}</p>
          <SmartBackButton fallbackTo="/products" label="Go back" />
        </div>
      </div>
    );
  }

  if (status === 'not_found' || !product) {
    return (
      <div className="min-h-screen dtb-container dtb-container--wide py-16">
        <SEOHead noindex title="Product not found" />
        <div className="text-center">
          <h2 className="text-2xl font-bold mb-4">Product not found</h2>
          <p className="text-gray-600 mb-6">We couldn't find the product you're looking for.</p>
          <div className="flex items-center justify-center gap-3">
            <SmartBackButton fallbackTo="/products" label="Go back" />
            <Link to="/products" className="px-4 py-2 bg-primary-600 text-white rounded">Browse Products</Link>
          </div>
        </div>
      </div>
    );
  }

  const effectiveVariationName = selectedVariation
    ? (selectedVariation.variation_attribute_values || [])
        .filter((a) => a.option)
        .map((a) => a.option)
        .join(' / ')
    : '';
  const effectiveProductName = selectedVariation
    ? getVariationDisplayName(product, selectedVariation, effectiveVariationName)
    : product.name;
  const variationRouteSlug = getVariationRouteSlug(selectedVariation, variations);
  const productDetailPath = `/products/${product.slug || slug}${variationRouteSlug ? `/${encodeURIComponent(variationRouteSlug)}` : ''}`;

  const metaMap = {};
  if (Array.isArray(product.meta_data)) {
    product.meta_data.forEach(({ key: k, value: v }) => { metaMap[k] = v; });
  }
  const variationMetaMap = {};
  if (Array.isArray(selectedVariation?.meta_data)) {
    selectedVariation.meta_data.forEach(({ key: k, value: v }) => { variationMetaMap[k] = v; });
  }
  const seoTitle   = selectedVariation
    ? compactSeoTitle(effectiveProductName)
    : compactSeoTitle(metaMap['_dtb_seo_title'] || product.name || '');
  const variationTitleHasRoomForSiteName = selectedVariation
    && `${seoTitle} | Drywall Toolbox`.length <= 60;
  const seoDesc    = (selectedVariation ? variationMetaMap['_dtb_seo_description'] : '')
    || metaMap['_dtb_seo_description'] || stripHtml(
    selectedVariation?.short_description || selectedVariation?.description_full || product.short_description || product.description || ''
  );
  const seoCanon   = metaMap['_dtb_seo_canonical']
    || (selectedVariation && variationRouteSlug ? productDetailPath : '');
  const seoNoindex = metaMap['_dtb_seo_noindex'] === true || String(metaMap['_dtb_seo_noindex'] ?? '') === '1';

  const heroImage = [
    selectedVariation?.images?.[0],
    selectedVariation?.image,
    selectedVariation?.media?.image,
    product.media?.images?.[0],
    product.media?.image,
    product.images?.[0],
    product.image,
  ].map(resolveImageSource).find(Boolean) || '';

  const breadcrumbItems  = [
    { label: 'Home',       path: '/' },
    { label: 'Products',   path: '/products' },
    { label: effectiveProductName, path: productDetailPath },
  ];
  const breadcrumbSchema = buildBreadcrumbSchema(breadcrumbItems);

  return (
    <div className="min-h-screen page-wrapper product-detail-page">
      <SEOHead
        title={seoTitle}
        description={seoDesc}
        canonical={seoCanon}
        noSuffix={selectedVariation ? !variationTitleHasRoomForSiteName : !!metaMap['_dtb_seo_title']}
        noindex={seoNoindex}
        og={{ type: 'product', image: heroImage, imageAlt: effectiveProductName }}
        schema={[breadcrumbSchema].filter(Boolean)}
        links={heroImage ? [{ rel: 'preload', href: heroImage, as: 'image' }] : []}
      />

      <div className="dtb-product-page-shell dtb-container dtb-container--wide py-6 sm:py-8">
        {diagramReturnPath ? (
          <p className="mb-4 text-sm">
            <Link className="font-semibold text-blue-700 underline underline-offset-2" to={diagramReturnPath}>
              Return to {diagramOrigin.title || 'parts diagram'}
            </Link>
          </p>
        ) : null}
        <ProductDetail
          product={product}
          breadcrumbItems={breadcrumbItems}
          onAddToCart={handleAddToCart}
          onVariationChange={handleVariationChange}
          initialVariations={variations}
          initialResolvedVariation={selectedVariation}
          initialSelectedAttrs={selectedVariation
            ? getVariationSelectionMap(
                variations.find((variation) => Number(variation?.id) === Number(selectedVariation?.id))
                  || selectedVariation
              )
            : {}}
          initialComputedData={computed}
          disableLegacyDetailFetch
          autoSelectDefaultVariation={false}
        />

        {repairServiceAvailable ? (
          <p className="mt-4 text-sm text-slate-600">
            Need service for this tool?{' '}
            <Link className="font-semibold text-blue-700 underline underline-offset-2" to="/repairs">
              Explore repair services
            </Link>
            {repairRequestUrl ? <> or{' '}<Link className="font-semibold text-blue-700 underline underline-offset-2" to={repairRequestUrl}>start a repair request</Link></> : null}.
          </p>
        ) : null}

        <ProductRelatedProducts
          products={includedComponents}
          context="included_components"
          className="product-related--pdp"
          id="product-included-components"
          onAddToCart={handleAddToCart}
          onOpenProduct={(relatedProduct) => navigate(`/products/${relatedProduct.slug}`)}
        />

        <ProductRelatedProducts
          products={compatibleParts}
          context="compatible_parts"
          className="product-related--pdp"
          id="product-compatible-parts"
          onAddToCart={handleAddToCart}
          onOpenProduct={(relatedProduct) => navigate(`/products/${relatedProduct.slug}`)}
        />
        <ProductRelatedProducts
          products={compatibleTools}
          context="compatible_tools"
          className="product-related--pdp"
          id="product-compatible-tools"
          onAddToCart={handleAddToCart}
          onOpenProduct={(relatedProduct) => navigate(`/products/${relatedProduct.slug}`)}
        />
        <ProductRelatedProducts
          products={recommendedProducts}
          context="recommendations"
          className="product-related--pdp"
          id="product-recommendations"
          onAddToCart={handleAddToCart}
          onOpenProduct={(relatedProduct) => navigate(`/products/${relatedProduct.slug}`)}
        />
        <RecentlyViewedProducts product={product} onAddToCart={handleAddToCart} />
      </div>

      {toast && (
        <Toast
          message={toast.message}
          type={toast.type}
          onClose={() => setToast(null)}
        />
      )}
    </div>
  );
}
