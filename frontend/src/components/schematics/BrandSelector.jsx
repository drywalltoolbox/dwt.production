/**
 * frontend/src/components/schematics/BrandSelector.jsx
 *
 * Replacement Parts brand cards route directly to each brand's parts catalog.
 * Schematic discovery remains available through the separate schematic flow.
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
  return label && slug ? { label, slug } : null;
}

function UnifiedBrandCard({ brand }) {
  const presentation = resolveFeaturedBrandPresentation(brand);
  const logo = presentation?.logo || resolveProductBrandLogo(brand) || resolveBrandLogo(brand);

  return (
    <Link
      className={`dtb-selector-card dtb-selector-card--brand dtb-schematics-brand-card${presentation?.className ? ` ${presentation.className}` : ''}`}
      to={`/parts/brands/${encodeURIComponent(brand.slug)}`}
      aria-label={`Shop ${brand.label} replacement parts`}
      style={presentation?.cardStyle}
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
      <span className="dtb-selector-card__title dtb-selector-card__title--visually-hidden">{brand.label}</span>
    </Link>
  );
}

export default function BrandSelector() {
  const { facets, loading: facetsLoading, error: facetsError } = useCatalogFacets({ isParts: 1 });
  const { navigation, loading: navigationLoading, error: navigationError } = useStorefrontNavigation();
  const facetBrands = Array.isArray(facets?.brands) ? facets.brands : null;
  const rawPartsBrands = facetBrands?.length
    ? facetBrands
    : (navigation?.parts?.brands || facetBrands || []);
  const partsBrands = dedupeCatalogBrandEntries(rawPartsBrands)
    .map(normalizePartsBrand)
    .filter(Boolean);
  const unifiedBrands = partsBrands
    .sort((a, b) => a.label.localeCompare(b.label));

  if (unifiedBrands.length === 0) {
    if (facetsLoading || navigationLoading) {
      return (
        <div className="dtb-schematics-empty" role="status" aria-live="polite">
          <p>Loading replacement part brands…</p>
        </div>
      );
    }

    if (facetsError || navigationError) {
      return (
        <div className="dtb-schematics-empty" role="alert">
          <p>Replacement part brands could not be loaded. Please try again shortly.</p>
        </div>
      );
    }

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
        {unifiedBrands.map((brand) => <UnifiedBrandCard key={brand.slug} brand={brand} />)}
      </SelectorGrid>
      <div className="dtb-unified-parts-brand-selector__all">
        <Link to="/parts?all=1">Browse all replacement parts</Link>
      </div>
    </div>
  );
}
