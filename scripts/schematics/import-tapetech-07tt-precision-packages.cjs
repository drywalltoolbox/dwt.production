'use strict';

const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..', '..');
const packageRoot = path.join(
  root,
  'docs/work/tapetech-great-lakes-schematic-audit-2026-12-10/enhanced-tapetech-library/07TT/generated-packages/2026-12-14-precision-hotspot-packages',
);
const legacyPath = path.join(root, 'frontend/public/brands/TapeTech/Schematics/07TT/schematic_data.json');
const legacyArchivePath = path.join(packageRoot, 'legacy-schematic-data-before-precision-import.json');
const diagramRoot = path.join(root, 'products/launch/media/schematics/diagrams');
const manifestPath = path.join(diagramRoot, 'schematic_source_manifest.csv');

const sourcePackages = [
  { page: 1, prefix: 'body', imageName: '07TT-body.webp', filename: 'tapetech-07tt--page-1.webp', sourceName: 'body-hotspots.json' },
  { page: 2, prefix: 'head', imageName: '07TT-head.webp', filename: 'tapetech-07tt--page-2.webp', sourceName: 'head-hotspots.json' },
];

function readJson(file) {
  return JSON.parse(fs.readFileSync(file, 'utf8'));
}

function sha256(bytes) {
  return crypto.createHash('sha256').update(bytes).digest('hex');
}

function assertBounded(value, label) {
  if (!Number.isFinite(value) || value < 0 || value > 1) {
    throw new Error(`${label} must be finite and within the package's normalized 0..1 coordinate space.`);
  }
}

function labelInkRegions(sourceHotspot, page) {
  if (page === 1) {
    const bounds = sourceHotspot.label_bounds;
    if (!bounds || !['x', 'y', 'width', 'height'].every((key) => Number.isFinite(bounds[key]))) {
      throw new Error(`${sourceHotspot.occurrence_id}: label_bounds are required for page 1 ink targeting.`);
    }
    for (const key of ['x', 'y', 'width', 'height']) assertBounded(bounds[key], `${sourceHotspot.occurrence_id}.label_bounds.${key}`);
    if (bounds.width <= 0 || bounds.height <= 0 || bounds.x + bounds.width > 1 || bounds.y + bounds.height > 1) {
      throw new Error(`${sourceHotspot.occurrence_id}: label_bounds are outside the approved page.`);
    }
    return [[
      [bounds.x * 100, bounds.y * 100],
      [(bounds.x + bounds.width) * 100, bounds.y * 100],
      [(bounds.x + bounds.width) * 100, (bounds.y + bounds.height) * 100],
      [bounds.x * 100, (bounds.y + bounds.height) * 100],
    ]];
  }

  // Page 2 has dense rotated labels. Use its manually positioned text-tight
  // polygons, not the overlapping axis-aligned label_bounds rectangles.
  const polygons = sourceHotspot.hit_polygons || [];
  if (!polygons.length) throw new Error(`${sourceHotspot.occurrence_id}: page 2 label polygons are required.`);
  return polygons.map((polygon) => {
    if (!Array.isArray(polygon) || polygon.length < 3) {
      throw new Error(`${sourceHotspot.occurrence_id}: label polygon is incomplete.`);
    }
    return polygon.map((point) => {
      assertBounded(point.x, `${sourceHotspot.occurrence_id}.label_point.x`);
      assertBounded(point.y, `${sourceHotspot.occurrence_id}.label_point.y`);
      return [point.x * 100, point.y * 100];
    });
  });
}

function addUniquePart(partsById, legacyParts, sourceHotspot) {
  const partId = String(sourceHotspot.mpn || sourceHotspot.printed_label || '').trim();
  if (!/^[A-Za-z0-9][A-Za-z0-9._:-]*$/.test(partId)) {
    throw new Error(`Unsupported printed part identifier: ${partId || '(empty)'}`);
  }
  if (partsById.has(partId)) return;

  const exactMatches = legacyParts.filter((part) => [part.id, part.sku, part.source_sku]
    .some((value) => String(value || '').trim().toUpperCase() === partId.toUpperCase()));
  const exactNames = [...new Set(exactMatches.map((part) => String(part.name || '').trim()).filter(Boolean))];
  const name = exactNames.length === 1 ? exactNames[0] : `TapeTech part number ${partId}`;
  const exactSkuValues = [...new Set(exactMatches.map((part) => String(part.sku || part.source_sku || '').trim()).filter(Boolean))];

  partsById.set(partId, {
    part_id: partId,
    display_id: String(sourceHotspot.printed_label || partId),
    name,
    // The exact printed manufacturer number is retained as the lookup key.
    // DTB resolves a commerce product only through its existing exact identity rules.
    sku: exactSkuValues.length === 1 ? exactSkuValues[0] : partId,
    quantity: 0,
    notes: exactNames.length === 1 ? '' : 'No unique exact legacy description was available in the supplied local 07TT part data.',
  });
}

