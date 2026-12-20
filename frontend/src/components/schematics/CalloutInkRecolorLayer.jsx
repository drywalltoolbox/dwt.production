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

/** Recolors only explicit original-callout ink regions; hotspot geometry stays independent. */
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
        const inkRegions = Array.isArray(occurrence.label_ink_regions) ? occurrence.label_ink_regions : [];
        if (inkRegions.length === 0) continue;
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
