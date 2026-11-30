import { ArrowLeft, ArrowRight, BookOpen, CalendarDays, Check, ChevronDown, Clock3, ExternalLink, Lightbulb, Wrench } from 'lucide-react';
import { Link } from 'react-router-dom';
import SEOHead from '../shared/SEOHead.jsx';
import { TAPETECH_07TT_GUIDE_SOURCE } from '../../data/helpResources.js';
import tapeTechTaperImage from '../../../../products/launch/media/media/tapetech_07tt_01.webp';
import '../../styles/help-resources.css';

const SETUP_STEPS = [
  {
    title: 'Check the model and tape width.',
    body: 'This article covers the TapeTech EasyClean 07TT. Its operation guide specifies tape 2 1/16 to 2 1/8 inches (52–54 mm) wide. Check the guide for the correct tape path and orientation before loading.',
  },
  {
    title: 'Thread the tape through the guide.',
    body: 'Remove the retaining wire, place the roll on the spindle so it unwinds clockwise when viewed from the roll, and feed tape through the guide with its back side facing down. Correctly threaded tape curls over the drive wheel.',
  },
  {
    title: 'Fill the taper with the gate closed.',
    body: 'Use the EasyClean loading pump and gooseneck. Seat the filler against the nylon seal and keep the compound pail full while loading. Follow the manual’s fill-level stop point; it describes approximately nine pump strokes when the taper is empty and warns against overfilling.',
  },
  {
    title: 'Prime the tape after each fill.',
    body: 'Stand the taper on end, engage the drive, and turn the drive dog until compound covers the leading edge of the tape. The 07TT guide calls for this step after every loading.',
  },
  {
    title: 'Use the technique for the joint you are taping.',
    body: 'The 07TT guide describes different wheel contact and starting positions for ceilings, vertical joints, horizontal joints, and inside angles. Follow the matching section of the official guide for the joint in front of you; do not transfer one technique to every joint.',
  },
];

