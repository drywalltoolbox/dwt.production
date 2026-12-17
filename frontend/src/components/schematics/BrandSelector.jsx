/**
 * frontend/src/components/schematics/BrandSelector.jsx
 *
 * Replacement Parts brand cards lead into each brand's published schematic flow.
 */
import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { resolveBrandLogo, resolveProductBrandLogo } from '../../utils/brandLogoAssets.js';
import { resolveFeaturedBrandPresentation } from '../../utils/brandSelectorPresentation.js';
import { brandToSlug } from '../../utils/catalogUrlState.js';
import { buildSchematicDetailPath } from '../../data/schematicBrands.js';

export function resolveSchematicBrandLogo(name) {
  return resolveBrandLogo(name) || null;
}

export function SchematicBrandLogo({ brand, className = '' }) {
  const name = brand?.name || brand?.id || 'Brand';
  const logo = resolveBrandLogo(brand || name);

  if (!logo) return null;

  return (
    <img
      src={logo}
      alt={`${name} logo`}
      className={className}
      loading="eager"
      decoding="async"
    />
  );
}

function UnifiedBrandCard({ brand }) {
  const presentation = resolveFeaturedBrandPresentation(brand);
  const logo = presentation?.logo || resolveProductBrandLogo(brand) || resolveBrandLogo(brand);

  return (
    <article className="dtb-parts-brand-card">
      <div className="dtb-parts-brand-card__identity">
        {logo ? (
          <img
            src={logo}
            alt=""
            className="dtb-parts-brand-card__logo"
            width={presentation?.logoWidth}
            height={presentation?.logoHeight}
            loading="lazy"
            decoding="async"
          />
        ) : (
          <span className="dtb-parts-brand-card__logo-fallback" aria-hidden="true">{brand.name.slice(0, 1)}</span>
        )}
        <div className="dtb-parts-brand-card__copy">
          <h3>{brand.name}</h3>
          <p>{brand.count} published {brand.count === 1 ? 'tool diagram' : 'tool diagrams'}</p>
        </div>
      </div>
      <div className="dtb-parts-brand-card__actions">
        <Link to={`/parts?schematic_brand=${encodeURIComponent(brand.id)}`}>Find a schematic</Link>
        <Link to={`/parts/brands/${encodeURIComponent(brandToSlug(brand.name))}`}>Shop {brand.name} parts</Link>
      </div>
    </article>
  );
}

function PartsSearch({ catalog, status }) {
  const navigate = useNavigate();
  const [query, setQuery] = useState('');
  const [submitted, setSubmitted] = useState('');
  const matches = submitted && status === 'success' && typeof catalog.search === 'function'
    ? catalog.search(submitted).slice(0, 5)
    : [];

  const searchParts = (event) => {
    event.preventDefault();
    const value = query.trim();
    if (!value) return;
    navigate(`/parts?all=1&search=${encodeURIComponent(value)}`);
  };

  const searchDiagrams = (event) => {
    event.preventDefault();
    const value = query.trim();
    if (value) setSubmitted(value);
  };

  return (
    <section className="dtb-parts-search" aria-labelledby="dtb-parts-search-title">
      <div className="dtb-parts-search__intro">
        <p className="dtb-parts-eyebrow">Start with what you know</p>
        <h2 id="dtb-parts-search-title">Find the right replacement part</h2>
        <p>Search by part number, tool model, or product name—or find your tool diagram first.</p>
      </div>
      <form className="dtb-parts-search__form" onSubmit={searchParts} role="search">
        <label htmlFor="dtb-parts-search-input">Part number, tool model, or part name</label>
        <div className="dtb-parts-search__controls">
          <input
            id="dtb-parts-search-input"
            type="search"
            value={query}
            onChange={(event) => { setQuery(event.target.value); setSubmitted(''); }}
            placeholder="For example, a model or part number"
          />
          <button type="submit">Search parts</button>
          <button type="button" className="dtb-parts-search__secondary" onClick={searchDiagrams}>Find a tool diagram</button>
        </div>
      </form>
      {submitted && (
        <div className="dtb-parts-search__results" aria-live="polite">
          <h3>Tool diagrams matching “{submitted}”</h3>
          {status === 'loading' ? (
            <p role="status">Loading published tool diagrams…</p>
          ) : status === 'error' ? (
            <p>Tool diagrams are temporarily unavailable. You can still browse the parts catalog or choose a brand below.</p>
          ) : matches.length ? (
            <ul>
              {matches.map((item) => (
                <li key={item.id}>
                  <Link to={buildSchematicDetailPath(item.id, item.brand?.id)}>
                    <span>{item.title}</span>
                    <small>{[item.brand?.name, item.category?.name].filter(Boolean).join(' · ')}</small>
                  </Link>
                </li>
              ))}
            </ul>
          ) : (
            <p>No published diagram matched that search. Try the parts catalog, or choose a brand below.</p>
          )}
        </div>
      )}
    </section>
  );
}

