import { useEffect, useState } from 'react';
import { ArrowRight, BookOpen, ChevronRight, Clock3, FileText, Play, Search, Wrench } from 'lucide-react';
import { Link, useSearchParams } from 'react-router-dom';
import { getGuides } from '../../api/guides.js';
import SEOHead from '../shared/SEOHead.jsx';
import repairServiceImage from '../../assets/media/repairs/repair-service-package.webp';
import { HELP_EQUIPMENT, HELP_RESOURCE_FILTERS, HELP_RESOURCES } from '../../data/helpResources.js';
import { resolveCategoryThumbnailSet } from '../../utils/categoryThumbnailImages.js';
import '../../styles/help-resources.css';

const RESOURCE_ICONS = {
  'Setup & use guide': BookOpen,
  'Parts reference': FileText,
  'Equipment guide': Wrench,
  'Manufacturer resource': Play,
  'Repair support': Wrench,
};

function ResourceCard({ resource }) {
  const Icon = RESOURCE_ICONS[resource.type] || BookOpen;
  const image = resource.image?.src ? resource.image : resource.imageSlug === 'repair-service'
    ? { src: repairServiceImage }
    : resolveCategoryThumbnailSet({ slug: resource.imageSlug });
  const imageSrc = typeof image === 'string' ? image : image.src;
  const imageSrcSet = typeof image === 'string' ? undefined : image.srcSet;
  const content = (
    <>
      <span className="help-resource-card__image-wrap">
        <img src={imageSrc} srcSet={imageSrcSet} sizes="(max-width: 680px) 80vw, 340px" alt={resource.image?.alt || ''} loading="lazy" />
      </span>
      <span className="help-resource-card__content">
        <span className="help-resource-card__type"><Icon size={13} aria-hidden="true" />{resource.type}</span>
        <strong>{resource.title}</strong>
        <span className="help-resource-card__description">{resource.description}</span>
        <span className="help-resource-card__meta">
          {resource.readTime ? <><Clock3 size={14} aria-hidden="true" />{resource.readTime}</> : <>{resource.detail}</>}
          <ArrowRight size={16} aria-hidden="true" />
        </span>
      </span>
    </>
  );

  return resource.internal
    ? <Link className="help-resource-card" to={resource.href}>{content}</Link>
    : <a className="help-resource-card" href={resource.href} target="_blank" rel="noreferrer">{content}</a>;
}

export function HelpEquipmentBrowser({ compact = false }) {
  return (
    <section className={`help-equipment${compact ? ' help-equipment--compact' : ''}`} aria-labelledby="help-equipment-title">
      <div className="help-section-heading">
        <div><span className="help-section-eyebrow">Browse by equipment</span><h2 id="help-equipment-title">Find help for the tools you use.</h2><p>Open an equipment category to browse products, details, and related parts.</p></div>
        <Link className="help-text-link" to="/products">View all equipment <ArrowRight size={17} aria-hidden="true" /></Link>
      </div>
      <div className="help-equipment-grid">
        {HELP_EQUIPMENT.map((equipment) => {
          const image = resolveCategoryThumbnailSet({ slug: equipment.imageSlug });
          return (
            <Link className="help-equipment-card" to={equipment.href} key={equipment.slug}>
              <img src={image.src} srcSet={image.srcSet} sizes="(max-width: 640px) 42vw, 180px" alt="" loading="lazy" />
              <strong>{equipment.label}</strong>
              <ChevronRight size={17} aria-hidden="true" />
            </Link>
          );
        })}
      </div>
    </section>
  );
}

export function HelpFeaturedGuides() {
  const featured = HELP_RESOURCES.filter((resource) => ['tapetech-07tt-setup', 'identify-replacement-part', 'parts-diagram-library', 'repair-services'].includes(resource.id));
  return (
    <section className="help-featured" aria-labelledby="help-featured-title">
      <div className="help-section-heading">
        <div><span className="help-section-eyebrow">Guides & resources</span><h2 id="help-featured-title">Get the next step clear.</h2><p>Model-specific instructions, part references, and service information from Drywall Toolbox and tool manufacturers.</p></div>
        <Link className="help-text-link" to="/help/guides">Browse all guides <ArrowRight size={17} aria-hidden="true" /></Link>
      </div>
      <div className="help-resource-grid help-resource-grid--featured">
        {featured.map((resource) => <ResourceCard key={resource.id} resource={resource} />)}
      </div>
    </section>
  );
}

