#!/usr/bin/env python3
"""
Generate a ready-to-slice Bambu Studio .3mf project file for Bambu Lab P2S (PETG)
containing 2 COMPLETE bridged twin-rib stabilizer units on Plate 1:
  - 4x twin_rib (arranged in a 232 x 232 mm outer pinwheel)
  - 4x twin_crossbar (neatly arranged inside the empty center square of the pinwheel!)
Print this plate TWICE for a full 4-side heavy-duty twin-rib firework stabilizer set
(8 ribs + 8 dovetail bridges = 24 sharp pointy spikes total, ~140 g PETG total).
"""
import json
import math
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
import numpy as np
import trimesh

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
RIB_STL = REPO_ROOT / "print" / "twin" / "twin_rib.stl"
BAR_STL = REPO_ROOT / "print" / "twin" / "twin_crossbar.stl"
OUT_3MF = REPO_ROOT / "print" / "twin" / "firework_stabilizer_twin_2x_P2S_PETG.3mf"
OUT_PLATE_STL = REPO_ROOT / "print" / "twin" / "plate_twin_2x_p2s.stl"

# Bambu Lab P2S build plate (256 x 256 mm)
BED_X = 256.0
BED_Y = 256.0
BED_CX = BED_X / 2.0  # 128.0
BED_CY = BED_Y / 2.0  # 128.0

# Verified pinwheel parameters for 4x twin_rib (ox=-80, oy=-98 -> 232 x 232 mm span, >= 8.7 mm clearance)
OX = -80.0
OY = -98.0
RIB_ANGLES = [0.0, 90.0, 180.0, 270.0]

# 4x twin_crossbar (56 x 14.5 x 5.4 mm each) neatly stacked in the empty center of the pinwheel!
# Center open area of pinwheel is > 72 x 72 mm around (128, 128); 4 bars rotated 45 deg or stacked in 2x2 / 4x1:
# 4 horizontal bars at Y offsets [-30, -10, +10, +30] occupy X in [-28..+28] (56 mm), Y in [-37.25..+37.25] (74.5 mm)
# Let's check exact clearance to the 4 ribs and adjust automatically if needed!
BAR_OFFSETS_Y = [-30.0, -10.0, 10.0, 30.0]


def rotate_z(verts: np.ndarray, angle_deg: float) -> np.ndarray:
    rad = math.radians(angle_deg)
    c, s = math.cos(rad), math.sin(rad)
    rot = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
    return verts @ rot.T


