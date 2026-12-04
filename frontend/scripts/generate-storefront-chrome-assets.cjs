'use strict';

const fs = require('node:fs/promises');
const path = require('node:path');
const sharp = require('sharp');

const frontendRoot = path.resolve(__dirname, '..');
const sourceRoot = path.join(frontendRoot, 'src', 'assets', 'brand');
const outputRoot = path.join(frontendRoot, 'src', 'generated', 'storefront-chrome');

const assets = [
  { name: 'dtb-header-background-mobile', width: 1200, height: 540 },
  { name: 'dtb-footer-background-mobile', width: 780, height: 1170 },
  { name: 'dtb-header-background-desktop', width: 1920, height: 384 },
  { name: 'dtb-footer-background-desktop', width: 1920, height: 640 },
];

async function main() {
  await fs.mkdir(outputRoot, { recursive: true });
  const summaries = [];

  for (const asset of assets) {
    const sourcePath = path.join(sourceRoot, `${asset.name}.jpg`);
    const outputPath = path.join(outputRoot, `${asset.name}.webp`);
    const source = await sharp(sourcePath, { failOn: 'warning', limitInputPixels: 20_000_000 }).metadata();

    if (source.format !== 'jpeg' || source.width !== asset.width || source.height !== asset.height) {
      throw new Error(`Unexpected source dimensions or format for ${sourcePath}.`);
    }

    await sharp(sourcePath)
      .webp({ quality: 82, effort: 6, smartSubsample: true })
      .toFile(outputPath);

    const [output, stat] = await Promise.all([
      sharp(outputPath).metadata(),
      fs.stat(outputPath),
    ]);
    if (output.format !== 'webp' || output.width !== asset.width || output.height !== asset.height) {
      throw new Error(`Generated storefront chrome asset has unexpected metadata: ${outputPath}.`);
    }
    summaries.push(`${asset.name}: ${(stat.size / 1024).toFixed(1)} KiB`);
  }

  console.log(`Generated optimized storefront chrome assets (${summaries.join(', ')}).`);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
