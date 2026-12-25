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

// These routes contain session, account, or case-specific workflow state. Keep
// their indexing policy centralized so a page cannot become indexable simply
// because its local SEOHead call forgot the noindex prop.
function isNonIndexableRoute(pathname) {
  return pathname === '/cart'
    || pathname === '/checkout'
    || pathname.startsWith('/checkout/')
    || pathname === '/dashboard'
    || pathname.startsWith('/dashboard/')
    || pathname === '/settings'
    || pathname.startsWith('/settings/')
    || ['/login', '/register', '/forgot-password', '/reset-password'].includes(pathname)
    || pathname === '/order'
    || pathname.startsWith('/order/')
    || pathname === '/order-tracking'
    || pathname.startsWith('/order-tracking/')
    || pathname === '/returns'
    || pathname.startsWith('/returns/')
    || pathname === '/repairs/start'
    || pathname === '/repairs/track'
    || pathname.startsWith('/repairs/status/')
    || pathname.startsWith('/support/status/')
    || pathname === '/preview'
    || pathname.startsWith('/preview/')
    || pathname === '/error'
    || pathname.startsWith('/error/');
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

export function compactSeoTitle(title) {
  let compact = String(title || '')
    .replace(/(?:Height Range|Handle Length|Size \/ Model|Applicator Type|Adapter Type|Tool Type|Corner Type|Configuration|Model|Length|Size):\s*/giu, '')
    .replace(/(\d+(?:\.\d+)?)-Inch\s+x\s+(\d+(?:\.\d+)?)-Inch\s+x\s+(\d+(?:\.\d+)?)-Inch/giu, '$1 x $2 x $3 in')
    .replace(/\b(\d+)-Inch,\s*(\d+)-Inch,\s*(\d+)-Inch\b/giu, '$1, $2 & $3 in')
    .replace(/\s{2,}/gu, ' ')
    .trim();

  const length = (value) => Array.from(value).length;
  if (length(compact) > 70) compact = compact.replace(/\s+Replacement Part$/iu, '');
  if (length(compact) > 70) compact = compact.replace(/\s+Parts Diagram$/iu, ' Parts');
  if (length(compact) > 70) compact = stripSiteName(compact);
  if (length(compact) > 70) compact = `${Array.from(compact).slice(0, 69).join('').trimEnd()}…`;
  return compact;
}

function normalizeSeoDescription(description) {
  const plain = String(description || '')
    .replace(/<[^>]*>/gu, ' ')
    .replace(/&nbsp;|&#0*160;/giu, ' ')
    .replace(/&amp;/giu, '&')
    .replace(/&quot;/giu, '"')
    .replace(/&apos;|&#0*39;/giu, "'")
    .replace(/&lt;/giu, '<')
    .replace(/&gt;/giu, '>')
    .replace(/\s+/gu, ' ')
    .trim();
  const characters = Array.from(plain);
  return characters.length > 160 ? `${characters.slice(0, 159).join('').trimEnd()}…` : plain;
}

function serializeJsonLd(value) {
  try {
    const serialized = JSON.stringify(value);
    if (typeof serialized !== 'string') return '{}';
    return serialized.replace(/[<>&\u2028\u2029]/g, (character) => ({
      '<': '\\u003c',
      '>': '\\u003e',
      '&': '\\u0026',
      '\u2028': '\\u2028',
      '\u2029': '\\u2029',
    })[character]);
  } catch {
    return '{}';
  }
}

function normalizeBrowserTitle(title, pathname, noSuffix) {
  const routeTitle = noSuffix ? '' : routeTitleFor(pathname);
  const cleanTitle = stripSiteName(routeTitle || title);
  return compactSeoTitle(cleanTitle);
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
  const fullTitle = compactSeoTitle(browserTitle
    ? (noSuffix ? browserTitle : `${browserTitle} | ${SITE_NAME}`)
    : SITE_NAME);

  // Truncate description
  const safeDesc = normalizeSeoDescription(routeDescription);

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
  const hasCollectionSchema = schemas.some((item) => item?.['@type'] === 'CollectionPage');
  const hasArticleSchema = schemas.some((item) => item?.['@type'] === 'Article');

  useLayoutEffect(() => {
    // Taxonomy route HTML contains a server-generated CollectionPage graph so
    // crawlers retain useful structured data before hydration. Once the page's
    // authoritative catalog facets are ready, replace that fallback with the
    // richer React Helmet schema and avoid emitting duplicate entities.
    if (hasCollectionSchema) {
      document.getElementById('dtb-taxonomy-structured-data')?.remove();
    }
    if (hasArticleSchema) {
      document.getElementById('dtb-guide-structured-data')?.remove();
    }
    const setContent = (key, value) => {
      const node = document.head.querySelector(`[data-dtb-seo="${key}"]`);
      if (node) node.setAttribute('content', value);
    };
    const titleNode = document.head.querySelector('[data-dtb-seo="title"]');
    if (titleNode) titleNode.textContent = fullTitle;
    setContent('description', safeDesc);
    setContent('robots', noindex || isNonIndexableRoute(pathname) || !SEARCH_INDEXING_ENABLED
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
  }, [fullTitle, safeDesc, noindex, pathname, canonicalUrl, ogType, ogImage, ogImageAlt, hasCollectionSchema, hasArticleSchema]);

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
          dangerouslySetInnerHTML={{ __html: serializeJsonLd(s) }}
        />
      ))}
    </Helmet>
  );
}
