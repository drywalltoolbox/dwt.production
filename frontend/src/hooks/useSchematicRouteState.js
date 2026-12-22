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
  buildToolPartsPath,
  buildToolPartsVariantPath,
  canonicalizeSchematicBrandId,
  getPartsBrandIdFromSlug,
  getPartsBrandSlug,
  getSchematicIdFromRoute,
  getSchematicIdPrefix,
  getSchematicToolSlug,
  parseToolPartsPath,
} from '../data/schematicBrands.js';

const EMPTY_SCHEMATIC_PAGES = [];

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

export function useSchematicRouteState(catalogItems = []) {
  const [searchParams] = useSearchParams();
  const location = useLocation();
  const navigate = useNavigate();
  const match = useMemo(() => location.pathname.match(/^\/parts\/schematics\/([^/]+)\/([^/]+)(?:\/([^/]+))?\/?$/), [location.pathname]);
  const browseMatch = useMemo(() => location.pathname.match(/^\/parts\/brands\/([^/]+)(?:\/categories\/([^/]+))?\/?$/), [location.pathname]);
  const partsHubMatch = useMemo(() => location.pathname.match(/^\/parts\/([^/]+)(?:\/(?:categories\/)?([^/]+))?\/?$/), [location.pathname]);
  const toolPartsRoute = useMemo(() => parseToolPartsPath(location.pathname, catalogItems), [location.pathname, catalogItems]);
  const browseRawSlug = browseMatch ? decodeURIComponent(browseMatch[1]).toLowerCase() : null;
  const browseBrandId = browseRawSlug ? canonicalizeSchematicBrandId(browseRawSlug) : null;
  const browseBrand = browseBrandId ? SCHEMATIC_BRANDS.find((item) => item.id === browseBrandId) : null;
  const canonicalBrowseSlug = browseBrand ? getPartsBrandSlug(browseBrand.id) : '';
  const rawPathBrand = match ? decodeURIComponent(match[1]).toLowerCase() : null;
  const pathBrand = match ? canonicalizeSchematicBrandId(rawPathBrand) : null;
  const pathTool = match ? decodeURIComponent(match[2]).toLowerCase() : null;
  const partsHubBrandId = partsHubMatch ? getPartsBrandIdFromSlug(partsHubMatch[1]) : '';
  const routeBrandId = browseBrandId || partsHubBrandId || searchParams.get('schematic_brand') || null;
  const querySchematicId = searchParams.get('schematic') || null;
  const pathSchematicId = toolPartsRoute?.schematicId || (match ? getSchematicIdFromRoute(pathBrand, pathTool) : null);
  const schematicId = toolPartsRoute?.schematicId || (match ? pathSchematicId : querySchematicId);
  const schematicItem = useMemo(
    () => catalogItems.find((item) => String(item?.id) === String(schematicId)) || null,
    [catalogItems, schematicId],
  );
  const schematicPages = Array.isArray(schematicItem?.pages) ? schematicItem.pages : EMPTY_SCHEMATIC_PAGES;
  const schematicCategoryId = String(schematicItem?.category?.id || schematicItem?.category_id || '');
  const routeParts = useMemo(() => {
    if (toolPartsRoute) {
      return {
        brandId: toolPartsRoute.brandId,
        toolSlug: getSchematicToolSlug(toolPartsRoute.schematicId, toolPartsRoute.brandId),
      };
    }
    return match
      ? splitSchematicId(pathSchematicId, pathBrand)
      : splitSchematicId(querySchematicId, routeBrandId);
  }, [toolPartsRoute, match, pathSchematicId, pathBrand, querySchematicId, routeBrandId]);
  const brandId = routeParts?.brandId || (routeBrandId ? canonicalizeSchematicBrandId(routeBrandId) : null);
  const categoryId = browseMatch?.[2] || partsHubMatch?.[2]
    ? decodeURIComponent(browseMatch?.[2] || partsHubMatch?.[2])
    : searchParams.get('schematic_category') || null;
  const pageParam = searchParams.get('page');
  const page = toolPartsRoute?.schematicId === 'tapetech-07tt'
    ? toolPartsRoute.page
    : (pageParam ? Number(pageParam) : toolPartsRoute?.page || null);
  const variant = toolPartsRoute?.variant
    || (match?.[3] ? slug(decodeURIComponent(match[3])) : searchParams.get('variant') || null);
  const view = schematicId ? 'viewer' : 'catalog';

  useEffect(() => {
    if (browseMatch && canonicalBrowseSlug && browseRawSlug !== canonicalBrowseSlug) {
      const categorySuffix = browseMatch[2] ? `/categories/${encodeURIComponent(decodeURIComponent(browseMatch[2]))}` : '';
      navigate(`/parts/${encodeURIComponent(canonicalBrowseSlug)}${categorySuffix}`, { replace: true });
      return;
    }
    if (partsHubMatch && !toolPartsRoute && partsHubBrandId) {
      const canonicalSlug = getPartsBrandSlug(partsHubBrandId);
      if (canonicalSlug && (partsHubMatch[1] !== canonicalSlug || location.pathname.includes('/categories/'))) {
        const categorySuffix = partsHubMatch[2] ? `/${encodeURIComponent(decodeURIComponent(partsHubMatch[2]))}` : '';
        navigate(`/parts/${canonicalSlug}${categorySuffix}`, { replace: true });
        return;
      }
    }
    if (toolPartsRoute) {
      const legacyVariant = searchParams.get('variant');
      const canonicalPath = buildToolPartsVariantPath(
        toolPartsRoute.schematicId,
        toolPartsRoute.brandId,
        toolPartsRoute.page,
        schematicPages,
        toolPartsRoute.variant || legacyVariant,
        schematicCategoryId,
      );
      const params = new URLSearchParams(location.search);
      params.delete('variant');
      const nextSearch = params.toString() ? `?${params}` : '';
      if (canonicalPath && (canonicalPath !== location.pathname || nextSearch !== location.search)) {
        navigate({ pathname: canonicalPath, search: nextSearch }, { replace: true });
        return;
      }
    }
    if (match && pathBrand) {
      const next = buildToolPartsVariantPath(schematicId, pathBrand, page || 1, schematicPages, match[3] || searchParams.get('variant'), schematicCategoryId);
      if (next) {
        const params = new URLSearchParams(location.search);
        params.delete('variant');
        navigate({ pathname: next, search: params.toString() ? `?${params}` : '' }, { replace: true });
      }
      return;
    }
    if (!match && querySchematicId && routeParts) {
      const next = buildToolPartsVariantPath(querySchematicId, routeParts.brandId, page || 1, schematicPages, searchParams.get('variant'), schematicCategoryId);
      if (next) {
        const params = new URLSearchParams();
        if (page) params.set('page', String(page));
        navigate({ pathname: next, search: params.toString() ? `?${params}` : '' }, { replace: true });
      }
    }
  }, [browseMatch, browseRawSlug, canonicalBrowseSlug, match, rawPathBrand, pathTool, pathBrand, schematicId, navigate, location.search, location.pathname, querySchematicId, routeParts, page, searchParams, partsHubMatch, toolPartsRoute, partsHubBrandId, schematicPages, schematicCategoryId]);

  const goToCatalogRoot = useCallback(() => navigate('/parts'), [navigate]);
  const goToBrand = useCallback((nextBrandId) => {
    const brandId = canonicalizeSchematicBrandId(nextBrandId);
    const brandPath = getPartsBrandSlug(brandId);
    if (brandPath) navigate(`/parts/${encodeURIComponent(brandPath)}`);
  }, [navigate]);
  const goToCategory = useCallback((nextBrandId, nextCategoryId) => {
    const brandId = canonicalizeSchematicBrandId(nextBrandId);
    const brandPath = getPartsBrandSlug(brandId);
    if (brandPath && nextCategoryId) {
      navigate(`/parts/${encodeURIComponent(brandPath)}/${encodeURIComponent(nextCategoryId)}`);
    } else if (brandPath) {
      navigate(`/parts/${encodeURIComponent(brandPath)}`);
    }
  }, [navigate]);
  const goToSchematic = useCallback((nextSchematicId, nextPage, nextBrandId) => {
    const nextItem = catalogItems.find((item) => String(item?.id) === String(nextSchematicId));
    const next = buildToolPartsPath(nextSchematicId, nextBrandId, nextPage || 1, nextItem?.pages, nextItem?.category?.id || nextItem?.category_id);
    if (!next) return;
    navigate(next);
  }, [navigate, catalogItems]);
  const setPage = useCallback((nextPage, nextVariantSku = '') => {
    const params = new URLSearchParams(searchParams);
    if (nextPage) params.set('page', String(nextPage));
    else params.delete('page');
    if (nextVariantSku) params.delete('variant');
    const isDedicatedPartsRoute = Boolean(toolPartsRoute);
    const splitsSevenTtSheet = toolPartsRoute?.schematicId === 'tapetech-07tt';
    const nextPath = isDedicatedPartsRoute && (splitsSevenTtSheet || schematicPages.length > 1)
      ? buildToolPartsVariantPath(schematicId, routeParts.brandId, nextPage || 1, schematicPages, nextVariantSku || variant, schematicCategoryId)
      : isDedicatedPartsRoute
        ? location.pathname
      : nextVariantSku && routeParts
        ? buildSchematicDetailPath(schematicId, routeParts.brandId, nextVariantSku)
        : location.pathname;
    if (isDedicatedPartsRoute && (splitsSevenTtSheet || schematicPages.length > 1)) params.delete('page');
    navigate({ pathname: nextPath, search: params.toString() ? `?${params}` : '' }, { replace: true });
  }, [location.pathname, navigate, routeParts, schematicId, searchParams, toolPartsRoute, schematicPages, variant, schematicCategoryId]);
  const setVariant = useCallback((nextVariant) => {
    if (!schematicId || !routeParts) return;
    const next = buildToolPartsVariantPath(schematicId, routeParts.brandId, page || 1, schematicPages, nextVariant, schematicCategoryId);
    if (!next) return;
    const params = new URLSearchParams(searchParams);
    params.delete('variant');
    navigate({ pathname: next, search: params.toString() ? `?${params}` : '' }, { replace: true });
  }, [navigate, routeParts, schematicId, searchParams, page, schematicPages, schematicCategoryId]);
  const backFromViewer = useCallback((derivedBrandId, derivedCategoryId) => {
    const brandId = canonicalizeSchematicBrandId(derivedBrandId);
    const brandPath = getPartsBrandSlug(brandId);
    if (brandPath && derivedCategoryId) {
      navigate(`/parts/${encodeURIComponent(brandPath)}/${encodeURIComponent(derivedCategoryId)}`);
    } else if (brandPath) {
      navigate(`/parts/${encodeURIComponent(brandPath)}`);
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
