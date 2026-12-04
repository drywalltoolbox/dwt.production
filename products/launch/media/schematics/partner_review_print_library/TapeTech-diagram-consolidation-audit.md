# TapeTech Schematic Consolidation Audit

**Scope:** all 64 selected TapeTech source diagram documents and all 151 pages of `TapeTech-Complete-Print-Binder.pdf`. Page references below are binder pages. This is a consolidation assessment only; the existing binder and original source PDFs remain unchanged.

## Findings

The binder contains several genuine size-variant families that can share a redesigned family schematic with an explicit model/size parts key. The strongest opportunities are direct corner flushers (pages 69-72), cove heads (79-82), compound tubes (83-88), corner applicators (63-64), goosenecks (53-54), and standard/Canadian 76TT pumps (45-46). These are derivative reference-sheet opportunities, not manufacturer-issued replacement drawings; each variant-specific part number must remain visible.

### Strong candidates

| Family | Binder pages | Consolidation concept | Evidence and required identity controls |
|---|---:|---|---|
| CF25TT / CF30TT / CF35TT / CF40TT | 69-72 | 4 drawing pages -> 1 variant drawing | Same exploded layout and mostly shared hardware; matrix the four width-specific components. |
| CH55TT / CH75TT / CH83TT / CH90TT | 79-82 | 4 drawing pages -> 1 size-family drawing | Same basic head view; keep all four metric widths and model codes explicit. |
| CT24TT / CT36TT / CT42TT | 83-88 | 6 pages -> 2 pages | One shared exploded view plus one combined legend; main tube and push-rod dimensions/part numbers vary. |
| CA07TT / CA08TT | 63-64 | 2 drawing pages -> 1 size-family drawing | Parallel exploded layouts; size-specific body/applicator identifiers must be keyed. |
| 85T / 85XLTT | 53-54 | 2 drawing pages -> 1 length-family drawing | Same gooseneck assembly concept with standard/extra-long length-specific identifier. |
| 76TT / 76TT-CA | 45-46 | 2 drawing pages -> 1 regional-variant drawing | Same basic pump assembly; keep Canada-specific identifier explicit. 76XLTT stays separate. |

### Conditional candidates

| Family | Binder pages | Condition before consolidation |
|---|---:|---|
| 17TT / 17TTE | 34-37 | Shared roller frame with different roller/axle parts; do not imply interchangeability. |
| 42TT / 48TT / 48XTT | 39-44 | One EasyRoll adjustable-family drawing is plausible; keep 40XTT separate and produce a size-specific parts matrix. |
| CF07H / CF12H | 65-68 | Shared CFS box platform; consolidate view only with size-specific blade, plate and wiper legend. |
| NS02TT / NS03TT | 122-125 | Shared nail-spotter form; retain 2-inch versus 3-inch working parts in an explicit table. |
| EHC07 / EHC10 / EHC12 | 97-105 | Shared high-capacity box architecture; parts lists span multiple pages per size and need a verified crosswalk. |
| EZ07TT / EZ10TT / EZ12TT / EZ15TT | 106-109 | Family redesign possible, but every dense callout is width-dependent; single-sheet legibility and mapping not established. |
| PAHC07 / PAHC10 / PAHC12 | 126-134 | Common family layout, but size-specific components and a suspected 10-inch parts-list size-label discrepancy require resolution first. |
| QB06-QSX / QB08-QSX | 135-137 | Parallel QSX box drawings; verify the complete 8.5-inch parts legend before consolidation. |

## The pages 11-13 example

Binder pages 11-13 are source sheets 1-3 of the single official `07TT_SCH_v11.pdf` 10-page schematic set. They depict different assembly views of the same standard 07TT taper; binder page 14 adds another exploded assembly view, and pages 15-20 are its parts legends. The three drawings are not three separate tool models or duplicate files. A one-page overview could combine those three views, but replacing them with a single standard-size page would shrink dense component callouts and impair repair use. Recommendation: retain the full official views; optionally create a clearly labeled overview sheet as a companion, never as a substitute.

## Other reviewed sets

- **Keep multi-page sets:** 03TT (1-10), 07TT (11-20), 07TT-C (21-30), 88TTE (55-56), ATX01TT (58-59), BHE (61-62), CFS80XX (74-78), CTPMP (89-96), MR01TT (113-118), Mobile Wash Station (119-121), PAHC size parts legends (126-134), and T05CF (138-149). Their sheets provide different assembly views, detail callouts, parts lists or region-specific wiring diagrams.

- **Keep distinct models separate:** 16TT outside-corner head vs 16TT90 inside-corner head; 40XTT vs the 42/48 EasyRoll adjustable heads; standard/mini/carbon-fiber tapers; 76XLTT extra-long pump; BH fixed vs BHE extendable; FHTT vs FHTT-CC.

- **Already consolidated by TapeTech:** 8034TT source covers 8034/8042/8054/8072 length variants on one two-page drawing/legend set; 8134TT source covers 8134/8142/8154/8172; CFHTT sheet covers CFH40TT/CFH66TT/T14CF; CFS80XX set covers four handle lengths over five distinct views.

- **Source issue to resolve before family merging:** the PAHC10 parts table on binder page 131 labels two side-plate entries as 7-inch while the drawing and document title are PAHC10/10-inch. This report does not decide whether that is a source label error or a valid part description; get manufacturer confirmation before making a shared size-to-part matrix.

## Full document-by-document review

Every selected TapeTech source document was individually assigned a binder page range, family group, merge assessment, confidence and reason/caveat in [`TapeTech-diagram-consolidation-audit.csv`](TapeTech-diagram-consolidation-audit.csv). The 151-page visual contact sheets and page-text inventory were working review artifacts and are not part of the printable binder.

## Scope boundary

No PDFs were merged, deleted, or modified during this audit. Manufacturer source drawings remain authoritative; a combined DTB family sheet should preserve each official SKU/MPN, size, region/material distinction and source reference, with original official sheets retained for traceability.
