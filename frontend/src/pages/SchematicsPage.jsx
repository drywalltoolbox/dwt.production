/**
 * frontend/src/pages/SchematicsPage.jsx
 *
 * Unified Replacement Parts entry at /parts and schematic deep routes.
 *
 * Composition (per schematics_prompt.md "REACT FRONTEND REBUILD"):
 *   SchematicsPage
 *     -> useSchematicRouteState
 *     -> useSchematicCatalog
 *     -> SchematicsCatalog -> BrandSelector / CategorySelector / ToolSelector
 *     -> SchematicViewerPage -> SchematicHeader / SchematicPageTabs / DiagramViewer / SchematicPartDialog
 *
 * Consumes only the authoritative dtb-schematics public API (see
 * frontend/src/api/schematicsApi.js) — it does not decide which schematics,
 * pages, or products exist; that is entirely server-derived.
 *
 * The old frontend/src/pages/Schematics.jsx implementation (hardcoded tool
 * registries, static per-tool JSON imports, per-hotspot product lookups,
 * global DOM/history runtimes) has been disconnected from routing in favor
 * of this module. It is left in the repo pending Phase 9 removal.
 */
import { useCallback, useLayoutEffect, useRef } from 'react';
import { useLocation } from 'react-router-dom';
import storefrontPublicRoutes from '../../public/storefront-public-routes.json';
import AppErrorBoundary from '../components/system/AppErrorBoundary';
import SEOHead from '../components/shared/SEOHead';
import InteriorPageHero from '../components/shared/InteriorPageHero.jsx';
import { buildBreadcrumbSchema, buildPartsLandingSchema } from '../utils/schema';
import { useSchematicRouteState } from '../hooks/useSchematicRouteState';
import { getPartsBrandSlug, buildToolPartsPath, buildToolPartsVariantPath } from '../data/schematicBrands.js';
import { useSchematicCatalog } from '../hooks/useSchematicCatalog';
import SchematicsCatalog from '../components/schematics/SchematicsCatalog';
import SchematicViewerPage from '../components/schematics/SchematicViewerPage';
import '../styles/schematics-page.css';
import '../styles/selector-cards.css';
import '../styles/schematic-hotspot-card.css';
import '../styles/schematic-linked-hotspot-glow.css';
import '../styles/schematics-loading.css';
import '../styles/schematic-diagram-fit.css';
import '../styles/schematic-parts-navigator.css';

