import { Link, useParams } from 'react-router-dom';
import { ChevronRight, Tag } from 'lucide-react';
import SEOHead from '../components/shared/SEOHead';
import Breadcrumb from '../components/shared/Breadcrumb.jsx';
import FlipbookViewer from '../components/catalogues/FlipbookViewer.jsx';
import { getCatalogue } from '../data/catalogues.js';
import '../styles/catalogues.css';

export default function CatalogueViewer() {
  const { slug } = useParams();
  const catalogue = getCatalogue(slug);

  if (!catalogue) {
    return (
      <div className="catalogue-viewer__not-found">
        <SEOHead
          noindex
          title="Catalogue not found"
          description="The catalogue you asked for is not available. Browse the available product catalogues."
          canonical="/catalogues/"
        />
        <h1>Catalogue not found</h1>
        <p>
          We do not have a catalogue called “{slug}”. Browse the catalogues we do have,
          or shop the full range instead.
        </p>
        <p>
          <Link to="/catalogues/">Browse all catalogues</Link>
          {' · '}
          <Link to="/products">Shop products</Link>
        </p>
      </div>
    );
  }

  return (
    <div className="catalogues-page catalogues-page--reader">
      <SEOHead
        noindex
        title={catalogue.title}
        description={catalogue.description}
        canonical={`/catalogues/${catalogue.slug}`}
      />
      <Breadcrumb items={[
        { label: 'Home', path: '/' },
        { label: 'Catalogues', path: '/catalogues/' },
        { label: catalogue.brand },
      ]} className="dtb-breadcrumb-bar--compact" />
      <header className="catalogues-reader-heading">
        <div className="catalogues-reader-heading__title">
          <h1>{catalogue.title}</h1>
          <span>{catalogue.pageCount} pages</span>
        </div>
        {catalogue.shopLink && (
          <Link className="catalogues-primary-link" to={catalogue.shopLink}>
            <Tag size={19} aria-hidden="true" /> {catalogue.shopLabel}
            <ChevronRight size={17} aria-hidden="true" />
          </Link>
        )}
      </header>
      <FlipbookViewer key={catalogue.slug} catalogue={catalogue} />
    </div>
  );
}
