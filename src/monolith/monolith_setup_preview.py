"""
4-side Triplex Orkan (95 x 95 x 120 mm) clearance verification, 4x Bambu P2S
pinwheel check, and showcase assembly for the Side-Printed Continuous-Fiber
Bio-Organic Monolith Stabilizer.
"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd() / "src" / "monolith"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from build123d import (
    Axis,
    Box,
    BuildPart,
    BuildSketch,
    Circle,
    Color,
    Compound,
    GridLocations,
    Locations,
    Mode,
    Pos,
    Rot,
    extrude,
)
import bio_monolith as mono_mod

importlib.reload(mono_mod)

part_print = mono_mod.part
part_deployed = mono_mod.part_upright

# 1. Verify 4-side clearance on the smallest supported cake (95 x 95 mm Triplex Orkan)
CAKE_W = 95.0
CAKE_H = 120.0
deployed_units = []
for ang, name in zip([0, 90, 180, 270], ["east", "north", "west", "south"]):
    unit = Rot(0, 0, ang) * Pos(CAKE_W / 2.0, 0.0, 0.0) * part_deployed
    unit.label = f"orkan_stabilizer_{name}"
    unit.color = Color(0.14, 0.58, 0.42)
    deployed_units.append(unit)

gap_adj = deployed_units[0].distance_to(deployed_units[1])
gap_opp = deployed_units[0].distance_to(deployed_units[2])
print(f"Verified 4-side clearance on 95x95 mm Orkan: adjacent={gap_adj:.2f} mm, opposite={gap_opp:.2f} mm")
assert gap_adj > 3.5, f"Adjacent monoliths too close on 95x95 mm cake: {gap_adj:.2f} mm"

# 2. Verify 4x side-print pinwheel fits on Bambu Lab P2S (256 x 256 mm) with >= 22 mm margin
p0_bed = Pos(mono_mod.PINWHEEL_SHIFT_X, mono_mod.PINWHEEL_SHIFT_Y, 0.0) * part_print
plate_units = [Rot(0, 0, ang) * p0_bed for ang in (0, 90, 180, 270)]
plate_gap = plate_units[0].distance_to(plate_units[1])
plate_bb = Compound(children=plate_units).bounding_box()
print(
    f"Verified 4x P2S side-print pinwheel: {plate_bb.size.X:.1f} x {plate_bb.size.Y:.1f} x {plate_bb.size.Z:.1f} mm, "
    f"part_gap={plate_gap:.2f} mm"
)
assert plate_gap >= 6.0 and plate_bb.size.X <= 220.0 and plate_bb.size.Y <= 220.0

# 3. Showcase assembly: 4-side Orkan (lifted slightly so tongues are visible) + solo upright + solo side-print
with BuildPart() as bp_cake:
    with Locations((0.0, 0.0, mono_mod.TONGUE_T + CAKE_H / 2.0 + 45.0)):
        Box(CAKE_W, CAKE_W, CAKE_H)
    top_f = bp_cake.faces().sort_by(Axis.Z)[-1]
    with BuildSketch(top_f):
        with GridLocations(20.5, 20.5, 4, 4):
            Circle(radius=8.5)
    extrude(amount=-20.0, mode=Mode.SUBTRACT)

cake = bp_cake.part
cake.label = "ref_orkan_95x95_lifted"
cake.color = Color(0.22, 0.24, 0.28)

solo_up = Pos(255.0, 0.0, 0.0) * part_deployed
solo_up.label = "solo_deployed"
solo_up.color = Color(0.14, 0.62, 0.44)

solo_pr = Pos(445.0, 0.0, 0.0) * part_print
solo_pr.label = "solo_side_print"
solo_pr.color = Color(0.95, 0.36, 0.05)

result = Compound(children=[cake] + deployed_units + [solo_up, solo_pr], label="monolith_setup_preview")
