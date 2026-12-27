// =============================================================================
// Universal Bridged Twin-Rib Firework Cake Lawn Stabilizer
// Parametric OpenSCAD / MakerWorld Parametric Model Maker Edition
//
// Features:
//  - Two parallel L-truss ribs locked together by two identical self-tightening
//    dovetail cross-bridges (zero glue, zero screws, zero supports!)
//  - 6 thin, genuinely pointy turf spikes per side (toggleable for flat pavement)
//  - Centered peg/nail hole in the lower bridge & cord hole in the upper bridge
//  - Fits any square/rectangular firework cake >= 100 x 100 mm
//
// Print Orientation: FLAT ON BUILD PLATE (Z = 0) -> 0% overhangs, 0 supports!
// Recommended: PETG, 0.24 mm layers, 3 walls, Arachne, 15% Gyroid infill.
// =============================================================================

/* [Export Mode] */
// Select which part or plate to generate
part_mode = "p2s_plate_2units"; // ["p2s_plate_2units":Print Plate (2 Complete Units / 4 Ribs + 4 Bridges), "single_rib":Single Twin-Rib (print 8x), "single_bridge":Single Dovetail Bridge (print 8x), "assembled_unit":Assembled Single Side (Preview), "assembled_4x_cake":4-Side Assembly Preview (Reference Only)]

/* [Main Dimensions (mm)] */
// Thickness of each rib (print height Z)
rib_thickness = 10.0; // [8:0.5:16]
// Vertical support height along firework wall
upright_height = 100.0; // [75:5:150]
// Outward horizontal ground foot length
foot_length = 105.0; // [75:5:140]
// Under-cake tongue length (20 mm clears adjacent sides even on 100x100 mm cakes)
tongue_length = 20.0; // [0:2:36]
// Open bridge gap between the two parallel ribs
bridge_inner_span = 36.0; // [24:2:60]
// Upright wall thickness
upright_thick = 4.6; // [3.6:0.2:6.5]
// Horizontal ground foot thickness
foot_thick = 5.5; // [4.5:0.5:7.5]
// Diagonal truss strut thickness
brace_thick = 4.2; // [3.5:0.2:6.0]

/* [Pointy Turf Spikes (mm)] */
// Toggle spikes off for a completely flat concrete/pavement base
enable_spikes = true;
// Depth of the 3 short, spiky cleats per rib (8 mm seats flush on hard winter soil!)
spike_depth = 8.0; // [5:1:22]
// Spike root width (in XY)
spike_root_width = 4.0; // [3.2:0.2:6.0]
// Sharp needle tip width in XY (0.7 mm = crisp sharp point on 0.4 mm nozzle)
spike_tip_width = 0.7; // [0.6:0.1:1.8]
// Sharp tip thickness in Z (top-side taper -> 0 overhangs!)
spike_tip_z_thick = 0.9; // [0.8:0.1:2.5]

/* [Dovetail Fit & Peg Hole (mm)] */
// Side clearance for the dovetail slide-in joint (0.35 mm default for PETG)
dovetail_clearance = 0.35; // [0.15:0.05:0.60]
// Self-tightening taper from tip to shoulder (snug friction lock, no glue)
dovetail_taper = 0.22; // [0.0:0.02:0.35]
// Centered hole diameter in each bridge (fits 4-6 mm tent pegs / nails / cord)
peg_hole_dia = 6.5; // [4.0:0.5:10.0]

/* [Preview Reference Cake (mm)] */
preview_cake_width = 130.0; // [100:5:200]
preview_cake_height = 145.0; // [100:5:200]

/* [Hidden] */
$fn = 64;

tongue_thick = 2.8;
tongue_bevel = 1.8;
top_lip_h = 4.5;
top_lip_protrude = 3.0;

// Dovetail slot geometry (identical on foot pad & upper backrest boss)
dove_depth = 5.0;
dove_open_w = 8.0;
dove_base_w = 11.4;

foot_pad_h = max(foot_thick + 3.0, 8.5);
foot_pad_x1 = foot_length - 31.0;
foot_pad_x2 = foot_length - 10.0;
foot_slot_x = (foot_pad_x1 + foot_pad_x2) / 2.0 - 0.5;

up_boss_x = max(upright_thick + 4.4, 9.0);
up_boss_y2 = upright_height - 6.0;
up_boss_y1 = up_boss_y2 - 20.0;
up_slot_y = (up_boss_y1 + up_boss_y2) / 2.0;

// -----------------------------------------------------------------------------
// Helper: 2D rounded polygon via offset(-r) -> offset(+r) or direct inner fillet
// -----------------------------------------------------------------------------
module round_2d(r = 2.0) {
    offset(r = r) offset(delta = -r) children();
}

