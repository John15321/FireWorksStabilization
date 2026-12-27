import importlib
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import *
import firework_stabilizer_lawn as lawn_mod
importlib.reload(lawn_mod)

# =============================================================================
# Multi-Size Firework Cake Showcase Assembly (for MakerWorld Blender Renders)
# Shows the EXACT SAME 4 universal brackets stabilizing 3 different cake sizes:
#   1. Small 16-shot (20 mm cal):   100 x 100 x 120 mm (Left)
#   2. Medium 16-shot (25 mm cal):  135 x 135 x 150 mm (Center Hero)
#   3. Large 30-shot (rectangular): 180 x 145 x 165 mm (Right)
# Ground surface sits at Z = 0; slim pointy spikes extend cleanly into turf Z = -18..0.
# =============================================================================

TONGUE_H = lawn_mod.TONGUE_THICK
raw_bracket = lawn_mod.part

bracket_upright = (
    Rot(90, 0, 0)
    * Pos(0.0, 0.0, -lawn_mod.PART_WIDTH / 2.0)
    * raw_bracket
)

def make_cake_and_brackets(
    name: str,
    wx: float,
    wy: float,
    h: float,
    nx: int,
    ny: int,
    tube_r: float,
    center_xy: tuple[float, float],
    yaw_deg: float,
    cake_color: Color,
    bracket_color: Color,
):
    cx, cy = center_xy
    with BuildPart() as bp_box:
        with Locations((0, 0, TONGUE_H + h / 2.0)):
            Box(wx, wy, h)
        top_f = bp_box.faces().sort_by(Axis.Z)[-1]
        pitch_x = (wx - 16.0) / nx
        pitch_y = (wy - 16.0) / ny
        with BuildSketch(top_f):
            with GridLocations(pitch_x, pitch_y, nx, ny):
                Circle(radius=tube_r)
        extrude(amount=-24.0, mode=Mode.SUBTRACT)

    cake = bp_box.part
    cake = Pos(cx, cy, 0.0) * Rot(0, 0, yaw_deg) * cake
    cake.label = f"{name}_cake"
    cake.color = cake_color

    placements = [
        (wx / 2.0, 0.0, 0.0, "east"),
        (-wx / 2.0, 0.0, 180.0, "west"),
        (0.0, wy / 2.0, 90.0, "north"),
        (0.0, -wy / 2.0, 270.0, "south"),
    ]
    parts = [cake]
    for dx, dy, ang, side in placements:
        b = (
            Pos(cx, cy, 0.0)
            * Rot(0, 0, yaw_deg)
            * Pos(dx, dy, 0.0)
            * Rot(0, 0, ang)
            * bracket_upright
        )
        b.label = f"{name}_bracket_{side}"
        b.color = bracket_color
        parts.append(b)
    return parts

orange_petg = Color(0.95, 0.36, 0.04)

all_parts = []
all_parts.extend(make_cake_and_brackets(
    "small_16shot", 100.0, 100.0, 120.0, 4, 4, 8.5,
    center_xy=(-365.0, 35.0), yaw_deg=14.0,
    cake_color=Color(0.14, 0.32, 0.68),
    bracket_color=orange_petg,
))
all_parts.extend(make_cake_and_brackets(
    "medium_16shot", 135.0, 135.0, 150.0, 4, 4, 11.5,
    center_xy=(0.0, -20.0), yaw_deg=-8.0,
    cake_color=Color(0.76, 0.14, 0.12),
    bracket_color=orange_petg,
))
all_parts.extend(make_cake_and_brackets(
    "large_30shot", 180.0, 145.0, 165.0, 6, 5, 10.5,
    center_xy=(405.0, 45.0), yaw_deg=-18.0,
    cake_color=Color(0.10, 0.44, 0.34),
    bracket_color=orange_petg,
))

result = Compound(children=all_parts, label="showcase_multisize")