export default function BrandSelector({ brands = [], status = 'success', catalog = {} }) {
  const unifiedBrands = [...brands].sort((a, b) => a.name.localeCompare(b.name));
  const statusMessage = status === 'loading'
    ? 'Loading published tool diagrams…'
    : status === 'error'
      ? 'Tool schematics could not be loaded. Please try again shortly.'
      : status === 'empty'
        ? 'No tool schematic brands are published right now.'
        : '';

  return (
    <div className="dtb-parts-landing">
      {statusMessage && (
        <p className="dtb-schematics-status" role={status === 'error' ? 'alert' : 'status'} aria-live="polite">{statusMessage}</p>
      )}
      <PartsSearch catalog={catalog} status={status} />
      <section className="dtb-parts-brands" id="dtb-parts-brands" aria-labelledby="dtb-parts-brands-title">
        <div className="dtb-parts-section-heading">
          <div>
            <p className="dtb-parts-eyebrow">Browse by manufacturer</p>
            <h2 id="dtb-parts-brands-title">Choose your tool brand</h2>
            <p>Select a brand to find a model-specific schematic or shop its replacement parts.</p>
          </div>
          <Link className="dtb-parts-all-link" to="/parts?all=1">Browse all replacement parts <span aria-hidden="true">→</span></Link>
        </div>
        <div className="dtb-parts-brand-grid" aria-busy={status === 'loading' ? 'true' : undefined}>
          {unifiedBrands.map((brand) => <UnifiedBrandCard key={brand.id} brand={brand} />)}
        </div>
      </section>
      <section className="dtb-parts-howto" aria-labelledby="dtb-parts-howto-title">
        <div className="dtb-parts-section-heading">
          <div>
            <p className="dtb-parts-eyebrow">A quick fit check</p>
            <h2 id="dtb-parts-howto-title">How to identify the right part</h2>
          </div>
        </div>
        <ol>
          <li><span>1</span><div><h3>Confirm the tool</h3><p>Check the manufacturer and exact model on your tool before searching.</p></div></li>
          <li><span>2</span><div><h3>Open its schematic</h3><p>Choose the tool diagram and locate the numbered callout for the component.</p></div></li>
          <li><span>3</span><div><h3>Match the listing</h3><p>Compare the callout, part number, and model details with the product listing before ordering.</p></div></li>
        </ol>
        <p className="dtb-parts-help-link">Need help identifying a part? <Link to="/help/guides/find-a-replacement-part">Read our replacement-part guide</Link> or <Link to="/contact">contact our team</Link>.</p>
      </section>
      <section className="dtb-parts-faq" aria-labelledby="dtb-parts-faq-title">
        <p className="dtb-parts-eyebrow">Replacement parts help</p>
        <h2 id="dtb-parts-faq-title">Common questions</h2>
        <details><summary>Can I search by tool model or part number?</summary><p>Yes. Search the parts catalog by part number, tool model, or part name. If you need help confirming which component matches your tool, open its schematic and compare the callout with the part listing.</p></details>
        <details><summary>How do I make sure a part fits my tool?</summary><p>Match the manufacturer, exact tool model, schematic callout, and part number. Similar names or appearance alone do not confirm compatibility.</p></details>
        <details><summary>What if I cannot find my tool or part?</summary><p>Check the available brand diagrams, then contact our team with the tool model and any part number or callout you have.</p></details>
      </section>
    </div>
  );
}
