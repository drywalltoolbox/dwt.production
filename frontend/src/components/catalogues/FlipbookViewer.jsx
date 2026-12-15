import { useCallback, useEffect, useId, useMemo, useRef, useState } from 'react';
import { useReducedMotion } from 'framer-motion';
import { PageFlip } from 'page-flip';
import {
  BookOpen, ChevronLeft, ChevronRight, ChevronsLeft, ChevronsRight,
  List, Maximize2, Minimize2, Minus, Plus, X,
} from 'lucide-react';
import { cataloguePageUrl } from '../../data/catalogues.js';
import { catalogueSpread, catalogueSpreads, parsePageJump, spreadLabel } from './catalogueNavigation.js';

const ZOOM_LEVELS = [1, 1.25, 1.5, 2];
const BASE_PAGE_HEIGHT = 720;

function createPageNode(catalogue, page, onLoaded, onFailed, images) {
  const sheet = document.createElement('div');
  sheet.className = 'flipbook__engine-page';
  sheet.dataset.side = page % 2 === 0 ? 'left' : 'right';
  if (page === 1 || page === catalogue.pageCount) sheet.dataset.density = 'hard';
  const image = document.createElement('img');
  image.className = 'flipbook__engine-image';
  image.alt = catalogue.title + ', page ' + page + ' of ' + catalogue.pageCount;
  image.draggable = false;
  image.loading = page <= 3 ? 'eager' : 'lazy';
  image.decoding = 'async';
  image.addEventListener('load', () => onLoaded(page));
  image.addEventListener('error', () => onFailed(page));
  images.set(page, image);
  image.src = cataloguePageUrl(catalogue, page);
  sheet.appendChild(image);
  return sheet;
}

