/*
 * Catalog product-to-schematic relationships. The relationship fields are
 * curated catalog data; scripts/catalog/gen_sku_schematic_map.py normalizes
 * every URL through the canonical schematic brand/category identity contract.
 * Runtime consumers also rebuild URLs from these fields rather than trusting
 * a stored legacy URL.
 */

export const PRODUCT_SCHEMATIC_LINKS = {
  "07TT": {
    "schematicId": "tapetech-07tt",
    "brand": "TapeTech",
    "category": "Automatic Tapers",
    "title": "TapeTech EasyClean® Automatic Taper",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=automatic-tapers&schematic=tapetech-07tt"
  },
  "10FBBA": {
    "schematicId": "columbia-fat-boy-box",
    "brand": "Columbia Tools",
    "category": "Finishing Boxes",
    "title": "Fat Boy Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=finishing-boxes&schematic=columbia-fat-boy-box"
  },
  "10FFB": {
    "schematicId": "columbia-flat-box",
    "brand": "Columbia Tools",
    "category": "Finishing Boxes",
    "title": "Flat Box",
    "page": null,
    "variant": "10",
    "url": "/parts?schematic_brand=columbia&schematic_category=finishing-boxes&schematic=columbia-flat-box&variant=10"
  },
  "10FFBA": {
    "schematicId": "columbia-automatic-flat-box",
    "brand": "Columbia Tools",
    "category": "Finishing Boxes",
    "title": "Automatic Flat Box",
    "page": null,
    "variant": "10",
    "url": "/parts?schematic_brand=columbia&schematic_category=finishing-boxes&schematic=columbia-automatic-flat-box&variant=10"
  },
  "12FBBA": {
    "schematicId": "columbia-fat-boy-box",
    "brand": "Columbia Tools",
    "category": "Finishing Boxes",
    "title": "Fat Boy Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=finishing-boxes&schematic=columbia-fat-boy-box"
  },
  "12FFB": {
    "schematicId": "columbia-flat-box",
    "brand": "Columbia Tools",
    "category": "Finishing Boxes",
    "title": "Flat Box",
    "page": null,
    "variant": "12",
    "url": "/parts?schematic_brand=columbia&schematic_category=finishing-boxes&schematic=columbia-flat-box&variant=12"
  },
  "12FFBA": {
    "schematicId": "columbia-automatic-flat-box",
    "brand": "Columbia Tools",
    "category": "Finishing Boxes",
    "title": "Automatic Flat Box",
    "page": null,
    "variant": "12",
    "url": "/parts?schematic_brand=columbia&schematic_category=finishing-boxes&schematic=columbia-automatic-flat-box&variant=12"
  },
  "14FFB": {
    "schematicId": "columbia-flat-box",
    "brand": "Columbia Tools",
    "category": "Finishing Boxes",
    "title": "Flat Box",
    "page": null,
    "variant": "14",
    "url": "/parts?schematic_brand=columbia&schematic_category=finishing-boxes&schematic=columbia-flat-box&variant=14"
  },
  "14FFBA": {
    "schematicId": "columbia-automatic-flat-box",
    "brand": "Columbia Tools",
    "category": "Finishing Boxes",
    "title": "Automatic Flat Box",
    "page": null,
    "variant": "14",
    "url": "/parts?schematic_brand=columbia&schematic_category=finishing-boxes&schematic=columbia-automatic-flat-box&variant=14"
  },
  "17TT": {
    "schematicId": "tapetech-17tt",
    "brand": "TapeTech",
    "category": "Corner Tools",
    "title": "Corner Roller - Outside Corner (17TT)",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=corner-tools&schematic=tapetech-17tt"
  },
  "2.5AH": {
    "schematicId": "columbia-angle-head",
    "brand": "Columbia Tools",
    "category": "Angleheads",
    "title": "Angle Head",
    "page": null,
    "variant": "2-5",
    "url": "/parts?schematic_brand=columbia&schematic_category=angleheads&schematic=columbia-angle-head&variant=2-5"
  },
  "2.5CSF": {
    "schematicId": "columbia-combo-flusher",
    "brand": "Columbia Tools",
    "category": "Corner Flushers",
    "title": "Combo Flusher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-flushers&schematic=columbia-combo-flusher"
  },
  "2.5DF": {
    "schematicId": "columbia-direct-corner-flusher",
    "brand": "Columbia Tools",
    "category": "Corner Flushers",
    "title": "Direct Corner Flusher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-flushers&schematic=columbia-direct-corner-flusher"
  },
  "2.5SF": {
    "schematicId": "columbia-standard-corner-flusher",
    "brand": "Columbia Tools",
    "category": "Corner Flushers",
    "title": "Standard Corner Flusher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-flushers&schematic=columbia-standard-corner-flusher"
  },
  "2AH": {
    "schematicId": "columbia-angle-head",
    "brand": "Columbia Tools",
    "category": "Angleheads",
    "title": "Angle Head",
    "page": null,
    "variant": "2",
    "url": "/parts?schematic_brand=columbia&schematic_category=angleheads&schematic=columbia-angle-head&variant=2"
  },
  "3.5AH": {
    "schematicId": "columbia-angle-head",
    "brand": "Columbia Tools",
    "category": "Angleheads",
    "title": "Angle Head",
    "page": null,
    "variant": "3-5",
    "url": "/parts?schematic_brand=columbia&schematic_category=angleheads&schematic=columbia-angle-head&variant=3-5"
  },
  "3.5CSF": {
    "schematicId": "columbia-combo-flusher",
    "brand": "Columbia Tools",
    "category": "Corner Flushers",
    "title": "Combo Flusher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-flushers&schematic=columbia-combo-flusher"
  },
  "3.5DF": {
    "schematicId": "columbia-direct-corner-flusher",
    "brand": "Columbia Tools",
    "category": "Corner Flushers",
    "title": "Direct Corner Flusher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-flushers&schematic=columbia-direct-corner-flusher"
  },
  "3.5SF": {
    "schematicId": "columbia-standard-corner-flusher",
    "brand": "Columbia Tools",
    "category": "Corner Flushers",
    "title": "Standard Corner Flusher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-flushers&schematic=columbia-standard-corner-flusher"
  },
  "3AH": {
    "schematicId": "columbia-angle-head",
    "brand": "Columbia Tools",
    "category": "Angleheads",
    "title": "Angle Head",
    "page": null,
    "variant": "3",
    "url": "/parts?schematic_brand=columbia&schematic_category=angleheads&schematic=columbia-angle-head&variant=3"
  },
  "3BH": {
    "schematicId": "columbia-flat-box-handle",
    "brand": "Columbia Tools",
    "category": "Handles",
    "title": "Flat Box Handle",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=handles&schematic=columbia-flat-box-handle"
  },
  "3CSF": {
    "schematicId": "columbia-combo-flusher",
    "brand": "Columbia Tools",
    "category": "Corner Flushers",
    "title": "Combo Flusher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-flushers&schematic=columbia-combo-flusher"
  },
  "3DF": {
    "schematicId": "columbia-direct-corner-flusher",
    "brand": "Columbia Tools",
    "category": "Corner Flushers",
    "title": "Direct Corner Flusher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-flushers&schematic=columbia-direct-corner-flusher"
  },
  "3NS": {
    "schematicId": "columbia-nailspotter",
    "brand": "Columbia Tools",
    "category": "Nailspotters",
    "title": "Nailspotter",
    "page": null,
    "variant": "3",
    "url": "/parts?schematic_brand=columbia&schematic_category=nailspotters&schematic=columbia-nailspotter&variant=3"
  },
  "3SF": {
    "schematicId": "columbia-standard-corner-flusher",
    "brand": "Columbia Tools",
    "category": "Corner Flushers",
    "title": "Standard Corner Flusher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-flushers&schematic=columbia-standard-corner-flusher"
  },
  "3WTCSF": {
    "schematicId": "columbia-combo-flusher",
    "brand": "Columbia Tools",
    "category": "Corner Flushers",
    "title": "Combo Flusher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-flushers&schematic=columbia-combo-flusher"
  },
  "3WTDF": {
    "schematicId": "columbia-direct-corner-flusher",
    "brand": "Columbia Tools",
    "category": "Corner Flushers",
    "title": "Direct Corner Flusher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-flushers&schematic=columbia-direct-corner-flusher"
  },
  "3WTSF": {
    "schematicId": "columbia-standard-corner-flusher",
    "brand": "Columbia Tools",
    "category": "Corner Flushers",
    "title": "Standard Corner Flusher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-flushers&schematic=columbia-standard-corner-flusher"
  },
  "4-707": {
    "schematicId": "level5-corner-roller-4-707",
    "brand": "Level5",
    "category": "Corner Rollers",
    "title": "Corner Roller",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=level5&schematic_category=corner-rollers&schematic=level5-corner-roller-4-707"
  },
  "4-734": {
    "schematicId": "level5-4-734-3-5-corner-finisher",
    "brand": "Level5",
    "category": "Corner Finishers",
    "title": "3.5\" Corner Finisher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=level5&schematic_category=corner-finishers&schematic=level5-4-734-3-5-corner-finisher"
  },
  "4-764": {
    "schematicId": "level5-7-inch-flat-box-4-764",
    "brand": "Level5",
    "category": "Finishing Boxes",
    "title": "7\" Flat Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=level5&schematic_category=finishing-boxes&schematic=level5-7-inch-flat-box-4-764"
  },
  "4-765": {
    "schematicId": "level5-10-inch-flat-box-4-765",
    "brand": "Level5",
    "category": "Finishing Boxes",
    "title": "10\" Flat Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=level5&schematic_category=finishing-boxes&schematic=level5-10-inch-flat-box-4-765"
  },
  "4-766": {
    "schematicId": "level5-12-inch-flat-box-4-766",
    "brand": "Level5",
    "category": "Finishing Boxes",
    "title": "12\" Flat Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=level5&schematic_category=finishing-boxes&schematic=level5-12-inch-flat-box-4-766"
  },
  "4-767": {
    "schematicId": "level5-7-inch-mega-flat-box-4-767",
    "brand": "Level5",
    "category": "Finishing Boxes",
    "title": "7\" Mega Flat Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=level5&schematic_category=finishing-boxes&schematic=level5-7-inch-mega-flat-box-4-767"
  },
  "4-768": {
    "schematicId": "level5-10-inch-mega-flat-box-4-768",
    "brand": "Level5",
    "category": "Finishing Boxes",
    "title": "10\" Mega Flat Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=level5&schematic_category=finishing-boxes&schematic=level5-10-inch-mega-flat-box-4-768"
  },
  "4-769": {
    "schematicId": "level5-12-inch-mega-box-4-769",
    "brand": "Level5",
    "category": "Finishing Boxes",
    "title": "12\" Mega Flat Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=level5&schematic_category=finishing-boxes&schematic=level5-12-inch-mega-box-4-769"
  },
  "4-771": {
    "schematicId": "level5-compound-pump-4-771",
    "brand": "Level5",
    "category": "Pumps",
    "title": "Compound Pump",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=level5&schematic_category=pumps&schematic=level5-compound-pump-4-771"
  },
  "42BH": {
    "schematicId": "columbia-flat-box-handle",
    "brand": "Columbia Tools",
    "category": "Handles",
    "title": "Flat Box Handle",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=handles&schematic=columbia-flat-box-handle"
  },
  "42TT": {
    "schematicId": "tapetech-42tt",
    "brand": "TapeTech",
    "category": "Corner Tools",
    "title": "Corner Finisher - 2.5\" (42TT)",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=corner-tools&schematic=tapetech-42tt"
  },
  "48TT": {
    "schematicId": "tapetech-48tt",
    "brand": "TapeTech",
    "category": "Corner Tools",
    "title": "Corner Finisher - 3\" EasyRoll Adjustable (48TT)",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=corner-tools&schematic=tapetech-48tt"
  },
  "4BH": {
    "schematicId": "columbia-flat-box-handle",
    "brand": "Columbia Tools",
    "category": "Handles",
    "title": "Flat Box Handle",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=handles&schematic=columbia-flat-box-handle"
  },
  "4DF": {
    "schematicId": "columbia-direct-corner-flusher",
    "brand": "Columbia Tools",
    "category": "Corner Flushers",
    "title": "Direct Corner Flusher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-flushers&schematic=columbia-direct-corner-flusher"
  },
  "4SF": {
    "schematicId": "columbia-standard-corner-flusher",
    "brand": "Columbia Tools",
    "category": "Corner Flushers",
    "title": "Standard Corner Flusher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-flushers&schematic=columbia-standard-corner-flusher"
  },
  "5.5FFB": {
    "schematicId": "columbia-flat-box",
    "brand": "Columbia Tools",
    "category": "Finishing Boxes",
    "title": "Flat Box",
    "page": null,
    "variant": "5-5",
    "url": "/parts?schematic_brand=columbia&schematic_category=finishing-boxes&schematic=columbia-flat-box&variant=5-5"
  },
  "5BH": {
    "schematicId": "columbia-flat-box-handle",
    "brand": "Columbia Tools",
    "category": "Handles",
    "title": "Flat Box Handle",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=handles&schematic=columbia-flat-box-handle"
  },
  "6BH": {
    "schematicId": "columbia-flat-box-handle",
    "brand": "Columbia Tools",
    "category": "Handles",
    "title": "Flat Box Handle",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=handles&schematic=columbia-flat-box-handle"
  },
  "76TT": {
    "schematicId": "tapetech-76tt",
    "brand": "TapeTech",
    "category": "Pumps",
    "title": "TapeTech EasyClean® Pump - Standard",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=pumps&schematic=tapetech-76tt"
  },
  "7CFB": {
    "schematicId": "columbia-throttle-box",
    "brand": "Columbia Tools",
    "category": "Corner Boxes",
    "title": "Throttle Box",
    "page": null,
    "variant": "7",
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-boxes&schematic=columbia-throttle-box&variant=7"
  },
  "7FFB": {
    "schematicId": "columbia-flat-box",
    "brand": "Columbia Tools",
    "category": "Finishing Boxes",
    "title": "Flat Box",
    "page": null,
    "variant": "7",
    "url": "/parts?schematic_brand=columbia&schematic_category=finishing-boxes&schematic=columbia-flat-box&variant=7"
  },
  "8034TT": {
    "schematicId": "tapetech-80xxtt",
    "brand": "TapeTech",
    "category": "Handles",
    "title": "TapeTech Finishing Box Handle Assemblies (80XXTT)",
    "page": null,
    "variant": "34",
    "url": "/parts?schematic_brand=tape-tech&schematic_category=handles&schematic=tapetech-80xxtt&variant=34"
  },
  "8042TT": {
    "schematicId": "tapetech-80xxtt",
    "brand": "TapeTech",
    "category": "Handles",
    "title": "TapeTech Finishing Box Handle Assemblies (80XXTT)",
    "page": null,
    "variant": "42",
    "url": "/parts?schematic_brand=tape-tech&schematic_category=handles&schematic=tapetech-80xxtt&variant=42"
  },
  "8054TT": {
    "schematicId": "tapetech-80xxtt",
    "brand": "TapeTech",
    "category": "Handles",
    "title": "TapeTech Finishing Box Handle Assemblies (80XXTT)",
    "page": null,
    "variant": "54",
    "url": "/parts?schematic_brand=tape-tech&schematic_category=handles&schematic=tapetech-80xxtt&variant=54"
  },
  "8072TT": {
    "schematicId": "tapetech-80xxtt",
    "brand": "TapeTech",
    "category": "Handles",
    "title": "TapeTech Finishing Box Handle Assemblies (80XXTT)",
    "page": null,
    "variant": "72",
    "url": "/parts?schematic_brand=tape-tech&schematic_category=handles&schematic=tapetech-80xxtt&variant=72"
  },
  "8134TT": {
    "schematicId": "tapetech-81xxtt",
    "brand": "TapeTech",
    "category": "Handles",
    "title": "TapeTech EasyFinish™ Box Handle Assemblies (81XXTT)",
    "page": null,
    "variant": "34",
    "url": "/parts?schematic_brand=tape-tech&schematic_category=handles&schematic=tapetech-81xxtt&variant=34"
  },
  "8142TT": {
    "schematicId": "tapetech-81xxtt",
    "brand": "TapeTech",
    "category": "Handles",
    "title": "TapeTech EasyFinish™ Box Handle Assemblies (81XXTT)",
    "page": null,
    "variant": "42",
    "url": "/parts?schematic_brand=tape-tech&schematic_category=handles&schematic=tapetech-81xxtt&variant=42"
  },
  "8154TT": {
    "schematicId": "tapetech-81xxtt",
    "brand": "TapeTech",
    "category": "Handles",
    "title": "TapeTech EasyFinish™ Box Handle Assemblies (81XXTT)",
    "page": null,
    "variant": "54",
    "url": "/parts?schematic_brand=tape-tech&schematic_category=handles&schematic=tapetech-81xxtt&variant=54"
  },
  "8172TT": {
    "schematicId": "tapetech-81xxtt",
    "brand": "TapeTech",
    "category": "Handles",
    "title": "TapeTech EasyFinish™ Box Handle Assemblies (81XXTT)",
    "page": null,
    "variant": "72",
    "url": "/parts?schematic_brand=tape-tech&schematic_category=handles&schematic=tapetech-81xxtt&variant=72"
  },
  "85T": {
    "schematicId": "tapetech-85t",
    "brand": "TapeTech",
    "category": "Pumps",
    "title": "TapeTech Gooseneck - Standard",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=pumps&schematic=tapetech-85t"
  },
  "88TTE": {
    "schematicId": "tapetech-88tte",
    "brand": "TapeTech",
    "category": "Handles",
    "title": "TapeTech Box XTender Handle",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=handles&schematic=tapetech-88tte"
  },
  "8CFB": {
    "schematicId": "columbia-throttle-box",
    "brand": "Columbia Tools",
    "category": "Corner Boxes",
    "title": "Throttle Box",
    "page": null,
    "variant": "8",
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-boxes&schematic=columbia-throttle-box&variant=8"
  },
  "8FBBA": {
    "schematicId": "columbia-fat-boy-box",
    "brand": "Columbia Tools",
    "category": "Finishing Boxes",
    "title": "Fat Boy Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=finishing-boxes&schematic=columbia-fat-boy-box"
  },
  "8FFB": {
    "schematicId": "columbia-flat-box",
    "brand": "Columbia Tools",
    "category": "Finishing Boxes",
    "title": "Flat Box",
    "page": null,
    "variant": "8",
    "url": "/parts?schematic_brand=columbia&schematic_category=finishing-boxes&schematic=columbia-flat-box&variant=8"
  },
  "8FFBA": {
    "schematicId": "columbia-automatic-flat-box",
    "brand": "Columbia Tools",
    "category": "Finishing Boxes",
    "title": "Automatic Flat Box",
    "page": null,
    "variant": "8",
    "url": "/parts?schematic_brand=columbia&schematic_category=finishing-boxes&schematic=columbia-automatic-flat-box&variant=8"
  },
  "90T": {
    "schematicId": "tapetech-90t",
    "brand": "TapeTech",
    "category": "Pumps",
    "title": "TapeTech Filler Adapter",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=pumps&schematic=tapetech-90t"
  },
  "BF": {
    "schematicId": "columbia-box-filler",
    "brand": "Columbia Tools",
    "category": "Pumps",
    "title": "Box Filler",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=pumps&schematic=columbia-box-filler"
  },
  "C1H": {
    "schematicId": "columbia-one",
    "brand": "Columbia Tools",
    "category": "Handles",
    "title": "Columbia One",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=handles&schematic=columbia-one"
  },
  "C1HEXT": {
    "schematicId": "columbia-one",
    "brand": "Columbia Tools",
    "category": "Handles",
    "title": "Columbia One",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=handles&schematic=columbia-one"
  },
  "C1HS": {
    "schematicId": "columbia-one",
    "brand": "Columbia Tools",
    "category": "Handles",
    "title": "Columbia One",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=handles&schematic=columbia-one"
  },
  "CC": {
    "schematicId": "columbia-corner-cobra",
    "brand": "Columbia Tools",
    "category": "Corner Rollers",
    "title": "Corner Cobra",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-rollers&schematic=columbia-corner-cobra"
  },
  "CEXT90": {
    "schematicId": "columbia-external-corner-applicator",
    "brand": "Columbia Tools",
    "category": "Applicators",
    "title": "External Corner Applicator",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=applicators&schematic=columbia-external-corner-applicator"
  },
  "CHXL": {
    "schematicId": "columbia-long-extendable-handle",
    "brand": "Columbia Tools",
    "category": "Handles",
    "title": "Long Extendable Handle",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=handles&schematic=columbia-long-extendable-handle"
  },
  "CLT24": {
    "schematicId": "columbia-cam-lock-tube",
    "brand": "Columbia Tools",
    "category": "Compound Tubes",
    "title": "Cam Lock Tube",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=compound-tubes&schematic=columbia-cam-lock-tube"
  },
  "CLT32": {
    "schematicId": "columbia-cam-lock-tube",
    "brand": "Columbia Tools",
    "category": "Compound Tubes",
    "title": "Cam Lock Tube",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=compound-tubes&schematic=columbia-cam-lock-tube"
  },
  "CLT42": {
    "schematicId": "columbia-cam-lock-tube",
    "brand": "Columbia Tools",
    "category": "Compound Tubes",
    "title": "Cam Lock Tube",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=compound-tubes&schematic=columbia-cam-lock-tube"
  },
  "CLT55": {
    "schematicId": "columbia-cam-lock-tube",
    "brand": "Columbia Tools",
    "category": "Compound Tubes",
    "title": "Cam Lock Tube",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=compound-tubes&schematic=columbia-cam-lock-tube"
  },
  "CMH": {
    "schematicId": "columbia-closet-monster-flat-box-handle",
    "brand": "Columbia Tools",
    "category": "Handles",
    "title": "Closet Monster Flat Box Handle",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=handles&schematic=columbia-closet-monster-flat-box-handle"
  },
  "CMT24": {
    "schematicId": "columbia-compound-tube",
    "brand": "Columbia Tools",
    "category": "Compound Tubes",
    "title": "Compound Tube",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=compound-tubes&schematic=columbia-compound-tube"
  },
  "CMT32": {
    "schematicId": "columbia-compound-tube",
    "brand": "Columbia Tools",
    "category": "Compound Tubes",
    "title": "Compound Tube",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=compound-tubes&schematic=columbia-compound-tube"
  },
  "CMT42": {
    "schematicId": "columbia-compound-tube",
    "brand": "Columbia Tools",
    "category": "Compound Tubes",
    "title": "Compound Tube",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=compound-tubes&schematic=columbia-compound-tube"
  },
  "CMT55": {
    "schematicId": "columbia-compound-tube",
    "brand": "Columbia Tools",
    "category": "Compound Tubes",
    "title": "Compound Tube",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=compound-tubes&schematic=columbia-compound-tube"
  },
  "COBCR": {
    "schematicId": "columbia-standard-outside-corner-roller",
    "brand": "Columbia Tools",
    "category": "Corner Rollers",
    "title": "Standard Outside Corner Roller",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-rollers&schematic=columbia-standard-outside-corner-roller"
  },
  "COL-180-GRIP-FLAT-BOX-HANDLE": {
    "schematicId": "columbia-flat-box-handle",
    "brand": "Columbia Tools",
    "category": "Handles",
    "title": "Flat Box Handle",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=handles&schematic=columbia-flat-box-handle"
  },
  "COL-ANGLE-HEAD": {
    "schematicId": "columbia-angle-head",
    "brand": "Columbia Tools",
    "category": "Angleheads",
    "title": "Angle Head",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=angleheads&schematic=columbia-angle-head"
  },
  "COL-AUTOMATIC-FAT-BOY-BOX": {
    "schematicId": "columbia-fat-boy-box",
    "brand": "Columbia Tools",
    "category": "Finishing Boxes",
    "title": "Fat Boy Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=finishing-boxes&schematic=columbia-fat-boy-box"
  },
  "COL-AUTOMATIC-FLAT-BOX": {
    "schematicId": "columbia-automatic-flat-box",
    "brand": "Columbia Tools",
    "category": "Finishing Boxes",
    "title": "Automatic Flat Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=finishing-boxes&schematic=columbia-automatic-flat-box"
  },
  "COL-BOX-FILLER": {
    "schematicId": "columbia-box-filler",
    "brand": "Columbia Tools",
    "category": "Pumps",
    "title": "Box Filler",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=pumps&schematic=columbia-box-filler"
  },
  "COL-CAM-LOCK-TUBE": {
    "schematicId": "columbia-cam-lock-tube",
    "brand": "Columbia Tools",
    "category": "Compound Tubes",
    "title": "Cam Lock Tube",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=compound-tubes&schematic=columbia-cam-lock-tube"
  },
  "COL-COMBO-FLUSHER": {
    "schematicId": "columbia-combo-flusher",
    "brand": "Columbia Tools",
    "category": "Corner Flushers",
    "title": "Combo Flusher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-flushers&schematic=columbia-combo-flusher"
  },
  "COL-COMPOUND-TUBE": {
    "schematicId": "columbia-compound-tube",
    "brand": "Columbia Tools",
    "category": "Compound Tubes",
    "title": "Compound Tube",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=compound-tubes&schematic=columbia-compound-tube"
  },
  "COL-DIRECT-FLUSHER": {
    "schematicId": "columbia-direct-corner-flusher",
    "brand": "Columbia Tools",
    "category": "Corner Flushers",
    "title": "Direct Corner Flusher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-flushers&schematic=columbia-direct-corner-flusher"
  },
  "COL-FLAT-FINISHER-BOX": {
    "schematicId": "columbia-flat-box",
    "brand": "Columbia Tools",
    "category": "Finishing Boxes",
    "title": "Flat Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=finishing-boxes&schematic=columbia-flat-box"
  },
  "COL-GOOSENECK": {
    "schematicId": "columbia-gooseneck-adapter",
    "brand": "Columbia Tools",
    "category": "Pumps",
    "title": "Gooseneck Adapter",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=pumps&schematic=columbia-gooseneck-adapter"
  },
  "COL-ONE-HANDLE": {
    "schematicId": "columbia-one",
    "brand": "Columbia Tools",
    "category": "Handles",
    "title": "Columbia One",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=handles&schematic=columbia-one"
  },
  "COL-PREDATOR-MATRIX-HANDLE": {
    "schematicId": "columbia-matrix",
    "brand": "Columbia Tools",
    "category": "Handles",
    "title": "Predator Matrix Handle",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=handles&schematic=columbia-matrix"
  },
  "COL-STANDARD-FLUSHER": {
    "schematicId": "columbia-standard-corner-flusher",
    "brand": "Columbia Tools",
    "category": "Corner Flushers",
    "title": "Standard Corner Flusher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-flushers&schematic=columbia-standard-corner-flusher"
  },
  "COL-THROTTLE-CORNER-FLUSHER-BOX": {
    "schematicId": "columbia-throttle-box",
    "brand": "Columbia Tools",
    "category": "Corner Boxes",
    "title": "Throttle Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-boxes&schematic=columbia-throttle-box"
  },
  "CR": {
    "schematicId": "columbia-inside-corner-roller",
    "brand": "Columbia Tools",
    "category": "Corner Rollers",
    "title": "Inside Corner Roller",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=corner-rollers&schematic=columbia-inside-corner-roller"
  },
  "DSS1422US": {
    "schematicId": "dura-stilts-dura-iii",
    "brand": "Dura-Stilts",
    "category": "Stilts",
    "title": "DURA III",
    "page": 1,
    "variant": null,
    "url": "/parts?schematic_brand=dura-stilts&schematic_category=stilts&schematic=dura-stilts-dura-iii&page=1"
  },
  "DSS1830US": {
    "schematicId": "dura-stilts-dura-iii",
    "brand": "Dura-Stilts",
    "category": "Stilts",
    "title": "DURA III",
    "page": 2,
    "variant": null,
    "url": "/parts?schematic_brand=dura-stilts&schematic_category=stilts&schematic=dura-stilts-dura-iii&page=2"
  },
  "DSS2440US": {
    "schematicId": "dura-stilts-dura-iii",
    "brand": "Dura-Stilts",
    "category": "Stilts",
    "title": "DURA III",
    "page": 3,
    "variant": null,
    "url": "/parts?schematic_brand=dura-stilts&schematic_category=stilts&schematic=dura-stilts-dura-iii&page=3"
  },
  "DSS3864US": {
    "schematicId": "dura-stilts-dura-iii",
    "brand": "Dura-Stilts",
    "category": "Stilts",
    "title": "DURA III",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=dura-stilts&schematic_category=stilts&schematic=dura-stilts-dura-iii"
  },
  "DS-DURA-III": {
    "schematicId": "dura-stilts-dura-iii",
    "brand": "Dura-Stilts",
    "category": "Stilts",
    "title": "DURA III",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=dura-stilts&schematic_category=stilts&schematic=dura-stilts-dura-iii"
  },
  "EHC07": {
    "schematicId": "tapetech-maxxbox-ehc",
    "brand": "TapeTech",
    "category": "Finishing Boxes",
    "title": "MaxxBox® High Capacity Finishing Box",
    "page": 1,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=finishing-boxes&schematic=tapetech-maxxbox-ehc&page=1"
  },
  "EHC10": {
    "schematicId": "tapetech-maxxbox-ehc",
    "brand": "TapeTech",
    "category": "Finishing Boxes",
    "title": "MaxxBox® High Capacity Finishing Box",
    "page": 2,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=finishing-boxes&schematic=tapetech-maxxbox-ehc&page=2"
  },
  "EHC12": {
    "schematicId": "tapetech-maxxbox-ehc",
    "brand": "TapeTech",
    "category": "Finishing Boxes",
    "title": "MaxxBox® High Capacity Finishing Box",
    "page": 3,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=finishing-boxes&schematic=tapetech-maxxbox-ehc&page=3"
  },
  "EZ07TT": {
    "schematicId": "tapetech-easyclean-finishing-box",
    "brand": "TapeTech",
    "category": "Finishing Boxes",
    "title": "EasyClean® Finishing Box",
    "page": 1,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=finishing-boxes&schematic=tapetech-easyclean-finishing-box&page=1"
  },
  "EZ10TT": {
    "schematicId": "tapetech-easyclean-finishing-box",
    "brand": "TapeTech",
    "category": "Finishing Boxes",
    "title": "EasyClean® Finishing Box",
    "page": 2,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=finishing-boxes&schematic=tapetech-easyclean-finishing-box&page=2"
  },
  "EZ12TT": {
    "schematicId": "tapetech-easyclean-finishing-box",
    "brand": "TapeTech",
    "category": "Finishing Boxes",
    "title": "EasyClean® Finishing Box",
    "page": 3,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=finishing-boxes&schematic=tapetech-easyclean-finishing-box&page=3"
  },
  "EZ15TT": {
    "schematicId": "tapetech-easyclean-finishing-box",
    "brand": "TapeTech",
    "category": "Finishing Boxes",
    "title": "EasyClean® Finishing Box",
    "page": 4,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=finishing-boxes&schematic=tapetech-easyclean-finishing-box&page=4"
  },
  "GN": {
    "schematicId": "columbia-gooseneck-adapter",
    "brand": "Columbia Tools",
    "category": "Pumps",
    "title": "Gooseneck Adapter",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=pumps&schematic=columbia-gooseneck-adapter"
  },
  "HMP": {
    "schematicId": "columbia-mud-pump",
    "brand": "Columbia Tools",
    "category": "Pumps",
    "title": "Mud Pump",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=pumps&schematic=columbia-mud-pump"
  },
  "ICA2-1": {
    "schematicId": "columbia-inside-corner-applicator",
    "brand": "Columbia Tools",
    "category": "Applicators",
    "title": "Inside Corner Applicator",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=applicators&schematic=columbia-inside-corner-applicator"
  },
  "ICA4-1": {
    "schematicId": "columbia-inside-corner-applicator",
    "brand": "Columbia Tools",
    "category": "Applicators",
    "title": "Inside Corner Applicator",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=applicators&schematic=columbia-inside-corner-applicator"
  },
  "ICATW": {
    "schematicId": "columbia-2-way-internal-corner",
    "brand": "Columbia Tools",
    "category": "Applicators",
    "title": "2-Way Internal Corner Applicator",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=applicators&schematic=columbia-2-way-internal-corner"
  },
  "PAHC07": {
    "schematicId": "tapetech-power-assist-maxxbox",
    "brand": "TapeTech",
    "category": "Finishing Boxes",
    "title": "Power Assist® MaxxBox® Finishing Box",
    "page": 1,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=finishing-boxes&schematic=tapetech-power-assist-maxxbox&page=1"
  },
  "PAHC10": {
    "schematicId": "tapetech-power-assist-maxxbox",
    "brand": "TapeTech",
    "category": "Finishing Boxes",
    "title": "Power Assist® MaxxBox® Finishing Box",
    "page": 2,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=finishing-boxes&schematic=tapetech-power-assist-maxxbox&page=2"
  },
  "PAHC12": {
    "schematicId": "tapetech-power-assist-maxxbox",
    "brand": "TapeTech",
    "category": "Finishing Boxes",
    "title": "Power Assist® MaxxBox® Finishing Box",
    "page": 3,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=finishing-boxes&schematic=tapetech-power-assist-maxxbox&page=3"
  },
  "PMH": {
    "schematicId": "columbia-matrix",
    "brand": "Columbia Tools",
    "category": "Handles",
    "title": "Predator Matrix Handle",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=handles&schematic=columbia-matrix"
  },
  "PMHL": {
    "schematicId": "columbia-matrix",
    "brand": "Columbia Tools",
    "category": "Handles",
    "title": "Predator Matrix Handle",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=handles&schematic=columbia-matrix"
  },
  "PMHS": {
    "schematicId": "columbia-matrix",
    "brand": "Columbia Tools",
    "category": "Handles",
    "title": "Predator Matrix Handle",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=handles&schematic=columbia-matrix"
  },
  "PT-10FB": {
    "schematicId": "platinum-flat-box",
    "brand": "Platinum Drywall Tools",
    "category": "Finishing Boxes",
    "title": "Flat Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=platinum&schematic_category=finishing-boxes&schematic=platinum-flat-box"
  },
  "PT-12FB": {
    "schematicId": "platinum-flat-box",
    "brand": "Platinum Drywall Tools",
    "category": "Finishing Boxes",
    "title": "Flat Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=platinum&schematic_category=finishing-boxes&schematic=platinum-flat-box"
  },
  "PT-14FB": {
    "schematicId": "platinum-flat-box",
    "brand": "Platinum Drywall Tools",
    "category": "Finishing Boxes",
    "title": "Flat Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=platinum&schematic_category=finishing-boxes&schematic=platinum-flat-box"
  },
  "PT-3CF": {
    "schematicId": "platinum-corner-finisher",
    "brand": "Platinum Drywall Tools",
    "category": "Corner Finishers",
    "title": "Corner Finisher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=platinum&schematic_category=corner-finishers&schematic=platinum-corner-finisher"
  },
  "PT-8FB": {
    "schematicId": "platinum-flat-box",
    "brand": "Platinum Drywall Tools",
    "category": "Finishing Boxes",
    "title": "Flat Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=platinum&schematic_category=finishing-boxes&schematic=platinum-flat-box"
  },
  "PT-CF": {
    "schematicId": "platinum-corner-finisher",
    "brand": "Platinum Drywall Tools",
    "category": "Corner Finishers",
    "title": "Corner Finisher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=platinum&schematic_category=corner-finishers&schematic=platinum-corner-finisher"
  },
  "PT-CF2.5": {
    "schematicId": "platinum-corner-finisher",
    "brand": "Platinum Drywall Tools",
    "category": "Corner Finishers",
    "title": "Corner Finisher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=platinum&schematic_category=corner-finishers&schematic=platinum-corner-finisher"
  },
  "PT-CF3.5": {
    "schematicId": "platinum-corner-finisher",
    "brand": "Platinum Drywall Tools",
    "category": "Corner Finishers",
    "title": "Corner Finisher",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=platinum&schematic_category=corner-finishers&schematic=platinum-corner-finisher"
  },
  "PT-CP": {
    "schematicId": "platinum-compound-pump",
    "brand": "Platinum Drywall Tools",
    "category": "Pumps",
    "title": "Compound Pump",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=platinum&schematic_category=pumps&schematic=platinum-compound-pump"
  },
  "PT-CRH50": {
    "schematicId": "platinum-corner-roller-handle",
    "brand": "Platinum Drywall Tools",
    "category": "Handles",
    "title": "Corner Roller Handle",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=platinum&schematic_category=handles&schematic=platinum-corner-roller-handle"
  },
  "PT-FB": {
    "schematicId": "platinum-flat-box",
    "brand": "Platinum Drywall Tools",
    "category": "Finishing Boxes",
    "title": "Flat Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=platinum&schematic_category=finishing-boxes&schematic=platinum-flat-box"
  },
  "PT-OCR": {
    "schematicId": "platinum-outside-corner-roller",
    "brand": "Platinum Drywall Tools",
    "category": "Corner Rollers",
    "title": "Outside Corner Roller",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=platinum&schematic_category=corner-rollers&schematic=platinum-outside-corner-roller"
  },
  "C1PTAPER": {
    "schematicId": "columbia-predator-taper",
    "brand": "Columbia Tools",
    "category": "Automatic Tapers",
    "title": "Predator Taper",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=automatic-tapers&schematic=columbia-predator-taper"
  },
  "PTAPER": {
    "schematicId": "columbia-predator-taper",
    "brand": "Columbia Tools",
    "category": "Automatic Tapers",
    "title": "Predator Taper",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=automatic-tapers&schematic=columbia-predator-taper"
  },
  "QB06-QSX": {
    "schematicId": "tapetech-quickbox-qsx",
    "brand": "TapeTech",
    "category": "Finishing Boxes",
    "title": "QuickBox® QSX Finishing Box",
    "page": 1,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=finishing-boxes&schematic=tapetech-quickbox-qsx&page=1"
  },
  "QB08-QSX": {
    "schematicId": "tapetech-quickbox-qsx",
    "brand": "TapeTech",
    "category": "Finishing Boxes",
    "title": "QuickBox® QSX Finishing Box",
    "page": 2,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=finishing-boxes&schematic=tapetech-quickbox-qsx&page=2"
  },
  "S1-A-1624": {
    "schematicId": "surpro-s1",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S1",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s1"
  },
  "S1-A-2030": {
    "schematicId": "surpro-s1",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S1",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s1"
  },
  "S1-A-2640": {
    "schematicId": "surpro-s1",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S1",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s1"
  },
  "S1-M-1624": {
    "schematicId": "surpro-s1",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S1",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s1"
  },
  "S1-M-2030": {
    "schematicId": "surpro-s1",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S1",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s1"
  },
  "S1-M-2640": {
    "schematicId": "surpro-s1",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S1",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s1"
  },
  "S1X-A-2131": {
    "schematicId": "surpro-s1x",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S1X",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s1x"
  },
  "S1X-A-2640": {
    "schematicId": "surpro-s1x",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S1X",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s1x"
  },
  "S1X-M-2131": {
    "schematicId": "surpro-s1x",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S1X",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s1x"
  },
  "S1X-M-2640": {
    "schematicId": "surpro-s1x",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S1X",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s1x"
  },
  "S2-A-1624": {
    "schematicId": "surpro-s2",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S2",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s2"
  },
  "S2-A-2030": {
    "schematicId": "surpro-s2",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S2",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s2"
  },
  "S2-A-2640": {
    "schematicId": "surpro-s2",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S2",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s2"
  },
  "S2-M-1624": {
    "schematicId": "surpro-s2",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S2",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s2"
  },
  "S2-M-2030": {
    "schematicId": "surpro-s2",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S2",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s2"
  },
  "S2-M-2640": {
    "schematicId": "surpro-s2",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S2",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s2"
  },
  "S2X-A-2640": {
    "schematicId": "surpro-s2x",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S2X",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s2x"
  },
  "S2X-A-3852": {
    "schematicId": "surpro-s2x",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S2X",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s2x"
  },
  "S2X-M-2131": {
    "schematicId": "surpro-s2x",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S2X",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s2x"
  },
  "S2X-M-2640": {
    "schematicId": "surpro-s2x",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S2X",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s2x"
  },
  "SAT": {
    "schematicId": "columbia-semi-automatic-taper",
    "brand": "Columbia Tools",
    "category": "Semi-Automatic Tapers",
    "title": "Semi-Automatic Taper",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=semi-automatic-tapers&schematic=columbia-semi-automatic-taper"
  },
  "SP-S1-A": {
    "schematicId": "surpro-s1",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S1",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s1"
  },
  "SP-S1-M": {
    "schematicId": "surpro-s1",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S1",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s1"
  },
  "SP-S1X-A": {
    "schematicId": "surpro-s1x",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S1X",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s1x"
  },
  "SP-S1X-M": {
    "schematicId": "surpro-s1x",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S1X",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s1x"
  },
  "SP-S2-A": {
    "schematicId": "surpro-s2",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S2",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s2"
  },
  "SP-S2-M": {
    "schematicId": "surpro-s2",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S2",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s2"
  },
  "SP-S2X-A": {
    "schematicId": "surpro-s2x",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S2X",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s2x"
  },
  "SP-S2X-M": {
    "schematicId": "surpro-s2x",
    "brand": "SurPro",
    "category": "Stilts",
    "title": "S2X",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=sur-pro&schematic_category=stilts&schematic=surpro-s2x"
  },
  "TBBF": {
    "schematicId": "columbia-box-filler",
    "brand": "Columbia Tools",
    "category": "Pumps",
    "title": "Box Filler",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=pumps&schematic=columbia-box-filler"
  },
  "TBGN": {
    "schematicId": "columbia-gooseneck-adapter",
    "brand": "Columbia Tools",
    "category": "Pumps",
    "title": "Gooseneck Adapter",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=pumps&schematic=columbia-gooseneck-adapter"
  },
  "TBMP": {
    "schematicId": "columbia-tall-boy-mud-pump",
    "brand": "Columbia Tools",
    "category": "Pumps",
    "title": "Tall Boy Mud Pump",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=columbia&schematic_category=pumps&schematic=columbia-tall-boy-mud-pump"
  },
  "TT-EASYCLEAN-FINISHING-BOX": {
    "schematicId": "tapetech-easyclean-finishing-box",
    "brand": "TapeTech",
    "category": "Finishing Boxes",
    "title": "EasyClean® Finishing Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=finishing-boxes&schematic=tapetech-easyclean-finishing-box"
  },
  "TT-EASYFINISH-BOX-HANDLE": {
    "schematicId": "tapetech-81xxtt",
    "brand": "TapeTech",
    "category": "Handles",
    "title": "TapeTech EasyFinish™ Box Handle Assemblies (81XXTT)",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=handles&schematic=tapetech-81xxtt"
  },
  "TT-FLAT-BOX-HANDLE": {
    "schematicId": "tapetech-80xxtt",
    "brand": "TapeTech",
    "category": "Handles",
    "title": "TapeTech Finishing Box Handle Assemblies (80XXTT)",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=handles&schematic=tapetech-80xxtt"
  },
  "TT-MAXXBOX-HIGH-CAPACITY-FINISHING-BOX": {
    "schematicId": "tapetech-maxxbox-ehc",
    "brand": "TapeTech",
    "category": "Finishing Boxes",
    "title": "MaxxBox® High Capacity Finishing Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=finishing-boxes&schematic=tapetech-maxxbox-ehc"
  },
  "TT-POWER-ASSIST-MAXXBOX-FINISHING-BOX": {
    "schematicId": "tapetech-power-assist-maxxbox",
    "brand": "TapeTech",
    "category": "Finishing Boxes",
    "title": "Power Assist® MaxxBox® Finishing Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=finishing-boxes&schematic=tapetech-power-assist-maxxbox"
  },
  "TT-QUICKBOX-QSX-FINISHING-BOX": {
    "schematicId": "tapetech-quickbox-qsx",
    "brand": "TapeTech",
    "category": "Finishing Boxes",
    "title": "QuickBox® QSX Finishing Box",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=finishing-boxes&schematic=tapetech-quickbox-qsx"
  },
  "XHTT": {
    "schematicId": "tapetech-xhtt",
    "brand": "TapeTech",
    "category": "Handles",
    "title": "TapeTech Support Handle - Extension",
    "page": null,
    "variant": null,
    "url": "/parts?schematic_brand=tape-tech&schematic_category=handles&schematic=tapetech-xhtt"
  }
};

