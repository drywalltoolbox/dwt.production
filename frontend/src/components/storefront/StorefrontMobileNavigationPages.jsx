import { useCallback, useEffect, useRef, useState } from 'react';
import { ArrowRight, ChevronRight } from 'lucide-react';
import { Link } from 'react-router-dom';
import '../../styles/storefront-mobile-navigation-pages.css';

/**
 * In-drawer navigation: category selections push a new menu page instead of
 * expanding inline. The shell, header, cart and search retain their owners.
 */
export default function StorefrontMobileNavigationPages({ sections, links, onNavigate, onStackDepthChange, loadingCategories = false }) {
  const [stack, setStack] = useState([]);
  const [direction, setDirection] = useState('forward');
  const contentRef = useRef(null);
  const headingRef = useRef(null);
  const current = stack[stack.length - 1];
  const pageTitle = current?.title || 'Browse Drywall Toolbox';

  const back = useCallback(() => {
    setDirection('back');
    setStack((previous) => previous.slice(0, -1));
    contentRef.current?.scrollTo({ top: 0, behavior: 'instant' });
    window.requestAnimationFrame(() => headingRef.current?.focus({ preventScroll: true }));
  }, []);

  useEffect(() => {
    onStackDepthChange?.(stack.length, stack.length ? back : null);
  }, [back, onStackDepthChange, stack.length]);
  useEffect(() => () => onStackDepthChange?.(0, null), [onStackDepthChange]);

  const openPage = (page) => {
    setDirection('forward');
    setStack((previous) => [...previous, page]);
    contentRef.current?.scrollTo({ top: 0, behavior: 'instant' });
    window.requestAnimationFrame(() => headingRef.current?.focus({ preventScroll: true }));
  };
  const goTo = (target) => {
    if (target) onNavigate(target);
  };

  const productSection = sections.find((section) => section.id === 'products');
  const secondarySections = sections.filter((section) => section.id !== 'products');
  const productRows = productSection?.items || [];
  const rows = current ? (current.items || []) : [productSection, ...secondarySections, ...links].filter(Boolean);
  const showCategorySkeleton = loadingCategories && productRows.length === 0 && current?.id === 'products';
  return (
    <nav className={`dtb-menu-pages${current ? '' : ' dtb-menu-pages--root'}`} aria-label="Mobile navigation" aria-busy={showCategorySkeleton} data-direction={direction}>
      {!current ? (
        <div className="dtb-menu-pages__heading dtb-menu-pages__heading--root">
          <h2 ref={headingRef} tabIndex={-1} className="dtb-menu-pages__title" key={pageTitle}>{pageTitle}</h2>
        </div>
      ) : (
        <div className="dtb-menu-pages__heading">
          <button type="button" className="header-mobile-menu-controls__back is-visible" onClick={back} aria-label="Back to previous menu">
            <svg className="header-mobile-menu-controls__back-icon" viewBox="0 0 32 32" fill="none" aria-hidden="true" focusable="false"><path d="M15 8 7 16l8 8M7 16h18" stroke="currentColor" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round" /></svg>
          </button>
          <h2 ref={headingRef} tabIndex={-1} className="dtb-menu-pages__title" key={pageTitle}>{pageTitle}</h2>
          {current.to && (
            <Link
              className="dtb-menu-pages__view-all"
              to={current.to}
              onClick={(event) => { event.preventDefault(); goTo(current.to); }}
            >
              View all <ArrowRight size={17} strokeWidth={2.2} aria-hidden="true" />
            </Link>
          )}
        </div>
      )}
      <div ref={contentRef} className="dtb-menu-pages__scroll" key={stack.map((p) => p.id).join('/') || 'root'}>
        <div className="dtb-menu-pages__list" key={stack.map((p) => p.id).join('/') || 'root'}>
          {showCategorySkeleton && (
            <div className="dtb-menu-pages__loading" role="status" aria-label="Loading product categories">
              {Array.from({ length: 6 }, (_, index) => (
                <div className="dtb-menu-pages__loading-row" aria-hidden="true" key={`category-placeholder-${index}`}>
                  <span />
                  <i />
                </div>
              ))}
            </div>
          )}
          {rows.map((item, index) => {
            const hasChildren = Array.isArray(item.items) && item.items.length > 0;
            const categoriesLoading = !current && item.id === 'products' && loadingCategories;
            const label = item.label || item.name;
            return (
              <button
                type="button"
                key={item.id || item.slug || item.to || `${label}-${index}`}
                className="dtb-menu-pages__row"
                onClick={() => (hasChildren || categoriesLoading) ? openPage({
                  id: item.id || item.slug || label,
                  title: label,
                  items: item.items,
                  to: item.to,
                  isParentCategory: current?.id === 'products',
                }) : goTo(item.to)}
              >
                <span className="dtb-menu-pages__row-number" aria-hidden="true">{String(index + 1).padStart(2, '0')}</span>
                <span className="dtb-menu-pages__row-label">{label}</span>
                <ChevronRight size={19} strokeWidth={2} aria-hidden="true" />
              </button>
            );
          })}
        </div>
      </div>
    </nav>
  );
}