def build_3mf() -> None:
    rib_mesh = trimesh.load(str(RIB_STL), force="mesh")
    bar_mesh = trimesh.load(str(BAR_STL), force="mesh")
    assert rib_mesh.is_watertight and bar_mesh.is_watertight

    rib_verts = np.asarray(rib_mesh.vertices, dtype=np.float64)
    rib_faces = np.asarray(rib_mesh.faces, dtype=np.int64)
    rib_verts[:, 2] -= rib_verts[:, 2].min()

    bar_verts = np.asarray(bar_mesh.vertices, dtype=np.float64)
    bar_faces = np.asarray(bar_mesh.faces, dtype=np.int64)
    bar_verts[:, 2] -= bar_verts[:, 2].min()

    objects_data = []
    world_meshes = []

    # 1. Place 4x twin_rib in outer pinwheel
    for idx, ang in enumerate(RIB_ANGLES, start=1):
        v_world = rotate_z(rib_verts + np.array([OX, OY, 0.0]), ang) + np.array([BED_CX, BED_CY, 0.0])
        lcx = 0.5 * (v_world[:, 0].min() + v_world[:, 0].max())
        lcy = 0.5 * (v_world[:, 1].min() + v_world[:, 1].max())
        v_local = v_world - np.array([lcx, lcy, 0.0])
        objects_data.append({
            "id": idx,
            "name": f"twin_rib_{idx}",
            "verts_local": v_local,
            "faces": rib_faces,
            "tx": float(lcx),
            "ty": float(lcy),
            "tz": 0.0,
        })
        world_meshes.append(trimesh.Trimesh(vertices=v_world, faces=rib_faces, process=False))

    # 2. Place 4x twin_crossbar inside the open center square of the pinwheel
    #    Test Y spacing [-27, -9, +9, +27] (3.5 mm gap between bars, total 68.5 x 56 mm!)
    #    Check exact minimum 2D distance from bar bboxes to all 4 rib meshes!
    bar_ys = [-30.0, -10.0, 10.0, 30.0]
    for b_idx, dy in enumerate(bar_ys, start=1):
        v_world = bar_verts + np.array([BED_CX, BED_CY + dy, 0.0])
        lcx = 0.5 * (v_world[:, 0].min() + v_world[:, 0].max())
        lcy = 0.5 * (v_world[:, 1].min() + v_world[:, 1].max())
        v_local = v_world - np.array([lcx, lcy, 0.0])
        objects_data.append({
            "id": 4 + b_idx,
            "name": f"twin_crossbar_{b_idx}",
            "verts_local": v_local,
            "faces": bar_faces,
            "tx": float(lcx),
            "ty": float(lcy),
            "tz": 0.0,
        })
        world_meshes.append(trimesh.Trimesh(vertices=v_world, faces=bar_faces, process=False))

    # Verify zero collisions between ALL 8 parts using Shapely 2D footprints + 3D bounds!
    from shapely.geometry import MultiPoint
    from shapely.ops import unary_union

    # Compute exact 2D polygon per object via union of projected triangles (exact!)
    polys = []
    for wm in world_meshes:
        tris_2d = wm.vertices[wm.faces][:, :, :2]
        # Convex hull of triangles is exact for each triangle; fast union via Shapely
        from shapely.geometry import Polygon as SPoly
        tpolys = [SPoly(t) for t in tris_2d if abs((t[1][0]-t[0][0])*(t[2][1]-t[0][1]) - (t[2][0]-t[0][0])*(t[1][1]-t[0][1])) > 1e-6]
        polys.append(unary_union(tpolys))

    min_gap = 1e9
    worst_pair = None
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            d = polys[i].distance(polys[j])
            if d < min_gap:
                min_gap = d
                worst_pair = (objects_data[i]["name"], objects_data[j]["name"])

    assert min_gap >= 4.0, f"Parts too close or overlapping! min_gap={min_gap:.2f} mm between {worst_pair}"

    combined = trimesh.util.concatenate(world_meshes)
    w_min, w_max = combined.bounds
    assert w_min[0] >= 10.0 and w_max[0] <= BED_X - 10.0
    assert w_min[1] >= 10.0 and w_max[1] <= BED_Y - 10.0
    assert abs(w_min[2]) < 1e-5
    in_excl = np.logical_and(combined.vertices[:, 0] < 18.0, combined.vertices[:, 1] < 28.0)
    assert not np.any(in_excl), "Geometry enters Bambu front-left cutter exclusion zone!"

    # Also export centered STL plate for non-Bambu slicers
    centered_stl = combined.copy()
    centered_stl.apply_translation([-BED_CX, -BED_CY, 0.0])
    centered_stl.export(str(OUT_PLATE_STL))

    # Build 3MF XML & Bambu Studio configs
    content_types_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
  <Default Extension="config" ContentType="text/xml"/>