function addRectangleHotspots(hotspots, page, sourceHotspot, imageMeta) {
  const regions = sourceHotspot.hit_regions || [];
  const regionsPx = sourceHotspot.hit_regions_px || [];
  if (!regions.length || regions.length !== regionsPx.length) {
    throw new Error(`${sourceHotspot.occurrence_id}: normalized and pixel hit-region counts do not match.`);
  }

  regions.forEach((region, index) => {
    for (const key of ['x', 'y', 'width', 'height']) assertBounded(region[key], `${sourceHotspot.occurrence_id}.${key}`);
    if (region.width <= 0 || region.height <= 0) throw new Error(`${sourceHotspot.occurrence_id}: zero-area rectangle.`);
    const px = regionsPx[index];
    hotspots.push({
      hotspot_id: `${sourceHotspot.occurrence_id}-R${String(index + 1).padStart(2, '0')}`,
      part_ref: String(sourceHotspot.mpn || sourceHotspot.printed_label),
      page,
      label: String(sourceHotspot.printed_label || sourceHotspot.mpn),
      label_ink_regions: labelInkRegions(sourceHotspot, page),
      shape: { type: 'rect', x_px: px.x, y_px: px.y, width_px: px.width, height_px: px.height },
      normalized: {
        x_pct: region.x * 100,
        y_pct: region.y * 100,
        width_pct: region.width * 100,
        height_pct: region.height * 100,
      },
    });
  });
}

function addPolygonHotspots(hotspots, page, sourceHotspot) {
  const polygons = sourceHotspot.hit_polygons || [];
  const polygonsPx = sourceHotspot.hit_polygons_px || [];
  if (!polygons.length || polygons.length !== polygonsPx.length) {
    throw new Error(`${sourceHotspot.occurrence_id}: normalized and pixel polygon counts do not match.`);
  }

  polygons.forEach((polygon, index) => {
    const polygonPx = polygonsPx[index];
    if (!Array.isArray(polygon) || polygon.length < 3 || polygon.length !== polygonPx.length) {
      throw new Error(`${sourceHotspot.occurrence_id}: polygon points are incomplete.`);
    }
    polygon.forEach((point) => {
      assertBounded(point.x, `${sourceHotspot.occurrence_id}.point.x`);
      assertBounded(point.y, `${sourceHotspot.occurrence_id}.point.y`);
    });
    hotspots.push({
      hotspot_id: `${sourceHotspot.occurrence_id}-P${String(index + 1).padStart(2, '0')}`,
      part_ref: String(sourceHotspot.mpn || sourceHotspot.printed_label),
      page,
      label: String(sourceHotspot.printed_label || sourceHotspot.mpn),
      label_ink_regions: labelInkRegions(sourceHotspot, 2),
      shape: { type: 'polygon', points_px: polygonPx.map(({ x, y }) => [x, y]) },
      normalized: { points_pct: polygon.map(({ x, y }) => [x * 100, y * 100]) },
    });
  });
}