// -----------------------------------------------------------------------------
// Part 1: Slim 10 mm Twin-Rib (prints flat in XY, Z = 0..rib_thickness)
// -----------------------------------------------------------------------------
module twin_rib() {
    brace_top_x = upright_thick;
    brace_top_y = up_boss_y1 + 1.0;
    brace_bot_x = foot_pad_x1;
    brace_bot_y = foot_thick;

    // Offset inner triangular truss cutout inward by brace_thick
    dx = brace_bot_x - brace_top_x;
    dy = brace_bot_y - brace_top_y;
    blen = sqrt(dx * dx + dy * dy);
    a = -dy / blen;
    b = dx / blen;
    c = -(a * brace_top_x + b * brace_top_y);
    cut_x = upright_thick;
    cut_y = foot_thick;
    cut_top_y = (-brace_thick - c - a * cut_x) / b;
    cut_bot_x = (-brace_thick - c - b * cut_y) / a;

    spike_xs = [
        14.0,
        (14.0 + foot_length - 9.0) * 0.44,
        foot_length - 9.0
    ];

    difference() {
        linear_extrude(height = rib_thickness, convexity = 6) {
            difference() {
                union() {
                    // Main outer L-truss silhouette
                    polygon([
                        [-tongue_length, 0],
                        [foot_length, 0],
                        [foot_length, foot_thick],
                        [foot_pad_x2 + 2.0, foot_thick],
                        [foot_pad_x2, foot_pad_h],
                        [foot_pad_x1, foot_pad_h],
                        [brace_bot_x, brace_bot_y],
                        [brace_top_x, brace_top_y],
                        [up_boss_x, up_boss_y1 + 2.0],
                        [up_boss_x, up_boss_y2],
                        [upright_thick, up_boss_y2 + 1.5],
                        [upright_thick, upright_height - top_lip_h],
                        [upright_thick + top_lip_protrude, upright_height - top_lip_h],
                        [upright_thick + top_lip_protrude, upright_height],
                        [0, upright_height],
                        [0, tongue_thick],
                        [-max(0, tongue_length - tongue_bevel), tongue_thick],
                        [-tongue_length, max(0, tongue_thick - 1.4)]
                    ]);

                    // 3 slim, genuinely pointy turf spikes
                    if (enable_spikes) {
                        for (sx = spike_xs) {
                            polygon([
                                [sx - spike_root_width / 2, 0.2],
                                [sx - spike_tip_width / 2, -spike_depth],
                                [sx + spike_tip_width / 2, -spike_depth],
                                [sx + spike_root_width / 2, 0.2]
                            ]);
                        }
                    }
                }

                // Rounded triangular truss cutout
                if (cut_bot_x > cut_x + 12 && cut_top_y > cut_y + 12) {
                    offset(r = 3.5) offset(delta = -3.5)
                        polygon([
                            [cut_x, cut_y],
                            [cut_bot_x, cut_y],
                            [cut_x, cut_top_y]
                        ]);
                }

                // Dovetail Slot 1: Outer foot pad (open upward)
                polygon([
                    [foot_slot_x - dove_open_w / 2, foot_pad_h + 0.5],
                    [foot_slot_x + dove_open_w / 2, foot_pad_h + 0.5],
                    [foot_slot_x + dove_open_w / 2, foot_pad_h],
                    [foot_slot_x + dove_base_w / 2, foot_pad_h - dove_depth],
                    [foot_slot_x - dove_base_w / 2, foot_pad_h - dove_depth],
                    [foot_slot_x - dove_open_w / 2, foot_pad_h]
                ]);

                // Dovetail Slot 2: Upper backrest boss (open backward)
                polygon([
                    [up_boss_x + 0.5, up_slot_y - dove_open_w / 2],
                    [up_boss_x + 0.5, up_slot_y + dove_open_w / 2],
                    [up_boss_x, up_slot_y + dove_open_w / 2],
                    [up_boss_x - dove_depth, up_slot_y + dove_base_w / 2],
                    [up_boss_x - dove_depth, up_slot_y - dove_base_w / 2],
                    [up_boss_x, up_slot_y - dove_open_w / 2]
                ]);
            }
        }

        // Top-side Z-taper cut on the 3 spikes down to sharp spike_tip_z_thick (0% overhangs!)
        if (enable_spikes) {
            translate([-1, 0, 0])
            rotate([90, 0, 90])
            linear_extrude(height = foot_length + 6)
                polygon([
                    [-0.3, rib_thickness + 2],
                    [-spike_depth - 2, rib_thickness + 2],
                    [-spike_depth - 2, spike_tip_z_thick],
                    [-spike_depth, spike_tip_z_thick],
                    [-0.3, rib_thickness]
                ]);
        }
    }
}

