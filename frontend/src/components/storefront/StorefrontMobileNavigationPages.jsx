import { useCallback, useEffect, useRef, useState } from 'react';
import { BookOpen, HardHat, Layers, Mail, Network, Package, Wrench } from 'lucide-react';
import { Link } from 'react-router-dom';
import MobileHamburgerToggle from './MobileHamburgerToggle.jsx';
import HEADER_BACKGROUND_MOBILE_URL from '../../generated/storefront-chrome/dtb-header-background-mobile.webp';
import { DTB_LOGO_WHITE_MOBILE_URL, handleDtbLogoFallback } from '../../utils/dtbLogoAssets.js';
import '../../styles/storefront-mobile-navigation-pages.css';

const ROOT_ROW_ICONS = {
  products: Wrench,
  brands: Layers,
  parts: Package,
  repairs: HardHat,
  schematics: Network,
  '/help': BookOpen,
  '/contact': Mail,
};

/**
 * In-drawer navigation keeps the catalog stack inside the animated drawer shell.
 */
export default function StorefrontMobileNavigationPages({ sections, links, onNavigate, onClose, onAccountAction, isAuthenticated, isLoading, accountUnreadCount = 0, onStackDepthChange, loadingCategories = false }) {
  const [stack, setStack] = useState([]);
  const [direction, setDirection] = useState('forward');
  const [closeIconChecked, setCloseIconChecked] = useState(false);
  const contentRef = useRef(null);
  const headingRef = useRef(null);
  const current = stack[stack.length - 1];
  const pageTitle = current?.title || 'Browse Drywall Toolbox';

  useEffect(() => {
    const frame = window.requestAnimationFrame(() => setCloseIconChecked(true));
    return () => window.cancelAnimationFrame(frame);
  }, []);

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
  const rootPage = !current;
  return (
    <nav
      className={`dtb-menu-pages${rootPage ? ' dtb-menu-pages--root' : ''}`}
      style={{ '--dtb-menu-header-background': `url("${HEADER_BACKGROUND_MOBILE_URL}")` }}
      aria-label="Mobile navigation"
      aria-busy={showCategorySkeleton}
      data-direction={direction}
    >
      <div className={`dtb-menu-pages__header${current ? ' is-subpage' : ''}`}>
        <div className={`dtb-menu-pages__top${current ? ' is-subpage' : ''}`}>
          {current ? (
            <button type="button" className="dtb-menu-pages__back" onClick={back} aria-label="Back to previous menu">
              <svg viewBox="0 0 32 32" fill="none" aria-hidden="true" focusable="false"><path d="M15 8 7 16l8 8M7 16h18" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" /></svg>
            </button>
          ) : (
            <Link to="/" className="dtb-menu-pages__brand" onClick={onClose} aria-label="Drywall Toolbox home">
              <img src={DTB_LOGO_WHITE_MOBILE_URL} onError={handleDtbLogoFallback} alt="Drywall Toolbox" />
            </Link>
          )}
          <span className="dtb-menu-pages__top-spacer" aria-hidden="true" />
          <span className="dtb-menu-pages__close">
            <MobileHamburgerToggle checked={closeIconChecked} onCheckedChange={onClose} />
          </span>
        </div>
        {!current && <h2 ref={headingRef} tabIndex={-1} className="sr-only">Browse Drywall Toolbox</h2>}
        {current && (
          <div className="dtb-menu-pages__heading">
            <h2 className="dtb-menu-pages__title" key={pageTitle}>
              {current.to ? (
                <Link
                  ref={headingRef}
                  to={current.to}
                  onClick={(event) => { event.preventDefault(); goTo(current.to); }}
                  aria-label={`Browse ${pageTitle}`}
                >
                  <span>{pageTitle}</span>
                  <svg className="dtb-menu-pages__title-arrow" viewBox="0 0 20 20" fill="none" aria-hidden="true" focusable="false">
                    <path d="M4 10h11M10 5l5 5-5 5" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
                  </svg>
                </Link>
              ) : (
                <span ref={headingRef} tabIndex={-1}>{pageTitle}</span>
              )}
            </h2>
          </div>
        )}
      </div>
      <div ref={contentRef} className="dtb-menu-pages__scroll" key={stack.map((p) => p.id).join('/') || 'root'}>
        <div className="dtb-menu-pages__list" key={stack.map((p) => p.id).join('/') || 'root'}>
          {showCategorySkeleton && (
            <div className="dtb-menu-pages__loading" role="status" aria-label="Loading product categories">
              {Array.from({ length: 6 }, (_, index) => (
                <div className="dtb-menu-pages__loading-row" aria-hidden="true" key={`category-placeholder-${index}`}>
                  <span />
                </div>
              ))}
            </div>
          )}
          {rows.map((item) => {
            const hasChildren = Array.isArray(item.items) && item.items.length > 0;
            const categoriesLoading = !current && item.id === 'products' && loadingCategories;
            const label = item.label || item.name;
            const rowImage = item.thumbnail || item.logo;
            const RootIcon = ROOT_ROW_ICONS[item.id] || ROOT_ROW_ICONS[item.to] || Wrench;
            const RowIcon = current ? Wrench : RootIcon;
            return (
              <button
                type="button"
                key={item.id || item.slug || item.to || label}
                className="dtb-menu-pages__row"
                onClick={() => (hasChildren || categoriesLoading) ? openPage({
                  id: item.id || item.slug || label,
                  title: label,
                  items: item.items,
                  to: item.to,
                  isParentCategory: current?.id === 'products',
                }) : goTo(item.to)}
              >
                <span className={`dtb-menu-pages__row-visual${rowImage ? ' has-image' : current ? ' is-icon is-substack-icon' : ' is-icon'}`} aria-hidden="true">
                  {rowImage ? <img src={rowImage} alt="" loading="lazy" /> : <RowIcon size={current ? 20 : 27} strokeWidth={1.8} />}
                </span>
                <span className="dtb-menu-pages__row-label">{label}</span>
              </button>
            );
          })}
        </div>
        {rootPage ? (
          <div className="dtb-menu-pages__account-footer">
            <section className="dtb-menu-pages__account-card" aria-label="Account access">
              <div className={`dtb-menu-pages__account-actions${isAuthenticated ? ' is-authenticated' : ''}`}>
                {isAuthenticated ? (
                  <button type="button" className="dtb-menu-pages__account-button dtb-menu-pages__account-button--primary" onClick={() => onAccountAction(null)}>
                    Open account
                    {accountUnreadCount > 0 ? (
                      <span className="dtb-menu-pages__account-count" aria-label={`${accountUnreadCount} unread notifications`}>
                        {accountUnreadCount > 99 ? '99+' : accountUnreadCount}
                      </span>
                    ) : null}
                  </button>
                ) : (
                  <>
                    <button type="button" className="dtb-menu-pages__account-button dtb-menu-pages__account-button--primary" onClick={() => onAccountAction('login')} disabled={isLoading}>
                      Sign in
                    </button>
                    <button type="button" className="dtb-menu-pages__account-button dtb-menu-pages__account-button--secondary" onClick={() => onAccountAction('register')} disabled={isLoading}>
                      Sign up
                    </button>
                  </>
                )}
              </div>
            </section>
          </div>
        ) : null}
      </div>
    </nav>
  );
}
