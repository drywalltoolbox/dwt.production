import './pagination.css';
import { ChevronLeft, ChevronRight } from 'lucide-react';
import { Link } from 'react-router-dom';

function PageControl({ href, disabled, onChange, children, ...props }) {
  if (href && !disabled) {
    return (
      <Link
        to={href}
        {...props}
        onClick={(event) => {
          if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
          event.preventDefault();
          onChange();
        }}
      >
        {children}
      </Link>
    );
  }
  return <button {...props} type="button" disabled={disabled} onClick={onChange}>{children}</button>;
}

/**
 * Stable, accessible catalog pagination.
 *
 * The component owns pagination presentation only; callers own URL state and
 * product data. Page tokens are windowed so large catalogs never render an
 * unbounded row of controls.
 */
export default function Pagination({
  currentPage,
  totalPages,
  onPageChange,
  getPageHref,
  className = '',
}) {
  const hasMultiplePages = totalPages > 1;

  if (!hasMultiplePages) return null;

  const buildPageTokens = () => {
    const pages = new Set([1, totalPages]);
    const wing = 2;

    for (let page = currentPage - wing; page <= currentPage + wing; page += 1) {
      if (page >= 1 && page <= totalPages) pages.add(page);
    }

    const sorted = [...pages].sort((a, b) => a - b);
    const tokens = [];

    sorted.forEach((page, index) => {
      if (index > 0 && page - sorted[index - 1] > 1) tokens.push('…');
      tokens.push(page);
    });

    return tokens;
  };

  const tokens = hasMultiplePages ? buildPageTokens() : [];

  const changePage = (nextPage) => {
    if (nextPage < 1 || nextPage > totalPages || nextPage === currentPage) return;
    onPageChange(nextPage);
  };

  return (
    <section className={`pgn-11 ${className}`.trim()} aria-label="Catalog pagination">
      <div className="pgn-11__stage">
        {hasMultiplePages && (
          <nav className="pgn-11__nav" aria-label="Product pagination">
            <PageControl
              className="pgn-11__edge pgn-11__edge--previous"
              href={currentPage > 1 ? getPageHref?.(currentPage - 1) : undefined}
              disabled={currentPage === 1}
              onChange={() => changePage(currentPage - 1)}
              aria-label="Previous page"
            >
              <ChevronLeft size={16} strokeWidth={2} aria-hidden="true" />
              <span>Previous</span>
            </PageControl>

            <ol className="pgn-11__list">
              {tokens.map((token, index) => (
                token === '…' ? (
                  <li key={`gap-${index}`} aria-hidden="true" className="pgn-11__gap">…</li>
                ) : (
                  <li key={token}>
                    <PageControl
                      className="pgn-11__num"
                      href={token !== currentPage ? getPageHref?.(token) : undefined}
                      aria-current={token === currentPage ? 'page' : undefined}
                      aria-label={`Page ${token}`}
                      onChange={() => changePage(token)}
                    >
                      {token}
                    </PageControl>
                  </li>
                )
              ))}
            </ol>

            <PageControl
              className="pgn-11__edge pgn-11__edge--next"
              href={currentPage < totalPages ? getPageHref?.(currentPage + 1) : undefined}
              disabled={currentPage === totalPages}
              onChange={() => changePage(currentPage + 1)}
              aria-label="Next page"
            >
              <span>Next</span>
              <ChevronRight size={16} strokeWidth={2} aria-hidden="true" />
            </PageControl>
          </nav>
        )}
      </div>
    </section>
  );
}