export default function HelpResourceLibrary() {
  const [searchParams, setSearchParams] = useSearchParams();
  const requestedFilter = searchParams.get('category');
  const activeFilter = HELP_RESOURCE_FILTERS.some(({ id }) => id === requestedFilter) ? requestedFilter : 'all';
  const [query, setQuery] = useState(searchParams.get('q') || '');
  const submittedQuery = (searchParams.get('q') || '').trim().toLowerCase();
  const [guidePageState, setGuidePageState] = useState({ query: submittedQuery, page: 1 });
  const guidePage = guidePageState.query === submittedQuery ? guidePageState.page : 1;
  const [guideAttempt, setGuideAttempt] = useState(0);
  const guideRequestKey = `${submittedQuery}:${guidePage}:${guideAttempt}`;
  const [guideState, setGuideState] = useState({ status: 'loading', requestKey: '', guides: [], hasMore: false });
  useEffect(() => {
    const controller = new AbortController();
    getGuides({ page: guidePage, perPage: 100, search: submittedQuery, signal: controller.signal })
      .then((guides) => {
        if (controller.signal.aborted) return;
        setGuideState((current) => ({
          status: 'ready',
          requestKey: guideRequestKey,
          guides: guidePage === 1 ? guides : [...current.guides, ...guides],
          hasMore: guides.length === 100,
        }));
      })
      .catch(() => { if (!controller.signal.aborted) setGuideState((current) => ({ ...current, status: 'error', requestKey: guideRequestKey })); });
    return () => controller.abort();
  }, [submittedQuery, guidePage, guideAttempt, guideRequestKey]);
  const requestPending = guideState.requestKey !== guideRequestKey;
  const editorialGuides = guideState.guides.map((guide) => ({
    id: `wp-guide-${guide.id}`, type: 'Guide', title: guide.title,
    description: guide.excerpt, category: guide.topics[0]?.slug || 'all',
    image: guide.image, href: `/help/guides/${guide.slug}`, internal: true,
    readTime: `${guide.readMinutes} min read`,
  }));
  const resources = [...editorialGuides, ...HELP_RESOURCES].filter((resource) => {
    const categoryMatch = activeFilter === 'all' || resource.category === activeFilter;
    const queryMatch = !submittedQuery || `${resource.title} ${resource.description} ${resource.type} ${resource.category}`.toLowerCase().includes(submittedQuery);
    return categoryMatch && queryMatch;
  });

  const updateFilter = (id) => {
    const next = new URLSearchParams(searchParams);
    if (id === 'all') next.delete('category');
    else next.set('category', id);
    setSearchParams(next, { replace: true });
  };
  const submitSearch = (event) => {
    event.preventDefault();
    const next = new URLSearchParams(searchParams);
    const nextQuery = query.trim();
    setGuidePageState({ query: nextQuery.toLowerCase(), page: 1 });
    if (nextQuery) next.set('q', nextQuery);
    else next.delete('q');
    setSearchParams(next, { replace: true });
  };

  return (
    <div className="help-page help-resource-page">
      <SEOHead title="Guides & Resources" description="Browse drywall tool setup, operation, maintenance, parts schematics, equipment, and repair resources." canonical="/help/guides" />
      <section className="help-resource-hero">
        <div className="help-resource-hero__blueprint" aria-hidden="true" />
        <div className="help-resource-shell help-resource-hero__inner">
          <nav className="help-breadcrumbs" aria-label="Breadcrumb"><Link to="/help">Help Center</Link><ChevronRight size={15} aria-hidden="true" /><span aria-current="page">Guides & Resources</span></nav>
          <span className="help-section-eyebrow">Guides & resources</span>
          <h1>Browse expert <span>guides</span></h1>
          <p>Step-by-step setup, maintenance, parts, and repair resources for professional drywall tools and equipment.</p>
          <form className="help-search help-resource-search" onSubmit={submitSearch} role="search">
            <Search size={21} aria-hidden="true" /><label className="help-sr-only" htmlFor="help-resource-search">Search guides and resources</label>
            <input id="help-resource-search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search guides, tutorials, schematics..." />
            <button type="submit">Search</button>
          </form>
        </div>
      </section>

      <div className="help-resource-shell help-resource-content">
        <nav className="help-resource-filters" aria-label="Filter guides by topic">
          {HELP_RESOURCE_FILTERS.map(({ id, label }) => <button type="button" key={id} className={activeFilter === id ? 'is-active' : ''} aria-pressed={activeFilter === id} onClick={() => updateFilter(id)}>{label}</button>)}
        </nav>
        <div className="help-section-heading help-resource-results-heading">
          <div><span className="help-section-eyebrow">Knowledge center</span><h2>{activeFilter === 'all' ? 'Featured Guides' : HELP_RESOURCE_FILTERS.find(({ id }) => id === activeFilter)?.label}</h2><p aria-live="polite">{resources.length} {resources.length === 1 ? 'resource' : 'resources'}{submittedQuery ? ` for “${searchParams.get('q')}”` : ''}</p></div>
        </div>
        {!requestPending && guideState.status === 'error' && <div className="help-resource-empty" role="alert"><p>Published guides could not be loaded. Please try again.</p><button type="button" onClick={() => setGuideAttempt((current) => current + 1)}>Retry</button></div>}
        {requestPending && <p className="help-resource-loading" role="status">Loading published guides…</p>}
        {resources.length ? <div className="help-resource-grid">{resources.map((resource) => <ResourceCard key={resource.id} resource={resource} />)}</div> : guideState.status === 'ready' ? (
          <div className="help-resource-empty"><BookOpen size={26} aria-hidden="true" /><p>No resources match that search. Try another word or browse all guides.</p><button type="button" onClick={() => { setQuery(''); setGuidePageState({ query: '', page: 1 }); setSearchParams({}, { replace: true }); }}>Show all resources</button></div>
        ) : null}
        {guideState.hasMore && guideState.status === 'ready' && <button className="help-guides-load-more" type="button" onClick={() => setGuidePageState({ query: submittedQuery, page: guidePage + 1 })}>Load more guides</button>}
        <HelpEquipmentBrowser compact />
      </div>
    </div>
  );
}
