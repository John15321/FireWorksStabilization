"""
Generates the fully parametric native FreeCAD (.FCStd) document for the
Side-Printed Continuous-Fiber Bio-Organic Monolith Firework Cake Stabilizer:
  cad/firework_stabilizer_monolith_parametric.FCStd

Features:
  1. `Params` Spreadsheet with user-editable green cells and auto-computed derived
     formulas driving every structural dimension (width, height, foot, concave arch,
     45-deg vaulted top trabecular wall, 5 split 42.5-deg bio-feather tongues,
     8 alternating 48-deg gusseted needle darts, and the 4-side Orkan preview).
  2. `BioMonolith` (PartDesign::Body) built natively in its flat side-print frame
     (Z = 0..Width, 0 supports, 0 brim) with expression-driven Sketcher, Pad,
     Pocket, SubtractiveLoft (45-deg vaulted ceiling), and AdditiveLoft features.
  3. `Orkan4Side_Preview` (App::Part) containing 4 live `App::Link` instances of
     `BioMonolith` plus an expression-driven 95 x 95 x 120 mm Triplex Orkan
     reference cake.
  4. Built-in live parametric recompute stress test.

Run via:
  freecadcmd src/monolith/build_freecad_parametric.py
"""
from __future__ import annotations

import math
from pathlib import Path
import FreeCAD as App
import Part
import Sketcher

REPO_ROOT = (
    Path(__file__).resolve().parent.parent.parent
    if "__file__" in globals()
    else Path.cwd()
)
OUT_FCSTD = REPO_ROOT / "cad" / "firework_stabilizer_monolith_parametric.FCStd"
OUT_FCSTD.parent.mkdir(parents=True, exist_ok=True)


def _eval_num(body, expr: str) -> float:
    q = body.evalExpression(expr)
    return float(q.Value) if hasattr(q, "Value") else float(q)


def _get_origin_plane(body, role_name: str):
    return next(
        f for f in body.Origin.OriginFeatures
        if f.Role == role_name or f.Name.startswith(role_name)
    )


def _attach_sketch(
    body,
    name: str,
    plane_role: str,
    offset_x: str | None = None,
    offset_y: str | None = None,
    offset_z: str | None = None,
    rot_axis: App.Vector | None = None,
    rot_angle_deg: float = 0.0,
):
    sk = body.newObject("Sketcher::SketchObject", name)
    sk.AttachmentSupport = [(_get_origin_plane(body, plane_role), "")]
    sk.MapMode = "FlatFace"
    if rot_axis is not None and abs(rot_angle_deg) > 1e-9:
        sk.AttachmentOffset = App.Placement(
            App.Vector(0, 0, 0), App.Rotation(rot_axis, rot_angle_deg)
        )
    if offset_x:
        sk.setExpression("AttachmentOffset.Base.x", offset_x)
    if offset_y:
        sk.setExpression("AttachmentOffset.Base.y", offset_y)
    if offset_z:
        sk.setExpression("AttachmentOffset.Base.z", offset_z)
    return sk


def _pin_point(sk, body, geo_idx: int, pos_id: int, ex: str, ey: str) -> None:
    vx = _eval_num(body, ex)
    vy = _eval_num(body, ey)
    cx = sk.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, geo_idx, pos_id, vx))
    sk.setExpression(f"Constraints[{cx}]", ex)
    cy = sk.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, geo_idx, pos_id, vy))
    sk.setExpression(f"Constraints[{cy}]", ey)


def _add_closed_poly(sk, body, pts_exprs: list[tuple[str, str]]) -> list[int]:
    n = len(pts_exprs)
    seeds = [(_eval_num(body, ex), _eval_num(body, ey)) for ex, ey in pts_exprs]
    idxs: list[int] = []
    for i in range(n):
        x1, y1 = seeds[i]
        x2, y2 = seeds[(i + 1) % n]
        if math.hypot(x2 - x1, y2 - y1) < 1e-6:
            raise ValueError(f"Zero-length segment in {sk.Name} at {i}")
        idxs.append(
            sk.addGeometry(Part.LineSegment(App.Vector(x1, y1, 0), App.Vector(x2, y2, 0)), False)
        )
    for i in range(n):
        sk.addConstraint(Sketcher.Constraint("Coincident", idxs[i], 2, idxs[(i + 1) % n], 1))
    for i in range(n):
        ex, ey = pts_exprs[i]
        _pin_point(sk, body, idxs[i], 1, ex, ey)
    return idxs


def _add_arc_3pt(
    sk,
    body,
    p1_e: tuple[str, str],
    pm_e: tuple[str, str],
    p2_e: tuple[str, str],
) -> tuple[int, int, int]:
    """Add an ArcOfCircle from p1 -> pm -> p2 in strictly CCW order so Sketcher keeps the exact arc."""
    p1 = App.Vector(_eval_num(body, p1_e[0]), _eval_num(body, p1_e[1]), 0)
    pm = App.Vector(_eval_num(body, pm_e[0]), _eval_num(body, pm_e[1]), 0)
    p2 = App.Vector(_eval_num(body, p2_e[0]), _eval_num(body, p2_e[1]), 0)
    cross_z = (pm.x - p1.x) * (p2.y - pm.y) - (pm.y - p1.y) * (p2.x - pm.x)
    if cross_z >= 0.0:
        idx = sk.addGeometry(Part.ArcOfCircle(p1, pm, p2), False)
        return idx, 1, 2
    idx = sk.addGeometry(Part.ArcOfCircle(p2, pm, p1), False)
    return idx, 2, 1


