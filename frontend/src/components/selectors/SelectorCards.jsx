import { ChevronRight } from 'lucide-react';
import { Link } from 'react-router-dom';

export function SelectorGrid({ children, variant = 'categories', className = '', ariaBusy = false }) {
  return (
    <div
      className={`dtb-selector-grid dtb-selector-grid--${variant}${className ? ` ${className}` : ''}`}
      aria-busy={ariaBusy ? 'true' : undefined}
    >
      {children}
    </div>
  );
}

export function MediaSelectorCard({
  title,
  meta,
  badge,
  image,
  imageAlt = '',
  imageSrcSet,
  imageSizes,
  imageLoading = 'lazy',
  imageFetchPriority,
  onClick,
  to,
  className = '',
  media,
  showChevron = true,
}) {
  const Element = to ? Link : 'button';
  return (
    <Element
      {...(to ? { to } : { type: 'button' })}
      className={`dtb-selector-card dtb-selector-card--media${className ? ` ${className}` : ''}`}
      aria-label={[title, meta, badge].filter(Boolean).join(', ')}
      onClick={onClick}
    >
      <span className="dtb-selector-card__media-frame" aria-hidden="true">
        {media || (image ? (
          <img
            src={image}
            srcSet={imageSrcSet}
            sizes={imageSizes}
            alt={imageAlt}
            className="dtb-selector-card__image"
            loading={imageLoading}
            fetchPriority={imageFetchPriority}
            decoding="async"
          />
        ) : null)}
      </span>
      <span className="dtb-selector-card__scrim" aria-hidden="true" />
      {badge ? <span className="dtb-selector-card__badge">{badge}</span> : null}
      <span className="dtb-selector-card__overlay">
        <span className="dtb-selector-card__text">
          <span className="dtb-selector-card__title">{title}</span>
          {meta ? <span className="dtb-selector-card__meta">{meta}</span> : null}
        </span>
        {showChevron ? <ChevronRight className="dtb-selector-card__chevron" size={18} aria-hidden="true" /> : null}
      </span>
    </Element>
  );
}

export function BrandSelectorCard({
  name,
  logo,
  meta,
  onClick,
  to,
  className = '',
  style,
  logoStyle,
  logoWidth,
  logoHeight,
}) {
  const Element = to ? Link : 'button';
  return (
    <Element
      {...(to ? { to } : { type: 'button' })}
      className={`dtb-selector-card dtb-selector-card--brand${className ? ` ${className}` : ''}`}
      aria-label={name}
      style={style}
      onClick={onClick}
    >
      {logo ? (
        <img
          src={logo}
          alt=""
          className="dtb-selector-card__brand-logo"
          width={logoWidth}
          height={logoHeight}
          style={logoStyle}
          loading="lazy"
          decoding="async"
        />
      ) : null}
      <span className={`dtb-selector-card__title${logo ? ' dtb-selector-card__title--visually-hidden' : ''}`}>{name}</span>
      {meta ? <span className="dtb-selector-card__brand-meta">{meta}</span> : null}
    </Element>
  );
}
