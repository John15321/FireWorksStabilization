"""
Generates a flagship, fully parametric native FreeCAD (.FCStd) document:
  cad/twin/firework_stabilizer_twin_parametric.FCStd

Features:
  1. `Params` Spreadsheet with clear labels, units, descriptions, and aliases
     driving EVERY structural dimension (height, foot, tongue, spikes, bridge span,
     dovetail clearance & self-tightening taper, peg hole diameter).
  2. `TwinRib` (PartDesign::Body) — expression-driven Sketcher + Pad/Pocket tree.
  3. `TwinCrossbar` (PartDesign::Body) — expression-driven Sketcher + Pad +
     AdditiveLoft (self-tightening taper) + Mirrored + Pocket tree.
  4. `AssembledUnit_Preview` (App::Part using live App::Link references to TwinRib
     and TwinCrossbar with expression-driven placements that auto-update!).

Run via:
  freecadcmd src/twin/build_freecad_parametric.py
"""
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
OUT_FCSTD = REPO_ROOT / "cad" / "twin" / "firework_stabilizer_twin_parametric.FCStd"
OUT_FCSTD.parent.mkdir(parents=True, exist_ok=True)


def add_poly_sketch(body, name: str, support_name: str, pts_exprs: list[tuple[str, str]], offset_z_expr: str | None = None):
    """Create a fully expression-driven closed polygon Sketcher::SketchObject inside a PartDesign::Body."""
    sk = body.newObject("Sketcher::SketchObject", name)
    origin = body.Origin
    plane_obj = next(f for f in origin.OriginFeatures if f.Role == support_name or f.Name.startswith(support_name))
    sk.AttachmentSupport = [(plane_obj, "")]
    sk.MapMode = "FlatFace"
    if offset_z_expr:
        sk.setExpression("AttachmentOffset.Base.z", offset_z_expr)

    n = len(pts_exprs)
    # Initial numeric evaluation for clean initial solver seed
    seed_pts = []
    for ex, ey in pts_exprs:
        qx = body.evalExpression(ex)
        qy = body.evalExpression(ey)
        vx = float(qx.Value) if hasattr(qx, "Value") else float(qx)
        vy = float(qy.Value) if hasattr(qy, "Value") else float(qy)
        seed_pts.append((vx, vy))

    # Add line segments
    for i in range(n):
        x1, y1 = seed_pts[i]
        x2, y2 = seed_pts[(i + 1) % n]
        if math.hypot(x2 - x1, y2 - y1) < 1e-6:
            raise ValueError(f"Zero-length segment in {name} at idx {i}: {pts_exprs[i]} -> {pts_exprs[(i+1)%n]} = ({x1}, {y1})")
        sk.addGeometry(Part.LineSegment(App.Vector(x1, y1, 0), App.Vector(x2, y2, 0)), False)

    # Coincident corner constraints to close wire cleanly
    for i in range(n):
        sk.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % n, 1))

    # Pin every vertex (X, Y) explicitly via Datum constraints + live Expressions -> 0 DoF, rock-solid recompute!
    for i in range(n):
        ex, ey = pts_exprs[i]
        vx, vy = seed_pts[i]
        cx_idx = sk.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, i, 1, vx))
        sk.setExpression(f"Constraints[{cx_idx}]", ex)
        cy_idx = sk.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, i, 1, vy))
        sk.setExpression(f"Constraints[{cy_idx}]", ey)

    return sk


