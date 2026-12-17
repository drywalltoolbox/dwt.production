/**
 * URL state for the schematic catalog and canonical, shareable detail routes.
 *
 * Canonical family: /parts/schematics/{brand}/{tool}
 * Shareable variant: /parts/schematics/{brand}/{tool}/{sku-slug}
 * Legacy query links remain readable and are promoted to the path form.
 */
import { useCallback, useEffect, useMemo } from 'react';
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom';
import {
  SCHEMATIC_BRANDS,
  buildSchematicDetailPath,
  canonicalizeSchematicBrandId,
  getSchematicIdFromRoute,
  getSchematicIdPrefix,
  getSchematicToolSlug,
} from '../data/schematicBrands.js';
import { brandToSlug } from '../utils/catalogUrlState.js';

function slug(value) {
  return String(value || '').trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
}

function splitSchematicId(schematicId, explicitBrandId) {
  const id = String(schematicId || '').trim().toLowerCase();
  const candidates = [...SCHEMATIC_BRANDS].sort(
    (a, b) => getSchematicIdPrefix(b.id).length - getSchematicIdPrefix(a.id).length,
  );
  const brand = explicitBrandId
    ? canonicalizeSchematicBrandId(explicitBrandId)
    : candidates.find((item) => getSchematicToolSlug(id, item.id) !== null)?.id;
  if (!brand) return null;
  const toolSlug = getSchematicToolSlug(id, brand);
  return toolSlug ? { brandId: brand, toolSlug } : null;
}

