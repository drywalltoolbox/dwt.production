/** Keeps route content geometry stable and applies the small route-enter motion. */
export default function PageTransition({ children, animate = true }) {
  return (
    <div className="dtb-page-transition">
      <div className="dtb-page-transition__content" data-route-enter={animate ? 'true' : undefined}>
        {children}
      </div>
    </div>
  );
}