export default function FlipbookViewer({ catalogue }) {
  const reducedMotion = useReducedMotion() === true;
  const [currentPage, setCurrentPage] = useState(0);
  const [orientation, setOrientation] = useState('portrait');
  const [coverOffset, setCoverOffset] = useState(0);
  const [zoomIndex, setZoomIndex] = useState(0);
  const [fullscreen, setFullscreen] = useState(false);
  const [notice, setNotice] = useState('');
  const [railOpen, setRailOpen] = useState(() => window.matchMedia('(min-width: 900px)').matches);
  const [railTab, setRailTab] = useState('pages');
  const [jumpDraft, setJumpDraft] = useState(null);
  const [jumpError, setJumpError] = useState('');
  const [loadedPages, setLoadedPages] = useState(() => new Set());
  const [failedPages, setFailedPages] = useState(() => new Set());
  const [engineFailed, setEngineFailed] = useState(false);
  const viewerRef = useRef(null);
  const hostRef = useRef(null);
  const viewportRef = useRef(null);
  const railRef = useRef(null);
  const selectedThumbRef = useRef(null);
  const engineRef = useRef(null);
  const imagesRef = useRef(new Map());
  const railId = useId();
  const jumpId = useId();
  const zoom = ZOOM_LEVELS[zoomIndex];
  const visible = useMemo(() => catalogueSpread(currentPage, catalogue.pageCount, orientation),
    [currentPage, catalogue.pageCount, orientation]);
  const spreads = useMemo(() => catalogueSpreads(catalogue.pageCount, orientation),
    [catalogue.pageCount, orientation]);
  const label = spreadLabel(visible);
  const failedPage = visible.find((index) => failedPages.has(index + 1));
  const isLoaded = visible.every((index) => loadedPages.has(index + 1));
  const canPrev = visible[0] > 0;
  const canNext = visible[visible.length - 1] < catalogue.pageCount - 1;

  useEffect(() => {
    const host = hostRef.current;
    if (!host) return undefined;
    let alive = true;
    let engine;
    let observer;
    let initialized = false;
    const images = new Map();
    const loaded = (page) => {
      if (!alive) return;
      setLoadedPages((previous) => previous.has(page) ? previous : new Set(previous).add(page));
      setFailedPages((previous) => {
        if (!previous.has(page)) return previous;
        const next = new Set(previous);
        next.delete(page);
        return next;
      });
    };
    const failed = (page) => {
      if (alive) setFailedPages((previous) => new Set(previous).add(page));
    };
    const sync = (page) => {
      if (!alive || !engine) return;
      const mode = engine.getOrientation();
      const bounds = engine.getBoundsRect();
      setCurrentPage(page);
      setOrientation(mode);
      const offset = mode === 'landscape' && page === 0 ? -bounds.pageWidth / 2
        : mode === 'landscape' && page === catalogue.pageCount - 1 && page % 2 === 1
          ? bounds.pageWidth / 2 : 0;
      setCoverOffset(offset);
      images.forEach((image, number) => {
        image.loading = Math.abs(number - 1 - page) <= 3 ? 'eager' : 'lazy';
      });
    };
    try {
      const book = document.createElement('div');
      book.className = 'flipbook__engine-book';
      for (let page = 1; page <= catalogue.pageCount; page += 1) {
        book.appendChild(createPageNode(catalogue, page, loaded, failed, images));
      }
      host.replaceChildren(book);
      imagesRef.current = images;
      const ratio = catalogue.pageAspectRatio || 1;
      const width = Math.round(BASE_PAGE_HEIGHT * ratio);
      engine = new PageFlip(book, {
        width, height: BASE_PAGE_HEIGHT, size: 'stretch',
        minWidth: 220, maxWidth: Math.round(width * 2.4),
        minHeight: Math.round(220 / ratio), maxHeight: Math.round(BASE_PAGE_HEIGHT * 2.4),
        startPage: 0, showCover: true, usePortrait: true, autoSize: false,
        mobileScrollSupport: false, flippingTime: reducedMotion ? 1 : 750,
        drawShadow: !reducedMotion, maxShadowOpacity: 0.3, swipeDistance: 28,
      });
      engine.on('flip', (event) => sync(Number(event.data) || 0));
      engine.on('init', () => sync(engine.getCurrentPageIndex()));
      engine.on('changeOrientation', () => sync(engine.getCurrentPageIndex()));
      engine.loadFromHTML(book.querySelectorAll('.flipbook__engine-page'));
      initialized = true;
      engineRef.current = engine;
      sync(engine.getCurrentPageIndex());
      observer = new ResizeObserver(() => {
        if (!alive) return;
        engine.update();
        sync(engine.getCurrentPageIndex());
      });
      observer.observe(host);
    } catch {
      host.replaceChildren();
      engineRef.current = null;
      queueMicrotask(() => {
        if (!alive) return;
        setEngineFailed(true);
        setOrientation('portrait');
      });
    }
    return () => {
      alive = false;
      observer?.disconnect();
      if (engine) {
        engine.off('flip');
        engine.off('init');
        engine.off('changeOrientation');
        if (engineRef.current === engine) engineRef.current = null;
        if (initialized) engine.destroy();
      }
      host.replaceChildren();
      imagesRef.current = new Map();
    };
  }, [catalogue, reducedMotion]);

  useEffect(() => {
    const onChange = () => {
      setFullscreen(document.fullscreenElement === viewerRef.current);
      setZoomIndex(0);
    };
    document.addEventListener('fullscreenchange', onChange);
    return () => document.removeEventListener('fullscreenchange', onChange);
  }, []);

  useEffect(() => {
    const viewport = viewportRef.current;
    if (!viewport) return;
    const frame = requestAnimationFrame(() => {
      viewport.scrollLeft = (viewport.scrollWidth - viewport.clientWidth) / 2;
      viewport.scrollTop = (viewport.scrollHeight - viewport.clientHeight) / 2;
    });
    return () => cancelAnimationFrame(frame);
  }, [zoom]);

  useEffect(() => {
    const rail = railRef.current;
    const thumb = selectedThumbRef.current;
    if (!rail || !thumb) return;
    const top = thumb.getBoundingClientRect().top - rail.getBoundingClientRect().top + rail.scrollTop;
    if (top < rail.scrollTop) rail.scrollTop = top;
    else if (top + thumb.offsetHeight > rail.scrollTop + rail.clientHeight) {
      rail.scrollTop = top + thumb.offsetHeight - rail.clientHeight;
    }
  }, [visible, railOpen, railTab]);

  const goToPage = useCallback((page) => {
    if (!Number.isInteger(page) || page < 1 || page > catalogue.pageCount) return;
    if (engineRef.current) engineRef.current.turnToPage(page - 1);
    else setCurrentPage(page - 1);
    setJumpDraft(null);
    setJumpError('');
  }, [catalogue.pageCount]);

  const turn = useCallback((direction) => {
    if (engineRef.current) {
      if (direction > 0) engineRef.current.flipNext();
      else engineRef.current.flipPrev();
    } else {
      setCurrentPage((page) => Math.max(0, Math.min(catalogue.pageCount - 1, page + direction)));
    }
    setJumpDraft(null);
    setJumpError('');
  }, [catalogue.pageCount]);

  const toggleFullscreen = async () => {
    try {
      if (document.fullscreenElement === viewerRef.current) await document.exitFullscreen();
      else if (viewerRef.current?.requestFullscreen) await viewerRef.current.requestFullscreen();
      else setNotice('Fullscreen is unavailable in this browser.');
      if (document.fullscreenElement === viewerRef.current) setNotice('');
    } catch {
      setNotice('Fullscreen could not be started in this browser.');
    }
  };

  const retryPage = (page) => {
    const image = imagesRef.current.get(page);
    if (!image) return;
    setFailedPages((previous) => {
      const next = new Set(previous);
      next.delete(page);
      return next;
    });
    image.src = cataloguePageUrl(catalogue, page) + '?retry=' + Date.now();
  };

  const submitJump = (event) => {
    event.preventDefault();
    const page = parsePageJump(jumpDraft ?? label, catalogue.pageCount);
    if (page === null) {
      setJumpError('Enter a page from 1 to ' + catalogue.pageCount + '.');
      return;
    }
    goToPage(page);
  };

  const selectRail = (tab) => {
    if (railOpen && railTab === tab) setRailOpen(false);
    else {
      setRailTab(tab);
      setRailOpen(true);
    }
  };

  const handleKeys = (event) => {
    if (event.altKey || event.ctrlKey || event.metaKey ||
      /^(INPUT|TEXTAREA|SELECT)$/.test(event.target.tagName) || event.target.isContentEditable) return;
    if (event.key === 'ArrowRight' && canNext) { event.preventDefault(); turn(1); }
    if (event.key === 'ArrowLeft' && canPrev) { event.preventDefault(); turn(-1); }
    if (event.key === 'Home') { event.preventDefault(); goToPage(1); }
    if (event.key === 'End') { event.preventDefault(); goToPage(catalogue.pageCount); }
  };

  return (
    <section className={'flipbook' + (railOpen ? ' has-rail' : '')} ref={viewerRef}
      aria-label={catalogue.title + ' flipbook'} onKeyDown={handleKeys}>
      {railOpen && (
        <aside className="flipbook__rail" id={railId} aria-label={railTab === 'pages' ? 'Pages' : 'Contents'}>
          <div className="flipbook__rail-heading">
            <span>{railTab === 'pages' ? <BookOpen size={17} /> : <List size={17} />} {railTab === 'pages' ? 'Pages' : 'Contents'}</span>
            <button type="button" onClick={() => setRailOpen(false)} aria-label="Close sidebar">
              <ChevronsLeft size={18} aria-hidden="true" />
            </button>
          </div>
          <div className="flipbook__rail-scroll" ref={railRef}>
            {railTab === 'pages' ? (
              <div className="flipbook__thumb-list">
                {spreads.map((spread) => {
                  const selected = spread[0] === visible[0];
                  const name = spreadLabel(spread);
                  return (
                    <button key={spread[0]} type="button" ref={selected ? selectedThumbRef : null}
                      className={'flipbook__thumb' + (selected ? ' is-current' : '')}
                      aria-current={selected ? 'page' : undefined}
                      aria-label={'Go to ' + (spread.length > 1 ? 'pages ' : 'page ') + name}
                      onClick={() => goToPage(spread[0] + 1)}>
                      <span className="flipbook__thumb-images">
                        {spread.map((index) => <img key={index} src={cataloguePageUrl(catalogue, index + 1)}
                          alt="" loading="lazy" decoding="async" />)}
                      </span>
                      <span className="flipbook__thumb-label">{name}</span>
                    </button>
                  );
                })}
              </div>
            ) : catalogue.contents.length ? (
              <nav aria-label="Catalogue contents" className="flipbook__contents">
                {catalogue.contents.map((item) => (
                  <button key={item.label} type="button" onClick={() => goToPage(item.page)}
                    aria-current={visible.includes(item.page - 1) ? 'page' : undefined}>
                    <span>{item.label}</span><small>{item.page}</small>
                  </button>
                ))}
              </nav>
            ) : (
              <div className="flipbook__empty">
                <p>This catalogue has no indexed contents.</p>
                <button type="button" onClick={() => setRailTab('pages')}>Browse pages</button>
              </div>
            )}
          </div>
        </aside>
      )}
      <div className="flipbook__reader">
        <div className="flipbook__toolbar" role="group" aria-label="Reader controls">
          <div className="flipbook__tool-group">
            <button type="button" onClick={() => selectRail('contents')} aria-expanded={railOpen && railTab === 'contents'}>
              <List size={18} aria-hidden="true" /> Contents
            </button>
            <button type="button" onClick={() => selectRail('pages')} aria-expanded={railOpen && railTab === 'pages'}>
              <BookOpen size={18} aria-hidden="true" /> Pages
            </button>
          </div>
          <form className="flipbook__jump" onSubmit={submitJump}>
            <label htmlFor={jumpId}>Go to page</label>
            <input id={jumpId} value={jumpDraft ?? label} onChange={(event) => {
              setJumpDraft(event.target.value); setJumpError('');
            }} aria-invalid={Boolean(jumpError)} aria-label="Page number or range" />
            <span>of {catalogue.pageCount}</span>
            <button type="submit" className="flipbook__go">Go</button>
          </form>
          <div className="flipbook__tool-group flipbook__zoom">
            <button type="button" aria-label="Zoom out" disabled={zoomIndex === 0}
              onClick={() => setZoomIndex((index) => Math.max(0, index - 1))}><Minus size={18} /></button>
            <span aria-live="polite">{Math.round(zoom * 100)}%</span>
            <button type="button" aria-label="Zoom in" disabled={zoomIndex === ZOOM_LEVELS.length - 1}
              onClick={() => setZoomIndex((index) => Math.min(ZOOM_LEVELS.length - 1, index + 1))}><Plus size={18} /></button>
            <button type="button" className="flipbook__fullscreen" onClick={toggleFullscreen}
              aria-label={fullscreen ? 'Exit fullscreen' : 'Enter fullscreen'}>
              {fullscreen ? <Minimize2 size={19} /> : <Maximize2 size={19} />}
            </button>
          </div>
        </div>
        {jumpError && <p className="flipbook__notice" role="alert">{jumpError}</p>}
        {notice && <p className="flipbook__notice" role="status">{notice}</p>}
        <div className={'flipbook__stage' + (orientation === 'landscape' ? ' is-spread' : '') + (zoom > 1 ? ' is-zoomed' : '')}>
          <div className="flipbook__viewport" ref={viewportRef} tabIndex={0}
            aria-label="Catalogue pages. Use left and right arrow keys to turn pages.">
            <div className="flipbook__canvas" style={{ '--reader-zoom': zoom }}>
              <div className="flipbook__book-host" ref={hostRef} style={{ '--cover-offset': coverOffset + 'px' }} />
              {engineFailed && (
                <div className="flipbook__fallback">
                  <img key={currentPage} src={cataloguePageUrl(catalogue, currentPage + 1)}
                    alt={catalogue.title + ', page ' + (currentPage + 1)} />
                </div>
              )}
            </div>
          </div>
          <button type="button" className="flipbook__turn flipbook__turn--prev" disabled={!canPrev}
            onClick={() => turn(-1)} aria-label="Previous page"><ChevronLeft size={23} /></button>
          <button type="button" className="flipbook__turn flipbook__turn--next" disabled={!canNext}
            onClick={() => turn(1)} aria-label="Next page"><ChevronRight size={23} /></button>
          {!engineFailed && failedPage !== undefined ? (
            <div className="flipbook__error" role="alert">
              Page {failedPage + 1} did not load.
              <button type="button" onClick={() => retryPage(failedPage + 1)}>Try again</button>
            </div>
          ) : !engineFailed && !isLoaded && <p className="flipbook__loading" role="status">Loading pages…</p>}
        </div>
        <div className="flipbook__footer">
          <p aria-live="polite">{visible.length > 1 ? 'Pages ' : 'Page '}{label} of {catalogue.pageCount}</p>
          <div>
            <button type="button" onClick={() => goToPage(1)} disabled={!canPrev} aria-label="First page"><ChevronsLeft size={18} /></button>
            <button type="button" onClick={() => goToPage(catalogue.pageCount)} disabled={!canNext} aria-label="Last page"><ChevronsRight size={18} /></button>
          </div>
          <span>Swipe or use the arrow keys to turn pages</span>
        </div>
      </div>
    </section>
  );
}
