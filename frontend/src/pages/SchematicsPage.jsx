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
import AppErrorBoundary from '../components/system/AppErrorBoundary';
import SEOHead from '../components/shared/SEOHead';
import InteriorPageHero from '../components/shared/InteriorPageHero.jsx';
import { buildBreadcrumbSchema, buildPartsLandingSchema } from '../utils/schema';
import { useSchematicRouteState } from '../hooks/useSchematicRouteState';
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
  const routeState = useSchematicRouteState();
  const catalog = useSchematicCatalog();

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

  const title = 'Drywall Tool Replacement Parts & Schematics';
  const description = isViewer
    ? 'Interactive parts schematic with linked replacement parts.'
    : 'Find replacement parts for drywall tools by brand, model, or part number. Use tool schematics to identify callouts, then verify fit before ordering.';

  return (
    <>
      {!isViewer && <SEOHead
        title={title}
        description={description}
        canonical="/parts"
        noindex={Boolean(location.search)}
        schema={[
          buildBreadcrumbSchema([
            { name: 'Home', path: '/' },
            { name: 'Replacement Parts', path: '/parts' },
          ]),
          buildPartsLandingSchema(catalog.brands),
        ]}
      />}

      {isCatalogLanding && (
        <InteriorPageHero
          id="dtb-schematics-hero-title"
          breadcrumbs={[{ label: 'Home', path: '/' }, { label: 'Replacement Parts' }]}
          title="Drywall Tool Replacement Parts"
          description="Search by part number or tool model, browse replacement parts by brand, or use a tool schematic to identify a callout."
        />
      )}

      <div className={`dtb-schematics-page${!isViewer ? ' dtb-schematics-page--catalog' : ''}`}>
        <div ref={viewerRootRef} className={`dtb-schematics-page__content${isViewer ? ' dtb-schematics-page__content--viewer' : ' dtb-schematics-page__content--catalog'}`}>
          {isViewer ? (
            <SchematicViewerPage
              key={routeState.schematicId}
              schematicId={routeState.schematicId}
              initialPage={routeState.page}
              initialVariant={routeState.variant}
              onBack={handleBack}
              onPageChange={handlePageChange}
              catalogItems={catalog.items}
              onSelectVariant={handleSelectVariant}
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
