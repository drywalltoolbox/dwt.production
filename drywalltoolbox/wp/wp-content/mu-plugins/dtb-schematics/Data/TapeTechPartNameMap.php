<?php
/**
 * Exact TapeTech replacement-part names sourced from manufacturer schematic legends.
 * Exact manufacturer names for TapeTech schematic part identifiers.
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
  "tapetech-15tte": {
    "059143": {
      "name": "Cotter Pin 1/16 X 1/2 SST.",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
    "150003F": {
      "name": "Coupling",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
    "150004F": {
      "name": "Pin, Swivel Coupling",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
    "150009": {
      "name": "Swivel Axle",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
    "151005": {
      "name": "Outer Roller Assembly",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
    "151011": {
      "name": "Inner Roller",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
    "152006": {
      "name": "Stud, Corner Roller",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
    "152025": {
      "name": "Spacer",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
    "154007": {
      "name": "Swivel Ass'Y",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
    "156001F": {
      "name": "Head, Corner Roller - no logo",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
    "159010": {
      "name": "8-32 X 3/8 Fil Hd Ss Nyloc",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
    "159023": {
      "name": "Nylon Washer",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
    "159026": {
      "name": "Long Nut",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
    "159027": {
      "name": "Washer, #8, No 807, SST",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    }
  },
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
  "tapetech-fhtt": {
    "880060": {
      "name": "Rubber Grip Handle, closed end",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "FHTT/parts-legend-pages/tapetech_fhtt_source-page-002.webp",
      "page": 2
    },
    "883027": {
      "name": "Fixed Length Support Handle, Fiberglass",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "FHTT/parts-legend-pages/tapetech_fhtt_source-page-002.webp",
      "page": 2
    }
  },
  "tapetech-xhtt": {
    "059037": {
      "name": "Screw 4‐40 X 1/4 Bind Hd. S.S",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "059619": {
      "name": "Screw, 6‐32 x 3/8 Flat Head, SST",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "499023": {
      "name": "4‐40 X 3/16 Flat Head Screw 18‐8",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "880053": {
      "name": "Lock Block",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "880061": {
      "name": "Stop, Overtravel Limit",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "882013": {
      "name": "Locking Pin",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "882039": {
      "name": "Spring Housing",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "883001G": {
      "name": "Exterior Tube, Gold",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "883002": {
      "name": "Profile Extrusion",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "883003": {
      "name": "Handle Bracket",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "883005": {
      "name": "Plug",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "883011": {
      "name": "Handle Bracket Lever",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "883014": {
      "name": "Lifter",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "883020": {
      "name": "Extrusion Insert",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "889017": {
      "name": "Conical Spring",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "889057": {
      "name": "5/32 X 7/8 Spring Pin. 18‐8 S.S.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    }
  },
  "tapetech-76tt": {
    "209030": {
      "name": "Wing Nut: 10-24",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "700002F": {
      "name": "Piston Rod S.S.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "700004F": {
      "name": "Gland",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "700005": {
      "name": "6226-14 U-Cup",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "700008": {
      "name": "Retainer, Large",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "700010F": {
      "name": "Valve Disk",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "700015F": {
      "name": "Link",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "700029": {
      "name": "Bushing Liner",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "700036": {
      "name": "Stud 5/16-24 1-7/16",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "700037": {
      "name": "Nut, Special",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "700045": {
      "name": "Retainer, Small",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "706020F": {
      "name": "Foot Bracket (No Logo)",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "709006": {
      "name": "Capscrew Socket Hd.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "709007": {
      "name": "Hex Jam Nut 18-8",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "709012": {
      "name": "Washer, Special",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "709023": {
      "name": "Capscrew, Hex Hd. 18-8",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "709024": {
      "name": "Lockwasher, Med",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "709027": {
      "name": "Locknut Thin Pat. 18-8",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "709046": {
      "name": "Lock Clip",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "709052": {
      "name": "Stopnut 1/4-20 Elastic Thin Pat",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "709055": {
      "name": "Screw, Rnd Hd S.S.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "709056": {
      "name": "Hex Nut 10-24 S.S.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "720009": {
      "name": "Wiper",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "722001": {
      "name": "Pump Head Assembly, Universal",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "722003G": {
      "name": "Pump Cylinder, Universal, Gold",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "722011": {
      "name": "Foot Valve, Universal",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "724061F": {
      "name": "Draw Latch Assembly",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "724065": {
      "name": "Pin, Quick Release",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "726018": {
      "name": "Pump Handle Assembly",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "729051": {
      "name": "Hex Head Cap Screw, 18-8 SST.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "729063": {
      "name": "Screw, 8-32 X 3/16 Bind. Hd. S.S.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "729064": {
      "name": "8-32 X 3/8 Slotted Binding Head Screw",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "729071": {
      "name": "Flange O-Ring, -322",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    },
    "729072": {
      "name": "Head O-Ring, -228",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "76TT/parts-legend-pages/tapetech_76tt_source-page-002.webp",
      "page": 2
    }
  },
  "tapetech-48xtt": {
    "059037": {
      "name": "Screw, 4-40 x 1/4 Binding",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "059084": {
      "name": "Setscrew",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "059091": {
      "name": "Screw, 6-32 x 1/2",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "359005": {
      "name": "Screw, 6-32 x 1/4",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "402002F": {
      "name": "Spring Retainer",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "402006": {
      "name": "Insert Socket",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "402012": {
      "name": "Ball Retainer",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "402019": {
      "name": "Frame Stop",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "409010": {
      "name": "Spring",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "409011": {
      "name": "Skid",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "480002F": {
      "name": "4040 Wear Pad",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "480005": {
      "name": "Outside Tension Spring",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "480007F": {
      "name": "Adjust Arm, Right",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "480008F": {
      "name": "Adjust Arm, Left",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "480017F": {
      "name": "Center Clip",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "480026": {
      "name": "Wheel, Grooved",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "480027": {
      "name": "Bushing",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "480209": {
      "name": "Blade, Carbide, 3.5\"",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "480215": {
      "name": "EasyRoll Frame, 3.5\", Left",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "480216": {
      "name": "EasyRoll Frame, 3.5\", Right",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "480221": {
      "name": "Inside Tension Spring",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "480230": {
      "name": "Head Frame Stop",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "484014F": {
      "name": "Center Clip Assembly",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "486201": {
      "name": "3.5\" EasyRoll Head",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "489013": {
      "name": "Setscrew, 6-32 x 1/8",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "489020": {
      "name": "Screw, 4-40 x 5/16",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "489022": {
      "name": "Screw, 4-40 x 31/64",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "489023": {
      "name": "Flat Washer, #6, SST",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "489028": {
      "name": "O-Ring, 568-108",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    },
    "489029": {
      "name": "Screw, 6-32 x 5/8",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48XTT/parts-legend-pages/tapetech_48xtt_source-page-002.webp",
      "page": 2
    }
  },
  "tapetech-48tt": {
    "059037": {
      "name": "Screw 4-40 X 1/4 Bind Hd. S.S",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "059084": {
      "name": "Setscrew",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "059091": {
      "name": "Screw 6-32 X 1/2 Slotted Fil. Hd., S.S.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "359005": {
      "name": "Screw: 6-32 X 1/4 Bind Hd.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "402002F": {
      "name": "4800 Spring Retainer",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "402006": {
      "name": "Insert Socket",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "402012": {
      "name": "Ball Retainer",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "409010": {
      "name": "Spring",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "409011": {
      "name": "Skid",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "450009F": {
      "name": "Blade, Carbide, 3\" C.F.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "480002F": {
      "name": "4040 Wear Pad",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "480005": {
      "name": "Outside Tension Spring",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "480008F": {
      "name": "Adjust Arm, Left",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "480015F": {
      "name": "Easyroll Frame, Left",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "480016F": {
      "name": "Easyroll Frame, Right",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "480017F": {
      "name": "Center Clip",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "480021": {
      "name": "Inside Tension Spring",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "480026": {
      "name": "Wheel, Grooved",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "480027": {
      "name": "Bushing",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "484014F": {
      "name": "Center Clip Ass'Y",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "486001F": {
      "name": "3\" Cf Head Easyroll, No Logo",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "489013": {
      "name": "6-32 X 1/8 Setscrew",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "489022": {
      "name": "Screw, 4-40 X 31/64",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "489023": {
      "name": "Flat Washer, #6 S.S.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "489028": {
      "name": "O\"Ring 568-108",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    },
    "489029": {
      "name": "Screw, 6-32 X 5/8 Soc. Hd. S.S.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "48TT/parts-legend-pages/tapetech_48tt_source-page-002.webp",
      "page": 2
    }
  },
  "tapetech-42tt": {
    "059037": {
      "name": "Screw 4-40 X 1/4 Bind Hd. S.S",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "059084": {
      "name": "Setscrew",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "059091": {
      "name": "Screw 6-32 X 1/2 Slotted Fil. Hd., S.S.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "359005": {
      "name": "Screw: 6-32 X 1/4 Bind Hd.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "402002F": {
      "name": "Spring Retainer",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "402006": {
      "name": "Insert Socket",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "402012": {
      "name": "Ball Retainer",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "402019": {
      "name": "Frame Stop",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "409010": {
      "name": "Spring",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "409011": {
      "name": "Skid",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "420009": {
      "name": "Blade, Carbide, 2.5\" C.F.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "420015": {
      "name": "EasyRoll Frame, 2.5\", Left",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "420016": {
      "name": "EasyRoll Frame, 2.5\", Right",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "426001": {
      "name": "EasyRoll Head, 2.5\", Universal",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "480002F": {
      "name": "Wear Pad",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "480017F": {
      "name": "Center Clip",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "480021": {
      "name": "Inside Tension Spring",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "480230": {
      "name": "Head Frame Stop",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "484014F": {
      "name": "Center Clip Ass'Y",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "489013": {
      "name": "6-32 X 1/8 Setscrew",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    },
    "489022": {
      "name": "Screw, 4-40 X 31/64",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "42TT/parts-legend-pages/tapetech_42tt_source-page-002.webp",
      "page": 2
    }
  },
  "tapetech-40tt": {
    "059057": {
      "name": "Screw 4-40 x 3/16 Bind Hd. S.S",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    },
    "059084": {
      "name": "Setscrew",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    },
    "059091": {
      "name": "Screw 6-32 X 1/2 Slotted Fil. Hd., S.S.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    },
    "359005": {
      "name": "Screw: 6-32 X 1/4 Bind Hd.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    },
    "400005": {
      "name": "Blade Tension Spring S.S.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    },
    "400009F": {
      "name": "Blade, Carbide, 2\"",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    },
    "400015": {
      "name": "2\" CF Frame, Left, SST",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    },
    "400016": {
      "name": "2\" CF Frame, Right, SST",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    },
    "400023F": {
      "name": "2\" Cf Retainer",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    },
    "402002F": {
      "name": "4800 Spring Retainer",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    },
    "402006": {
      "name": "Insert Socket",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    },
    "402017F": {
      "name": "Center Clip, Short",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    },
    "402019": {
      "name": "Frame Stop",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    },
    "404014F": {
      "name": "Center Clip Assembly",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    },
    "406001": {
      "name": "2\" Cf Head, Universal W/Serial #",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    },
    "409011": {
      "name": "Skid",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    },
    "409013": {
      "name": "Setscrw 4-40 X 1/8 Soc Hd Cup Pt S.S.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    },
    "409021": {
      "name": "Spring, Retainer",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "40TT/parts-legend-pages/tapetech_40tt_source-page-002.webp",
      "page": 2
    }
  },
  "tapetech-04tt": {
    "059108": {
      "name": "Roller (Repair Only)",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "https://tapetech.com/wp-content/uploads/2024/05/04TT_SCH.pdf",
      "page": 3
    }
  },
  "tapetech-07tt": {
  "051248": {
    "name": "Taper Tube, Carbon Fiber",
    "source": "manufacturer_parts_legend_cross_model_exact_mpn",
    "document": "https://greatlakestapingtools.com/sites/default/files/schematics/pdf/07TT-C_SCH.pdf",
    "page": 6
  },
  "051250": {
    "name": "Top Brace, Taper Tube",
    "source": "manufacturer_parts_legend_cross_model_exact_mpn",
    "document": "https://greatlakestapingtools.com/sites/default/files/schematics/pdf/07TT-C_SCH.pdf",
    "page": 6
  },
  "051251": {
    "name": "Bottom Brace, Taper Tube",
    "source": "manufacturer_parts_legend_cross_model_exact_mpn",
    "document": "https://greatlakestapingtools.com/sites/default/files/schematics/pdf/07TT-C_SCH.pdf",
    "page": 7
  },
  "051252": {
    "name": "Control Arm Brace",
    "source": "manufacturer_parts_legend_cross_model_exact_mpn",
    "document": "https://greatlakestapingtools.com/sites/default/files/schematics/pdf/07TT-C_SCH.pdf",
    "page": 7
  },
  "051415": {
    "name": "Control Tube, Carbon Fiber",
    "source": "manufacturer_parts_legend_cross_model_exact_mpn",
    "document": "https://greatlakestapingtools.com/sites/default/files/schematics/pdf/07TT-C_SCH.pdf",
    "page": 7
  },
  "050003": {
    "name": "Wiper, Control Valve",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050004": {
    "name": "Wiper, Retainer",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050017": {
    "name": "Collar Bushing",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050019": {
    "name": "Disengaging Cam",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050023F": {
    "name": "Spacer Bar",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050027": {
    "name": "Lock, Needle Holder",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050030": {
    "name": "Magnet",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050034F": {
    "name": "Disengaging Rod",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050041F": {
    "name": "Disengaging Rod Bearing",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050053": {
    "name": "Cam Gooser Release",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050058": {
    "name": "Control Valve",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050410B": {
    "name": "Control Tube Flange, Black",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-006.webp",
    "page": 6
  },
  "050068": {
    "name": "Gooser & Cutter Chain Stop",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050073": {
    "name": "Creaser Wheel",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050080F": {
    "name": "Screw Block",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050081F": {
    "name": "Spring",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050090F": {
    "name": "Spacer Bar",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050093F": {
    "name": "Taper Wheel",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050109F": {
    "name": "Hub",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-005.webp",
    "page": 5
  },
  "050132F": {
    "name": "Spring, Cut Off",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-006.webp",
    "page": 6
  },
  "050145": {
    "name": "Creaser Chain",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-006.webp",
    "page": 6
  },
  "050200": {
    "name": "Plastic Piston",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "050203": {
    "name": "Plunger Cup",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "050204": {
    "name": "Cup Washer",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "050205": {
    "name": "Slotted Cup Bolt",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "050212F": {
    "name": "Band Nut",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "050229": {
    "name": "Band (For Extension Arm Guide)",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "050244": {
    "name": "Tape Spool",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "050249": {
    "name": "Creaser Connector",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "050405B": {
    "name": "Keeper Axle",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "050412": {
    "name": "Wheel Keeper Wireform",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "050413": {
    "name": "Control Tube Roller",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "050418": {
    "name": "Roller Axle",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "050422": {
    "name": "Rubber Pad, Typ. (Repair Only)",
    "source": "great_lakes_tapetech_taper_body_callout_label",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "050599": {
    "name": "Main Shaft Washer",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-006.webp",
    "page": 6
  },
  "051135": {
    "name": "Cutter Block, Taper",
    "source": "manufacturer_official_product_exact_sku",
    "document": "https://tapetech.com/product/cutter-block-taper/",
    "page": null
  },
  "051243": {
    "name": "Stub Shaft",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "051262": {
    "name": "Bushing (Not Shown, Repair Only)",
    "source": "great_lakes_tapetech_taper_body_callout_label",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "052036": {
    "name": "Base Bracket",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-006.webp",
    "page": 6
  },
  "052051": {
    "name": "Key",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-007.webp",
    "page": 7
  },
  "052055": {
    "name": "Taper Head Enclosure",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-007.webp",
    "page": 7
  },
  "052121F": {
    "name": "Shaft",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-007.webp",
    "page": 7
  },
  "052148": {
    "name": "Bushing, Plastic",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-007.webp",
    "page": 7
  },
  "052149": {
    "name": "Sprocket Bushing",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "052214": {
    "name": "Wheel Enclosure",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "052221": {
    "name": "Control Arm Boss",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "052226": {
    "name": "Control Arm Guide",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "052400B": {
    "name": "Taper Spool Mount",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "052401B": {
    "name": "Plunger Stop",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "052403": {
    "name": "Plunger Stop Locking Strap",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "052404B": {
    "name": "Keeper Yolk",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "052407B": {
    "name": "Keeper Tube Cradle",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "052408": {
    "name": "Spool Post",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-007.webp",
    "page": 7
  },
  "052409": {
    "name": "Keeper Wireform",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "052415A": {
    "name": "Control Tube",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "054028": {
    "name": "Gooser Assembly",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-007.webp",
    "page": 7
  },
  "054075": {
    "name": "Tape Runner Assy, Right",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-007.webp",
    "page": 7
  },
  "054101": {
    "name": "Tape Guide Assy.",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-007.webp",
    "page": 7
  },
  "054104": {
    "name": "Tape Runner Assy, Left",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-007.webp",
    "page": 7
  },
  "054111F": {
    "name": "Gooser Guide",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-007.webp",
    "page": 7
  },
  "054114F": {
    "name": "Sprocket Assembly",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-007.webp",
    "page": 7
  },
  "054116F": {
    "name": "Drive Dog Assy",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-007.webp",
    "page": 7
  },
  "054219": {
    "name": "Control Arm Assembly",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "056142": {
    "name": "Cutter Chain, SST.",
    "source": "manufacturer_official_product_exact_sku",
    "document": "https://tapetech.com/product/cutter-chain-sst/",
    "page": null
  },
  "056100F": {
    "name": "Taper Head, No Logo",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "056248G": {
    "name": "Gold Taper Tube",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "058126F": {
    "name": "Drive Chain - S.S.",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059005": {
    "name": "Nut 4-40 Hex S.S.",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059010": {
    "name": "Spring",
    "source": "existing_manufacturer_parts_matrix_description",
    "document": "docs/reference/data/brands/tapetech/Copy-of-TT-Where-Parts-Are-Used.csv",
    "page": null
  },
  "059012": {
    "name": "Screw 6-32 X 3/8 Fil. Hd. S.S.",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059013": {
    "name": "Screw 6-32 X 5/16 Rd. Hd. S.S.",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059014": {
    "name": "Screw 4-40 X 3/16 Truss Hd. S.S",
    "source": "manufacturer_official_product_exact_sku",
    "document": "https://tapetech.com/product/screw-4-40-x-3-16-truss-hd-s-s/",
    "page": null
  },
  "059015": {
    "name": "Screw 6-32 X 1/4 Fil. Hd. S.S.",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059016": {
    "name": "Lockwasher, #6 Medium Spring",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059018": {
    "name": "Stopnut 6-32 Thin Pat.",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059020": {
    "name": "Screw 6-32 X 3/8 Bind Hd.",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059024": {
    "name": "Chain Keeper",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059037": {
    "name": "Screw 4-40 X 1/4 Bind Hd. S.S",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059038": {
    "name": "Lockwasher 4 Med. Spring",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059040": {
    "name": "O Ring, 568-006 Buna",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059044": {
    "name": "Insert",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059047": {
    "name": "Screw 2-56 X 1/8 Bind Hd. S.S",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059056": {
    "name": "Machine Screw, 2-56 X 3/16 Fillister Hea",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059057": {
    "name": "Screw 4-40 x 3/16 Bind Hd. S.S",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059067": {
    "name": "Key Ring, .875 Diameter",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059074": {
    "name": "Stopnut, 8-32 Hex, Elas., S.S.",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-008.webp",
    "page": 8
  },
  "059084": {
    "name": "Setscrew",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059085": {
    "name": "Screw 8-32 X 1/4 Fil. Hd. S.S",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059092": {
    "name": "Screw 8-32 X 1-1/2, Slotted Rd. Hd., S.S",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059102": {
    "name": "Screw 4-40 X .225/.235 Fl.Hd.SST.",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059120": {
    "name": "Axle, Drive Dog",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059127": {
    "name": "Screw 8-32 X 5/8 Truss Hd. S.S",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059143": {
    "name": "Cotter Pin 1/16 X 1/2 SST.",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059156": {
    "name": "Screw 4-40 X 5/16 Bind. Hd. S.S",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059161": {
    "name": "Screw 4-40 X 3/8 Fil. Hd. S.S",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059164": {
    "name": "#6 Ext. Washer",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059201": {
    "name": "Castle Nut",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "059206": {
    "name": "Nut 1/4-20 Heavy Hex. S.S 303",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059225": {
    "name": "Nut 10-32 Elastic",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059230": {
    "name": "5-40 x 7/16\" Bind Head Screw",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "059238": {
    "name": "1/4 x 1/2\" Flat Head Socket Screw",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "059264": {
    "name": "4-40 X 7/16 Binding Head Screw",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059328": {
    "name": "O-Ring, 1-3/4 ID x 1-7/8 OD x 1/16 wide",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059329": {
    "name": "Screw, 10-32 x 1, Phillips FH Undercut",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059330": {
    "name": "10-32 Jam Nut",
    "source": "great_lakes_tapetech_taper_body_exact_sku",
    "document": "https://greatlakestapingtools.com/parts/tapetech-parts/tapetech-taper-body-parts",
    "page": null
  },
  "059331": {
    "name": "10-32 x 5/16 Hex Soc Set TY A Cup Pt",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059332": {
    "name": "O-Ring, 1mm x 11mm",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059426": {
    "name": "6-32 X 5/8 Soc. Hd. Cap Screw",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-009.webp",
    "page": 9
  },
  "059429": {
    "name": "O Ring, 5/16 ID x 9/16 OD x .139 Wide",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-010.webp",
    "page": 10
  },
  "509010": {
    "name": "Screw: 4-40 X 5/16 Fl. Hd. S.S.",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-010.webp",
    "page": 10
  },
  "209042": {
    "name": "#10 Brass Washer",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-010.webp",
    "page": 10
  },
  "209058": {
    "name": "6-32 Brass Nut",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-010.webp",
    "page": 10
  },
  "709034": {
    "name": "O'Ring 568-210 Buna",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-010.webp",
    "page": 10
  },
  "709043": {
    "name": "#63 \"S\" Hook 18-8 S.S.",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-010.webp",
    "page": 10
  },
  "809006": {
    "name": "Washer:#14 Brass",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-010.webp",
    "page": 10
  },
  "889009": {
    "name": "5/32 X 1\" Spring Pin. 18-8 S.S.",
    "source": "manufacturer_parts_legend_exact_mpn",
    "document": "07TT/parts-legend-pages/tapetech_07tt_source-page-010.webp",
    "page": 10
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
    "QB6003-5": {
      "name": "Black Blade - Flat Finishing",
      "source": "manufacturer_official_quickbox_common_wear_parts_guide_exact_sku",
      "document": "https://tapetech.com/wp-content/uploads/2022/07/QB08-QSX_OG.pdf",
      "page": 4
    },
    "QB6023-5": {
      "name": "White Blade - .045 Crowned Finishing",
      "source": "manufacturer_official_quickbox_common_wear_parts_guide_exact_sku",
      "document": "https://tapetech.com/wp-content/uploads/2022/07/QB08-QSX_OG.pdf",
      "page": 4
    },
    "QB6033-5": {
      "name": "Yellow Blade - Exterior Seaming",
      "source": "manufacturer_official_quickbox_common_wear_parts_guide_exact_sku",
      "document": "https://tapetech.com/wp-content/uploads/2022/07/QB08-QSX_OG.pdf",
      "page": 4
    },
    "QB6043-5": {
      "name": "Green Blade - Notched",
      "source": "manufacturer_official_quickbox_common_wear_parts_guide_exact_sku",
      "document": "https://tapetech.com/wp-content/uploads/2022/07/QB08-QSX_OG.pdf",
      "page": 4
    },
    "QB0013": {
      "name": "Spring pin, 3/32 x 3/8",
      "source": "manufacturer_official_product_exact_sku",
      "document": "https://tapetech.com/product/spring-pin-3-32-x-3-8/",
      "page": null
    },
    "QB8010": {
      "name": "Wiper, 8.5″",
      "source": "manufacturer_official_product_exact_sku",
      "document": "https://tapetech.com/product/wiper-8-5/",
      "page": null
    },
    "QB8012": {
      "name": "Crown Spring",
      "source": "manufacturer_official_product_exact_sku",
      "document": "https://tapetech.com/product/crown-spring/",
      "page": null
    },
    "QB8015": {
      "name": "Seal Holder",
      "source": "manufacturer_official_product_exact_sku",
      "document": "https://tapetech.com/product/seal-holder-2/",
      "page": null
    },
    "QB8111 INSTALL W RTV": {
      "name": "Pivot Seal",
      "source": "manufacturer_official_product_exact_sku",
      "document": "https://tapetech.com/product/pivot-seal/",
      "page": null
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
    "800027": {
      "name": "Connector, Short",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "81TT/parts-legend-pages/tapetech_81tt_source-page-002.webp",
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
    "190002": {
      "name": "Block",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
    "190034": {
      "name": "Coupler",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
    "811018": {
      "name": "Connector Plate, Notched",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
    "196003": {
      "name": "Hinge Casting, No-Logo",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
    "880038": {
      "name": "Connecting Rod",
      "source": "manufacturer_parts_matrix_exact_mpn",
      "document": "Copy-of-TT-Where-Parts-Are-Used.csv",
      "page": null
    },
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
    "819038": {
      "name": "Grip Adjuster Spring",
      "source": "manufacturer_service_parts_exact_mpn",
      "document": "https://tapetech.com/wp-content/uploads/2024/05/2021-Extension-Handle-Tune-Up.pdf",
      "page": 1
    },
    "889055": {
      "name": "Nylon Spacer",
      "source": "manufacturer_service_parts_exact_mpn",
      "document": "https://tapetech.com/wp-content/uploads/2024/05/2021-Extension-Handle-Tune-Up.pdf",
      "page": 1
    },
    "880028": {
      "name": "Compression Spring",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "https://tapetech.com/wp-content/uploads/2024/05/88TTR_SCH.pdf",
      "page": 1
    },
    "889035": {
      "name": "# 6-32 x 1/4 Slotted Pan Head Screw",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "https://tapetech.com/wp-content/uploads/2024/05/88TTR_SCH.pdf",
      "page": 1
    },
    "882002": {
      "name": "Profile Extrusion",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "https://tapetech.com/wp-content/uploads/2024/05/88TTR_SCH.pdf",
      "page": 1
    },
    "882001G": {
      "name": "Exterior Tube",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "https://tapetech.com/wp-content/uploads/2024/05/88TTR_SCH.pdf",
      "page": 1
    },
    "880042": {
      "name": "Rubber Grip Handle",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "https://tapetech.com/wp-content/uploads/2024/05/88TTR_SCH.pdf",
      "page": 1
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
      "document": "https://tapetech.com/wp-content/uploads/2024/05/88TTR_SCH.pdf",
      "page": 1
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
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "889057": {
      "name": "5/32 X 7/8 Spring Pin. 18‐8 S.S.",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "059037": {
      "name": "Screw 4-40 X 1/4 Bind Hd. S.S",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "883011": {
      "name": "Handle Bracket Lever",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "880053": {
      "name": "Lock Block",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "https://tapetech.com/wp-content/uploads/2024/05/88TTR_SCH.pdf",
      "page": 1
    },
    "883003": {
      "name": "Handle Bracket",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "882013": {
      "name": "Locking Pin",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "https://tapetech.com/wp-content/uploads/2024/05/88TTR_SCH.pdf",
      "page": 1
    },
    "883014": {
      "name": "Lifter",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "XHTT/parts-legend-pages/tapetech_xhtt_source-page-002.webp",
      "page": 2
    },
    "889017": {
      "name": "Conical Spring",
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "https://tapetech.com/wp-content/uploads/2024/05/88TTR_SCH.pdf",
      "page": 1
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
      "source": "manufacturer_parts_legend_cross_model_exact_mpn",
      "document": "https://tapetech.com/wp-content/uploads/2024/05/88TTR_SCH.pdf",
      "page": 1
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
    "059057": {
      "name": "Screw 4-40 x 3/16 Bind Hd. S.S",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "059084": {
      "name": "Setscrew",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "059091": {
      "name": "Screw 6-32 X 1/2 Slotted Fil. Hd., S.S.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "359005": {
      "name": "Screw: 6-32 X 1/4 Bind Hd.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "402002F": {
      "name": "4800 Spring Retainer",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "402006": {
      "name": "Insert Socket",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "402012": {
      "name": "Ball Retainer",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "402017F": {
      "name": "Center Clip, Short",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "402019": {
      "name": "Frame Stop",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "404014F": {
      "name": "Center Clip Assembly",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "409010": {
      "name": "Spring",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "409011": {
      "name": "Skid",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "409013": {
      "name": "Setscrw 4-40 X 1/8 Soc Hd Cup Pt S.S.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "450005": {
      "name": "Blade Tension Spring S.S.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "450009F": {
      "name": "Blade, Carbide, 3\" C.F.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "450017": {
      "name": "3\" CF Frame, Left, SST",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "450018": {
      "name": "3\" CF Frame, Right, SST",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "450021": {
      "name": "Blade Tension Spring S.S.",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
      "page": 2
    },
    "456001": {
      "name": "3\" Cf Head, W/ Serial#, No Logo",
      "source": "manufacturer_parts_legend_exact_mpn",
      "document": "45TT/parts-legend-pages/tapetech_45tt_source-page-002.webp",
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
 * Resolve an exact TapeTech manufacturer name from a stable part identifier.
 *
 * @param string              $canonical_id Published schematic identity.
 * @param array<string,mixed> $part         Stored schematic part projection.
 */
