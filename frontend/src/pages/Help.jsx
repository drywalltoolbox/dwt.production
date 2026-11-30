import { useState } from 'react';
import { Link, useLocation, useSearchParams } from 'react-router-dom';
import { m as Motion, useReducedMotion } from 'framer-motion';
import { ArrowRight, Box, ChevronRight, Headphones, Mail, MessageCircle, Package, Phone, Search, Settings, ShieldCheck, Truck, UserRound, Wrench } from 'lucide-react';
import SEOHead from '../components/shared/SEOHead';
import Accordion from '../components/ui/Accordion';
import ToolSetBuyingGuide from '../components/catalog/ToolSetBuyingGuide.jsx';
import HelpResourceLibrary, { HelpEquipmentBrowser, HelpFeaturedGuides } from '../components/help/HelpResourceLibrary.jsx';
import HelpAutomaticTaperArticle from '../components/help/HelpAutomaticTaperArticle.jsx';
import HelpReplacementPartArticle from '../components/help/HelpReplacementPartArticle.jsx';
import { HELP_RESOURCES } from '../data/helpResources.js';
import automaticTapersHero from '../../../products/launch/media/categories/heroes/automatic-tapers.webp';
import { dtbTransition, reducedTransition } from '../motion/dtbMotion.js';
import helpBlueprint from '../assets/media/help-center-blueprint.svg';
import '../styles/help.css';

