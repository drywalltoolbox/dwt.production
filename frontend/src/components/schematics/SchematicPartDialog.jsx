/**
 * frontend/src/components/schematics/SchematicPartDialog.jsx
 *
 * Positioning wrapper ported from the legacy `Schematics.jsx` desktop
 * "detached modal" + mobile overlay behavior:
 *   - Desktop: a portaled `.part-modal.part-modal-detached` div, `position: fixed`
 *     with inline `top`/`left` px computed from the diagram wrapper
 *     (the legacy `.schematic-container` equivalent here is the
 *     `.dtb-schematic-diagram-wrap` element, passed in via `wrapRef`),
 *     placed below the clicked hotspot and flipped above / clamped to the
 *     wrapper bounds when it would otherwise overflow.
 *   - Mobile (<=768px): a fixed, viewport-centered `.mobile-part-modal-overlay`
 *     with a `.mobile-modal-backdrop`, styled by the active `schematics-page.css`
 *     mobile rules.
 *
 * The dialog is an interaction boundary above the diagram/hotspot layer.
 * Pointer events must not leak into the diagram's zoom/pan handlers while a
 * user is interacting with the card controls.
 */
import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { m as Motion } from 'framer-motion';
import { createPortal } from 'react-dom';
import SchematicHotspotCard from './SchematicHotspotCard';
import { dtbTransition } from '../../motion/dtbMotion.js';

const FOCUSABLE_SELECTOR = 'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

const OFFSET = 12; // gap between hotspot and modal
const PADDING = 8; // minimum clearance from wrapper edges
const MODAL_WIDTH_FALLBACK = 280;
const MODAL_HEIGHT_FALLBACK = 320;

/**
 * Ported from the legacy `calculateAndSetModalPosition` in Schematics.jsx:
 * prefers placing the modal below the hotspot, flips above when it would
 * overflow the bottom edge, and clamps both axes to the wrapper bounds.
 */
function calculatePosition(hotspotRect, wrapRect, modalSize, preferCanvasEdge = false) {
  if (!hotspotRect || !wrapRect) return null;

  const modalWidth = modalSize?.width || MODAL_WIDTH_FALLBACK;
  const modalHeight = modalSize?.height || MODAL_HEIGHT_FALLBACK;

  const hotspotCenterX = (hotspotRect.left + hotspotRect.width / 2) - wrapRect.left;
  const hotspotBottom = hotspotRect.bottom - wrapRect.top;
  const hotspotTop = hotspotRect.top - wrapRect.top;

  const hotspotCenterY = ((hotspotRect.top + hotspotRect.height / 2) - wrapRect.top);
  const preferAbove = preferCanvasEdge && hotspotCenterY < wrapRect.height / 2;
  let top = preferAbove
    ? hotspotTop - modalHeight - OFFSET
    : hotspotBottom + OFFSET;
  let left = hotspotCenterX - modalWidth / 2;

  left = Math.max(PADDING, Math.min(left, wrapRect.width - modalWidth - PADDING));

  const preferredPositionFits = top >= PADDING && top + modalHeight <= wrapRect.height - PADDING;
  if (!preferredPositionFits) {
    top = preferAbove
      ? hotspotBottom + OFFSET
      : hotspotTop - modalHeight - OFFSET;
  }

  top = Math.max(PADDING, Math.min(top, wrapRect.height - modalHeight - PADDING));

  return { top, left };
}

function stopDialogPointerPropagation(event) {
  event.stopPropagation();
}

