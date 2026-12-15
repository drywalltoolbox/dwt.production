import InteriorPageHero from '../shared/InteriorPageHero.jsx';
import '../../styles/category-hero.css';
import CategoryMerchandising from './CategoryMerchandising.jsx';
import ToolSetsKitsExperience from './ToolSetsKitsExperience.jsx';

const CATEGORY_DESCRIPTIONS = {
  'angle-boxes-corner-applicators': 'Apply joint compound to inside corners with angle boxes and applicators for corner-finishing work.',
  'applicator-heads': 'Deliver joint compound through compatible finishing systems for controlled inside-corner application.',
  'automatic-tapers': 'Apply drywall tape and compound along seams with automatic tapers for efficient, repeatable finishing.',
  'automatic-taping-tools': 'Build a taping workflow with tools for loading compound, applying tape, and finishing joints.',
  'automatic-tool-sets-kits': 'Explore coordinated tool sets for the stages of automatic drywall taping and finishing.',
  'bead-hoppers': 'Apply compound to drywall corner bead with hoppers and related application tools.',
  'compound-tubes': 'Load and deliver joint compound with tubes made for compatible finishing tools.',
  'corner-bead-rollers': 'Embed and seat drywall corner bead after compound application with tools for controlled pressure.',
  'corner-bead-tools': 'Install and finish drywall corner bead with tools for positioning, embedding, and smoothing.',
  'corner-finishers': 'Apply and smooth compound on inside corners with dedicated drywall finishing tools.',
  'corner-flushers': 'Smooth joint compound along inside corners for a clean, even finish.',
  'corner-rollers': 'Press drywall tape into inside corners to help embed it evenly in joint compound.',
  'drywall-saws': 'Cut openings and make precise adjustments in drywall panels with jobsite saws.',
  'drywall-squares': 'Measure, mark, and check right angles during drywall layout and installation.',
  'drywall-stilts': 'Reach elevated walls and ceilings with drywall stilts and related equipment.',
  'drywall-supplies': 'Find materials and jobsite essentials for drywall installation, taping, finishing, and repair.',
  'flat-boxes': 'Apply joint compound over flat seams with finishing boxes for consistent coverage across drywall joints.',
  'goosenecks-box-fillers-adapters': 'Connect pumps, tubes, and finishing boxes with compatible goosenecks, fillers, and adapters.',
  handles: 'Extend reach and control finishing boxes and applicators with compatible drywall-tool handles.',
  'hanging-tools': 'Lift, position, and install drywall panels with tools for efficient jobsite work.',
  'loading-pumps': 'Transfer joint compound into tapers, boxes, and other compatible finishing tools.',
  'mud-mixing-tools': 'Blend joint compound and other drywall materials with manual and powered mixing tools.',
  'mud-pan-accessories': 'Add useful components for organizing, carrying, and working with drywall mud pans.',
  'mud-pans': 'Keep joint compound accessible while taping, patching, and finishing drywall.',
  'nail-spotters': 'Cover drywall fasteners with joint compound using dedicated nail-spotting tools.',
  'powered-compound-applicators': 'Apply joint compound with powered tools for controlled coverage across drywall work.',
  'replacement-parts': 'Identify replacement components by tool model or part number to keep drywall equipment ready for work.',
  sealants: 'Seal gaps and joints in drywall and interior-finishing applications with products selected for the job.',
  'semi-automatic-tapers-banjos': 'Apply drywall tape and compound with banjos and semi-automatic tools for hands-on control.',
  'semi-automatic-tool-sets-kits': 'Explore coordinated banjo and semi-automatic tool sets for taping and finishing work.',
  'taping-finishing-tools': 'Find tools for the core stages of drywall finishing, from taping to compound application and joint work.',
  'tool-cases': 'Protect and organize drywall tools between jobs with cases for storage and transport.',
};

function getCategoryDescription(category) {
  const slug = String(category?.slug || '').trim().toLowerCase();
  if (CATEGORY_DESCRIPTIONS[slug]) return CATEGORY_DESCRIPTIONS[slug];

  const label = String(category?.label || '').trim();
  return label ? `Explore ${label.toLowerCase()} for professional drywall work.` : '';
}

export function CategoryHeroSkeleton() {
  return (
    <div className="dtb-interior-hero" role="status" aria-label="Loading category">
      <div className="dtb-interior-hero__inner">
        <div className="dtb-interior-hero__body">
          <span className="dtb-category-loading-placeholder" aria-hidden="true" />
        </div>
      </div>
    </div>
  );
}

/** Renders a taxonomy category hero and brand-scoped merchandising context. */
export default function CategoryHero({
  category,
  pending = false,
  breadcrumbs = [],
  brand = '',
  brandLogo = '',
  brandLabel = '',
  products = [],
  brands = [],
  onAddToCart,
  onOpenProduct,
}) {
  if (!category) return <CategoryHeroSkeleton />;
  if (category.slug === 'tool-sets-kits') {
    return <ToolSetsKitsExperience
      category={category}
      breadcrumbs={breadcrumbs}
      products={products}
      brands={brands}
      brand={brand}
      brandLogo={brandLogo}
      brandLabel={brandLabel}
      onAddToCart={onAddToCart}
      onOpenProduct={onOpenProduct}
    />;
  }
  const { label, description } = category;
  return (
    <>
      <InteriorPageHero
        id="dtb-category-hero-title"
        title={label}
        description={getCategoryDescription(category) || description}
        breadcrumbs={breadcrumbs}
        brandLogo={brandLogo}
        brandLabel={brandLabel || brand}
      />
      <CategoryMerchandising category={category} brand={brand} pending={pending} />
    </>
  );
}
