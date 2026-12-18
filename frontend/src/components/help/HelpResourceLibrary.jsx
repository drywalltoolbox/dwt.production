import { useEffect, useState } from 'react';
import { ArrowRight, BookOpen, Clock3 } from 'lucide-react';
import { Link, useSearchParams } from 'react-router-dom';
import { getGuides } from '../../api/guides.js';
import SEOHead from '../shared/SEOHead.jsx';
import { HELP_RESOURCES } from '../../data/helpResources.js';
import { RESPONSIVE_HERO_MEDIA } from '../../assets/media/responsiveHeroMedia.js';
import { HelpHero } from './HelpCenterHome.jsx';
import { HelpBreadcrumb } from './HelpTopics.jsx';
import '../../styles/help-resources.css';

const RESOURCE_ICONS = {
  'How-to guide': BookOpen,
};

const RESOURCE_HERO_IMAGES = {
  'automatic-tapers-guide': {
    ...RESPONSIVE_HERO_MEDIA.articles.automaticTaper,
    alt: 'A drywall finisher preparing an automatic taper at a clean workshop bench.',
  },
  'identify-replacement-part': {
    ...RESPONSIVE_HERO_MEDIA.articles.replacementPart,
    alt: 'A tradesperson checks a machined replacement part against its technical drawing.',
  },
};

function ResourceCard({ resource }) {
  const Icon = RESOURCE_ICONS[resource.type] || BookOpen;
  const image = resource.image || RESOURCE_HERO_IMAGES[resource.id] || null;
  if (!image?.src) return null;
  const content = (
    <>
      <span className="help-resource-card__image-wrap">
        <img src={image.src} srcSet={image.srcSet} sizes="(max-width: 680px) 80vw, 340px" width={image.width} height={image.height} alt={image.alt} loading="lazy" decoding="async" />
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

  return <Link className="help-resource-card" to={resource.href}>{content}</Link>;
}

export default function HelpResourceLibrary() {
  const [searchParams, setSearchParams] = useSearchParams();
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
    id: `wp-guide-${guide.id}`, type: 'Article', title: guide.title,
    description: guide.excerpt, category: guide.topics[0]?.slug || 'all',
    image: guide.image, href: `/help/guides/${guide.slug}`, internal: true,
    readTime: `${guide.readMinutes} min read`,
  }));
  const resources = [...editorialGuides, ...HELP_RESOURCES].filter((resource) =>
    !submittedQuery || `${resource.title} ${resource.description} ${resource.type} ${resource.category}`.toLowerCase().includes(submittedQuery));
  const submitSearch = (query) => {
    const next = new URLSearchParams(searchParams);
    next.delete('category');
    const nextQuery = query.trim();
    setGuidePageState({ query: nextQuery.toLowerCase(), page: 1 });
    if (nextQuery) next.set('q', nextQuery);
    else next.delete('q');
    setSearchParams(next, { replace: true });
  };

  return (
    <div className="help-page help-resource-page">
      <SEOHead title="Blog & How-to Guides" description="Read practical guides for setting up, maintaining and repairing professional drywall tools. Find equipment advice, schematic help and step-by-step tool care." canonical="/help/guides" />
      <div className="help-home__container"><HelpBreadcrumb current="Guides & How-Tos" /></div>
      <HelpHero key={submittedQuery} title="Guides & How-Tos" subtitle="Practical guidance for tool setup, care, and everyday drywall work."
        initialQuery={searchParams.get('q') || ''} onSearch={submitSearch} searchLabel="Search guides" patterned />

      <main className="help-resource-shell help-resource-content">
        <div className="help-section-heading help-resource-results-heading">
          <div><span className="help-section-eyebrow">Articles</span><h2>{submittedQuery ? 'Search results' : 'Latest guides & articles'}</h2><p aria-live="polite">{resources.length} {resources.length === 1 ? 'article' : 'articles'}{submittedQuery ? ` for “${searchParams.get('q')}”` : ''}</p></div>
        </div>
        {!requestPending && guideState.status === 'error' && <div className="help-resource-empty" role="alert"><p>Published guides could not be loaded. Please try again.</p><button type="button" onClick={() => setGuideAttempt((current) => current + 1)}>Retry</button></div>}
        {requestPending && <p className="help-resource-loading" role="status">Loading published guides…</p>}
        {resources.length ? <div className="help-resource-grid">{resources.map((resource) => <ResourceCard key={resource.id} resource={resource} />)}</div> : guideState.status === 'ready' ? (
          <div className="help-resource-empty"><BookOpen size={26} aria-hidden="true" /><p>No articles match that search. Try another phrase or browse all articles.</p><button type="button" onClick={() => { setGuidePageState({ query: '', page: 1 }); setSearchParams({}, { replace: true }); }}>Show all articles</button></div>
        ) : null}
        <nav className="help-resource-shortcuts" aria-label="Related tools and services">
          <h2>Continue with a tool or service</h2>
          <ul>
            <li><Link to="/category/automatic-tapers">Shop automatic tapers</Link></li>
            <li><Link to="/category/replacement-parts">Browse replacement parts</Link></li>
            <li><Link to="/parts?schematic_category=automatic-tapers">View automatic taper schematics</Link></li>
            <li><Link to="/repairs">Review repair services</Link></li>
          </ul>
        </nav>
        {guideState.hasMore && guideState.status === 'ready' && <button className="help-guides-load-more" type="button" onClick={() => setGuidePageState({ query: submittedQuery, page: guidePage + 1 })}>Load more articles</button>}
      </main>
    </div>
  );
}
