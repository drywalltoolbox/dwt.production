import { useEffect } from 'react';
import { Link, useLocation, useSearchParams } from 'react-router-dom';
import { ArrowLeft, ChevronDown, ChevronRight } from 'lucide-react';
import SEOHead from '../shared/SEOHead.jsx';
import Breadcrumb from '../shared/Breadcrumb.jsx';
import ToolSetBuyingGuide from '../catalog/ToolSetBuyingGuide.jsx';
import { FAQ_CATEGORIES } from '../../data/helpFaqs.js';
import { HelpHero } from './HelpCenterHome.jsx';

export function HelpBreadcrumb({ current }) {
  return <Breadcrumb items={[{ label: 'Home', path: '/' }, { label: 'Help Center', path: '/help' }, { label: current }]} className="dtb-breadcrumb-bar--compact" />;
}

export default function HelpTopics() {
  const [params] = useSearchParams();
  const { hash } = useLocation();
  const category = FAQ_CATEGORIES.find((item) => item.id === params.get('category')) || FAQ_CATEGORIES[0];
  useEffect(() => {
    if (hash.startsWith('#faq-')) document.getElementById(hash.slice(1))?.scrollIntoView({ block: 'start' });
  }, [hash, category.id]);
  return (
    <div className="help-page help-topic-page">
      <SEOHead title="Frequently Asked Questions" description="Find answers about drywall tools, parts, orders, shipping, returns and repairs." canonical="/help" noindex />
      <div className="help-home__container">
        <HelpBreadcrumb current="FAQs" />
        <HelpHero title="Frequently Asked Questions" subtitle="Find answers by topic, or search the Help Center." compact patterned />
        <div className="help-topic-layout">
          <nav className="help-topic-nav" aria-label="FAQ topics">
            <h2>Topics</h2>
            {FAQ_CATEGORIES.map((item) => <Link key={item.id} to={'/help?view=faqs&category=' + item.id}
              aria-current={item.id === category.id ? 'page' : undefined}>{item.label}<ChevronRight size={16} aria-hidden="true" /></Link>)}
          </nav>
          <section className="help-topic-answers" aria-labelledby="help-topic-title">
            <h2 id="help-topic-title">{category.label}</h2>
            <p>{category.questions.length} questions</p>
            <div className="help-question-list" key={category.id}>
              {category.questions.map(({ q, a }, index) => {
                const id = 'faq-' + category.id + '-' + index;
                return <details key={id} id={id} open={hash === '#' + id || undefined}>
                  <summary>{q}<ChevronDown size={19} aria-hidden="true" /></summary><p>{a}</p>
                </details>;
              })}
            </div>
            {category.id === 'tool-sets' && <ToolSetBuyingGuide />}
          </section>
        </div>
        <Link className="help-center-back" to="/help"><ArrowLeft size={17} aria-hidden="true" /> Help Center</Link>
      </div>
    </div>
  );
}
