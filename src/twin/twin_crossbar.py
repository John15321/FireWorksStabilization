from build123d import *

# =============================================================================
# Heavy-Duty Connected Twin-Rib Stabilizer — Universal Dovetail Cross-Bridge
# Print 2 identical bridges per twin-rib unit (8 total for a 4-side set):
# - Connects 2 parallel twin_ribs with 36 mm open bridge span (56 mm outer width)
# - Self-tightening micro-taper along each 10 mm dovetail tenon:
#     * Easy hand start at outer tip (0.45 mm/side lead-in clearance)
#     * Snug rattle-free lock as rib seats against the center shoulder stop
# - Centered Ø6.5 mm vertical hole (tent peg/nail on foot; tie-down cord on top)
# - Prints 100% flat on wide base (Z=0) with ZERO overhangs & ZERO supports
# =============================================================================

RIB_THICK = 10.0           # Matches twin_rib.RIB_THICK
INNER_SPAN = 36.0          # Open bridge gap between the two 10 mm ribs
HALF_INNER = INNER_SPAN / 2.0  # 18.0 mm
TOTAL_LEN = INNER_SPAN + 2.0 * RIB_THICK  # 56.0 mm outer width
HALF_TOTAL = TOTAL_LEN / 2.0   # 28.0 mm

# Self-tightening dovetail tenon dimensions (matching 11.4 -> 8.0 mm x 5.0 mm slot)
TENON_H = 4.70             # Clean vertical clearance inside 5.0 mm deep slot
# Snug root (at X = +-18 mm shoulder): 10.65 -> 7.60 mm (~0.20 mm/side snug PETG lock)
ROOT_BASE_W = 10.65
ROOT_TOP_W = 7.60
# Slightly slimmer outer tip (at X = +-28 mm): 10.20 -> 7.20 mm (easy hand entry)
TIP_BASE_W = 10.20
TIP_TOP_W = 7.20

# Center shoulder stop & step/peg bridge
CENTER_W = 14.5
CENTER_H = 5.4
PEG_HOLE_DIA = 6.5


def tenon_face(x_pos: float, base_w: float, top_w: float) -> Face:
    pl = Plane(origin=(x_pos, 0.0, 0.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    with BuildSketch(pl) as sk:
        Polygon(
            (-base_w / 2.0, 0.0),
            (base_w / 2.0, 0.0),
            (base_w / 2.0, 0.4),
            (top_w / 2.0, TENON_H),
            (-top_w / 2.0, TENON_H),
            (-base_w / 2.0, 0.4),
            align=None,
        )
    return sk.sketch.face()


with BuildPart() as bp:
    # 1. Left & Right self-tightening tapered dovetail tenons (lofted smoothly from shoulder to tip)
    loft([
        tenon_face(-HALF_TOTAL, TIP_BASE_W, TIP_TOP_W),
        tenon_face(-HALF_INNER + 0.5, ROOT_BASE_W, ROOT_TOP_W),
    ])
    loft([
        tenon_face(HALF_INNER - 0.5, ROOT_BASE_W, ROOT_TOP_W),
        tenon_face(HALF_TOTAL, TIP_BASE_W, TIP_TOP_W),
    ])

    # 2. Center shoulder stop + boot step/peg bridge (X from -18 to +18 mm)
    yz_center = Plane(origin=(-HALF_INNER, 0.0, 0.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    with BuildSketch(yz_center):
        Polygon(
            (-CENTER_W / 2.0, 0.0),
            (CENTER_W / 2.0, 0.0),
            (CENTER_W / 2.0, 0.8),
            (CENTER_W / 2.0 - 1.2, CENTER_H),
            (-(CENTER_W / 2.0 - 1.2), CENTER_H),
            (-CENTER_W / 2.0, 0.8),
            align=None,
        )
    extrude(amount=INNER_SPAN)

    # 3. Centered Ø6.5 mm vertical hole through center bridge (true circle along Z -> 0 overhangs!)
    with BuildSketch(Plane.XY):
        Circle(radius=PEG_HOLE_DIA / 2.0)
    extrude(amount=CENTER_H + 2.0, mode=Mode.SUBTRACT)

    # 4. Crisp 0.45 mm lead-in chamfer on top/side edges of both outer tenon ends
    end_edges = bp.faces().filter_by(Axis.X).filter_by(
        lambda f: abs(abs(f.center().X) - HALF_TOTAL) < 0.1
    ).edges().filter_by(lambda e: e.center().Z > 0.5)
    chamfer(end_edges, length=0.45)

part = bp.part
part.label = "twin_crossbar"
