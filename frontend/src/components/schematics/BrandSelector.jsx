/**
 * frontend/src/components/schematics/BrandSelector.jsx
 *
 * Replacement Parts brand cards lead into each brand's published schematic flow.
 */
import { Link } from 'react-router-dom';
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

function UnifiedBrandCard({ brand }) {
  const presentation = resolveFeaturedBrandPresentation(brand);
  const logo = presentation?.logo || resolveProductBrandLogo(brand) || resolveBrandLogo(brand);

  return (
    <Link
      className={`dtb-selector-card dtb-selector-card--brand dtb-schematics-brand-card${presentation?.className ? ` ${presentation.className}` : ''}`}
      to={`/parts?schematic_brand=${encodeURIComponent(brand.id)}`}
      aria-label={`Browse ${brand.name} tool schematics and replacement parts`}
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
      <span className="dtb-selector-card__title dtb-selector-card__title--visually-hidden">{brand.name}</span>
    </Link>
  );
}

export default function BrandSelector({ brands = [], status = 'success' }) {
  const unifiedBrands = [...brands].sort((a, b) => a.name.localeCompare(b.name));
  const statusMessage = status === 'loading'
    ? 'Loading published tool diagrams…'
    : status === 'error'
      ? 'Tool schematics could not be loaded. Please try again shortly.'
      : status === 'empty'
        ? 'No tool schematic brands are published right now.'
        : '';

  return (
    <div className="products-brand-selector dtb-unified-parts-brand-selector">
      {statusMessage && (
        <p className="dtb-schematics-status" role={status === 'error' ? 'alert' : 'status'} aria-live="polite">
          {statusMessage}
        </p>
      )}
      <SelectorGrid
        variant="brands"
        className="products-brand-grid dtb-unified-parts-brand-grid"
        ariaBusy={status === 'loading'}
      >
        <Link
          className="dtb-selector-card dtb-selector-card--brand dtb-selector-card--all-products"
          to="/parts?all=1"
          aria-label="Shop all replacement parts"
        >
          <span className="dtb-selector-card__title">All Parts</span>
        </Link>
        {unifiedBrands.map((brand) => <UnifiedBrandCard key={brand.id} brand={brand} />)}
      </SelectorGrid>
    </div>
  );
}
