<?php
/**
 * Exact TapeTech replacement-part names sourced from manufacturer schematic legends.
 * Used only as a presentation fallback for unresolved identifier-only titles.
 *
 * @package drywall-toolbox
 */

defined( 'ABSPATH' ) || exit;

if ( ! defined( 'DTB_TAPETECH_PART_NAME_MAP' ) ) {
	define(
		'DTB_TAPETECH_PART_NAME_MAP',
		json_decode(
<<<'MAP'
{
  "tapetech-17tt": {
    "059025": {
      "name": "Cotter Pin. 5/64 X 1/2 S.S",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "059143": {
      "name": "Cotter Pin 1/16 X 1/2 SST.",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "150003F": {
      "name": "Coupling",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "150004F": {
      "name": "Pin, Swivel Coupling",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "150009": {
      "name": "Swivel Axle",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "151042": {
      "name": "Handle Grip",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "154007": {
      "name": "Swivel Ass'Y",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "164348": {
      "name": "Corner Roller Handle Assembly, Sold",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "170002": {
      "name": "Block",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "170003": {
      "name": "Axle",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "171005": {
      "name": "Universal Roller",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "176001": {
      "name": "Bracket, No Logo, Serialized",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "179004": {
      "name": "6-32 X 3/16 Hex Soc Setscrew Cup Pt 18-8",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "179006": {
      "name": "#10 Medium Lockwasher 18-8 S.S.",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "179007": {
      "name": "#10 Flat Washer, 18-8 S.S.",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "179008": {
      "name": "5/16 Flat Washer",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "179009": {
      "name": "5L10-Fk Type 6 Nyliner",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "179010": {
      "name": ".312 Ext. Retainer \"E\" Ring, 18-8 S.S.",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "359005": {
      "name": "Screw: 6-32 X 1/4 Bind Hd.",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    },
    "359046": {
      "name": "Nut, Hex 10-32",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "17TT_SCH.pdf",
      "page": 2
    }
  },
  "tapetech-quickbox-qsx": {
    "QB8001": {
      "name": "Shell",
      "source": "manufacturer_quickbox_cross_size_legend",
      "document": "QB06-QSX_SCH.pdf; QB08-QSX_SCH.pdf",
      "page": 2
    },
    "QB8002": {
      "name": "Pressure Plate",
      "source": "manufacturer_quickbox_cross_size_legend",
      "document": "QB06-QSX_SCH.pdf; QB08-QSX_SCH.pdf",
      "page": 2
    },
    "QB8004": {
      "name": "Blade Holder",
      "source": "manufacturer_quickbox_cross_size_legend",
      "document": "QB06-QSX_SCH.pdf; QB08-QSX_SCH.pdf",
      "page": 2
    },
    "149029 TYP": {
      "name": "Washer, Nas620C 1/4 L, Sst",
      "source": "manufacturer_parts_legend_exact_mpn_with_typical_note",
      "document": "QB06-QSX_SCH.pdf",
      "page": 2
    },
    "210059 INSTALL W LOCTITE 425": {
      "name": "Shoulder Screw",
      "source": "manufacturer_parts_legend_exact_mpn_with_installation_note",
      "document": "QB06-QSX_SCH.pdf",
      "page": 2
    }
  },
  "tapetech-90t": {
    "709034": {
      "name": "O'Ring 568-210 Buna",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "709043": {
      "name": "#63 \"S\" Hook 18-8 S.S.",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "704040": {
      "name": "Filler Tube, Assy.",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    },
    "700042": {
      "name": "Lanyard",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    }
  },
  "tapetech-80xxtt": {
    "809025": {
      "name": "Slotted Spring Pin 1/8 X 3/4 Sst.",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "804234": {
      "name": "Connector Assy. 34\"",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "800134G": {
      "name": "34\" Tubing",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "702031F": {
      "name": "Handle Ball",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "059037": {
      "name": "Screw 4-40 X 1/4 Bind Hd. S.S",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "800027": {
      "name": "Connector, Short",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "808015F": {
      "name": "Hinge Assy",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "809012": {
      "name": "8-32 X 3/8 Hex Socket Capscrew 18-8 S.S.",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "809017": {
      "name": "#8 Reg. Spring Helical Lockwasher, Sst.",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "800008": {
      "name": "Pivot Arm",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "059143": {
      "name": "Cotter Pin 1/16 X 1/2 SST.",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "800021F": {
      "name": "Pin",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "059012": {
      "name": "Screw 6-32 X 3/8 Fil. Hd. S.S.",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "059260": {
      "name": "Nut 8-32 Hex. H.D. S.S",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "809004": {
      "name": "8-32 x 3/4 Hex Soc Set Screw",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "800018F": {
      "name": "Connector Plate, Notched",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "800016": {
      "name": "Quadrant",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "809024": {
      "name": "Stscrew 1/4-28X1/4",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "609012": {
      "name": "Stopnut 4-40 S.S",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "809011": {
      "name": "Thumbscrew 5/16 - 18 X 3/4 Dog Point",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "804003F": {
      "name": "Grip Assembly",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "804242": {
      "name": "Connector Assy. 42\"",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "800142G": {
      "name": "42\" Tubing",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "804254": {
      "name": "Connector Assy. 54\"",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "800154G": {
      "name": "54\" Tubing",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "804272": {
      "name": "Connector Assy. 72\"",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    },
    "800172G": {
      "name": "72\" Tubing",
      "source": "manufacturer_parts_legend",
      "document": "80TT__80TT Flat Box Handle.pdf",
      "page": 2
    }
  },
  "tapetech-81xxtt": {
    "800021F": {
      "name": "Pin",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "809017": {
      "name": "#8 Reg. Spring Helical Lockwasher, Sst.",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "809012": {
      "name": "8-32 X 3/8 Hex Socket Capscrew 18-8 S.S.",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "059012": {
      "name": "Screw 6-32 X 3/8 Fil. Hd. S.S.",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "800008": {
      "name": "Pivot Arm",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "059143": {
      "name": "Cotter Pin 1/16 X 1/2 SST.",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "808015F": {
      "name": "Hinge Assy",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "059217": {
      "name": "Screw 4-40 X 3/8 Bind. Hd. S.S",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "810027": {
      "name": "Short Connector",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "059260": {
      "name": "Nut 8-32 Hex. H.D. S.S",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "809004": {
      "name": "8-32 x 3/4 Hex Soc Set Screw",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "800018F": {
      "name": "Connector Plate, Notched",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "800016": {
      "name": "Quadrant",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "809024": {
      "name": "Stscrew 1/4-28X1/4",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "810029": {
      "name": "Connector Coupling",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "810028": {
      "name": "Swivel Axle",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "609012": {
      "name": "Stopnut 4-40 S.S",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "818134G": {
      "name": "34\" Curved Handle Tube, Gold",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "702031F": {
      "name": "Handle Ball",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "814234": {
      "name": "34\" Connector Assy",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "809025": {
      "name": "Slotted Spring Pin 1/8 X 3/4 Sst.",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "809011": {
      "name": "Thumbscrew 5/16 - 18 X 3/4 Dog Point",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "804003F": {
      "name": "Grip Assembly",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "818142G": {
      "name": "42\" Curved Handle Tube, Gold",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "814242": {
      "name": "42\" Connector Assy",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "818154G": {
      "name": "54\" Curved Handle Tube, Gold",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "814254": {
      "name": "54\" Connector Assy",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "818172G": {
      "name": "72\" Curved Handle Tube, Gold",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    },
    "814272": {
      "name": "72\" Connector Assy",
      "source": "manufacturer_parts_legend",
      "document": "81TT__81TT EasyFinish Flat Box Handle.pdf",
      "page": 2
    }
  },
  "tapetech-maxxbox-ehc": {
    "059038": {
      "name": "Lockwasher 4 Med. Spring",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "059161": {
      "name": "Screw 4-40 X 3/8 Fil. Hd. S.S",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "202022": {
      "name": "Repair Clip",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    },
    "209006": {
      "name": "Skid Cover",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    },
    "059015": {
      "name": "Screw 6-32 X 1/4 Fil. Hd. S.S.",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "059120": {
      "name": "Axle, Drive Dog",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "059020": {
      "name": "Screw 6-32 X 3/8 Bind Hd.",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "059016": {
      "name": "Lockwasher, #6 Medium Spring",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "202020": {
      "name": "Spring Anchor",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    },
    "059029": {
      "name": "Screw 6-32 X 5/8 Fl. Hd. S.S",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "209042": {
      "name": "#10 Brass Washer",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "209047": {
      "name": "Bearing Nyliner",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    },
    "809006": {
      "name": "Washer:#14 Brass",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "202036": {
      "name": "Shoulder Screw",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    },
    "213051": {
      "name": "Box Wheel, Side Guide",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    },
    "209148": {
      "name": "Bearing Nyliner",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    },
    "202044F": {
      "name": "Spring",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    },
    "339073": {
      "name": "10-24 X 1 1/4 Sl. Fillister Hd.Screw",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    },
    "209030": {
      "name": "Wing Nut: 10-24",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "202028": {
      "name": "Threaded Washer",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    },
    "209048": {
      "name": "Screw, 4-40 X 1/8 Bind. Hd. S.S.",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "209017": {
      "name": "10-24 Locknut 18-18 S.S.",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    },
    "209012": {
      "name": "Screw 4-40 X 1/4 Fillister Head 18-8 S.S",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    },
    "209058": {
      "name": "6-32 Brass Nut",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "209016": {
      "name": "Screw 4-40 X 7/32 Bind Hd.",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    },
    "206003": {
      "name": "Dial Assy.",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    },
    "210059": {
      "name": "Shoulder Screw",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    },
    "059102": {
      "name": "Screw 4-40 X .225/.235 Fl.Hd.SST.",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "210073": {
      "name": "Shoulder Screw",
      "source": "canonical_exact_tapetech_schematic_part_source",
      "document": "",
      "page": null
    },
    "210024F": {
      "name": "7\" Wiper",
      "source": "manufacturer_parts_legend",
      "document": "https://tapetech.com/wp-content/uploads/2022/07/EHC07_SCH.pdf",
      "page": 2
    },
    "240123G": {
      "name": "7\" Side Plate, Right, High Cap, Gold",
      "source": "manufacturer_parts_legend",
      "document": "https://tapetech.com/wp-content/uploads/2022/07/EHC07_SCH.pdf",
      "page": 2
    },
    "210031G": {
      "name": "7\" Bottom Plate",
      "source": "manufacturer_parts_legend",
      "document": "https://tapetech.com/wp-content/uploads/2022/07/EHC07_SCH.pdf",
      "page": 2
    },
    "210096": {
      "name": "Seal, 7\"",
      "source": "manufacturer_parts_legend",
      "document": "https://tapetech.com/wp-content/uploads/2022/07/EHC07_SCH.pdf",
      "page": 2
    },
    "240050G": {
      "name": "7\" Power Assist Pivot Retainer, Anodized",
      "source": "manufacturer_parts_legend",
      "document": "https://tapetech.com/wp-content/uploads/2022/07/EHC07_SCH.pdf",
      "page": 2
    },
    "215045G": {
      "name": "Axle, 7\" Maxx, EasyRoll Wheels",
      "source": "manufacturer_parts_legend",
      "document": "https://tapetech.com/wp-content/uploads/2022/07/EHC07_SCH.pdf",
      "page": 2
    },
    "210097": {
      "name": "Seal Plate, 7\"",
      "source": "manufacturer_parts_legend",
      "document": "https://tapetech.com/wp-content/uploads/2022/07/EHC07_SCH.pdf",
      "page": 2
    },
    "240009G": {
      "name": "7\" Pivot Axle",
      "source": "manufacturer_parts_legend",
      "document": "https://tapetech.com/wp-content/uploads/2022/07/EHC07_SCH.pdf",
      "page": 2
    },
    "210027G": {
      "name": "7\" Pressure Plate, Universal",
      "source": "manufacturer_parts_legend",
      "document": "https://tapetech.com/wp-content/uploads/2022/07/EHC07_SCH.pdf",
      "page": 2
    },
    "200001": {
      "name": "Blade, S.S. 7\"",
      "source": "manufacturer_parts_legend",
      "document": "https://tapetech.com/wp-content/uploads/2022/07/EHC07_SCH.pdf",
      "page": 2
    },
    "210071": {
      "name": "Spacer Rod",
      "source": "manufacturer_parts_legend",
      "document": "https://tapetech.com/wp-content/uploads/2022/07/EHC07_SCH.pdf",
      "page": 2
    },
    "240125G": {
      "name": "7\" Side Plate, Left, High Cap, Gold",
      "source": "manufacturer_parts_legend",
      "document": "https://tapetech.com/wp-content/uploads/2022/07/EHC07_SCH.pdf",
      "page": 2
    },
    "204002": {
      "name": "Blade Holder Assy.",
      "source": "manufacturer_parts_legend",
      "document": "https://tapetech.com/wp-content/uploads/2022/07/EHC07_SCH.pdf",
      "page": 2
    }
  },
  "tapetech-88tte": {
    "219080": {
      "name": "Screw, 6-32 X 5/8 Binder hd 18-8 SS",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "191007": {
      "name": "Rod",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "889027": {
      "name": "Lockwasher, Special",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "882002": {
      "name": "Profile Extrusion",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "882001G": {
      "name": "Exterior Tube, TapeTech",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "880042": {
      "name": "Rubber Grip Handle",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "191006": {
      "name": "Pin",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "882039": {
      "name": "Spring Housing",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "059127": {
      "name": "Screw 8-32 X 5/8 Truss Hd. S.S",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "199010": {
      "name": "8-32 X 3/8 Set Screw Fl. Point Hex. Soc.",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "199011": {
      "name": "Hex Nut 8-32, Small Pat. 1/4 Acr. Fl. Ss",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "889062": {
      "name": "10-32 x 3/4 Hex Soc Cap Scr, SST",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "880006F": {
      "name": "Master Link",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "059018": {
      "name": "Stopnut 6-32 Thin Pat.",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "191001": {
      "name": "Lever",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "499023": {
      "name": "4‐40 X 3/16 Flat Head Screw 18‐8",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "889057": {
      "name": "5/32 X 7/8 Spring Pin. 18‐8 S.S.",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "059037": {
      "name": "Screw 4-40 X 1/4 Bind Hd. S.S",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "883011": {
      "name": "Handle Bracket Lever",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "880053": {
      "name": "Lock Block",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "883003": {
      "name": "Handle Bracket",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "882013": {
      "name": "Locking Pin",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "883014": {
      "name": "Lifter",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "889017": {
      "name": "Conical Spring",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "",
      "page": null
    },
    "190036": {
      "name": "Pin",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "190033": {
      "name": "Adjuster",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "882016": {
      "name": "Guide Plug",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "889015": {
      "name": "6-32 X 3/8 Hex Soc Capscrew 18-8 S.S.",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "880004": {
      "name": "Rear Brake Lever Bracket",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "881005": {
      "name": "Rear Brake Lever",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    },
    "889016": {
      "name": "1/4 X 1-1/4 Spring Pin, 18-8 S.S.",
      "source": "existing_manufacturer_parts_matrix_description",
      "document": "",
      "page": null
    }
  },
  "tapetech-45tt": {
    "059091": {
      "name": "Screw 6-32 X 1/2 Slotted Fil. Hd., S.S.",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "402002F": {
      "name": "4800Spring Retainer",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "409010": {
      "name": "Spring",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "402012": {
      "name": "Ball Retainer",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "402017F": {
      "name": "Center Clip, Short",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "059084": {
      "name": "Setscrew",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "456001": {
      "name": "3\" Cf Head, W/ Serial#, No Logo",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "450005": {
      "name": "Blade Tension Spring S.S.",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "450021": {
      "name": "Blade Tension Spring S.S.",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "450017": {
      "name": "3\" CF Frame, Left, SST",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "409013": {
      "name": "Setscrw 4-40 X 1/8   Soc Hd Cup Pt S.S.",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "402019": {
      "name": "Frame Stop",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "059057": {
      "name": "Screw 4-40 x 3/16 Bind Hd. S.S",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "404014F": {
      "name": "Center Clip Assembly",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "450009F": {
      "name": "Blade, Carbide, 3\" C.F.",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "409011": {
      "name": "Skid",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "402006": {
      "name": "Insert Socket",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "359005": {
      "name": "Screw: 6-32 X 1/4 Bind Hd.",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    },
    "450018": {
      "name": "3\" CF Frame, Right, SST",
      "source": "manufacturer_parts_legend",
      "document": "45TT__45TT Corner Finisher.pdf",
      "page": 2
    }
  }
}
MAP,
			true,
			512,
			JSON_THROW_ON_ERROR
		)
	);
}

/**
 * Identify a known non-part document artifact in a schematic's part catalog.
 *
 * @param string              $canonical_id Published schematic identity.
 * @param array<string,mixed> $part         Stored schematic part projection.
 */
function dtb_schematic_tapetech_is_non_part_artifact( string $canonical_id, array $part ): bool {
	$canonical_id = sanitize_key( $canonical_id );
	$identifiers = [
		strtoupper( trim( (string) ( $part['mpn'] ?? '' ) ) ),
		strtoupper( trim( (string) ( $part['sku'] ?? '' ) ) ),
		strtoupper( trim( (string) ( $part['part_ref'] ?? '' ) ) ),
	];

	if ( 'tapetech-xhtt' === $canonical_id ) {
		return in_array( '05-2016', $identifiers, true ) || in_array( 'PART-052016', $identifiers, true );
	}

	if ( 'tapetech-quickbox-qsx' === $canonical_id ) {
		return in_array( 'DETAILS', $identifiers, true );
	}

	// Manufacturer drawings append quantities as "Xn" to part callouts;
	// these OCR-split quantity labels are not standalone replacement parts.
	if ( 'tapetech-maxxbox-ehc' !== $canonical_id ) {
		return false;
	}

	foreach ( $identifiers as $identifier ) {
		if ( (bool) preg_match( '/^X[0-9]+$/', $identifier ) ) {
			return true;
		}
	}

	return false;
}

/**
 * Resolve a generic TapeTech part title from an exact manufacturer part number.
 *
 * @param string              $canonical_id Published schematic identity.
 * @param array<string,mixed> $part         Stored schematic part projection.
 */
function dtb_schematic_tapetech_part_title_is_generic( string $title, array $part ): bool {
	$title    = trim( $title );
	$mpn      = trim( (string) ( $part['mpn'] ?? '' ) );
	$sku      = trim( (string) ( $part['sku'] ?? '' ) );
	$part_ref = trim( (string) ( $part['part_ref'] ?? '' ) );

	return ( '' !== $title && ( 0 === strcasecmp( $title, $mpn ) || ( '' !== $sku && 0 === strcasecmp( $title, $sku ) ) || ( '' !== $part_ref && 0 === strcasecmp( $title, $part_ref ) ) ) )
		|| (bool) preg_match( '/^(?:TapeTech\s+part\s+|Part\s*\()[^)]*\)?$/i', $title );
}

function dtb_schematic_tapetech_official_part_name( string $canonical_id, array $part ): string {
	$title = trim( (string) ( $part['title'] ?? '' ) );
	$mpn   = strtoupper( trim( (string) ( $part['mpn'] ?? '' ) ) );

	if ( '' === $mpn || 0 !== strpos( sanitize_key( $canonical_id ), 'tapetech-' ) ) {
		return $title;
	}

	if ( ! dtb_schematic_tapetech_part_title_is_generic( $title, $part ) ) {
		return $title;
	}

	$entry = DTB_TAPETECH_PART_NAME_MAP[ sanitize_key( $canonical_id ) ][ $mpn ] ?? null;
	if ( ! is_array( $entry ) || '' === trim( (string) ( $entry['name'] ?? '' ) ) ) {
		$cross_model_names = [];
		foreach ( DTB_TAPETECH_PART_NAME_MAP as $model_map ) {
			$cross_model_entry = is_array( $model_map ) ? ( $model_map[ $mpn ] ?? null ) : null;
			if ( is_array( $cross_model_entry ) && '' !== trim( (string) ( $cross_model_entry['name'] ?? '' ) ) ) {
				$cross_model_names[] = trim( (string) $cross_model_entry['name'] );
			}
		}
		$cross_model_names = array_values( array_unique( $cross_model_names ) );
		if ( 1 === count( $cross_model_names ) ) {
			return $cross_model_names[0];
		}
	}

	return is_array( $entry ) && '' !== trim( (string) ( $entry['name'] ?? '' ) )
		? trim( (string) $entry['name'] )
		: $title;
}

