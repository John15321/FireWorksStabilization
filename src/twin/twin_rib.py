import math
from build123d import *

# =============================================================================
# Heavy-Duty Connected Twin-Rib Firework Stabilizer — Rib Part (print 2 per side)
# Connects in pairs via 2 identical self-tightening dovetail bridges (56 mm wide):
# - Dual-rib frame eliminates sideways wobble on uneven winter grass
# - 6 short, razor-spiky 8 mm turf cleats per side (24 total): bites cleanly into
#   hard/compacted winter ground so the flat 125 mm foot always seats flush!
# - 20 mm under-cake tongues clear each other even on small 100 x 100 mm cakes
# - Prints 100% flat on side (Z=0..10 mm) with 0% overhangs & ZERO supports
# =============================================================================

# --- Primary Parametric Dimensions (mm) ---
RIB_THICK = 10.0           # Slim 10 mm rib (two ribs spaced 56 mm outer = ultra rigid!)
UPRIGHT_HEIGHT = 100.0
UPRIGHT_THICK = 4.6
FOOT_LENGTH = 105.0
FOOT_THICK = 5.5
BRACE_THICK = 4.2

# Under-cake tongue (20 mm + 28 mm half-span = 48 mm < 50 mm -> clears even on 100x100 cakes!)
TONGUE_LENGTH = 20.0
TONGUE_THICK = 2.8
TONGUE_BEVEL = 1.8

# 3 short, genuinely spiky 8 mm turf cleats per rib (6 per side, 24 total)
# Short enough to seat fully into hard winter ground so the flat foot rests flush!
CLEAT_DEPTH = 8.0          # Short 8 mm spiky cleats (no wobbly stilts on hard soil!)
CLEAT_ROOT_HALF_W = 2.0    # Slim 4.0 mm root
CLEAT_TIP_HALF_W = 0.35    # Razor-spiky 0.7 mm needle tip in XY
CLEAT_TIP_Z_THICK = 0.9    # Sharp 0.9 mm tip in Z (steep top-side taper -> 0 overhangs!)
CLEAT_XS = [14.0, 48.0, 96.0]

# Identical trapezoidal dovetail slots (for universal self-tightening cross-bridges)
DOVE_DEPTH = 5.0
DOVE_OPEN_W = 8.0
DOVE_BASE_W = 11.4

# Slot 1: Outer foot crossbar slot (centered at X = 84.0, foot pad raised to Y = 8.5)
FOOT_SLOT_X = 84.0
FOOT_PAD_H = 8.5
FOOT_PAD_X1 = 74.0
FOOT_PAD_X2 = 95.0

# Slot 2: Upper backrest crossbar slot (centered at Y = 84.0, boss thickened to X = 9.0)
UP_SLOT_Y = 84.0
UP_BOSS_X = 9.0
UP_BOSS_Y1 = 74.0
UP_BOSS_Y2 = 94.0

# Top tape/cord retention lip
TOP_LIP_HEIGHT = 4.5
TOP_LIP_PROTRUDE = 3.0

# Diagonal brace connects just below upper boss to just before foot pad
BRACE_TOP_X = UPRIGHT_THICK
BRACE_TOP_Y = UP_BOSS_Y1 + 1.0
BRACE_BOT_X = FOOT_PAD_X1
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
    (FOOT_PAD_X2 + 2.0, FOOT_THICK),
    (FOOT_PAD_X2, FOOT_PAD_H),
    (FOOT_PAD_X1, FOOT_PAD_H),
    (BRACE_BOT_X, BRACE_BOT_Y),
    (BRACE_TOP_X, BRACE_TOP_Y),
    (UP_BOSS_X, UP_BOSS_Y1 + 2.0),
    (UP_BOSS_X, UP_BOSS_Y2),
    (UPRIGHT_THICK, UPRIGHT_HEIGHT - TOP_LIP_HEIGHT),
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

