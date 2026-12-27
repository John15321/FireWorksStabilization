import importlib
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import *
import firework_stabilizer_lawn as lawn_mod
importlib.reload(lawn_mod)

CAKE_W = 130.0
CAKE_H = 145.0
TONGUE_H = lawn_mod.TONGUE_THICK

with BuildPart() as bp_cake:
    with Locations((0, 0, TONGUE_H + CAKE_H / 2.0)):
        Box(CAKE_W, CAKE_W, CAKE_H)
    top_f = bp_cake.faces().sort_by(Axis.Z)[-1]
    with BuildSketch(top_f):
        with GridLocations(28.0, 28.0, 4, 4):
            Circle(radius=11.0)
    extrude(amount=-25.0, mode=Mode.SUBTRACT)

cake = bp_cake.part
cake.label = "firework_cake_16shot_reference"
cake.color = Color(0.82, 0.22, 0.18)

raw_bracket = lawn_mod.part
deployed_east = (
    Pos(CAKE_W / 2.0, 0.0, 0.0)
    * Rot(90, 0, 0)
    * Pos(0.0, 0.0, -lawn_mod.PART_WIDTH / 2.0)
    * raw_bracket
)

brackets = []
for ang, name in zip([0, 90, 180, 270], ["bracket_east", "bracket_north", "bracket_west", "bracket_south"]):
    b = Rot(0, 0, ang) * deployed_east
    b.label = name
    b.color = Color(0.98, 0.65, 0.08)
    brackets.append(b)

result = Compound(children=[cake] + brackets, label="firework_setup_preview")