export default function SchematicPartDialog({ part, schematicContext, anchorRect, wrapRef, isMobile, preferCanvasEdge = false, onClose }) {
  const cardRef = useRef(null);
  const mobileDialogRef = useRef(null);
  const onCloseRef = useRef(onClose);

  useEffect(() => { onCloseRef.current = onClose; }, [onClose]);
  const [position, setPosition] = useState({ top: 0, left: 0 });
  const hasPart = Boolean(part);

  useLayoutEffect(() => {
    if (isMobile || !anchorRect || !wrapRef?.current) return;
    const updatePosition = () => {
      const current = wrapRef.current?.getBoundingClientRect();
      if (!current) return;
      const modalSize = cardRef.current
        ? { width: cardRef.current.offsetWidth, height: cardRef.current.offsetHeight }
        : null;
      const next = calculatePosition(anchorRect, current, modalSize, preferCanvasEdge);
      if (!next) return;
      const width = modalSize?.width || MODAL_WIDTH_FALLBACK;
      const height = modalSize?.height || MODAL_HEIGHT_FALLBACK;
      const left = Math.max(8, Math.min(current.left + next.left, window.innerWidth - width - 8));
      const top = Math.max(8, Math.min(current.top + next.top, window.innerHeight - height - 8));
      setPosition({ top, left });
    };
    updatePosition();
    window.addEventListener('scroll', updatePosition, true);
    window.addEventListener('resize', updatePosition);
    const observer = typeof ResizeObserver !== 'undefined' && cardRef.current
      ? new ResizeObserver(updatePosition)
      : null;
    if (observer && cardRef.current) observer.observe(cardRef.current);
    return () => {
      window.removeEventListener('scroll', updatePosition, true);
      window.removeEventListener('resize', updatePosition);
      observer?.disconnect();
    };
  }, [anchorRect, isMobile, preferCanvasEdge, wrapRef, part]);

  useLayoutEffect(() => {
    if (isMobile) return;
    const handleKeyDown = (event) => {
      if (event.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isMobile, onClose]);

  useEffect(() => {
    if (!hasPart) return undefined;

    const handleOutsidePointerDown = (event) => {
      const dialog = isMobile ? mobileDialogRef.current : cardRef.current;
      if (dialog?.contains(event.target)) return;
      onCloseRef.current?.();
    };

    document.addEventListener('pointerdown', handleOutsidePointerDown, true);
    return () => document.removeEventListener('pointerdown', handleOutsidePointerDown, true);
  }, [hasPart, isMobile, part?.part_ref]);

  useEffect(() => {
    if (!isMobile || !hasPart) return undefined;

    const opener = document.activeElement;
    const focusFrame = window.requestAnimationFrame(() => {
      mobileDialogRef.current?.focus({ preventScroll: true });
    });
    const onKeyDown = (event) => {
      if (event.key === 'Escape') {
        event.preventDefault();
        event.stopPropagation();
        onCloseRef.current?.();
        return;
      }
      if (event.key !== 'Tab' || !mobileDialogRef.current) return;
      const dialog = mobileDialogRef.current;
      const focusable = Array.from(dialog.querySelectorAll(FOCUSABLE_SELECTOR))
        .filter((element) => element.getClientRects().length > 0 && !element.closest('[inert]'));
      if (!focusable.length) {
        event.preventDefault();
        dialog.focus({ preventScroll: true });
        return;
      }
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (!dialog.contains(document.activeElement)) {
        event.preventDefault();
        (event.shiftKey ? last : first).focus({ preventScroll: true });
      } else if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus({ preventScroll: true });
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus({ preventScroll: true });
      }
    };
    const activeDialog = mobileDialogRef.current;
    document.addEventListener('keydown', onKeyDown, true);
    return () => {
      window.cancelAnimationFrame(focusFrame);
      document.removeEventListener('keydown', onKeyDown, true);
      if (opener instanceof HTMLElement && opener.isConnected
        && activeDialog?.contains(document.activeElement)) {
        opener.focus({ preventScroll: true });
      }
    };
  }, [isMobile, hasPart, part?.part_ref]);

  if (!part) return null;

  const dialogLabel = part.title ? `${part.title} details` : 'Part details';

  if (isMobile) {
    const mobilePosition = anchorRect
      ? {
        top: anchorRect.top + anchorRect.height / 2 > window.innerHeight / 2
          ? 'max(12px, env(safe-area-inset-top))'
          : 'auto',
        bottom: anchorRect.top + anchorRect.height / 2 > window.innerHeight / 2
          ? 'auto'
          : 'max(12px, env(safe-area-inset-bottom))',
        left: anchorRect.left + anchorRect.width / 2 > window.innerWidth / 2
          ? 'max(12px, env(safe-area-inset-left))'
          : 'auto',
        right: anchorRect.left + anchorRect.width / 2 > window.innerWidth / 2
          ? 'auto'
          : 'max(12px, env(safe-area-inset-right))',
      }
      : undefined;
    return createPortal((
      <>
        <Motion.div
          className="mobile-modal-backdrop"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0, transition: dtbTransition.exit }}
          transition={dtbTransition.async}
          onClick={onClose}
        />
        <Motion.div
          ref={mobileDialogRef}
          tabIndex={-1}
          className="mobile-part-modal-overlay"
          style={mobilePosition}
          role="dialog"
          aria-modal="true"
          aria-label={dialogLabel}
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: 5, transition: dtbTransition.exit }}
          transition={dtbTransition.standard}
          onClick={stopDialogPointerPropagation}
          onPointerDown={stopDialogPointerPropagation}
          onPointerUp={stopDialogPointerPropagation}
        >
          <SchematicHotspotCard key={part.part_ref || part.sku || part.mpn} part={part} schematicContext={schematicContext} isMobile={isMobile} onClose={onClose} />
        </Motion.div>
      </>
    ), document.fullscreenElement || document.body);
  }

  return createPortal((
    <Motion.div
      ref={cardRef}
      className={`part-modal part-modal-detached${anchorRect ? '' : ' part-modal--centered'}`}
      role="dialog"
      aria-label={dialogLabel}
      onClick={stopDialogPointerPropagation}
      onPointerDown={stopDialogPointerPropagation}
      onPointerUp={stopDialogPointerPropagation}
      style={{
        position: 'fixed',
        top: anchorRect ? `${position.top}px` : '50%',
        left: anchorRect ? `${position.left}px` : '50%',
        zIndex: 'calc(var(--dtb-z-dialog, 1200) + 1)',
        pointerEvents: 'auto',
      }}
      initial={{ opacity: 0, x: anchorRect ? 0 : '-50%', y: 8 }}
      animate={{ opacity: 1, x: anchorRect ? 0 : '-50%', y: 0 }}
      exit={{ opacity: 0, y: 4, transition: dtbTransition.exit }}
      transition={dtbTransition.standard}
    >
      <SchematicHotspotCard key={part.part_ref || part.sku || part.mpn} part={part} schematicContext={schematicContext} isMobile={isMobile} onClose={onClose} />
    </Motion.div>
  ), document.fullscreenElement || document.body);
}
