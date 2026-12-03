/**
 * URL state for the schematic catalog and canonical, shareable detail routes.
 *
 * Canonical family: /schematics/{brand}/{tool}
 * Shareable variant: /schematics/{brand}/{tool}/{sku-slug}
 * Legacy query links remain readable and are promoted to the path form.
 */
import { useCallback, useEffect, useMemo } from 'react';
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom';
import { SCHEMATIC_BRANDS, canonicalizeSchematicBrandId } from '../data/schematicBrands.js';

function slug(value) {
  return String(value || '').trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
}

function splitSchematicId(schematicId, explicitBrandId) {
  const id = String(schematicId || '').trim().toLowerCase();
  const candidates = [...SCHEMATIC_BRANDS].sort((a, b) => b.id.length - a.id.length);
  const brand = explicitBrandId
    ? canonicalizeSchematicBrandId(explicitBrandId)
    : candidates.find((item) => id.startsWith(`${item.id}-`))?.id;
  if (!brand || !id.startsWith(`${brand}-`)) return null;
  const toolSlug = id.slice(brand.length + 1);
  return toolSlug ? { brandId: brand, toolSlug } : null;
}

function detailPath(schematicId, brandId, variantSku) {
  const parts = splitSchematicId(schematicId, brandId);
  if (!parts) return null;
  const variant = slug(variantSku);
  return `/schematics/${encodeURIComponent(parts.brandId)}/${encodeURIComponent(parts.toolSlug)}${variant ? `/${encodeURIComponent(variant)}` : ''}`;
}

export function useSchematicRouteState() {
  const [searchParams] = useSearchParams();
  const location = useLocation();
  const navigate = useNavigate();
  const match = location.pathname.match(/^\/schematics\/([^/]+)\/([^/]+)(?:\/([^/]+))?\/?$/);
  const pathBrand = match ? canonicalizeSchematicBrandId(decodeURIComponent(match[1])) : null;
  const pathTool = match ? decodeURIComponent(match[2]).toLowerCase() : null;
  const routeBrandId = searchParams.get('brand') || null;
  const querySchematicId = searchParams.get('schematic') || null;
  const schematicId = match
    ? `${pathBrand}-${pathTool}`
    : querySchematicId;
  const routeParts = match ? { brandId: pathBrand, toolSlug: pathTool } : splitSchematicId(querySchematicId, routeBrandId);
  const brandId = routeParts?.brandId || (routeBrandId ? canonicalizeSchematicBrandId(routeBrandId) : null);
  const categoryId = searchParams.get('category') || null;
  const pageParam = searchParams.get('page');
  const page = pageParam ? Number(pageParam) : null;
  const variant = match?.[3] ? slug(decodeURIComponent(match[3])) : searchParams.get('variant') || null;
  const view = schematicId ? 'viewer' : 'catalog';

  useEffect(() => {
    if (!match && !querySchematicId && routeBrandId && brandId && routeBrandId !== brandId) {
      const params = new URLSearchParams(searchParams);
      params.set('brand', brandId);
      navigate({ pathname: '/schematics', search: `?${params}` }, { replace: true });
      return;
    }
    if (match && pathBrand && match[1] !== pathBrand) {
      const next = detailPath(schematicId, pathBrand, match[3]);
      if (next) navigate({ pathname: next, search: location.search }, { replace: true });
      return;
    }
    if (!match && querySchematicId && routeParts) {
      const next = detailPath(querySchematicId, routeParts.brandId, searchParams.get('variant'));
      if (next) {
        const params = new URLSearchParams();
        if (page) params.set('page', String(page));
        navigate({ pathname: next, search: params.toString() ? `?${params}` : '' }, { replace: true });
      }
    }
  }, [match, pathBrand, schematicId, navigate, location.search, querySchematicId, routeParts, page, searchParams, routeBrandId, brandId]);

  const goToCatalogRoot = useCallback(() => navigate('/schematics'), [navigate]);
  const goToBrand = useCallback((nextBrandId) => {
    const params = new URLSearchParams();
    if (nextBrandId) params.set('brand', nextBrandId);
    navigate({ pathname: '/schematics', search: params.toString() ? `?${params}` : '' });
  }, [navigate]);
  const goToCategory = useCallback((nextBrandId, nextCategoryId) => {
    const params = new URLSearchParams();
    if (nextBrandId) params.set('brand', nextBrandId);
    if (nextCategoryId) params.set('category', nextCategoryId);
    navigate({ pathname: '/schematics', search: params.toString() ? `?${params}` : '' });
  }, [navigate]);
  const goToSchematic = useCallback((nextSchematicId, nextPage, nextBrandId) => {
    const next = detailPath(nextSchematicId, nextBrandId);
    if (!next) return;
    const params = new URLSearchParams();
    if (nextPage) params.set('page', String(nextPage));
    navigate({ pathname: next, search: params.toString() ? `?${params}` : '' });
  }, [navigate]);
  const setPage = useCallback((nextPage) => {
    const params = new URLSearchParams(searchParams);
    if (nextPage) params.set('page', String(nextPage));
    else params.delete('page');
    navigate({ pathname: location.pathname, search: params.toString() ? `?${params}` : '' }, { replace: true });
  }, [location.pathname, navigate, searchParams]);
  const setVariant = useCallback((nextVariant) => {
    if (!schematicId || !routeParts) return;
    const next = detailPath(schematicId, routeParts.brandId, nextVariant);
    if (!next) return;
    const params = new URLSearchParams(searchParams);
    params.delete('variant');
    navigate({ pathname: next, search: params.toString() ? `?${params}` : '' }, { replace: true });
  }, [navigate, routeParts, schematicId, searchParams]);
  const backFromViewer = useCallback((derivedBrandId, derivedCategoryId) => {
    const params = new URLSearchParams();
    if (derivedBrandId) params.set('brand', canonicalizeSchematicBrandId(derivedBrandId));
    if (derivedCategoryId) params.set('category', derivedCategoryId);
    navigate({ pathname: '/schematics', search: params.toString() ? `?${params}` : '' });
  }, [navigate]);

  return useMemo(() => ({
    view, brandId, categoryId, schematicId, page, variant,
    goToCatalogRoot, goToBrand, goToCategory, goToSchematic,
    setPage, setVariant, backFromViewer, navigate,
  }), [view, brandId, categoryId, schematicId, page, variant, goToCatalogRoot, goToBrand, goToCategory, goToSchematic, setPage, setVariant, backFromViewer, navigate]);
}
