/**
 * frontend/src/components/schematics/DiagramViewer.jsx
 *
 * Composes DiagramImage + ZoomControls + HotspotLayer and owns desktop
 * (wheel + drag) and touch (pinch + drag) zoom/pan state. Handles explicit
 * missing-page / missing-media / missing-hotspot-data states.
 *
 * Sizing/transform structure ported from the legacy `Schematics.jsx`
 * (docs/_working/frontend-legacy/frontend/src/pages/Schematics.jsx,
 * ~L3792-4077): the diagram is sized with pure CSS `aspect-ratio` on
 * `.schematic-image-bounds` (the hotspot coordinate space) rather than a
 * `ResizeObserver`-measured fixed-px stage, and zoom/pan is a single
 * `transform: scale(...) translate(...)` on `.schematic-image-wrapper`
 * with `transform-origin: center center`. The gesture handling itself
 * (pointer-anchored wheel zoom, pointer-based pinch/pan) shares one camera
 * so desktop and touch interactions preserve the same diagram coordinates.
 */
import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { AlertTriangle, ImageOff } from 'lucide-react';
import DiagramImage from './DiagramImage';
import ZoomControls from './ZoomControls';
import HotspotLayer from './HotspotLayer';
import CalloutInkRecolorLayer from './CalloutInkRecolorLayer';
import SchematicPartDialog from './SchematicPartDialog';
import MotionPresence from '../motion/MotionPresence.jsx';

const MIN_SCALE = 1;
// Keep zoom responsive and predictable while allowing close inspection on
// mobile and desktop. Source resolution still determines visible detail.
const MAX_SCALE = 8;

// Legacy pan clamp used the rendered image/container box (schematicImageRef /
// schematicContainerRef offsetWidth/offsetHeight) — here that's the
// `.schematic-image-bounds` box (imageBoundsRef) sized via aspect-ratio, and
// the outer `.dtb-schematic-diagram` container (containerRef).
function clampOffset(offset, scale, containerSize, boundsSize) {
  if (scale <= 1 || !containerSize || !boundsSize) return { x: 0, y: 0 };
  const maxOffset = {
    x: Math.max(0, ((boundsSize.width * scale) - containerSize.width) / 2),
    y: Math.max(0, ((boundsSize.height * scale) - containerSize.height) / 2),
  };
  return {
    x: Math.min(maxOffset.x, Math.max(-maxOffset.x, offset.x)),
    y: Math.min(maxOffset.y, Math.max(-maxOffset.y, offset.y)),
  };
}