def _add_vertical_bio_leaf_loop(sk, body, cx_e: str, cz_e: str, wid_e: str, hz_e: str) -> None:
    """Vesica-piscis bio-leaf with pointed crowns aligned strictly along local +/-Y (+Z_print)."""
    p_b_e = (cx_e, f"({cz_e}) - ({hz_e}) / 2")
    p_t_e = (cx_e, f"({cz_e}) + ({hz_e}) / 2")
    p_l_e = (f"({cx_e}) - ({wid_e}) / 2", cz_e)
    p_r_e = (f"({cx_e}) + ({wid_e}) / 2", cz_e)

    # CCW order: right arc p_b -> p_r -> p_t, left arc p_t -> p_l -> p_b
    arc_r, rb, rt = _add_arc_3pt(sk, body, p_b_e, p_r_e, p_t_e)
    arc_l, lt, lb = _add_arc_3pt(sk, body, p_t_e, p_l_e, p_b_e)

    sk.addConstraint(Sketcher.Constraint("Coincident", arc_r, rb, arc_l, lb))
    sk.addConstraint(Sketcher.Constraint("Coincident", arc_r, rt, arc_l, lt))
    _pin_point(sk, body, arc_r, rb, p_b_e[0], p_b_e[1])
    _pin_point(sk, body, arc_r, rt, p_t_e[0], p_t_e[1])

    p_r = App.Vector(_eval_num(body, p_r_e[0]), _eval_num(body, p_r_e[1]), 0)
    pt_r = sk.addGeometry(Part.Point(p_r), True)
    _pin_point(sk, body, pt_r, 1, p_r_e[0], p_r_e[1])
    sk.addConstraint(Sketcher.Constraint("PointOnObject", pt_r, 1, arc_r))

    p_l = App.Vector(_eval_num(body, p_l_e[0]), _eval_num(body, p_l_e[1]), 0)
    pt_l = sk.addGeometry(Part.Point(p_l), True)
    _pin_point(sk, body, pt_l, 1, p_l_e[0], p_l_e[1])
    sk.addConstraint(Sketcher.Constraint("PointOnObject", pt_l, 1, arc_l))


def _add_rect_box(sk, body, x0_e: str, x1_e: str, y0_e: str, y1_e: str) -> None:
    _add_closed_poly(sk, body, [(x0_e, y0_e), (x1_e, y0_e), (x1_e, y1_e), (x0_e, y1_e)])


