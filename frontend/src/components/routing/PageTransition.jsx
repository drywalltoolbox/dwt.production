import { useLayoutEffect } from 'react';
import { m as Motion, useAnimationControls } from 'framer-motion';
import '../../styles/brand-page-transition.css';
import { dtbTransition } from '../../motion/dtbMotion.js';

/** Keeps route content geometry stable and applies the small route-enter motion. */
export default function PageTransition({ children, routeKey, animate = true, variant = 'default', direction = 1, enterOffset = '8px' }) {
  const controls = useAnimationControls();

  useLayoutEffect(() => {
    if (!animate) {
      controls.set({ opacity: 1, x: 0 });
      return;
    }

    const distance = direction === 0 ? 0 : Number.parseFloat(enterOffset) || 0;
    controls.set({ opacity: 0, x: distance });
    void controls.start({ opacity: 1, x: 0, transition: dtbTransition.standard });
  }, [animate, controls, direction, enterOffset, routeKey]);

  const routeEnter = animate ? 'true' : undefined;
  return (
    <div className={`dtb-page-transition${variant === 'brand' ? ' dtb-page-transition--brand' : ''}`}>
      <Motion.div
        initial={false}
        animate={controls}
        className="dtb-page-transition__content"
        data-route-enter={routeEnter}
        data-route-direction={direction}
      >
        {children}
      </Motion.div>
    </div>
  );
}
