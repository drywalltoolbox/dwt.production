/**
 * frontend/src/components/schematics/SchematicViewerPage.jsx
 *
 * Full schematic viewer: fetches detail via useSchematicDetail, derives
 * brand/category/pages/title entirely from the API response (no local
 * mapping table), and composes header/tabs/diagram/part-dialog.
 */
import { useMemo, useState } from 'react';
import SEOHead from '../shared/SEOHead';
import { buildBreadcrumbSchema } from '../../utils/schema';
import { buildSchematicSeoDescription, buildSchematicSeoTitle } from '../../utils/schematicSeoTitle.js';
import { AlertTriangle, ChevronDown } from 'lucide-react';
import { useSchematicDetail } from '../../hooks/useSchematicDetail';
import { humanizeLabel, normalizePartRef } from '../../utils/string.js';
import {
  canonicalizeSchematicBrandId,
  buildToolPartsPath,
  getPartsBrandSlug,
  getSchematicToolSlug,
} from '../../data/schematicBrands.js';
import SchematicHeader from './SchematicHeader';
import SchematicPageTabs from './SchematicPageTabs';
import SchematicVariantPills, { sortVariants } from './SchematicVariantPills';
import DiagramViewer from './DiagramViewer';
import SchematicPartsNavigator from './SchematicPartsNavigator';
import ProductShoppingCard from '../ui/ProductShoppingCard';
import { useCart } from '../../context/CartContext';

function getProductRouteIdentity(product) {
  const sourceUrl = String(product?.product_url || product?.url || '').trim();
  if (!sourceUrl) return { slug: String(product?.slug || '').trim(), includedVariation: false };

  try {
    const url = new URL(sourceUrl, 'https://drywalltoolbox.com');
    const match = url.pathname.match(/^\/products\/([^/]+)\/?$/);
    return {
      slug: match ? decodeURIComponent(match[1]) : String(product?.slug || '').trim(),
      includedVariation: url.searchParams.has('variant'),
    };
  } catch {
    return { slug: String(product?.slug || '').trim(), includedVariation: false };
  }
}

function getLinkedPartsTitle(schematic, pageTitle) {
  const explicitTitle = String(pageTitle || '').trim();
  const sourceBrand = String(schematic?.brand?.name || schematic?.brand?.id || '').trim();
  const brand = sourceBrand.replace(/\s+(?:Drywall\s+)?Tools$/i, '').trim();

  if (explicitTitle) {
    let title = explicitTitle.replace(/\s+Schematic$/i, '').trim();
    if (brand) {
      const escapedBrand = brand.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      title = title.replace(new RegExp(`^(?:${escapedBrand}\\s+){2,}`, 'i'), `${brand} `);
    }
    return title;
  }

  let tool = String(schematic?.title || '').trim();
  if (sourceBrand && tool.toLocaleLowerCase().startsWith(sourceBrand.toLocaleLowerCase())) {
    tool = tool.slice(sourceBrand.length).trim();
  } else if (brand && tool.toLocaleLowerCase().startsWith(brand.toLocaleLowerCase())) {
    tool = tool.slice(brand.length).trim();
  }
  tool = tool.replace(/\s*\([^)]*\)\s*$/, '').replace(/\s+Schematic$/i, '').trim();

  return [brand, tool, 'Parts'].filter(Boolean).join(' ');
}