def _populate_params_spreadsheet(doc):
    sh = doc.addObject("Spreadsheet::Sheet", "Params")
    sh.Label = "Params"

    sh.set("A1", "Parameter")
    sh.set("B1", "Value")
    sh.set("C1", "Unit")
    sh.set("D1", "Description")
    sh.setStyle("A1:D1", "bold")
    sh.setBackground("A1:D1", (0.85, 0.90, 0.95, 1.0))

    inputs = [
        ("Width",           "64.0",  "mm", "Print Z height & monolithic width (maxed for >= 95x95 mm cakes)"),
        ("UprightHeight",   "96.0",  "mm", "Vertical backrest height along firework cake wall"),
        ("FootLength",      "100.0", "mm", "Outward horizontal ground foot length"),
        ("UprightThick",    "3.0",   "mm", "Backrest shell wall thickness (3 PETG perimeters)"),
        ("FootThick",       "3.6",   "mm", "Spike-anchoring foot deck thickness"),
        ("SideWebThick",    "4.0",   "mm", "Bed-side & vaulted top-side trabecular wall thickness"),
        ("VaultHeight",     "13.5",  "mm", "45-deg vaulted Gothic ceiling rise into top trabecular wall"),
        ("ArchMidFracX",    "0.380", "",   "Concave outer bio-arch midpoint X fraction of FootLength"),
        ("ArchMidFracY",    "0.375", "",   "Concave outer bio-arch midpoint Y fraction of UprightHeight"),
        ("ArchShellOffset", "2.8",   "mm", "Hollow core inner arc offset from outer arch midpoint"),
        ("TongueThick",     "3.0",   "mm", "Under-cake perimeter-tied flex panel thickness (continuous XY fibers)"),
        ("TongueMiterLim",  "44.5",  "mm", "45-deg corner miter limit (half-cake minus clearance)"),
        ("TongueMaxLen",    "36.5",  "mm", "Maximum center tongue reach under the cake"),
        ("TongueGusset",    "2.6",   "mm", "Continuous unbroken 64 mm in-plane triangular root gusset size"),
        ("TongueRimW",      "4.5",   "mm", "Continuous outer tie-rim & root band width uniting all flex ribs"),
        ("SlotDZ",          "3.4",   "mm", "Vertical Z gap of the 5 closed diagonal 42.5-deg flex windows"),
        ("SpikeBaseX",      "5.4",   "mm", "Needle dart root width along X"),
        ("SpikeDepth",      "14.0",  "mm", "Needle dart penetration depth"),
        ("SpikeTipX",       "0.85",  "mm", "Needle dart sharp tip width along X"),
        ("SpikeTipZ",       "1.00",  "mm", "Needle dart sharp tip height along Z"),
        ("PreviewCakeW",    "95.0",  "mm", "Reference cake width for 4-side preview (95 mm = Orkan)"),
        ("PreviewCakeH",    "120.0", "mm", "Reference cake height for 4-side preview"),
    ]

    row = 2
    input_rows: dict[str, int] = {}
    for alias, val, unit, desc in inputs:
        sh.set(f"A{row}", alias)
        sh.set(f"B{row}", val)
        sh.setAlias(f"B{row}", alias)
        sh.set(f"C{row}", unit)
        sh.set(f"D{row}", desc)
        sh.setBackground(f"B{row}", (0.92, 0.98, 0.92, 1.0))
        input_rows[alias] = row
        row += 1

    row += 1
    sh.set(f"A{row}", "Derived (Auto-Computed)")
    sh.setStyle(f"A{row}:D{row}", "bold")
    sh.setBackground(f"A{row}:D{row}", (0.94, 0.94, 0.94, 1.0))
    row += 1

    derived = [
        ("HalfWidth",      "=Width / 2",                              "mm", "Half monolith width"),
        ("VaultStartZ",    "=Width - SideWebThick - VaultHeight",     "mm", "Z where 45-deg top vault begins"),
        ("VaultEndZ",      "=Width - SideWebThick",                   "mm", "Z where top trabecular wall begins"),
        ("CoreSpan",       "=VaultStartZ - SideWebThick",             "mm", "Open hollow core span along Z"),
        ("ArchTopX",       "=UprightThick + 5.5",                     "mm", "Concave arch upper tangent point X"),
        ("ArchTopY",       "=UprightHeight - 5.0",                    "mm", "Concave arch upper tangent point Y"),
        ("ArchBotX",       "=FootLength - 5.5",                       "mm", "Concave arch lower tangent point X"),
        ("ArchBotY",       "=FootThick + 5.0",                        "mm", "Concave arch lower tangent point Y"),
        ("ArchMidX",       "=FootLength * ArchMidFracX",              "mm", "Concave outer bio-arch midpoint X"),
        ("ArchMidY",       "=UprightHeight * ArchMidFracY",           "mm", "Concave outer bio-arch midpoint Y"),
        ("HollowBotX",     "=FootLength - 15.5",                      "mm", "Hollow core bottom toe vertex X"),
        ("HollowTopY",     "=UprightHeight - 15.5",                   "mm", "Hollow core top vertex Y"),
        ("HollowMidX",     "=ArchMidX - ArchShellOffset",             "mm", "Hollow core concave arc midpoint X"),
        ("HollowMidY",     "=ArchMidY - ArchShellOffset",             "mm", "Hollow core concave arc midpoint Y"),
        ("TongueEdgeL",    "=TongueMiterLim - HalfWidth",             "mm", "Mitered tongue reach at Z = 0 and Z = Width"),
        ("TongueKneeZ1",   "=HalfWidth - (TongueMiterLim - TongueMaxLen)", "mm", "Lower miter knee Z"),
        ("TongueKneeZ2",   "=HalfWidth + (TongueMiterLim - TongueMaxLen)", "mm", "Upper miter knee Z"),
        ("SpikeUnderDZ",   "=(SpikeDepth + 0.8) * 1.06",              "mm", "48-deg self-supporting -Z spike root rib height"),
        ("PreviewHalfCake","=PreviewCakeW / 2",                       "mm", "Half width of reference cake"),
    ]

    for alias, formula, unit, desc in derived:
        sh.set(f"A{row}", alias)
        sh.set(f"B{row}", formula)
        sh.setAlias(f"B{row}", alias)
        sh.set(f"C{row}", unit)
        sh.set(f"D{row}", desc)
        row += 1

    return sh, input_rows


