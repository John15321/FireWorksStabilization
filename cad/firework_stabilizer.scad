// =============================================================================
// Side-Printed Continuous-Fiber Bio-Organic Monolith Firework Cake Stabilizer
// Parametric OpenSCAD / MakerWorld Parametric Model Maker Edition
//
// Features:
//  - Prints FLAT ON ITS SIDE (Z = 0..64 mm) with ZERO supports and ZERO brim:
//    100% of tipping, arch, tongue-root, and spike-root bending stresses run
//    along continuous unbroken XY PETG filament loops!
//  - 64 mm wide hollow concave bio-arch exoskeleton with 3 sculpted trabecular
//    bone cells on BOTH sides (flat bed-side + 45-deg vaulted top-side)
//  - 8 alternating 14 mm support-free needle darts (toggleable for pavement)
//  - 5 split 45-deg mitered bio-feather vibration-damping tongues (42.5-deg
//    open slots -> 0 supports, >= 4.24 mm clearance on compact 95x95 mm cakes)
// =============================================================================

/* [Export Mode] */
// Select which part, plate, or preview to generate
part_mode = "side_single"; // ["side_single":Single Unit (Side-Print Z=64 mm / 0 Supports), "p2s_plate_4x":Full 4x Pinwheel Plate (212x212x64 mm Bambu P2S), "upright_single":Single Unit (Upright Preview), "assembled_4x_cake":4-Side Cake Setup Preview (Reference Only)]

/* [Main Dimensions (mm)] */
// Print Z height & monolithic width (64 mm maxed for >= 95 x 95 mm cakes)
monolith_width = 64.0; // [48:2:96]
// Vertical backrest height along firework cake wall
upright_height = 96.0; // [75:2:140]
// Outward horizontal ground foot length
foot_length = 100.0; // [80:2:140]
// Upright backrest shell thickness (3 PETG perimeters)
upright_thick = 3.0; // [2.4:0.2:5.0]
// Spike-anchoring foot deck thickness
foot_thick = 3.6; // [2.8:0.2:6.0]
// Bed-side & vaulted top-side trabecular wall thickness
side_web_thick = 4.0; // [3.0:0.2:6.0]

/* [Perimeter-Tied Bio-Flex Under-Cake Panel (mm)] */
// Under-cake panel thickness (prints in-plane with continuous XY fibers)
tongue_thick = 3.0; // [2.2:0.2:4.5]
// 45-deg corner miter limit (half of smallest cake minus ~3 mm clearance)
tongue_miter_limit = 44.5; // [30.0:0.5:70.0]
// Maximum center panel reach under the cake
tongue_max_length = 36.5; // [20.0:0.5:55.0]
// Continuous unbroken in-plane triangular root gusset size
tongue_gusset = 2.6; // [0.0:0.2:4.0]
// Continuous outer tie-rim & root band width uniting all diagonal flex ribs
tongue_rim_width = 4.5; // [3.0:0.5:8.0]
// Vertical Z width of the 5 closed 42.5-deg diagonal flex windows
slot_dz = 3.4; // [2.2:0.2:5.0]

/* [8 Alternating Support-Free Needle Darts (mm)] */
// Toggle spikes off for flat concrete/pavement placement
enable_spikes = true;
// Spike penetration depth
spike_depth = 14.0; // [6.0:1.0:24.0]
// Spike root width along X
spike_base_x = 5.4; // [4.0:0.2:8.0]
// Sharp needle tip width along X
spike_tip_x = 0.85; // [0.6:0.05:1.6]
// Sharp needle tip height along Z
spike_tip_z = 1.00; // [0.7:0.1:2.0]

/* [Preview Reference Cake (mm)] */
preview_cake_width = 95.0; // [90:5:180]
preview_cake_height = 120.0; // [90:5:180]

/* [Hidden] */
$fn = 64;

arch_mid = [foot_length * 0.380, upright_height * (36.0 / 96.0)];
arch_shell_offset = 2.8;
arch_top = [upright_thick + 5.5, upright_height - 5.0];
arch_bot = [foot_length - 5.5, foot_thick + 5.0];
vault_height = 13.5;
slot_slope = -0.92;
spike_under_slope = 1.06;

// -----------------------------------------------------------------------------
// Math Helpers: 3-Point Circular Arc Sampling
// -----------------------------------------------------------------------------
function arc_circle_center(p1, p2, p3) =
    let(
        ax = p1[0], ay = p1[1],
        bx = p2[0], by = p2[1],
        cx = p3[0], cy = p3[1],
        d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by)),
        ux = ((ax*ax + ay*ay) * (by - cy) + (bx*bx + by*by) * (cy - ay) + (cx*cx + cy*cy) * (ay - by)) / d,
        uy = ((ax*ax + ay*ay) * (cx - bx) + (bx*bx + by*by) * (ax - cx) + (cx*cx + cy*cy) * (bx - ax)) / d
    )
    [ux, uy];

