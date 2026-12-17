/**
 * frontend/src/components/schematics/ToolSelector.jsx
 *
 * Renders the schematic cards for a selected brand + category. Preview
 * priority is resolved server-side (`preview.source`); presentation is the
 * same shared media selector card used by product-category discovery.
 */
import ProductsCategorySelector from '../catalog/ProductsCategorySelector.jsx';
import { buildToolPartsPath } from '../../data/schematicBrands.js';

export default function ToolSelector({ brandId, brandName, brandLogo, categoryName, tools, onBack, onSelectTool }) {
  if (tools.length === 0) {
    return (
      <div className="dtb-schematics-empty" role="status">
        <p>No schematics are available for {categoryName || 'this category'} yet.</p>
      </div>
    );
  }

  return (
    <ProductsCategorySelector
      brand={brandName}
      headerTitle={`${categoryName || 'Tool'} schematics`}
      headerDescription="Select a diagram to view its parts and callouts."
      schematicSelector
      brandLogo={brandLogo}
      categories={tools.flatMap((tool) => {
        if (tool.id === 'tapetech-07tt') {
          // The body and head are sheets in one 07TT schematic. Keep both
          // direct URLs available, but expose one tool card here; sheet
          // navigation belongs inside the interactive viewer.
          return [{
            ...tool,
            key: tool.id,
            slug: tool.id,
            name: 'TapeTech Automatic Taper (07TT)',
            schematicPath: buildToolPartsPath(tool.id, brandId, 1, tool.pages, tool.category?.id || tool.category_id),
            count: tool.page_count || 0,
          }];
        }
        return [{
          ...tool,
          key: tool.id,
          slug: tool.id,
          name: tool.title,
          schematicPath: buildToolPartsPath(tool.id, brandId, 1, tool.pages, tool.category?.id || tool.category_id),
          count: tool.page_count || 0,
          selectorCardClassName: ['tapetech-80xxtt', 'tapetech-81xxtt'].includes(tool.id)
            ? 'dtb-selector-card--tape-handle-preview'
            : '',
        }];
      })}
      onBack={onBack}
      onSelectCategory={(tool) => onSelectTool(tool.id)}
      includeAllProducts={false}
    />
  );
}
