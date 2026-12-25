'use strict';

const fs = require('fs');
const path = require('path');
const dotenv = require('dotenv');

const frontendRoot = path.resolve(__dirname, '..');
const repositoryRoot = path.resolve(frontendRoot, '..');
const appEnv = String(process.env.APP_ENV || '').trim().toLowerCase();
const publicUrl = String(process.env.PUBLIC_URL || '').trim().replace(/\/+$/, '');
const deployTarget = String(process.env.DTB_DEPLOY_TARGET || 'siteground').trim().toLowerCase();

if (!['production', 'staging'].includes(appEnv)) {
  throw new Error('APP_ENV must be production or staging for routing validation.');
}

if (appEnv === 'production' && publicUrl !== '') {
  throw new Error('Production routing must be root-mounted with PUBLIC_URL=/ (normalized to empty).');
}
if (appEnv === 'staging' && publicUrl !== '/staging') {
  throw new Error('Staging routing must use PUBLIC_URL=/staging.');
}

const outputRoot = path.join(repositoryRoot, appEnv === 'staging' ? 'dist-staging' : 'dist');
const emittedPath = path.join(outputRoot, '.htaccess');
const sourcePath = appEnv === 'staging'
  ? path.join(repositoryRoot, 'drywalltoolbox', 'staging', '.htaccess')
  : path.join(frontendRoot, '.htaccess');
const manifestPath = path.join(outputRoot, 'asset-manifest.json');
const storefrontRoutesPath = path.join(outputRoot, 'storefront-public-routes.json');
const indexPath = path.join(outputRoot, 'index.html');
const privateIndexPath = path.join(outputRoot, 'private-index.html');
const notFoundPath = path.join(outputRoot, '404.html');
const robotsPath = path.join(outputRoot, 'robots.txt');
const llmsPath = path.join(outputRoot, 'llms.txt');
const appSourcePath = path.join(frontendRoot, 'src', 'App.jsx');
const devServerSourcePath = path.join(frontendRoot, 'webpack.config.cjs');
const schematicSourceRoot = path.join(frontendRoot, 'public', 'brands');
const sharedBrandsOutputRoot = path.join(outputRoot, 'brands');
const sharedLogosOutputRoot = path.join(outputRoot, 'logos');
const sharedEmailAssetsOutputRoot = path.join(outputRoot, 'assets', 'email');

function collectSchematicDatasets(root) {
  const datasets = new Map();
  const pending = [root];

  while (pending.length > 0) {
    const directory = pending.pop();
    if (!fs.existsSync(directory)) continue;

    for (const entry of fs.readdirSync(directory, { withFileTypes: true })) {
      const absolutePath = path.join(directory, entry.name);
      if (entry.isDirectory()) {
        pending.push(absolutePath);
      } else if (
        /^schematic_data[^/]*\.json$/i.test(entry.name) &&
        !['schematic_data.schema.json', 'schematic_data_template.json'].includes(entry.name.toLowerCase())
      ) {
        const relativePath = path.relative(root, absolutePath).split(path.sep).join('/');
        datasets.set(relativePath, fs.readFileSync(absolutePath));
      }
    }
  }

  return datasets;
}

const expected = fs.readFileSync(sourcePath, 'utf8');
const emitted = fs.readFileSync(emittedPath, 'utf8');

if (!fs.existsSync(robotsPath)) {
  throw new Error(`The ${appEnv} artifact is missing robots.txt.`);
}

const robots = fs.readFileSync(robotsPath, 'utf8');
if (robots.charCodeAt(0) === 0xFEFF || /__DTB_(?:ROBOTS|SITEMAP)_RULE__/.test(robots)) {
  throw new Error('The emitted robots.txt must be UTF-8 without a BOM and have all environment placeholders resolved.');
}

const robotsLines = robots.split(/\r?\n/).map((line) => line.trim());
const robotsDirectives = robotsLines.filter((line) => line && !line.startsWith('#'));
const userAgents = robotsDirectives.filter((line) => /^User-agent:/i.test(line));
if (userAgents.length !== 1 || !/^User-agent:\s*\*$/i.test(userAgents[0])) {
  throw new Error('The emitted robots.txt must use one shared User-agent: * group.');
}
if (robotsDirectives.some((line) => !/^(?:User-agent|Allow|Disallow|Sitemap):\s*\S.*$/i.test(line))) {
  throw new Error('The emitted robots.txt contains an unsupported or malformed directive.');
}
if (robotsDirectives.some((line) => /^Disallow:\s*\/(?:sitemap\.xml|sitemaps\/)/i.test(line))) {
  throw new Error('The emitted robots.txt must leave the sitemap index and child sitemaps crawlable.');
}

for (const requiredDirective of [
  'Disallow: /wp-admin/',
  'Disallow: /wp-json/',
  'Allow: /wp-json/dtb/v1/catalog/',
  'Allow: /wp-json/dtb/v1/design/config',
]) {
  if (!robotsDirectives.includes(requiredDirective)) {
    throw new Error(`The emitted robots.txt is missing required directive: ${requiredDirective}`);
  }
}

