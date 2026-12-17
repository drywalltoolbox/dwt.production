/**
 * Brand selector for the Replacement Parts landing page.
 * Uses the shared branded tile treatment from /products/brands while keeping
 * replacement-parts navigation on its dedicated brand-hub URLs.
 */
import { resolveBrandLogo } from '../../utils/brandLogoAssets.js';
import { resolveFeaturedBrandPresentation } from '../../utils/brandSelectorPresentation.js';
import { getPartsBrandSlug, isPartsBrandHidden } from '../../data/schematicBrands.js';
import { BrandSelectorCard, SelectorGrid } from '../selectors/SelectorCards.jsx';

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

function PartsBrandCard({ brand }) {
  const presentation = resolveFeaturedBrandPresentation(brand, { includeSchematicOnly: true });
  const logo = presentation?.logo || resolveBrandLogo(brand);
  const slug = getPartsBrandSlug(brand.id);

  if (!slug) return null;

  return (
    <BrandSelectorCard
      name={`${brand.name} Parts`}
      to={`/parts/${encodeURIComponent(slug)}`}
      logo={logo}
      className={presentation?.className || ''}
      style={presentation?.cardStyle}
      logoStyle={presentation?.logoStyle}
      logoWidth={presentation?.logoWidth}
      logoHeight={presentation?.logoHeight}
    />
  );
}

export default function BrandSelector({ brands = [], status = 'success' }) {
  const unifiedBrands = [...brands]
    .filter((brand) => getPartsBrandSlug(brand.id) && !isPartsBrandHidden(brand.id))
    .sort((a, b) => a.name.localeCompare(b.name));
  const statusMessage = status === 'loading'
    ? 'Loading parts brands…'
    : status === 'error'
      ? 'Parts brands could not be loaded. Please try again shortly.'
      : status === 'empty'
        ? 'No parts brands are available right now.'
        : '';

  return (
    <div className="dtb-parts-landing">
      {statusMessage && (
        <p className="dtb-schematics-status" role={status === 'error' ? 'alert' : 'status'} aria-live="polite">{statusMessage}</p>
      )}
      <nav aria-label="Shop replacement parts by brand">
        <SelectorGrid
          variant="parts-brands"
          className="dtb-parts-brand-grid"
          ariaBusy={status === 'loading'}
        >
          {unifiedBrands.map((brand) => <PartsBrandCard key={brand.id} brand={brand} />)}
        </SelectorGrid>
      </nav>
    </div>
  );
}
