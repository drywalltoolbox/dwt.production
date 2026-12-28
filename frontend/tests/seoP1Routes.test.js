import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { productBrandRouteSlug, brandToSlug, buildCatalogUrl, parseCatalogQuery } from '../src/utils/catalogUrlState.js';

test('product brand destinations preserve catalog identity', () => {
  assert.equal(productBrandRouteSlug('Columbia Tools'), 'columbia-tools');
  assert.equal(productBrandRouteSlug('columbia-taping-tools'), 'columbia-tools');
  assert.equal(productBrandRouteSlug('Platinum Drywall Tools'), 'platinum-drywall-tools');
  assert.equal(productBrandRouteSlug('platinum'), 'platinum-drywall-tools');
  assert.equal(productBrandRouteSlug('TapeTech'), 'tapetech');
  assert.equal(brandToSlug('Columbia Tools'), 'columbia-taping-tools');
  assert.equal(brandToSlug('Platinum Drywall Tools'), 'platinum');
});

test('All Products brand query is accepted by the catalog', () => {
  const query = parseCatalogQuery(new URLSearchParams('brand=columbia-tools'));
  assert.deepEqual(query.brands, ['Columbia Tools']);
});

test('production catalogue redirect precedes internal routing and directory handling', () => {
  const root = readFileSync(new URL('../../drywalltoolbox/.htaccess', import.meta.url), 'utf8');
  const frontend = readFileSync(new URL('../.htaccess', import.meta.url), 'utf8');
  assert.equal(root, frontend);
  assert.match(root, /RewriteCond %\{REQUEST_METHOD\} \^\(\?:GET\|HEAD\)\$\r?\n  RewriteRule \^catalogues\/\$ \/catalogues \[R=301,L,NE\]/);
  assert.ok(root.indexOf('RewriteRule ^catalogues/$') < root.indexOf('RewriteRule ^catalogues/?$'));
  assert.ok(root.indexOf('RewriteRule ^catalogues/?$') < root.indexOf('RewriteCond %{REQUEST_FILENAME} -f [OR]'));
  assert.match(root, /<If "%\{REQUEST_URI\} =~ m#\^\/catalogues\(\?:\/\[a-z0-9_-\]\+\)\?\$#">\r?\n\s+DirectorySlash Off/);
  assert.match(root, /Options -Indexes/);
});


test('product pagination links retain the brand and page state', () => {
  const query = parseCatalogQuery(new URLSearchParams('brand=platinum-drywall-tools'));
  const next = buildCatalogUrl({ ...query, page: 2 }, { basePath: '/products' });
  assert.equal(next, '/products?brand=platinum&page=2');
  assert.equal(parseCatalogQuery(new URL(next, 'https://example.test').searchParams).brands[0], 'Platinum Drywall Tools');
  assert.equal(buildCatalogUrl({ ...query, page: 2 }, { brandSlug: 'platinum-drywall-tools' }),
    '/products/brands/platinum-drywall-tools?page=2');
});