export default function HelpAutomaticTaperArticle() {
  return (
    <main className="help-page help-article-page">
      <SEOHead title="TapeTech 07TT Automatic Taper: Setup & Operation" description="Model-specific setup, tape loading, compound priming, operation, and cleaning guidance for the TapeTech EasyClean 07TT automatic taper." canonical="/help/guides/automatic-taper-setup" />
      <article className="help-article-shell">
        <nav className="help-breadcrumbs" aria-label="Breadcrumb"><Link to="/help">Help Center</Link><ArrowRight size={14} aria-hidden="true" /><Link to="/help/guides">Guides & Resources</Link><ArrowRight size={14} aria-hidden="true" /><span aria-current="page">Automatic Tapers</span></nav>

        <header className="help-article-header">
          <span className="help-article-eyebrow">Drywall Toolbox field guide · TapeTech 07TT</span>
          <h1>How to use an automatic <span>drywall taper</span></h1>
          <p>A practical, step-by-step guide to preparing, loading, priming, using, and cleaning an automatic taper, with the TapeTech EasyClean 07TT as the verified model example.</p>
          <div className="help-article-meta"><span><BookOpen size={16} aria-hidden="true" />Drywall Toolbox setup guide</span><span><Clock3 size={16} aria-hidden="true" />About 5 min</span><span><CalendarDays size={16} aria-hidden="true" />07TT reference edition: Oct 2014</span></div>
        </header>

        <figure className="help-article-figure"><img src={tapeTechTaperImage} alt="TapeTech EasyClean 07TT automatic drywall taper" /><figcaption>TapeTech EasyClean 07TT automatic taper. Confirm your model before using model-specific instructions.</figcaption></figure>

        <section className="help-article-overview" aria-labelledby="help-article-overview-title">
          <span className="help-article-overview__icon"><BookOpen size={22} aria-hidden="true" /></span>
          <div><h2 id="help-article-overview-title">A clearer workflow, grounded in the 07TT manual.</h2><p>Drywall Toolbox organized the setup into job-ready steps and added decision points for model checks, test runs, and next steps. Exact dimensions and mechanisms below are specific to the TapeTech 07TT; other brands and models can differ. Confirm the instructions for your tool before working.</p></div>
        </section>

        <div className="help-article-layout">
          <div className="help-article-main">
            <section className="help-article-section" aria-labelledby="help-article-before-title">
              <div className="help-article-section__heading"><span className="help-article-step">01</span><div><h2 id="help-article-before-title">Before you begin</h2><p>Gather the matching model guide, specified tape, joint compound, and the loading equipment for this taper.</p></div></div>
              <ul className="help-article-checklist">
                <li><Check size={17} aria-hidden="true" />Confirm the model is TapeTech EasyClean 07TT.</li>
                <li><Check size={17} aria-hidden="true" />Use tape within the 07TT guide’s stated width range: 2 1/16 to 2 1/8 inches.</li>
                <li><Check size={17} aria-hidden="true" />Use the EasyClean loading pump and gooseneck named in the manual.</li>
              </ul>
            </section>

            <section className="help-article-section" aria-labelledby="help-article-steps-title">
              <div className="help-article-section__heading"><span className="help-article-step">02</span><div><h2 id="help-article-steps-title">Setup and operation</h2><p>Follow the 07TT sequence so tape advances and compound reaches its leading edge.</p></div></div>
              <ol className="help-article-steps">
                {SETUP_STEPS.map((step, index) => <li key={step.title}><span className="help-article-steps__number">{index + 1}</span><div><h3>{step.title}</h3><p>{step.body}</p></div></li>)}
              </ol>
              <aside className="help-article-tip"><Lightbulb size={20} aria-hidden="true" /><div><strong>Remember to prime after loading.</strong><p>Turn the 07TT drive dog until compound covers the tape’s leading edge after each fill.</p></div></aside>
            </section>

            <section className="help-article-section" aria-labelledby="help-article-care-title">
              <div className="help-article-section__heading"><span className="help-article-step">03</span><div><h2 id="help-article-care-title">Cleaning and maintenance</h2><p>The manufacturer guide calls for cleaning after every use.</p></div></div>
              <details className="help-article-disclosure"><summary><span><Wrench size={18} aria-hidden="true" /> Clean the 07TT after each use</span><ChevronDown size={18} aria-hidden="true" /></summary><div><p>TapeTech’s guide says to wash the tool with a brush and water or a water hose. Flush compound from under the cover plate and the tape-advance mechanism, then lightly oil wear points with a light machine oil.</p></div></details>
              <details className="help-article-disclosure"><summary><span><Wrench size={18} aria-hidden="true" /> Adjust main-wheel brake resistance</span><ChevronDown size={18} aria-hidden="true" /></summary><div><p>For the 07TT, the guide says moving the brake lever upward increases resistance and moving it downward decreases resistance. Use the lever orientation shown in the manufacturer’s guide.</p></div></details>
            </section>
          </div>

          <aside className="help-article-sidebar" aria-label="Guide links">
            <h2>Keep your model in view</h2>
            <p>Use the model label and matching instructions before adjusting, disassembling, or ordering a part.</p>
            <Link className="help-article-sidebar-link" to="/schematics?brand=tape-tech&category=automatic-tapers&schematic=tapetech-07tt">View the 07TT parts schematic <ArrowRight size={16} aria-hidden="true" /></Link>
            <p className="help-article-source">This Drywall Toolbox guide uses the 07TT manufacturer manual as its technical reference.</p>
            <a className="help-article-sidebar-link" href={TAPETECH_07TT_GUIDE_SOURCE.href} target="_blank" rel="noreferrer">Open TapeTech’s original 07TT manual <ExternalLink size={16} aria-hidden="true" /></a>
          </aside>
        </div>

        <section className="help-article-next" aria-labelledby="help-article-next-title">
          <div><span className="help-section-eyebrow">Need more help?</span><h2 id="help-article-next-title">Find the right next step for your tool.</h2><p>Use the 07TT schematic to identify a part, browse more guides, or request a repair if the tool needs service.</p></div>
          <div><Link to="/schematics?brand=tape-tech&category=automatic-tapers&schematic=tapetech-07tt">Open 07TT schematic <ArrowRight size={16} aria-hidden="true" /></Link><Link to="/repairs/start">Request repair service <ArrowRight size={16} aria-hidden="true" /></Link><Link to="/help/guides">Browse all guides <ArrowRight size={16} aria-hidden="true" /></Link></div>
        </section>
      </article>
    </main>
  );
}