function norm_angle(a) = (a % 360 + 360) % 360;

function sample_arc_3pt(p1, pm, p2, steps = 40) =
    let(
        c = arc_circle_center(p1, pm, p2),
        r = norm([p1[0] - c[0], p1[1] - c[1]]),
        a1 = norm_angle(atan2(p1[1] - c[1], p1[0] - c[0])),
        am = norm_angle(atan2(pm[1] - c[1], pm[0] - c[0])),
        a2 = norm_angle(atan2(p2[1] - c[1], p2[0] - c[0])),
        ccw_12 = norm_angle(a2 - a1),
        ccw_1m = norm_angle(am - a1),
        sweep = (ccw_1m < ccw_12) ? ccw_12 : -(360 - ccw_12)
    )
    [for (i = [0 : steps])
        let(a = a1 + sweep * (i / steps))
        [c[0] + r * cos(a), c[1] + r * sin(a)]
    ];

// -----------------------------------------------------------------------------
// 2D Profiles: Outer Concave Arch, Hollow Core, Trabecular Cells & Vertical Bio-Leaf
// -----------------------------------------------------------------------------
module outer_arch_2d() {
    arc_pts = sample_arc_3pt(arch_bot, arch_mid, arch_top, 44);
    pts = concat(
        [[0, 0], [foot_length, 0], [foot_length, foot_thick]],
        arc_pts,
        [[upright_thick, upright_height], [0, upright_height]]
    );
    polygon(pts);
}

module hollow_core_2d(inset_extra = 0.0) {
    p_bot = [foot_length - 15.5, foot_thick];
    p_mid = [arch_mid[0] - arch_shell_offset, arch_mid[1] - arch_shell_offset];
    p_top = [upright_thick, upright_height - 15.5];
    arc_pts = sample_arc_3pt(p_bot, p_mid, p_top, 40);
    pts = concat([[upright_thick, foot_thick]], arc_pts);
    if (inset_extra > 0.01) {
        offset(delta = -inset_extra) offset(r = 3.5) offset(delta = -3.5) polygon(pts);
    } else {
        offset(r = 3.5) offset(delta = -3.5) polygon(pts);
    }
}

module rounded_cell_2d(pts, r) {
    offset(r = r) offset(delta = -r) polygon(pts);
}

module side_cells_2d() {
    sx = foot_length / 100.0;
    sy = upright_height / 96.0;
    rounded_cell_2d([
        [upright_thick + 1.4, foot_thick + 1.4],
        [40.0 * sx, foot_thick + 1.4],
        [30.0 * sx, 30.0 * sy],
        [upright_thick + 1.4, 40.0 * sy]
    ], 6.0);
    rounded_cell_2d([
        [upright_thick + 1.4, 45.5 * sy],
        [24.5 * sx, 37.5 * sy],
        [15.5 * sx, 61.0 * sy],
        [upright_thick + 1.4, upright_height - 17.0]
    ], 3.0);
    rounded_cell_2d([
        [45.5 * sx, foot_thick + 1.4],
        [foot_length - 21.0, foot_thick + 1.4],
        [61.0 * sx, 15.5 * sy],
        [37.5 * sx, 24.5 * sy]
    ], 3.0);
}

module vertical_bio_leaf_2d(width_local, height_z) {
    // Vesica piscis with pointed crowns along local Y (+Z_print)
    hw = width_local / 2.0;
    hh = height_z / 2.0;
    r_arc = (hh * hh + hw * hw) / (2.0 * hw);
    dx = r_arc - hw;
    offset(r = 1.2) offset(delta = -1.2)
    intersection() {
        translate([-dx, 0]) circle(r = r_arc, $fn = 48);
        translate([ dx, 0]) circle(r = r_arc, $fn = 48);
    }
}

module bio_leaf_cutter(origin, dir_2d, cx_local, cz_local, width_local, height_z, depth) {
    ang = atan2(dir_2d[1], dir_2d[0]);
    translate(origin)
    rotate([0, 0, ang])
    rotate([90, 0, 0])
    translate([cx_local, cz_local, -depth / 2.0])
    linear_extrude(height = depth)
        vertical_bio_leaf_2d(width_local, height_z);
}

// -----------------------------------------------------------------------------
// 3D Primitives: 45-deg Vaulted Top Ceiling, Side Needle Darts & Bio-Feather Tongues
// -----------------------------------------------------------------------------
module vaulted_ceiling_cutter(z0, z1) {
    steps = 12;
    dz = (z1 - z0) / steps;
    for (i = [0 : steps - 1]) {
        za = z0 + i * dz;
        zb = za + dz;
        ia = 12.2 * (i / steps);
        ib = 12.2 * ((i + 1) / steps);
        hull() {
            translate([0, 0, za]) linear_extrude(height = 0.05) hollow_core_2d(ia);
            translate([0, 0, zb]) linear_extrude(height = 0.05) hollow_core_2d(ib);
        }
    }
}

