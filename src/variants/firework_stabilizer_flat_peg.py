import math
from build123d import *

# =============================================================================
# Parametric Firework Cake Stabilizer - Flat Base + Peg/Brick Variant
# ("Podpórka L płaska na zmarzniętą ziemię / kostkę - pod śledź lub cegłę")
# Print orientation: FLAT ON ITS SIDE (XY plane on build plate, Z = PART_WIDTH)
# - Zero supports required (peg holes use 45-deg self-supporting teardrops)
# - Use on frozen lawn (drive nails/tent pegs through holes) or hard pavement
#   (place a brick/stone across the extended outer foot)
# =============================================================================

PART_WIDTH = 14.0
UPRIGHT_HEIGHT = 100.0
UPRIGHT_THICK = 4.8
FOOT_LENGTH = 85.0         # Longer flat foot for 2 peg holes or resting a brick/stone
FOOT_THICK = 5.5
BRACE_THICK = 4.4
PAD_LENGTH = 36.0          # Flat outer pad for 2 peg holes or stone/brick weight

TONGUE_LENGTH = 22.0       # Under-cake tongue (cake weight pins bracket down)
TONGUE_THICK = 2.6
TONGUE_BEVEL = 1.6

PEG_HOLE_DIA = 6.5
PEG_HOLE_XS = [FOOT_LENGTH - 26.0, FOOT_LENGTH - 10.0]

TOP_LIP_HEIGHT = 4.5
TOP_LIP_PROTRUDE = 3.0

BRACE_TOP_X = UPRIGHT_THICK
BRACE_TOP_Y = UPRIGHT_HEIGHT - TOP_LIP_HEIGHT - 3.5
BRACE_BOT_X = FOOT_LENGTH - PAD_LENGTH
BRACE_BOT_Y = FOOT_THICK

dx = BRACE_BOT_X - BRACE_TOP_X
dy = BRACE_BOT_Y - BRACE_TOP_Y
brace_len = math.hypot(dx, dy)
a = -dy / brace_len
b = dx / brace_len
c = -(a * BRACE_TOP_X + b * BRACE_TOP_Y)

cut_x_min = UPRIGHT_THICK
cut_y_min = FOOT_THICK
cut_top_y = (-BRACE_THICK - c - a * cut_x_min) / b
cut_bot_x = (-BRACE_THICK - c - b * cut_y_min) / a

outer_pts = [
    (-TONGUE_LENGTH, 0.0),
    (FOOT_LENGTH, 0.0),
    (FOOT_LENGTH, FOOT_THICK),
    (BRACE_BOT_X, BRACE_BOT_Y),
    (BRACE_TOP_X, BRACE_TOP_Y),
    (BRACE_TOP_X, UPRIGHT_HEIGHT - TOP_LIP_HEIGHT),
    (UPRIGHT_THICK + TOP_LIP_PROTRUDE, UPRIGHT_HEIGHT - TOP_LIP_HEIGHT),
    (UPRIGHT_THICK + TOP_LIP_PROTRUDE, UPRIGHT_HEIGHT),
    (0.0, UPRIGHT_HEIGHT),
    (0.0, TONGUE_THICK),
    (-TONGUE_LENGTH + TONGUE_BEVEL, TONGUE_THICK),
    (-TONGUE_LENGTH, TONGUE_THICK - 1.2),
]

cutout_pts = [
    (cut_x_min, cut_y_min),
    (cut_bot_x, cut_y_min),
    (cut_x_min, cut_top_y),
]

with BuildPart() as bp:
    with BuildSketch(Plane.XY) as sk_main:
        Polygon(*outer_pts, align=None)
        Polygon(*cutout_pts, align=None, mode=Mode.SUBTRACT)

        inner_verts = sk_main.vertices().filter_by(
            lambda v: (cut_x_min - 0.1 <= v.X <= cut_bot_x + 0.1)
            and (cut_y_min - 0.1 <= v.Y <= cut_top_y + 0.1)
        )
        fillet(inner_verts, radius=3.5)

        junction_verts = sk_main.vertices().filter_by(
            lambda v: (abs(v.X - BRACE_BOT_X) < 0.1 and abs(v.Y - BRACE_BOT_Y) < 0.1)
            or (abs(v.X) < 0.1 and abs(v.Y - UPRIGHT_HEIGHT) < 0.1)
            or (abs(v.X - (UPRIGHT_THICK + TOP_LIP_PROTRUDE)) < 0.1 and abs(v.Y - UPRIGHT_HEIGHT) < 0.1)
            or (abs(v.X - FOOT_LENGTH) < 0.1 and abs(v.Y - FOOT_THICK) < 0.1)
        )
        fillet(junction_verts, radius=1.5)

    extrude(amount=PART_WIDTH)

    r_peg = PEG_HOLE_DIA / 2.0
    zc = PART_WIDTH * 0.46
    s = r_peg / math.sqrt(2.0)
    z_peak = zc + r_peg * math.sqrt(2.0)

    for px in PEG_HOLE_XS:
        peg_plane = Plane(origin=(px, FOOT_THICK + 1.0, 0.0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
        with BuildSketch(peg_plane):
            with BuildLine():
                CenterArc((0.0, zc), r_peg, start_angle=135.0, arc_size=270.0)
                Line((s, zc + s), (0.0, z_peak))
                Line((0.0, z_peak), (-s, zc + s))
            make_face()
        extrude(amount=FOOT_THICK + 2.0, mode=Mode.SUBTRACT)

    top_edges = bp.faces().filter_by(Axis.Z).sort_by(Axis.Z)[-1].edges()
    safe_top_edges = top_edges.filter_by(lambda e: e.length > 2.2)
    chamfer(safe_top_edges, length=0.8)

part = bp.part
part.label = "firework_stabilizer_flat_peg"
