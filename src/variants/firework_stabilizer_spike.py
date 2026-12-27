import math
from build123d import *

# =============================================================================
# Parametric Firework Cake Lawn Stabilizer ("Podpórka L z kolcem na trawnik")
# Print orientation: FLAT ON ITS SIDE (XY plane on build plate, Z = PART_WIDTH)
# - Zero supports required (peg hole uses 45-deg self-supporting teardrop)
# - Layer lines run continuously along upright, foot, diagonal brace & spike
# - Universal fit: print 4 copies and place one on each side of any square cake
# =============================================================================

# --- Primary Parametric Dimensions (mm) ---
PART_WIDTH = 14.0          # Contact width along firework face (print height Z)
UPRIGHT_HEIGHT = 100.0     # Vertical support height along firework wall
UPRIGHT_THICK = 4.8        # Upright arm thickness
FOOT_LENGTH = 72.0         # Outward horizontal foot length (from cake face X=0)
FOOT_THICK = 5.5           # Horizontal foot thickness
BRACE_THICK = 4.4          # Diagonal truss brace thickness
PAD_LENGTH = 23.0          # Flat peg/step pad length at outer toe of foot

# Under-cake tongue (cake weight pins bracket down)
TONGUE_LENGTH = 20.0       # Distance sliding under cake (-X)
TONGUE_THICK = 2.6         # Thin tongue thickness (slides easily on grass)
TONGUE_BEVEL = 1.6         # Front lead-in bevel length

# Ground spike (pushed into lawn directly below upright/corner load path)
SPIKE_LENGTH = 75.0        # Depth below ground line (Y < 0)
SPIKE_ROOT_X1 = 2.0        # Inner root X (clears cake bottom corner)
SPIKE_ROOT_X2 = 16.5       # Outer root X (14.5 mm wide sturdy root)
SPIKE_TIP_X1 = 7.5         # Tip inner X (3.0 mm durable blunt-chisel tip)
SPIKE_TIP_X2 = 10.5        # Tip outer X

# Backup peg/nail hole in outer pad (for frozen ground / extra anchoring)
PEG_HOLE_DIA = 6.5         # Fits standard tent pegs (4-6 mm) & large nails
PEG_HOLE_X = FOOT_LENGTH - PAD_LENGTH * 0.5  # Centered in flat outer pad

# Top tape/band retention lip (holds optional tape/elastic/cord around 4 brackets)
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


def spike_outer_x(d: float) -> float:
    return SPIKE_ROOT_X2 + (SPIKE_TIP_X2 - SPIKE_ROOT_X2) * (d / SPIKE_LENGTH)


outer_pts = [
    (-TONGUE_LENGTH, 0.0),
    (SPIKE_ROOT_X1, 0.0),
    (SPIKE_TIP_X1, -SPIKE_LENGTH),
    (SPIKE_TIP_X2, -SPIKE_LENGTH),
    # 2 subtle anti-pullout grip steps along outer spike edge
    (spike_outer_x(49.0), -49.0),
    (spike_outer_x(45.0) + 1.4, -45.0),
    (spike_outer_x(45.0), -44.0),
    (spike_outer_x(27.0), -27.0),
    (spike_outer_x(23.0) + 1.4, -23.0),
    (spike_outer_x(23.0), -22.0),
    (SPIKE_ROOT_X2, 0.0),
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

        spike_root_verts = sk_main.vertices().filter_by(
            lambda v: abs(v.Y) < 0.1 and (
                abs(v.X - SPIKE_ROOT_X1) < 0.1 or abs(v.X - SPIKE_ROOT_X2) < 0.1
            )
        )
        fillet(spike_root_verts, radius=3.0)

        junction_verts = sk_main.vertices().filter_by(
            lambda v: (abs(v.X - BRACE_BOT_X) < 0.1 and abs(v.Y - BRACE_BOT_Y) < 0.1)
            or (abs(v.X) < 0.1 and abs(v.Y - UPRIGHT_HEIGHT) < 0.1)
            or (abs(v.X - (UPRIGHT_THICK + TOP_LIP_PROTRUDE)) < 0.1 and abs(v.Y - UPRIGHT_HEIGHT) < 0.1)
            or (abs(v.X - FOOT_LENGTH) < 0.1 and abs(v.Y - FOOT_THICK) < 0.1)
        )
        fillet(junction_verts, radius=1.5)

    extrude(amount=PART_WIDTH)

    # 45-deg self-supporting teardrop peg/nail hole through outer pad (axis = Y, peak = +Z)
    r_peg = PEG_HOLE_DIA / 2.0
    zc = PART_WIDTH * 0.46  # 6.44 mm -> 3.19 mm bottom wall, 2.96 mm top wall above apex
    s = r_peg / math.sqrt(2.0)
    z_peak = zc + r_peg * math.sqrt(2.0)

    peg_plane = Plane(origin=(PEG_HOLE_X, FOOT_THICK + 1.0, 0.0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    with BuildSketch(peg_plane) as sk_peg:
        with BuildLine():
            CenterArc((0.0, zc), r_peg, start_angle=135.0, arc_size=270.0)
            Line((s, zc + s), (0.0, z_peak))
            Line((0.0, z_peak), (-s, zc + s))
        make_face()
    extrude(amount=FOOT_THICK + 2.0, mode=Mode.SUBTRACT)

    # Light 45-deg chamfer on top face (Z = PART_WIDTH); build-plate face Z = 0 stays flat
    top_edges = bp.faces().filter_by(Axis.Z).sort_by(Axis.Z)[-1].edges()
    safe_top_edges = top_edges.filter_by(lambda e: e.length > 2.2)
    chamfer(safe_top_edges, length=0.8)

part = bp.part
part.label = "firework_stabilizer_spike"
