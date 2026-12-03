/**
 * frontend/src/components/shared/SEOHead.jsx
 *
 * Reusable document-head manager powered by react-helmet-async.
 * Drop this component anywhere in a page tree to control that page's
 * <title>, meta tags, Open Graph, Twitter Card, JSON-LD structured data,
 * and resource hints.
 *
 * Props:
 *   title       {string}          — page title; non-product pages receive "| Drywall Toolbox"
 *   description {string}          — meta description (truncated to 160 chars)
 *   canonical   {string}          — canonical URL override
 *   og          {object}          — Open Graph overrides: { type, image, imageAlt }
 *   schema      {object|object[]} — JSON-LD schema block(s) to inject
 *   noSuffix    {boolean}         — skip "| Drywall Toolbox" suffix (use for product pages with full custom titles)
 *   noindex     {boolean}         — emit noindex, follow when true
 *   links       {object[]}        — extra <link> tag objects: [{ rel, href, as, type, crossOrigin }]
 */
import { useLayoutEffect } from 'react';
import { Helmet } from 'react-helmet-async';
import { absoluteSiteUrl, canonicalSiteUrl } from '../../utils/siteUrl.js';
import { DTB_LOGO_BLACK_URL } from '../../utils/dtbLogoAssets.js';
import storefrontPublicRoutes from '../../../public/storefront-public-routes.json';

const SITE_NAME      = 'Drywall Toolbox';
const DEFAULT_OG_IMG = DTB_LOGO_BLACK_URL;
const MAX_DESC_LEN   = 160;
const SEARCH_INDEXING_ENABLED =
  process.env.REACT_APP_ENV === 'production' && process.env.REACT_APP_SEARCH_INDEXING !== '0';

const STATIC_ROUTE_TITLES = {
  '/': '',
  '/repairs/track': 'Track a Repair',
  '/terms-of-service': 'Terms of Service',
  '/privacy-policy': 'Privacy Policy',
  '/cart': 'Cart',
  '/checkout': 'Checkout',
  '/checkout/complete': 'Order Complete',
  '/checkout/payment-failed': 'Payment Failed',
  '/checkout/payment-cancelled': 'Payment Cancelled',
  '/login': 'Sign In',
  '/register': 'Create Account',
  '/forgot-password': 'Forgot Password',
  '/reset-password': 'Reset Password',
  '/dashboard': 'Account Dashboard',
  ...Object.fromEntries(
    Object.entries(storefrontPublicRoutes.routes || {}).map(([path, route]) => [path, route.title]),
  ),
};

function normalizedRoutePath(pathname) {
  return String(pathname || '').replace(/\/+$/, '') || '/';
}

function currentPathname() {
  if (typeof window === 'undefined') return '';
  return normalizedRoutePath(window.location.pathname);
}

function routeTitleFor(pathname) {
  if (!pathname) return '';
  return STATIC_ROUTE_TITLES[pathname] || '';
}

function stripSiteName(title) {
  return String(title || '')
    .replace(new RegExp(`\\s*(?:\\||-|—)\\s*${SITE_NAME}\\s*$`, 'i'), '')
    .trim();
}

function normalizeBrowserTitle(title, pathname, noSuffix) {
  const routeTitle = noSuffix ? '' : routeTitleFor(pathname);
  const cleanTitle = stripSiteName(title);
  return routeTitle || cleanTitle;
}

export default function SEOHead({
  title       = '',
  description = '',
  canonical   = '',
  og          = {},
  schema      = null,
  noSuffix    = false,
  noindex     = false,
  links       = [],
}) {
  const pathname = currentPathname();
  const publicRoute = storefrontPublicRoutes.routes?.[pathname];
  const hasCatalogSearch = ['/products', '/products/brands'].includes(pathname)
    && typeof window !== 'undefined'
    && new URLSearchParams(window.location.search).has('search');
  const routeDescription = publicRoute && !hasCatalogSearch ? publicRoute.description : description;
  const browserTitle = normalizeBrowserTitle(title, pathname, noSuffix);
  const fullTitle = browserTitle
    ? (noSuffix ? browserTitle : `${browserTitle} | ${SITE_NAME}`)
    : SITE_NAME;

  // Truncate description
  const safeDesc = routeDescription.length > MAX_DESC_LEN
    ? `${routeDescription.slice(0, MAX_DESC_LEN - 1)}…`
    : routeDescription;

  // Canonical URL
  const canonicalPath = canonical || (typeof window !== 'undefined' ? window.location.pathname : '/');
  const canonicalUrl = canonicalSiteUrl(canonicalPath);

  // Open Graph
  const ogType     = og.type     || 'website';
  const ogImage    = og.image ? absoluteSiteUrl(og.image) : DEFAULT_OG_IMG;
  const ogImageAlt = og.imageAlt || SITE_NAME;

  // Normalise schema to an array so we can render multiple blocks
  const schemas = schema
    ? (Array.isArray(schema) ? schema : [schema]).filter(Boolean)
    : [];

  useLayoutEffect(() => {
    const setContent = (key, value) => {
      const node = document.head.querySelector(`[data-dtb-seo="${key}"]`);
      if (node) node.setAttribute('content', value);
    };
    const titleNode = document.head.querySelector('[data-dtb-seo="title"]');
    if (titleNode) titleNode.textContent = fullTitle;
    setContent('description', safeDesc);
    setContent('robots', noindex || !SEARCH_INDEXING_ENABLED
      ? 'noindex, follow'
      : 'index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1');
    const canonicalNode = document.head.querySelector('[data-dtb-seo="canonical"]');
    if (canonicalNode) canonicalNode.setAttribute('href', canonicalUrl);
    setContent('og-type', ogType);
    setContent('og-title', fullTitle);
    setContent('og-description', safeDesc);
    setContent('og-url', canonicalUrl);
    setContent('og-site-name', SITE_NAME);
    setContent('og-image', ogImage);
    setContent('og-image-alt', ogImageAlt);
    setContent('twitter-card', 'summary_large_image');
    setContent('twitter-title', fullTitle);
    setContent('twitter-description', safeDesc);
    setContent('twitter-image', ogImage);
    setContent('twitter-image-alt', ogImageAlt);
  }, [fullTitle, safeDesc, noindex, canonicalUrl, ogType, ogImage, ogImageAlt]);

  return (
    <Helmet>
      {/* Extra link tags (preload, preconnect, etc.) */}
      {links.map((linkProps, i) => {
        const { rel, href, as: asAttr, type: typeAttr, crossOrigin, ...rest } = linkProps;
        return (
          <link
            key={i}
            rel={rel}
            href={href}
            {...(asAttr      ? { as: asAttr }              : {})}
            {...(typeAttr    ? { type: typeAttr }           : {})}
            {...(crossOrigin ? { crossOrigin: crossOrigin } : {})}
            {...rest}
          />
        );
      })}

      {/* JSON-LD structured data */}
      {schemas.map((s, i) => (
        <script
          key={i}
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(s) }}
        />
      ))}
    </Helmet>
  );
}