foot_dove_pts = [
    (FOOT_SLOT_X - DOVE_OPEN_W / 2.0, FOOT_PAD_H + 0.5),
    (FOOT_SLOT_X + DOVE_OPEN_W / 2.0, FOOT_PAD_H + 0.5),
    (FOOT_SLOT_X + DOVE_OPEN_W / 2.0, FOOT_PAD_H),
    (FOOT_SLOT_X + DOVE_BASE_W / 2.0, FOOT_PAD_H - DOVE_DEPTH),
    (FOOT_SLOT_X - DOVE_BASE_W / 2.0, FOOT_PAD_H - DOVE_DEPTH),
    (FOOT_SLOT_X - DOVE_OPEN_W / 2.0, FOOT_PAD_H),
]

up_dove_pts = [
    (UP_BOSS_X + 0.5, UP_SLOT_Y - DOVE_OPEN_W / 2.0),
    (UP_BOSS_X + 0.5, UP_SLOT_Y + DOVE_OPEN_W / 2.0),
    (UP_BOSS_X, UP_SLOT_Y + DOVE_OPEN_W / 2.0),
    (UP_BOSS_X - DOVE_DEPTH, UP_SLOT_Y + DOVE_BASE_W / 2.0),
    (UP_BOSS_X - DOVE_DEPTH, UP_SLOT_Y - DOVE_BASE_W / 2.0),
    (UP_BOSS_X, UP_SLOT_Y - DOVE_OPEN_W / 2.0),
]

with BuildPart() as bp:
    with BuildSketch(Plane.XY) as sk:
        Polygon(*outer_pts, align=None)

        # Add 3 short, genuinely spiky 8 mm cleats
        for cx in CLEAT_XS:
            Polygon(
                (cx - CLEAT_ROOT_HALF_W, 0.2),
                (cx - CLEAT_TIP_HALF_W, -CLEAT_DEPTH),
                (cx + CLEAT_TIP_HALF_W, -CLEAT_DEPTH),
                (cx + CLEAT_ROOT_HALF_W, 0.2),
                align=None,
                mode=Mode.ADD,
            )

        Polygon(*cutout_pts, align=None, mode=Mode.SUBTRACT)
        Polygon(*foot_dove_pts, align=None, mode=Mode.SUBTRACT)
        Polygon(*up_dove_pts, align=None, mode=Mode.SUBTRACT)

        inner_verts = sk.vertices().filter_by(
            lambda v: (cut_x_min - 0.1 <= v.X <= cut_bot_x + 0.1)
            and (cut_y_min - 0.1 <= v.Y <= cut_top_y + 0.1)
        )
        fillet(inner_verts, radius=3.8)

        cleat_root_verts = sk.vertices().filter_by(
            lambda v: abs(v.Y) < 0.15 and any(
                abs(abs(v.X - cx) - CLEAT_ROOT_HALF_W) < 0.25 for cx in CLEAT_XS
            )
        )
        fillet(cleat_root_verts, radius=1.0)

        dove_inner_verts = sk.vertices().filter_by(
            lambda v: (abs(v.Y - (FOOT_PAD_H - DOVE_DEPTH)) < 0.15 and abs(v.X - FOOT_SLOT_X) < DOVE_BASE_W)
            or (abs(v.X - (UP_BOSS_X - DOVE_DEPTH)) < 0.15 and abs(v.Y - UP_SLOT_Y) < DOVE_BASE_W)
        )
        fillet(dove_inner_verts, radius=0.5)

    extrude(amount=RIB_THICK)

    # Top-side steep taper on all 3 cleats down to razor-sharp 0.9 mm Z-tip (ZERO overhangs!)
    taper_plane = Plane(origin=(0.0, 0.0, 0.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    with BuildSketch(taper_plane):
        Polygon(
            (-0.3, RIB_THICK + 2.0),
            (-CLEAT_DEPTH - 2.0, RIB_THICK + 2.0),
            (-CLEAT_DEPTH - 2.0, CLEAT_TIP_Z_THICK),
            (-CLEAT_DEPTH, CLEAT_TIP_Z_THICK),
            (-0.3, RIB_THICK),
            align=None,
        )
    extrude(amount=FOOT_LENGTH + 5.0, mode=Mode.SUBTRACT)

part = bp.part
part.label = "twin_rib"
