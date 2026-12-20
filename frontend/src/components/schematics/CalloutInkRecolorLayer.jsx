import { useEffect, useMemo, useRef } from 'react';
import { normalizePartRef } from '../../utils/string.js';

const ORDERABLE_RGB = [34, 85, 238];
const REFERENCE_RGB = [111, 121, 137];
const SELECTED_ORDERABLE_RGB = [10, 63, 255];
const SELECTED_REFERENCE_RGB = [72, 82, 99];

function normalizeInkPolygon(rawPoints, width, height) {
  if (!Array.isArray(rawPoints) || rawPoints.length < 3) return null;
  const points = rawPoints.map((point) => {
    const x = Number(point?.[0]);
    const y = Number(point?.[1]);
    if (!Number.isFinite(x) || !Number.isFinite(y) || x < 0 || x > 100 || y < 0 || y > 100) return null;
    return [(x / 100) * width, (y / 100) * height];
  });
  return points.every(Boolean) ? points : null;
}

function getInkPolygons(occurrence, imageAspectRatio) {
  const explicitRegions = Array.isArray(occurrence?.label_ink_regions)
    ? occurrence.label_ink_regions.filter((region) => Array.isArray(region) && region.length >= 3)
    : [];
  if (explicitRegions.length > 0) return explicitRegions;

  const coordinates = occurrence.coordinates || {};
  const x = Number(coordinates.x_pct);
  const y = Number(coordinates.y_pct);
  if (![x, y].every(Number.isFinite)) return [];

  // The 07TT head-page P02-C occurrence polygons were authored tightly around
  // the original printed callouts. Reuse those verified points as an ink mask
  // until the live API transports label_ink_regions; do not generalize this
  // fallback to arbitrary product-location polygons.
  if (occurrence?.shape_type === 'polygon'
    && /^P02-C\d+-P\d+$/.test(String(occurrence.hotspot_id || ''))
    && Array.isArray(coordinates.points_pct)) {
    return [coordinates.points_pct];
  }

  let width = Number(coordinates.width_pct);
  let height = Number(coordinates.height_pct);
  const hasBounds = Number.isFinite(width) && Number.isFinite(height) && width > 0 && height > 0;

  if (!hasBounds) {
    if (occurrence?.shape_type !== 'rect' && occurrence?.shape_type !== 'circle') return [];
    // Legacy datasets identify the center of a printed part-number bubble but
    // predate width/height fields. Bound a conservative inner text area using
    // the source part-ref length; keep the bubble ring and surrounding drawing
    // outside the mask. Sized rectangles and explicit regions always win.
    const label = String(occurrence.label || occurrence.part_ref || '').replace(/\s+/g, '');
    if (!label) return [];
    width = Math.min(6, Math.max(2.2, 1.8 + label.length * 0.52));
    height = width * imageAspectRatio;
    const radiusX = width * 0.36;
    const radiusY = height * 0.36;
    return [Array.from({ length: 32 }, (_, index) => {
      const angle = (index / 32) * Math.PI * 2;
      return [
        Math.max(0, Math.min(100, x + Math.cos(angle) * radiusX)),
        Math.max(0, Math.min(100, y + Math.sin(angle) * radiusY)),
      ];
    })];
  }

  if (occurrence?.shape_type === 'circle') {
    // Circular callouts in several manufacturer diagrams contain the printed
    // part number. Keep the printed ring untouched by limiting the mask to the
    // inner text area; the original ink threshold still controls the result.
    const radiusX = width * 0.36;
    const radiusY = height * 0.36;
    const points = Array.from({ length: 32 }, (_, index) => {
      const angle = (index / 32) * Math.PI * 2;
      return [
        Math.max(0, Math.min(100, x + Math.cos(angle) * radiusX)),
        Math.max(0, Math.min(100, y + Math.sin(angle) * radiusY)),
      ];
    });
    return [points];
  }

  // Preserve the established callout recoloring for rectangle datasets while
  // allowing polygon hotspot pages to opt into independently authored label
  // regions. A hotspot polygon is not a reliable substitute for label bounds.
  if (occurrence?.shape_type !== 'rect') return [];
  const halfWidth = width / 2;
  const halfHeight = height / 2;
  return [[
    [Math.max(0, x - halfWidth), Math.max(0, y - halfHeight)],
    [Math.min(100, x + halfWidth), Math.max(0, y - halfHeight)],
    [Math.min(100, x + halfWidth), Math.min(100, y + halfHeight)],
    [Math.max(0, x - halfWidth), Math.min(100, y + halfHeight)],
  ]];
}

function isInsidePolygon(x, y, points) {
  let inside = false;
  for (let current = 0, previous = points.length - 1; current < points.length; previous = current, current += 1) {
    const [currentX, currentY] = points[current];
    const [previousX, previousY] = points[previous];
    const crosses = (currentY > y) !== (previousY > y)
      && x < ((previousX - currentX) * (y - currentY)) / (previousY - currentY) + currentX;
    if (crosses) inside = !inside;
  }
  return inside;
}

function isOnPolygonEdge(x, y, points) {
  for (let index = 0; index < points.length; index += 1) {
    const [x1, y1] = points[index];
    const [x2, y2] = points[(index + 1) % points.length];
    const cross = (x - x1) * (y2 - y1) - (y - y1) * (x2 - x1);
    if (Math.abs(cross) > 0.5) continue;
    if (x >= Math.min(x1, x2) - 0.5 && x <= Math.max(x1, x2) + 0.5
      && y >= Math.min(y1, y2) - 0.5 && y <= Math.max(y1, y2) + 0.5) return true;
  }
  return false;
}