// -----------------------------------------------------------------------------
// Part 2: Universal Self-Tightening Dovetail Cross-Bridge (prints flat on Z=0)
// -----------------------------------------------------------------------------
module dovetail_slice(bw, tw, h) {
    linear_extrude(height = 0.02, center = true)
        polygon([
            [-bw / 2, 0],
            [bw / 2, 0],
            [bw / 2, 0.4],
            [tw / 2, h],
            [-tw / 2, h],
            [-bw / 2, 0.4]
        ]);
}

module twin_crossbar() {
    half_inner = bridge_inner_span / 2.0;
    half_total = half_inner + rib_thickness;

    tenon_h = dove_depth - 0.30;
    root_bw = dove_base_w - 2.0 * dovetail_clearance;
    root_tw = dove_open_w - 2.0 * dovetail_clearance;
    tip_bw = root_bw - 2.0 * dovetail_taper;
    tip_tw = root_tw - 2.0 * dovetail_taper;

    center_w = 14.5;
    center_h = dove_depth + 0.4;

    difference() {
        union() {
            // Left self-tightening tapered dovetail tenon
            hull() {
                translate([-half_total + 0.01, 0, 0])
                    rotate([90, 0, 90]) dovetail_slice(tip_bw, tip_tw, tenon_h);
                translate([-half_inner + 0.5, 0, 0])
                    rotate([90, 0, 90]) dovetail_slice(root_bw, root_tw, tenon_h);
            }
            // Right self-tightening tapered dovetail tenon
            hull() {
                translate([half_inner - 0.5, 0, 0])
                    rotate([90, 0, 90]) dovetail_slice(root_bw, root_tw, tenon_h);
                translate([half_total - 0.01, 0, 0])
                    rotate([90, 0, 90]) dovetail_slice(tip_bw, tip_tw, tenon_h);
            }
            // Center positive shoulder stop + boot step / peg bridge
            translate([-half_inner, 0, 0])
            rotate([90, 0, 90])
            linear_extrude(height = bridge_inner_span)
                polygon([
                    [-center_w / 2, 0],
                    [center_w / 2, 0],
                    [center_w / 2, 0.8],
                    [center_w / 2 - 1.2, center_h],
                    [-(center_w / 2 - 1.2), center_h],
                    [-center_w / 2, 0.8]
                ]);
        }

        // Centered vertical round hole for tent peg / nail / tie-down cord
        translate([0, 0, -1])
            cylinder(d = peg_hole_dia, h = center_h + 3);
    }
}

// -----------------------------------------------------------------------------
// Assembled Single Bridged Twin-Rib Unit (Preview)
// -----------------------------------------------------------------------------
module assembled_twin_unit() {
    half_inner = bridge_inner_span / 2.0;

    color([0.92, 0.32, 0.04]) {
        translate([0, -half_inner, 0]) rotate([90, 0, 0]) twin_rib();
        translate([0, half_inner + rib_thickness, 0]) rotate([90, 0, 0]) twin_rib();
    }
    color([0.16, 0.18, 0.21]) {
        // Lower foot bridge
        translate([foot_slot_x, 0, foot_pad_h - dove_depth + 0.1])
            rotate([0, 0, 90]) twin_crossbar();
        // Upper backrest bridge
        translate([up_boss_x - dove_depth + 0.1, 0, up_slot_y])
            rotate([0, 90, 0]) rotate([0, 0, 90]) twin_crossbar();
    }
}

// -----------------------------------------------------------------------------
// Bambu Lab P2S Print Plate (4 Ribs + 4 Bridges = 2 Complete Units)
// -----------------------------------------------------------------------------
module p2s_plate_2units() {
    // Outer 4-rib pinwheel (232 x 232 mm at default dimensions)
    for (ang = [0, 90, 180, 270]) {
        rotate([0, 0, ang])
            translate([-80, -98, 0])
                twin_rib();
    }
    // 4 dovetail bridges neatly nested inside the open center square
    for (dy = [-30, -10, 10, 30]) {
        translate([0, dy, 0])
            twin_crossbar();
    }
}

// -----------------------------------------------------------------------------
// Main Dispatch
// -----------------------------------------------------------------------------
if (part_mode == "single_rib") {
    twin_rib();
} else if (part_mode == "single_bridge") {
    twin_crossbar();
} else if (part_mode == "p2s_plate_2units") {
    p2s_plate_2units();
} else if (part_mode == "assembled_unit") {
    assembled_twin_unit();
} else if (part_mode == "assembled_4x_cake") {
    // Visual reference firework cake (DO NOT PRINT AS ONE PIECE)
    color([0.72, 0.12, 0.10, 0.85])
        translate([-preview_cake_width / 2, -preview_cake_width / 2, tongue_thick])
            cube([preview_cake_width, preview_cake_width, preview_cake_height]);
    for (ang = [0, 90, 180, 270]) {
        rotate([0, 0, ang])
            translate([preview_cake_width / 2, 0, 0])
                assembled_twin_unit();
    }
}