for (const obsoleteDirective of [
  'Disallow: /dashboard',
  'Disallow: /checkout',
  'Disallow: /cart',
  'Disallow: /settings/',
]) {
  if (robotsDirectives.includes(obsoleteDirective)) {
    throw new Error(`The emitted robots.txt must allow crawlers to read route noindex directives; found ${obsoleteDirective}.`);
  }
}

const emittedIndex = fs.readFileSync(indexPath, 'utf8');
if (!/<meta\s+name="robots"[^>]*content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1"/i.test(emittedIndex)) {
  throw new Error('The application shell must default to indexable; private and non-public routes opt out explicitly.');
}
if (appEnv === 'production') {
  if (!fs.existsSync(privateIndexPath) || !/<meta\s+name="robots"[^>]*content="noindex, follow"/i.test(fs.readFileSync(privateIndexPath, 'utf8'))) {
    throw new Error('Production must emit a dedicated noindex shell for private and case-specific routes.');
  }
  if (!emitted.includes('RewriteRule ^(preview/technical-specifications|cart|settings/woocommerce|login|register|forgot-password|reset-password|dashboard)/?$ private-index.html [QSA,L]')
    || !emitted.includes('RewriteRule ^(repairs/(track|status/[^/]+)|returns/status/[^/]+|checkout/(complete|payment-failed|payment-cancelled)|order/[0-9]+|order-tracking/[^/]+|support/status/[^/]+|dashboard/repairs/[^/]+|error/[^/]+)/?$ private-index.html [QSA,L]')) {
    throw new Error('Private and case-specific routes must use the dedicated noindex shell before React hydrates.');
  }
}

const sitemapDirectives = robotsDirectives.filter((line) => /^Sitemap:/i.test(line));
if (appEnv === 'production') {
  const productionEnvPath = path.join(frontendRoot, '.env.production');
  const productionEnv = fs.existsSync(productionEnvPath)
    ? dotenv.parse(fs.readFileSync(productionEnvPath))
    : {};
  const indexingSetting = (process.env.REACT_APP_SEARCH_INDEXING ?? productionEnv.REACT_APP_SEARCH_INDEXING ?? '1').trim();
  const indexingEnabled = indexingSetting !== '0';
  const configuredSiteUrl = (process.env.REACT_APP_SITE_URL || productionEnv.REACT_APP_SITE_URL || 'https://drywalltoolbox.com')
    .trim()
    .replace(/\/+$/, '');

  if (indexingEnabled && configuredSiteUrl !== 'https://drywalltoolbox.com') {
    throw new Error('Production robots.txt must advertise the canonical HTTPS storefront origin.');
  }
  if (indexingEnabled) {
    if (!/^Allow:\s*\/$/mi.test(robots) || /^Disallow:\s*\/$/mi.test(robots)) {
      throw new Error('Indexable production robots.txt must allow the public site and must not block the root.');
    }
    if (sitemapDirectives.length !== 1 || sitemapDirectives[0] !== `Sitemap: ${configuredSiteUrl}/sitemap.xml`) {
      throw new Error('Indexable production robots.txt must advertise exactly the canonical sitemap index.');
    }
  } else if (!/^Disallow:\s*\/$/mi.test(robots) || sitemapDirectives.length !== 0) {
    throw new Error('Production robots.txt with indexing disabled must block the root and omit the sitemap directive.');
  }
} else {
  if (!/^Allow:\s*\/$/mi.test(robots) || /^Disallow:\s*\/$/mi.test(robots)) {
    throw new Error('Staging robots.txt must allow crawling for authorized SEO audits.');
  }
  if (/^Disallow:\s*\/staging\/?$/mi.test(robots)) {
    throw new Error('Staging robots.txt must not block its own audit surface.');
  }
  if (sitemapDirectives.length !== 0) {
    throw new Error('Staging robots.txt must not advertise a sitemap.');
  }
}

