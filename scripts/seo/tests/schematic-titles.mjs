import { readFileSync } from 'node:fs';
import { buildSchematicSeoTitle } from '../../../frontend/src/utils/schematicSeoTitle.js';

const cases = JSON.parse(readFileSync(new URL('./schematic-titles.json', import.meta.url), 'utf8'));
for (const [brand, tool, variant, expected] of cases) {
  const actual = buildSchematicSeoTitle(brand, tool, variant);
  if (actual !== expected) throw new Error(`Schematic title mismatch: ${actual} != ${expected}`);
}
process.stdout.write(`${cases.length} JavaScript schematic title cases passed.\n`);