def build_document():
    doc = App.newDocument("FireworkStabilizer_Twin_Parametric")

    # =========================================================================
    # 1. Master Parameter Spreadsheet (`Params`)
    # =========================================================================
    sh = doc.addObject("Spreadsheet::Sheet", "Params")
    sh.Label = "Params"

    sh.set("A1", "Parameter")
    sh.set("B1", "Value")
    sh.set("C1", "Unit")
    sh.set("D1", "Description")
    sh.setStyle("A1:D1", "bold")
    sh.setBackground("A1:D1", (0.85, 0.90, 0.95, 1.0))

    # User-editable input parameters: (alias, value, unit, description)
    inputs = [
        ("RibThick",        "10.0",  "mm", "Thickness of each rib (print Z height)"),
        ("UprightHeight",   "100.0", "mm", "Vertical support height along firework wall"),
        ("UprightThick",    "4.6",   "mm", "Upright vertical arm thickness"),
        ("FootLength",      "105.0", "mm", "Outward horizontal ground foot length"),
        ("FootThick",       "5.5",   "mm", "Horizontal ground foot thickness"),
        ("TongueLength",    "20.0",  "mm", "Under-cake tongue (20 mm clears adjacent sides on 100x100 cakes)"),
        ("TongueThick",     "2.8",   "mm", "Under-cake tongue thickness"),
        ("BraceThick",      "4.2",   "mm", "Diagonal truss strut thickness"),
        ("BridgeInnerSpan", "36.0",  "mm", "Clear open bridge gap between the two parallel ribs"),
        ("SpikeDepth",      "8.0",   "mm", "Depth of each of the 3 short, spiky turf cleats (seats flush on hard soil)"),
        ("SpikeRootW",      "4.0",   "mm", "Spike width at root (XY)"),
        ("SpikeTipW",       "0.7",   "mm", "Sharp needle tip width in XY"),
        ("SpikeTipZ",       "0.9",   "mm", "Sharp needle tip thickness in Z (top-side taper, 0 overhangs)"),
        ("DoveDepth",       "5.0",   "mm", "Dovetail slot depth"),
        ("DoveOpenW",       "8.0",   "mm", "Dovetail slot narrow opening width"),
        ("DoveBaseW",       "11.4",  "mm", "Dovetail slot wide inner base width"),
        ("DoveClearance",   "0.35",  "mm", "Per-side PETG slide-in fit clearance at shoulder"),
        ("DoveTaper",       "0.22",  "mm", "Self-tightening taper per side from tip to shoulder"),
        ("BridgeCenterW",   "14.5",  "mm", "Center boot step/peg bridge width"),
        ("PegHoleDia",      "6.5",   "mm", "Centered hole diameter in each bridge (tent peg / nail / cord)"),
    ]

    row = 2
    for alias, val, unit, desc in inputs:
        sh.set(f"A{row}", alias)
        sh.set(f"B{row}", val)
        sh.setAlias(f"B{row}", alias)
        sh.set(f"C{row}", unit)
        sh.set(f"D{row}", desc)
        sh.setBackground(f"B{row}", (0.92, 0.98, 0.92, 1.0))  # Soft green = user-editable cell
        row += 1

    # Section header for derived formulas
    row += 1
    sh.set(f"A{row}", "Derived (Auto-Computed)")
    sh.setStyle(f"A{row}:D{row}", "bold")
    sh.setBackground(f"A{row}:D{row}", (0.94, 0.94, 0.94, 1.0))
    row += 1

    derived = [
        ("TotalBridgeLen", "=BridgeInnerSpan + 2 * RibThick",             "mm", "Total outer width of assembled twin-rib unit"),
        ("HalfInnerSpan",  "=BridgeInnerSpan / 2",                        "mm", "Half clear bridge gap"),
        ("HalfTotalLen",   "=TotalBridgeLen / 2",                         "mm", "Half total bridge length"),
        ("FootPadH",       "=FootThick + 3.0",                            "mm", "Raised outer foot boss height for dovetail slot"),
        ("FootPadX1",      "=FootLength - 31.0",                          "mm", "Foot dovetail boss start X"),
        ("FootPadX2",      "=FootLength - 10.0",                          "mm", "Foot dovetail boss end X"),
        ("FootSlotX",      "=(FootPadX1 + FootPadX2) / 2 - 0.5",          "mm", "Foot dovetail slot center X"),
        ("UpBossX",        "=UprightThick + 4.4",                         "mm", "Upper backrest boss outer X"),
        ("UpBossY2",       "=UprightHeight - 6.0",                        "mm", "Upper backrest boss top Y"),
        ("UpBossY1",       "=UpBossY2 - 20.0",                            "mm", "Upper backrest boss bottom Y"),
        ("UpSlotY",        "=(UpBossY1 + UpBossY2) / 2",                  "mm", "Upper backrest dovetail slot center Y"),
        ("TopLipH",        "=4.5",                                        "mm", "Top tape/cord hook height"),
        ("TopLipOut",      "=3.0",                                        "mm", "Top tape/cord hook protrusion"),
        ("BraceTopY",      "=UpBossY1 + 1.0",                             "mm", "Diagonal brace top junction Y"),
        ("BraceDx",        "=FootPadX1 - UprightThick",                   "mm", "Diagonal brace delta X"),
        ("BraceDy",        "=FootThick - BraceTopY",                      "mm", "Diagonal brace delta Y"),
        ("BraceLen",       "=sqrt(BraceDx * BraceDx + BraceDy * BraceDy)","mm", "Diagonal brace length"),
        ("CutTopY",        "=BraceTopY - BraceThick * BraceLen / BraceDx","mm", "Inner truss cutout top Y"),
        ("CutBotX",        "=FootPadX1 + BraceThick * BraceLen / BraceDy","mm", "Inner truss cutout bottom X"),
        ("SpikeX1",        "=14.0",                                       "mm", "Spike 1 X position"),
        ("SpikeX2",        "=(14.0 + FootLength - 9.0) * 0.44",           "mm", "Spike 2 X position"),
        ("SpikeX3",        "=FootLength - 9.0",                           "mm", "Spike 3 X position"),
        ("TenonH",         "=DoveDepth - 0.30",                           "mm", "Dovetail tenon height"),
        ("RootBaseW",      "=DoveBaseW - 2 * DoveClearance",              "mm", "Dovetail tenon base width at shoulder"),
        ("RootTopW",       "=DoveOpenW - 2 * DoveClearance",              "mm", "Dovetail tenon top width at shoulder"),
        ("TipBaseW",       "=RootBaseW - 2 * DoveTaper",                  "mm", "Dovetail tenon base width at outer tip"),
        ("TipTopW",        "=RootTopW - 2 * DoveTaper",                   "mm", "Dovetail tenon top width at outer tip"),
        ("BridgeCenterH",  "=DoveDepth + 0.4",                            "mm", "Center bridge step pad height"),
    ]

    for alias, formula, unit, desc in derived:
        sh.set(f"A{row}", alias)
        sh.set(f"B{row}", formula)
        sh.setAlias(f"B{row}", alias)
        sh.set(f"C{row}", unit)
        sh.set(f"D{row}", desc)
        row += 1

    doc.recompute()

    # =========================================================================
    # 2. Body 1: `TwinRib` (Print Flat on XY_Plane, Z = 0..RibThick)
    # =========================================================================
    rib_body = doc.addObject("PartDesign::Body", "TwinRib")
    rib_body.Label = "TwinRib"

    # 2a. Main L-truss outer profile + Pad
    rib_outer_pts = [
        ("-Params.TongueLength",                              "0"),
        ("Params.FootLength",                                 "0"),
        ("Params.FootLength",                                 "Params.FootThick"),
        ("Params.FootPadX2 + 2.0",                            "Params.FootThick"),
        ("Params.FootPadX2",                                  "Params.FootPadH"),
        ("Params.FootPadX1",                                  "Params.FootPadH"),
        ("Params.FootPadX1",                                  "Params.FootThick"),
        ("Params.UprightThick",                               "Params.BraceTopY"),
        ("Params.UpBossX",                                    "Params.UpBossY1 + 2.0"),
        ("Params.UpBossX",                                    "Params.UpBossY2"),
        ("Params.UprightThick",                               "Params.UprightHeight - Params.TopLipH"),
        ("Params.UprightThick + Params.TopLipOut",            "Params.UprightHeight - Params.TopLipH"),
        ("Params.UprightThick + Params.TopLipOut",            "Params.UprightHeight"),
        ("0",                                                 "Params.UprightHeight"),
        ("0",                                                 "Params.TongueThick"),
        ("-Params.TongueLength + 1.8",                        "Params.TongueThick"),
        ("-Params.TongueLength",                              "Params.TongueThick - 1.4"),
    ]
    sk_rib_outer = add_poly_sketch(rib_body, "Sketch_RibOuter", "XY_Plane", rib_outer_pts)
    pad_rib = rib_body.newObject("PartDesign::Pad", "Pad_RibBase")
    pad_rib.Profile = sk_rib_outer
    pad_rib.setExpression("Length", "Params.RibThick")

    # 2b. Triangular truss weight-saving cutout
    truss_pts = [
        ("Params.UprightThick", "Params.FootThick"),
        ("Params.CutBotX",      "Params.FootThick"),
        ("Params.UprightThick", "Params.CutTopY"),
    ]
    sk_truss = add_poly_sketch(rib_body, "Sketch_TrussCutout", "XY_Plane", truss_pts)
    pock_truss = rib_body.newObject("PartDesign::Pocket", "Pocket_TrussCutout")
    pock_truss.Profile = sk_truss
    pock_truss.Type = 1  # ThroughAll
    pock_truss.Reversed = True  # Cut along +Z through pad

    # 2c. Foot dovetail slot (open upward at Y = FootPadH)
    foot_dove_pts = [
        ("Params.FootSlotX - Params.DoveOpenW / 2", "Params.FootPadH + 1.0"),
        ("Params.FootSlotX + Params.DoveOpenW / 2", "Params.FootPadH + 1.0"),
        ("Params.FootSlotX + Params.DoveOpenW / 2", "Params.FootPadH"),
        ("Params.FootSlotX + Params.DoveBaseW / 2", "Params.FootPadH - Params.DoveDepth"),
        ("Params.FootSlotX - Params.DoveBaseW / 2", "Params.FootPadH - Params.DoveDepth"),
        ("Params.FootSlotX - Params.DoveOpenW / 2", "Params.FootPadH"),
    ]
    sk_foot_dove = add_poly_sketch(rib_body, "Sketch_FootDovetailSlot", "XY_Plane", foot_dove_pts)
    pock_foot_dove = rib_body.newObject("PartDesign::Pocket", "Pocket_FootDovetailSlot")
    pock_foot_dove.Profile = sk_foot_dove
    pock_foot_dove.Type = 1
    pock_foot_dove.Reversed = True

    # 2d. Upper backrest dovetail slot (open backward at X = UpBossX)
    up_dove_pts = [
        ("Params.UpBossX + 1.0",                "Params.UpSlotY - Params.DoveOpenW / 2"),
        ("Params.UpBossX + 1.0",                "Params.UpSlotY + Params.DoveOpenW / 2"),
        ("Params.UpBossX",                      "Params.UpSlotY + Params.DoveOpenW / 2"),
        ("Params.UpBossX - Params.DoveDepth",   "Params.UpSlotY + Params.DoveBaseW / 2"),
        ("Params.UpBossX - Params.DoveDepth",   "Params.UpSlotY - Params.DoveBaseW / 2"),
        ("Params.UpBossX",                      "Params.UpSlotY - Params.DoveOpenW / 2"),
    ]
    sk_up_dove = add_poly_sketch(rib_body, "Sketch_UpperDovetailSlot", "XY_Plane", up_dove_pts)
    pock_up_dove = rib_body.newObject("PartDesign::Pocket", "Pocket_UpperDovetailSlot")
    pock_up_dove.Profile = sk_up_dove
    pock_up_dove.Type = 1
    pock_up_dove.Reversed = True

    # 2e. 3 thin pointy turf spikes (3 clean Pad features sharing identical parametric formula)
    for idx, sx_alias in enumerate(["Params.SpikeX1", "Params.SpikeX2", "Params.SpikeX3"], start=1):
        sp_pts = [
            (f"{sx_alias} - Params.SpikeRootW / 2", "0.5"),
            (f"{sx_alias} - Params.SpikeTipW / 2",  "-Params.SpikeDepth"),
            (f"{sx_alias} + Params.SpikeTipW / 2",  "-Params.SpikeDepth"),
            (f"{sx_alias} + Params.SpikeRootW / 2", "0.5"),
        ]
        sk_sp = add_poly_sketch(rib_body, f"Sketch_Spike_{idx}", "XY_Plane", sp_pts)
        pad_sp = rib_body.newObject("PartDesign::Pad", f"Pad_Spike_{idx}")
        pad_sp.Profile = sk_sp
        pad_sp.setExpression("Length", "Params.RibThick")

    # 2f. Top-side Z-taper cut on all 3 spikes (YZ_Plane: sketch X = global Y, sketch Y = global Z!)
    #     Leaves bed face Z=0 flat -> 0% overhangs, tapers spikes to sharp SpikeTipZ!
    taper_pts = [
        ("-0.3",                    "Params.RibThick + 2.0"),
        ("-Params.SpikeDepth - 2.0","Params.RibThick + 2.0"),
        ("-Params.SpikeDepth - 2.0","Params.SpikeTipZ"),
        ("-Params.SpikeDepth",      "Params.SpikeTipZ"),
        ("-0.3",                    "Params.RibThick"),
    ]
    sk_taper = add_poly_sketch(rib_body, "Sketch_SpikeZTaper", "YZ_Plane", taper_pts)
    pock_taper = rib_body.newObject("PartDesign::Pocket", "Pocket_SpikeZTaper")
    pock_taper.Profile = sk_taper
    pock_taper.Type = 1  # ThroughAll
    pock_taper.Reversed = True  # Cut along +X across all 3 spikes (X > 0)

    # =========================================================================
    # 3. Body 2: `TwinCrossbar` (Print Flat on XY_Plane, Z = 0..BridgeCenterH)
    # =========================================================================
    bar_body = doc.addObject("PartDesign::Body", "TwinCrossbar")
    bar_body.Label = "TwinCrossbar"
    # Position cleanly below TwinRib in document view so parts don't overlap on open
    bar_body.Placement = App.Placement(App.Vector(42.0, -42.0, 0.0), App.Rotation())

    # 3a. Center shoulder stop + step/peg bridge (YZ_Plane -> symmetric Pad along X)
    center_pts = [
        ("-Params.BridgeCenterW / 2",       "0"),
        ("Params.BridgeCenterW / 2",        "0"),
        ("Params.BridgeCenterW / 2",        "0.8"),
        ("Params.BridgeCenterW / 2 - 1.2",  "Params.BridgeCenterH"),
        ("-(Params.BridgeCenterW / 2 - 1.2)","Params.BridgeCenterH"),
        ("-Params.BridgeCenterW / 2",       "0.8"),
    ]
    sk_bar_center = add_poly_sketch(bar_body, "Sketch_CenterBridge", "YZ_Plane", center_pts)
    pad_bar_center = bar_body.newObject("PartDesign::Pad", "Pad_CenterBridge")
    pad_bar_center.Profile = sk_bar_center
    if hasattr(pad_bar_center, "SideType"):
        pad_bar_center.SideType = "Symmetric"
    else:
        pad_bar_center.Midplane = True
    pad_bar_center.setExpression("Length", "Params.BridgeInnerSpan")

    # 3b. Right & Left self-tightening tapered dovetail tenons via AdditiveLoft
    root_pts = [
        ("-Params.RootBaseW / 2", "0"),
        ("Params.RootBaseW / 2",  "0"),
        ("Params.RootBaseW / 2",  "0.4"),
        ("Params.RootTopW / 2",   "Params.TenonH"),
        ("-Params.RootTopW / 2",  "Params.TenonH"),
        ("-Params.RootBaseW / 2", "0.4"),
    ]
    tip_pts = [
        ("-Params.TipBaseW / 2", "0"),
        ("Params.TipBaseW / 2",  "0"),
        ("Params.TipBaseW / 2",  "0.4"),
        ("Params.TipTopW / 2",   "Params.TenonH"),
        ("-Params.TipTopW / 2",  "Params.TenonH"),
        ("-Params.TipBaseW / 2", "0.4"),
    ]
    sk_tenon_r_root = add_poly_sketch(bar_body, "Sketch_TenonRoot_R", "YZ_Plane", root_pts, offset_z_expr="Params.HalfInnerSpan - 0.5")
    sk_tenon_r_tip = add_poly_sketch(bar_body, "Sketch_TenonTip_R", "YZ_Plane", tip_pts, offset_z_expr="Params.HalfTotalLen")
    loft_r = bar_body.newObject("PartDesign::AdditiveLoft", "AdditiveLoft_TenonR")
    loft_r.Profile = sk_tenon_r_root
    loft_r.Sections = [sk_tenon_r_tip]

    sk_tenon_l_root = add_poly_sketch(bar_body, "Sketch_TenonRoot_L", "YZ_Plane", root_pts, offset_z_expr="-Params.HalfInnerSpan + 0.5")
    sk_tenon_l_tip = add_poly_sketch(bar_body, "Sketch_TenonTip_L", "YZ_Plane", tip_pts, offset_z_expr="-Params.HalfTotalLen")
    loft_l = bar_body.newObject("PartDesign::AdditiveLoft", "AdditiveLoft_TenonL")
    loft_l.Profile = sk_tenon_l_root
    loft_l.Sections = [sk_tenon_l_tip]

    # 3d. Centered Ø6.5 mm vertical peg/cord hole through bridge
    sk_peg = bar_body.newObject("Sketcher::SketchObject", "Sketch_PegHole")
    xy_plane_bar = next(f for f in bar_body.Origin.OriginFeatures if f.Role == "XY_Plane" or f.Name.startswith("XY_Plane"))
    sk_peg.AttachmentSupport = [(xy_plane_bar, "")]
    sk_peg.MapMode = "FlatFace"
    sk_peg.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 3.25), False)
    sk_peg.addConstraint(Sketcher.Constraint("Coincident", 0, 3, -1, 1))
    dia_idx = sk_peg.addConstraint(Sketcher.Constraint("Diameter", 0, 6.5))
    sk_peg.setExpression(f"Constraints[{dia_idx}]", "Params.PegHoleDia")

    pock_peg = bar_body.newObject("PartDesign::Pocket", "Pocket_PegHole")
    pock_peg.Profile = sk_peg
    pock_peg.Type = 1  # ThroughAll
    pock_peg.Reversed = True

    # =========================================================================
    # 4. Live Parametric Assembled Preview (`App::Part` + `App::Link` instances)
    #    Positioned cleanly to the right (X = +180 mm) so users see both printable
    #    parts AND the live auto-updating bridged assembly in one document!
    # =========================================================================
    asm = doc.addObject("App::Part", "AssembledUnit_Preview")
    asm.Label = "AssembledUnit_Preview"
    asm.Placement = App.Placement(App.Vector(180.0, 40.0, 0.0), App.Rotation())

    link_rib_l = doc.addObject("App::Link", "Link_RibLeft")
    link_rib_l.LinkedObject = rib_body
    link_rib_l.Placement = App.Placement(App.Vector(0, -18.0, 0), App.Rotation(App.Vector(1, 0, 0), 90))
    link_rib_l.setExpression("Placement.Base.y", "-Params.HalfInnerSpan")
    asm.addObject(link_rib_l)

    link_rib_r = doc.addObject("App::Link", "Link_RibRight")
    link_rib_r.LinkedObject = rib_body
    link_rib_r.Placement = App.Placement(App.Vector(0, 28.0, 0), App.Rotation(App.Vector(1, 0, 0), 90))
    link_rib_r.setExpression("Placement.Base.y", "Params.HalfInnerSpan + Params.RibThick")
    asm.addObject(link_rib_r)

    link_bar_foot = doc.addObject("App::Link", "Link_FootBridge")
    link_bar_foot.LinkedObject = bar_body
    link_bar_foot.Placement = App.Placement(App.Vector(84.0, 0, 3.6), App.Rotation(App.Vector(0, 0, 1), 90))
    link_bar_foot.setExpression("Placement.Base.x", "Params.FootSlotX")
    link_bar_foot.setExpression("Placement.Base.z", "Params.FootPadH - Params.DoveDepth + 0.1")
    asm.addObject(link_bar_foot)

    link_bar_up = doc.addObject("App::Link", "Link_UpperBridge")
    link_bar_up.LinkedObject = bar_body
    rot_up = App.Rotation(App.Vector(0, 1, 0), 90).multiply(App.Rotation(App.Vector(0, 0, 1), 90))
    link_bar_up.Placement = App.Placement(App.Vector(4.1, 0, 84.0), rot_up)
    link_bar_up.setExpression("Placement.Base.x", "Params.UpBossX - Params.DoveDepth + 0.1")
    link_bar_up.setExpression("Placement.Base.z", "Params.UpSlotY")
    asm.addObject(link_bar_up)

    doc.recompute()

    # =========================================================================
    # 5. Strict Verification of Default State
    # =========================================================================
    for obj in doc.Objects:
        if "Invalid" in obj.State or "Error" in obj.State:
            raise RuntimeError(f"Object {obj.Name} failed recompute: {obj.State}")

    assert rib_body.Shape.isValid(), "TwinRib shape invalid!"
    assert bar_body.Shape.isValid(), "TwinCrossbar shape invalid!"
    rib_bb = rib_body.Shape.BoundBox
    bar_bb = bar_body.Shape.BoundBox
    print(f"TwinRib:      vol={rib_body.Shape.Volume/1000:.2f} cm3, size=({rib_bb.XLength:.1f} x {rib_bb.YLength:.1f} x {rib_bb.ZLength:.1f} mm)")
    print(f"TwinCrossbar: vol={bar_body.Shape.Volume/1000:.2f} cm3, size=({bar_bb.XLength:.1f} x {bar_bb.YLength:.1f} x {bar_bb.ZLength:.1f} mm)")

    # Verify exact default dimensions before saving
    assert abs(rib_bb.XLength - 125.0) < 0.05 and abs(rib_bb.YLength - 108.0) < 0.05 and abs(rib_bb.ZLength - 10.0) < 0.05
    assert abs(bar_bb.XLength - 56.0) < 0.05 and abs(bar_bb.YLength - 14.5) < 0.05 and abs(bar_bb.ZLength - 5.4) < 0.05

    # Save pristine default parametric .FCStd
    doc.saveAs(str(OUT_FCSTD))
    print(f"Saved parametric FreeCAD document: {OUT_FCSTD} ({OUT_FCSTD.stat().st_size:,} bytes)")

    # =========================================================================
    # 6. Live Parametric Recompute Stress Test (verifies users can edit Params!)
    # =========================================================================
    sh.set("B3", "130.0")   # UprightHeight: 100 -> 130 mm
    sh.set("B10", "48.0")   # BridgeInnerSpan: 36 -> 48 mm
    sh.set("B11", "24.0")   # SpikeDepth: 18 -> 24 mm
    doc.recompute()

    for obj in doc.Objects:
        if "Invalid" in obj.State or "Error" in obj.State:
            raise RuntimeError(f"Parametric recompute failed on {obj.Name}: {obj.State}")

    r_bb2 = rib_body.Shape.BoundBox
    b_bb2 = bar_body.Shape.BoundBox
    assert abs(r_bb2.YMax - 130.0) < 0.05, f"Expected UprightHeight 130, got {r_bb2.YMax}"
    assert abs(r_bb2.YMin - (-24.0)) < 0.05, f"Expected SpikeDepth -24, got {r_bb2.YMin}"
    assert abs(b_bb2.XLength - 68.0) < 0.05, f"Expected TotalBridgeLen 68, got {b_bb2.XLength}"
    print(f"PARAMETRIC RECOMPUTE TEST PASSED! Mutated TwinRib Y=[{r_bb2.YMin:.1f}..{r_bb2.YMax:.1f}], TwinCrossbar len={b_bb2.XLength:.1f} mm")


if __name__ in ("__main__", "build_freecad_parametric"):
    build_document()
