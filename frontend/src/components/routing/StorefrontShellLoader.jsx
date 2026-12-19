import '../../styles/storefront-shell-loader.css';

/** Shared full-shell loading state for route chunks and route-owned data. */
export default function StorefrontShellLoader({ label = 'Loading page' }) {
  return (
    <div className="dtb-shell-loader" role="status" aria-live="polite" aria-busy="true" aria-label={label}>
      <span className="dtb-shell-loader__spinner" aria-hidden="true" />
      <span className="dtb-shell-loader__label">{label}</span>
    </div>
  );
}
