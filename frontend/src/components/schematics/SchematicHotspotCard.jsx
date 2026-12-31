/**
 * frontend/src/components/schematics/SchematicHotspotCard.jsx
 *
 * Ported verbatim (markup, BEM class names, and title auto-fit logic) from
 * the legacy `docs/_working/frontend-legacy/frontend/src/components/schematics/
 * SchematicHotspotCard.jsx`. Active styles live in `schematics-page.css` and
 * `schematic-hotspot-card.css` under the `.schematic-hotspot-card*`
 * selectors — do not rename these classes without updating those styles.
 *
 * Data wiring: the dtb-schematics REST payload
 * (`GET /wp-json/dtb/v1/schematics/{id}`, see `frontend/src/api/schematicsApi.js`)
 * carries the stored schematic relationship plus a compact, live
 * WooCommerce product/variation projection. That projection is the primary
 * image/price/stock source and avoids one request per opened hotspot. The
 * SKU lookup remains only as backward compatibility while an older backend
 * response may still be cached or deployed.
 */
import { useRef, useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { CheckCircle2, Mail, MessageSquareText, Minus, Plus, Send, ShoppingCart, UserRound, X } from 'lucide-react';
import { apiClient } from '../../api/client';
import { useCart } from '../../context/CartContext';
import { PLACEHOLDER_IMAGE } from '../../constants/images';
import { TAPETECH_PART_DESCRIPTIONS } from '../../data/tapetechPartDescriptions';
import { useHotspotProduct } from '../../hooks/useHotspotProduct';
import { resolveStorefrontUrl } from '../../utils/documentNavigation';
import { schematicPartLookupSku, schematicPartReference, schematicPartStatus } from '../../utils/schematicPartPresentation';

function isIdentifierOnlyPartName(name, identifiers = []) {
  const value = String(name || '').trim();
  if (!value) return true;
  if (identifiers.some((identifier) => identifier && value.toLowerCase() === String(identifier).trim().toLowerCase())) return true;
  return /^(?:tapetech\s+)?part(?:\s*\([^)]*\)|\s+\S.*)?$/i.test(value);
}

function HotspotCardSkeleton({ displayCode, codeLabel }) {
  return (
    <div className="schematic-hotspot-card__skeleton" aria-hidden="true">
      <div className="schematic-hotspot-card__title-skeleton">
        <span />
        <span />
      </div>

      {displayCode ? (
        <div className="schematic-hotspot-card__sku schematic-hotspot-card__sku--loading">
          {codeLabel}: {displayCode}
        </div>
      ) : null}

      <div className="schematic-hotspot-card__footer schematic-hotspot-card__footer--loading">
        <span className="schematic-hotspot-card__price-skeleton" />
        <span className="schematic-hotspot-card__cta-skeleton" />
      </div>
    </div>
  );
}

function resolveHotspotProductUrl(wcProduct, fallbackUrl = '') {
  // Schematic product projections carry identity, while the React storefront
  // owns route construction. Never prioritize a WooCommerce permalink here:
  // it may encode a variation as attributes instead of the PDP's
  // SKU-based variation path contract.
  const variationId = Number(wcProduct?.id);
  const parentId = Number(wcProduct?.parent_id ?? wcProduct?.parentId);
  const parentSlug = String(wcProduct?.parent_slug ?? wcProduct?.parentSlug ?? '').trim();
  const sku = String(wcProduct?.sku || '').trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  if (parentId > 0 && Number.isFinite(variationId) && variationId > 0 && parentSlug && sku) {
    return `/products/${encodeURIComponent(parentSlug)}/${encodeURIComponent(sku)}`;
  }

  // A top-level normalized product exposes its own canonical slug.
  const slug = String(wcProduct?.slug || '').trim();
  if (slug) return `/products/${encodeURIComponent(slug)}`;

  // Payloads without product identity are handled by the exact-SKU lookup
  // below. Schematic-only parts return to catalog discovery.
  const fallback = resolveStorefrontUrl(fallbackUrl);
  return fallback.startsWith('/products/') ? fallback : '/products';
}

