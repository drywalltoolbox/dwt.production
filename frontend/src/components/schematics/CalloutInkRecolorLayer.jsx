import { useEffect, useMemo, useRef } from 'react';
import { normalizePartRef } from '../../utils/string.js';

const ORDERABLE_RGB = [34, 85, 238];
const REFERENCE_RGB = [111, 121, 137];

/** Recolors existing dark callout glyph pixels; it never draws replacement text. */
export default function CalloutInkRecolorLayer({ imageRef, occurrences, parts }) {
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
    try {
      context.drawImage(image, 0, 0);
      const pixels = context.getImageData(0, 0, canvas.width, canvas.height);
      const data = pixels.data;
      context.clearRect(0, 0, canvas.width, canvas.height);

      for (const occurrence of occurrences || []) {
        if (occurrence.shape_type !== 'rect') continue;
        const coordinates = occurrence.coordinates || {};
        const widthPct = Number(coordinates.width_pct);
        const heightPct = Number(coordinates.height_pct);
        const xPct = Number(coordinates.x_pct);
        const yPct = Number(coordinates.y_pct);
        if (![xPct, yPct, widthPct, heightPct].every(Number.isFinite) || widthPct <= 0 || heightPct <= 0) continue;

        const width = (widthPct / 100) * canvas.width;
        const height = (heightPct / 100) * canvas.height;
        const left = Math.max(0, Math.floor((xPct / 100) * canvas.width - width / 2));
        const top = Math.max(0, Math.floor((yPct / 100) * canvas.height - height / 2));
        const right = Math.min(canvas.width, Math.ceil(left + width));
        const bottom = Math.min(canvas.height, Math.ceil(top + height));
        const rgb = colorByPart.get(normalizePartRef(occurrence.part_ref)) || REFERENCE_RGB;
        const recolored = context.createImageData(Math.max(1, right - left), Math.max(1, bottom - top));

        for (let y = top; y < bottom; y += 1) {
          for (let x = left; x < right; x += 1) {
            const source = (y * canvas.width + x) * 4;
            const destination = ((y - top) * recolored.width + x - left) * 4;
            const luminance = 0.2126 * data[source] + 0.7152 * data[source + 1] + 0.0722 * data[source + 2];
            // Ignore the white page and light paper texture. Preserve antialiasing
            // by using ink darkness as the transparent overlay's alpha.
            const alpha = Math.max(0, Math.min(1, (190 - luminance) / 150));
            if (alpha < 0.08) continue;
            recolored.data[destination] = rgb[0];
            recolored.data[destination + 1] = rgb[1];
            recolored.data[destination + 2] = rgb[2];
            recolored.data[destination + 3] = Math.round(alpha * 255);
          }
        }
        context.putImageData(recolored, left, top);
      }
    } catch {
      // Preserve the original schematic if the browser blocks pixel access.
      context.clearRect(0, 0, canvas.width, canvas.height);
    }
    return undefined;
  }, [colorByPart, imageRef, occurrences]);

  return <canvas ref={canvasRef} className="dtb-schematic-callout-ink" aria-hidden="true" />;
}
