import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const config = readFileSync(new URL('../.htaccess', import.meta.url), 'utf8');

// Exercise the actual scoped redirect patterns, including their read-method
// guard, without treating this as a substitute for an Apache runtime check.
const readRedirects = [...config.matchAll(
  /RewriteCond %\{REQUEST_METHOD\} \^\(\?:GET\|HEAD\)\$\r?\n\s*RewriteRule (\S+) (\S+) \[R=301,L,NE\]/g,
)].map(([, pattern, target]) => ({ pattern: new RegExp(pattern), target }));

function redirect(path) {
  for (const rule of readRedirects) {
    const match = path.match(rule.pattern);
    if (match) return rule.target.replace(/\$(\d+)/g, (_, index) => match[Number(index)] ?? '');
  }
  return null;
}

test('public route families have a single slash redirect target', () => {
  for (const [path, target] of [
    ['parts/', '/parts'],
    ['products/brands/', '/products/brands'],
    ['products/brands/tapetech/automatic-tapers/', '/products/brands/tapetech/automatic-tapers'],
    ['category/automatic-tapers/', '/category/automatic-tapers'],
    ['parts/tapetech-parts/corner-tools/42tt-parts/', '/parts/tapetech-parts/corner-tools/42tt-parts'],
    ['catalogues/', '/catalogues'],
    ['catalogues/columbia/', '/catalogues/columbia'],
    ['resource-center/', '/resource-center'],
    ['resource-center/how-to-tape-drywall-joints/', '/resource-center/how-to-tape-drywall-joints'],
  ]) assert.equal(redirect(path), target, path);
});

test('scoped public redirects exclude canonical paths, assets and protected endpoints', () => {
  for (const path of [
    'parts', 'catalogues', 'catalogues/columbia', 'catalogues/columbia/page-01.jpg',
    'resource-center/how-to-tape-drywall-joints', 'robots.txt', 'wp-json/',
    'checkout/', 'checkout/order-pay/123/', 'wc-api/', 'wp-admin/',
  ]) assert.equal(redirect(path), null, path);
});
