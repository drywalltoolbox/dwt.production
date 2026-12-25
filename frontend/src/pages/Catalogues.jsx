import { Link } from 'react-router-dom';
import { ArrowRight, BookOpen, Tag } from 'lucide-react';
import SEOHead from '../components/shared/SEOHead';
import { CATALOGUES, cataloguePageUrl } from '../data/catalogues.js';
import '../styles/catalogues.css';

export default function Catalogues() {
  return (
    <div className="catalogues-page catalogues-page--index">
      <SEOHead title="Product Catalogues"
        description="Browse the Columbia Tools and TapeTech product catalogues as interactive flipbooks, then shop the tools on Drywall Toolbox."
        canonical="/catalogues/" />
      <header className="catalogues-index-heading">
        <div className="catalogues-index-heading__eyebrow"><BookOpen size={18} aria-hidden="true" /> Tool library</div>
        <h1>Product catalogues</h1>
        <p>Explore manufacturer catalogues, browse tool ranges and shop the brands you use.</p>
      </header>
      <ul className="catalogues-page__grid">
        {CATALOGUES.map((catalogue) => (
          <li className="catalogue-card" key={catalogue.slug}>
            <Link className="catalogue-card__cover" to={'/catalogues/' + catalogue.slug + '/'}
              aria-label={'Open ' + catalogue.title}>
              <img src={cataloguePageUrl(catalogue, 1)} alt="" loading="lazy" decoding="async" />
            </Link>
            <div className="catalogue-card__body">
              <p className="catalogue-card__meta"><BookOpen size={16} aria-hidden="true" /> {catalogue.pageCount} pages</p>
              <h2>{catalogue.title}</h2>
              <p className="catalogue-card__description">{catalogue.description}</p>
              <div className="catalogue-card__actions">
                <Link className="catalogues-primary-link" to={'/catalogues/' + catalogue.slug + '/'}>
                  Open catalogue <ArrowRight size={17} aria-hidden="true" />
                </Link>
                {catalogue.shopLink && <Link to={catalogue.shopLink}><Tag size={16} aria-hidden="true" /> {catalogue.shopLabel}</Link>}
              </div>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
