/**
 * frontend/src/components/schematics/ZoomControls.jsx
 */
import { useState } from 'react';
import { ChevronDown, Expand, Minimize, Minus, Plus, RotateCcw, SlidersHorizontal } from 'lucide-react';

export default function ZoomControls({ scale, minScale, maxScale, onZoomIn, onZoomOut, onReset, isFullscreen, onToggleFullscreen }) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className={`dtb-schematic-zoom-controls${expanded ? ' is-expanded' : ''}`}>
      <button
        type="button"
        className="dtb-schematic-tools-toggle"
        aria-label={expanded ? 'Close diagram tools' : 'Open diagram tools'}
        aria-expanded={expanded}
        aria-controls="dtb-schematic-zoom-menu"
        onClick={() => setExpanded((open) => !open)}
      >
        <SlidersHorizontal size={18} aria-hidden="true" />
        <span>{Math.round(scale * 100)}%</span>
        <ChevronDown size={15} aria-hidden="true" className="dtb-schematic-tools-chevron" />
      </button>
      {expanded && (
        <div id="dtb-schematic-zoom-menu" className="dtb-schematic-zoom-menu" role="group" aria-label="Diagram zoom controls">
          <button type="button" onClick={onZoomIn} disabled={scale >= maxScale} aria-label="Zoom in" title="Zoom in" className="dtb-schematic-zoom-btn">
            <Plus size={18} aria-hidden="true" /><span>Zoom in</span>
          </button>
          <button type="button" onClick={onZoomOut} disabled={scale <= minScale} aria-label="Zoom out" title="Zoom out" className="dtb-schematic-zoom-btn">
            <Minus size={18} aria-hidden="true" /><span>Zoom out</span>
          </button>
          <button type="button" onClick={onReset} disabled={scale === 1} aria-label="Reset zoom" title="Reset zoom" className="dtb-schematic-zoom-btn">
            <RotateCcw size={16} aria-hidden="true" /><span>Reset view</span>
          </button>
          <button type="button" onClick={onToggleFullscreen} aria-label={isFullscreen ? 'Exit fullscreen' : 'View fullscreen'} title={isFullscreen ? 'Exit fullscreen' : 'View fullscreen'} className="dtb-schematic-zoom-btn dtb-schematic-fullscreen-btn">
            {isFullscreen ? <Minimize size={16} aria-hidden="true" /> : <Expand size={16} aria-hidden="true" />}<span>{isFullscreen ? 'Exit fullscreen' : 'Fullscreen'}</span>
          </button>
        </div>
      )}
    </div>
  );
}