module side_needle_spike(sx, sz_tip, on_bed = false) {
    y_root = 0.8;
    y_tip = -spike_depth;
    z_r_bot = on_bed ? 0.0 : max(0.0, (sz_tip - spike_tip_z / 2.0) - (y_root - y_tip) * spike_under_slope);
    z_r_top = on_bed ? spike_base_x : min(monolith_width, (sz_tip + spike_tip_z / 2.0) + 2.5);
    z_t_bot = on_bed ? 0.0 : (sz_tip - spike_tip_z / 2.0);
    z_t_top = on_bed ? spike_tip_z : (sz_tip + spike_tip_z / 2.0);

    hull() {
        translate([sx, y_root, 0.5 * (z_r_bot + z_r_top)])
            cube([spike_base_x, 0.05, z_r_top - z_r_bot], center = true);
        translate([sx, y_tip, 0.5 * (z_t_bot + z_t_top)])
            cube([spike_tip_x, 0.05, z_t_top - z_t_bot], center = true);
    }
}

module tongue_miter_2d() {
    edge_l = max(4.0, tongue_miter_limit - monolith_width / 2.0);
    knee_d = max(0.0, tongue_miter_limit - tongue_max_length);
    knee_z1 = max(0.0, monolith_width / 2.0 - knee_d);
    knee_z2 = min(monolith_width, monolith_width / 2.0 + knee_d);
    polygon([
        [2.0, 0],
        [-edge_l, 0],
        [-tongue_max_length, -knee_z1],
        [-tongue_max_length, -knee_z2],
        [-edge_l, -monolith_width],
        [2.0, -monolith_width]
    ]);
}

module split_bio_feather_tongues() {
    sw_scale = monolith_width / 64.0;

    union() {
        difference() {
            // Base 45-deg mitered pie-slice under-cake panel
            rotate([-90, 0, 0])
            linear_extrude(height = tongue_thick)
                tongue_miter_2d();

            // 5 closed 42.5-deg diagonal flex windows bounded inside the continuous outer tie-rim
            rotate([-90, 0, 0])
            translate([0, 0, -1.0])
            linear_extrude(height = tongue_thick + 2.0)
            offset(r = 0.9) offset(delta = -0.9)
            intersection() {
                difference() {
                    offset(delta = -tongue_rim_width) tongue_miter_2d();
                    translate([-tongue_rim_width, -monolith_width - 2.0])
                        square([tongue_rim_width + 6.0, monolith_width + 4.0]);
                }
                union() {
                    for (z_start = [-2.0 * sw_scale, 9.5 * sw_scale, 21.0 * sw_scale, 32.5 * sw_scale, 44.0 * sw_scale]) {
                        x0 = -tongue_rim_width;
                        x1 = -45.0;
                        dz_run = (x1 - x0) / slot_slope;
                        polygon([
                            [x0, -z_start],
                            [x1, -(z_start + dz_run)],
                            [x1, -(z_start + slot_dz + dz_run)],
                            [x0, -(z_start + slot_dz)]
                        ]);
                    }
                }
            }
        }

        // Continuous unbroken in-plane triangular root gusset across full monolith_width
        if (tongue_gusset > 0.2) {
            linear_extrude(height = monolith_width)
                polygon([
                    [0.2, tongue_thick - 0.1],
                    [-tongue_gusset, tongue_thick - 0.1],
                    [0.2, tongue_thick + tongue_gusset]
                ]);
        }
    }
}

// -----------------------------------------------------------------------------
// Complete Monolith (Flat Side-Print Frame: Z = 0..monolith_width, 0 Supports!)
// -----------------------------------------------------------------------------
module bio_monolith_side() {
    sx = foot_length / 100.0;
    sy = upright_height / 96.0;
    sw_scale = monolith_width / 64.0;
    z_vault_start = monolith_width - side_web_thick - vault_height;
    z_vault_end = monolith_width - side_web_thick;

