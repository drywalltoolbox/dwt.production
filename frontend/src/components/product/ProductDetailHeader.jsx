import { Link } from 'react-router-dom';
import { shouldShowCompareAtPrice } from '../../utils/productPricing.js';
import ProductRating, { getProductRatingActionLabel } from './ProductRating.jsx';
import '../../styles/product-detail-overview.css';
import '../../styles/product-detail-brand.css';

function getProductUrl(product) {
  const slug = product?.slug || product?.post_name || '';
  if (slug) return `/products/${slug}`;
  return '/products';
}

function toFinitePrice(value) {
  const parsed = Number.parseFloat(value);
  return Number.isFinite(parsed) ? parsed : null;
}

export default function ProductDetailHeader({
  product,
  productUrl: productUrlOverride,
  effectiveName,
  effectiveSku,
  brandLabel,
  brandLogoSrc,
  brandLogoWidth,
  brandLogoHeight,
  brandLogoClassName = '',
  isOutOfStock,
  stockStatus = '',
  displayPrice,
  pricePrefix,
  compareAt,
  rawPrice,
  money,
  onProductTitleClick,
  onBrandClick,
  onReviewsClick,
  rating = 0,
  ratingCount = 0,
}) {
  const productUrl = productUrlOverride || getProductUrl(product);
  const brandSlug = product?.brand_taxonomy_slug || '';
  const BrandLogo = brandSlug ? Link : 'div';
  const title = effectiveName || product.sku || product.part_number;
  // ProductDetail owns variation resolution and passes the effective selected
  // variation's price explicitly. Do not re-read price fields from `product`
  // here: for variable PDPs that object is the parent/default-card context and
  // can legitimately carry the first/default variation price.
  const rawPriceValue = toFinitePrice(rawPrice);
  const resolvedRegularPrice = toFinitePrice(compareAt);
  const primaryPrice = rawPriceValue != null ? money(rawPriceValue) : displayPrice;
  const stockLabel = stockStatus === 'outofstock'
    ? 'Out of Stock'
    : stockStatus === 'instock'
      ? 'In Stock'
      : stockStatus === 'onbackorder'
        ? 'Available on Backorder'
        : 'Availability Varies';

  return (
    <header className="dtb-pdp-header">
      {brandLogoSrc ? (
        <BrandLogo {...(brandSlug ? { to: `/products/brands/${encodeURIComponent(brandSlug)}`, 'aria-label': `Shop ${brandLabel} products`, onClick: onBrandClick } : {})} className="dtb-pdp-header__brand-logo-wrap">
          <img
            src={brandLogoSrc}
            alt={`${brandLabel || 'Product brand'} logo`}
            width={brandLogoWidth}
            height={brandLogoHeight}
            className={`dtb-pdp-header__brand-logo ${brandLogoClassName}`.trim()}
            loading="eager"
            decoding="async"
          />
        </BrandLogo>
      ) : brandLabel ? (
        <div className="dtb-pdp-header__brand-eyebrow">{brandLabel}</div>
      ) : null}

      <h1 className="dtb-pdp-header__title">
        {productUrl ? (
          <Link
            to={productUrl}
            className="dtb-pdp-header__title-link"
            onClick={onProductTitleClick}
          >
            {title}
          </Link>
        ) : title}
      </h1>

      <button
        type="button"
        onClick={onReviewsClick}
        aria-label={getProductRatingActionLabel(rating, ratingCount)}
        className="dtb-pdp-header__reviews dtb-pdp-header__reviews--inline"
      >
        <ProductRating rating={rating} ratingCount={ratingCount} />
      </button>

      <div className="dtb-pdp-header__price-block">
        <div className="dtb-pdp-header__price-row" aria-live="polite" aria-atomic="true">
          <span className="dtb-pdp-header__price">
            {pricePrefix}{primaryPrice}
          </span>
          {shouldShowCompareAtPrice(rawPriceValue, resolvedRegularPrice) ? (
            <>
              <span className="dtb-pdp-header__compare-at">
                ${money(resolvedRegularPrice)}
              </span>
              <span className="dtb-pdp-header__savings">
                You save ${money(resolvedRegularPrice - rawPriceValue)}
              </span>
            </>
          ) : null}
        </div>
      </div>

      <div className="dtb-pdp-header__identity-row">
        {effectiveSku ? (
          <span className="dtb-pdp-header__identity-sku">SKU: {effectiveSku}</span>
        ) : null}
        <span className={`dtb-pdp-header__meta-stock${isOutOfStock ? ' is-out' : stockStatus === 'instock' ? '' : ' is-unknown'}`}>
          <span className="dtb-pdp-header__meta-stock-dot" aria-hidden="true" />
          {stockLabel}
        </span>
      </div>

    </header>
  );
}
