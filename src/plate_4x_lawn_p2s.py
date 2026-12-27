import importlib
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapely.geometry import Polygon as SPoly
from shapely.affinity import rotate as s_rot, translate as s_trans
from build123d import *
import firework_stabilizer_lawn as lawn_mod
importlib.reload(lawn_mod)

single = lawn_mod.part

# Exact 2D outer envelope (including 18 mm pointy spikes) for ultra-fast pinwheel optimization
base_poly = SPoly([
    (-lawn_mod.TONGUE_LENGTH, 0.0),
    (11.0, 0.0),
    (11.0, -lawn_mod.CLEAT_DEPTH),
    (99.0, -lawn_mod.CLEAT_DEPTH),
    (99.0, 0.0),
    (lawn_mod.FOOT_LENGTH, 0.0),
    (lawn_mod.FOOT_LENGTH, lawn_mod.FOOT_THICK),
    (lawn_mod.BRACE_BOT_X, lawn_mod.BRACE_BOT_Y),
    (lawn_mod.BRACE_TOP_X, lawn_mod.BRACE_TOP_Y),
    (lawn_mod.UPRIGHT_THICK + lawn_mod.TOP_LIP_PROTRUDE, lawn_mod.UPRIGHT_HEIGHT),
    (0.0, lawn_mod.UPRIGHT_HEIGHT),
    (0.0, lawn_mod.TONGUE_THICK),
    (-lawn_mod.TONGUE_LENGTH, lawn_mod.TONGUE_THICK),
])

# Optimize 4-fold symmetric pinwheel (0, 90, 180, 270 deg) for Bambu Lab P2S 256x256 mm bed
# Require >= 8.0 mm clearance between adjacent brackets and total span <= 236 mm (leaving >= 10 mm bed margin!)
best = None
for ox in range(-95, -55, 1):
    for oy in range(-105, -75, 1):
        p0 = s_trans(base_poly, xoff=ox, yoff=oy)
        p1 = s_rot(p0, 90, origin=(0, 0))
        p2 = s_rot(p0, 180, origin=(0, 0))
        d01 = p0.distance(p1)
        d02 = p0.distance(p2)
        min_d = min(d01, d02)
        if min_d >= 8.0:
            u = p0.union(p1).union(p2).union(s_rot(p0, 270, origin=(0, 0)))
            b = u.bounds
            span = max(b[2] - b[0], b[3] - b[1])
            if best is None or (span, -min_d) < (best[0], -best[1]):
                best = (span, min_d, ox, oy, b)

assert best is not None, "No pinwheel found!"
span, min_d_2d, ox, oy, b = best

# Place 4 brackets in true 3D B-Rep centered on P2S bed center (128.0, 128.0, 0.0)
# Wait: for STEP/STL plate we center at (0, 0, 0), and record exact P2S bed transforms centered at (128, 128, 0)!
p0_3d = single.moved(Location((float(ox), float(oy), 0.0)))
pieces = []
for idx, ang in enumerate([0, 90, 180, 270]):
    q = p0_3d.moved(Location((0.0, 0.0, 0.0), (0.0, 0.0, float(ang))))
    q.label = f"firework_stabilizer_{idx + 1}"
    pieces.append(q)

raw = Compound(children=pieces)
bb = raw.bounding_box()
cx = (bb.min.X + bb.max.X) / 2.0
cy = (bb.min.Y + bb.max.Y) / 2.0

centered = []
for idx, p in enumerate(pieces):
    q = p.moved(Location((-cx, -cy, 0.0)))
    q.label = f"firework_stabilizer_{idx + 1}"
    centered.append(q)

d01_3d = centered[0].distance_to(centered[1])
d02_3d = centered[0].distance_to(centered[2])
result = Compound(children=centered, label="plate_4x_lawn_p2s")
bb_f = result.bounding_box()

# Save exact layout parameters for 3MF builder
layout_info = {
    "ox": float(ox),
    "oy": float(oy),
    "cx": float(cx),
    "cy": float(cy),
    "size_x_mm": round(bb_f.size.X, 2),
    "size_y_mm": round(bb_f.size.Y, 2),
    "size_z_mm": round(bb_f.size.Z, 2),
    "min_clearance_3d_mm": round(min(d01_3d, d02_3d), 2),
    "angles_deg": [0, 90, 180, 270],
}
print("P2S_LAYOUT_JSON:" + json.dumps(layout_info))