export function useSchematicRouteState() {
  const [searchParams] = useSearchParams();
  const location = useLocation();
  const navigate = useNavigate();
  const match = location.pathname.match(/^\/parts\/schematics\/([^/]+)\/([^/]+)(?:\/([^/]+))?\/?$/);
  const browseMatch = location.pathname.match(/^\/parts\/brands\/([^/]+)(?:\/categories\/([^/]+))?\/?$/);
  const browseRawSlug = browseMatch ? decodeURIComponent(browseMatch[1]).toLowerCase() : null;
  const browseBrandId = browseRawSlug ? canonicalizeSchematicBrandId(browseRawSlug) : null;
  const browseBrand = browseBrandId ? SCHEMATIC_BRANDS.find((item) => item.id === browseBrandId) : null;
  const canonicalBrowseSlug = browseBrand ? brandToSlug(browseBrand.name) : '';
  const rawPathBrand = match ? decodeURIComponent(match[1]).toLowerCase() : null;
  const pathBrand = match ? canonicalizeSchematicBrandId(rawPathBrand) : null;
  const pathTool = match ? decodeURIComponent(match[2]).toLowerCase() : null;
  const routeBrandId = browseBrandId || searchParams.get('schematic_brand') || null;
  const querySchematicId = searchParams.get('schematic') || null;
  const pathSchematicId = match ? getSchematicIdFromRoute(pathBrand, pathTool) : null;
  const schematicId = match ? pathSchematicId : querySchematicId;
  const routeParts = match
    ? splitSchematicId(pathSchematicId, pathBrand)
    : splitSchematicId(querySchematicId, routeBrandId);
  const brandId = routeParts?.brandId || (routeBrandId ? canonicalizeSchematicBrandId(routeBrandId) : null);
  const categoryId = browseMatch?.[2]
    ? decodeURIComponent(browseMatch[2])
    : searchParams.get('schematic_category') || null;
  const pageParam = searchParams.get('page');
  const page = pageParam ? Number(pageParam) : null;
  const variant = match?.[3] ? slug(decodeURIComponent(match[3])) : searchParams.get('variant') || null;
  const view = schematicId ? 'viewer' : 'catalog';

  useEffect(() => {
    if (browseMatch && canonicalBrowseSlug && browseRawSlug !== canonicalBrowseSlug) {
      const categorySuffix = browseMatch[2] ? `/categories/${encodeURIComponent(decodeURIComponent(browseMatch[2]))}` : '';
      navigate(`/parts/brands/${encodeURIComponent(canonicalBrowseSlug)}${categorySuffix}`, { replace: true });
      return;
    }
    if (match && pathBrand && (rawPathBrand !== pathBrand || pathTool !== routeParts?.toolSlug)) {
      const next = buildSchematicDetailPath(schematicId, pathBrand, match[3]);
      if (next) navigate({ pathname: next, search: location.search }, { replace: true });
      return;
    }
    if (!match && querySchematicId && routeParts) {
      const next = buildSchematicDetailPath(querySchematicId, routeParts.brandId, searchParams.get('variant'));
      if (next) {
        const params = new URLSearchParams();
        if (page) params.set('page', String(page));
        navigate({ pathname: next, search: params.toString() ? `?${params}` : '' }, { replace: true });
      }
    }
  }, [browseMatch, browseRawSlug, canonicalBrowseSlug, match, rawPathBrand, pathTool, pathBrand, schematicId, navigate, location.search, querySchematicId, routeParts, page, searchParams]);

  const goToCatalogRoot = useCallback(() => navigate('/parts'), [navigate]);
  const goToBrand = useCallback((nextBrandId) => {
    const brandId = canonicalizeSchematicBrandId(nextBrandId);
    const brand = SCHEMATIC_BRANDS.find((item) => item.id === brandId);
    const brandPath = brandToSlug(brand?.name || '');
    if (brandPath) navigate(`/parts/brands/${encodeURIComponent(brandPath)}`);
  }, [navigate]);
  const goToCategory = useCallback((nextBrandId, nextCategoryId) => {
    const brandId = canonicalizeSchematicBrandId(nextBrandId);
    const brand = SCHEMATIC_BRANDS.find((item) => item.id === brandId);
    const brandPath = brandToSlug(brand?.name || '');
    if (brandPath && nextCategoryId) {
      navigate(`/parts/brands/${encodeURIComponent(brandPath)}/categories/${encodeURIComponent(nextCategoryId)}`);
    } else if (brandPath) {
      navigate(`/parts/brands/${encodeURIComponent(brandPath)}`);
    }
  }, [navigate]);
  const goToSchematic = useCallback((nextSchematicId, nextPage, nextBrandId) => {
    const next = buildSchematicDetailPath(nextSchematicId, nextBrandId);
    if (!next) return;
    const params = new URLSearchParams();
    if (nextPage) params.set('page', String(nextPage));
    navigate({ pathname: next, search: params.toString() ? `?${params}` : '' });
  }, [navigate]);
  const setPage = useCallback((nextPage, nextVariantSku = '') => {
    const params = new URLSearchParams(searchParams);
    if (nextPage) params.set('page', String(nextPage));
    else params.delete('page');
    if (nextVariantSku) params.delete('variant');
    const nextPath = nextVariantSku && routeParts
      ? buildSchematicDetailPath(schematicId, routeParts.brandId, nextVariantSku)
      : location.pathname;
    navigate({ pathname: nextPath, search: params.toString() ? `?${params}` : '' }, { replace: true });
  }, [location.pathname, navigate, routeParts, schematicId, searchParams]);
  const setVariant = useCallback((nextVariant) => {
    if (!schematicId || !routeParts) return;
    const next = buildSchematicDetailPath(schematicId, routeParts.brandId, nextVariant);
    if (!next) return;
    const params = new URLSearchParams(searchParams);
    params.delete('variant');
    navigate({ pathname: next, search: params.toString() ? `?${params}` : '' }, { replace: true });
  }, [navigate, routeParts, schematicId, searchParams]);
  const backFromViewer = useCallback((derivedBrandId, derivedCategoryId) => {
    const brandId = canonicalizeSchematicBrandId(derivedBrandId);
    const brand = SCHEMATIC_BRANDS.find((item) => item.id === brandId);
    const brandPath = brandToSlug(brand?.name || '');
    if (brandPath && derivedCategoryId) {
      navigate(`/parts/brands/${encodeURIComponent(brandPath)}/categories/${encodeURIComponent(derivedCategoryId)}`);
    } else if (brandPath) {
      navigate(`/parts/brands/${encodeURIComponent(brandPath)}`);
    } else {
      navigate('/parts');
    }
  }, [navigate]);

  return useMemo(() => ({
    view, brandId, categoryId, schematicId, page, variant,
    goToCatalogRoot, goToBrand, goToCategory, goToSchematic,
    setPage, setVariant, backFromViewer, navigate,
  }), [view, brandId, categoryId, schematicId, page, variant, goToCatalogRoot, goToBrand, goToCategory, goToSchematic, setPage, setVariant, backFromViewer, navigate]);
}
