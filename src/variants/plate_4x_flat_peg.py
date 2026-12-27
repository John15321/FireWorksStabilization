import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import *
import firework_stabilizer_flat_peg as flat_mod

single = flat_mod.part

# Single flat_peg bbox: X:[-22, 85] (107 mm), Y:[0, 100] (100 mm), Z:[0, 14]
# Interlocked pair (0 deg + 180 deg at tx=63, ty=113): exact 107 x 113 mm with 7.50 mm clearance!
# Two pairs side-by-side with 5.0 mm gap -> 219.0 x 113.0 x 14.0 mm (fits 220x220, 250x210, 256x256 beds)
tx, ty = 63.0, 113.0
pair_gap = 5.0
pair_pitch_x = 107.0 + pair_gap  # 112.0 mm

p0 = single.moved(Location((0.0, 0.0, 0.0)))
p1 = single.moved(Location((tx, ty, 0.0), (0.0, 0.0, 180.0)))
p2 = p0.moved(Location((pair_pitch_x, 0.0, 0.0)))
p3 = p1.moved(Location((pair_pitch_x, 0.0, 0.0)))

raw = Compound(children=[p0, p1, p2, p3])
bb = raw.bounding_box()
cx = (bb.min.X + bb.max.X) / 2.0
cy = (bb.min.Y + bb.max.Y) / 2.0

pieces = []
for idx, p in enumerate([p0, p1, p2, p3]):
    q = p.moved(Location((-cx, -cy, 0.0)))
    q.label = f"flat_peg_bracket_{idx + 1}"
    pieces.append(q)

result = Compound(children=pieces, label="plate_4x_flat_peg")
bb_final = result.bounding_box()
print(
    f"Centered 4x flat_peg plate: {bb_final.size.X:.1f} x {bb_final.size.Y:.1f} x {bb_final.size.Z:.1f} mm, "
    f"center=({(bb_final.min.X+bb_final.max.X)/2:.1f}, {(bb_final.min.Y+bb_final.max.Y)/2:.1f}), "
    f"pair_clearance={pieces[0].distance_to(pieces[1]):.2f} mm, "
    f"between_pairs={pieces[0].distance_to(pieces[2]):.2f} mm"
)
