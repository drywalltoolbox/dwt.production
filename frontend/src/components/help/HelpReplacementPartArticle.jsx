import { ArrowRight, Check, ClipboardList, FileSearch, Hash, HelpCircle, Search } from 'lucide-react';
import { Link } from 'react-router-dom';
import SEOHead from '../shared/SEOHead.jsx';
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
  return (
    <main className="help-page help-article-page">
      <SEOHead title="How to Identify the Right Drywall Tool Part" description="A Drywall Toolbox step-by-step guide to identifying replacement parts with the exact tool model, schematic callout, and product listing." canonical="/help/guides/find-a-replacement-part" />
      <article className="help-article-shell">
        <nav className="help-breadcrumbs" aria-label="Breadcrumb"><Link to="/help">Help Center</Link><ArrowRight size={14} aria-hidden="true" /><Link to="/help/guides">Guides & Resources</Link><ArrowRight size={14} aria-hidden="true" /><span aria-current="page">Find a replacement part</span></nav>
        <header className="help-article-header">
          <span className="help-article-eyebrow">Drywall Toolbox field guide · Parts & schematics</span>
          <h1>How to identify the right <span>replacement part</span></h1>
          <p>A practical identification workflow for matching your tool, its schematic, and the part listing before you order.</p>
          <div className="help-article-meta"><span><FileSearch size={16} aria-hidden="true" />Parts identification</span><span><ClipboardList size={16} aria-hidden="true" />About 4 min</span></div>
        </header>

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
          <aside className="help-article-sidebar" aria-label="Part identification links">
            <h2>Open the parts tools</h2>
            <p>Choose the matching diagram, then review the exact replacement listing.</p>
            <Link className="help-resource-primary-button" to="/schematics">Browse tool schematics <Search size={16} aria-hidden="true" /></Link>
            <p className="help-article-source">Need help with an unclear model or callout? Include the identifiers you found so the team can follow the same trail.</p>
            <Link className="help-article-sidebar-link" to="/contact">Contact parts support <ArrowRight size={16} aria-hidden="true" /></Link>
          </aside>
        </div>
        <section className="help-article-next" aria-labelledby="help-part-next-title">
          <div><span className="help-section-eyebrow">Continue your search</span><h2 id="help-part-next-title">Use the information you verified.</h2><p>Browse the schematic library, search replacement parts, or ask for help before ordering.</p></div>
          <div><Link to="/schematics">Browse schematics <ArrowRight size={16} aria-hidden="true" /></Link><Link to="/parts">Search replacement parts <ArrowRight size={16} aria-hidden="true" /></Link><Link to="/help/guides">Browse all guides <ArrowRight size={16} aria-hidden="true" /></Link></div>
        </section>
      </article>
    </main>
  );
}