export default function DiagramViewer({ page, parts, schematicContext, onSelectPart, activePart, onCloseActivePart, activePartRef, focusedHotspotId, selectedHotspotId, focusRequest, selectedFromList, partsTrigger }) {
  const containerRef = useRef(null);
  const wrapRef = useRef(null);
  const imgRef = useRef(null);
  const pointers = useRef(new Map());
  const gesture = useRef(null);
  const lastTap = useRef({ time: 0, x: 0, y: 0 });
  const suppressHotspotUntil = useRef(0);
  const wheelFrame = useRef(0);
  const wheelTarget = useRef(null);
  const applyScaleRef = useRef(null);
  const cameraRef = useRef({ scale: 1, offset: { x: 0, y: 0 } });
  const maxScaleRef = useRef(MIN_SCALE);

  const imageBoundsRef = useRef(null);
  const focusWashRef = useRef(null);

  const [scale, setScale] = useState(1);
  const [offset, setOffset] = useState({ x: 0, y: 0 });
  const [imageLoaded, setImageLoaded] = useState(false);
  const [imageFailed, setImageFailed] = useState(false);
  const [imageRetry, setImageRetry] = useState(0);
  const [intrinsicSize, setIntrinsicSize] = useState(null);
  const [isGesturing, setIsGesturing] = useState(false);
  const [isWheelZooming, setIsWheelZooming] = useState(false);
  // Measured box of `.schematic-image-bounds` — the aspect-ratio-sized,
  // hotspot coordinate-space div (legacy `schematicImageRef.current.offsetWidth/Height`).
  // Only used for pan-clamp math; the div's on-screen size is owned by CSS
  // `aspect-ratio`, not this state.
  const [boundsSize, setBoundsSize] = useState(null);
  const [fitSize, setFitSize] = useState(null);
  const [anchorRect, setAnchorRect] = useState(null);
  const [listAnchorState, setListAnchorState] = useState(null);
  const listAnchorRect = selectedFromList
    && listAnchorState?.request === focusRequest
    && listAnchorState?.hotspotId === focusedHotspotId
    ? listAnchorState.rect
    : null;
  const [focusTransition, setFocusTransition] = useState(false);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [isMobile, setIsMobile] = useState(
    typeof window !== 'undefined' ? window.innerWidth <= 768 : false,
  );
  const renderWidth = intrinsicSize?.width || page?.width;
  const renderHeight = intrinsicSize?.height || page?.height;

  const maxScale = MAX_SCALE;
  const clampScale = useCallback(
    (value) => Math.min(maxScaleRef.current, Math.max(MIN_SCALE, value)),
    [],
  );
  useLayoutEffect(() => {
    maxScaleRef.current = maxScale;
  }, [maxScale]);

  useEffect(() => {
    const handleResize = () => {
      setIsMobile(window.innerWidth <= 768);
    };
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  useEffect(() => {
    const handleFullscreenChange = () => setIsFullscreen(document.fullscreenElement === wrapRef.current);
    document.addEventListener('fullscreenchange', handleFullscreenChange);
    return () => document.removeEventListener('fullscreenchange', handleFullscreenChange);
  }, []);

  const reduceMotion = typeof window !== 'undefined'
    && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;

  useLayoutEffect(() => {
    const wash = focusWashRef.current;
    const imageBounds = imageBoundsRef.current;
    if (!activePart || !wash || !imageBounds || !imageLoaded) return;

    const selectedHotspots = Array.from(imageBounds.querySelectorAll('.hotspot--selected'));
    const selectedHotspot = selectedHotspots.find(
      (hotspot) => hotspot.dataset.hotspotId === String(selectedHotspotId || ''),
    ) || selectedHotspots[0];
    if (!selectedHotspot) {
      wash.classList.remove('has-focus-point');
      return;
    }

    const imageRect = imageBounds.getBoundingClientRect();
    const hotspotRect = selectedHotspot.getBoundingClientRect();
    if (!imageRect.width || !imageRect.height) return;

    const focusX = ((hotspotRect.left + hotspotRect.width / 2 - imageRect.left) / imageRect.width) * 100;
    const focusY = ((hotspotRect.top + hotspotRect.height / 2 - imageRect.top) / imageRect.height) * 100;
    // The wash lives inside the zoomed image bounds, so convert its screen-space
    // focus size back to image coordinates. Otherwise the clear area grows with
    // zoom and the blur spills well beyond the selected callout.
    const screenRadius = Math.max(42, Math.min(92, Math.max(hotspotRect.width, hotspotRect.height) / 2 + 14));
    const focusRadius = screenRadius / Math.max(scale, 0.01);
    wash.style.setProperty('--focus-x', `${focusX}%`);
    wash.style.setProperty('--focus-y', `${focusY}%`);
    wash.style.setProperty('--focus-radius', `${focusRadius}px`);
    wash.style.setProperty('--focus-blur', `${0.3 / Math.max(scale, 0.01)}px`);
    wash.classList.add('has-focus-point');
  }, [activePart, activePartRef, imageLoaded, offset, page?.page_id, scale, selectedHotspotId]);

  // Reset zoom/pan/load state when the active page changes. Adjusted
  // synchronously during render (not in an effect) so the reset is visible
  // on the same paint as the page switch.
  const imageKey = `${page?.page_id || ''}:${page?.source_checksum || page?.url || ''}`;
  const [prevImageKey, setPrevImageKey] = useState(imageKey);
  if (prevImageKey !== imageKey) {
    setPrevImageKey(imageKey);
    setScale(1);
    setOffset({ x: 0, y: 0 });
    setImageLoaded(false);
    setImageFailed(false);
    setImageRetry(0);
    setIntrinsicSize(null);
  }
  // Browser-cached images can complete before the React `onLoad` handler is
  // attached, so the load event never fires and the hotspot layer would stay
  // hidden forever. Back-check `img.complete` after each page switch so the
  // hotspot overlay still mounts for already-cached diagrams.
  useEffect(() => {
    if (imgRef.current?.complete && imgRef.current?.naturalWidth > 0) {
      setIntrinsicSize({
        width: imgRef.current.naturalWidth,
        height: imgRef.current.naturalHeight,
      });
      setImageLoaded(true);
    }
  }, [imageKey]);

  // `.schematic-image-bounds` is sized purely by CSS `aspect-ratio` (no
  // ResizeObserver-driven px stage). We still need its rendered box for the
  // pan-clamp math (legacy used `schematicImageRef.current.offsetHeight`),
  // so a lightweight ResizeObserver tracks it without owning layout.
  const measureBounds = useCallback(() => {
    const bounds = imageBoundsRef.current;
    if (!bounds) return;
    const nextBoundsSize = { width: bounds.offsetWidth, height: bounds.offsetHeight };
    setBoundsSize((current) => (
      current?.width === nextBoundsSize.width && current?.height === nextBoundsSize.height
        ? current
        : nextBoundsSize
    ));
    const containerSize = containerRef.current
      ? { width: containerRef.current.clientWidth, height: containerRef.current.clientHeight }
      : null;
    setOffset((current) => {
      const nextOffset = clampOffset(current, scale, containerSize, nextBoundsSize);
      return current.x === nextOffset.x && current.y === nextOffset.y ? current : nextOffset;
    });
  }, [scale]);

  useEffect(() => {
    measureBounds();
    const bounds = imageBoundsRef.current;
    if (!bounds) return undefined;

    if (typeof ResizeObserver !== 'undefined') {
      const observer = new ResizeObserver(measureBounds);
      observer.observe(bounds);
      return () => observer.disconnect();
    }

    window.addEventListener('resize', measureBounds);
    return () => window.removeEventListener('resize', measureBounds);
  }, [measureBounds, page?.page_id, imageLoaded]);

  // Fit the actual diagram coordinate plane into BOTH viewport axes.
  // The image and hotspots share these exact dimensions; CSS max-width
  // constraints must not distort their aspect ratio.
  useEffect(() => {
    const viewport = containerRef.current;
    if (!viewport || !renderWidth || !renderHeight) return undefined;
    const fit = () => {
      // Desktop fits the complete exploded view with a narrow safety margin;
      // the page owns a readable minimum canvas height and scrolls to the footer.
      // Keep the mobile fit tight and preserve the shared hotspot plane.
      const desktop = window.matchMedia('(min-width: 901px)').matches;
      const horizontalInset = desktop ? 36 : 24;
      const verticalInset = desktop ? 28 : 24;
      const width = Math.max(0, viewport.clientWidth - horizontalInset);
      const height = Math.max(0, viewport.clientHeight - verticalInset);
      if (!width || !height) return;
      const ratio = Math.min(width / renderWidth, height / renderHeight);
      const next = { width: renderWidth * ratio, height: renderHeight * ratio };
      setFitSize((current) => current && Math.abs(current.width - next.width) < 0.5
        && Math.abs(current.height - next.height) < 0.5 ? current : next);
    };
    fit();
    if (typeof ResizeObserver === 'undefined') {
      window.addEventListener('resize', fit);
      return () => window.removeEventListener('resize', fit);
    }
    const observer = new ResizeObserver(fit);
    observer.observe(viewport);
    return () => observer.disconnect();
  }, [imageKey, page?.width, page?.height, renderWidth, renderHeight]);

  const applyScale = useCallback((nextScale, nextOffset) => {
    const container = containerRef.current;
    const size = container ? { width: container.clientWidth, height: container.clientHeight } : null;
    const clampedScale = clampScale(nextScale);
    setScale(clampedScale);
    const clampedOffset = clampOffset(nextOffset ?? offset, clampedScale, size, boundsSize);
    setOffset((current) => current.x === clampedOffset.x && current.y === clampedOffset.y ? current : clampedOffset);
  }, [offset, boundsSize, clampScale]);

  useLayoutEffect(() => {
    cameraRef.current = { scale, offset };
    applyScaleRef.current = applyScale;
  }, [scale, offset, applyScale]);

  const zoomAtPoint = useCallback((nextScale, clientX, clientY, baseScale = scale, baseOffset = offset) => {
    const container = containerRef.current;
    if (!container) return;
    const rect = container.getBoundingClientRect();
    const point = { x: clientX - rect.left - rect.width / 2, y: clientY - rect.top - rect.height / 2 };
    const clampedScale = clampScale(nextScale);
    const ratio = clampedScale / baseScale;
    applyScale(clampedScale, {
      x: point.x - ((point.x - baseOffset.x) * ratio),
      y: point.y - ((point.y - baseOffset.y) * ratio),
    });
  }, [applyScale, offset, scale, clampScale]);

  // A navigator selection targets a stable occurrence on the active page.
  // Use the existing center-origin transform and pan limits: no second camera.
  useLayoutEffect(() => {
    if (!focusedHotspotId || !focusRequest || !imageLoaded || !boundsSize) return;
    const occurrence = page?.hotspot_dataset?.occurrences?.find(
      (spot) => String(spot.hotspot_id) === String(focusedHotspotId),
    );
    const x = Number(occurrence?.coordinates?.x_pct);
    const y = Number(occurrence?.coordinates?.y_pct);
    const viewport = containerRef.current;
    const bounds = imageBoundsRef.current;
    if (!occurrence || !Number.isFinite(x) || !Number.isFinite(y)
      || x < 0 || x > 100 || y < 0 || y > 100 || !viewport || !bounds) return;

    const rect = viewport.getBoundingClientRect();
    const imageRect = bounds.getBoundingClientRect();
    if (!rect.width || !rect.height || !imageRect.width || !imageRect.height) return;
    // Current hotspot position is measured in screen space; subtract the
    // current camera offset before applying the target scale ratio.
    const hotspotX = imageRect.left + (x / 100) * imageRect.width - rect.left - rect.width / 2;
    const hotspotY = imageRect.top + (y / 100) * imageRect.height - rect.top - rect.height / 2;
    const targetScale = clampScale(Math.max(scale, 1.65));
    const ratio = targetScale / scale;
    const targetOffset = {
      x: -(hotspotX - offset.x) * ratio,
      y: (rect.height * 0.38 - rect.height / 2) - (hotspotY - offset.y) * ratio,
    };
    setFocusTransition(true);
    setScale(targetScale);
    setOffset(clampOffset(targetOffset, targetScale, {
      width: rect.width, height: rect.height,
    }, boundsSize));
  // Intentionally only run for explicit selection/page/media readiness, not
  // scale/offset changes caused by this effect or a manual pan.
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [focusedHotspotId, focusRequest, imageLoaded, page?.page_id, boundsSize, clampScale]);

  // List selection animates the camera to the target hotspot. Wait for that
  // transform to finish, then anchor the detail card to the hotspot's final
  // screen bounds, just as a direct callout click does.
  useLayoutEffect(() => {
    if (!selectedFromList || !focusedHotspotId || !focusRequest || !imageLoaded) return undefined;
    const imageBounds = imageBoundsRef.current;
    const imageWrapper = imageBounds?.closest('.schematic-image-wrapper');
    let timeoutId;

    const captureSelectedHotspot = () => {
      const hotspots = Array.from(imageBounds?.querySelectorAll('.hotspot--selected') || []);
      const hotspot = hotspots.find(
        (item) => item.dataset.hotspotId === String(selectedHotspotId || ''),
      ) || hotspots[0];
      if (hotspot) {
        setListAnchorState({
          request: focusRequest,
          hotspotId: focusedHotspotId,
          rect: hotspot.getBoundingClientRect(),
        });
      }
    };

    const handleTransitionEnd = (event) => {
      if (event.target === imageWrapper && event.propertyName === 'transform') {
        captureSelectedHotspot();
      }
    };

    imageWrapper?.addEventListener('transitionend', handleTransitionEnd);
    // Handles reduced motion, an already-centered target, and browsers that do
    // not dispatch transitionend when the transform has no effective change.
    timeoutId = window.setTimeout(captureSelectedHotspot, reduceMotion ? 0 : 420);

    return () => {
      imageWrapper?.removeEventListener('transitionend', handleTransitionEnd);
      window.clearTimeout(timeoutId);
    };
  }, [focusRequest, focusedHotspotId, imageLoaded, page?.page_id, reduceMotion, selectedFromList, selectedHotspotId]);

  const handleWheel = useCallback((event) => {
    const rect = containerRef.current?.getBoundingClientRect();
    if (!rect) return;
    // The viewer owns the pointer's wheel interaction. Without cancelling the
    // native scroll at the viewport boundary, browsers scroll the document
    // instead of zooming when the canvas is at its minimum or maximum scale.
    if (event.cancelable) event.preventDefault();
    const point = { x: event.clientX - rect.left - rect.width / 2, y: event.clientY - rect.top - rect.height / 2 };
    const base = wheelTarget.current || cameraRef.current;
    const unitDelta = event.deltaMode === 1 ? event.deltaY * 16 : event.deltaMode === 2 ? event.deltaY * rect.height : event.deltaY;
    const nextScale = clampScale(base.scale * Math.exp(-unitDelta * (event.ctrlKey || event.metaKey ? 0.003 : 0.0016)));
    const ratio = nextScale / base.scale;
    const nextOffset = {
      x: point.x - ((point.x - base.offset.x) * ratio),
      y: point.y - ((point.y - base.offset.y) * ratio),
    };
    if (nextScale === base.scale && nextOffset.x === base.offset.x && nextOffset.y === base.offset.y) return;
    setFocusTransition(false);
    setIsWheelZooming(true);
    wheelTarget.current = {
      scale: nextScale,
      offset: clampOffset(nextOffset, nextScale, { width: rect.width, height: rect.height }, boundsSize),
    };
    if (reduceMotion) {
      applyScaleRef.current?.(wheelTarget.current.scale, wheelTarget.current.offset);
      wheelTarget.current = null;
      setIsWheelZooming(false);
      return;
    }
    if (wheelFrame.current) return;
    const tick = () => {
      const target = wheelTarget.current;
      if (!target) { wheelFrame.current = 0; return; }
      const { scale: currentScale, offset: currentOffset } = cameraRef.current;
      const easedScale = currentScale + (target.scale - currentScale) * 0.28;
      const easedOffset = {
        x: currentOffset.x + (target.offset.x - currentOffset.x) * 0.28,
        y: currentOffset.y + (target.offset.y - currentOffset.y) * 0.28,
      };
      if (Math.abs(target.scale - easedScale) < 0.002
        && Math.abs(target.offset.x - easedOffset.x) < 0.15
        && Math.abs(target.offset.y - easedOffset.y) < 0.15) {
        applyScaleRef.current?.(target.scale, target.offset);
        wheelTarget.current = null;
        wheelFrame.current = 0;
        setIsWheelZooming(false);
        return;
      }
      applyScaleRef.current?.(easedScale, easedOffset);
      wheelFrame.current = requestAnimationFrame(tick);
    };
    wheelFrame.current = requestAnimationFrame(tick);
  }, [boundsSize, reduceMotion, clampScale]);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return undefined;
    // Capture before image/hotspot descendants so their own handlers cannot
    // swallow wheel input. `passive: false` is required for preventDefault.
    container.addEventListener('wheel', handleWheel, { passive: false, capture: true });
    return () => container.removeEventListener('wheel', handleWheel, { capture: true });
  }, [handleWheel]);

  useEffect(() => () => {
    if (wheelFrame.current) cancelAnimationFrame(wheelFrame.current);
  }, []);

  const handlePointerDown = useCallback((event) => {
    setFocusTransition(false);
    if (event.pointerType === 'mouse' && scale <= 1) return;
    // Deliberately do NOT call setPointerCapture here for the single-pointer
    // case. Explicit pointer capture retargets the subsequent compatibility
    // `click` event to the capturing element (this container) instead of the
    // originally hit-tested target, which silently swallowed hotspot clicks
    // whenever the diagram was zoomed (scale > 1) — a plain tap/click never
    // got the chance to become a real drag, but capturing eagerly on
    // pointerdown still stole its click. Gesture intent starts as `pending`
    // for every 1-pointer press (mouse or touch) and is only promoted to a
    // real `pan` — with capture acquired at that point — once movement
    // crosses the drag threshold in handlePointerMove. A press that never
    // crosses the threshold ends as a normal, uncaptured click on whatever
    // element was actually pressed (e.g. a hotspot).
    pointers.current.set(event.pointerId, { x: event.clientX, y: event.clientY });
    if (pointers.current.size === 1) {
      gesture.current = {
        type: 'pending',
        startOffset: offset,
        startPoint: { x: event.clientX, y: event.clientY },
      };
      setIsGesturing(true);
    } else if (pointers.current.size === 2) {
      // Pinch always involves two active pointers, never a click target, so
      // capturing immediately here is safe.
      pointers.current.forEach((_point, pointerId) => {
        containerRef.current?.setPointerCapture?.(pointerId);
      });
      const [a, b] = Array.from(pointers.current.values());
      gesture.current = {
        type: 'pinch',
        startDistance: Math.hypot(a.x - b.x, a.y - b.y),
        startScale: scale,
        startOffset: offset,
        startMidpoint: { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 },
      };
    }
  }, [scale, offset]);

  const handlePointerMove = useCallback((event) => {
    if (!pointers.current.has(event.pointerId)) return;
    pointers.current.set(event.pointerId, { x: event.clientX, y: event.clientY });

    // Promote a still-`pending` single-pointer press into a real pan once it
    // has moved far enough to be an intentional drag rather than a tap/click.
    // Pointer capture is acquired only now, at the moment we've committed to
    // handling this as a drag — never on pointerdown — so it can't intercept
    // a plain click's compatibility event.
    if (gesture.current?.type === 'pending' && pointers.current.size === 1) {
      const dx = event.clientX - gesture.current.startPoint.x;
      const dy = event.clientY - gesture.current.startPoint.y;
      if (Math.hypot(dx, dy) <= 8) return;
      if (scale <= 1) return; // nothing to pan at scale<=1; stay pending for tap/double-tap
      containerRef.current?.setPointerCapture?.(event.pointerId);
      gesture.current = {
        type: 'pan',
        startOffset: gesture.current.startOffset,
        startPoint: gesture.current.startPoint,
      };
    }

    if (pointers.current.size === 2) {
      suppressHotspotUntil.current = Date.now() + 250;
      const [a, b] = Array.from(pointers.current.values());
      const distance = Math.hypot(a.x - b.x, a.y - b.y);
      if (!gesture.current || gesture.current.type !== 'pinch') return;
      const midpoint = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
      const nextScale = gesture.current.startScale * (distance / gesture.current.startDistance);
      const containerRect = containerRef.current?.getBoundingClientRect();
      if (!containerRect) return;
      const center = { x: containerRect.left + containerRect.width / 2, y: containerRect.top + containerRect.height / 2 };
      const startPoint = {
        x: gesture.current.startMidpoint.x - center.x,
        y: gesture.current.startMidpoint.y - center.y,
      };
      const currentPoint = { x: midpoint.x - center.x, y: midpoint.y - center.y };
      const clampedScale = clampScale(nextScale);
      const ratio = clampedScale / gesture.current.startScale;
      applyScale(clampedScale, {
        x: currentPoint.x - ((startPoint.x - gesture.current.startOffset.x) * ratio),
        y: currentPoint.y - ((startPoint.y - gesture.current.startOffset.y) * ratio),
      });
      return;
    }

    if (gesture.current?.type === 'pan') {
      const dx = event.clientX - gesture.current.startPoint.x;
      const dy = event.clientY - gesture.current.startPoint.y;
      if (Math.hypot(dx, dy) > 8) suppressHotspotUntil.current = Date.now() + 250;
      applyScale(scale, { x: gesture.current.startOffset.x + dx, y: gesture.current.startOffset.y + dy });
    }
  }, [scale, applyScale, clampScale]);

  const handlePointerUp = useCallback((event) => {
    const endedGesture = gesture.current;
    pointers.current.delete(event.pointerId);
    if (pointers.current.size === 0) {
      gesture.current = null;
      setIsGesturing(false);
      if (event.pointerType !== 'mouse' && endedGesture?.startPoint) {
        const drift = Math.hypot(
          event.clientX - endedGesture.startPoint.x,
          event.clientY - endedGesture.startPoint.y,
        );
        const now = Date.now();
        const previous = lastTap.current;
        if (drift < 12 && now - previous.time < 320 && Math.hypot(event.clientX - previous.x, event.clientY - previous.y) < 28) {
          zoomAtPoint(scale > 1 ? 1 : 2, event.clientX, event.clientY);
          lastTap.current = { time: 0, x: 0, y: 0 };
        } else if (drift < 12) {
          lastTap.current = { time: now, x: event.clientX, y: event.clientY };
        }
      }
    } else if (pointers.current.size === 1 && scale > 1) {
      const [point] = Array.from(pointers.current.values());
      gesture.current = { type: 'pan', startOffset: offset, startPoint: point };
    }
  }, [offset, scale, zoomAtPoint]);

  const zoomIn = () => { setFocusTransition(false); applyScale(scale + 0.5); };
  const zoomOut = () => { setFocusTransition(false); applyScale(scale - 0.5); };
  const resetZoom = () => { setFocusTransition(false); applyScale(1, { x: 0, y: 0 }); };
  const toggleFullscreen = async () => {
    const target = wrapRef.current;
    if (!target) return;
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await target.requestFullscreen();
    } catch {
      // Fullscreen is an optional browser capability; zoom and pan remain available.
    }
  };

  if (!page) {
    return (
      <div className="dtb-schematic-diagram dtb-schematic-diagram--missing" role="status">
        <AlertTriangle size={28} aria-hidden="true" />
        <p>This page isn't available.</p>
      </div>
    );
  }

  if (!page.url) {
    return (
      <div className="dtb-schematic-diagram dtb-schematic-diagram--missing" role="status">
        <ImageOff size={28} aria-hidden="true" />
        <p>This page's diagram image isn't available yet.</p>
      </div>
    );
  }

  const hotspotDataset = page.hotspot_dataset;

  return (
    <div className={`dtb-schematic-diagram-wrap${activePart ? ' has-active-part' : ''}`} ref={wrapRef}>
      <div
        ref={containerRef}
        className="dtb-schematic-diagram"
        id={`dtb-schematic-panel-${page.page_id}`}
        role="tabpanel"
        aria-labelledby={`dtb-schematic-tab-${page.page_id}`}
        onPointerDown={handlePointerDown}
        onPointerMove={handlePointerMove}
        onPointerUp={handlePointerUp}
        onPointerCancel={handlePointerUp}
        onDoubleClick={(event) => zoomAtPoint(scale > 1 ? 1 : 2, event.clientX, event.clientY)}
        style={{ touchAction: 'none', cursor: scale > 1 ? (isGesturing ? 'grabbing' : 'grab') : 'default' }}
      >
        {/* Transform wrapper — legacy `.schematic-image-wrapper`. Zoom/pan is a
            single `transform: scale(...) translate(...)` here, center-origin,
            with a CSS transition (suppressed during active gestures so drags
            track the pointer 1:1). The aspect-ratio is NOT set on this div —
            it lives on the inner bounds div so hotspot % coordinates always
            reference that box, never this full-width wrapper. */}
        <div
          className={`schematic-image-wrapper${!imageLoaded && !imageFailed ? ' schematic-image-wrapper--loading' : ''}`}
          style={{
            position: 'relative',
            transform: `scale(${scale}) translate(${scale ? offset.x / scale : 0}px, ${scale ? offset.y / scale : 0}px)`,
            transformOrigin: 'center center',
            transition: reduceMotion || isGesturing || isWheelZooming ? 'none' : focusTransition ? 'transform 350ms cubic-bezier(0.22, 1, 0.36, 1)' : 'transform 0.2s cubic-bezier(0.25, 0.46, 0.45, 0.94)',
            userSelect: 'none',
            WebkitUserSelect: 'none',
            pointerEvents: 'auto',
            willChange: scale > 1 || isGesturing ? 'transform' : 'auto',
          }}
        >
          {/* Diagram image bounds — legacy `.schematic-image-bounds`. Sized by
              CSS `aspect-ratio` from the page's known natural dimensions so it
              is EXACTLY the rendered image's pixel area; every hotspot
              top/left percentage is relative to this div. */}
          <div
            ref={imageBoundsRef}
            className="schematic-image-bounds"
            style={{
              position: 'relative',
              aspectRatio: renderWidth && renderHeight ? `${renderWidth} / ${renderHeight}` : undefined,
              ...(fitSize && renderWidth && renderHeight ? { width: `${fitSize.width}px`, height: `${fitSize.height}px`, flex: '0 0 auto' } : {}),
            }}
          >
            {imageFailed ? (
              <div className="dtb-schematic-image-error" role="alert">
                <p>This diagram image could not be loaded.</p>
                <button
                  type="button"
                  onClick={() => {
                    setImageLoaded(false);
                    setImageFailed(false);
                    setImageRetry((attempt) => attempt + 1);
                  }}
                >
                  Retry loading diagram
                </button>
              </div>
            ) : (
              <DiagramImage
                key={`${imageKey}:${imageRetry}`}
                page={page}
                onLoad={(event) => {
                  setIntrinsicSize({
                    width: event.currentTarget.naturalWidth,
                    height: event.currentTarget.naturalHeight,
                  });
                  setImageFailed(false);
                  setImageLoaded(true);
                  measureBounds();
                }}
                onError={() => {
                  setImageLoaded(false);
                  setImageFailed(true);
                }}
                imgRef={imgRef}
              />
            )}
            {imageLoaded && (
              <CalloutInkRecolorLayer
                imageRef={imgRef}
                occurrences={hotspotDataset?.occurrences}
                parts={parts}
                activeHotspotId={selectedHotspotId}
                activePartRef={activePartRef}
              />
            )}
            {activePart && <div ref={focusWashRef} className="dtb-schematic-focus-wash" aria-hidden="true" />}
            {imageLoaded && (
              <HotspotLayer
                hotspotDataset={hotspotDataset}
                parts={parts}
                activePartRef={activePartRef}
                activeHotspotId={selectedHotspotId}
                onSelectPart={(partRef, anchor, hotspotId) => {
                  if (Date.now() >= suppressHotspotUntil.current) {
                    setAnchorRect(anchor);
                    onSelectPart(partRef, anchor, hotspotId);
                  }
                }}
              />
            )}
          </div>
        </div>
      </div>

      {hotspotDataset && hotspotDataset.available === false && (
        <p className="dtb-schematic-diagram__note" role="status">
          Interactive part links are temporarily unavailable for this diagram.
        </p>
      )}

      <ZoomControls
        scale={scale}
        minScale={MIN_SCALE}
        maxScale={maxScale}
        onZoomIn={zoomIn}
        onZoomOut={zoomOut}
        onReset={resetZoom}
        isFullscreen={isFullscreen}
        onToggleFullscreen={toggleFullscreen}
      />

      {partsTrigger}

      <MotionPresence initial={false}>
        {activePart && (!selectedFromList || isMobile || !focusedHotspotId || listAnchorRect) && (
          <SchematicPartDialog
            key={activePart.part_ref}
            part={activePart}
            schematicContext={{
              ...(schematicContext || {}),
              pageId: page?.page_id || '',
              pageNumber: page?.page_number || '',
              pageLabel: page?.label || '',
            }}
            anchorRect={selectedFromList ? listAnchorRect : anchorRect}
            wrapRef={wrapRef}
            isMobile={isMobile}
            preferCanvasEdge={selectedFromList}
            onClose={onCloseActivePart}
          />
        )}
      </MotionPresence>
    </div>
  );
}


