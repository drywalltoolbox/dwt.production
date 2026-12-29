import test from 'node:test';
import assert from 'node:assert/strict';
import { buildSchematicSeoDescription, buildSchematicSeoTitle } from '../src/utils/schematicSeoTitle.js';

test('builds concise TapeTech schematic title and description from a branded tool name', () => {
  assert.equal(
    buildSchematicSeoTitle('TapeTech', 'TapeTech Taper Body Parts'),
    'TapeTech Taper Body Parts Diagram',
  );
  assert.equal(
    buildSchematicSeoDescription('TapeTech', 'TapeTech Taper Body'),
    'View the TapeTech Taper Body parts diagram, identify numbered callouts, and open linked replacement parts.',
  );
});

test('description removes repeated exact maker prefixes without changing the tool name', () => {
  assert.equal(
    buildSchematicSeoDescription('TapeTech', 'TapeTech TapeTech Taper Body'),
    'View the TapeTech Taper Body parts diagram, identify numbered callouts, and open linked replacement parts.',
  );
});

test('description keeps an unbranded tool name and omits an unavailable maker', () => {
  assert.equal(
    buildSchematicSeoDescription('', 'Taper Body'),
    'View the Taper Body parts diagram, identify numbered callouts, and open linked replacement parts.',
  );
});