function dtb_schematic_tapetech_part_title_is_generic( string $title, array $part ): bool {
	$title    = trim( $title );
	$mpn      = trim( (string) ( $part['mpn'] ?? '' ) );
	$sku      = trim( (string) ( $part['sku'] ?? '' ) );
	$part_ref = trim( (string) ( $part['part_ref'] ?? '' ) );
	$identity_title = (string) preg_replace( '/\s+[x×]\s*\d+\s*$/iu', '', $title );
	$identity_title = trim( (string) preg_replace( '/^part[-_\s]+/i', '', $identity_title ) );

	return ( '' !== $identity_title && ( 0 === strcasecmp( $identity_title, $mpn ) || ( '' !== $sku && 0 === strcasecmp( $identity_title, $sku ) ) || ( '' !== $part_ref && 0 === strcasecmp( $identity_title, $part_ref ) ) ) )
		|| (bool) preg_match( '/^(?:TapeTech\s+part\s+.+|Unknown\s+Part|Part\s*\([^)]*\))$/i', $identity_title );
}

/**
 * Expand legend abbreviations for display while preserving the source map.
 */
function dtb_schematic_tapetech_normalize_part_name( string $name ): string {
	$name = trim( $name );
	$overrides = [
		"Swivel Ass'Y"                 => 'Swivel Assembly',
		'Head, Corner Roller - no logo' => 'TapeTech Corner Roller Head',
	];
	if ( isset( $overrides[ $name ] ) ) {
		return $overrides[ $name ];
	}

	$name = str_replace( [ '‐', '‑', '–' ], '-', $name );
	$terms = [
		"/\\bAss['’]?y\\b\\.?/iu"          => 'Assembly',
		'/\\bAssy\\b\\.?/iu'                 => 'Assembly',
		'/\\bHex\\s+Soc\\b\\.?/iu'            => 'Hex Socket',
		'/\\bSoc\\b\\.?/iu'                     => 'Socket',
		'/\\bHd\\b\\.?/iu'                      => 'Head',
		'/\\bCapscrew\\b/iu'                    => 'Cap Screw',
		'/\\bScr\\b\\.?/iu'                     => 'Screw',
		'/\\bSetscrw\\b|\\bStscrew\\b/iu'         => 'Set Screw',
		'/\\bSetscrew\\b/iu'                     => 'Set Screw',
		'/\\bBind\\b\\.?|\\bBinder\\b/iu'           => 'Binding',
		'/\\bFil\\b\\.?/iu'                     => 'Fillister',
		'/\\bFl\\b\\.?/iu'                      => 'Flat',
		'/\\bRnd\\b\\.?/iu'                     => 'Round',
		'/\\bSST\\b\\.?|\\bS\\.S\\.?/iu'           => 'Stainless Steel',
		'/\\bTY\\b/iu'                           => 'Type',
		'/\\bPt\\b\\.?/iu'                      => 'Point',
		'/\\bNo-Logo\\b/iu'                      => 'No Logo',
		'/\\bMed\\.?/iu'                         => 'Medium',
		'/\\bElas\\.?/iu'                        => 'Elastic',
		'/\\bPat\\.?/iu'                         => 'Pattern',
		'/\\bExt\\.?/iu'                         => 'External',
		'/\\bReg\\.?/iu'                         => 'Regular',
		'/\\bSl\\.(?=\\s)/iu'                  => 'Slotted',
		'/\\bComp\\.?/iu'                        => 'Compression',
		'/\\bO\\.D\\.?/iu'                    => 'Outside Diameter',
		'/\\bS\\.S\\.?/iu'                    => 'Stainless Steel',
		'/\\bSs\\b/iu'                          => 'Stainless Steel',
		'/\\bW\\//u'                              => 'With ',
	];
	foreach ( $terms as $pattern => $replacement ) {
		$name = (string) preg_replace( $pattern, $replacement, $name );
	}
	return trim( (string) preg_replace( '/\\s+/u', ' ', $name ) );
}