const FAQ_CATEGORIES = [
  {
    id: 'tool-sets',
    label: 'Tool Sets & Kits',
    questions: [
      { q: 'How do I choose between semi-automatic and automatic sets?', a: 'Start with the work your crew performs and the tools you want in the setup. Compare the listed set contents and product details for each option; exact configurations vary by product.' },
      { q: 'How can I confirm what a set includes?', a: 'Use the product listing’s included-items details as the source for what comes with that set. Check the full list before ordering, and ask us if a specific tool, case, handle, or adapter is not clear.' },
      { q: 'What sizes and working ranges should I compare?', a: 'Review the listed box sizes, corner-finisher sizes, and whether included handles are fixed or extendable. Confirm the range on the product details for the specific set.' },
      { q: 'How should I compare price and availability?', a: 'Use the current catalog listing for price and stock status. Any set savings should be based on the price shown for that product; do not assume an additional bundle discount.' },
      { q: 'Where can I check warranty and compatibility details?', a: 'Review the product details for the set and its included tools. If warranty coverage, a required adapter, or a tool’s fit with your existing equipment is unclear, contact us before ordering.' },
      { q: 'Can someone help me pick a setup for my crew?', a: 'Yes. Contact us with the kind of work you do, the tools you already own, and what you want the set to help your crew accomplish. We can help you compare the listed options.' },
    ],
  },
  {
    id: 'parts-schematics',
    label: 'Parts & Schematics',
    questions: [
      { q: 'Where do I start when I need a replacement part?', a: 'Start with the tool’s brand and model, then use the schematics to locate the part reference. Open the matching listing to review its part number and product details before ordering.' },
      { q: 'How can I check whether a part fits my tool?', a: 'Match the tool model and generation, then compare the exact part number or schematic reference with the product listing. Similar names or appearances alone do not confirm fit.' },
      { q: 'What information helps identify an unclear part?', a: 'Have the tool brand and model ready. A photo of its identification label, the schematic reference, and any number on the old part can help us narrow it down. Contact us if the model or fit is uncertain.' },
      { q: 'What if I cannot find my tool or part in the schematics?', a: 'Contact our support team with the brand, model, and any part or schematic references you have. We can help point you to the next step.' },
    ],
  },
  {
    id: 'shipping-orders',
    label: 'Shipping & Orders',
    questions: [
      { q: 'Where do you ship?', a: 'Available destinations and shipping methods depend on the order and options shown at checkout. International delivery, including Canada, can vary by destination. Contact us before ordering if you need to confirm a special delivery arrangement.' },
      { q: 'How long does order processing take?', a: 'Processing and dispatch timing depends on inventory, packaging requirements, and order verification. Delivery estimates are not guaranteed dates unless confirmed for your order.' },
      { q: 'Which shipping methods and carriers are available?', a: 'Available services and charges are shown at checkout. Carrier assignment and transit time can vary by destination, package, and service; special services such as Saturday delivery are not guaranteed.' },
      { q: 'Do you offer free shipping?', a: 'Qualifying domestic orders of $50 or more may receive free standard shipping when the offer is available at checkout. Oversized, freight, and international shipments may have different terms.' },
      { q: 'How do I track my shipment?', a: 'When tracking is available, it is provided after dispatch. You can also check Order History in your Account Dashboard. Tracking availability depends on the shipment.' },
      { q: 'Can I modify or cancel my order after it is placed?', a: 'Contact support as soon as possible with your order number. A change or cancellation depends on whether processing, allocation, or shipment has begun.' },
    ],
  },
  {
    id: 'warranty-returns',
    label: 'Warranty & Returns',
    questions: [
      { q: 'What is your standard return policy for tools and parts?', a: 'Standard returns may be requested within 45 days of invoice date. Items must be unused, in like-new condition, and include the required original packaging and components. Eligibility is checked for each order item; damage or product problems should be submitted through the matching issue path.' },
      { q: 'Which items are non-returnable?', a: 'Eligibility depends on the item and reason. Used or incomplete items, marked final-sale or special-order products, and partially used consumables may not qualify for a standard return. Submit a damaged, defective, or incorrect-item issue for review through the Returns Portal.' },
      { q: 'How do I initiate a return?', a: 'Use the Returns Portal to verify your order, select the exact items, and submit the request. Wait for approval and a Return ID before shipping anything; follow the instructions provided for that request.' },
      { q: 'What if my order arrives damaged or incorrect?', a: 'Photograph the outer packaging and contents immediately, keep them available for review, and contact us within 72 hours. We will file the carrier claim and arrange a replacement; you will not be asked to return a damaged item.' },
      { q: 'Do new tools carry a manufacturer warranty?', a: 'Manufacturer warranty terms vary by product. Contact us with the tool and purchase details so we can help route a coverage question through the appropriate review path.' },
      { q: 'Do replacement parts carry a warranty?', a: 'Warranty coverage depends on the product and manufacturer. Check the product details and contact us with the part number if the coverage is unclear.' },
    ],
  },
  {
    id: 'repair-services',
    label: 'Repair Services',
    questions: [
      { q: 'How do I submit a repair request?', a: 'Go to the Repair Services page and complete the request form. You can describe your tool and issue, upload photos, and choose a service path.' },
      { q: 'How do diagnosis and repair quotes work?', a: 'Choose the quote-first option when you want an inspection before repair work begins. The team reviews the tool and provides the proposed scope and estimate for your approval.' },
      { q: 'Who pays to ship a tool for repair?', a: 'If you ship the tool to us, you arrange and pay the carrier directly. Free local pickup/drop-off is also available. Drywall Toolbox covers return shipping after inspection and service.' },
      { q: 'What happens if I do not approve the repair quote?', a: 'Quote-first work waits for your approval. Review the estimate and the return or shipping instructions provided for your repair request before deciding how to proceed.' },
      { q: 'How long does a repair take?', a: 'Timing depends on the selected service, inspection, and parts availability. Review the estimate shown for the service option and any timing confirmed for your request.' },
      { q: 'What brands do you repair?', a: 'The available brand and tool choices are shown in the repair request form. If your tool is not listed, contact us and include its brand and model so we can advise on the next step.' },
      { q: 'What warranty comes with a repair?', a: 'Repair coverage depends on the selected service and the work completed. Review the package details and the terms confirmed with your repair before submitting.' },
    ],
  },
  {
    id: 'tool-care',
    label: 'Tool Care & Maintenance',
    questions: [
      { q: 'How often should I service my automatic taper?', a: 'Service timing depends on the tool, its condition, and how it is used. Follow the manufacturer’s care guidance, and contact us with the model if you are unsure when it needs service.' },
      { q: 'What does a repair service include?', a: 'The work depends on the service you select and what inspection finds. Review the package details and the proposed scope before approving quote-first work.' },
      { q: 'Can I do basic maintenance myself?', a: 'Follow the care instructions for your specific tool. If cleaning or adjustment instructions are unclear, contact us with the tool brand and model before disassembling it.' },
      { q: 'What if my tool is not working correctly?', a: 'Describe the symptoms and tool model in a repair request. Photos can help document the issue; the repair team can inspect the tool and advise on next steps.' },
      { q: 'How should I store my tools off-season?', a: 'Use the storage and cleaning instructions for your tool model. If you cannot find the manufacturer’s guidance, contact us before applying cleaners or lubricants.' },
    ],
  },
  {
    id: 'account',
    label: 'Account',
    questions: [
      { q: 'Do I need an account to place an order?', a: 'No — guest checkout is available. Creating an account gives you order history, tracking, saved addresses, saved products, and repair request access.' },
      { q: 'How do I view my past orders?', a: 'Log in and go to your Account Dashboard. Orders, invoices, repair requests, and tracking details are listed there when available.' },
      { q: 'Can I save addresses for future checkout?', a: 'Yes. Registered customers can manage saved addresses from the Account Dashboard.' },
      { q: 'Can I manage repair requests in my account?', a: 'Yes. Repair requests and status updates are available from the Account Dashboard for logged-in customers.' },
    ],
  },
];

