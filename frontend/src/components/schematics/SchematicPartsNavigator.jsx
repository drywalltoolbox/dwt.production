import { useEffect, useMemo, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { ChevronRight, Search, X } from 'lucide-react';
import { normalizePartRef } from '../../utils/string.js';
import { schematicPartStatus } from '../../utils/schematicPartPresentation';

const FOCUSABLE = 'button:not([disabled]), input:not([disabled]), a[href]';
const PART_REFERENCE_COLLATOR = new Intl.Collator(undefined, { numeric: true, sensitivity: 'base' });

function partCalloutLabel(part, occurrences) {
  return occurrences.find((spot) => normalizePartRef(spot.part_ref) === normalizePartRef(part.part_ref))?.part_ref
    || part.mpn
    || part.part_ref;
}

function partSortKey(part, occurrences) {
  return String(partCalloutLabel(part, occurrences) || part.sku || '').replace(/^part-/i, '').trim();
}

function pageLocations(occurrences) {
  const locations = new Map();
  for (const occurrence of occurrences) {
    const key = normalizePartRef(occurrence.part_ref);
    if (!key || !occurrence.hotspot_id) continue;
    const existing = locations.get(key) || [];
    existing.push(occurrence.hotspot_id);
    locations.set(key, existing);
  }
  return locations;
}

function PartThumbnail({ src, srcSet = '' }) {
  const [failed, setFailed] = useState(false);
  if (!src || failed) return <span className="dtb-parts-nav__media-fallback" aria-hidden="true">PART</span>;
  return (
    <img
      src={src}
      srcSet={srcSet || undefined}
      sizes={srcSet ? '64px' : undefined}
      alt=""
      width="300"
      height="300"
      loading="lazy"
      decoding="async"
      onError={() => setFailed(true)}
    />
  );
}

export default function SchematicPartsNavigator({ parts, occurrences, activePage, activePartRef, focusedHotspotId, open, onClose, onSelect }) {
  const pageId = activePage?.page_id;
  const [searchState, setSearchState] = useState({ pageId, query: '' });
  if (searchState.pageId !== pageId) setSearchState({ pageId, query: '' });
  const query = searchState.pageId === pageId ? searchState.query : '';
  const [mobile, setMobile] = useState(() => typeof window !== 'undefined' && window.matchMedia('(max-width: 900px)').matches);
  const [drag, setDrag] = useState(0);
  const sheetRef = useRef(null);
  const startY = useRef(null);
  const opener = useRef(null);
  const locations = useMemo(() => pageLocations(occurrences), [occurrences]);
  const rows = useMemo(() => {
    const normalizedQuery = query.trim().toLocaleLowerCase();
    return parts
      .map((part, index) => ({ part, index, sortKey: partSortKey(part, occurrences) }))
      .filter(({ part }) => {
        const value = `${part.part_ref || ''} ${part.title || ''} ${part.sku || ''} ${part.mpn || ''}`.toLocaleLowerCase();
        return value.includes(normalizedQuery);
      })
      .sort((left, right) => {
        // The API's orderable flag is the authoritative published and
        // purchasable WooCommerce projection. Keep these parts first on both
        // desktop and mobile, then preserve callout and numeric part ordering.
        const leftOrderable = left.part.orderable === true;
        const rightOrderable = right.part.orderable === true;
        if (leftOrderable !== rightOrderable) return leftOrderable ? -1 : 1;

        const leftHasCallout = Boolean(locations.has(normalizePartRef(left.part.part_ref)));
        const rightHasCallout = Boolean(locations.has(normalizePartRef(right.part.part_ref)));
        if (leftHasCallout !== rightHasCallout) return leftHasCallout ? -1 : 1;

        return PART_REFERENCE_COLLATOR.compare(left.sortKey, right.sortKey)
          || PART_REFERENCE_COLLATOR.compare(left.part.title || '', right.part.title || '')
          || left.index - right.index;
      })
      .map(({ part }) => part);
  }, [locations, occurrences, parts, query]);

  useEffect(() => {
    const media = window.matchMedia('(max-width: 900px)');
    const update = () => setMobile(media.matches);
    media.addEventListener('change', update);
    return () => media.removeEventListener('change', update);
  }, []);

  useEffect(() => {
    if (!mobile || !open) return undefined;
    opener.current = document.activeElement;
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    sheetRef.current?.querySelector('.dtb-parts-nav__close')?.focus({ preventScroll: true });
    const onKeyDown = (event) => {
      if (event.key === 'Escape') {
        event.preventDefault();
        onClose();
      }
      if (event.key !== 'Tab' || !sheetRef.current) return;
      const controls = Array.from(sheetRef.current.querySelectorAll(FOCUSABLE));
      const first = controls[0];
      const last = controls[controls.length - 1];
      if (!first) return;
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault(); last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault(); first.focus();
      }
    };
    document.addEventListener('keydown', onKeyDown);
    return () => {
      document.body.style.overflow = previousOverflow;
      document.removeEventListener('keydown', onKeyDown);
      if (opener.current?.isConnected) opener.current.focus({ preventScroll: true });
    };
  }, [mobile, open, onClose]);

  const onPointerDown = (event) => {
    if (!mobile || !open || !event.target.closest('.dtb-parts-nav__grabber')) return;
    startY.current = event.clientY;
    event.currentTarget.setPointerCapture(event.pointerId);
  };
  const onPointerMove = (event) => {
    if (startY.current === null) return;
    setDrag(Math.max(0, event.clientY - startY.current));
  };
  const onPointerUp = () => {
    if (startY.current !== null && drag > 96) onClose();
    startY.current = null;
    setDrag(0);
  };

  const sheet = (
    <>
      {mobile && (
        <button
          type="button"
          className={`dtb-parts-nav__backdrop${open ? ' dtb-parts-nav__backdrop--open' : ''}`}
          aria-label="Close parts list"
          aria-hidden={!open}
          tabIndex={open ? 0 : -1}
          disabled={!open}
          onClick={onClose}
        />
      )}
      <aside
        ref={sheetRef}
        id="dtb-schematic-parts"
        className={`dtb-parts-nav${mobile && open ? ' dtb-parts-nav--open' : ''}`}
        role={mobile ? 'dialog' : 'region'}
        aria-modal={mobile && open ? 'true' : undefined}
        aria-labelledby="dtb-parts-nav-heading"
        inert={mobile && !open ? true : undefined}
        style={mobile && drag ? { transform: `translateY(${drag}px)`, transition: 'none' } : undefined}
      >
        <div className="dtb-parts-nav__grab-area" onPointerDown={onPointerDown} onPointerMove={onPointerMove} onPointerUp={onPointerUp} onPointerCancel={() => { startY.current = null; setDrag(0); }}>
          <span className="dtb-parts-nav__grabber" aria-hidden="true" />
          <div className="dtb-parts-nav__heading-row">
            <h2 id="dtb-parts-nav-heading">Master Parts List</h2>
            <span className="dtb-parts-nav__count">{parts.length} {parts.length === 1 ? 'part' : 'parts'}</span>
            <button type="button" className="dtb-parts-nav__close" aria-label="Close parts list" onClick={onClose}><X size={20} /></button>
          </div>
        </div>
        <label className="dtb-parts-nav__search dtb-desktop-search-pill">
          <span className="dtb-desktop-search-icon-wrap" aria-hidden="true">
            <Search className="dtb-desktop-search-icon" />
          </span>
          <span className="sr-only">Search parts by name or number</span>
          <input className="dtb-desktop-search-input" type="search" value={query} onChange={(event) => setSearchState((current) => ({ ...current, query: event.target.value }))} placeholder="Search name or part number" />
        </label>
        <div className="dtb-parts-nav__scroll">
          {rows.length ? <ol className="dtb-parts-nav__list">
            {rows.map((part, index) => {
              const refs = locations.get(normalizePartRef(part.part_ref)) || [];
              const focusedIndex = refs.indexOf(focusedHotspotId);
              const nextIndex = focusedIndex >= 0 ? (focusedIndex + 1) % refs.length : 0;
              const targetHotspotId = refs[nextIndex] || null;
              const key = part.part_ref || `part-${index}`;
              const selected = activePartRef && normalizePartRef(activePartRef) === normalizePartRef(part.part_ref);
              const image = part.resolution_state === 'resolved' && (part.product?.card_image || part.product?.thumbnail || part.product?.images?.[0]);
              const imageSrcSet = part.product?.image_srcset || '';
              const calloutLabel = partCalloutLabel(part, occurrences);
              return <li key={key}>
                <button
                  type="button"
                  className={`dtb-parts-nav__item${selected ? ' dtb-parts-nav__item--selected' : ''}`}
                  aria-label={`View ${part.title || 'part'} ${part.mpn || part.sku || part.part_ref || ''}`}
                  aria-current={selected ? 'true' : undefined}
                  onClick={() => onSelect(part.part_ref, targetHotspotId)}
                >
                  <span className="dtb-parts-nav__reference" aria-hidden="true">{String(calloutLabel || part.mpn || part.sku || '—').replace(/^part-/i, '')}</span>
                  <span className="dtb-parts-nav__media">
                    <PartThumbnail key={typeof image === 'string' ? image : 'missing'} src={typeof image === 'string' ? image : ''} srcSet={imageSrcSet} />
                  </span>
                  <span className="dtb-parts-nav__item-body">
                    <strong>{(part.resolution_state === 'resolved' && part.product?.name) || part.title || `Part ${part.part_ref || ''}`}</strong>
                    {schematicPartStatus(part) ? <small>{schematicPartStatus(part)}</small> : null}
                  </span>
                  <ChevronRight size={17} aria-hidden="true" />
                </button>
              </li>;
            })}
          </ol> : <p className="dtb-parts-nav__empty" role="status">{parts.length === 0 && !query ? 'No parts are assigned to this schematic page.' : 'No matching parts. Try another name or number.'}</p>}
        </div>
      </aside>
    </>
  );
  // Escape the viewer/header stacking contexts on mobile: z-index alone
  // cannot elevate a fixed sheet whose ancestor creates a stacking context.
  return mobile && typeof document !== 'undefined'
    ? createPortal(sheet, document.body)
    : sheet;
}
