import importlib
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd() / "src" / "twin"
sys.path.insert(0, str(SRC_DIR))
from build123d import *
import twin_rib as rib_mod
import twin_crossbar as bar_mod
importlib.reload(rib_mod)
importlib.reload(bar_mod)

rib_raw = rib_mod.part
bar_raw = bar_mod.part

RIB_T = rib_mod.RIB_THICK            # 10.0 mm
INNER_SPAN = bar_mod.INNER_SPAN      # 36.0 mm
HALF_INNER = INNER_SPAN / 2.0        # 18.0 mm

def build_twin_unit(prefix: str):
    rib_upright_base = Rot(90, 0, 0) * rib_raw

    rib_left = Pos(0.0, -HALF_INNER, 0.0) * rib_upright_base
    rib_left.label = f"{prefix}_rib_left"
    rib_left.color = Color(0.95, 0.34, 0.03)

    rib_right = Pos(0.0, HALF_INNER + RIB_T, 0.0) * rib_upright_base
    rib_right.label = f"{prefix}_rib_right"
    rib_right.color = Color(0.95, 0.34, 0.03)

    foot_bar = Pos(rib_mod.FOOT_SLOT_X, 0.0, rib_mod.FOOT_PAD_H - rib_mod.DOVE_DEPTH + 0.1) * Rot(0, 0, 90) * bar_raw
    foot_bar.label = f"{prefix}_bridge_foot"
    foot_bar.color = Color(0.18, 0.20, 0.24)

    up_bar = Pos(rib_mod.UP_BOSS_X - rib_mod.DOVE_DEPTH + 0.1, 0.0, rib_mod.UP_SLOT_Y) * Rot(0, 90, 0) * Rot(0, 0, 90) * bar_raw
    up_bar.label = f"{prefix}_bridge_upper"
    up_bar.color = Color(0.18, 0.20, 0.24)

    return [rib_left, rib_right, foot_bar, up_bar]

# Verify 100 x 100 mm compact cake clearance programmatically
test_e = [Pos(50.0, 0.0, 0.0) * p for p in build_twin_unit("tE")]
test_n = [Rot(0, 0, 90) * Pos(50.0, 0.0, 0.0) * p for p in build_twin_unit("tN")]
d_100 = Compound(children=test_e).distance_to(Compound(children=test_n))
print(f"Min clearance between adjacent twin units on small 100x100 mm cake: {d_100:.2f} mm")
assert d_100 > 1.0, f"Adjacent twin units collide on 100x100 cake! d={d_100}"

# Build full 4-side showcase around a 130 x 130 x 145 mm 16-shot firework cake
CAKE_W = 130.0
CAKE_H = 145.0
TONGUE_H = rib_mod.TONGUE_THICK

with BuildPart() as bp_cake:
    with Locations((0, 0, TONGUE_H + CAKE_H / 2.0)):
        Box(CAKE_W, CAKE_W, CAKE_H)
    top_f = bp_cake.faces().sort_by(Axis.Z)[-1]
    with BuildSketch(top_f):
        with GridLocations(28.0, 28.0, 4, 4):
            Circle(radius=11.0)
    extrude(amount=-25.0, mode=Mode.SUBTRACT)

cake = bp_cake.part
cake.label = "firework_cake_16shot"
cake.color = Color(0.76, 0.12, 0.10)

all_parts = [cake]
for ang, side in zip([0, 90, 180, 270], ["east", "north", "west", "south"]):
    unit = build_twin_unit(side)
    for p in unit:
        q = Rot(0, 0, ang) * Pos(CAKE_W / 2.0, 0.0, 0.0) * p
        q.label = p.label
        q.color = p.color
        all_parts.append(q)

result = Compound(children=all_parts, label="twin_setup_preview")