    union() {
        difference() {
            // 1. Solid outer concave bio-arch
            linear_extrude(height = monolith_width, convexity = 6)
                outer_arch_2d();

            // 2. Open hollow concave core (Z = side_web_thick..z_vault_start)
            translate([0, 0, side_web_thick])
            linear_extrude(height = z_vault_start - side_web_thick + 0.1, convexity = 6)
                hollow_core_2d(0.0);

            // 3. 45-deg vaulted Gothic ceiling into top trabecular wall
            vaulted_ceiling_cutter(z_vault_start - 0.1, z_vault_end - 0.5);

            // 4. Sculpted 3-cell trabecular side walls through BOTH bed-side & top-side
            translate([0, 0, -1.0])
            linear_extrude(height = monolith_width + 2.0, convexity = 6)
                side_cells_2d();

            // 5. Backrest vertical bio-leaf cutouts
            for (c = [
                [21.0 * sy, 17.5 * sw_scale, 14.5 * sy, 22.0 * sw_scale],
                [21.0 * sy, monolith_width - 17.5 * sw_scale, 14.5 * sy, 22.0 * sw_scale],
                [45.5 * sy, monolith_width / 2.0, 18.5 * sy, 28.0 * sw_scale],
                [69.5 * sy, 17.5 * sw_scale, 14.5 * sy, 22.0 * sw_scale],
                [69.5 * sy, monolith_width - 17.5 * sw_scale, 14.5 * sy, 22.0 * sw_scale]
            ]) {
                bio_leaf_cutter([0, 0, 0], [0, 1], c[0], c[1], c[2], c[3], upright_thick * 2 + 6.0);
            }

            // 6. Foot deck vertical bio-leaf cutouts
            for (c = [
                [30.5 * sx, 17.5 * sw_scale, 15.0 * sx, 22.0 * sw_scale],
                [30.5 * sx, monolith_width - 17.5 * sw_scale, 15.0 * sx, 22.0 * sw_scale],
                [68.0 * sx, 17.5 * sw_scale, 15.0 * sx, 22.0 * sw_scale],
                [68.0 * sx, monolith_width - 17.5 * sw_scale, 15.0 * sx, 22.0 * sw_scale]
            ]) {
                bio_leaf_cutter([0, 0, 0], [1, 0], c[0], c[1], c[2], c[3], foot_thick * 2 + 6.0);
            }

            // 7. Concave arch vertical bio-leaf cutouts
            bio_leaf_cutter([arch_mid[0], arch_mid[1], 0], [1, -1], 0, monolith_width / 2.0, 18.0 * sx, 27.0 * sw_scale, 16.0);
            for (hz = [17.5 * sw_scale, monolith_width - 17.5 * sw_scale]) {
                bio_leaf_cutter([20.5 * sx, 60.0 * sy, 0], [0.50, -0.87], 0, hz, 12.5 * sy, 19.0 * sw_scale, 15.0);
                bio_leaf_cutter([60.0 * sx, 20.5 * sy, 0], [0.87, -0.50], 0, hz, 12.5 * sx, 19.0 * sw_scale, 15.0);
            }
        }

        // 8. 5 split 45-deg mitered bio-feather vibration-damping tongues
        split_bio_feather_tongues();

        // 9. 8 alternating 14 mm support-free needle darts (3-2-3 grid)
        if (enable_spikes) {
            side_needle_spike(13.0, 0.0, true);
            side_needle_spike(13.0, monolith_width / 2.0, false);
            side_needle_spike(13.0, monolith_width - 2.0, false);
            side_needle_spike(48.0 * sx, 18.0 * sw_scale, false);
            side_needle_spike(48.0 * sx, 47.0 * sw_scale, false);
            side_needle_spike(foot_length - 12.0, 0.0, true);
            side_needle_spike(foot_length - 12.0, monolith_width / 2.0, false);
            side_needle_spike(foot_length - 12.0, monolith_width - 2.0, false);
        }
    }
}

module bio_monolith_upright() {
    rotate([90, 0, 0])
    translate([0, 0, -monolith_width / 2.0])
        bio_monolith_side();
}

// -----------------------------------------------------------------------------
// Bambu Lab P2S Full 4x Pinwheel Print Plate (212 x 212 x 64 mm, 0 Supports!)
// -----------------------------------------------------------------------------
module p2s_plate_4x() {
    for (ang = [0, 90, 180, 270]) {
        rotate([0, 0, ang])
        translate([-62.0, -92.0, 0])
            bio_monolith_side();
    }
}

// -----------------------------------------------------------------------------
// Main Dispatch
// -----------------------------------------------------------------------------
if (part_mode == "side_single") {
    bio_monolith_side();
} else if (part_mode == "p2s_plate_4x") {
    p2s_plate_4x();
} else if (part_mode == "upright_single") {
    bio_monolith_upright();
} else if (part_mode == "assembled_4x_cake") {
    color([0.22, 0.24, 0.28, 0.85])
        translate([-preview_cake_width / 2.0, -preview_cake_width / 2.0, tongue_thick + 35.0])
            cube([preview_cake_width, preview_cake_width, preview_cake_height]);
    color([0.14, 0.58, 0.42])
    for (ang = [0, 90, 180, 270]) {
        rotate([0, 0, ang])
        translate([preview_cake_width / 2.0, 0, 0])
            bio_monolith_upright();
    }
}
