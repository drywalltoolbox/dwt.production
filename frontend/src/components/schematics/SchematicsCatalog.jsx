/**
 * frontend/src/components/schematics/SchematicsCatalog.jsx
 *
 * Brand -> Category -> Tool drill-down for the schematics catalog root.
 * Purely a composition/state-forwarding layer over useSchematicCatalog +
 * useSchematicRouteState; no data fetching of its own.
 */
import BrandSelector, { resolveSchematicBrandLogo } from './BrandSelector';
import { Link } from 'react-router-dom';
import { brandToSlug } from '../../utils/catalogUrlState.js';
import { SCHEMATIC_BRANDS } from '../../data/schematicBrands.js';
import CategorySelector from './CategorySelector';
import ToolSelector from './ToolSelector';

export default function SchematicsCatalog({ catalog, routeState }) {
  const { status, error, brands, getCategoriesForBrand, getToolsForBrandCategory } = catalog;
  const { brandId, categoryId, goToBrand, goToCategory, goToSchematic, goToCatalogRoot } = routeState;
  const currentBrand = brandId ? brands.find((b) => b.id === brandId) : null;
  const categories = brandId ? getCategoriesForBrand(brandId) : [];
  const currentCategory = categoryId ? categories.find((c) => c.id === categoryId) : null;
  const tools = brandId && categoryId ? getToolsForBrandCategory(brandId, categoryId) : [];
  if (!brandId) {
    return (
      <div className="dtb-schematics-catalog" aria-busy={status === 'loading' ? 'true' : undefined}>
        <BrandSelector brands={status === 'success' ? brands : []} schematicStatus={status} />
        {status === 'loading' && <p className="dtb-schematics-status" role="status">Loading published tool diagrams…</p>}
        {status === 'error' && (
          <p className="dtb-schematics-status dtb-schematics-status--error" role="alert">
            {error || 'Tool diagrams could not be loaded. Replacement-part catalog links remain available.'}
          </p>
        )}
        {status === 'empty' && <p className="dtb-schematics-status" role="status">No tool diagrams are published right now. Browse replacement parts by brand above.</p>}
      </div>
    );
  }

  if (status === 'loading') {
    return (
      <div className="dtb-schematics-catalog" aria-busy="true">
        <p className="dtb-schematics-status" role="status">Loading tool diagrams…</p>
      </div>
    );
  }

  if (status === 'error') {
    return (
      <div className="dtb-schematics-catalog">
        <p className="dtb-schematics-status dtb-schematics-status--error" role="alert">
          {error || 'The schematics catalog could not be loaded. Please try again shortly.'}
        </p>
      </div>
    );
  }

  if (status === 'empty') return <div className="dtb-schematics-catalog"><p className="dtb-schematics-status">No tool diagrams are published for this selection.</p></div>;

  return (
    <div className="dtb-schematics-catalog">
      {!brandId ? (
        <BrandSelector brands={brands} />
      ) : !categoryId ? (
        <>
          <BrandPartsLink brand={currentBrand} brandId={brandId} />
          <CategorySelector
            brandId={brandId}
            brandName={currentBrand?.name}
            categories={categories}
            onBack={goToCatalogRoot}
            onSelectCategory={(id) => goToCategory(brandId, id)}
          />
        </>
      ) : (
        <>
          <BrandPartsLink brand={currentBrand} brandId={brandId} />
          <ToolSelector
            brandName={currentBrand?.name || brandId}
            brandLogo={resolveSchematicBrandLogo(currentBrand || { id: brandId, name: brandId })}
            categoryName={currentCategory?.name}
            tools={tools}
            onBack={() => goToBrand(brandId)}
            onSelectTool={(id) => goToSchematic(id)}
          />
        </>
      )}
    </div>
  );
}

function BrandPartsLink({ brand, brandId }) {
  const label = brand?.name || SCHEMATIC_BRANDS.find((item) => item.id === brandId)?.name || brandId;
  const slug = brandToSlug(label);
  if (!slug) return null;

  return (
    <div className="dtb-schematics-brand-parts-link">
      <Link to={`/parts/brands/${encodeURIComponent(slug)}`}>All {label} Replacement Parts</Link>
    </div>
  );
}
