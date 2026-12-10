/**
 * frontend/src/components/schematics/SchematicsCatalog.jsx
 *
 * Brand -> Category -> Tool drill-down for the schematics catalog root.
 * Purely a composition/state-forwarding layer over useSchematicCatalog +
 * useSchematicRouteState; no data fetching of its own.
 */
import BrandSelector, { resolveSchematicBrandLogo } from './BrandSelector';
import CategorySelector from './CategorySelector';
import ToolSelector from './ToolSelector';

export default function SchematicsCatalog({ catalog, routeState }) {
  const { status, error, brands, getCategoriesForBrand, getToolsForBrandCategory } = catalog;
  const { brandId, categoryId, goToBrand, goToCategory, goToSchematic, goToCatalogRoot } = routeState;
  const currentBrand = brandId ? brands.find((b) => b.id === brandId) : null;
  const categories = brandId ? getCategoriesForBrand(brandId) : [];
  const currentCategory = categoryId ? categories.find((c) => c.id === categoryId) : null;
  const tools = brandId && categoryId ? getToolsForBrandCategory(brandId, categoryId) : [];
  if (status === 'loading') {
    return (
      <div className="dtb-schematics-catalog" aria-busy="true">
        <p className="dtb-schematics-status">Loading schematics…</p>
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

  if (status === 'empty') {
    return (
      <div className="dtb-schematics-catalog">
        <p className="dtb-schematics-status">No schematics are published yet. Check back soon.</p>
      </div>
    );
  }

  return (
    <div className="dtb-schematics-catalog">
      {!brandId ? (
        <BrandSelector brands={brands} onSelectBrand={goToBrand} />
      ) : !categoryId ? (
        <CategorySelector
          brandId={brandId}
          brandName={currentBrand?.name}
          categories={categories}
          onBack={goToCatalogRoot}
          onSelectCategory={(id) => goToCategory(brandId, id)}
        />
      ) : (
        <>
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
