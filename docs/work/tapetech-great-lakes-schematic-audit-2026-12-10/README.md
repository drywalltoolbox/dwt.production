# TapeTech Great Lakes Parts and Schematic Audit

Audit date: 2026-12-10. Purpose: define the TapeTech schematic and hotspot worklist requested from Great Lakes Taping Tools' TapeTech parts categories. This is a source audit and configuration plan; it does not change the production schematic records or hotspot data.

## Source audit

Great Lakes' [TapeTech Parts landing page](https://greatlakestapingtools.com/parts/tapetech-parts) lists 13 parts categories: taper head, taper body, pumps, angle heads, flat boxes, MAXXBOX/Power Assist boxes, MudRunner, corner boxes, corner rollers, box handles, extendable handles, nail spotters, and compound tubes. The user scope excludes compound tubes, Power Assist boxes, and MAXXBOX/mega boxes. Pumps, goosenecks, and filler adapters are to be presented together.

The separate Great Lakes [Schematics index](https://greatlakestapingtools.com/schematics) reports 44 total diagrams, of which 27 are TapeTech entries. It is not a complete diagram set for the parts categories: it lists one 07TT taper diagram, three EasyClean flat-box sizes, five angle-head diagrams, the 76TT pump, 85TT gooseneck and 90TT filler adapter, multiple handles, the 14TT MudRunner, an 08TT corner box, and a 15TTE corner roller. It does not list a TapeTech nail-spotter schematic, a separate taper head/body diagram set, 76XLTT/76TT-CA pump diagrams, or a standard flat-box body diagram. The index includes Power Assist and MAXXBOX entries which are outside the requested scope.

The 27 TapeTech index entries point to 26 distinct PDF links because the two 07TT taper entries link to the same `07TT Taper.pdf`. The local archive contains TapeTech-first-party PDFs, not captured copies of Great Lakes' hosted PDF bytes. The comparison register therefore reports model-equivalent local files; it does not claim byte-for-byte identity with Great Lakes' PDFs. Of the 20 unique entries in the requested scope (excluding the 6 Power Assist/MAXXBOX entries), local model-equivalent PDFs are saved for 16. Exact-model assets are absent locally for 40TT, 45TT, 14TT, and 08TT. Related PDFs for 40XTT, MR01TT, and CA08TT are present, but do not count as exact coverage of those Great Lakes models.

TapeTech's [Parts and Schematics library](https://tapetech.com/parts-and-schematics/) is a broader first-party source and currently lists additional models and current revisions, including 90T Rev D (2026), EZ15TT, 03TT/07TT-C, 40XTT, 85XLTT, NS02TT/NS03TT, and the standard 80XXTT and EasyFinish 81XXTT handle families. The local official archive in `products/launch/media/schematics/tapetech_official/` was captured 2026-12-03 and is useful for existing PDF assets, but its 75 saved schematics are a dated snapshot. Refresh source URLs and revisions before production configuration, especially where the current TapeTech library now shows new or changed entries.

## Worklist interpretation

The machine-readable row-by-row list is in [great-lakes-vs-local-saved.csv](great-lakes-vs-local-saved.csv). Rows distinguish Great Lakes entries with locally saved model-equivalent source PDFs, replacement-only PDFs, and exact-model gaps. The broader [tapetech-schematic-worklist.csv](tapetech-schematic-worklist.csv) also lists supplemental first-party TapeTech diagrams outside Great Lakes' index.

### Configure from Great Lakes source

- **Taper:** 07TT automatic taper. Keep the Great Lakes “Automatic Taper” and “Automatic Taper Body” pages under one customer-facing tool family only if comparison of their PDFs confirms they are duplicate views; otherwise retain separate body/head views within the tool record. Add 03TT and 07TT-C from TapeTech's official library to cover those taper models; Great Lakes does not list them in its index.
- **Pumps group:** 76TT pump + 85TT gooseneck + 90TT filler adapter together in one pump/accessory group, while retaining their distinct replaceable-part diagrams. TapeTech's official library also lists 76XLTT, 76TT-CA, 85XLTT, and CTPMP; decide current model coverage and preserve their distinct model identity. “Compound tube” exclusion does not by itself exclude the distinct CTPMP pump.
- **Angle heads:** 40TT, 42TT, 45TT, 48TT, and 48XTT are present in Great Lakes' index. Its own 40TT page states that 40TT is discontinued and replaced by 40XTT. Include 40XTT from the current TapeTech source, and retain 40TT only as an explicitly labeled legacy model if customer support wants legacy coverage. Model size mapping: 40 family = 2 inch, 42 = 2.5 inch, 45/48 = 3 inch (different non-EasyRoll/EasyRoll diagrams), 48X = 3.5 inch.
- **Flat boxes:** Great Lakes lists EasyClean box body diagrams EZ07TT, EZ10TT, and EZ12TT. TapeTech lists EZ15TT as well, so add that fourth size from TapeTech if “each size” means the full EasyClean family. Do not mistake 80XXTT / 81XXTT size-coded handle diagrams for flat-box body diagrams.
- **Other included core tools:** Great Lakes diagrams for 14TT MudRunner, 08TT corner box, 15TTE corner roller, 80XXTT handles (34/42/54/72 inch), 81XXTT EasyFinish handles (34/42/54/72 inch), 88TTE XTender handle, FHTT fiberglass handle, and XHTT universal extension handle. Current TapeTech alternatives/additions include MR01TT and 17TT/17TTE; resolve model/revision status before merging with legacy models.
- **Nail spotters:** No TapeTech nail-spotter diagram appears in Great Lakes' 44-item index. TapeTech's official library lists NS02TT and NS03TT; add those first-party drawings to cover the category, subject to asset and callout review.

## Hotspot/configuration acceptance

For every included diagram, the source image and hotspot JSON must use the same revision and orientation. Every visible parts callout intended for customer selection must resolve to the exact TapeTech SKU/MPN and an eligible DTB product or be explicitly marked unavailable/reference-only. Do not infer compatibility from category membership. Validate all hotspots at every page/size, and retain separate size/model selection where the drawing represents distinct products. Consolidation means a shared customer-facing family/selector when the underlying models are compatible; it must not collapse different model, revision, SKU, or fitment identities.

Before calling the customer experience complete, confirm: 1) source document and revision, 2) catalog SKU/MPN matches, 3) callout-to-part resolution, 4) interactive hotspots across every page, 5) size/model selection including angle heads and standard flat boxes, and 6) mobile usability. This report does not claim any hotspot is already functional or production-configured.

## Explicit exclusions

- Compound tubes CT24TT / CT36TT / CT42TT and related tube drawings.
- Power Assist: PAHC07 / PAHC10 / PAHC12 and 8000TT-PA.
- MAXXBOX / Mega boxes: EHC07 / EHC10 / EHC12.
- Great Lakes' similarly named non-TapeTech diagrams and all non-TapeTech brands.

The separate parts category label “TapeTech MAXXBOX and Power Assist Box Parts” is excluded as a tool-family scope; its parts should not leak into standard flat-box diagrams merely because a fastener is shared.

## Evidence boundary

Great Lakes' category and schematic pages were read live on 2026-12-10. TapeTech's official schematic library was also read live. Local PDF presence, model status and existing DTB record coverage were checked against repository audit files, last captured 2026-12-03. Current deployed hotspot functionality and live DTB records were not queried in this audit; therefore this is a configure/generate/consolidate worklist, not a production readback.