def _build_hollow_sketch(body, name: str, z_expr: str, inset_mm: float = 0.0):
    sk = _attach_sketch(body, name, "XY_Plane", offset_z=z_expr)
    if inset_mm <= 1e-6:
        pts = [
            ("Params.UprightThick", "Params.FootThick"),
            ("Params.HollowBotX",   "Params.FootThick"),
            ("Params.UprightThick", "Params.HollowTopY"),
        ]
        mid_e = ("Params.HollowMidX", "Params.HollowMidY")
    else:
        # Shrink hollow core inward by inset_mm along all 3 boundaries (45-deg vaulted ceiling!)
        pts = [
            (f"Params.UprightThick + {inset_mm:.2f}", f"Params.FootThick + {inset_mm:.2f}"),
            (f"Params.HollowBotX - {inset_mm * 2.2:.2f}", f"Params.FootThick + {inset_mm:.2f}"),
            (f"Params.UprightThick + {inset_mm:.2f}", f"Params.HollowTopY - {inset_mm * 2.2:.2f}"),
        ]
        mid_e = (f"Params.HollowMidX - {inset_mm * 0.72:.2f}", f"Params.HollowMidY - {inset_mm * 0.72:.2f}")

    spts = [(_eval_num(body, ex), _eval_num(body, ey)) for ex, ey in pts]
    l0 = sk.addGeometry(Part.LineSegment(App.Vector(*spts[0], 0), App.Vector(*spts[1], 0)), False)
    arc, a_s, a_e = _add_arc_3pt(sk, body, pts[1], mid_e, pts[2])
    l1 = sk.addGeometry(Part.LineSegment(App.Vector(*spts[2], 0), App.Vector(*spts[0], 0)), False)
    chain = [(l0, 1, 2), (arc, a_s, a_e), (l1, 1, 2)]
    for i in range(3):
        g_cur, _, e_cur = chain[i]
        g_nxt, s_nxt, _ = chain[(i + 1) % 3]
        sk.addConstraint(Sketcher.Constraint("Coincident", g_cur, e_cur, g_nxt, s_nxt))
    for (seg, s_id, _), (ex, ey) in zip(chain, pts):
        _pin_point(sk, body, seg, s_id, ex, ey)
    p_mid = App.Vector(_eval_num(body, mid_e[0]), _eval_num(body, mid_e[1]), 0)
    pt_mid = sk.addGeometry(Part.Point(p_mid), True)
    _pin_point(sk, body, pt_mid, 1, mid_e[0], mid_e[1])
    sk.addConstraint(Sketcher.Constraint("PointOnObject", pt_mid, 1, arc))
    return sk


