import math
from build123d import *

# =============================================================================
# Parametric Ground-First Firework Cake Stabilizer ("Podpórka L szeroka na trawnik")
# Designed for cold / compacted winter lawns:
# - Primary stability comes from resting SOLIDLY ON THE GROUND:
#     * Long 105 mm outward ground foot + 36 mm under-cake tongue (141 mm total base!)
#     * Wide 18 mm sole resists sideways wobble on uneven grass
#     * Cake's own weight pins the 36 mm tongue down
# - Secondary anti-slip grip from 3 THIN, GENUINELY POINTY (18 mm) spikes
#   tapered in BOTH axes to a sharp 0.8 x 1.2 mm tip so they pierce compacted turf
# - Print orientation: FLAT ON ITS SIDE (Z=0 on bed, Z=PART_WIDTH height)
#   -> 0% overhangs, ZERO supports, continuous filament strength along L-truss
# =============================================================================

# --- Primary Parametric Dimensions (mm) ---
PART_WIDTH = 18.0          # Wide ground sole & contact width (print height Z)
UPRIGHT_HEIGHT = 100.0     # Vertical backrest height along firework cake
UPRIGHT_THICK = 4.6        # Upright arm thickness
FOOT_LENGTH = 105.0        # Long outward ground foot for wide anti-tip base
FOOT_THICK = 5.5           # Horizontal foot thickness
BRACE_THICK = 4.2          # Diagonal truss strut thickness
PAD_LENGTH = 27.0          # Flat outer pad at toe (for peg or resting stone/brick)

# Under-cake tongue (36 mm fits safely under any cake >= 95x95 mm without colliding)
TONGUE_LENGTH = 36.0       # Distance sliding under firework cake (-X)
TONGUE_THICK = 2.8         # Thin sturdy tongue (slides easily under cake on grass)
TONGUE_BEVEL = 2.0         # Smooth front lead-in bevel

# 3 thin, genuinely pointy turf spikes (pierce cold/compacted grass easily)
CLEAT_DEPTH = 18.0         # 18 mm slender spikes
CLEAT_ROOT_HALF_W = 2.6    # Slim 5.2 mm width at root
CLEAT_TIP_HALF_W = 0.4     # Sharp 0.8 mm (2-wall) pointy tip in XY
CLEAT_TIP_Z_THICK = 1.2    # Sharp 1.2 mm tip in Z (tapered smoothly from 18 mm)
CLEAT_XS = [14.0, 50.0, 96.0]

# Optional backup peg/nail hole in outer pad (between spike #2 and spike #3)
PEG_HOLE_DIA = 6.5
PEG_HOLE_X = 85.0

# Top tape/cord retention lip (allows wrapping tape/string around all 4 brackets + cake)
TOP_LIP_HEIGHT = 4.5
TOP_LIP_PROTRUDE = 3.0

# --- Derived Geometry ---
BRACE_TOP_X = UPRIGHT_THICK
BRACE_TOP_Y = UPRIGHT_HEIGHT - TOP_LIP_HEIGHT - 3.5
BRACE_BOT_X = FOOT_LENGTH - PAD_LENGTH
BRACE_BOT_Y = FOOT_THICK

# Compute inner triangular truss cutout (offset inward from diagonal brace)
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
    (-TONGUE_LENGTH, TONGUE_THICK - 1.4),
]

cutout_pts = [
    (cut_x_min, cut_y_min),
    (cut_bot_x, cut_y_min),
    (cut_x_min, cut_top_y),
]

