import {
  ArrowDown,
  ArrowRight,
  BookOpen,
  Check,
  ChevronDown,
  CircleAlert,
  Clock3,
  Droplets,
  ExternalLink,
  Lightbulb,
  ShieldCheck,
  Wrench,
} from 'lucide-react';
import { Link } from 'react-router-dom';
import SEOHead from '../shared/SEOHead.jsx';
import automaticTapersImage from '../../assets/media/toolset/toolset-hero-automatic-tapers.webp';
import '../../styles/help-resources.css';

const PREP_CHECKS = [
  'Identify your taper and locate its current operating guide before loading or adjusting it.',
  'Check that the tape path, cutter, wheels, and moving parts are clean and move freely.',
  'Confirm the tape, compound, and filling method are suitable for your tool.',
  'Have water, a cleaning brush, and your normal cleanup equipment ready before work begins.',
];

const WORKFLOW = [
  {
    title: 'Inspect and prepare the taper.',
    body: 'Start with a clean tool and check the tape path, cutter, wheels, and visible wear points. Make sure the controls move freely and the tool is assembled correctly.',
  },
  {
    title: 'Load the tape for your tool.',
    body: 'Follow the tape route and roll orientation shown in the operating guide for your taper. Keep the tape flat through the guides and make sure it advances and cuts freely.',
  },
  {
    title: 'Fill and prime the delivery path.',
    body: 'Use a compatible pump or filling method. Fill and prime the taper as its guide describes, until compound delivery is consistent. Avoid forcing compound through a blocked tool.',
  },
  {
    title: 'Test, then apply with controlled movement.',
    body: 'Make a short test on scrap board. Confirm tape tracking and compound coverage, then work the joint with a steady pace and controlled pressure. Adjust your approach for the joint and tool design.',
  },
];

const TROUBLESHOOTING = [
  {
    title: 'Tape will not advance or keeps tearing',
    body: 'Pause and release tension safely. Check the roll, tape path, cutter area, and visible dried compound. Do not pull hard against a jam; use the tool guide to clear or adjust the mechanism.',
  },
  {
    title: 'Compound delivery is uneven',
    body: 'Check that the tool is filled and primed, the compound is suitable and workable, and the delivery path is clear. Priming steps and flow adjustments differ between designs.',
  },
  {
    title: 'Tape lifts, wrinkles, or will not stay in the joint',
    body: 'Stop and inspect tape tracking and compound coverage on a test surface. Recheck the loading path and working technique before continuing across the joint.',
  },
];