const sourceSchematicDatasets = collectSchematicDatasets(schematicSourceRoot);
if (sourceSchematicDatasets.size === 0) {
  throw new Error('frontend/public/brands contains no schematic_data*.json source datasets.');
}
let explicitLabelInkRegions = 0;
for (const [relativePath, sourceContent] of sourceSchematicDatasets) {
  let dataset;
  try {
    dataset = JSON.parse(sourceContent.toString('utf8'));
  } catch (error) {
    throw new Error(`Invalid schematic hotspot JSON at frontend/public/brands/${relativePath}: ${error.message}`);
  }

  const hotspots = Array.isArray(dataset.hotspots) ? dataset.hotspots : [];
  const hasLabelInkData = hotspots.some((hotspot) => Array.isArray(hotspot.label_ink_regions));
  if (hasLabelInkData) {
    const partRefs = new Set((Array.isArray(dataset.parts_catalog) ? dataset.parts_catalog : [])
      .map((part) => String(part.part_id || '').trim().toUpperCase()).filter(Boolean));
    const pageNumbers = new Set((Array.isArray(dataset.diagram?.pages) ? dataset.diagram.pages : [])
      .map((page) => Number(page.page)).filter(Number.isInteger));
    const hotspotIds = new Set();

    for (const hotspot of hotspots) {
      const hotspotId = String(hotspot.hotspot_id || '').trim();
      if (!hotspotId || hotspotIds.has(hotspotId)) {
        throw new Error(`Missing or duplicate hotspot ID in ${relativePath}: ${hotspotId || '(empty)'}.`);
      }
      hotspotIds.add(hotspotId);
      const regions = hotspot.label_ink_regions;
      if (!Array.isArray(regions) || regions.length === 0) {
        throw new Error(`Missing label ink geometry for ${relativePath} hotspot ${hotspot.hotspot_id || '(missing id)'}.`);
      }
      if (!partRefs.has(String(hotspot.part_ref || '').trim().toUpperCase())) {
        throw new Error(`Dangling label ink part reference in ${relativePath} hotspot ${hotspot.hotspot_id || '(missing id)'}.`);
      }
      if (!pageNumbers.has(Number(hotspot.page))) {
        throw new Error(`Label ink hotspot page is not declared by ${relativePath}: ${hotspot.page}.`);
      }

      for (const region of regions) {
        if (!Array.isArray(region) || region.length < 3) {
          throw new Error(`Invalid label ink polygon in ${relativePath} hotspot ${hotspot.hotspot_id || '(missing id)'}.`);
        }
        let twiceArea = 0;
        for (let index = 0; index < region.length; index += 1) {
          const point = region[index];
          const next = region[(index + 1) % region.length];
          if (!Array.isArray(point) || point.length < 2
            || !point.slice(0, 2).every((value) => Number.isFinite(value) && value >= 0 && value <= 100)
            || !Array.isArray(next) || next.length < 2
            || !next.slice(0, 2).every((value) => Number.isFinite(value) && value >= 0 && value <= 100)) {
            throw new Error(`Out-of-bounds label ink polygon in ${relativePath} hotspot ${hotspot.hotspot_id || '(missing id)'}.`);
          }
          twiceArea += point[0] * next[1] - next[0] * point[1];
        }
        if (Math.abs(twiceArea) < 0.0001) {
          throw new Error(`Zero-area label ink polygon in ${relativePath} hotspot ${hotspot.hotspot_id || '(missing id)'}.`);
        }
        explicitLabelInkRegions += 1;
      }
    }
  }

  if (dataset.diagram?.id === 'tapetech-07tt' && hotspots.length > 0 && !hasLabelInkData) {
    throw new Error('The TapeTech 07TT source must provide explicit label ink geometry for every hotspot.');
  }
}
function collectFiles(root) {
  const files = new Map();
  const pending = [root];

  while (pending.length > 0) {
    const directory = pending.pop();
    if (!fs.existsSync(directory)) continue;

    for (const entry of fs.readdirSync(directory, { withFileTypes: true })) {
      const absolutePath = path.join(directory, entry.name);
      if (entry.isDirectory()) {
        pending.push(absolutePath);
      } else if (entry.isFile()) {
        const relativePath = path.relative(root, absolutePath).split(path.sep).join('/');
        files.set(relativePath, fs.readFileSync(absolutePath));
      } else {
        throw new Error(`Unsupported entry in build brands/: ${absolutePath}`);
      }
    }
  }

  return files;
}

const emittedSchematicDatasets = collectFiles(sharedBrandsOutputRoot);
if (appEnv === 'production') {
  if (emittedSchematicDatasets.size !== sourceSchematicDatasets.size) {
    throw new Error('Production brands/ must contain exactly the validated schematic JSON source datasets.');
  }
  for (const [relativePath, sourceContent] of sourceSchematicDatasets) {
    const emittedContent = emittedSchematicDatasets.get(relativePath);
    if (!emittedContent || !emittedContent.equals(sourceContent)) {
      throw new Error(`Production schematic dataset is missing or differs from source: brands/${relativePath}`);
    }
  }
} else if (emittedSchematicDatasets.size > 0) {
  throw new Error('Staging output must not publish production-root brands/ schematic data.');
}
if (fs.existsSync(sharedLogosOutputRoot) || fs.existsSync(sharedEmailAssetsOutputRoot)) {
  throw new Error('The storefront artifact must preserve the SiteGround logos/ and assets/email/ authorities.');
}

if (emitted !== expected) {
  throw new Error(
    `${path.relative(repositoryRoot, emittedPath)} does not match its canonical ` +
    `routing source ${path.relative(repositoryRoot, sourcePath)}.`
  );
}

const catalogueRouteRules = appEnv === 'production'
  ? [
    'RewriteRule ^catalogues/?$ wp/index.php?dtb_storefront=1 [QSA,L]',
    'RewriteRule ^catalogues/[^/]+/?$ index.html [QSA,L]',
  ]
  : [
    'RewriteRule ^catalogues/?$ index.html [QSA,L]',
    'RewriteRule ^catalogues/[^/]+/?$ index.html [QSA,L]',
  ];
const existingDirectoryGuardPosition = emitted.indexOf('RewriteCond %{REQUEST_FILENAME} -f [OR]');
if (existingDirectoryGuardPosition < 0 || catalogueRouteRules.some((rule) => {
  const rulePosition = emitted.indexOf(rule);
  return rulePosition < 0 || rulePosition > existingDirectoryGuardPosition;
})) {
  throw new Error('Catalogue index and viewer routes must precede the existing-file/directory short circuit.');
}

