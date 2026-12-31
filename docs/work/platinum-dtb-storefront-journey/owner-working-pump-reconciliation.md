# Platinum compound pump: owner working-data reconciliation

Snapshot: December 30, 2026, America/Chicago. Read-only reconciliation; this is not a fitment approval or a product publishing instruction.

## Source and authority

Ben's December 3, 2026 email, [Platinum replacement-part SKU master and hotspot mapping](https://mail.google.com/mail/u/?authuser=elliott.miller%40drywalltoolbox.com#all/1a23e639ac771eba), supplied `Platinum_Replacement_Part_SKUs.csv` and `Platinum_Hotspot_SKU_Mapping.csv`. Ben explicitly described them as working catalog data, not final approved fitment records, and requested verification of candidate hotspots, physical compatibility, and SKU mappings before enabling purchasing. The pump master labels every row `Review source callout and fitment`; every pump hotspot row says `Review before publishing`.

The inline extraction of the hotspot attachment was truncated after other drawing families; the complete contiguous CP section appeared before the following CR section. Findings here are limited to that CP section and are not a claim about the complete attachment.

## Reconciliation

- The owner working master lists 46 distinct CP callouts. The live DTB `platinum-compound-pump` detail returned 46 part rows, with exactly the same set of callout references. This is a reference-set match, not proof of physical compatibility or hotspot placement.
- The owner working hotspot section has 58 candidate occurrences covering those 46 references. The live DTB API returned 46 occurrences. These count different datasets and must be reviewed against their original drawing revisions and coordinate spaces; they are not proof that any live hotspot is correctly positioned or that 12 occurrences are missing.
- Direct visual review of the published image and supplier drawing shows repeated printed callouts, including 4, 11, 16, 17, 29, 30, and 45, while the live API supplies one hotspot for each of those references. A [58-position review candidate](pump-hotspot-review/README.md) places circles over the printed numbers on the published image and passes the backend dataset reader. Leader-line interpretation, physical fitment and manufacturer review remain outstanding before changing the live dataset or linking products.
- Callout 57 has a confirmed placement defect: the current API hotspot selects an empty location above callout 60, while the printed 57 appears to its left. The local `schematic_data.json` moves the candidate center from `(27.55%, 46.15%)` to `(7.8%, 51.5%)`. A browser preview using a mocked detail response showed the target centered on printed 57 at desktop size. This is a local candidate, not a live dataset update. The public image's SHA-256 is `438c23b32023e9cbf6d0e73e2f8714d6d940d602dff77ab3de238172ce4ea182`; the local canonical image has the same hash.
- On December 30, the schematic resolver was updated on the live backend to reject a short numeric Platinum legacy SKU when it exactly duplicates that row's drawing reference and display ID. The guard applies during resolution and does not change existing relationships or run a migration. Explicit operator relationships remain preserved. PHP regression checks cover the numeric callout, a genuine prefixed SKU, and an unrelated brand. Live file read-back matched the deployed file; the public pump API still returned 46 unresolved and zero orderable rows. No numeric-SKU collision was introduced on production to exercise this case.
- A current WooCommerce `CP-` published-product query returned 11 exact-SKU Platinum products. The separate exact draft checks returned CP-1 and CP-48 as drafts. These are product records, not verified diagram links or verified fulfillment stock. The dated [row-level review](compound-pump-owner-working-reconciliation.csv) records each candidate and remains entirely unverified.
- Live part rows were all unresolved and non-orderable in this snapshot. The owner working SKU names reinforce candidate identity for review; they do not authorize automatic linking. Preserve existing aliases and do not replace identifiers.
- CP-20 remains a priority for investigation: the earlier live audit found its DTB copy refers to a TapeTech filler-tube alternative. Resolve the conflict with product and manufacturer evidence before associating it with the Platinum pump.

## Next review

For each candidate, compare the original drawing and its revision with the corresponding physical part and exact WooCommerce product; record the evidence and reviewer decision. Confirm the intended hotspot positions separately. Leave unresolved items visibly unresolved, including all rows in this report, until those checks are complete. CP-1 and CP-48 require Elliott's explicit publication decision even if their identities are eventually verified.
