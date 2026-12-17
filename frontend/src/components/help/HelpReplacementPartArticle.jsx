import { ArrowRight, Check, ClipboardList, FileSearch, Hash, HelpCircle } from 'lucide-react';
import { Link } from 'react-router-dom';
import SEOHead from '../shared/SEOHead.jsx';
import Breadcrumb from '../shared/Breadcrumb.jsx';
import { RESPONSIVE_HERO_MEDIA } from '../../assets/media/responsiveHeroMedia.js';
import '../../styles/help-resources.css';

const IDENTIFICATION_STEPS = [
  {
    title: 'Start with the tool identification.',
    body: 'Record the manufacturer and exact model from the tool label. If the tool has a generation, size, or revision mark, include that too; similar tool names can have different parts.',
  },
  {
    title: 'Open the matching schematic.',
    body: 'Choose the diagram for that brand and model. Check the diagram title and tool configuration before using a numbered callout.',
  },
  {
    title: 'Match the callout to a listing.',
    body: 'Use the schematic reference to find the corresponding part, then review the product listing for its exact part number, model fit, and product details.',
  },
  {
    title: 'Ask when any identifier does not line up.',
    body: 'If the label is worn, the schematic is unclear, or the part number differs, pause before ordering. Send support the tool model, schematic reference, and a clear photo of the old part or label.',
  },
];

export default function HelpReplacementPartArticle() {
  const heroImage = RESPONSIVE_HERO_MEDIA.articles.replacementPart;

  return (
    <div className="help-page help-article-page">
      <SEOHead title="How to Identify the Right Drywall Tool Part" description="A Drywall Toolbox step-by-step guide to identifying replacement parts with the exact tool model, schematic callout, and product listing." canonical="/help/guides/find-a-replacement-part" og={{ type: 'article', image: heroImage.src, imageAlt: 'A tradesperson checks a machined replacement part against its technical drawing.' }} />
      <article className="help-article-shell">
        <Breadcrumb items={[
          { label: 'Home', path: '/' },
          { label: 'Help Center', path: '/help' },
          { label: 'Blog & Guides', path: '/help/guides' },
          { label: 'Find a replacement part' },
        ]} className="dtb-breadcrumb-bar--compact" />
        <header className="help-article-header">
          <span className="help-article-eyebrow">Drywall Toolbox field guide · Parts & schematics</span>
          <h1>How to identify the right <span>replacement part</span></h1>
          <p>A practical identification workflow for matching your tool, its schematic, and the part listing before you order.</p>
          <div className="help-article-meta"><span><FileSearch size={16} aria-hidden="true" />Parts identification</span><span><ClipboardList size={16} aria-hidden="true" />About 4 min</span></div>
        </header>

        <figure className="help-article-hero">
          <img src={heroImage.src} srcSet={heroImage.srcSet} sizes="100vw" width={heroImage.width} height={heroImage.height} alt="A tradesperson checks a machined replacement part against its technical drawing." fetchPriority="high" decoding="async" />
        </figure>

        <section className="help-article-overview" aria-labelledby="help-part-overview-title">
          <span className="help-article-overview__icon"><Hash size={22} aria-hidden="true" /></span>
          <div><h2 id="help-part-overview-title">Confirm identifiers at each step.</h2><p>A diagram helps locate a reference; it does not by itself confirm that two parts are interchangeable. Match the exact tool model and part number against the product details.</p></div>
        </section>

        <div className="help-article-layout">
          <div className="help-article-main">
            <section className="help-article-section" aria-labelledby="help-part-before-title">
              <div className="help-article-section__heading"><span>01</span><div><h2 id="help-part-before-title">Gather these details first</h2><p>A few exact identifiers make the search more reliable.</p></div></div>
              <ul className="help-article-checklist">
                <li><Check size={17} aria-hidden="true" />Tool manufacturer and exact model</li>
                <li><Check size={17} aria-hidden="true" />Generation, size, or revision shown on the tool</li>
                <li><Check size={17} aria-hidden="true" />Schematic callout or number printed on the old part</li>
                <li><Check size={17} aria-hidden="true" />A clear photo when a label or part marking is difficult to read</li>
              </ul>
            </section>

            <section className="help-article-section" aria-labelledby="help-part-steps-title">
              <div className="help-article-section__heading"><span>02</span><div><h2 id="help-part-steps-title">Identify and verify</h2><p>Follow the same identifiers from the tool to the listing.</p></div></div>
              <ol className="help-article-steps">{IDENTIFICATION_STEPS.map((step, index) => <li key={step.title}><span className="help-article-steps__number">{index + 1}</span><div><h3>{step.title}</h3><p>{step.body}</p></div></li>)}</ol>
              <aside className="help-article-tip"><HelpCircle size={20} aria-hidden="true" /><div><strong>Appearance alone is not a fit check.</strong><p>Similar-looking parts can belong to different models. Verify the model and part number before placing an order.</p></div></aside>
            </section>
          </div>
          <aside className="help-article-sidebar" aria-label="Related reading">
            <span className="help-section-eyebrow">Related reading</span>
            <h2>Learn the workflow first.</h2>
            <p>Read the automatic taper setup and care guide for a step-by-step example of model-specific tool guidance.</p>
            <Link className="help-article-sidebar-link" to="/help/guides/automatic-taper-setup">Automatic taper setup, use &amp; care <ArrowRight size={16} aria-hidden="true" /></Link>
            <p>Use the tool model and schematic callout to check the matching part listing.</p>
            <Link className="help-article-sidebar-link" to="/parts">Browse schematics and replacement parts <ArrowRight size={16} aria-hidden="true" /></Link>
            <p>Browse replacement-part listings after you confirm the model and part number.</p>
            <Link className="help-article-sidebar-link" to="/category/replacement-parts">Browse replacement parts <ArrowRight size={16} aria-hidden="true" /></Link>
            <p>If the tool needs inspection or repair, review the available service options.</p>
            <Link className="help-article-sidebar-link" to="/repairs">Explore repair services <ArrowRight size={16} aria-hidden="true" /></Link>
          </aside>
        </div>
        <section className="help-article-next" aria-labelledby="help-part-next-title">
          <div><span className="help-section-eyebrow">More to read</span><h2 id="help-part-next-title">Keep learning with our how-to guides.</h2><p>Browse practical articles and step-by-step information from Drywall Toolbox.</p></div>
          <div><Link to="/help/guides/automatic-taper-setup">Automatic taper setup &amp; care <ArrowRight size={16} aria-hidden="true" /></Link><Link to="/help/guides">Browse all articles <ArrowRight size={16} aria-hidden="true" /></Link></div>
        </section>
      </article>
    </div>
  );
}
