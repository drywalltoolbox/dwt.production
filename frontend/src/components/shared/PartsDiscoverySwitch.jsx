import { Link, useLocation } from 'react-router-dom';
import { PackageSearch, ScanSearch } from 'lucide-react';
import './parts-discovery-switch.css';

/** Shared entry point for the two authoritative parts discovery workflows. */
export default function PartsDiscoverySwitch() {
  const { pathname } = useLocation();
  const schematicActive = pathname === '/schematics' || pathname.startsWith('/schematics/');

  return (
    <nav className="dtb-parts-discovery" aria-label="Choose how to find a replacement part">
      <Link
        className={`dtb-parts-discovery__option${!schematicActive ? ' is-active' : ''}`}
        to="/parts"
        aria-current={!schematicActive ? 'page' : undefined}
      >
        <span className="dtb-parts-discovery__icon" aria-hidden="true"><PackageSearch size={21} /></span>
        <span className="dtb-parts-discovery__copy">
          <strong>Shop replacement parts</strong>
          <small>Search by part name, brand, or SKU</small>
        </span>
      </Link>
      <Link
        className={`dtb-parts-discovery__option${schematicActive ? ' is-active' : ''}`}
        to="/schematics"
        aria-current={schematicActive ? 'page' : undefined}
      >
        <span className="dtb-parts-discovery__icon" aria-hidden="true"><ScanSearch size={21} /></span>
        <span className="dtb-parts-discovery__copy">
          <strong>Find parts by tool</strong>
          <small>Choose a model, then select a diagram callout</small>
        </span>
      </Link>
    </nav>
  );
}
