/**
 * Brand selector for the Replacement Parts landing page.
 * Keeps the original compact horizontal brand cards while linking each card
 * to its canonical, production parts hub.
 */
import { Link } from 'react-router-dom';
import { resolveBrandLogo, resolveProductBrandLogo } from '../../utils/brandLogoAssets.js';
import { resolveFeaturedBrandPresentation } from '../../utils/brandSelectorPresentation.js';
import { getPartsBrandSlug } from '../../data/schematicBrands.js';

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
  const presentation = resolveFeaturedBrandPresentation(brand);
  const logo = presentation?.logo || resolveProductBrandLogo(brand) || resolveBrandLogo(brand);
  const slug = getPartsBrandSlug(brand.id);

  return (
    <Link
      className="dtb-parts-brand-card"
      to={slug ? `/parts/${encodeURIComponent(slug)}` : '/parts'}
      aria-label={`Browse ${brand.name} replacement parts and schematics`}
    >
      {logo ? (
        <img
          src={logo}
          alt=""
          className="dtb-parts-brand-card__logo"
          width={presentation?.logoWidth}
          height={presentation?.logoHeight}
          loading="lazy"
          decoding="async"
        />
      ) : (
        <span className="dtb-parts-brand-card__fallback" aria-hidden="true">{brand.name.slice(0, 1)}</span>
      )}
      <span className="dtb-parts-brand-card__name">{brand.name} Parts</span>
      <span className="dtb-parts-brand-card__arrow" aria-hidden="true">→</span>
    </Link>
  );
}

export default function BrandSelector({ brands = [], status = 'success' }) {
  const unifiedBrands = [...brands].sort((a, b) => a.name.localeCompare(b.name));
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
      <nav className="dtb-parts-brand-grid" aria-label="Shop replacement parts by brand" aria-busy={status === 'loading' ? 'true' : undefined}>
        {unifiedBrands.map((brand) => <PartsBrandCard key={brand.id} brand={brand} />)}
      </nav>
    </div>
  );
}