def build_document():
    doc = App.newDocument("FireworkStabilizer_Monolith_Parametric")
    sh, input_rows = _populate_params_spreadsheet(doc)
    doc.recompute()

    # =========================================================================
    # 1. Primary Native Body: `BioMonolith` (Flat Side-Print Frame, Z = 0..Width)
    # =========================================================================
    body = doc.addObject("PartDesign::Body", "BioMonolith")
    body.Label = "BioMonolith"

    # 1a. Outer sweeping concave bio-arch + Pad across full Width
    sk_outer = _attach_sketch(body, "Sketch_OuterArch", "XY_Plane")
    outer_lines = [
        ("0", "0"),
        ("Params.FootLength", "0"),
        ("Params.FootLength", "Params.FootThick"),
        ("Params.ArchBotX", "Params.ArchBotY"),
        ("Params.ArchTopX", "Params.ArchTopY"),
        ("Params.UprightThick", "Params.UprightHeight"),
        ("0", "Params.UprightHeight"),
    ]
    seeds_o = [(_eval_num(body, ex), _eval_num(body, ey)) for ex, ey in outer_lines]
    l0 = sk_outer.addGeometry(Part.LineSegment(App.Vector(*seeds_o[0], 0), App.Vector(*seeds_o[1], 0)), False)
    l1 = sk_outer.addGeometry(Part.LineSegment(App.Vector(*seeds_o[1], 0), App.Vector(*seeds_o[2], 0)), False)
    l2 = sk_outer.addGeometry(Part.LineSegment(App.Vector(*seeds_o[2], 0), App.Vector(*seeds_o[3], 0)), False)
    arc_o, ao_s, ao_e = _add_arc_3pt(
        sk_outer, body, outer_lines[3], ("Params.ArchMidX", "Params.ArchMidY"), outer_lines[4]
    )
    l3 = sk_outer.addGeometry(Part.LineSegment(App.Vector(*seeds_o[4], 0), App.Vector(*seeds_o[5], 0)), False)
    l4 = sk_outer.addGeometry(Part.LineSegment(App.Vector(*seeds_o[5], 0), App.Vector(*seeds_o[6], 0)), False)
    l5 = sk_outer.addGeometry(Part.LineSegment(App.Vector(*seeds_o[6], 0), App.Vector(*seeds_o[0], 0)), False)

    chain = [(l0, 1, 2), (l1, 1, 2), (l2, 1, 2), (arc_o, ao_s, ao_e), (l3, 1, 2), (l4, 1, 2), (l5, 1, 2)]
    for i in range(len(chain)):
        g_cur, _, e_cur = chain[i]
        g_nxt, s_nxt, _ = chain[(i + 1) % len(chain)]
        sk_outer.addConstraint(Sketcher.Constraint("Coincident", g_cur, e_cur, g_nxt, s_nxt))
    for (seg, s_id, _), (ex, ey) in zip(chain, outer_lines):
        _pin_point(sk_outer, body, seg, s_id, ex, ey)
    p_mid_o = App.Vector(_eval_num(body, "Params.ArchMidX"), _eval_num(body, "Params.ArchMidY"), 0)
    pt_mid_o = sk_outer.addGeometry(Part.Point(p_mid_o), True)
    _pin_point(sk_outer, body, pt_mid_o, 1, "Params.ArchMidX", "Params.ArchMidY")
    sk_outer.addConstraint(Sketcher.Constraint("PointOnObject", pt_mid_o, 1, arc_o))

    pad_outer = body.newObject("PartDesign::Pad", "Pad_OuterShell")
    pad_outer.Profile = sk_outer
    pad_outer.setExpression("Length", "Params.Width")

    # 1b. Additive Mitered Under-Cake Tongue + Continuous In-Plane Root Gusset
    #     (Build all additive solids first before subtractive cavities/slots for rock-solid OCCT booleans)
    sk_tongue = _attach_sketch(body, "Sketch_MiteredTongue", "XZ_Plane")
    _add_closed_poly(sk_tongue, body, [
        ("2.0",                   "0"),
        ("-Params.TongueEdgeL",   "0"),
        ("-Params.TongueMaxLen",  "Params.TongueKneeZ1"),
        ("-Params.TongueMaxLen",  "Params.TongueKneeZ2"),
        ("-Params.TongueEdgeL",   "Params.Width"),
        ("2.0",                   "Params.Width"),
    ])
    pad_tongue = body.newObject("PartDesign::Pad", "Pad_MiteredTongue")
    pad_tongue.Profile = sk_tongue
    pad_tongue.Reversed = True  # Extrude +Y = TongueThick
    pad_tongue.setExpression("Length", "Params.TongueThick")

    sk_gus = _attach_sketch(body, "Sketch_TongueGusset", "XY_Plane")
    _add_closed_poly(sk_gus, body, [
        ("0.2",                  "Params.TongueThick - 0.1"),
        ("-Params.TongueGusset", "Params.TongueThick - 0.1"),
        ("0.2",                  "Params.TongueThick + Params.TongueGusset"),
    ])
    pad_gus = body.newObject("PartDesign::Pad", "Pad_TongueGusset")
    pad_gus.Profile = sk_gus
    pad_gus.setExpression("Length", "Params.Width")

    # 1c. 8 Alternating 14 mm Support-Free Side-Printed Needle Darts (3-2-3 Grid)
    spike_specs = [
        ("1", "13.0",                     "0",                    True),
        ("2", "13.0",                     "Params.HalfWidth",     False),
        ("3", "13.0",                     "Params.Width - 2.0",   False),
        ("4", "Params.FootLength * 0.48", "Params.Width * 0.281", False),
        ("5", "Params.FootLength * 0.48", "Params.Width * 0.734", False),
        ("6", "Params.FootLength - 12.0", "0",                    True),
        ("7", "Params.FootLength - 12.0", "Params.HalfWidth",     False),
        ("8", "Params.FootLength - 12.0", "Params.Width - 2.0",   False),
    ]
    for sid, sx_e, sz_e, on_bed in spike_specs:
        sk_b = _attach_sketch(body, f"Sketch_SpikeBase_{sid}", "XZ_Plane", offset_z="-0.8")
        sk_t = _attach_sketch(body, f"Sketch_SpikeTip_{sid}", "XZ_Plane", offset_z="Params.SpikeDepth")
        bx0 = f"({sx_e}) - Params.SpikeBaseX / 2"
        bx1 = f"({sx_e}) + Params.SpikeBaseX / 2"
        tx0 = f"({sx_e}) - Params.SpikeTipX / 2"
        tx1 = f"({sx_e}) + Params.SpikeTipX / 2"
        if on_bed:
            _add_rect_box(sk_b, body, bx0, bx1, "0", "Params.SpikeBaseX")
            _add_rect_box(sk_t, body, tx0, tx1, "0", "Params.SpikeTipZ")
        else:
            zb0 = f"(({sz_e}) - Params.SpikeTipZ / 2 - Params.SpikeUnderDZ) > 0 ? (({sz_e}) - Params.SpikeTipZ / 2 - Params.SpikeUnderDZ) : 0"
            zb1 = f"(({sz_e}) + Params.SpikeTipZ / 2 + 2.5) < Params.Width ? (({sz_e}) + Params.SpikeTipZ / 2 + 2.5) : Params.Width"
            zt0 = f"({sz_e}) - Params.SpikeTipZ / 2"
            zt1 = f"({sz_e}) + Params.SpikeTipZ / 2"
            _add_rect_box(sk_b, body, bx0, bx1, zb0, zb1)
            _add_rect_box(sk_t, body, tx0, tx1, zt0, zt1)

        loft_sp = body.newObject("PartDesign::AdditiveLoft", f"AdditiveLoft_Spike_{sid}")
        loft_sp.Profile = sk_b
        loft_sp.Sections = [sk_t]

    # 1d. Unified hollow concave core + 45-deg vaulted Gothic ceiling in ONE seamless SubtractiveLoft
    #     (SideWebThick -> VaultStartZ straight walls, then 45-deg inward vault to VaultEndZ - 0.5)
    sk_v_bot = _build_hollow_sketch(body, "Sketch_HollowBot", "Params.SideWebThick", inset_mm=0.0)
    sk_v_mid = _build_hollow_sketch(body, "Sketch_VaultStart", "Params.VaultStartZ", inset_mm=0.0)
    sk_v_top = _build_hollow_sketch(body, "Sketch_VaultTop", "Params.VaultEndZ - 0.5", inset_mm=8.5)
    sub_vault = body.newObject("PartDesign::SubtractiveLoft", "SubtractiveLoft_HollowVault")
    sub_vault.Profile = sk_v_bot
    sub_vault.Sections = [sk_v_mid, sk_v_top]
    sub_vault.Ruled = True

    # 1f. 3 Sculpted Organic Trabecular Side Cells (ThroughAll cuts both bed-side & vaulted top-side walls)
    side_cells = [
        [
            ("Params.UprightThick + 2.2", "Params.FootThick + 2.2"),
            ("Params.FootLength * 0.380", "Params.FootThick + 2.2"),
            ("Params.ArchMidX - 9.0",     "Params.ArchMidY - 7.0"),
            ("Params.UprightThick + 2.2", "Params.UprightHeight * 0.395"),
        ],
        [
            ("Params.UprightThick + 2.2", "Params.UprightHeight * 0.474"),
            ("Params.ArchMidX - 13.5",    "Params.ArchMidY + 1.5"),
            ("Params.FootLength * 0.155", "Params.UprightHeight * 0.625"),
            ("Params.UprightThick + 2.2", "Params.UprightHeight - 17.5"),
        ],
        [
            ("Params.FootLength * 0.455", "Params.FootThick + 2.2"),
            ("Params.FootLength - 21.5",  "Params.FootThick + 2.2"),
            ("Params.FootLength * 0.600", "Params.UprightHeight * 0.160"),
            ("Params.ArchMidX - 1.5",     "Params.ArchMidY - 11.5"),
        ],
    ]
    sk_cells = _attach_sketch(body, "Sketch_TrabecularCells", "XY_Plane", offset_z="-1.0")
    for cell_pts in side_cells:
        _add_closed_poly(sk_cells, body, cell_pts)
    pock_cells = body.newObject("PartDesign::Pocket", "Pocket_TrabecularCells")
    pock_cells.Profile = sk_cells
    pock_cells.Reversed = True
    pock_cells.setExpression("Length", "Params.Width + 2.0")

    # 1g. Backrest Vertical Bio-Leaf Cutouts (crowns along +Z_print, YZ_Plane: u=global Y, v=global Z)
    sk_up_leaves = _attach_sketch(body, "Sketch_BackrestLeaves", "YZ_Plane")
    for cy_e, cz_e, wl_e, hz_e in [
        ("Params.UprightHeight * 0.219", "Params.Width * 0.273", "Params.UprightHeight * 0.15", "Params.Width * 0.34"),
        ("Params.UprightHeight * 0.219", "Params.Width * 0.727", "Params.UprightHeight * 0.15", "Params.Width * 0.34"),
        ("Params.UprightHeight * 0.474", "Params.HalfWidth",     "Params.UprightHeight * 0.19", "Params.Width * 0.42"),
        ("Params.UprightHeight * 0.724", "Params.Width * 0.273", "Params.UprightHeight * 0.15", "Params.Width * 0.34"),
        ("Params.UprightHeight * 0.724", "Params.Width * 0.727", "Params.UprightHeight * 0.15", "Params.Width * 0.34"),
    ]:
        _add_vertical_bio_leaf_loop(sk_up_leaves, body, cy_e, cz_e, wl_e, hz_e)
    pock_up_leaves = body.newObject("PartDesign::Pocket", "Pocket_BackrestLeaves")
    pock_up_leaves.Profile = sk_up_leaves
    pock_up_leaves.Reversed = True
    pock_up_leaves.setExpression("Length", "Params.UprightThick + 2.0")

    # 1h. Foot Deck Vertical Bio-Leaf Cutouts (XZ_Plane: u=global X, v=global Z, normal=-Y)
    sk_foot_leaves = _attach_sketch(body, "Sketch_FootLeaves", "XZ_Plane")
    for cx_e, cz_e, wl_e, hz_e in [
        ("Params.FootLength * 0.305", "Params.Width * 0.273", "Params.FootLength * 0.15", "Params.Width * 0.34"),
        ("Params.FootLength * 0.305", "Params.Width * 0.727", "Params.FootLength * 0.15", "Params.Width * 0.34"),
        ("Params.FootLength * 0.680", "Params.Width * 0.273", "Params.FootLength * 0.15", "Params.Width * 0.34"),
        ("Params.FootLength * 0.680", "Params.Width * 0.727", "Params.FootLength * 0.15", "Params.Width * 0.34"),
    ]:
        _add_vertical_bio_leaf_loop(sk_foot_leaves, body, cx_e, cz_e, wl_e, hz_e)
    pock_foot_leaves = body.newObject("PartDesign::Pocket", "Pocket_FootLeaves")
    pock_foot_leaves.Profile = sk_foot_leaves
    pock_foot_leaves.Reversed = False  # Cuts +Y through foot deck
    pock_foot_leaves.setExpression("Length", "Params.FootThick + 2.0")

    # 1i. Concave Arch Vertical Bio-Leaf Cutouts (center + upper/lower pairs)
    sk_arch_mid = _attach_sketch(
        body, "Sketch_ArchLeafMid", "XZ_Plane",
        offset_x="Params.ArchMidX", offset_z="-Params.ArchMidY",
        rot_axis=App.Vector(0, 1, 0), rot_angle_deg=-45.0,
    )
    _add_vertical_bio_leaf_loop(sk_arch_mid, body, "0", "Params.HalfWidth", "18.0", "Params.Width * 0.42")
    pock_arch_mid = body.newObject("PartDesign::Pocket", "Pocket_ArchLeafMid")
    pock_arch_mid.Profile = sk_arch_mid
    pock_arch_mid.SideType = "Symmetric"
    pock_arch_mid.Length = 12.0

    sk_arch_hi = _attach_sketch(
        body, "Sketch_ArchLeafHi", "XZ_Plane",
        offset_x="Params.FootLength * 0.205", offset_z="-Params.UprightHeight * 0.625",
        rot_axis=App.Vector(0, 1, 0), rot_angle_deg=-60.0,
    )
    _add_vertical_bio_leaf_loop(sk_arch_hi, body, "0", "Params.Width * 0.273", "12.5", "Params.Width * 0.29")
    _add_vertical_bio_leaf_loop(sk_arch_hi, body, "0", "Params.Width * 0.727", "12.5", "Params.Width * 0.29")
    pock_arch_hi = body.newObject("PartDesign::Pocket", "Pocket_ArchLeafHi")
    pock_arch_hi.Profile = sk_arch_hi
    pock_arch_hi.SideType = "Symmetric"
    pock_arch_hi.Length = 12.0

    sk_arch_lo = _attach_sketch(
        body, "Sketch_ArchLeafLo", "XZ_Plane",
        offset_x="Params.FootLength * 0.600", offset_z="-Params.UprightHeight * 0.214",
        rot_axis=App.Vector(0, 1, 0), rot_angle_deg=-30.0,
    )
    _add_vertical_bio_leaf_loop(sk_arch_lo, body, "0", "Params.Width * 0.273", "12.5", "Params.Width * 0.29")
    _add_vertical_bio_leaf_loop(sk_arch_lo, body, "0", "Params.Width * 0.727", "12.5", "Params.Width * 0.29")
    pock_arch_lo = body.newObject("PartDesign::Pocket", "Pocket_ArchLeafLo")
    pock_arch_lo.Profile = sk_arch_lo
    pock_arch_lo.SideType = "Symmetric"
    pock_arch_lo.Length = 12.0

    # 1j. 5 Closed 42.5-deg Diagonal Bio-Flex Windows inside the 4.5 mm Continuous Tie-Rim
    #     Stops TongueRimW inside outer 45-deg miter & root band so the 64 mm root gusset and
    #     outer perimeter tie-rim stay 100% continuous and unbroken!
    sk_slots = _attach_sketch(body, "Sketch_BioFlexWindows", "XZ_Plane")
    slot_runs = [
        # (x0_expr, x1_expr, z0_frac) — all stay >= 4.5 mm inside miter & root
        ("-Params.TongueRimW - 3.0", "-29.0", "0.075"),
        ("-Params.TongueRimW",       "-29.5", "0.148"),
        ("-Params.TongueRimW",       "-24.0", "0.328"),
        ("-Params.TongueRimW",       "-18.5", "0.508"),
        ("-Params.TongueRimW",       "-13.0", "0.688"),
    ]
    for x0_e, x1_e, z_frac in slot_runs:
        zs = f"Params.Width * {z_frac}"
        dz_e = f"-(({x1_e}) - ({x0_e})) / 0.92"
        _add_closed_poly(sk_slots, body, [
            (x0_e, zs),
            (x1_e, f"{zs} + {dz_e}"),
            (x1_e, f"{zs} + Params.SlotDZ + {dz_e}"),
            (x0_e, f"{zs} + Params.SlotDZ"),
        ])
    pock_slots = body.newObject("PartDesign::Pocket", "Pocket_BioFlexWindows")
    pock_slots.Profile = sk_slots
    pock_slots.Reversed = False  # Cuts +Y through the 3.0 mm under-cake flex panel
    pock_slots.setExpression("Length", "Params.TongueThick + 1.0")

    # =========================================================================
    # 2. Live 4-Side Triplex Orkan Preview (`App::Part` + 4 `App::Link`s)
    # =========================================================================
    asm = doc.addObject("App::Part", "Orkan4Side_Preview")
    asm.Label = "Orkan4Side_Preview"
    asm.Placement = App.Placement(App.Vector(300.0, 50.0, 0.0), App.Rotation())

    rot_stand = App.Rotation(App.Vector(1, 0, 0), 90.0)
    sides = [
        ("East",  0.0,   "Params.PreviewHalfCake",   "Params.HalfWidth"),
        ("North", 90.0,  "-Params.HalfWidth",        "Params.PreviewHalfCake"),
        ("West",  180.0, "-Params.PreviewHalfCake",  "-Params.HalfWidth"),
        ("South", 270.0, "Params.HalfWidth",         "-Params.PreviewHalfCake"),
    ]
    for sname, yaw_deg, bx_e, by_e in sides:
        lnk = doc.addObject("App::Link", f"Link_Monolith_{sname}")
        lnk.LinkedObject = body
        rot_tot = App.Rotation(App.Vector(0, 0, 1), yaw_deg).multiply(rot_stand)
        lnk.Placement = App.Placement(App.Vector(0, 0, 0), rot_tot)
        lnk.setExpression("Placement.Base.x", bx_e)
        lnk.setExpression("Placement.Base.y", by_e)
        asm.addObject(lnk)

    cake_box = doc.addObject("Part::Box", "RefCake_Orkan_Preview")
    cake_box.Label = "RefCake_Orkan_Preview"
    cake_box.setExpression("Length", "Params.PreviewCakeW")
    cake_box.setExpression("Width", "Params.PreviewCakeW")
    cake_box.setExpression("Height", "Params.PreviewCakeH")
    cake_box.setExpression("Placement.Base.x", "-Params.PreviewHalfCake")
    cake_box.setExpression("Placement.Base.y", "-Params.PreviewHalfCake")
    cake_box.setExpression("Placement.Base.z", "Params.TongueThick + 35.0")
    asm.addObject(cake_box)

    doc.recompute()

    # =========================================================================
    # 3. Strict Verification of Default Geometry
    # =========================================================================
    for obj in doc.Objects:
        if "Invalid" in obj.State or "Error" in obj.State:
            raise RuntimeError(f"Object {obj.Name} failed recompute: {obj.State}")

    assert body.Shape.isValid(), "BioMonolith B-Rep shape is invalid"
    assert len(body.Shape.Solids) == 1, f"Expected 1 solid, got {len(body.Shape.Solids)}"
    bb = body.Shape.BoundBox
    vol_cm3 = body.Shape.Volume / 1000.0
    print(
        f"BioMonolith (side-print): vol={vol_cm3:.2f} cm3, "
        f"X=[{bb.XMin:.2f}..{bb.XMax:.2f}] ({bb.XLength:.1f} mm), "
        f"Y=[{bb.YMin:.2f}..{bb.YMax:.2f}] ({bb.YLength:.1f} mm), "
        f"Z=[{bb.ZMin:.2f}..{bb.ZMax:.2f}] ({bb.ZLength:.1f} mm)"
    )
    assert abs(bb.XMax - 100.0) < 0.05
    assert abs(bb.XMin - (-36.5)) < 0.05
    assert abs(bb.YMax - 96.0) < 0.05
    assert abs(bb.YMin - (-14.0)) < 0.05
    assert abs(bb.ZLength - 64.0) < 0.05

    link_e = doc.getObject("Link_Monolith_East")
    link_n = doc.getObject("Link_Monolith_North")
    s_e = body.Shape.copy()
    s_e.transformShape(link_e.Placement.toMatrix())
    s_n = body.Shape.copy()
    s_n.transformShape(link_n.Placement.toMatrix())
    adj_dist = s_e.distToShape(s_n)[0]
    print(f"FreeCAD 4-side Orkan (95x95 mm) adjacent clearance: {adj_dist:.2f} mm")
    assert adj_dist > 3.5

    default_shape = body.Shape.copy()
    doc.saveAs(str(OUT_FCSTD))
    print(f"Saved parametric FreeCAD document: {OUT_FCSTD} ({OUT_FCSTD.stat().st_size:,} bytes)")

    # =========================================================================
    # 4. Live Parametric Recompute Stress Test
    # =========================================================================
    sh.set(f"B{input_rows['Width']}", "72.0")
    sh.set(f"B{input_rows['UprightHeight']}", "112.0")
    sh.set(f"B{input_rows['FootLength']}", "115.0")
    sh.set(f"B{input_rows['SpikeDepth']}", "18.0")
    sh.set(f"B{input_rows['PreviewCakeW']}", "115.0")
    doc.recompute()

    for obj in doc.Objects:
        if "Invalid" in obj.State or "Error" in obj.State:
            raise RuntimeError(f"Parametric recompute failed on {obj.Name}: {obj.State}")

    assert body.Shape.isValid() and len(body.Shape.Solids) == 1
    bb2 = body.Shape.BoundBox
    assert abs(bb2.XMax - 115.0) < 0.05
    assert abs(bb2.YMax - 112.0) < 0.05
    assert abs(bb2.YMin - (-18.0)) < 0.05
    assert abs(bb2.ZLength - 72.0) < 0.05
    assert abs(link_e.Placement.Base.x - 57.5) < 0.05
    print(
        f"PARAMETRIC RECOMPUTE STRESS TEST PASSED! "
        f"Mutated BioMonolith X=[{bb2.XMin:.1f}..{bb2.XMax:.1f}], "
        f"Y=[{bb2.YMin:.1f}..{bb2.YMax:.1f}], Z=[{bb2.ZMin:.1f}..{bb2.ZMax:.1f}], "
        f"Link_East.x={link_e.Placement.Base.x:.1f} mm"
    )
    return default_shape


if __name__ in ("__main__", "build_freecad_parametric"):
    result = build_document()
