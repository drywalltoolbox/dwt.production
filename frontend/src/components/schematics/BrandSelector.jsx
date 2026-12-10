/**
 * frontend/src/components/schematics/BrandSelector.jsx
 *
 * Schematics owns its brand data/count semantics; shared selector primitives
 * own the cross-storefront brand-card presentation and responsive geometry.
 */
import { Link } from 'react-router-dom';
import { useCatalogFacets } from '../../hooks/useCatalogFacets.js';
import { useStorefrontNavigation } from '../../hooks/useStorefrontNavigation.js';
import { dedupeCatalogBrandEntries } from '../../utils/catalogFacets.js';
import { brandToSlug, canonicalBrandLabel } from '../../utils/catalogUrlState.js';
import { resolveBrandLogo, resolveProductBrandLogo } from '../../utils/brandLogoAssets.js';
import { resolveFeaturedBrandPresentation } from '../../utils/brandSelectorPresentation.js';
import { SelectorGrid } from '../selectors/SelectorCards.jsx';
import '../../styles/selector-cards.css';
import '../catalog/products-selector.css';

export function resolveSchematicBrandLogo(name) {
  return resolveBrandLogo(name) || null;
}

export function SchematicBrandLogo({ brand, className = '' }) {
  const name = brand?.name || brand?.id || 'Brand';
  const logo = resolveBrandLogo(brand || name);

  if (!logo) return null;

  return (
    <img
      src={logo}
      alt={`${name} logo`}
      className={className}
      loading="eager"
      decoding="async"
    />
  );
}

function normalizePartsBrand(raw = {}) {
  const label = canonicalBrandLabel(raw.label || raw.name || raw.key || raw.slug || '');
  const slug = brandToSlug(label);
  return label && slug ? { label, slug, count: Number(raw.productCount ?? raw.count ?? 0) } : null;
}

function UnifiedBrandCard({ brand }) {
  const presentation = resolveFeaturedBrandPresentation(brand, { includeSchematicOnly: true });
  const logo = presentation?.logo || resolveProductBrandLogo(brand) || resolveBrandLogo(brand);
  const hasSchematics = brand.schematicCount > 0;
  const cardStyle = { ...(presentation?.cardStyle || {}) };
  delete cardStyle.padding;

  return (
    <article
      className={`dtb-selector-card dtb-selector-card--brand dtb-schematics-brand-card${presentation?.className ? ` ${presentation.className}` : ''}`}
      style={cardStyle}
    >
      {logo && (
        <img
          src={logo}
          alt=""
          className="dtb-selector-card__brand-logo"
          width={presentation?.logoWidth}
          height={presentation?.logoHeight}
          style={presentation?.logoStyle}
          loading="lazy"
          decoding="async"
        />
      )}
      <h2 className="dtb-selector-card__title">{brand.label}</h2>
      <p className="dtb-schematics-brand-card__meta">
        {hasSchematics
          ? `${brand.schematicCount} ${brand.schematicCount === 1 ? 'tool diagram' : 'tool diagrams'}`
          : brand.schematicStatus === 'loading'
            ? 'Loading published diagrams…'
            : brand.schematicStatus === 'error'
              ? 'Diagrams are unavailable right now'
              : 'No published diagrams'}
      </p>
      <div className="dtb-schematics-brand-card__actions">
        {hasSchematics ? (
          <Link
            className="dtb-schematics-brand-card__action dtb-schematics-brand-card__action--schematics"
            to={`/parts?schematic_brand=${encodeURIComponent(brand.schematicBrandId)}`}
            aria-label={`Browse ${brand.label} schematics`}
          >
            Browse Schematics
          </Link>
        ) : (
          <span className="dtb-schematics-brand-card__unavailable">
            {brand.schematicStatus === 'loading' ? 'Diagrams loading' : 'Browse parts below'}
          </span>
        )}
        {brand.hasParts && (
          <Link
            className="dtb-schematics-brand-card__action dtb-schematics-brand-card__action--parts"
            to={`/parts/brands/${encodeURIComponent(brand.slug)}`}
            aria-label={`All ${brand.label} replacement parts`}
          >
            All Parts
          </Link>
        )}
      </div>
    </article>
  );
}

export default function BrandSelector({ brands, schematicStatus = 'success' }) {
  const { facets } = useCatalogFacets({ isParts: 1 });
  const { navigation } = useStorefrontNavigation();
  const rawPartsBrands = Array.isArray(facets?.brands)
    ? facets.brands
    : (navigation?.parts?.brands || []);
  const partsBrands = dedupeCatalogBrandEntries(rawPartsBrands)
    .map(normalizePartsBrand)
    .filter(Boolean);

  const brandMap = new Map();
  brands.forEach((brand) => {
    const label = canonicalBrandLabel(brand.name || brand.id);
    const slug = brandToSlug(label);
    if (!slug) return;
    brandMap.set(slug, {
      label,
      slug,
      schematicBrandId: brand.id,
      schematicCount: Number(brand.count || 0),
      hasParts: false,
    });
  });
  partsBrands.forEach((brand) => {
    const existing = brandMap.get(brand.slug);
    brandMap.set(brand.slug, {
      ...existing,
      label: existing?.label || brand.label,
      slug: brand.slug,
      hasParts: true,
    });
  });
  const unifiedBrands = Array.from(brandMap.values())
    .sort((a, b) => a.label.localeCompare(b.label));

  if (unifiedBrands.length === 0) {
    return (
      <div className="dtb-schematics-empty" role="status">
        <p>No replacement-part brands are available right now.</p>
      </div>
    );
  }

  return (
    <div className="products-brand-selector dtb-unified-parts-brand-selector">
      <SelectorGrid
        variant="brands"
        className="products-brand-grid dtb-unified-parts-brand-grid"
        ariaBusy={!facets && !navigation}
      >
        {unifiedBrands.map((brand) => <UnifiedBrandCard key={brand.slug} brand={{ ...brand, schematicStatus }} />)}
      </SelectorGrid>
      <div className="dtb-unified-parts-brand-selector__all">
        <Link to="/parts?all=1">Browse all replacement parts</Link>
      </div>
    </div>
  );
}
