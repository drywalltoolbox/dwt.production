import { useEffect, useRef } from 'react';
import { useReducedMotion } from 'framer-motion';
import MotionDrawer from '../motion/MotionDrawer.jsx';
import MotionPresence from '../motion/MotionPresence.jsx';

const FOCUSABLE_SELECTOR = 'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

// The mobile navigation follows the reference side-drawer motion while the
// shared motion wrappers retain the storefront's reduced-motion behavior.
const navigationDrawerVariants = {
  hidden: { x: '-100%' },
  visible: { x: 0 },
  exit: { x: '-100%' },
};

const navigationDrawerTransition = {
  type: 'tween',
  duration: 0.42,
  ease: [0.2, 0.8, 0.2, 1],
};

export default function StorefrontMobileDrawer({ isOpen, onClose, labelledBy, children }) {
  const panelRef = useRef(null);
  const onCloseRef = useRef(onClose);
  const reduceMotion = useReducedMotion();

  useEffect(() => {
    onCloseRef.current = onClose;
  }, [onClose]);

  useEffect(() => {
    if (!isOpen) return undefined;

    const previouslyFocused = document.activeElement;
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';

    const focusFrame = window.requestAnimationFrame(() => {
      const firstControl = panelRef.current?.querySelector(FOCUSABLE_SELECTOR);
      firstControl?.focus({ preventScroll: true });
    });

    const onKeyDown = (event) => {
      if (event.key === 'Escape') {
        event.stopPropagation();
        onCloseRef.current?.();
        return;
      }

      if (event.key !== 'Tab' || !panelRef.current) return;

      const focusable = Array.from(panelRef.current.querySelectorAll(FOCUSABLE_SELECTOR))
        .filter((element) => element.getClientRects().length > 0 && !element.closest('[inert]'));

      if (!focusable.length) {
        event.preventDefault();
        panelRef.current.querySelector(FOCUSABLE_SELECTOR)?.focus({ preventScroll: true });
        return;
      }

      const first = focusable[0];
      const last = focusable[focusable.length - 1];

      if (!panelRef.current.contains(document.activeElement)) {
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

    const onPointerDown = (event) => {
      if (panelRef.current?.contains(event.target)) return;
      event.preventDefault();
      event.stopPropagation();
      onCloseRef.current?.();
    };

    const activePanel = panelRef.current;
    document.addEventListener('keydown', onKeyDown);
    document.addEventListener('pointerdown', onPointerDown, true);

    return () => {
      window.cancelAnimationFrame(focusFrame);
      document.removeEventListener('keydown', onKeyDown);
      document.removeEventListener('pointerdown', onPointerDown, true);
      document.body.style.overflow = previousOverflow;

      // Do not steal focus if navigation opened another surface while closing.
      if (activePanel?.contains(document.activeElement)
        && previouslyFocused instanceof HTMLElement
        && previouslyFocused.isConnected) {
        previouslyFocused.focus({ preventScroll: true });
      }
    };
  }, [isOpen]);

  return (
    <div className="storefront-mobile-drawer" data-open={isOpen ? 'true' : 'false'}>
      <MotionPresence mode="sync" initial={false}>
        {isOpen ? (
          <MotionDrawer
            ref={panelRef}
            variants={navigationDrawerVariants}
            transition={navigationDrawerTransition}
            className="storefront-mobile-drawer__panel"
            reduceMotion={reduceMotion}
            role="dialog"
            aria-modal="true"
            aria-labelledby={labelledBy}
            aria-label={labelledBy ? undefined : 'Mobile navigation'}
          >
            {children}
          </MotionDrawer>
        ) : null}
      </MotionPresence>
    </div>
  );
}
