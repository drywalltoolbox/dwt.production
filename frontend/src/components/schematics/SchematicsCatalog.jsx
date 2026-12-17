/**
 * frontend/src/components/schematics/SchematicsCatalog.jsx
 *
 * Brand -> Category -> Tool drill-down for the schematics catalog root.
 * Purely a composition/state-forwarding layer over useSchematicCatalog +
 * useSchematicRouteState; no data fetching of its own.
 */
import BrandSelector, { resolveSchematicBrandLogo } from './BrandSelector';
import { useNavigate } from 'react-router-dom';
import { brandToSlug } from '../../utils/catalogUrlState.js';
import CategorySelector from './CategorySelector';
import ToolSelector from './ToolSelector';

export default function SchematicsCatalog({ catalog, routeState }) {
  const navigate = useNavigate();
  const { status, error, brands, getCategoriesForBrand, getToolsForBrandCategory } = catalog;
  const { brandId, categoryId, goToBrand, goToCategory, goToSchematic, goToCatalogRoot } = routeState;
  const currentBrand = brandId ? brands.find((b) => b.id === brandId) : null;
  const categories = brandId ? getCategoriesForBrand(brandId) : [];
  const currentCategory = categoryId ? categories.find((c) => c.id === categoryId) : null;
  const tools = brandId && categoryId ? getToolsForBrandCategory(brandId, categoryId) : [];
  if (!brandId) {
    return (
      <div className="dtb-schematics-catalog" aria-busy={status === 'loading' ? 'true' : undefined}>
        <BrandSelector brands={brands} status={status} catalog={catalog} />
      </div>
    );
  }

  if (status === 'loading') {
    return (
      <div className="dtb-schematics-catalog dtb-schematics-catalog--loading" aria-busy="true">
        <div className="dtb-schematic-loader" role="status" aria-label="Loading tool diagrams">
          <span className="dtb-schematic-loader__spinner" aria-hidden="true" />
          <span className="dtb-schematic-loader__label">Loading tool diagrams</span>
        </div>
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
        <BrandSelector brands={brands} status={status} catalog={catalog} />
      ) : !categoryId ? (
        <CategorySelector
          brandId={brandId}
          brandName={currentBrand?.name}
          categories={categories}
          onBack={goToCatalogRoot}
          onSelectCategory={(category) => {
            if (category.isAllProducts) {
              const slug = brandToSlug(currentBrand?.name || brandId);
              navigate(`/parts/brands/${encodeURIComponent(slug)}?all=1`);
              return;
            }
            goToCategory(brandId, category.id);
          }}
        />
      ) : (
        <ToolSelector
          brandId={brandId}
          brandName={currentBrand?.name || brandId}
          brandLogo={resolveSchematicBrandLogo(currentBrand || { id: brandId, name: brandId })}
          categoryName={currentCategory?.name}
          tools={tools}
          onBack={() => goToBrand(brandId)}
          onSelectTool={(id) => goToSchematic(id)}
        />
      )}
    </div>
  );
}
