import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import *
import firework_stabilizer_spike as base_mod

# Build a compact, collision-free 4-piece print plate (fits standard 220x220 / 250x210 beds)
single = base_mod.part

# Pinwheel layout: 4 identical brackets rotated 0, 90, 180, 270 deg around origin
# Each part has bbox X:[-20, 72], Y:[-75, 100], Z:[0, 14]
# Placing at (-86, +7) gives outer perimeter X/Y within [-106, +107] -> 213 x 213 mm!
# Let's optimize (ox, oy) to minimize square footprint while guaranteeing >= 5.0 mm part-to-part clearance.
best = None
for ox_i in range(74, 98, 2):
    for oy_i in range(-4, 24, 2):
        ox, oy = -float(ox_i), float(oy_i)
        p0 = Pos(ox, oy, 0) * single
        p1 = Rot(0, 0, 90) * p0
        p2 = Rot(0, 0, 180) * p0
        p3 = Rot(0, 0, 270) * p0
        # Check exact minimum 3D B-Rep distance between p0 and neighbors p1, p2
        d01 = p0.distance_to(p1)
        d02 = p0.distance_to(p2)
        min_d = min(d01, d02)
        if min_d >= 5.0:
            comp = Compound(children=[p0, p1, p2, p3])
            bb = comp.bounding_box()
            span = max(bb.size.X, bb.size.Y)
            if best is None or span < best[0]:
                best = (span, min_d, ox, oy, [p0, p1, p2, p3], bb)

assert best is not None, "No collision-free 4-piece pinwheel found!"
span, min_d, ox, oy, pieces, bb = best
print(f"Optimal 4x spike plate: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, min_clearance={min_d:.2f} mm, ox={ox}, oy={oy}")

# Center on bed at X>=0, Y>=0 (or centered around origin, Z=0 on build plate)
cx = (bb.min.X + bb.max.X) / 2.0
cy = (bb.min.Y + bb.max.Y) / 2.0
centered = []
for idx, p in enumerate(pieces):
    q = Pos(-cx, -cy, 0) * p
    q.label = f"spike_bracket_{idx + 1}"
    centered.append(q)

result = Compound(children=centered, label="plate_4x_spike")