export default function HelpAutomaticTaperArticle() {
  return (
    <div className="help-page help-article-page help-taper-guide">
      <SEOHead
        title="Automatic Tapers: Setup, Use & Care | Drywall Toolbox"
        description="A professional, category-wide guide to preparing, loading, using, cleaning, and troubleshooting automatic drywall tapers."
        canonical="/help/guides/automatic-taper-setup"
      />

      <article className="help-taper-guide__shell">
        <nav className="help-breadcrumbs" aria-label="Breadcrumb">
          <Link to="/help">Help Center</Link>
          <ArrowRight size={14} aria-hidden="true" />
          <Link to="/help/guides">Guides &amp; Resources</Link>
          <ArrowRight size={14} aria-hidden="true" />
          <span aria-current="page">Automatic Tapers</span>
        </nav>

        <header className="help-taper-guide__hero">
          <div className="help-taper-guide__hero-copy">
            <span className="help-taper-guide__eyebrow"><span /> Professional tool guide</span>
            <h1>Automatic <span>tapers</span></h1>
            <p>Set up, load, and run an automatic taper with a clear professional workflow—plus practical care and troubleshooting for the tools crews rely on.</p>
            <div className="help-article-meta" aria-label="Guide details">
              <span><BookOpen size={16} aria-hidden="true" />Setup &amp; operation</span>
              <span><Clock3 size={16} aria-hidden="true" />About 6 min</span>
              <span><ShieldCheck size={16} aria-hidden="true" />Cross-brand fundamentals</span>
            </div>
          </div>
          <figure className="help-taper-guide__hero-image">
            <img src={automaticTapersImage} alt="Automatic drywall tapers from several professional tool makers" />
            <figcaption>Shared workflow. Tool-specific details checked against the maker’s guide.</figcaption>
          </figure>
        </header>

        <section className="help-taper-guide__overview" aria-labelledby="taper-overview-title">
          <span className="help-taper-guide__overview-icon"><BookOpen size={22} aria-hidden="true" /></span>
          <div>
            <span className="help-taper-guide__kicker">At a glance</span>
            <h2 id="taper-overview-title">Tape and compound, applied together.</h2>
            <p>An automatic taper feeds joint tape while delivering compound behind it. The shared goal is a straight, well-bedded pass; exact tape routing, controls, filling, and adjustments depend on the tool design.</p>
          </div>
        </section>

        <nav className="help-taper-guide__jump" aria-label="On this guide">
          <span>On this guide</span>
          <a href="#taper-prep">Before you start <ArrowDown size={14} aria-hidden="true" /></a>
          <a href="#taper-workflow">Workflow <ArrowDown size={14} aria-hidden="true" /></a>
          <a href="#taper-care">Cleaning &amp; care <ArrowDown size={14} aria-hidden="true" /></a>
          <a href="#taper-troubleshooting">Troubleshooting <ArrowDown size={14} aria-hidden="true" /></a>
        </nav>

        <div className="help-taper-guide__layout">
          <div className="help-taper-guide__main">
            <section className="help-taper-guide__section" id="taper-prep" aria-labelledby="taper-prep-title">
              <div className="help-taper-guide__section-heading">
                <span className="help-taper-guide__step">01</span>
                <div><span className="help-taper-guide__kicker">Get ready</span><h2 id="taper-prep-title">Before you start</h2><p>A few minutes of preparation helps prevent feed problems and avoidable cleanup.</p></div>
              </div>
              <ul className="help-article-checklist">
                {PREP_CHECKS.map((item) => <li key={item}><Check size={17} aria-hidden="true" />{item}</li>)}
              </ul>
              <aside className="help-taper-guide__model-note"><CircleAlert size={18} aria-hidden="true" /><p><strong>Check your tool’s instructions.</strong> Tape width, loading direction, fill point, priming sequence, and adjustment method are not universal.</p></aside>
            </section>

            <section className="help-taper-guide__section" id="taper-workflow" aria-labelledby="taper-workflow-title">
              <div className="help-taper-guide__section-heading">
                <span className="help-taper-guide__step">02</span>
                <div><span className="help-taper-guide__kicker">On the job</span><h2 id="taper-workflow-title">A dependable setup-to-pass workflow</h2><p>Use these shared checkpoints, then follow the controls and technique specified for your taper.</p></div>
              </div>
              <ol className="help-article-steps">
                {WORKFLOW.map((step, index) => <li key={step.title}><span className="help-article-steps__number">{index + 1}</span><div><h3>{step.title}</h3><p>{step.body}</p></div></li>)}
              </ol>
              <aside className="help-article-tip"><Lightbulb size={20} aria-hidden="true" /><div><strong>Make the first pass a test pass.</strong><p>Scrap board lets you verify tape tracking and compound coverage before you commit to a finished surface.</p></div></aside>
            </section>

            <section className="help-taper-guide__section" id="taper-care" aria-labelledby="taper-care-title">
              <div className="help-taper-guide__section-heading">
                <span className="help-taper-guide__step">03</span>
                <div><span className="help-taper-guide__kicker">Protect your tools</span><h2 id="taper-care-title">Cleaning and routine care</h2><p>Clean promptly after use so compound does not dry inside working parts.</p></div>
              </div>
              <div className="help-taper-guide__care-grid">
                <div><Droplets size={20} aria-hidden="true" /><h3>Clean after the job</h3><p>Empty and flush the tool using the maker’s recommended method. Clean the tape path, head, and cutter area without forcing or damaging moving parts.</p></div>
                <div><Wrench size={20} aria-hidden="true" /><h3>Inspect before storage</h3><p>Check the cutter, feed components, wheels, cables, seals, and fasteners for wear or damage. Lubricate only the points and parts specified for your tool.</p></div>
              </div>
              <details className="help-taper-guide__disclosure">
                <summary><span>What is universal—and what is not?</span><ChevronDown size={18} aria-hidden="true" /></summary>
                <div><p>Prompt cleaning, free movement, correct loading, and a test pass are sound habits across the category. Tape direction, exact threading path, brake or flow settings, disassembly, replacement parts, and lubricant requirements are design-specific. Use the exact model guide before changing or taking apart a tool.</p></div>
              </details>
            </section>

            <section className="help-taper-guide__section" id="taper-troubleshooting" aria-labelledby="taper-troubleshooting-title">
              <div className="help-taper-guide__section-heading">
                <span className="help-taper-guide__step">04</span>
                <div><span className="help-taper-guide__kicker">Find the cause</span><h2 id="taper-troubleshooting-title">Common problems</h2><p>Stop, inspect, and correct the cause before continuing the run.</p></div>
              </div>
              <div className="help-taper-guide__troubleshooting">
                {TROUBLESHOOTING.map((issue) => <details className="help-taper-guide__disclosure" key={issue.title}><summary><span>{issue.title}</span><ChevronDown size={18} aria-hidden="true" /></summary><div><p>{issue.body}</p></div></details>)}
              </div>
            </section>

            <section className="help-taper-guide__sources" aria-labelledby="taper-sources-title">
              <h2 id="taper-sources-title">Need instructions for your exact taper?</h2>
              <p>This guide covers shared professional practices. Use the tool maker’s current manual for exact loading, adjustment, service, and lubrication instructions.</p>
              <div>
                <a href="https://tapetech.com/document-library/" target="_blank" rel="noreferrer">TapeTech document library <ExternalLink size={15} aria-hidden="true" /></a>
                <a href="https://www.columbiatools.com/how-to-series-videos/automatic-taper-how-to/" target="_blank" rel="noreferrer">Columbia automatic taper how-to <ExternalLink size={15} aria-hidden="true" /></a>
                <a href="https://www.level5tools.com/blog/using-the-automatic-drywall-taper/" target="_blank" rel="noreferrer">LEVEL5 taper operation guide <ExternalLink size={15} aria-hidden="true" /></a>
              </div>
            </section>
          </div>

          <aside className="help-taper-guide__sidebar" aria-label="Automatic taper help">
            <span className="help-taper-guide__kicker">Keep moving</span>
            <h2>Need a part or a hand?</h2>
            <p>Use your tool’s exact model to verify a schematic or get repair support.</p>
            <Link to="/schematics?category=automatic-tapers">Find a taper schematic <ArrowRight size={16} aria-hidden="true" /></Link>
            <Link to="/parts">Browse replacement parts <ArrowRight size={16} aria-hidden="true" /></Link>
            <Link className="help-taper-guide__repair-link" to="/repairs/start"><Wrench size={17} aria-hidden="true" />Request repair service <ArrowRight size={16} aria-hidden="true" /></Link>
            <p className="help-taper-guide__sidebar-foot">Match the make, model, and schematic callout before ordering a replacement part.</p>
          </aside>
        </div>

        <footer className="help-taper-guide__footer"><Link to="/help/guides">Browse all guides <ArrowRight size={16} aria-hidden="true" /></Link><Link to="/help">Visit the Help Center <ArrowRight size={16} aria-hidden="true" /></Link></footer>
      </article>
    </div>
  );
}