function LinkedPartsCatalog({ schematic, activePage, pageTitle }) {
  const { addToCart } = useCart();
  const [visibleCount, setVisibleCount] = useState(12);
  const products = [];
  const seen = new Set();
  const pageRefs = new Set([
    ...(activePage?.part_refs || []),
    ...(activePage?.hotspot_dataset?.occurrences || []).map((spot) => spot.part_ref),
  ].map(normalizePartRef));
  const parts = schematic?.id === 'tapetech-07tt' && pageRefs.size
    ? (schematic?.parts || []).filter((part) => pageRefs.has(normalizePartRef(part.part_ref)))
    : (schematic?.parts || []);
  parts.forEach((part) => {
    if (part?.resolution_state !== 'resolved' || !part?.product || !part?.product_url) return;
    const key = String(part.product.id || part.product_url);
    if (seen.has(key)) return;
    seen.add(key);
    const productRoute = getProductRouteIdentity({ ...part.product, product_url: part.product_url });
    const firstImage = Array.isArray(part.product.images) ? part.product.images[0] : null;
    products.push({
      ...part.product,
      ...productRoute,
      image: part.product.card_image || part.product.image || (typeof firstImage === 'string' ? firstImage : firstImage?.src || firstImage?.url || ''),
    });
  });
  const title = getLinkedPartsTitle(schematic, pageTitle);
  const visibleProducts = products.slice(0, visibleCount);
  const rangeLabel = products.length
    ? `Showing 1 - ${visibleProducts.length} of ${products.length} parts`
    : 'Showing 0 parts';

  return (
    <section id="dtb-schematic-linked-catalog" className="dtb-schematic-linked-catalog dtb-catalog-listing-page" aria-labelledby="dtb-schematic-linked-catalog-title" tabIndex={-1}>
      <div className="dtb-schematic-linked-catalog__heading">
        <div>
          <h2 id="dtb-schematic-linked-catalog-title">{title}</h2>
          <p aria-live="polite">{rangeLabel}</p>
        </div>
      </div>
      {products.length ? (
        <>
        <div id="dtb-schematic-linked-catalog-grid" className="dtb-schematic-linked-catalog__grid dtb-product-grid">
          {visibleProducts.map((product) => (
            <div className="dtb-schematic-linked-catalog__product" key={product.id || product.slug}>
              <ProductShoppingCard
                product={product}
                variant="grid"
                hideCommerceControls={false}
                onAddToCart={(quantity) => addToCart(product, quantity)}
              />
            </div>
          ))}
        </div>
        {visibleCount < products.length ? (
          <button
            type="button"
            className="dtb-schematic-linked-catalog__more"
            aria-controls="dtb-schematic-linked-catalog-grid"
            onClick={() => setVisibleCount((count) => Math.min(count + 12, products.length))}
          >
            Show more parts
          </button>
        ) : null}
        </>
      ) : (
        <div className="dtb-schematic-linked-catalog__empty">
          <p>No parts are linked to this schematic yet. The diagram and parts list can still help identify the callout you need.</p>
          <button type="button" onClick={() => {
            const trigger = document.getElementById('dtb-schematic-parts-trigger');
            const partsList = document.getElementById('dtb-schematic-parts');
            if (window.matchMedia('(max-width: 900px)').matches) {
              trigger?.scrollIntoView({ block: 'center' });
              trigger?.click();
            } else {
              partsList?.scrollIntoView({ block: 'center' });
              partsList?.querySelector('input')?.focus({ preventScroll: true });
            }
          }}>View the parts list</button>
          <a href="/contact">Contact us for help finding a part</a>
        </div>
      )}
    </section>
  );
}