function PartRequestForm({ part, schematicContext, displayName, displayCode, codeLabel, image, onClose }) {
  const [formData, setFormData] = useState({ name: '', email: '', notes: '' });
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [ticketNumber, setTicketNumber] = useState('');
  const [submitted, setSubmitted] = useState(false);
  const submissionLock = useRef(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (submissionLock.current) return;
    submissionLock.current = true;
    setError('');
    setSubmitting(true);

    const details = [
      'Part request submitted from the schematic viewer.',
      `Part: ${displayName}`,
      `${codeLabel}: ${displayCode || 'Not provided'}`,
      `Schematic callout: ${part.part_ref || 'Not provided'}`,
      `Brand: ${schematicContext?.brand || 'Not provided'}`,
      `Schematic: ${schematicContext?.title || 'Not provided'}`,
      `Page: ${schematicContext?.pageNumber || schematicContext?.pageLabel || 'Not provided'}`,
      `Variant: ${schematicContext?.variant || 'Not provided'}`,
      '',
      'Customer notes:',
      formData.notes.trim() || 'None provided',
    ].join('\n');

    try {
      const response = await apiClient('/wp-json/dtb/v1/support/submit', {
        method: 'POST',
        body: JSON.stringify({
          name: formData.name.trim(),
          email: formData.email.trim(),
          subject: `Part request: ${displayCode || displayName}`.slice(0, 240),
          message: details,
          type: 'contact',
          website: '',
        }),
      });
      setTicketNumber(String(response?.ticket_number || ''));
      setSubmitted(true);
    } catch (submitError) {
      setError(submitError?.message || 'We could not send your request. Please try again.');
    } finally {
      submissionLock.current = false;
      setSubmitting(false);
    }
  };

  return (
    <form className="schematic-part-request" onSubmit={handleSubmit}>
      <header className="schematic-part-request__header">
        <div>
          <h3>{submitted ? 'Request received' : 'Request a part'}</h3>
          <p>{submitted ? 'Our parts team will follow up by email.' : 'Can’t find this part in our store? We’ll help you source it.'}</p>
        </div>
        <button type="button" className="schematic-part-request__close" onClick={onClose} aria-label="Close part request">
          <X size={21} aria-hidden="true" />
        </button>
      </header>

      <div className="schematic-part-request__item">
        <div className="schematic-part-request__image">
          {image ? <img src={image} alt="" /> : <span aria-hidden="true">PART</span>}
        </div>
        <div className="schematic-part-request__item-copy">
          {schematicContext?.brand ? <strong>{schematicContext.brand}</strong> : null}
          <span>{displayName}</span>
          <small>{codeLabel}: {displayCode || 'Not provided'}</small>
        </div>
      </div>

      {submitted ? (
        <div className="schematic-part-request__success" role="status">
          <CheckCircle2 size={24} aria-hidden="true" />
          <span>Request submitted{ticketNumber ? ` · ${ticketNumber}` : ''}</span>
          <button type="button" onClick={onClose}>Done</button>
        </div>
      ) : (
        <>
          <label className="schematic-part-request__field">
            <span><UserRound size={20} aria-hidden="true" /> Your name <b aria-hidden="true">*</b></span>
            <input autoFocus autoComplete="name" name="name" value={formData.name} onChange={(event) => setFormData((current) => ({ ...current, name: event.target.value }))} placeholder="Enter your name" required maxLength={120} disabled={submitting} />
          </label>
          <label className="schematic-part-request__field">
            <span><Mail size={20} aria-hidden="true" /> Email address <b aria-hidden="true">*</b></span>
            <input type="email" autoComplete="email" name="email" value={formData.email} onChange={(event) => setFormData((current) => ({ ...current, email: event.target.value }))} placeholder="you@example.com" required maxLength={254} disabled={submitting} />
          </label>
          <label className="schematic-part-request__field">
            <span><MessageSquareText size={20} aria-hidden="true" /> Notes <em>(optional)</em></span>
            <textarea name="notes" value={formData.notes} onChange={(event) => setFormData((current) => ({ ...current, notes: event.target.value }))} placeholder="Anything else we should know?" rows={3} maxLength={1200} disabled={submitting} />
          </label>
          {error ? <p className="schematic-part-request__error" role="alert">{error}</p> : null}
          <button type="submit" className="schematic-part-request__submit" disabled={submitting}>
            <Send size={21} aria-hidden="true" />
            {submitting ? 'Sending request…' : 'Submit part request'}
          </button>
        </>
      )}
    </form>
  );
}

