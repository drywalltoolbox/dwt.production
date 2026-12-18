import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  ArrowRight, BookOpen, Boxes, Calculator, ChevronRight, CircleHelp, Headphones, Search,
} from 'lucide-react';
import SEOHead from '../shared/SEOHead.jsx';
import { HELP_RESOURCES } from '../../data/helpResources.js';
import taperImage from '../../assets/media/help/articles/automatic-taper-setup-and-care.webp';
import partsImage from '../../assets/media/help/articles/replacement-part-identification.webp';
import heroSmall from '../../assets/media/help/help-center-hero-960.webp';
import heroMedium from '../../assets/media/help/help-center-hero-1600.webp';
import heroLarge from '../../assets/media/help/help-center-hero-2172.webp';
import helpCenterPattern from '../../assets/media/help/help-center-pattern.jpg';
import { RESOURCE_CENTER } from '../../data/helpCenter.js';

export const HELP_DESTINATIONS = [
  { title: 'FAQs', description: 'Common questions & answers', to: '/help?view=faqs', Icon: CircleHelp, keywords: 'questions answers shipping returns warranty orders account' },
  { title: RESOURCE_CENTER.navLabel, description: RESOURCE_CENTER.cardDescription, to: '/resource-center/', Icon: BookOpen, keywords: 'guides tips professional techniques articles maintenance tool care instructions' },
  { title: 'Tool Schematics', description: 'Interactive parts diagrams', to: '/parts', Icon: Boxes, keywords: 'replacement parts diagrams models' },
  { title: 'Product Catalogues', description: 'Manufacturer resources & flipbooks', to: '/catalogues/', Icon: BookOpen, keywords: 'brands manufacturer products columbia tapetech' },
  { title: 'Project Calculators', description: 'Material & coverage calculators', to: '/calculators', Icon: Calculator, keywords: 'estimate drywall sheets tape mud screws coverage' },
  { title: 'Contact Support', description: 'Get expert assistance', to: '/contact', Icon: Headphones, keywords: 'phone email support repairs order help' },
];

const FEATURED_IMAGES = {
  'automatic-tapers-guide': taperImage,
  'identify-replacement-part': partsImage,
};

export function HelpHero({ title, accent, subtitle, compact = false, initialQuery = '', onSearch, searchLabel = 'Search the Help Center', patterned = false, showSearch = true }) {
  const [query, setQuery] = useState(initialQuery);
  const navigate = useNavigate();
  function submit(event) {
    event.preventDefault();
    const term = query.trim();
    if (onSearch) onSearch(term);
    else if (term) navigate('/help?view=search&q=' + encodeURIComponent(term));
  }
  return (
    <section className={'help-banner' + (compact ? ' help-banner--compact' : '') + (patterned ? ' help-banner--patterned' : '')}>
      {patterned ? (
        <img className="help-banner__pattern" src={helpCenterPattern} alt="" fetchPriority="high" />
      ) : (
        <img className="help-banner__photo" src={heroMedium}
          srcSet={heroSmall + ' 960w, ' + heroMedium + ' 1600w, ' + heroLarge + ' 2172w'}
          sizes="(max-width: 700px) 100vw, 65vw" alt="" fetchPriority="high" />
      )}
      {patterned ? (
        <>
          <span className="help-banner__corner help-banner__corner--top-left" aria-hidden="true" />
          <span className="help-banner__corner help-banner__corner--bottom-right" aria-hidden="true" />
        </>
      ) : <div className="help-banner__stripe" aria-hidden="true" />}
      <div className="help-banner__content">
        <div className="help-banner__eyebrow"><BookOpen size={22} aria-hidden="true" /> Help Center</div>
        <h1>{title} {accent && <span>{accent}</span>}</h1>
        <p>{subtitle}</p>
        {showSearch && (
          <form className="help-banner__search" role="search" onSubmit={submit}>
            <Search size={22} aria-hidden="true" />
            <label className="help-sr-only" htmlFor="help-center-search">{searchLabel}</label>
            <input id="help-center-search" type="search" value={query} onChange={(event) => setQuery(event.target.value)}
              placeholder={searchLabel + '...'} maxLength={120} required={!onSearch} />
            <button type="submit">Search</button>
          </form>
        )}
      </div>
    </section>
  );
}

export function FeaturedGuideCard({ resource }) {
  return (
    <Link className="help-feature-card" to={resource.href}>
      <span className="help-feature-card__image"><img src={FEATURED_IMAGES[resource.id]} alt="" loading="lazy" decoding="async" /></span>
      <span className="help-feature-card__copy">
        <span className="help-feature-card__type"><BookOpen size={15} aria-hidden="true" /> {resource.type}</span>
        <strong>{resource.title}</strong>
        <span className="help-feature-card__description">{resource.description}</span>
      </span>
    </Link>
  );
}

export default function HelpCenterHome() {
  return (
    <div className="help-page help-home">
      <SEOHead title="Help Center" description="Find drywall tool guides, schematics, catalogues, calculators and expert support." canonical="/help" />
      <HelpHero title="How can we" accent="help?" subtitle="Resources, guides, schematics, and support for your tools and projects." patterned />
      <div className="help-home__body">
        <div className="help-home__container">
          <nav className="help-destinations" aria-label="Help Center resources">
            {HELP_DESTINATIONS.map(({ title, description, to, Icon }) => (
              <Link key={to} className="help-destination" to={to}>
                <span className="help-destination__icon"><Icon size={30} strokeWidth={1.8} aria-hidden="true" /></span>
                <span className="help-destination__copy"><strong>{title}</strong><span>{description}</span></span>
                <ChevronRight className="help-destination__arrow" size={20} aria-hidden="true" />
              </Link>
            ))}
          </nav>
          <section className="help-home-featured" aria-labelledby="help-featured-heading">
            <div className="help-home-heading">
              <div><h2 id="help-featured-heading">Featured Guides</h2><p>Popular articles and resources to keep your tools working their best.</p></div>
              <Link to="/resource-center/">Browse Resource Center <ArrowRight size={19} aria-hidden="true" /></Link>
            </div>
            <div className="help-feature-grid">
              {HELP_RESOURCES.map((resource) => <FeaturedGuideCard key={resource.id} resource={resource} />)}
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}