function recolorInkRegion(context, sourceData, polygon, rgb, glowData) {
  const xs = polygon.map(([x]) => x);
  const ys = polygon.map(([, y]) => y);
  const left = Math.max(0, Math.floor(Math.min(...xs)));
  const top = Math.max(0, Math.floor(Math.min(...ys)));
  const right = Math.min(context.canvas.width, Math.ceil(Math.max(...xs)));
  const bottom = Math.min(context.canvas.height, Math.ceil(Math.max(...ys)));
  if (right <= left || bottom <= top) return;

  const region = context.createImageData(right - left, bottom - top);
  for (let y = top; y < bottom; y += 1) {
    for (let x = left; x < right; x += 1) {
      if (!isInsidePolygon(x + 0.5, y + 0.5, polygon) && !isOnPolygonEdge(x + 0.5, y + 0.5, polygon)) continue;
      const source = (y * context.canvas.width + x) * 4;
      const luminance = 0.2126 * sourceData[source] + 0.7152 * sourceData[source + 1] + 0.0722 * sourceData[source + 2];
      // Use the original ink darkness as alpha so the artwork remains visible
      // through the recolored callout text and no label background is created.
      const alpha = Math.max(0, Math.min(1, (190 - luminance) / 150));
      if (alpha < 0.08) continue;

      const destination = ((y - top) * region.width + x - left) * 4;
      region.data[destination] = rgb[0];
      region.data[destination + 1] = rgb[1];
      region.data[destination + 2] = rgb[2];
      region.data[destination + 3] = Math.round(alpha * 255);
      if (glowData) {
        const glowDestination = source;
        glowData.data[glowDestination] = rgb[0];
        glowData.data[glowDestination + 1] = rgb[1];
        glowData.data[glowDestination + 2] = rgb[2];
        glowData.data[glowDestination + 3] = Math.round(alpha * 255);
      }
    }
  }
  context.putImageData(region, left, top);
}

/** Recolors explicit original-callout ink regions, retaining legacy rectangle coverage. */
export default function CalloutInkRecolorLayer({ imageRef, occurrences, parts, activeHotspotId, activePartRef }) {
  const canvasRef = useRef(null);
  const colorByPart = useMemo(() => {
    const result = new Map();
    for (const part of parts || []) {
      result.set(normalizePartRef(part.part_ref), part.orderable === true ? ORDERABLE_RGB : REFERENCE_RGB);
    }
    return result;
  }, [parts]);

  useEffect(() => {
    const canvas = canvasRef.current;
    const image = imageRef?.current;
    if (!canvas || !image?.complete || !image.naturalWidth || !image.naturalHeight) return undefined;
    const context = canvas.getContext('2d', { willReadFrequently: true });
    if (!context) return undefined;

    canvas.width = image.naturalWidth;
    canvas.height = image.naturalHeight;
    let glowContext;
    let glowData;
    let selectedGlowColor = 'rgba(34, 85, 238, .92)';
    try {
      context.drawImage(image, 0, 0);
      const sourceData = context.getImageData(0, 0, canvas.width, canvas.height).data;
      context.clearRect(0, 0, canvas.width, canvas.height);
      const glowCanvas = document.createElement('canvas');
      glowCanvas.width = canvas.width;
      glowCanvas.height = canvas.height;
      glowContext = glowCanvas.getContext('2d');
      glowData = glowContext?.createImageData(canvas.width, canvas.height);

      const selectedRegions = [];
      for (const occurrence of occurrences || []) {
        const inkRegions = getInkPolygons(occurrence, canvas.width / canvas.height);
        if (!inkRegions.length) continue;
        const normalizedPartRef = normalizePartRef(occurrence.part_ref);
        const orderable = colorByPart.get(normalizedPartRef) === ORDERABLE_RGB;
        const selected = activeHotspotId
          ? String(activeHotspotId) === String(occurrence.hotspot_id)
          : Boolean(activePartRef && normalizePartRef(activePartRef) === normalizedPartRef);
        const rgb = selected
          ? (orderable ? SELECTED_ORDERABLE_RGB : SELECTED_REFERENCE_RGB)
          : colorByPart.get(normalizedPartRef) || REFERENCE_RGB;
        if (selected) {
          selectedGlowColor = orderable ? 'rgba(34, 85, 238, .92)' : 'rgba(72, 82, 99, .72)';
        }

        for (const rawPolygon of inkRegions) {
          const polygon = normalizeInkPolygon(rawPolygon, canvas.width, canvas.height);
          if (!polygon) continue;
          recolorInkRegion(context, sourceData, polygon, rgb, selected ? glowData : null);
          if (selected) selectedRegions.push({ polygon, rgb });
        }
      }

      if (glowData && glowContext && selectedRegions.length > 0) {
        glowContext.putImageData(glowData, 0, 0);
        context.save();
        context.globalAlpha = 0.86;
        context.shadowColor = selectedGlowColor;
        context.shadowBlur = Math.max(18, canvas.width * 0.018);
        context.drawImage(glowCanvas, 0, 0);
        context.restore();
        for (const { polygon, rgb } of selectedRegions) {
          recolorInkRegion(context, sourceData, polygon, rgb, null);
        }
      }
    } catch {
      // Preserve the original schematic if the browser blocks pixel access.
      context.clearRect(0, 0, canvas.width, canvas.height);
    }
    return undefined;
  }, [activeHotspotId, activePartRef, colorByPart, imageRef, occurrences]);

  return <canvas ref={canvasRef} className="dtb-schematic-callout-ink" aria-hidden="true" />;
}
