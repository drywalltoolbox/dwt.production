import { canonicalBrandLabel } from '../../utils/catalogUrlState.js';
import { getBrandLogo } from '../../utils/brandAssets.js';
import '../../styles/brand-page-transition.css';

/** Branded loading state for brand catalog routes while their route/data loads. */
export default function BrandCatalogLoadingScreen({ brand = '' }) {
  let label = 'Brand';
  let logo = '';
  try {
    label = canonicalBrandLabel(brand) || String(brand || 'Brand');
    logo = getBrandLogo(brand);
  } catch {
    // Keep malformed or legacy route labels from interrupting the fallback UI.
    label = String(brand || 'Brand');
  }

  return (
    <section className="dtb-brand-transition" role="status" aria-live="polite" aria-busy="true" aria-label={`Loading ${label} catalog`}>
      <div className="dtb-brand-transition__grid" aria-hidden="true" />
      <div className="dtb-brand-transition__accent dtb-brand-transition__accent--top" aria-hidden="true" />
      <div className="dtb-brand-transition__accent dtb-brand-transition__accent--bottom" aria-hidden="true" />
      <div className="dtb-brand-transition__content">
        <span className="dtb-brand-transition__eyebrow">Brand catalog</span>
        {logo ? <img className="dtb-brand-transition__logo" src={logo} alt="" /> : null}
        <h1 className="dtb-brand-transition__title">{label}</h1>
        <p className="dtb-brand-transition__message">Loading products and categories</p>
        <span className="dtb-brand-transition__progress" aria-hidden="true"><span /></span>
      </div>
    </section>
  );
}
