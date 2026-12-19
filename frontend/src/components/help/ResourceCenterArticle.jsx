import { useEffect, useMemo, useState } from 'react';
import DOMPurify from 'dompurify';
import { Link, useLocation } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';
import SEOHead from '../shared/SEOHead.jsx';
import Breadcrumb from '../shared/Breadcrumb.jsx';
import StorefrontShellLoader from '../routing/StorefrontShellLoader.jsx';
import { getBlogPostBySlug } from '../../api/blog.js';
import { RESOURCE_CENTER } from '../../data/helpCenter.js';
import { canonicalSiteUrl } from '../../utils/siteUrl.js';
import '../../styles/help-resources.css';
import '../../styles/blog-article-design.css';

function extractFaqEntities(safeHtml) {
  if (!safeHtml || typeof DOMParser === 'undefined') return [];

  const document = new DOMParser().parseFromString(safeHtml, 'text/html');
  return Array.from(document.querySelectorAll('.dtb-faq details'))
    .map((detail) => {
      const summary = Array.from(detail.children).find((child) => child.tagName === 'SUMMARY');
      const answer = detail.cloneNode(true);
      answer.querySelector('summary')?.remove();

      return {
        question: summary?.textContent?.replace(/\s+/g, ' ').trim() || '',
        answer: answer.textContent?.replace(/\s+/g, ' ').trim() || '',
      };
    })
    .filter(({ question, answer }) => question && answer);
}

export default function ResourceCenterArticle() {
  const { pathname } = useLocation();
  const segments = pathname.split('/').filter(Boolean);
  const slug = segments.length === 2 && segments[0] === 'resource-center' ? segments[1] : '';
  const canonical = slug ? `/resource-center/${slug}/` : '/resource-center/';
  const [attempt, setAttempt] = useState(0);
  const [state, setState] = useState({ status: 'loading', slug: '', article: null });

  useEffect(() => {
    const controller = new AbortController();
    getBlogPostBySlug(slug, { signal: controller.signal })
      .then((article) => { if (!controller.signal.aborted) setState({ status: article ? 'ready' : 'missing', slug, article }); })
      .catch((error) => {
        if (!controller.signal.aborted) setState({ status: 'error', slug, article: null, error });
      });
    return () => controller.abort();
  }, [slug, attempt]);

  const article = state.slug === slug ? state.article : null;
  const articleContentHtml = article?.contentHtml || '';
  const safeContent = useMemo(() => DOMPurify.sanitize(articleContentHtml, { USE_PROFILES: { html: true } }), [articleContentHtml]);
  const schema = useMemo(() => {
    if (!article) return null;
    const faqEntities = extractFaqEntities(safeContent);

    return [
      {
        '@context': 'https://schema.org',
        '@type': 'Article',
        headline: article.title,
        description: article.seoDescription || article.excerpt || article.title,
        mainEntityOfPage: canonicalSiteUrl(`/resource-center/${article.slug}/`),
        datePublished: article.date || undefined,
        dateModified: article.modified || undefined,
        image: article.image?.src ? [article.image.src] : undefined,
        author: { '@type': 'Person', name: article.authorName || 'Drywall Toolbox' },
        publisher: { '@type': 'Organization', name: 'Drywall Toolbox' },
      },
      ...(faqEntities.length ? [{
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        mainEntity: faqEntities.map(({ question, answer }) => ({
          '@type': 'Question',
          name: question,
          acceptedAnswer: { '@type': 'Answer', text: answer },
        })),
      }] : []),
      {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        itemListElement: [
          { '@type': 'ListItem', position: 1, name: 'Home', item: canonicalSiteUrl('/') },
          { '@type': 'ListItem', position: 2, name: RESOURCE_CENTER.navLabel, item: canonicalSiteUrl('/resource-center/') },
          { '@type': 'ListItem', position: 3, name: article.title, item: canonicalSiteUrl(`/resource-center/${article.slug}/`) },
        ],
      },
    ];
  }, [article, safeContent]);

  if (!article) {
    const busy = state.slug !== slug || state.status === 'loading';
    const title = busy ? 'Loading blog post' : state.status === 'error' ? 'Blog post temporarily unavailable' : 'Blog post not found';
    if (busy) return <StorefrontShellLoader label="Loading this blog post" />;

    return <main className="help-page help-resource-shell help-guide-state" aria-live="polite">
      {!busy && state.status === 'missing' && <SEOHead title={title} description="Custom blog posts and professional insights from Drywall Toolbox." canonical={canonical} noindex />}
      <p>{busy ? 'Loading this blog post…' : state.status === 'error' ? 'We could not load this blog post. Please try again in a moment.' : 'This blog post is no longer available.'}</p>
      {state.slug === slug && state.status === 'error' && <button type="button" onClick={() => setAttempt((current) => current + 1)}>Try again</button>}
      <Link to="/resource-center/"><ArrowLeft size={17} /> Browse Resource Center</Link>
    </main>;
  }

  const description = article.seoDescription || article.excerpt || article.title;
  const title = article.seoTitle || article.title;
  return <main className="help-page help-article-page help-guide-page help-resource-shell">
    <SEOHead title={title} description={description} canonical={`/resource-center/${article.slug}/`} og={article.image ? { type: 'article', image: article.image.src, imageAlt: article.image.alt } : { type: 'article' }} schema={schema} noindex={article.noindex} />
    <Breadcrumb items={[
      { label: 'Home', path: '/' },
      { label: RESOURCE_CENTER.breadcrumbLabel, path: '/resource-center/' },
      { label: article.title },
    ]} className="dtb-breadcrumb-bar--compact" />
    <div className="dtb-blog-custom-html" dangerouslySetInnerHTML={{ __html: safeContent }} />
  </main>;
}
