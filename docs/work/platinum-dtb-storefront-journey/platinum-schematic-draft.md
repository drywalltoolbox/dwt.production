# Platinum schematic-page draft

**Not a release candidate:** A subsequent rendered comparison established that the live `/schematics/` route displays the `platinum-schematics` viewer plugin, while this duplicate displays an older Elementor-embedded hotspot library. The draft therefore does not faithfully preview the current live page. Do not publish or republish it as a replacement for the active experience. The integration must be designed against the plugin-owned live viewer instead.

December 31, 2026: PLATMCP duplicated the Elementor schematics page 1496 to unpublished draft 33064. The draft replaces one exact sentence about the underlying hotspot plugin with a link to the DTB Platinum parts landing page. The existing introduction, phone number, and schematic library markup were retained by the single targeted text replacement. The original page's builder version remained `c5e7d9e7fdd031d1` after the draft edit.

The draft's temporary preview rendered the new link at the expected destination and showed the first existing schematic. Browser checks at widths 320, 390, 768 and 1024 pixels found no horizontal document overflow. This does not verify every existing hotspot or product link, physical-device behavior, part fitment, or the eventual operational handoff. Existing font mixed-content errors also appear on this draft. The preview is separate from the live page and expires 24 hours after creation; its store and diagram links can lead to live sites. No page was published and no redirect was changed.

## Rendered live comparison

On December 31, the live page displayed the `platinum-schematics` gallery and loaded its `viewer.js`; the draft displayed eight legacy WCSpots blocks instead. The live Compound Pump gallery opened and showed 46 rows. Selecting callout 11 opened a Platinum product card for CP-11 and reported it out of stock at the time of the check. This is evidence of the existing Platinum customer path, not independent manufacturer confirmation of fitment or fulfillment stock. The live page's plugin source was not accessible to the connected PLATMCP identity: its file-read and directory-list capabilities returned permission denied.

In the draft's legacy library, one sampled flat-box hotspot stayed in a loading state while its public Store API product request returned 404 and the WordPress product endpoint returned 401. This finding applies to that obsolete draft view and must not be generalized to the live plugin viewer. The legacy draft's 184 `.product-hotspot` elements exposed no keyboard-focusable button, link or tabindex in the inspected DOM; that also does not describe the live viewer, which renders actual buttons.

## Active viewer coverage snapshot

The public `platinum-schematics/v1/viewer` response generated at 07:12 UTC on December 31 listed 15 schematic records with 360 hotspot occurrences: 31 with `productStatus` `publish`, 152 `draft`, one `missing`, and 176 without a status. These count occurrences, not unique products or verified fitment; a published status also does not establish in-stock or orderable status. The response includes the titles and identifiers of assigned draft products, so the plugin owner should review whether that public metadata exposure is intentional before expanding it.

| Active viewer record | Hotspot occurrences | Published / draft / missing / no status |
| --- | ---: | --- |
| Flat Box | 66 | 4 / 61 / 0 / 1 |
| Outside Corner Roller | 10 | 9 / 0 / 0 / 1 |
| Flat Box Handle | 22 | 3 / 19 / 0 / 0 |
| Corner Applicator Handle | 4 | 1 / 3 / 0 / 0 |
| Corner Finisher | 24 | 0 / 24 / 0 / 0 |
| Corner Finisher Handle | 5 | 2 / 3 / 0 / 0 |
| Compound Pump | 52 | 11 / 39 / 1 / 1 |
| Corner Roller Handle | 4 | 1 / 3 / 0 / 0 |
| 8-inch Corner Applicator | 31 | 0 / 0 / 0 / 31 |
| 3.5-inch Angle Head Corner Finisher with Wheels | 43 | 0 / 0 / 0 / 43 |
| Inside Corner Roller | 21 | 0 / 0 / 0 / 21 |
| Compound Tube | 18 | 0 / 0 / 0 / 18 |
| Gooseneck | 4 | 0 / 0 / 0 / 4 |
| Nail Spotter | 50 | 0 / 0 / 0 / 50 |
| Inside 90 Degree Applicator | 6 | 0 / 0 / 0 / 6 |

The same response lists 46 source-part rows for the Compound Pump, while the rendered live parts list also showed 46; its 52 hotspot occurrences are a different unit. The public API reports 11 pump hotspot occurrences with published product status, not necessarily 11 unique products. The restricted `platinum-schematics/get-status` and `validate-hotspots` abilities returned permission denied, so these public counts do not replace the plugin's geometry or assignment validation.
