import { useMemo } from 'react';
import { Navigate, useLocation, useParams } from 'react-router-dom';
import SchematicsPage from './SchematicsPage.jsx';
import ProductsCatalogPlatform from './ProductsCatalogPlatform.jsx';
import InteriorPageHero from '../components/shared/InteriorPageHero.jsx';
import { getBrandLogo } from '../utils/brandAssets.js';
import { brandToSlug, canonicalBrandLabel, parseCatalogQuery } from '../utils/catalogUrlState.js';
import { canonicalizeSchematicBrandId, SCHEMATIC_BRANDS } from '../data/schematicBrands.js';
import './parts.css';

function PartsHero({ brand = '' }) {
  const brandLabel = brand ? canonicalBrandLabel(brand) : '';
  const brandLogo = brandLabel ? getBrandLogo(brandLabel) || getBrandLogo(brand) : '';
  return (
    <InteriorPageHero
      id="dtb-parts-hero-title"
      title={brandLabel ? `${brandLabel} Replacement Parts` : 'All Replacement Parts'}
      description={brandLabel
        ? `Browse replacement parts for ${brandLabel}. Use a model diagram to confirm the part number and fit before ordering.`
        : 'Browse the complete parts catalog by name, manufacturer, or part number.'}
      breadcrumbs={brandLabel
        ? [{ label: 'Home', path: '/' }, { label: 'Replacement Parts', path: '/parts' }, { label: brandLabel }]
        : [{ label: 'Home', path: '/' }, { label: 'Replacement Parts' }]}
      brandLogo={brandLogo}
      brandLabel={brandLabel}
    />
  );
}

export default function Parts() {
  const location = useLocation();
  const { brandSlug = '', categorySlug = '' } = useParams();
  const searchParams = useMemo(() => new URLSearchParams(location.search), [location.search]);
  const hasSchematicRouteState = location.pathname.startsWith('/parts/schematics/')
    || ['schematic_brand', 'schematic_category', 'schematic'].some((key) => searchParams.has(key));
  const hasCatalogRouteState = Boolean(location.search || brandSlug);
  const query = useMemo(
    () => parseCatalogQuery(new URLSearchParams(location.search), { basePath: '/parts', brandSlug }),
    [location.search, brandSlug],
  );

  const canonicalRouteBrand = brandSlug ? brandToSlug(brandSlug) : '';
  const isAllPartsSelection = searchParams.get('all') === '1';
  if (brandSlug && canonicalRouteBrand && canonicalRouteBrand !== brandSlug) {
    return <Navigate to={{ pathname: `/parts/brands/${encodeURIComponent(canonicalRouteBrand)}`, search: location.search }} replace />;
  }

  if (brandSlug && !isAllPartsSelection) {
    const schematicBrandId = canonicalizeSchematicBrandId(brandSlug);
    if (SCHEMATIC_BRANDS.some((brand) => brand.id === schematicBrandId)) {
      const params = new URLSearchParams({ schematic_brand: schematicBrandId });
      if (categorySlug) params.set('schematic_category', categorySlug);
      return <Navigate to={{ pathname: '/parts', search: `?${params}` }} replace />;
    }
  }

  const legacyBrand = location.pathname === '/parts' ? searchParams.get('brand') : null;
  if (legacyBrand && !legacyBrand.includes(',') && !isAllPartsSelection) {
    const canonicalSlug = brandToSlug(legacyBrand);
    if (canonicalSlug) {
      const remaining = new URLSearchParams(location.search);
      remaining.delete('brand');
      return <Navigate to={{ pathname: `/parts/brands/${encodeURIComponent(canonicalSlug)}`, search: remaining.toString() ? `?${remaining}` : '' }} replace />;
    }
  }

  if (hasSchematicRouteState || !hasCatalogRouteState) return <SchematicsPage />;

  return (
    <div className="dtb-parts-page">
      <PartsHero brand={query.brands?.[0] || ''} />
      <ProductsCatalogPlatform title="Parts" isPartsFilter={1} />
    </div>
  );
}
