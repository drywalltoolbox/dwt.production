import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import contract from '../scripts/routing-indexing-contract.cjs';
const read = path => readFileSync(new URL(path, import.meta.url), 'utf8');
const root = read('../../drywalltoolbox/.htaccess');
const staging = read('../../drywalltoolbox/staging/.htaccess');
const manifest = JSON.parse(read('../public/storefront-public-routes.json'));
const { assertRobotsHeaderPolicy, assertProductionManifestRouting } = contract;

test('existing production and staging rules meet separate indexing policies', () => {
  assert.doesNotThrow(() => assertRobotsHeaderPolicy(root, 'production'));
  assert.doesNotThrow(() => assertRobotsHeaderPolicy(staging, 'staging'));
  assert.throws(() => assertRobotsHeaderPolicy(root, 'staging'));
  assert.throws(() => assertRobotsHeaderPolicy(staging, 'production'));
  assert.throws(() => assertRobotsHeaderPolicy(staging + '\nHeader always set X-Robots-Tag "index, follow"', 'staging'));
  assert.throws(() => assertRobotsHeaderPolicy(root.replace(/(SetEnvIfNoCase Request_URI[^\n]*?)cart\|checkout/, '$1cart|products|checkout'), 'production'));
  assert.throws(() => assertRobotsHeaderPolicy(root.replace(/(SetEnvIfNoCase Request_URI[^\n]*?)cart\|checkout/, '$1checkout'), 'production'));
});

test('manifest routing allows only precise dedicated routes and legacy schematics redirect', () => {
  const publicRule = 'RewriteRule ^(parts|schematics|help|calculators|shipping-policy|returns|return-policy|policies|terms-of-service|privacy-policy|contact|catalogues|repairs|repairs/start|repairs/packages)/?$';
  assert.doesNotThrow(() => assertProductionManifestRouting(root, manifest));
  assert.throws(() => assertProductionManifestRouting(root.replace('^resource-center(?:/[a-z0-9-]+)?/?$', '^resource-center/?$'), manifest));
  assert.throws(() => assertProductionManifestRouting(root.replace(publicRule, publicRule.replace('parts|schematics|help', 'parts|help')), manifest));
  assert.throws(() => assertProductionManifestRouting(root.replace(publicRule, publicRule.replace('parts|schematics|help', 'parts|schematics|help|unexpected')), manifest));
  assert.throws(() => assertProductionManifestRouting(root, { ...manifest, routes: { ...manifest.routes, '/schematics': {} } }));
});
