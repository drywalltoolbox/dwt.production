import { useEffect, useState } from 'react';
import { ArrowRight, BookOpen, Boxes, Calculator, Clock3, Headphones } from 'lucide-react';
import { Link, useSearchParams } from 'react-router-dom';
import { getBlogPosts } from '../../api/blog.js';
import SEOHead from '../shared/SEOHead.jsx';
import Breadcrumb from '../shared/Breadcrumb.jsx';
import { RESOURCE_CENTER } from '../../data/helpCenter.js';
import { RESPONSIVE_HERO_MEDIA } from '../../assets/media/responsiveHeroMedia.js';
import { HelpHero } from './HelpCenterHome.jsx';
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

const RESOURCE_DESTINATIONS = [
  { title: 'Tool Schematics', description: 'Find interactive parts diagrams for your tools.', to: '/parts', Icon: Boxes },
  { title: 'Product Catalogues', description: 'Browse manufacturer catalogues and product resources.', to: '/catalogues/', Icon: BookOpen },
  { title: 'Project Calculators', description: 'Estimate materials and coverage for drywall projects.', to: '/calculators', Icon: Calculator },
];

function ResourceCard({ resource }) {
  const Icon = RESOURCE_ICONS[resource.type] || BookOpen;
  const image = resource.image || RESOURCE_HERO_IMAGES[resource.id] || null;
  const content = (
    <>
      {image?.src ? <span className="help-resource-card__image-wrap">
        <img src={image.src} srcSet={image.srcSet} sizes="(max-width: 680px) 80vw, 340px" width={image.width} height={image.height} alt={image.alt} loading="lazy" decoding="async" />
      </span> : <span className="help-resource-card__image-wrap help-resource-card__image-wrap--placeholder" aria-hidden="true"><BookOpen size={36} /></span>}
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
    description: post.excerpt, category: post.categories[0]?.slug || 'all',
    image: post.image, href: `/resource-center/${post.slug}/`, internal: true,
    readTime: `${post.readMinutes} min read`,
  }));
  const resources = editorialPosts.filter((resource) =>
    !submittedQuery || `${resource.title} ${resource.description} ${resource.type} ${resource.category}`.toLowerCase().includes(submittedQuery));
  return (
    <div className="help-page help-resource-page">
      <SEOHead title={RESOURCE_CENTER.seoTitle} description={RESOURCE_CENTER.heroSubtitle} canonical="/resource-center/" />
      <div className="help-home__container"><Breadcrumb items={[{ label: 'Home', path: '/' }, { label: RESOURCE_CENTER.breadcrumbLabel }]} className="dtb-breadcrumb-bar--compact" /></div>
      <HelpHero key={submittedQuery} title={RESOURCE_CENTER.heroTitle} accent={RESOURCE_CENTER.heroAccent} subtitle={RESOURCE_CENTER.heroSubtitle}
        patterned showSearch={false} eyebrow={RESOURCE_CENTER.heroEyebrow} />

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

        <div className="help-section-heading help-resource-results-heading">
          <div><span className="help-section-eyebrow">{RESOURCE_CENTER.sectionEyebrow}</span><h2>{submittedQuery ? 'Article search results' : RESOURCE_CENTER.sectionTitle}</h2><p aria-live="polite">{resources.length} {resources.length === 1 ? 'article' : 'articles'}{submittedQuery ? ` for “${searchParams.get('q')}”` : ''}</p></div>
        </div>
        {!requestPending && blogState.status === 'error' && <div className="help-resource-empty" role="alert"><p>Published blog posts could not be loaded. Please try again.</p><button type="button" onClick={() => setBlogAttempt((current) => current + 1)}>Retry</button></div>}
        {requestPending && <p className="help-resource-loading" role="status">Loading published blog posts…</p>}
        {resources.length ? <div className="help-resource-grid">{resources.map((resource) => <ResourceCard key={resource.id} resource={resource} />)}</div> : blogState.status === 'ready' && submittedQuery ? (
          <div className="help-resource-empty"><BookOpen size={26} aria-hidden="true" /><p>No articles match “{searchParams.get('q')}”. Try a different phrase or browse the resource types above.</p><button type="button" onClick={() => { setBlogPageState({ query: '', page: 1 }); setSearchParams({}, { replace: true }); }}>Show all articles</button></div>
        ) : blogState.status === 'ready' ? (
          <div className="help-resource-empty"><BookOpen size={26} aria-hidden="true" /><p>New articles and insights are coming soon. In the meantime, explore the tools and product resources above.</p><Link to="/contact" className="help-text-link"><Headphones size={17} aria-hidden="true" /> Contact our team</Link></div>
        ) : null}
        <nav className="help-resource-shortcuts" aria-label="Shop and support links">
          <h2>Continue exploring</h2>
          <ul>
            <li><Link to="/category/automatic-tapers">Shop automatic tapers</Link></li>
            <li><Link to="/category/replacement-parts">Browse replacement parts</Link></li>
            <li><Link to="/repairs">Review repair services</Link></li>
            <li><Link to="/help">Visit the Help Center</Link></li>
          </ul>
        </nav>
        {blogState.hasMore && blogState.status === 'ready' && <button className="help-guides-load-more" type="button" onClick={() => setBlogPageState({ query: submittedQuery, page: blogPage + 1 })}>Load more posts</button>}
      </main>
    </div>
  );
}