function SchematicsPageInner() {
  const location = useLocation();
  const viewerRootRef = useRef(null);
  const catalog = useSchematicCatalog();
  const routeState = useSchematicRouteState(catalog.items);

  const handleSelectBrand = useCallback((brandId) => {
    routeState.goToBrand(brandId);
  }, [routeState]);

  const handleSelectCategory = useCallback((brandId, categoryId) => {
    routeState.goToCategory(brandId, categoryId);
  }, [routeState]);

  const handleSelectTool = useCallback((schematicId) => {
    const selected = catalog.items.find((item) => String(item.id) === String(schematicId));
    routeState.goToSchematic(schematicId, null, selected?.brand?.id);
  }, [catalog.items, routeState]);

  const handleBack = useCallback((brandId, categoryId) => {
    if (categoryId) {
      routeState.goToCategory(brandId, categoryId);
    } else if (brandId) {
      routeState.goToBrand(brandId);
    } else {
      routeState.goToCatalogRoot();
    }
  }, [routeState]);

  const handlePageChange = useCallback((pageNumber, variantSku = '') => {
    routeState.setPage(pageNumber, variantSku);
  }, [routeState]);

  const handleSelectVariant = useCallback(({ type, id }) => {
    if (type === 'shared') {
      routeState.setVariant(id);
      return;
    }
    routeState.goToSchematic(id);
  }, [routeState]);

  // `useSchematicRouteState` exposes `viewer` whenever a schematic query
  // parameter is present. Keep this value aligned with that URL-state
  // contract so selecting a tool renders its detail view rather than falling
  // back to the catalog selector.
  const isViewer = routeState.view === 'viewer';
  const isCatalogLanding = !isViewer && !routeState.brandId;
  const activeBrand = routeState.brandId
    ? catalog.brands.find((brand) => brand.id === routeState.brandId)
    : null;
  const activeCategory = activeBrand && routeState.categoryId
    ? catalog.getCategoriesForBrand(activeBrand.id).find((category) => category.id === routeState.categoryId)
    : null;
  // Measure the schematic viewport on resize without taking ownership of
  // document scrolling. Normal iOS page scroll must remain available.
  useLayoutEffect(() => {
    if (!isViewer || !viewerRootRef.current) return undefined;
    const root = viewerRootRef.current;
    let frame = 0;
    const update = () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => {
        // Root stays at its document position. Do not observe scrolling.
        const top = Math.max(0, root.getBoundingClientRect().top + window.scrollY);
        const viewportHeight = window.visualViewport?.height || window.innerHeight;
        root.style.setProperty('--dtb-schematic-available-height',
          `${Math.max(0, viewportHeight - top)}px`);
      });
    };
    update();
    const observer = typeof ResizeObserver === 'undefined' ? null : new ResizeObserver(update);
    const shellHeader = root.parentElement?.previousElementSibling;
    if (shellHeader) observer?.observe(shellHeader);
    window.addEventListener('resize', update);
    window.visualViewport?.addEventListener('resize', update);
    return () => {
      cancelAnimationFrame(frame);
      observer?.disconnect();
      window.removeEventListener('resize', update);
      window.visualViewport?.removeEventListener('resize', update);
      root.style.removeProperty('--dtb-schematic-available-height');
    };
  }, [isViewer]);

  const title = activeCategory
    ? `${activeBrand.name} ${activeCategory.name} Replacement Parts`
    : activeBrand ? `${activeBrand.name} Replacement Parts` : storefrontPublicRoutes.routes['/parts'].title;
  const description = activeCategory
    ? `Browse ${activeBrand.name} ${activeCategory.name.toLowerCase()} schematics and find parts linked to each tool diagram.`
    : activeBrand
      ? `Choose a ${activeBrand.name} tool category to open its schematic and see the replacement parts linked to that diagram.`
      : 'Find replacement parts for drywall tools by brand, model, or part number. Open a tool schematic to identify the right parts.';
  const canonical = activeBrand
    ? activeCategory
      ? `/parts/${encodeURIComponent(getPartsBrandSlug(activeBrand.id))}`
      : `/parts/${encodeURIComponent(getPartsBrandSlug(activeBrand.id))}`
    : '/parts';
  const breadcrumbs = [
    { name: 'Home', path: '/' },
    { name: 'Replacement Parts', path: '/parts' },
    ...(activeBrand ? [{ name: activeBrand.name, path: `/parts/${encodeURIComponent(getPartsBrandSlug(activeBrand.id))}` }] : []),
    ...(activeCategory ? [{ name: activeCategory.name, path: location.pathname }] : []),
  ];

  return (
    <>
      {!isViewer && <SEOHead
        title={title}
        description={description}
        canonical={canonical}
        noindex={Boolean(location.search) || Boolean(activeCategory)}
        // Public brand/category selector pages already receive authoritative
        // CollectionPage + BreadcrumbList JSON-LD from the WordPress route
        // renderer. Avoid injecting a duplicate client-side breadcrumb.
        schema={activeBrand
          ? buildBreadcrumbSchema(breadcrumbs)
          : isCatalogLanding
            ? [buildBreadcrumbSchema(breadcrumbs), buildPartsLandingSchema(catalog.brands)]
            : buildBreadcrumbSchema(breadcrumbs)}
      />}

      {isCatalogLanding && (
        <InteriorPageHero
          id="dtb-schematics-hero-title"
          breadcrumbs={[{ label: 'Home', path: '/' }, { label: 'Replacement Parts' }]}
          title={storefrontPublicRoutes.routes['/parts'].heading}
          description=""
        />
      )}

      <div className={`dtb-schematics-page${!isViewer ? ' dtb-schematics-page--catalog' : ''}`}>
        <div ref={viewerRootRef} className={`dtb-schematics-page__content${isViewer ? ' dtb-schematics-page__content--viewer' : ' dtb-schematics-page__content--catalog'}`}>
          {isViewer ? (
          <SchematicViewerPage
              schematicId={routeState.schematicId}
              initialPage={routeState.page}
              initialVariant={routeState.variant}
              onBack={handleBack}
              onPageChange={handlePageChange}
              catalogItems={catalog.items}
              onSelectVariant={handleSelectVariant}
            canonicalPath={buildToolPartsVariantPath(
              routeState.schematicId,
              routeState.brandId,
              routeState.page || 1,
              catalog.items.find((item) => String(item.id) === String(routeState.schematicId))?.pages,
              routeState.variant,
              catalog.items.find((item) => String(item.id) === String(routeState.schematicId))?.category?.id,
            )}
            pageTitle={routeState.schematicId === 'tapetech-07tt'
              ? routeState.page === 1 ? 'TapeTech Taper Body Parts' : 'TapeTech Taper Head Parts'
              : (() => {
                  const item = catalog.items.find((entry) => String(entry.id) === String(routeState.schematicId));
                  const pages = Array.isArray(item?.pages) ? item.pages : [];
                  if (pages.length < 2) return '';
                  const page = pages.find((entry) => Number(entry.page_number) === Number(routeState.page || 1));
                  if (!page?.label) return `${item?.title || 'Schematic'} Parts`;
                  const hasVariantSku = Array.isArray(item.variant_options) && item.variant_options.some((variant) =>
                    variant?.sku && String(page.label).toLowerCase().includes(String(variant.sku).toLowerCase()));
                  const normalizedTitle = String(item.title || 'Schematic').replace(/\s*\((?:80|81)XXTT\)/gi, '').trim();
                  return hasVariantSku ? `${normalizedTitle} ${page.label}` : `${item.title} ${page.label} Parts`;
                })()}
            />
          ) : (
            <SchematicsCatalog
              catalog={catalog}
              routeState={routeState}
              onSelectBrand={handleSelectBrand}
              onSelectCategory={handleSelectCategory}
              onSelectTool={handleSelectTool}
            />
          )}
        </div>
      </div>
    </>
  );
}

export default function SchematicsPage() {
  return (
    <AppErrorBoundary>
      <SchematicsPageInner />
    </AppErrorBoundary>
  );
}