with BuildPart() as bp:
    # 1. Main wide-foot L-truss profile + 3 thin pointy spikes in XY
    with BuildSketch(Plane.XY) as sk_main:
        Polygon(*outer_pts, align=None)

        # Add 3 slender, sharp triangular spikes along underside of outward foot
        for cx in CLEAT_XS:
            Polygon(
                (cx - CLEAT_ROOT_HALF_W, 0.2),
                (cx - CLEAT_TIP_HALF_W, -CLEAT_DEPTH),
                (cx + CLEAT_TIP_HALF_W, -CLEAT_DEPTH),
                (cx + CLEAT_ROOT_HALF_W, 0.2),
                align=None,
                mode=Mode.ADD,
            )

        # Subtract large triangular truss cutout
        Polygon(*cutout_pts, align=None, mode=Mode.SUBTRACT)

        # Fillet inner truss cutout corners for smooth load flow
        inner_verts = sk_main.vertices().filter_by(
            lambda v: (cut_x_min - 0.1 <= v.X <= cut_bot_x + 0.1)
            and (cut_y_min - 0.1 <= v.Y <= cut_top_y + 0.1)
        )
        fillet(inner_verts, radius=4.0)

        # Subtle root fillets where each thin spike joins the flat foot (Y == 0)
        cleat_root_verts = sk_main.vertices().filter_by(
            lambda v: abs(v.Y) < 0.15 and any(
                abs(abs(v.X - cx) - CLEAT_ROOT_HALF_W) < 0.25 for cx in CLEAT_XS
            )
        )
        fillet(cleat_root_verts, radius=1.5)

        # Clean fillets on outer junctions & corners
        junction_verts = sk_main.vertices().filter_by(
            lambda v: (abs(v.X - BRACE_BOT_X) < 0.1 and abs(v.Y - BRACE_BOT_Y) < 0.1)
            or (abs(v.X) < 0.1 and abs(v.Y - UPRIGHT_HEIGHT) < 0.1)
            or (abs(v.X - (UPRIGHT_THICK + TOP_LIP_PROTRUDE)) < 0.1 and abs(v.Y - UPRIGHT_HEIGHT) < 0.1)
            or (abs(v.X - FOOT_LENGTH) < 0.1 and abs(v.Y - FOOT_THICK) < 0.1)
        )
        fillet(junction_verts, radius=1.5)

    extrude(amount=PART_WIDTH)

    # 2. Taper the 3 spikes down to a sharp 1.2 mm tip in Z (top-side cut -> ZERO overhangs!)
    #    Bottom face Z = 0 stays 100% flat on the build plate.
    taper_plane = Plane(origin=(0.0, 0.0, 0.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    with BuildSketch(taper_plane):
        Polygon(
            (-0.3, PART_WIDTH + 2.0),
            (-CLEAT_DEPTH - 2.0, PART_WIDTH + 2.0),
            (-CLEAT_DEPTH - 2.0, CLEAT_TIP_Z_THICK),
            (-CLEAT_DEPTH, CLEAT_TIP_Z_THICK),
            (-0.3, PART_WIDTH),
            align=None,
        )
    extrude(amount=FOOT_LENGTH + 5.0, mode=Mode.SUBTRACT)

    # 3. Backup 45-deg self-supporting teardrop peg/nail hole through outer pad
    r_peg = PEG_HOLE_DIA / 2.0
    zc = PART_WIDTH * 0.46  # 8.28 mm -> 5.03 mm wall below, 5.12 mm wall above apex
    s = r_peg / math.sqrt(2.0)
    z_peak = zc + r_peg * math.sqrt(2.0)

    peg_plane = Plane(origin=(PEG_HOLE_X, FOOT_THICK + 1.0, 0.0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    with BuildSketch(peg_plane):
        with BuildLine():
            CenterArc((0.0, zc), r_peg, start_angle=135.0, arc_size=270.0)
            Line((s, zc + s), (0.0, z_peak))
            Line((0.0, z_peak), (-s, zc + s))
        make_face()
    extrude(amount=FOOT_THICK + 2.0, mode=Mode.SUBTRACT)

    # 4. Clean 0.6 mm 45-deg chamfer on upper top-face edges (Y > 1 mm); bed face Z = 0 stays flat
    top_face = bp.faces().filter_by(Axis.Z).sort_by(Axis.Z)[-1]
    safe_top_edges = top_face.edges().filter_by(lambda e: e.center().Y > 1.0 and e.length > 3.0)
    chamfer(safe_top_edges, length=0.6)

part = bp.part
part.label = "firework_stabilizer_lawn"