if (appEnv === 'production') {
  const catalogueRedirect = /RewriteCond %\{REQUEST_METHOD\} \^\(\?:GET\|HEAD\)\$\r?\n  RewriteRule \^catalogues\$ \/catalogues\/ \[R=301,L,NE\]/;
  const catalogueRedirectPosition = emitted.search(catalogueRedirect);
  const cataloguePosition = emitted.indexOf('RewriteRule ^catalogues/?$ wp/index.php?dtb_storefront=1 [QSA,L]');
  if (catalogueRedirectPosition < 0 || cataloguePosition < catalogueRedirectPosition) {
    throw new Error('The catalogue hub must redirect read requests to its slash canonical before internal routing.');
  }
  const sharedRootRoutingPath = path.join(repositoryRoot, 'drywalltoolbox', '.htaccess');
  const sharedRootRouting = fs.readFileSync(sharedRootRoutingPath, 'utf8');
  if (expected !== sharedRootRouting) {
    throw new Error('frontend/.htaccess must match drywalltoolbox/.htaccess before a production build.');
  }
  const legacyProductRedirect = 'RewriteRule ^product/([^/]+)/?$ /products/$1 [R=301,L]';
  const redirectPosition = emitted.indexOf(legacyProductRedirect);
  const canonicalRoutePosition = emitted.indexOf('RewriteRule ^products/([a-zA-Z0-9_-]+)$ wp/index.php [QSA,L]');
  const slashRedirect = 'RewriteRule ^products/([a-zA-Z0-9_-]+)/$ /products/$1 [R=301,L,NE]';
  const variationAlias = 'RewriteRule ^products/([a-zA-Z0-9_-]+)/variations/([0-9]+)/?$ wp/index.php [QSA,L]';
  if (redirectPosition < 0 || canonicalRoutePosition < 0 || redirectPosition > canonicalRoutePosition) {
    throw new Error('Legacy /product/{slug} URLs must permanently redirect before canonical /products routes.');
  }
  if (emitted.indexOf(slashRedirect) < 0 || emitted.indexOf(slashRedirect) > canonicalRoutePosition) {
    throw new Error('Trailing-slash product URLs must redirect before canonical product routing.');
  }
  if (emitted.indexOf(variationAlias) < 0 || emitted.indexOf(variationAlias) > canonicalRoutePosition) {
    throw new Error('Legacy variation paths must be handled as redirect-only aliases before canonical product routing.');
  }
}

if (appEnv === 'production' && /^\s*RewriteRule\s+\^cart/m.test(emitted)) {
  throw new Error('The emitted .htaccess incorrectly routes the React /cart page to WordPress.');
}
if (!/SetEnvIfNoCase\s+Request_URI\s+"\^\/\(\?:cart\|checkout/.test(emitted)
  || !/^\s*Header\s+always\s+set\s+X-Robots-Tag\s+"noindex, follow"\s+env=DTB_PRIVATE_ROUTE\s*$/m.test(emitted)) {
  throw new Error('The emitted .htaccess must apply noindex only to explicitly private and case-specific routes.');
}

