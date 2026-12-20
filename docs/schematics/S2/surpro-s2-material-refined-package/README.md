# SurPro S2 schematic asset package — review draft

## Status

**Review draft — not production verified.** This package has 32 separate hotspot occurrences. Visible labels were transcribed from the supplied enhanced image; repeated identifiers remain separate occurrences. Pixel and normalized coordinates are first-pass manual measurements. Every target is marked `review` pending independent point-by-point confirmation.

## Source and output

- Supplied source file: `surpro_s2_material_refined.webp` (1047 × 1502 px; SHA-256 `88f2170c70e890267ae64da30672b11e0cb4cbfa6819ee2e123c2ec4784f02ec`).
- `diagram/source.webp` is a byte-for-byte copy of the supplied source.
- `diagram/storefront.webp` is the supplied WebP preserved byte-for-byte: 1047 × 1502 px, 95,832 bytes. A trial quality-94 re-encode grew from 95,832 to 127,334 bytes, so no second lossy encode or resampling was applied (SHA-256 `88f2170c70e890267ae64da30672b11e0cb4cbfa6819ee2e123c2ec4784f02ec`).
- SurPro artwork and all source page content are retained as supplied.

## Coordinates and hotspot data

Coordinates use a top-left origin. Pixel positions refer to the 1047 × 1502 storefront image; normalized values are 0–1 fractions of its width and height. Each printed occurrence has a stable unique `occurrence_id` and hotspot ID. Identical identifiers have separate records. No product links or orderability state have been inferred.

## Package contents

- `manifest.json`: image-bound package manifest and occurrence records.
- `diagram/source.webp`: source image copy.
- `diagram/storefront.webp`: optimized storefront image.
- `hotspots/hotspots.json`, `hotspots/hotspots.csv`: occurrence-level hotspot map.
- `qa/callout-ledger.json`: transcription and evidence ledger.
- `qa/validation.json`: status, counts, checks and unresolved verification needs.
- `viewer/index.html`: standalone accessible review viewer with search, zoom, selection and leader/anchor highlight; no remote dependencies.

## Outstanding checks

Before production use, independently inspect all callout text/leader paths and target anchors against the authoritative manufacturer drawing, review hotspot collisions, and check small text legibility at storefront display size. This package makes no `100% accurate` or production-ready claim.