export default function SchematicHotspotCard({ part, schematicContext, isMobile = false, onClose, onAddToCart, addingToCart }) {
  const { addToCart } = useCart();
  const location = useLocation();
  const [localAdding, setLocalAdding] = useState(false);
  const [quantity, setQuantity] = useState(1);
  const [requestOpen, setRequestOpen] = useState(false);

  const projectedProduct = part?.resolution_state === 'resolved' && part?.product && typeof part.product === 'object'
    ? part.product
    : null;
  const projectedRouteIsComplete = Boolean(
    projectedProduct?.slug
    || (projectedProduct?.parent_id && projectedProduct?.parent_slug),
  );
  const { product: fetchedProduct, stockStatus: liveStockStatus, isLoading } =
    useHotspotProduct(schematicPartLookupSku(part, projectedRouteIsComplete));

  if (!part) return null;

  const { value: displayCode, label: codeLabel } = schematicPartReference(part);

  // An older response can carry a compact product card but omit the route
  // identity fields. In that case, prefer the exact-SKU resolver's fresh
  // variation-aware result over the stale projection.
  const wcProduct = fetchedProduct || projectedProduct;
  const schematicTitle = typeof part.title === 'string' ? part.title.trim() : '';
  const productTitle = typeof wcProduct?.name === 'string' ? wcProduct.name.trim() : '';
  const nameIdentifiers = [displayCode, part.part_ref, part.mpn];
  const displayName = !isIdentifierOnlyPartName(productTitle, nameIdentifiers)
    ? productTitle
    : !isIdentifierOnlyPartName(schematicTitle, nameIdentifiers)
      ? schematicTitle
      : TAPETECH_PART_DESCRIPTIONS[displayCode] || schematicTitle || 'Part';
  const isStaticResolved = part.resolution_state === 'resolved';
  const isStaticAvailable = part.available !== false;
  const staticStockStatus = isStaticResolved && isStaticAvailable ? 'instock' : 'unknown';

  const hasLiveProduct = Boolean(wcProduct?.id);
  const stockStatus = isLoading
    ? null
    : hasLiveProduct ? (wcProduct.stock_status || liveStockStatus || 'unknown') : staticStockStatus;

  const primaryImage = wcProduct?.images?.[0] || '';
  const displayImage = primaryImage || PLACEHOLDER_IMAGE;
  const parsedPrice = parseFloat(wcProduct?.price);
  const canAddToCart = hasLiveProduct
    && part.resolution_state === 'resolved'
    && part.orderable !== false
    && Number.isFinite(parsedPrice)
    && wcProduct?.purchasable !== false
    && stockStatus !== 'outofstock';
  const effectiveProductUrl = hasLiveProduct ? resolveHotspotProductUrl(wcProduct, part.product_url || '') : '';
  const diagramOrigin = {
    path: `${location.pathname}${location.search}`,
    title: schematicContext?.title || '',
    sku: wcProduct?.sku || part.sku || '',
  };
  const isAdding = addingToCart === part.part_ref || localAdding;

  const priceLabel = canAddToCart ? `$${parsedPrice.toFixed(2)}` : null;
  const titleNode = effectiveProductUrl ? (
    <Link
      to={effectiveProductUrl}
      state={{ diagramOrigin }}
      onClick={(e) => e.stopPropagation()}
      style={{ color: 'inherit', textDecoration: 'none' }}
      className="hotspot-modal-title-link"
    >
      {displayName}
    </Link>
  ) : displayName;

  const handleAdd = async (event) => {
    event.stopPropagation();
    if (!canAddToCart || isAdding) return;

    if (onAddToCart) {
      onAddToCart(quantity);
      return;
    }

    setLocalAdding(true);
    try {
      await addToCart({
        id: wcProduct.id,
        name: wcProduct.name || part.title,
        brand: part.brand,
        price: parsedPrice,
        part_number: wcProduct.sku || part.mpn || part.sku,
        sku: wcProduct.sku || part.sku || part.mpn,
        image: primaryImage,
        permalink: effectiveProductUrl,
        metadata: [
          { key: '_dtb_source_surface', value: 'schematic' },
          { key: '_dtb_schematic_id', value: schematicContext?.id || '' },
          { key: '_dtb_schematic_page_id', value: schematicContext?.pageId || '' },
          { key: '_dtb_schematic_page_number', value: String(schematicContext?.pageNumber || '') },
          { key: '_dtb_schematic_part_ref', value: part.part_ref || '' },
          { key: '_dtb_schematic_variant', value: schematicContext?.variant || '' },
        ].filter((entry) => entry.value),
      }, quantity);
      onClose?.();
    } finally {
      setLocalAdding(false);
    }
  };

  const handleClose = (event) => {
    event.preventDefault();
    event.stopPropagation();
    onClose?.();
  };

  return (
    <div
      className={`schematic-hotspot-card${isLoading ? ' schematic-hotspot-card--resolving' : ''}${requestOpen ? ' schematic-hotspot-card--requesting' : ''}`}
      aria-busy={isLoading ? 'true' : 'false'}
    >
      {requestOpen ? (
        <PartRequestForm
          part={part}
          schematicContext={schematicContext}
          displayName={displayName}
          displayCode={displayCode}
          codeLabel={codeLabel}
          image={displayImage}
          onClose={onClose}
        />
      ) : (
        <>
      <div className="schematic-hotspot-card__product-row">
        <div className="schematic-hotspot-card__image">
          {displayImage ? (
            <img src={displayImage} alt={primaryImage ? displayName : 'Photo coming soon'} className="hotspot-modal-image" />
          ) : isLoading ? (
            <div className="hotspot-modal-image-skeleton" aria-hidden="true" />
          ) : null}
        </div>

        <div className="schematic-hotspot-card__info">
        {onClose && (
          <button
            type="button"
            className="schematic-hotspot-card__close"
            onPointerDown={(event) => event.stopPropagation()}
            onPointerUp={(event) => event.stopPropagation()}
            onClick={handleClose}
            aria-label="Close part details"
            style={{
              zIndex: 20,
              pointerEvents: 'auto',
              touchAction: 'manipulation',
            }}
          >
            <svg
              width="16"
              height="16"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2.5"
              strokeLinecap="round"
              aria-hidden="true"
              focusable="false"
              style={{ pointerEvents: 'none' }}
            >
              <path d="M18 6L6 18M6 6l12 12" />
            </svg>
          </button>
        )}

        {isLoading ? (
          <HotspotCardSkeleton displayCode={displayCode} codeLabel={codeLabel} />
        ) : (
          <>
            <h3 className="schematic-hotspot-card__title">
              {titleNode}
            </h3>

            {displayCode ? (
              <div className="schematic-hotspot-card__sku">
                {codeLabel}: {displayCode}
              </div>
            ) : null}
            {schematicPartStatus(part) ? <div className="schematic-hotspot-card__sku">{schematicPartStatus(part)}</div> : null}

            {canAddToCart && effectiveProductUrl ? (
              <Link
                to={effectiveProductUrl}
                state={{ diagramOrigin }}
                onClick={(event) => { event.stopPropagation(); onClose?.(); }}
                className="schematic-hotspot-card__details-link"
              >
                {effectiveProductUrl === '/products' ? 'Browse parts' : 'View product details'}
              </Link>
            ) : null}

            {isMobile && canAddToCart ? (
              <div className="schematic-hotspot-card__price-group">
                <span className="schematic-hotspot-card__price">{priceLabel}</span>
              </div>
            ) : null}
          </>
        )}
        </div>
      </div>

      {!isLoading && (
        <div className="schematic-hotspot-card__footer">
          {!isMobile && canAddToCart ? (
            <span className="schematic-hotspot-card__price-group">
              <span className="schematic-hotspot-card__price">{priceLabel}</span>
            </span>
          ) : null}
          {canAddToCart ? (
            <>
            {isMobile && (
              <div className="schematic-hotspot-card__quantity" role="group" aria-label="Quantity">
                <button
                  type="button"
                  aria-label="Decrease quantity"
                  onClick={(event) => { event.stopPropagation(); setQuantity((current) => Math.max(1, current - 1)); }}
                  disabled={quantity <= 1 || isAdding}
                >
                  <Minus size={16} aria-hidden="true" />
                </button>
                <span aria-live="polite">{quantity}</span>
                <button
                  type="button"
                  aria-label="Increase quantity"
                  onClick={(event) => { event.stopPropagation(); setQuantity((current) => current + 1); }}
                  disabled={isAdding}
                >
                  <Plus size={16} aria-hidden="true" />
                </button>
              </div>
            )}
            <button
              type="button"
              className="schematic-hotspot-card__cta"
              disabled={isAdding}
              onClick={handleAdd}
              data-dtb-cart-action="add"
            >
              {isMobile && !isAdding ? <ShoppingCart className="schematic-hotspot-card__cta-icon" size={21} aria-hidden="true" /> : null}
              {isAdding ? 'Adding…' : isMobile ? 'Add to cart' : 'Add'}
            </button>
            </>
          ) : (
            <>
              <button
                type="button"
                className="schematic-hotspot-card__cta schematic-hotspot-card__request-cta"
                onClick={() => setRequestOpen(true)}
              >
                {isMobile ? 'Request this part' : 'Request part'}
              </button>
              {effectiveProductUrl ? (
                <Link
                  to={effectiveProductUrl}
                  state={{ diagramOrigin }}
                  onClick={(event) => { event.stopPropagation(); onClose?.(); }}
                  className="schematic-hotspot-card__view-link"
                >
                  {effectiveProductUrl === '/products' ? 'Browse parts' : 'View product'}
                </Link>
              ) : null}
            </>
          )}
        </div>
      )}
        </>
      )}
    </div>
  );
}
