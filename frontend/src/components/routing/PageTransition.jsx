import '../../styles/brand-page-transition.css';

/** Keeps route content geometry stable and applies the small route-enter motion. */
export default function PageTransition({ children, animate = true, variant = 'default', direction = 1, enterOffset = '22px' }) {
  const routeEnter = animate ? (variant === 'brand' ? 'brand' : 'true') : undefined;
  return (
    <div className={`dtb-page-transition${variant === 'brand' ? ' dtb-page-transition--brand' : ''}`}>
      <div
        className="dtb-page-transition__content"
        data-route-enter={routeEnter}
        data-route-direction={direction}
        style={{ '--dtb-route-direction': direction, '--dtb-route-enter-offset': enterOffset }}
      >
        {children}
      </div>
    </div>
  );
}