function dtb_schematic_tapetech_official_part_name( string $canonical_id, array $part ): string {
	$title       = trim( (string) ( $part['title'] ?? '' ) );
	$identifiers = array_values(
		array_unique(
			array_filter(
				[
					strtoupper( trim( (string) ( $part['mpn'] ?? '' ) ) ),
					strtoupper( trim( (string) ( $part['sku'] ?? '' ) ) ),
					strtoupper( trim( (string) ( $part['part_ref'] ?? '' ) ) ),
				],
				static function ( string $identifier ): bool {
					return '' !== $identifier;
				}
			)
		)
	);

	if ( [] === $identifiers || 0 !== strpos( sanitize_key( $canonical_id ), 'tapetech-' ) ) {
		return $title;
	}

	$canonical_map = DTB_TAPETECH_PART_NAME_MAP[ sanitize_key( $canonical_id ) ] ?? [];
	foreach ( $identifiers as $identifier ) {
		$entry = is_array( $canonical_map ) ? ( $canonical_map[ $identifier ] ?? null ) : null;
		if ( is_array( $entry ) && '' !== trim( (string) ( $entry['name'] ?? '' ) ) ) {
			return dtb_schematic_tapetech_normalize_part_name( (string) $entry['name'] );
		}
	}

	foreach ( $identifiers as $identifier ) {
		$cross_model_names = [];
		foreach ( DTB_TAPETECH_PART_NAME_MAP as $model_map ) {
			$cross_model_entry = is_array( $model_map ) ? ( $model_map[ $identifier ] ?? null ) : null;
			if ( is_array( $cross_model_entry ) && '' !== trim( (string) ( $cross_model_entry['name'] ?? '' ) ) ) {
				$cross_model_names[] = trim( (string) $cross_model_entry['name'] );
			}
		}
		$cross_model_names = array_values( array_unique( $cross_model_names ) );
		if ( 1 === count( $cross_model_names ) ) {
			return dtb_schematic_tapetech_normalize_part_name( $cross_model_names[0] );
		}
	}

	// The reference matrix supplies exact MPN names for parts absent from
	// the model-specific legends. It never changes the part's identity.
	$matrix = dtb_schematic_tapetech_part_name_matrix();
	foreach ( $identifiers as $identifier ) {
		if ( isset( $matrix[ $identifier ] ) && '' !== trim( (string) $matrix[ $identifier ] ) ) {
			return dtb_schematic_tapetech_normalize_part_name( (string) $matrix[ $identifier ] );
		}
	}

	return dtb_schematic_tapetech_normalize_part_name( $title );
}

/**
 * Load the exact-MPN reference matrix once per request.
 *
 * @return array<string,string>
 */
function dtb_schematic_tapetech_part_name_matrix(): array {
	static $names = null;
	if ( null === $names ) {
		$names = require __DIR__ . '/TapeTechPartNameMatrix.php';
		$names = is_array( $names ) ? $names : [];
	}
	return $names;
}

