import importlib
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import *
import firework_stabilizer_lawn as lawn_mod
importlib.reload(lawn_mod)

single = lawn_mod.part

# Tightly interlocked 2-piece print plate: 160 x 148 x 18 mm (fits EVERY printer >= 180x180 mm!)
# Print twice for a full 4-side firework stabilizer set.
tx, ty = 88.0, 112.0
p0 = single.moved(Location((0.0, 0.0, 0.0)))
p1 = single.moved(Location((tx, ty, 0.0), (0.0, 0.0, 180.0)))

raw = Compound(children=[p0, p1])
bb = raw.bounding_box()
cx = (bb.min.X + bb.max.X) / 2.0
cy = (bb.min.Y + bb.max.Y) / 2.0

q0 = p0.moved(Location((-cx, -cy, 0.0)))
q0.label = "lawn_bracket_1"
q1 = p1.moved(Location((-cx, -cy, 0.0)))
q1.label = "lawn_bracket_2"

result = Compound(children=[q0, q1], label="plate_2x_lawn")
bb_f = result.bounding_box()
print(f"Centered 2x lawn plate: {bb_f.size.X:.1f} x {bb_f.size.Y:.1f} x {bb_f.size.Z:.1f} mm, clearance={q0.distance_to(q1):.2f} mm")
