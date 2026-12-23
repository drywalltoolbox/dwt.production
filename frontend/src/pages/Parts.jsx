import { useMemo } from 'react';
import { Navigate, useLocation, useParams } from 'react-router-dom';
import SchematicsPage from './SchematicsPage.jsx';
import ProductsCatalogPlatform from './ProductsCatalogPlatform.jsx';
import InteriorPageHero from '../components/shared/InteriorPageHero.jsx';
import { getBrandLogo } from '../utils/brandAssets.js';
import { brandToSlug, canonicalBrandLabel, parseCatalogQuery } from '../utils/catalogUrlState.js';
import { SCHEMATIC_BRANDS, buildSchematicDetailPath, canonicalizeSchematicBrandId } from '../data/schematicBrands.js';
import { isHiddenStorefrontBrand } from '../utils/storefrontBrandVisibility.js';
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
  const { brandSlug = '' } = useParams();
  const searchParams = useMemo(() => new URLSearchParams(location.search), [location.search]);
  const hasLegacySchematicQuery = ['schematic_brand', 'schematic_category', 'schematic'].some((key) => searchParams.has(key));
  const hasCatalogRouteState = Boolean(location.search || brandSlug);
  const query = useMemo(
    () => parseCatalogQuery(new URLSearchParams(location.search), { basePath: '/parts', brandSlug }),
    [location.search, brandSlug],
  );

  if (isHiddenStorefrontBrand(brandSlug)) return <Navigate to="/parts" replace />;

  const isAllPartsSelection = searchParams.get('all') === '1';
  const isLegacyInteractiveCatalogRoute = location.pathname.startsWith('/parts/brands/')
    && (Boolean(location.search) || location.pathname.includes('/categories/'));
  if (hasLegacySchematicQuery && location.pathname === '/parts') {
    const rawBrand = searchParams.get('schematic_brand') || '';
    const canonicalBrandId = canonicalizeSchematicBrandId(rawBrand);
    const schematicBrand = SCHEMATIC_BRANDS.find((item) => item.id === canonicalBrandId);
    const brandPath = brandToSlug(schematicBrand?.name || rawBrand);
    const schematicId = searchParams.get('schematic') || '';
    if (schematicId) {
      const target = buildSchematicDetailPath(schematicId, rawBrand || undefined, searchParams.get('variant') || '');
      if (target) return <Navigate to={{ pathname: target, search: searchParams.get('page') ? `?page=${encodeURIComponent(searchParams.get('page'))}` : '' }} replace />;
    }
    if (brandPath) {
      const category = searchParams.get('schematic_category');
      const target = `/parts/brands/${encodeURIComponent(brandPath)}${category ? `/categories/${encodeURIComponent(category)}` : ''}`;
      return <Navigate to={target} replace />;
    }
  }
  const legacyBrand = location.pathname === '/parts' ? searchParams.get('brand') : null;
  if (legacyBrand && !legacyBrand.includes(',') && !isAllPartsSelection) {
    const canonicalBrandId = canonicalizeSchematicBrandId(legacyBrand);
    const schematicBrand = SCHEMATIC_BRANDS.find((item) => item.id === canonicalBrandId);
    const canonicalSlug = brandToSlug(schematicBrand?.name || legacyBrand);
    if (canonicalSlug) {
      const legacyCategory = searchParams.get('category');
      const target = `/parts/brands/${encodeURIComponent(canonicalSlug)}${legacyCategory ? `/categories/${encodeURIComponent(legacyCategory)}` : ''}`;
      return <Navigate to={target} replace />;
    }
  }

  if (isLegacyInteractiveCatalogRoute) {
    return <ProductsCatalogPlatform title="Parts" isPartsFilter={1} />;
  }

  if (brandSlug || !hasCatalogRouteState) return <SchematicsPage />;

  return (
    <div className="dtb-parts-page">
      <PartsHero brand={query.brands?.[0] || ''} />
      <ProductsCatalogPlatform title="Parts" isPartsFilter={1} />
    </div>
  );
}
