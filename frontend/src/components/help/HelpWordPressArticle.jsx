import { useEffect, useMemo, useState } from 'react';
import DOMPurify from 'dompurify';
import { Link, useLocation } from 'react-router-dom';
import { ArrowLeft, Clock3 } from 'lucide-react';
import SEOHead from '../shared/SEOHead.jsx';
import Breadcrumb from '../shared/Breadcrumb.jsx';
import { formatGuideDate, getGuideBySlug } from '../../api/guides.js';
import { RESOURCE_CENTER } from '../../data/helpCenter.js';
import { canonicalSiteUrl } from '../../utils/siteUrl.js';
import '../../styles/help-resources.css';

export default function HelpWordPressArticle() {
  const { pathname } = useLocation();
  const slug = pathname.replace(/\/+$/, '').split('/').pop() || '';
  const [attempt, setAttempt] = useState(0);
  const [state, setState] = useState({ status: 'loading', slug: '', guide: null });

  useEffect(() => {
    const controller = new AbortController();
    getGuideBySlug(slug, { signal: controller.signal })
      .then((guide) => { if (!controller.signal.aborted) setState({ status: guide ? 'ready' : 'missing', slug, guide }); })
      .catch((error) => {
        if (!controller.signal.aborted) setState({ status: 'error', slug, guide: null, error });
      });
    return () => controller.abort();
  }, [slug, attempt]);

  const guide = state.slug === slug ? state.guide : null;
  const schema = useMemo(() => guide ? [
    {
      '@context': 'https://schema.org',
      '@type': 'Article',
      headline: guide.title,
      description: guide.seoDescription || guide.excerpt || guide.title,
      mainEntityOfPage: canonicalSiteUrl(`/resource-center/${guide.slug}/`),
      datePublished: guide.date || undefined,
      dateModified: guide.modified || undefined,
      image: guide.image?.src ? [guide.image.src] : undefined,
      author: { '@type': 'Person', name: guide.authorName || 'Drywall Toolbox' },
      publisher: { '@type': 'Organization', name: 'Drywall Toolbox' },
    },
    {
      '@context': 'https://schema.org',
      '@type': 'BreadcrumbList',
      itemListElement: [
        { '@type': 'ListItem', position: 1, name: 'Home', item: canonicalSiteUrl('/') },
        { '@type': 'ListItem', position: 2, name: 'Help Center', item: canonicalSiteUrl('/help') },
        { '@type': 'ListItem', position: 3, name: RESOURCE_CENTER.navLabel, item: canonicalSiteUrl('/resource-center/') },
        { '@type': 'ListItem', position: 4, name: guide.title, item: canonicalSiteUrl(`/resource-center/${guide.slug}/`) },
      ],
    },
  ] : null, [guide]);
  const guideContentHtml = guide?.contentHtml || '';
  const safeContent = useMemo(() => DOMPurify.sanitize(guideContentHtml, { USE_PROFILES: { html: true } }), [guideContentHtml]);

  if (!guide) {
    const busy = state.slug !== slug || state.status === 'loading';
    const title = busy ? 'Loading guide' : state.status === 'error' ? 'Guide temporarily unavailable' : 'Guide not found';
    return <main className="help-page help-resource-shell help-guide-state" aria-live="polite">
      {!busy && state.status === 'missing' && <SEOHead title={title} description="Drywall Toolbox Resource Center articles and professional guides." canonical={`/resource-center/${slug}/`} noindex />}
      <p>{busy ? 'Loading this guide…' : state.status === 'error' ? 'We could not load this guide. Please try again in a moment.' : 'This guide is no longer available.'}</p>
      {state.slug === slug && state.status === 'error' && <button type="button" onClick={() => setAttempt((current) => current + 1)}>Try again</button>}
      <Link to="/resource-center/"><ArrowLeft size={17} /> Browse Resource Center</Link>
    </main>;
  }

  const description = guide.seoDescription || guide.excerpt || guide.title;
  const title = guide.seoTitle || guide.title;
  return <main className="help-page help-article-page help-guide-page help-resource-shell">
    <SEOHead title={title} description={description} canonical={`/resource-center/${guide.slug}/`} og={{ type: 'article', image: guide.image.src, imageAlt: guide.image.alt }} schema={schema} noindex={guide.noindex} />
    <Breadcrumb items={[
      { label: 'Home', path: '/' },
      { label: 'Help Center', path: '/help' },
      { label: RESOURCE_CENTER.breadcrumbLabel, path: '/resource-center/' },
      { label: guide.title },
    ]} className="dtb-breadcrumb-bar--compact" />
    <article className="help-guide-article">
      <header className="help-guide-article__header"><span className="help-section-eyebrow">Drywall Toolbox · {RESOURCE_CENTER.navLabel}</span><h1>{guide.title}</h1>{guide.excerpt && <p className="help-guide-article__excerpt">{guide.excerpt}</p>}<p className="help-guide-article__meta">{formatGuideDate(guide.date) && <time dateTime={guide.date}><Clock3 size={15} aria-hidden="true" />{formatGuideDate(guide.date)}</time>}<span>{guide.readMinutes} min read</span></p>
      <figure className="help-guide-article__hero"><img className="help-guide-article__image" src={guide.image.src} srcSet={guide.image.srcSet} sizes="100vw" alt={guide.image.alt} width={guide.image.width} height={guide.image.height} fetchPriority="high" decoding="async" /></figure></header>
      <div className="help-guide-article__body" dangerouslySetInnerHTML={{ __html: safeContent }} />
      {guide.relatedSlugs.length > 0 && <aside className="help-guide-related"><h2>Related resources</h2><ul>{guide.relatedSlugs.map((related) => <li key={related}><Link to={`/resource-center/${related}/`}>{related.replace(/-/g, ' ')}</Link></li>)}</ul></aside>}
    </article>
  </main>;
}