function main() {
  if (!fs.existsSync(legacyPath)) throw new Error(`Legacy 07TT source is missing: ${legacyPath}`);
  if (!fs.existsSync(legacyArchivePath)) fs.copyFileSync(legacyPath, legacyArchivePath);
  const legacy = readJson(legacyArchivePath);
  const currentDataset = readJson(legacyPath);
  const currentParts = Array.isArray(currentDataset.parts_catalog) ? currentDataset.parts_catalog : [];
  const partsById = new Map(currentParts
    .filter((part) => part && String(part.part_id || '').trim())
    .map((part) => [String(part.part_id).trim(), part]));
  const hotspots = [];
  const pages = [];
  const manifestRows = [];

  for (const source of sourcePackages) {
    const packageJson = readJson(path.join(packageRoot, source.sourceName));
    const imagePath = path.join(packageRoot, `${source.prefix}-${source.imageName}`);
    const imageBytes = fs.readFileSync(imagePath);
    const actualHash = sha256(imageBytes);
    const imageMeta = packageJson.approved_image;
    if (!imageMeta || imageMeta.sha256 !== actualHash || imageMeta.mime_type !== 'image/webp') {
      throw new Error(`${source.sourceName} is not bound to the supplied image bytes.`);
    }
    if (packageJson.approval?.technical_status !== 'review_draft') {
      throw new Error(`${source.sourceName} has an unexpected technical review state.`);
    }

    const destination = path.join(diagramRoot, source.filename);
    if (!fs.existsSync(destination) || sha256(fs.readFileSync(destination)) !== actualHash) {
      throw new Error(`${source.filename} differs from the current 07TT source asset; this ink-only import will not replace it.`);
    }
    const page = {
      page: source.page,
      image: { src: source.filename, natural_width: imageMeta.width_px, natural_height: imageMeta.height_px },
      coordinate_space: { origin: 'top-left', x_axis: 'right', y_axis: 'down', unit: 'px' },
    };
    pages.push(page);
    manifestRows.push({ page, filename: source.filename, checksum: actualHash, size: imageBytes.length });

    for (const sourceHotspot of packageJson.hotspots || []) {
      if (!['part', 'assembly_note'].includes(String(sourceHotspot.callout_type || ''))) {
        throw new Error(`${source.sourceName} contains an unsupported callout type: ${sourceHotspot.callout_type}`);
      }
      addUniquePart(partsById, legacy.parts || [], sourceHotspot);
      if (source.page === 1) addRectangleHotspots(hotspots, source.page, sourceHotspot, imageMeta);
      else addPolygonHotspots(hotspots, source.page, sourceHotspot);
    }
  }

  const existingHotspots = Array.isArray(currentDataset.hotspots) ? currentDataset.hotspots : [];
  const existingById = new Map(existingHotspots.map((hotspot) => [hotspot.hotspot_id, hotspot]));
  if (existingHotspots.length !== hotspots.length || existingById.size !== hotspots.length) {
    throw new Error('Ink-only 07TT import requires a one-to-one match with existing stable hotspot IDs.');
  }

  const partIds = new Set((Array.isArray(currentDataset.parts_catalog) ? currentDataset.parts_catalog : [])
    .map((part) => String(part.part_id || '').trim()));
  const hotspotIds = new Set();
  for (const hotspot of hotspots) {
    if (!partIds.has(hotspot.part_ref)) throw new Error(`Missing parts_catalog entry for ${hotspot.part_ref}`);
    if (hotspotIds.has(hotspot.hotspot_id)) throw new Error(`Duplicate hotspot id ${hotspot.hotspot_id}`);
    hotspotIds.add(hotspot.hotspot_id);
    const existing = existingById.get(hotspot.hotspot_id);
    if (!existing || existing.part_ref !== hotspot.part_ref || Number(existing.page) !== Number(hotspot.page)) {
      throw new Error(`Ink-only import identity mismatch for ${hotspot.hotspot_id}; existing part mappings are preserved.`);
    }
    existing.label_ink_regions = hotspot.label_ink_regions;
  }

  const dataset = {
    ...currentDataset,
    hotspots: existingHotspots,
    validation: { ...(currentDataset.validation || {}), source_review_state: 'review_draft' },
  };
  fs.writeFileSync(legacyPath, `${JSON.stringify(dataset, null, 2)}\n`);

  const manifest = fs.readFileSync(manifestPath, 'utf8');
  const lines = manifest.split(/\r?\n/);
  for (const item of manifestRows) {
    const prefix = `"tapetech_07tt","tapetech","07tt","${item.page.page}",`;
    const replacement = `${prefix}"${item.filename}","${item.checksum}","${item.size}"`;
    const index = lines.findIndex((line) => line.startsWith(prefix));
    if (index < 0) throw new Error(`No existing 07TT page ${item.page.page} manifest row.`);
    lines[index] = replacement;
  }
  fs.writeFileSync(manifestPath, `${lines.join('\n').replace(/\n*$/, '')}\n`);

  console.log(JSON.stringify({
    schematic: dataset.diagram.id,
    pages: pages.map(({ page, image }) => ({ page, image: image.src, width: image.natural_width, height: image.natural_height })),
    parts: dataset.parts_catalog.length,
    hotspots: hotspots.length,
    page1Rectangles: hotspots.filter((hotspot) => hotspot.page === 1).length,
    page2Polygons: hotspots.filter((hotspot) => hotspot.page === 2).length,
    unresolvedPartDescriptions: dataset.parts_catalog.filter((part) => part.notes).length,
    imagesBytePreserved: true,
    technicalReviewState: 'review_draft',
  }, null, 2));
}

main();
