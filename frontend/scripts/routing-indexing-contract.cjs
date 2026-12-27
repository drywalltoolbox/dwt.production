'use strict';

const assert = require('node:assert/strict');

function assertRobotsHeaderPolicy(rules, environment) {
  const headers = rules.split(/\r?\n/).map(line => line.trim())
    .filter(line => /^Header\s+(?:always\s+)?(?:set|unset|append|merge|add|edit|edit\*|setifempty)\s+X-Robots-Tag\b/i.test(line));

  if (environment === 'staging') {
    assert.deepEqual(headers, ['Header always set X-Robots-Tag "noindex, nofollow"'], 'Staging must enforce one sitewide noindex, nofollow header without a conflicting robots header.');
    return;
  }

  assert.equal(environment, 'production');
  assert.deepEqual(headers, ['Header always set X-Robots-Tag "noindex, follow" env=DTB_PRIVATE_ROUTE'], 'Production must only set noindex for the private-route environment marker.');
  const markers = [...rules.matchAll(/^\s*SetEnvIfNoCase\s+Request_URI\s+"([^"]+)"\s+DTB_PRIVATE_ROUTE=1\s*$/gm)];
  assert.equal(markers.length, 1, 'Production must have exactly one private-route matcher.');
  const matcher = new RegExp(markers[0][1], 'i');
  for (const path of ['/cart', '/checkout/order-received/1', '/dashboard/orders', '/settings/woocommerce', '/login', '/register', '/forgot-password', '/reset-password', '/order/1', '/order-tracking/abc', '/order-pay/1', '/returns', '/repairs/start', '/repairs/track', '/repairs/status/abc', '/support/status/abc', '/preview/technical-specifications', '/error/404']) {
    assert.ok(matcher.test(path), 'Private path must receive noindex: ' + path);
  }
  for (const path of ['/', '/products', '/products/example', '/category/automatic-tapers', '/products/brands/tapetech', '/parts', '/parts/schematics/tapetech/42tt', '/schematics', '/repairs', '/repairs/packages', '/resource-center', '/resource-center/how-to-tape-drywall-joints', '/help', '/catalogues', '/calculators', '/contact', '/shipping-policy', '/return-policy', '/policies', '/terms-of-service', '/privacy-policy']) {
    assert.ok(!matcher.test(path), 'Public or redirect-only path must not receive private noindex: ' + path);
  }
}

function assertProductionManifestRouting(rules, manifest) {
  assert.equal(manifest.version, 1, 'Unsupported public route manifest.');
  const groupMatches = [...rules.matchAll(/^\s*RewriteRule \^\(([^)]+)\)\/\?\$ wp\/index\.php\?dtb_storefront=1 \[QSA,L\]\s*$/gm)];
  assert.equal(groupMatches.length, 1, 'Expected one explicit grouped WordPress route rule.');
  const dedicated = ['/', '/products', '/products/brands', '/resource-center'];
  for (const route of dedicated) assert.ok(Object.hasOwn(manifest.routes, route), 'Missing dedicated route from manifest: ' + route);

  // Legacy /schematics is deliberately not in the canonical manifest. The
  // WordPress renderer redirects it to /parts and detail URLs to /parts/schematics.
  assert.ok(!Object.hasOwn(manifest.routes, '/schematics'), 'The legacy schematics redirect must not enter the canonical manifest.');
  const expected = Object.keys(manifest.routes).filter(route => !dedicated.includes(route)).map(route => route.slice(1));
  expected.push('schematics');
  assert.deepEqual(groupMatches[0][1].split('|').sort(), expected.sort(), 'Grouped public/compatibility rewrites must match the canonical manifest plus the explicitly allowed legacy schematics alias.');

  // Require the precise dedicated routes instead of adding their names to the
  // grouped set; a catch-all or a missing dynamic route is not equivalent.
  for (const rule of [
    'RewriteRule ^$ wp/index.php?dtb_storefront=1 [QSA,L]',
    'RewriteRule ^products/?$ wp/index.php?dtb_storefront=1 [QSA,L]',
    'RewriteRule ^products/brands/?$ wp/index.php?dtb_storefront=1 [QSA,L]',
    'RewriteRule ^resource-center(?:/[a-z0-9-]+)?/?$ wp/index.php?dtb_storefront=1 [QSA,L]',
    'RewriteRule ^schematics/([a-z0-9_-]+)/([a-z0-9_-]+)(/[a-z0-9-]+)?$ wp/index.php?dtb_storefront=1 [QSA,L]',
    'RewriteRule ^parts/schematics/([a-z0-9_-]+)/([a-z0-9_-]+)(/[a-z0-9-]+)?$ wp/index.php?dtb_storefront=1 [QSA,L]',
  ]) {
    assert.ok(rules.split(/\r?\n/).some(line => line.trim() === rule), 'Missing explicit route: ' + rule);
  }
}

module.exports = { assertRobotsHeaderPolicy, assertProductionManifestRouting };