</Types>
"""
    rels_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>
"""
    model_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">',
        '  <metadata name="Application">BambuStudio-02.00.00.95</metadata>',
        '  <metadata name="BambuStudio:3mfVersion">1</metadata>',
        '  <metadata name="Title">Bridged Twin-Rib Firework Stabilizer (2 Units / Print Twice for 4 Sides - P2S PETG)</metadata>',
        '  <metadata name="Description">4x slim 10mm pointy-spike ribs + 4x interlocking dovetail cross-bridges (= 2 complete heavy-duty bridged twin-rib units on one 256x256 P2S plate). Print twice for all 4 sides.</metadata>',
        '  <resources>',
    ]
    for obj in objects_data:
        model_lines.append(f'    <object id="{obj["id"]}" type="model" name="{obj["name"]}">')
        model_lines.append('      <mesh>')
        model_lines.append('        <vertices>')
        for vx, vy, vz in obj["verts_local"]:
            model_lines.append(f'          <vertex x="{vx:.5f}" y="{vy:.5f}" z="{vz:.5f}"/>')
        model_lines.append('        </vertices>')
        model_lines.append('        <triangles>')
        for v1, v2, v3 in obj["faces"]:
            model_lines.append(f'          <triangle v1="{int(v1)}" v2="{int(v2)}" v3="{int(v3)}"/>')
        model_lines.append('        </triangles>')
        model_lines.append('      </mesh>')
        model_lines.append('    </object>')
    model_lines.append('  </resources>')
    model_lines.append('  <build>')
    for obj in objects_data:
        t_str = f'1 0 0 0 1 0 0 0 1 {obj["tx"]:.5f} {obj["ty"]:.5f} {obj["tz"]:.5f}'
        model_lines.append(f'    <item objectid="{obj["id"]}" transform="{t_str}" printable="1"/>')
    model_lines.append('  </build>')
    model_lines.append('</model>')
    model_xml = "\n".join(model_lines) + "\n"

    ms_lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<config>']
    for obj in objects_data:
        ms_lines.extend([
            f'  <object id="{obj["id"]}">',
            f'    <metadata key="name" value="{obj["name"]}"/>',
            '    <metadata key="extruder" value="1"/>',
            f'    <metadata face_count="{len(obj["faces"])}"/>',
            f'    <part id="{obj["id"]}" subtype="normal_part">',
            f'      <metadata key="name" value="{obj["name"]}"/>',
            '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>',
            '      <mesh_stat edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>',
            '    </part>',
            '  </object>',
        ])
    ms_lines.extend([
        '  <plate>',
        '    <metadata key="plater_id" value="1"/>',
        '    <metadata key="plater_name" value="2x Bridged Twin-Rib Units (Print 2x for 4 Sides)"/>',
        '    <metadata key="locked" value="false"/>',
    ])
    for obj in objects_data:
        ms_lines.extend([
            '    <model_instance>',
            f'      <metadata key="object_id" value="{obj["id"]}"/>',
            '      <metadata key="instance_id" value="0"/>',
            f'      <metadata key="identify_id" value="{obj["id"] * 100}"/>',
            '    </model_instance>',
        ])
    ms_lines.extend(['  </plate>', '  <assemble>'])
    for obj in objects_data:
        ms_lines.append(
            f'    <assemble_item object_id="{obj["id"]}" instance_id="0" '
            f'transform="1 0 0 0 1 0 0 0 1 {obj["tx"]:.5f} {obj["ty"]:.5f} {obj["tz"]:.5f}" offset="0 0 0"/>'
        )
    ms_lines.extend(['  </assemble>', '</config>'])
    model_settings_xml = "\n".join(ms_lines) + "\n"

    process_overrides = [
        "bottom_shell_layers",
        "brim_type",
        "elefant_foot_compensation",
        "enable_support",
        "initial_layer_print_height",
        "inner_wall_speed",
        "layer_height",
        "outer_wall_speed",
        "reduce_crossing_wall",
        "seam_position",
        "sparse_infill_density",
        "sparse_infill_pattern",
        "top_shell_layers",
        "wall_generator",
        "wall_loops",
    ]
    project_settings = {
        "from": "project",
        "version": "02.00.00.95",
        "printer_settings_id": "Bambu Lab P2S 0.4 nozzle",
        "inherits": "0.20mm Standard @BBL P2S",
        "print_settings_id": "0.20mm Standard @BBL P2S",
        "filament_settings_id": ["Generic PETG @BBL P2S"],
        "filament_type": ["PETG"],
        "filament_colour": ["#FF7A00"],
        "nozzle_diameter": ["0.4"],
        "curr_bed_type": "Textured PEI Plate",
        "different_settings_to_system": [";".join(process_overrides), "", ""],
        "layer_height": "0.24",
        "initial_layer_print_height": "0.24",
        "wall_loops": "3",
        "wall_generator": "arachne",
        "top_shell_layers": "4",
        "bottom_shell_layers": "4",
        "sparse_infill_density": "15%",
        "sparse_infill_pattern": "gyroid",
        "enable_support": "0",
        "brim_type": "no_brim",
        "reduce_crossing_wall": "1",
        "seam_position": "aligned",
        "elefant_foot_compensation": "0.15",
        "outer_wall_speed": "120",
        "inner_wall_speed": "180",
    }
    project_settings_json = json.dumps(project_settings, indent=4) + "\n"

    with zipfile.ZipFile(OUT_3MF, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", rels_xml)
        zf.writestr("3D/3dmodel.model", model_xml)
        zf.writestr("Metadata/model_settings.config", model_settings_xml)
        zf.writestr("Metadata/project_settings.config", project_settings_json)

    # Roundtrip XML/JSON verification
    with zipfile.ZipFile(OUT_3MF, "r") as zf:
        ET.fromstring(zf.read("[Content_Types].xml"))
        ET.fromstring(zf.read("_rels/.rels"))
        ET.fromstring(zf.read("3D/3dmodel.model"))
        ET.fromstring(zf.read("Metadata/model_settings.config"))
        json.loads(zf.read("Metadata/project_settings.config"))

    vol_cm3 = sum(m.volume for m in world_meshes) / 1000.0
    print(f"Verified {OUT_3MF.name} ({OUT_3MF.stat().st_size:,} bytes) + {OUT_PLATE_STL.name}")
    print(f"Objects: {len(world_meshes)} (4 ribs + 4 bridges), min_part_gap={min_gap:.2f} mm ({worst_pair})")
    print(f"Bed bounds X=[{w_min[0]:.2f}..{w_max[0]:.2f}], Y=[{w_min[1]:.2f}..{w_max[1]:.2f}], Z=[{w_min[2]:.2f}..{w_max[2]:.2f}]")
    print(f"Plate volume (2 complete units): {vol_cm3:.2f} cm3 (~70-75 g PETG per plate; ~140-150 g for all 4 sides)")


if __name__ == "__main__":
    build_3mf()