const ICONS = { 'tool-sets': Box, 'shipping-orders': Truck, 'warranty-returns': ShieldCheck, 'repair-services': Wrench, 'parts-schematics': Search, 'tool-care': Settings, account: UserRound };
const DESCRIPTIONS = {
  'shipping-orders': 'Track orders, shipping times, and delivery info',
  'repair-services': 'Request a repair, status, and process details',
  'warranty-returns': 'Returns, warranty coverage, and eligibility',
  'tool-care': 'Keep your tools working their best.',
  'parts-schematics': 'Identify the right schematic and verify a part before ordering.',
  account: 'Manage your orders, addresses, and account settings.',
  'tool-sets': 'Find the right setup for your crew.',
};
function HelpHome() {
  const reduceMotion = useReducedMotion();
  const [searchParams, setSearchParams] = useSearchParams();
  const requestedCategory = searchParams.get('category');
  const activeCategory = FAQ_CATEGORIES.some((category) => category.id === requestedCategory) ? requestedCategory : 'tool-sets';
  const [query, setQuery] = useState('');
  const [search, setSearch] = useState('');
  const activeData = FAQ_CATEGORIES.find((category) => category.id === activeCategory);
  const ActiveIcon = ICONS[activeCategory];
  const results = search ? FAQ_CATEGORIES.flatMap((category) => category.questions.filter(({ q, a }) => `${q} ${a} ${category.label}`.toLowerCase().includes(search.toLowerCase())).map((item) => ({ ...item, category: category.label }))) : [];
  const resourceResults = search ? HELP_RESOURCES.filter(({ title, description, type, category }) => `${title} ${description} ${type} ${category}`.toLowerCase().includes(search.toLowerCase())) : [];
  const chooseCategory = (id) => {
    const next = new URLSearchParams(searchParams);
    next.set('category', id);
    setSearchParams(next, { replace: true });
    setSearch('');
    setQuery('');
    document.getElementById('help-topics')?.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
  };
  const submitSearch = (event) => { event.preventDefault(); setSearch(query.trim()); document.getElementById('help-topics')?.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' }); };
  return (
    <main className="help-page">
      <SEOHead title="Help Center" description="Practical help with drywall tool sets, parts and schematics, orders, shipping, returns, repairs, and tool care." canonical="/help" />
      <section className="help-hero">
        <div className="help-hero__blueprint" aria-hidden="true"><img src={helpBlueprint} alt="" /></div>
        <div className="help-container help-hero__inner">
          <div className="help-hero__product" aria-hidden="true"><img src={automaticTapersHero} alt="" /></div>
          <div className="help-hero__intro"><span className="help-eyebrow">Support & Resources</span><h1>Help & Resource <span>Center</span></h1><p>Professional guides, parts diagrams, repair services, and answers for drywall tools and equipment.</p></div>
          <form className="help-search" onSubmit={submitSearch} role="search"><Search size={21} aria-hidden="true" /><label className="help-sr-only" htmlFor="help-search">Search help articles and guides</label><input id="help-search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search help, guides, schematics, repairs..." /><button type="submit">Search</button></form>
          <div className="help-hero__topics">{[
            { id: 'shipping-orders', title: 'Shipping & Orders', text: 'Track orders, shipping times, and delivery info', Icon: Truck, to: '/help?category=shipping-orders' },
            { id: 'repair-services', title: 'Repair Services', text: 'Request service and follow repair next steps', Icon: Wrench, to: '/help?category=repair-services' },
            { id: 'warranty-returns', title: 'Warranty & Returns', text: 'Returns, warranty coverage, and eligibility', Icon: ShieldCheck, to: '/help?category=warranty-returns' },
            { id: 'parts-schematics', title: 'Parts & Schematics', text: 'Find replacement parts and diagrams', Icon: Package, to: '/schematics' },
            { id: 'troubleshooting', title: 'Troubleshooting', text: 'Find tool care guidance and repair options', Icon: Settings, to: '/help?category=tool-care' },
            { id: 'contact-expert', title: 'Contact an Expert', text: 'Get help with a tool, order, or part', Icon: Headphones, to: '/contact' },
          ].map(({ id, title, text, Icon, to }) => <Link className="help-hero-card" key={id} to={to}><span className="help-hero-card__icon"><Icon size={25} /></span><span><strong>{title}</strong><small>{text}</small></span><ChevronRight className="help-chevron" size={20} /></Link>)}</div>
        </div>
      </section>
      <HelpEquipmentBrowser />
      <HelpFeaturedGuides />
      <section id="help-topics" className="help-content help-container">
        <nav className="help-sidebar" aria-label="Help topics"><h2>Help Topics</h2><div className="help-sidebar__items">{FAQ_CATEGORIES.map((category) => { const Icon = ICONS[category.id]; const selected = category.id === activeCategory && !search; return <button key={category.id} type="button" className={selected ? 'is-active' : ''} aria-pressed={selected} aria-controls="help-answers" onClick={() => chooseCategory(category.id)}><Icon size={21} /><span>{category.label}</span><ChevronRight size={18} className="help-sidebar__arrow" /></button>; })}</div></nav>
        <div className="help-answers" id="help-answers"><header className="help-answers__header"><span className="help-answers__icon">{search ? <Search size={30} /> : <ActiveIcon size={30} />}</span><div><h2>{search ? 'Search results' : activeData.label}</h2><p aria-live="polite">{search ? `${results.length} ${results.length === 1 ? 'result' : 'results'} for “${search}”` : `${activeData.questions.length} questions`}</p></div><p className="help-answers__description">{search ? 'Search across all help topics.' : DESCRIPTIONS[activeCategory]}</p></header>
          <Motion.div key={search ? `search-${search}` : activeCategory} initial={{ opacity: reduceMotion ? 1 : 0, y: reduceMotion ? 0 : 8 }} animate={{ opacity: 1, y: 0 }} transition={reduceMotion ? reducedTransition : dtbTransition.standard}>
            {search ? <>
              {resourceResults.length > 0 && <div className="help-search-resources"><h3>Guides & resources</h3><div className="help-resource-grid help-resource-grid--search">{resourceResults.map((resource) => <Link className="help-search-resource" key={resource.id} to={resource.internal ? resource.href : '/help/guides'}><strong>{resource.title}</strong><span>{resource.description}</span><ArrowRight size={16} aria-hidden="true" /></Link>)}</div></div>}
              {results.length > 0 ? <><h3 className="help-search-faq-title">Help topic answers</h3><Accordion className="help-faq" variant="cards" items={results.map((item, index) => ({ id: `search-${index}`, question: `${item.category}: ${item.q}`, answer: item.a }))} /></> : resourceResults.length === 0 && <div className="help-empty"><p>No answers or guides found. Try a different search or browse the topics below.</p><button type="button" onClick={() => { setSearch(''); setQuery(''); }}>Browse help topics</button></div>}
            </> : activeCategory === 'tool-sets' ? <ToolSetBuyingGuide questions={activeData.questions} /> : <Accordion className="help-faq" variant="cards" items={activeData.questions.map((item, index) => ({ id: `${activeCategory}-${index}`, question: item.q, answer: item.a }))} />}
          </Motion.div>
        </div>
        <aside className="help-support"><span className="help-support__icon"><Headphones size={29} /></span><h2>Still need help?</h2><p>Our team is here to help with orders, repairs, parts, and more.</p><Link className="help-support__button" to="/contact"><MessageCircle size={20} /> Contact Support</Link><div className="help-support__contact"><Phone size={19} /><span><a href="tel:+16129781007">612-978-1007</a><small>Mon–Fri 8AM–5PM EST</small></span></div><div className="help-support__contact"><Mail size={19} /><span><a href="mailto:dtb@drywalltoolbox.com">dtb@drywalltoolbox.com</a><small>We typically respond within one business day.</small></span></div></aside>
      </section>
    </main>
  );
}

export default function Help() {
  const { pathname } = useLocation();
  if (pathname === '/help/guides') return <HelpResourceLibrary />;
  if (pathname === '/help/guides/automatic-taper-setup') return <HelpAutomaticTaperArticle />;
  if (pathname === '/help/guides/find-a-replacement-part') return <HelpReplacementPartArticle />;
  return <HelpHome />;
}
