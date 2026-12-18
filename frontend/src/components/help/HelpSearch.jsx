import { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import SEOHead from '../shared/SEOHead.jsx';
import { getBlogPosts } from '../../api/blog.js';
import { FAQ_CATEGORIES } from '../../data/helpFaqs.js';
import { HELP_RESOURCES } from '../../data/helpResources.js';
import { HELP_DESTINATIONS, HelpHero } from './HelpCenterHome.jsx';
import { HelpBreadcrumb } from './HelpTopics.jsx';

function matches(text, query) {
  return query.toLowerCase().split(/\s+/).filter(Boolean).every((word) => text.toLowerCase().includes(word));
}

export default function HelpSearch() {
  const [params] = useSearchParams();
  const query = (params.get('q') || '').trim().slice(0, 120);
  const [remote, setRemote] = useState({ query: '', status: 'idle', posts: [] });
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    if (!query) return undefined;
    const controller = new AbortController();
    getBlogPosts({ search: query, perPage: 24, signal: controller.signal })
      .then((posts) => { if (!controller.signal.aborted) setRemote({ query, status: 'ready', posts }); })
      .catch(() => { if (!controller.signal.aborted) setRemote({ query, status: 'error', posts: [] }); });
    return () => controller.abort();
  }, [query, attempt]);
  const destinations = query ? HELP_DESTINATIONS.filter((item) => matches(item.title + ' ' + item.description + ' ' + item.keywords, query)) : [];
  const faqs = query ? FAQ_CATEGORIES.flatMap((category) => category.questions.flatMap(({ q, a }, index) =>
    matches(q + ' ' + a + ' ' + category.label, query)
      ? [{ title: q, description: category.label, to: '/help?view=faqs&category=' + category.id + '#faq-' + category.id + '-' + index }] : [])) : [];
  const local = query ? HELP_RESOURCES.filter((item) => matches(item.title + ' ' + item.description + ' ' + item.category, query))
    .map((item) => ({ title: item.title, description: item.type, to: item.href })) : [];
  const remoteReady = remote.query === query && remote.status === 'ready';
  const blogPosts = remoteReady ? remote.posts.filter((post) => !local.some((item) => item.to === '/resource-center/' + post.slug + '/'))
    .map((post) => ({ title: post.title, description: post.excerpt, to: '/resource-center/' + post.slug + '/' })) : [];
  const groups = [
    ['Help and support', destinations.map((item) => ({ title: item.title, description: item.description, to: item.to }))],
    ['Blog', [...local, ...blogPosts]],
    ['Questions', faqs],
  ];
  const count = groups.reduce((total, [, items]) => total + items.length, 0);
  return (
    <div className="help-page help-topic-page">
      <SEOHead title="Help Center Search" description="Search Drywall Toolbox help resources." canonical="/help" noindex />
      <div className="help-home__container">
        <HelpBreadcrumb current="Search" />
        <HelpHero key={query} title="Search the Help Center" subtitle="Find resources and answers for your tools and projects." compact patterned initialQuery={query} />
        <section className="help-search-results" aria-live="polite">
          <h2>{query ? 'Results for “' + query + '”' : 'Search resources'}</h2>
          {query && <p>{count} {count === 1 ? 'result' : 'results'} found</p>}
          {groups.map(([title, items]) => items.length > 0 && <section key={title} className="help-search-results__group">
            <h3>{title}</h3><div className="help-search-results__list">
              {items.map((item) => <Link key={item.to} to={item.to}><span><strong>{item.title}</strong><small>{item.description}</small></span><ArrowRight size={18} aria-hidden="true" /></Link>)}
            </div>
          </section>)}
          {query && (!remote.query || remote.query !== query) && <p role="status">Searching published blog posts…</p>}
          {remote.query === query && remote.status === 'error' && <p role="status">Published blog posts could not be searched. <button type="button" onClick={() => setAttempt((value) => value + 1)}>Try again</button></p>}
          {query && remoteReady && count === 0 && <p>No matching resources. Try a different phrase or <Link to="/help?view=faqs">browse FAQs</Link>.</p>}
        </section>
      </div>
    </div>
  );
}
