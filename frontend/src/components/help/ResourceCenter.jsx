import { useEffect, useRef, useState } from 'react';
import { ArrowRight, BookOpen, Boxes, Calculator, ChevronLeft, ChevronRight, Clock3, Headphones } from 'lucide-react';
import { Link, useSearchParams } from 'react-router-dom';
import { getBlogPosts } from '../../api/blog.js';
import SEOHead from '../shared/SEOHead.jsx';
import Breadcrumb from '../shared/Breadcrumb.jsx';
import { RESOURCE_CENTER } from '../../data/helpCenter.js';
import { RESPONSIVE_HERO_MEDIA } from '../../assets/media/responsiveHeroMedia.js';
import { HelpHero } from './HelpCenterHome.jsx';
import StorefrontShellLoader from '../routing/StorefrontShellLoader.jsx';
import '../../styles/help-resources.css';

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

const RESOURCE_DESTINATIONS = [
  { title: 'Tool Schematics', description: 'Find interactive parts diagrams for your tools.', to: '/parts', Icon: Boxes },
  { title: 'Product Catalogues', description: 'Browse manufacturer catalogues and product resources.', to: '/catalogues/', Icon: BookOpen },
  { title: 'Project Calculators', description: 'Estimate materials and coverage for drywall projects.', to: '/calculators', Icon: Calculator },
];

function ResourceCard({ resource, index }) {
  const [imageFailed, setImageFailed] = useState(false);
  const image = resource.image || RESOURCE_HERO_IMAGES[resource.id] || null;
  const showImage = Boolean(image?.src && !imageFailed);
  const content = (
    <>
      {showImage ? <span className="dtb-blog-rail__media">
        <img
          src={image.cardSrc || image.src}
          srcSet={image.srcSet}
          sizes="(max-width: 600px) 78vw, (max-width: 1100px) 40vw, 24rem"
          width={image.width}
          height={image.height}
          alt={image.alt}
          loading="lazy"
          decoding="async"
          onError={() => setImageFailed(true)}
        />
      </span> : <span className="dtb-blog-rail__media dtb-blog-rail__media--placeholder" aria-hidden="true"><BookOpen size={36} /></span>}
      <span className="dtb-blog-rail__number">{String(index + 1).padStart(2, '0')}</span>
      <span className="dtb-blog-rail__content">
        <strong>{resource.title}</strong>
        <span className="dtb-blog-rail__excerpt">{resource.description}</span>
        <span className="dtb-blog-rail__meta">
          <span>{resource.authorName || 'Drywall Toolbox'}</span>
          <span><Clock3 size={14} aria-hidden="true" />{resource.readTime}</span>
          <ArrowRight size={16} aria-hidden="true" />
        </span>
      </span>
    </>
  );

  return <li className="dtb-blog-rail__item"><Link className="dtb-blog-rail__card" to={resource.href}>{content}</Link></li>;
}

function FeaturedArticleRail({ resources, title, eyebrow, resultLabel }) {
  const railRef = useRef(null);
  const [edgeState, setEdgeState] = useState({ start: true, end: true, overflow: false });

  useEffect(() => {
    const rail = railRef.current;
    if (!rail) return undefined;

    let frame = 0;
    const syncEdges = () => {
      const maxScroll = Math.max(0, rail.scrollWidth - rail.clientWidth);
      const next = { start: rail.scrollLeft <= 2, end: rail.scrollLeft >= maxScroll - 2, overflow: maxScroll > 2 };
      setEdgeState((current) => current.start === next.start && current.end === next.end && current.overflow === next.overflow ? current : next);
    };
    const onScroll = () => {
      if (frame) return;
      frame = window.requestAnimationFrame(() => {
        frame = 0;
        syncEdges();
      });
    };

    syncEdges();
    rail.addEventListener('scroll', onScroll, { passive: true });
    const observer = typeof ResizeObserver === 'function' ? new ResizeObserver(syncEdges) : null;
    observer?.observe(rail);
    if (rail.firstElementChild) observer?.observe(rail.firstElementChild);

    return () => {
      rail.removeEventListener('scroll', onScroll);
      observer?.disconnect();
      if (frame) window.cancelAnimationFrame(frame);
    };
  }, [resources.length]);

  const scrollRail = (direction) => {
    const rail = railRef.current;
    if (!rail) return;
    const reducedMotion = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    rail.scrollBy({ left: direction * Math.max(240, rail.clientWidth * 0.8), behavior: reducedMotion ? 'auto' : 'smooth' });
  };

  return (
    <section className="dtb-blog-rail" aria-labelledby="dtb-blog-rail-title">
      <header className="dtb-blog-rail__head">
        <div>
          <p className="dtb-blog-rail__eyebrow">{eyebrow}</p>
          <h2 id="dtb-blog-rail-title">{title}</h2>
          <p className="dtb-blog-rail__count">{resultLabel}</p>
        </div>
        <div className="dtb-blog-rail__arrows">
          <button type="button" onClick={() => scrollRail(-1)} disabled={edgeState.start} aria-label="Scroll to previous articles">
            <ChevronLeft size={19} aria-hidden="true" />
          </button>
          <button type="button" onClick={() => scrollRail(1)} disabled={edgeState.end} aria-label="Scroll to next articles">
            <ChevronRight size={19} aria-hidden="true" />
          </button>
        </div>
      </header>
      <ul className="dtb-blog-rail__track" ref={railRef} tabIndex={0} aria-label="Articles, horizontally scrollable">
        {resources.map((resource, index) => <ResourceCard key={resource.id} resource={resource} index={index} />)}
      </ul>
      {edgeState.overflow && <>
        <div className="dtb-blog-rail__progress-track" aria-hidden="true"><div className="dtb-blog-rail__progress" /></div>
        <p className="dtb-blog-rail__hint">Swipe, scroll, or use the arrows to browse articles.</p>
      </>}
    </section>
  );
}