export default function SchematicViewerPage({
  schematicId,
  initialPage,
  initialVariant,
  onBack,
  onPageChange,
  catalogItems,
  onSelectVariant,
  canonicalPath = '',
  pageTitle = '',
}) {
  const { status, detail, error } = useSchematicDetail(schematicId);
  const [activePartRef, setActivePartRef] = useState(null);
  const [selectedFromList, setSelectedFromList] = useState(false);
  const [partsOpen, setPartsOpen] = useState(false);
  const [focusedHotspotId, setFocusedHotspotId] = useState(null);
  const [selectedHotspotId, setSelectedHotspotId] = useState(null);
  const [focusRequest, setFocusRequest] = useState(0);

  function slugVariant(value) {
  return String(value || '').trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
}

function buildSchematicViewerTitle(toolTitle, variant, suppliedTitle = '') {
  const source = String(suppliedTitle || toolTitle || '').trim();
  const sku = String(variant?.sku || '').trim();
  const label = String(variant?.variant_label || variant?.label || '')
    .replace(/\s*\([^)]*\)\s*$/, '')
    .trim();
  let name = source
    .replace(/\s+Schematic\s*$/i, '')
    .replace(/\s+Parts(?:\s+Diagram)?\s*$/i, '')
    .replace(/\s*\((?:80|81)XXTT\)/gi, (match) => (sku ? '' : match));

  if (sku) {
    const escapedSku = sku.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    name = name.replace(new RegExp(`\\s*\\(?${escapedSku}\\)?`, 'gi'), ' ');
  }

  let displayLabel = label;
  if (displayLabel) {
    const labelMatch = displayLabel.match(/^(\d+(?:\.\d+)?)\s*(?:(?:["”])|(?:-?\s*inch(?:es)?))?\s*(.*)$/i);
    if (labelMatch) {
      const escapeRegExp = (value) => value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      const size = escapeRegExp(labelMatch[1]);
      const descriptorWords = labelMatch[2].replace(/[®™]/g, '').trim().split(/\s+/).filter(Boolean);
      const descriptor = `\\b${size}\\s*(?:(?:["”])|(?:-?\\s*inch(?:es)?))?\\s*`
        + descriptorWords.map(escapeRegExp).join('[®™\\s]*');
      name = name.replace(new RegExp(descriptor, 'gi'), ' ');
      if (!descriptorWords.length && labelMatch[2].trim()) displayLabel = labelMatch[2].trim();
      const isLengthOnly = /^\d+(?:\.\d+)?\s*-?\s*inch(?:es)?$/i.test(displayLabel);
      name = isLengthOnly && /handle\s+assembl(?:y|ies)/i.test(name)
        ? `${name} ${displayLabel}`.trim()
        : `${displayLabel} ${name}`.trim();
    } else {
      const escapedLabel = displayLabel.replace(/[®™]/g, '').trim().split(/\s+/)
        .map((word) => word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
      if (escapedLabel.length) {
        name = name.replace(new RegExp(`\\b${escapedLabel.join('[®™\\s]*')}\\b`, 'gi'), ' ');
      }
      name = `${name} - ${displayLabel}`.trim();
    }
  }

  name = name
    .replace(/\s*[-–—:]\s*(?=\()/g, ' ')
    .replace(/^\s*[-–—:]\s*/, '')
    .replace(/\s{2,}/g, ' ')
    .replace(/\s*\(\s*\)/g, '')
    .trim();

  if (sku) name = `${name} (${sku})`.trim();
  name = `${name} Parts`;
  return name.replace(/\s{2,}/g, ' ').trim();
}

function handleSelectPart(partRef, _anchor, hotspotId) {
    setSelectedFromList(false);
    setFocusedHotspotId(null);
    setSelectedHotspotId(hotspotId || null);
    setActivePartRef(partRef);
  }

  function handleCloseActivePart() {
    setActivePartRef(null);
    setSelectedHotspotId(null);
    setFocusedHotspotId(null);
    setSelectedFromList(false);
  }

  const variantNavigation = useMemo(() => {
    const shared = Array.isArray(detail?.variant_options)
      ? detail.variant_options
        .filter((item) => item?.key && item?.label)
        .map((item) => ({
          id: slugVariant(item.sku || item.key),
          apiKey: item.key,
          variant_label: item.label,
          sku: item.sku || '',
        }))
      : [];

    if (shared.length > 1) {
      return {
        mode: 'shared',
        items: sortVariants(shared),
        activeId: shared.find((item) => item.id === initialVariant || item.apiKey === initialVariant)?.id || shared[0].id,
      };
    }

    const familyId = detail?.family_id;
    if (!familyId || !Array.isArray(catalogItems)) {
      return { mode: 'schematic', items: [], activeId: schematicId };
    }
    const siblings = catalogItems.filter(
      (item) => item.family_id === familyId && item.variant_label,
    );
    return {
      mode: 'schematic',
      items: siblings.length > 1 ? sortVariants(siblings) : [],
      activeId: schematicId,
    };
  }, [detail, catalogItems, initialVariant, schematicId]);

  // Some published records contain a second legacy page row for each real
  // page. Those rows point to the same image and hotspot dataset, so keep the
  // first authoritative page only. This preserves genuinely different pages
  // while preventing dead duplicate tabs and incorrect page counts.
  const pages = useMemo(() => {
    const seen = new Set();
    return (detail?.pages || []).filter((page) => {
      const imageKey = page.source_checksum || page.url || '';
      const key = `${page.page_number || ''}::${imageKey}::${page.hotspot_dataset?.checksum || ''}`;
      if (!imageKey) return true;
      if (seen.has(key)) return false;
      seen.add(key);
      return true;
    });
  }, [detail]);
  // Some family records contain one diagram page per catalog size. In that
  // case the page tabs already are the variant selector; rendering the shared
  // variant pills as well creates two independent controls for the same four
  // diagrams. Match pages to variants by the explicit SKU printed in each
  // page label so other multi-page schematics keep their existing controls.
  const pageVariants = useMemo(() => {
    if (variantNavigation.mode !== 'shared' || pages.length < 2 || pages.length !== variantNavigation.items.length) return [];
    const matches = pages.map((page) => {
      const label = String(page.label || '').toLowerCase();
      return variantNavigation.items.find((item) => item.sku && label.includes(String(item.sku).toLowerCase())) || null;
    });
    const ids = matches.filter(Boolean).map((item) => item.id);
    return matches.every(Boolean) && new Set(ids).size === variantNavigation.items.length ? matches : [];
  }, [pages, variantNavigation]);
  const pagesRepresentVariants = pageVariants.length === pages.length && pages.length > 1;
  const activePage = useMemo(() => {
    if (pages.length === 0) return null;
    if (initialPage) {
      const byNumber = pages.find((p) => p.page_number === Number(initialPage));
      if (byNumber) return byNumber;
    }
    if (pagesRepresentVariants && initialVariant) {
      const variant = variantNavigation.items.find(
        (item) => item.id === initialVariant || item.apiKey === initialVariant || slugVariant(item.sku) === initialVariant,
      );
      const variantIndex = variant ? pageVariants.findIndex((item) => item?.id === variant.id) : -1;
      if (variantIndex >= 0) return pages[variantIndex];
    }
    return pages[0];
  }, [pages, initialPage, pagesRepresentVariants, initialVariant, pageVariants, variantNavigation.items]);
  const activePageVariant = pagesRepresentVariants
    ? pageVariants[pages.findIndex((page) => page.page_id === activePage?.page_id)] || null
    : null;

  // Hotspot occurrences carry the raw legacy label as `part_ref` (e.g.
  // `AH 7-2.5"`) while resolved parts carry an already-slugged `part_ref`
  // (e.g. `ah7-25`) — compare normalized forms or every click resolves to
  // no part and the dialog silently never opens.
  const activePart = activePartRef
    ? (detail?.parts || []).find(
      (p) => normalizePartRef(p.part_ref) === normalizePartRef(activePartRef),
    ) || null
    : null;

  function handleSelectPage(pageId) {
    const page = pages.find((p) => p.page_id === pageId);
    if (page) {
      setActivePartRef(null);
      setSelectedFromList(false);
      setFocusedHotspotId(null);
      setSelectedHotspotId(null);
      setPartsOpen(false);
      const variant = pagesRepresentVariants
        ? pageVariants[pages.findIndex((item) => item.page_id === page.page_id)]
        : null;
      onPageChange(page.page_number, variant?.sku || '');
    }
  }

  // The navigator never navigates across schematic pages. A selected row
  // explicitly targets one occurrence belonging to the currently active page.
  function handleSelectFromList(partRef, hotspotId) {
    setPartsOpen(false);
    setSelectedFromList(true);
    setActivePartRef(partRef);
    setFocusedHotspotId(hotspotId || null);
    setSelectedHotspotId(hotspotId || null);
    setFocusRequest((request) => request + 1);
  }

  const activeOccurrences = Array.isArray(activePage?.hotspot_dataset?.occurrences)
    ? activePage.hotspot_dataset.occurrences
    : [];
  const activePartRefs = new Set((activePage?.part_refs || activeOccurrences.map((spot) => spot.part_ref)).map(normalizePartRef));
  // Explicit page BOM membership includes reference-only entries. Legacy API
  // responses remain scoped to current-page hotspot occurrences.
  const pageParts = (detail?.parts || []).filter((part) => activePartRefs.has(normalizePartRef(part.part_ref)));

  if (status === 'loading') {
    return (
      <div className="dtb-schematic-viewer dtb-schematic-viewer--loading" aria-busy="true" aria-live="polite">
        <div className="dtb-schematic-viewer__toolbar-skeleton" aria-hidden="true" />
        <div className="dtb-schematic-diagram-skeleton" aria-hidden="true" />
        <div className="dtb-schematic-loader" role="status" aria-label="Loading schematic">
          <span className="dtb-schematic-loader__spinner" aria-hidden="true" />
          <span className="dtb-schematic-loader__label">Preparing your schematic</span>
        </div>
      </div>
    );
  }

  if (status === 'not_found') {
    return (
      <div className="dtb-schematic-viewer">
        <SchematicHeader title="Schematic not found" onBack={onBack} />
        <p className="dtb-schematics-status" role="status">
          This schematic isn't published, or the link is out of date.
        </p>
      </div>
    );
  }

  if (status === 'error') {
    return (
      <div className="dtb-schematic-viewer">
        <SchematicHeader title="Schematic" onBack={onBack} />
        <p className="dtb-schematics-status dtb-schematics-status--error" role="alert">
          <AlertTriangle size={18} aria-hidden="true" /> {error || 'This schematic could not be loaded.'}
        </p>
      </div>
    );
  }

  if (!detail) return null;

  // Also guard direct or bookmarked URLs while this brand is suppressed.
  if (canonicalizeSchematicBrandId(detail.brand?.id || '') === 'asgard') {
    return (
      <div className="dtb-schematic-viewer">
        <SchematicHeader title="Schematic temporarily unavailable" onBack={onBack} />
        <p className="dtb-schematics-status" role="status">
          This brand’s schematics are temporarily unavailable. Please check back soon.
        </p>
      </div>
    );
  }

  const brandId = canonicalizeSchematicBrandId(detail.brand?.id || '');
  const brandName = humanizeLabel(detail.brand?.name, brandId);
  const toolSlug = getSchematicToolSlug(detail.id, brandId) || detail.id;
  const toolName = detail.title || humanizeLabel(toolSlug, toolSlug);
  const activeVariant = activePageVariant || variantNavigation.items.find(
    (item) => String(item.id) === String(variantNavigation.activeId),
  ) || null;
  const isColumbiaPredatorTaper = brandId === 'columbia'
    && /predator.*taper|taper.*predator/i.test(`${detail.id} ${toolName}`);
  const customerPageName = isColumbiaPredatorTaper
    ? (Number(activePage?.page_number) === 1 ? 'Predator Taper Body' : 'Predator Taper Head')
    : '';
  const viewerTitle = buildSchematicViewerTitle(
    toolName,
    activeVariant,
    customerPageName ? `${customerPageName} Parts` : pageTitle,
  );
  const title = `${buildSchematicSeoTitle(brandName, viewerTitle)} | Drywall Toolbox`;
  const variantToolName = viewerTitle.replace(/\s+Parts$/i, '');
  const description = buildSchematicSeoDescription(brandName, variantToolName);
  const canonical = canonicalPath
    || buildToolPartsPath(detail.id, brandId, activePage?.page_number || 1, detail.pages, detail.category?.id)
    || `/parts/schematics/${encodeURIComponent(brandId)}/${encodeURIComponent(toolSlug)}`;

  return (
    <>
    <div className="dtb-schematic-viewer">
      <SEOHead
        title={title}
        description={description}
        canonical={canonical}
        noindex={typeof window !== 'undefined' && Boolean(window.location.search)}
        schema={buildBreadcrumbSchema([
          { name: 'Home', path: '/' },
          { name: 'Replacement Parts', path: '/parts' },
          { name: brandName, path: `/parts/${encodeURIComponent(getPartsBrandSlug(brandId))}` },
          { name: viewerTitle || `${brandName} ${toolName}`, path: canonical },
        ])}
      />
      <div className="dtb-schematic-viewer__toolbar">
        <SchematicHeader
          title={viewerTitle}
          brandName={brandName}
          categoryName={humanizeLabel(detail.category?.name, detail.category?.id)}
          onBack={() => onBack(detail.brand?.id, detail.category?.id)}
        />
        {!pagesRepresentVariants && (
          <SchematicVariantPills
            variants={variantNavigation.items}
            activeVariantId={variantNavigation.activeId}
            onSelectVariant={(id) => onSelectVariant({ type: variantNavigation.mode, id })}
          />
        )}
      </div>

      {pages.length === 0 ? (
        <p className="dtb-schematics-status" role="status">This schematic doesn't have any pages yet.</p>
      ) : (
        <>
          <SchematicPageTabs
            pages={pages}
            activePageId={activePage?.page_id}
            schematicId={detail.id}
            onSelectPage={handleSelectPage}
          />
          <div className="dtb-schematic-workspace">
            <DiagramViewer
              page={activePage}
              parts={detail.parts}
              schematicContext={{
                id: detail.id,
                title: detail.title,
                brand: detail.brand?.name || detail.brand?.id || '',
                category: detail.category?.name || detail.category?.id || '',
                variant: variantNavigation.activeId || '',
              }}
              onSelectPart={handleSelectPart}
              activePart={activePart}
              onCloseActivePart={handleCloseActivePart}
              activePartRef={activePartRef}
              focusedHotspotId={focusedHotspotId}
              selectedHotspotId={selectedHotspotId}
              focusRequest={focusRequest}
              selectedFromList={selectedFromList}
              partsTrigger={(
                <button id="dtb-schematic-parts-trigger" type="button" className="dtb-schematic-parts-trigger" aria-expanded={partsOpen} aria-controls="dtb-schematic-parts" onClick={() => { handleCloseActivePart(); setPartsOpen(true); }}>
                  All parts <span>{pageParts.length}</span>
                </button>
              )}
            />
            <SchematicPartsNavigator
              parts={pageParts}
              occurrences={activeOccurrences}
              activePage={activePage}
              activePartRef={activePartRef}
              focusedHotspotId={selectedHotspotId}
              open={partsOpen}
              onClose={() => setPartsOpen(false)}
              onSelect={handleSelectFromList}
            />
          </div>
        </>
      )}
      {pages.length > 0 && !activePart && (
        <button
          type="button"
          className="dtb-schematic-catalog-jump"
          aria-label="Scroll to available parts"
          onClick={() => {
            const target = document.getElementById('dtb-schematic-linked-catalog');
            if (!target) return;
            const reduceMotion = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
            target.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
          }}
        >
          <ChevronDown size={20} strokeWidth={2.4} aria-hidden="true" />
        </button>
      )}
    </div>
    <LinkedPartsCatalog
      key={`${detail?.id || ''}:${activePage?.page_number || initialPage || 1}`}
      schematic={detail}
      activePage={activePage}
      pageTitle={`${brandName} ${variantToolName} Parts`}
    />
    </>
  );
}