const appSource = fs.readFileSync(appSourcePath, 'utf8');
if (/<Route\s+path=["']\*["']/.test(appSource)) {
  throw new Error('The React router must not contain a wildcard route.');
}
const catalogueViewerSource = fs.readFileSync(path.join(frontendRoot, 'src/pages/CatalogueViewer.jsx'), 'utf8');
if (!/<SEOHead\s+noindex\s+title="Catalogue not found"/.test(catalogueViewerSource) || /<SEOHead\s+noindex\s+title=\{catalogue\.title\}/.test(catalogueViewerSource)) {
  throw new Error('Available manufacturer catalogue routes must be indexable; only missing catalogue routes stay noindex.');
}
const notFoundHtml = fs.readFileSync(notFoundPath, 'utf8');
if (/location\.replace|segmentCount|github pages spa redirect/i.test(notFoundHtml)) {
  throw new Error('The static 404 page must not rewrite unknown routes back to the React shell.');
}
const staticHtml = fs.readFileSync(indexPath, 'utf8');
if (!/<meta\b(?=[^>]*name="description")(?=[^>]*data-dtb-seo="description")(?=[^>]*content="Shop professional drywall tools and replacement parts\.)[^>]*>/.test(staticHtml)) {
  throw new Error('The static homepage must provide its description before React loads.');
}
if (!/<div id="root"[^>]*>\s*<\/div>/.test(staticHtml)) {
  throw new Error('The React mount point must not contain a static fallback page before React loads.');
}
if (staticHtml.includes('dtb-global-preloader') || staticHtml.includes('data-dtb-booting')) {
  throw new Error('The document must not ship the retired global loading overlay.');
}
const routeContentMarker = '<dtb-route-content data-dtb-route-content style="display:block">';
if (
  !staticHtml.includes('data-dtb-seo="title"') ||
  staticHtml.split(routeContentMarker).length !== 2 ||
  staticHtml.split('</dtb-route-content>').length !== 2 ||
  !/<dtb-route-content data-dtb-route-content style="display:block">\s*<main class="dtb-home-static-fallback dtb-route-static-content">/.test(staticHtml) ||
  !staticHtml.includes('<h1>Professional Drywall Tools, Parts and Repair</h1>') ||
  !staticHtml.includes('<a href="/parts">Browse replacement parts and schematics</a>') ||
  !staticHtml.includes('<a href="/repairs">Explore drywall tool repair</a>') ||
  !/html:not\(\[data-dtb-app-mounted="?true"?\]\)\s*dtb-route-content\[data-dtb-route-content\]\s*\{\s*display:\s*block!important;?\s*\}/i.test(staticHtml) ||
  !/dtb-route-content\[data-dtb-route-content\]\s*\{\s*display:\s*none!important;?\s*\}/i.test(staticHtml)
) {
  throw new Error('The shell must expose a semantic homepage fallback until React mounts, then hide it.');
}
const storefrontRoutes = JSON.parse(fs.readFileSync(storefrontRoutesPath, 'utf8'));
if (storefrontRoutes.version !== 1 || !storefrontRoutes.routes || typeof storefrontRoutes.routes !== 'object') {
  throw new Error('The public storefront route manifest has an unsupported shape.');
}
if (Object.keys(storefrontRoutes.routes).length !== 18) {
  throw new Error('The public storefront route manifest is missing registered server-rendered routes.');
}
for (const routePath of [
  '/', '/products', '/products/brands', '/parts', '/catalogues', '/repairs', '/repairs/start',
  '/repairs/packages', '/help', '/resource-center', '/calculators', '/shipping-policy', '/returns',
  '/return-policy', '/policies', '/terms-of-service', '/privacy-policy', '/contact',
]) {
  const route = storefrontRoutes.routes[routePath];
  if (!route || !route.title || !route.description || !route.heading || !route.intro) {
    throw new Error(`Server-rendered route content is missing required fields: ${routePath}`);
  }
  if (route.description.length > 160 || route.title.length > 100 || route.heading.length > 200 || route.intro.length > 1000) {
    throw new Error(`Server-rendered route content exceeds its bounded field lengths: ${routePath}`);
  }
  if (!Array.isArray(route.sections) || route.sections.length > 12 || !Array.isArray(route.links) || route.links.length > 24) {
    throw new Error(`Server-rendered route content exceeds its bounded section/link counts: ${routePath}`);
  }
  for (const link of route.links) {
    const safeInternal = typeof link?.href === 'string' && /^\/(?!\/)[a-zA-Z0-9/_-]*(?:\?[a-zA-Z0-9=_&-]+)?$/.test(link.href) && !link.href.includes('..');
    const safeManufacturer = typeof link?.href === 'string' && /^https:\/\/tapetech\.com\/(?:wp-content\/uploads\/2022\/06\/07TT_SCH\.pdf)$/.test(link.href);
    if (!link || typeof link.label !== 'string' || (!safeInternal && !safeManufacturer)) {
      throw new Error(`Server-rendered route contains an unsafe internal link: ${routePath}`);
    }
  }
}
const homepageLinks = new Set(storefrontRoutes.routes['/'].links.map((link) => link.href));
for (const routePath of ['/products', '/parts', '/repairs/packages', '/repairs/start']) {
  if (!homepageLinks.has(routePath)) {
    throw new Error(`The server-rendered homepage is missing an ordinary link to ${routePath}.`);
  }
}
const llmsText = fs.readFileSync(llmsPath, 'utf8');
if (!llmsText.startsWith('# Drywall Toolbox') || !llmsText.includes('https://drywalltoolbox.com/sitemap.xml')) {
  throw new Error('The production artifact must include the public llms.txt discovery file.');
}
for (const retiredPath of ['/all-products', '/product-category/', '/product/', '/products/:slug/variations/', '/faq', '/orders', '/rewards', '/account-settings', '/addresses', '/notifications']) {
  if (appSource.includes(retiredPath)) {
    throw new Error(`The React router still references retired route ${retiredPath}.`);
  }
}

const devServerSource = fs.readFileSync(devServerSourcePath, 'utf8');
if (/historyApiFallback\s*:\s*true/.test(devServerSource)) {
  throw new Error('The development server must not enable catch-all history fallback.');
}

if (appEnv === 'production' && !/^\s*RewriteRule\s+\^checkout\/\?\$\s+wp\/index\.php\?pagename=checkout\s+\[QSA,L\]$/m.test(emitted)) {
  throw new Error('The emitted .htaccess does not route native /checkout/ to WordPress.');
}

if (appEnv === 'production') {
  if (!emitted.includes('Header always set Strict-Transport-Security "max-age=31536000"')) {
    throw new Error('Production routing must emit the configured HSTS response header.');
  }
  const homepageServerRule = 'RewriteRule ^$ wp/index.php?dtb_storefront=1 [QSA,L]';
  const homepageFallbackRule = 'RewriteRule ^$ index.html [L]';
  if (!emitted.includes(homepageServerRule) || !emitted.includes(homepageFallbackRule)) {
    throw new Error('Production / must render through the WordPress SEO route and retain the non-GET shell fallback.');
  }
  const unknownAssetGuard = 'RewriteRule ^ - [R=404,L]';
  if (/^\s*RewriteRule \^ (?:index\.html|wp\/index\.php) \[QSA,L\]$/m.test(emitted)) {
    throw new Error('Production routing must not contain a catch-all route to the React shell or WordPress.');
  }
  if (emitted.indexOf(unknownAssetGuard) < 0) {
    throw new Error('Missing static assets must return 404 before explicit storefront routes.');
  }
  const existingFileDirectoryShortcut = 'RewriteCond %{REQUEST_FILENAME} -f [OR]';
  if (emitted.indexOf(existingFileDirectoryShortcut) < 0 || emitted.indexOf(homepageServerRule) > emitted.indexOf(existingFileDirectoryShortcut)) {
    throw new Error('The homepage SEO route must run before the existing-directory/static-asset guard.');
  }
  for (const routeRule of [
    'RewriteRule ^products/?$ wp/index.php?dtb_storefront=1 [QSA,L]',
    'RewriteRule ^products/brands/?$ wp/index.php?dtb_storefront=1 [QSA,L]',
    'RewriteRule ^resource-center(?:/[a-z0-9-]+)?/?$ wp/index.php?dtb_storefront=1 [QSA,L]',
    'RewriteRule ^help/guides(?:/[a-z0-9-]+)?/?$ wp/index.php?dtb_storefront=1 [QSA,L]',
    'RewriteRule ^(parts|schematics|help|calculators|shipping-policy|returns|return-policy|policies|terms-of-service|privacy-policy|contact|catalogues|repairs|repairs/start|repairs/packages)/?$ wp/index.php?dtb_storefront=1 [QSA,L]',
    'RewriteRule ^catalogues/[^/]+/?$ index.html [QSA,L]',
    'RewriteRule ^products/brands/([^/]+)/?$ wp/index.php?dtb_storefront=1 [QSA,L]',
    'RewriteRule ^products/brands/([a-z0-9_-]+)/([a-z0-9_-]+)/?$ wp/index.php?dtb_storefront=1 [QSA,L]',
    'RewriteRule ^parts/([a-z0-9-]+-parts)(?:/(?:categories/)?[a-z0-9-]+){0,3}(?:/variant/[a-z0-9-]+)?/?$ wp/index.php?dtb_storefront=1 [QSA,L]',
    'RewriteRule ^products/brands/([a-z0-9_-]+)/categories/([a-z0-9_-]+)/?$ wp/index.php?dtb_storefront=1 [QSA,L]',
    'RewriteRule ^category/([^/]+)/?$ wp/index.php?dtb_storefront=1 [QSA,L]',
    'RewriteRule ^products/([a-zA-Z0-9_-]+)/variations/([0-9]+)/?$ wp/index.php [QSA,L]',
    'RewriteRule ^products/([a-zA-Z0-9_-]+)/$ /products/$1 [R=301,L,NE]',
    'RewriteRule ^products/([a-zA-Z0-9_-]+)$ wp/index.php [QSA,L]',
  ]) {
    if (!emitted.includes(routeRule)) {
      throw new Error(`Production explicit storefront route is missing: ${routeRule}`);
    }
  }
  if (/^\s*RewriteRule \^wc-stripe\/v1/m.test(emitted)) {
    throw new Error('The retired wc-stripe/v1 namespace must not have a storefront rewrite.');
  }
  if (fs.existsSync(path.join(outputRoot, 'storefront.html'))) {
    throw new Error('Production output must use one root storefront shell, not a duplicate storefront.html.');
  }
}

const providerReturnCondition = 'RewriteCond %{QUERY_STRING} (^|&)payment_intent=pi_[^&]+(&|$) [NC]';
const providerReturnTarget = appEnv === 'staging'
  ? 'RewriteRule ^$ /wp/index.php [QSA,L]'
  : 'RewriteRule ^$ wp/index.php [QSA,L]';
const homepageRouteRule = appEnv === 'production'
  ? 'RewriteRule ^$ wp/index.php?dtb_storefront=1 [QSA,L]'
  : 'RewriteRule ^$ index.html [L]';
const homepageRule = 'RewriteRule ^$ index.html [L]';
const providerReturnPosition = emitted.indexOf(providerReturnCondition);
const providerReturnTargetPosition = emitted.indexOf(providerReturnTarget, providerReturnPosition);
const homepageRoutePosition = emitted.indexOf(homepageRouteRule);
const homepagePosition = emitted.indexOf(homepageRule);

if (
  providerReturnPosition < 0 ||
  providerReturnTargetPosition < providerReturnPosition ||
  homepageRoutePosition < 0 ||
  providerReturnTargetPosition > homepageRoutePosition ||
  homepagePosition < 0 ||
  homepageRoutePosition > homepagePosition
) {
  throw new Error('WooPayments intent returns must reach WordPress before the public homepage renderer and its static fallback.');
}

const orderReceivedCondition = 'RewriteCond %{QUERY_STRING} (^|&)order-received=[0-9]+(&|$) [NC]';
const orderReceivedPosition = emitted.indexOf(orderReceivedCondition);
const orderReceivedTargetPosition = emitted.indexOf(providerReturnTarget, orderReceivedPosition);

if (
  orderReceivedPosition < 0 ||
  orderReceivedTargetPosition < orderReceivedPosition ||
  orderReceivedTargetPosition > homepagePosition
) {
  throw new Error('Plain-permalink WooCommerce order-received returns must reach WordPress before the SPA homepage rule.');
}

if (appEnv === 'staging') {
  if (/^\s*RewriteRule\s+\^\s+(?:index\.html|\/wp\/index\.php)\s+\[QSA,L\]$/m.test(emitted)) {
    throw new Error('The staging .htaccess must not contain a storefront catch-all.');
  }
  for (const routeRule of [
    'RewriteRule ^products/?$ index.html [QSA,L]',
    'RewriteRule ^products/$ /staging/products [R=301,L,NE]',
    'RewriteRule ^products/brands(/[^/]+(/categories/[^/]+)?)?/?$ index.html [QSA,L]',
    'RewriteRule ^(category/[^/]+|repairs(/(start|packages|track|status/[^/]+))?|returns/status/[^/]+|checkout/(complete|payment-failed|payment-cancelled)|order/[0-9]+|order-tracking/[^/]+|support/status/[^/]+|dashboard/repairs/[^/]+|error/[^/]+)/?$ index.html [QSA,L]',
    'RewriteRule ^products/([a-zA-Z0-9_-]+)/variations/([0-9]+)/?$ /wp/index.php [QSA,L]',
    'RewriteRule ^products/([a-zA-Z0-9_-]+)/$ /staging/products/$1 [R=301,L,NE]',
    'RewriteRule ^products/([a-zA-Z0-9_-]+)$ /wp/index.php [QSA,L]',
  ]) {
    if (!emitted.includes(routeRule)) {
      throw new Error(`Staging explicit storefront route is missing: ${routeRule}`);
    }
  }
  if (!/^\s*Header\s+always\s+set\s+X-Robots-Tag\s+"noindex, nofollow"\s*$/m.test(emitted)) {
    throw new Error('The staging .htaccess must enforce X-Robots-Tag: noindex, nofollow.');
  }
  if (!emitted.includes('RewriteRule ^wp-json/(.*)$ /wp/index.php?rest_route=/$1 [QSA,L]')) {
    throw new Error('Staging REST aliases must route to the shared root WordPress runtime.');
  }
  if (!emitted.includes('RewriteRule ^checkout/?$ /checkout/ [R=302,L,NE]')) {
    throw new Error('Staging checkout must redirect to the canonical native WooCommerce checkout URL.');
  }
  // Order-pay query compatibility may still use this WordPress target under
  // separate conditions. Only the first ordinary checkout rule is canonical.
  const stagingCheckoutRules = emitted.match(/^\s*RewriteRule \^checkout\/\?\$ .*$/gm) || [];
  if (!stagingCheckoutRules[0]?.includes('/checkout/ [R=302,L,NE]')) {
    throw new Error('Staging ordinary checkout must hand off to canonical /checkout/.');
  }
  const checkoutUrlSource = fs.readFileSync(path.join(frontendRoot, 'src/utils/checkoutUrl.js'), 'utf8');
  if (!/return buildCheckoutUrl\('\/checkout\/'\)/.test(checkoutUrlSource) || checkoutUrlSource.includes('getStorefrontMount')) {
    throw new Error('Staging checkout CTA must hand off to root /checkout/, independent of PUBLIC_URL.');
  }
  if (!emitted.includes('RewriteRule ^checkout/order-pay/([0-9]+)/?$ /wp/index.php?pagename=checkout&order-pay=$1 [QSA,L]')) {
    throw new Error('Staging order-pay routes must stay on the staging mount and execute through shared WordPress.');
  }
  if (!emitted.includes('RewriteRule ^checkout/order-received/([0-9]+)/?$ /wp/index.php?pagename=checkout&order-received=$1 [QSA,L]')) {
    throw new Error('Staging order-received routes must stay on the staging mount and execute through shared WordPress.');
  }
  if (/RewriteRule[^\r\n]+\s+wp\/index\.php(?:\?|\s|$)/.test(emitted)) {
    throw new Error('Staging routes must use the shared root WordPress runtime, not a local staging wp/index.php.');
  }
} else {
  const sitemapIndexRule = 'RewriteRule ^sitemap\\.xml$ wp/index.php?dtb_sitemap=index [QSA,L]';
  const sitemapChildRule = 'RewriteRule ^sitemaps/([a-z0-9-]+)-([1-9][0-9]*)\\.xml$ wp/index.php?dtb_sitemap=$1&dtb_sitemap_page=$2 [QSA,L]';
  const xmlGuardMarker = 'RewriteCond %{REQUEST_URI} \\.(?:php|css|js|mjs|map|json|webmanifest';
  const sitemapIndexPosition = emitted.indexOf(sitemapIndexRule);
  const sitemapChildPosition = emitted.indexOf(sitemapChildRule);
  const xmlGuardPosition = emitted.indexOf(xmlGuardMarker);

  if (sitemapIndexPosition < 0 || sitemapChildPosition < 0) {
    throw new Error('The emitted .htaccess must route DTB sitemap index and child XML requests to WordPress.');
  }
  if (xmlGuardPosition < 0 || sitemapIndexPosition > xmlGuardPosition || sitemapChildPosition > xmlGuardPosition) {
    throw new Error('DTB sitemap rewrites must run before the generic missing-static-asset XML 404 guard.');
  }
}

const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
for (const logicalName of ['main.js', 'main.css', 'runtime.js']) {
  const assetPath = manifest.files?.[logicalName];
  if (!assetPath || !/\.[a-f0-9]{8}\.(?:js|css)$/i.test(assetPath)) {
    throw new Error(`${logicalName} must resolve to a content-hashed production asset.`);
  }
  if (appEnv === 'staging' && !assetPath.startsWith('/staging/')) {
    throw new Error(`${logicalName} must be emitted below /staging/.`);
  }
}

// Every registered source and width candidate must be bundled with a content
// hash, and the homepage's parser-discovered preload sets must match the
// candidates used by its first <picture> slide.
const responsiveHeroManifest = JSON.parse(fs.readFileSync(
  path.join(frontendRoot, 'src/assets/media/responsiveHeroPreload.json'),
  'utf8',
));
const emittedResponsiveSets = new Map();
const emittedFiles = Object.values(manifest.files || {});
function outputAssetPath(sourceFilename) {
  const stem = path.parse(path.basename(sourceFilename)).name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const expectedAsset = new RegExp(`(?:^|/)assets/images/${stem}\\.[a-f0-9]{8}\\.webp$`, 'i');
  return emittedFiles.find((candidate) => expectedAsset.test(candidate)) || '';
}

for (const [setId, imageSet] of Object.entries(responsiveHeroManifest.sets || {})) {
  const candidateFiles = [
    ...imageSet.candidates.map(({ filename }) => `generated/heroes/${filename}`),
    imageSet.sourceFilename,
  ];
  const emittedCandidates = [];
  for (let index = 0; index < candidateFiles.length; index += 1) {
    const sourceFilename = candidateFiles[index];
    const width = index < imageSet.candidates.length
      ? imageSet.candidates[index].width
      : imageSet.sourceWidth;
    const assetPath = outputAssetPath(sourceFilename);
    if (!assetPath) {
      throw new Error(`The asset manifest is missing responsive hero candidate ${setId}:${width}w.`);
    }
    if (appEnv === 'staging' && !assetPath.startsWith('/staging/')) {
      throw new Error(`The staging responsive hero candidate ${setId}:${width}w is not below /staging/.`);
    }
    emittedCandidates.push({ assetPath, width });
  }
  emittedResponsiveSets.set(setId, emittedCandidates);
}

const html = fs.readFileSync(indexPath, 'utf8');
const preloadTags = Array.from(html.matchAll(/<link\b[^>]*rel="preload"[^>]*>/gi), ([tag]) => tag);
const homeGroup = responsiveHeroManifest.groups[responsiveHeroManifest.group];
const homePreloads = [
  { setId: homeGroup.mobile, media: responsiveHeroManifest.mobileMediaQuery },
  { setId: homeGroup.desktop, media: responsiveHeroManifest.desktopMediaQuery },
];
for (const { setId, media } of homePreloads) {
  const preload = preloadTags.find((tag) => tag.includes(`media="${media}"`));
  if (!preload || !preload.includes('imagesrcset=') || !preload.includes('imagesizes="100vw"')) {
    throw new Error(`The homepage is missing the responsive image preload for ${setId}.`);
  }
  for (const { assetPath, width } of emittedResponsiveSets.get(setId) || []) {
    if (!preload.includes(`${assetPath} ${width}w`)) {
      throw new Error(`The homepage preload for ${setId} is missing its ${width}w candidate.`);
    }
  }
}

const lazyAssets = Object.values(manifest.files || {}).filter((assetPath) => /\.chunk\.(?:js|css)$/i.test(assetPath));
if (lazyAssets.length === 0 || lazyAssets.some((assetPath) => !/\.[a-f0-9]{8}\.chunk\.(?:js|css)$/i.test(assetPath))) {
  throw new Error('Every lazy JavaScript/CSS chunk must use a content-hashed production URL.');
}

if (appEnv === 'staging') {
  const javascriptAssets = Object.values(manifest.files || {})
    .filter((assetPath) => /\.js$/i.test(assetPath))
    .map((assetPath) => path.join(outputRoot, assetPath.replace(/^\/staging\//, '')));
  const compiledJavascript = javascriptAssets
    .filter((assetPath) => fs.existsSync(assetPath))
    .map((assetPath) => fs.readFileSync(assetPath, 'utf8'))
    .join('\n');

  if (!compiledJavascript.includes('REACT_APP_API_BASE_URL:"https://drywalltoolbox.com"')) {
    throw new Error('The staging bundle must target the shared root WordPress API origin.');
  }
  if (compiledJavascript.includes('https://drywalltoolbox.com/staging/wp-json')) {
    throw new Error('The staging bundle contains the obsolete staging-prefixed REST authority.');
  }
  if (compiledJavascript.includes('https://drywalltoolbox.com/staging/wp/wp-content')) {
    throw new Error('The staging bundle contains the obsolete staging WordPress media path.');
  }
}

process.stdout.write(
  `Routing contract verified: ${path.relative(repositoryRoot, emittedPath)} ` +
  `matches ${path.relative(repositoryRoot, sourcePath)}; ` +
  `${sourceSchematicDatasets.size} source schematic hotspot datasets are valid; ` +
  `${explicitLabelInkRegions} explicit label ink regions are valid; ` +
  'production brands/ contains only those datasets (staging excludes it).\n'
);