export default function ResourceCenter() {
  const [searchParams, setSearchParams] = useSearchParams();
  const submittedQuery = (searchParams.get('q') || '').trim().toLowerCase();
  const [blogPageState, setBlogPageState] = useState({ query: submittedQuery, page: 1 });
  const blogPage = blogPageState.query === submittedQuery ? blogPageState.page : 1;
  const [blogAttempt, setBlogAttempt] = useState(0);
  const blogRequestKey = `${submittedQuery}:${blogPage}:${blogAttempt}`;
  const [blogState, setBlogState] = useState({ status: 'loading', requestKey: '', posts: [], hasMore: false });
  useEffect(() => {
    const controller = new AbortController();
    getBlogPosts({ page: blogPage, perPage: 100, search: submittedQuery, signal: controller.signal })
      .then((posts) => {
        if (controller.signal.aborted) return;
        setBlogState((current) => ({
          status: 'ready',
          requestKey: blogRequestKey,
          posts: blogPage === 1 ? posts : [...current.posts, ...posts],
          hasMore: posts.length === 100,
        }));
      })
      .catch(() => { if (!controller.signal.aborted) setBlogState((current) => ({ ...current, status: 'error', requestKey: blogRequestKey })); });
    return () => controller.abort();
  }, [submittedQuery, blogPage, blogAttempt, blogRequestKey]);
  const requestPending = blogState.requestKey !== blogRequestKey;
  const editorialPosts = blogState.posts.map((post) => ({
    id: `wp-blog-${post.id}`, type: 'Blog post', title: post.title,
    description: post.excerpt,
    image: post.image, href: `/resource-center/${post.slug}/`, internal: true,
    readTime: `${post.readMinutes} min read`,
    authorName: post.authorName,
  }));
  const resources = editorialPosts.filter((resource) =>
    !submittedQuery || `${resource.title} ${resource.description} ${resource.type}`.toLowerCase().includes(submittedQuery));

  if (requestPending && blogState.status === 'loading') {
    return <StorefrontShellLoader label="Loading published blog posts" />;
  }

  return (
    <div className="help-page help-resource-page">
      <SEOHead title={RESOURCE_CENTER.seoTitle} description={RESOURCE_CENTER.heroSubtitle} canonical="/resource-center/" />
      <HelpHero key={submittedQuery} title={RESOURCE_CENTER.heroTitle} accent={RESOURCE_CENTER.heroAccent} subtitle={RESOURCE_CENTER.heroSubtitle}
        patterned showSearch={false} eyebrow={RESOURCE_CENTER.heroEyebrow} mobileHideEyebrow
        breadcrumb={<Breadcrumb items={[{ label: 'Home', path: '/' }, { label: RESOURCE_CENTER.breadcrumbLabel }]} className="dtb-breadcrumb-bar--compact" />} />

      <main className="help-resource-shell help-resource-content">
        <section aria-labelledby="resource-types-heading">
          <div className="help-section-heading">
            <div><span className="help-section-eyebrow">Browse resources</span><h2 id="resource-types-heading">Tools for your work</h2><p>Explore practical tools, product information, and articles in one place.</p></div>
          </div>
          <nav className="help-resource-types" aria-label="Resource types">
            {RESOURCE_DESTINATIONS.map(({ title, description, to, Icon }) => (
              <Link key={to} className="help-resource-type" to={to}>
                <span className="help-resource-type__icon"><Icon size={25} strokeWidth={1.8} aria-hidden="true" /></span>
                <span className="help-resource-type__copy"><strong>{title}</strong><span>{description}</span></span>
                <ArrowRight className="help-resource-type__arrow" size={19} aria-hidden="true" />
              </Link>
            ))}
          </nav>
        </section>

        {!requestPending && blogState.status === 'error' && <div className="help-resource-empty" role="alert"><p>Published blog posts could not be loaded. Please try again.</p><button type="button" onClick={() => setBlogAttempt((current) => current + 1)}>Retry</button></div>}
        {requestPending && <p className="help-resource-loading" role="status">Loading published blog posts…</p>}
        {resources.length ? <FeaturedArticleRail
          resources={resources}
          eyebrow={RESOURCE_CENTER.sectionEyebrow}
          title={submittedQuery ? 'Article search results' : RESOURCE_CENTER.sectionTitle}
          resultLabel={`${resources.length} ${resources.length === 1 ? 'article' : 'articles'}${submittedQuery ? ` for “${searchParams.get('q')}”` : ''}`}
        /> : blogState.status === 'ready' && submittedQuery ? (
          <div className="help-resource-empty"><BookOpen size={26} aria-hidden="true" /><p>No articles match “{searchParams.get('q')}”. Try a different phrase or browse the resource types above.</p><button type="button" onClick={() => { setBlogPageState({ query: '', page: 1 }); setSearchParams({}, { replace: true }); }}>Show all articles</button></div>
        ) : blogState.status === 'ready' ? (
          <div className="help-resource-empty"><BookOpen size={26} aria-hidden="true" /><p>New articles and insights are coming soon. In the meantime, explore the tools and product resources above.</p><Link to="/contact" className="help-text-link"><Headphones size={17} aria-hidden="true" /> Contact our team</Link></div>
        ) : null}
        {blogState.hasMore && blogState.status === 'ready' && <button className="help-guides-load-more" type="button" onClick={() => setBlogPageState({ query: submittedQuery, page: blogPage + 1 })}>Load more posts</button>}
      </main>
    </div>
  );
}
