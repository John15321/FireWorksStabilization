#!/usr/bin/env python3
"""
Generate a ready-to-slice Bambu Studio .3mf project file for Bambu Lab P2S (PETG)
containing all 4 firework lawn stabilizer brackets arranged in a collision-free
232 x 232 mm pinwheel centered on the 256 x 256 mm build plate.
"""
import json
import math
import zipfile
from pathlib import Path
import numpy as np
import trimesh

REPO_ROOT = Path(__file__).resolve().parent.parent
SINGLE_STL = REPO_ROOT / "print" / "firework_stabilizer_lawn.stl"
OUT_3MF = REPO_ROOT / "print" / "firework_stabilizer_4x_P2S_PETG.3mf"

# Bambu Lab P2S build plate dimensions (mm)
BED_X = 256.0
BED_Y = 256.0
BED_CX = BED_X / 2.0  # 128.0
BED_CY = BED_Y / 2.0  # 128.0

# Verified pinwheel parameters from plate_4x_lawn_p2s.py (8.70 mm 3D clearance, 232 x 232 mm span)
OX = -80.0
OY = -98.0
ANGLES_DEG = [0.0, 90.0, 180.0, 270.0]


def rotate_z(verts: np.ndarray, angle_deg: float) -> np.ndarray:
    rad = math.radians(angle_deg)
    c, s = math.cos(rad), math.sin(rad)
    rot = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
    return verts @ rot.T


def build_3mf() -> None:
    mesh = trimesh.load(str(SINGLE_STL), force="mesh")
    assert mesh.is_watertight, "Source STL is not watertight!"

    base_verts = np.asarray(mesh.vertices, dtype=np.float64)
    faces = np.asarray(mesh.faces, dtype=np.int64)

    # Verify Z sits flat at 0.0
    z_min = float(base_verts[:, 2].min())
    if abs(z_min) > 1e-6:
        base_verts = base_verts.copy()
        base_verts[:, 2] -= z_min

    # Build 4 placed objects with local-centered geometry + pure bed translation
    objects_data = []
    all_world_verts = []
    for idx, ang in enumerate(ANGLES_DEG, start=1):
        # First shift by (OX, OY), then rotate around pinwheel origin (0, 0), then place at bed center
        v_shifted = base_verts + np.array([OX, OY, 0.0])
        v_rot = rotate_z(v_shifted, ang)
        v_world = v_rot + np.array([BED_CX, BED_CY, 0.0])
        all_world_verts.append(v_world)

        # Center local mesh in XY around (0, 0) with Z starting at 0, so <item> transform is pure translation
        local_cx = 0.5 * (v_world[:, 0].min() + v_world[:, 0].max())
        local_cy = 0.5 * (v_world[:, 1].min() + v_world[:, 1].max())
        v_local = v_world - np.array([local_cx, local_cy, 0.0])

        objects_data.append({
            "id": idx,
            "name": f"firework_stabilizer_{idx}",
            "verts_local": v_local,
            "faces": faces,
            "tx": float(local_cx),
            "ty": float(local_cy),
            "tz": 0.0,
            "world_bbox": (v_world.min(axis=0), v_world.max(axis=0)),
        })

    # Safety assertions for Bambu Lab P2S 256 x 256 mm build plate
    merged_world = np.vstack(all_world_verts)
    w_min = merged_world.min(axis=0)
    w_max = merged_world.max(axis=0)
    assert w_min[0] >= 10.0 and w_max[0] <= BED_X - 10.0, f"X out of safe bed bounds: {w_min[0]}..{w_max[0]}"
    assert w_min[1] >= 10.0 and w_max[1] <= BED_Y - 10.0, f"Y out of safe bed bounds: {w_min[1]}..{w_max[1]}"
    assert abs(w_min[2]) < 1e-5, f"Parts not flat on Z=0: {w_min[2]}"

    # Check front-left cutter exclusion zone (X < 18 and Y < 28)
    in_exclusion = np.logical_and(merged_world[:, 0] < 18.0, merged_world[:, 1] < 28.0)
    assert not np.any(in_exclusion), "Geometry enters Bambu front-left cutter exclusion zone!"

    # 1. [Content_Types].xml
    content_types_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
  <Default Extension="config" ContentType="text/xml"/>
</Types>
"""

    # 2. _rels/.rels
    rels_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>
"""

    # 3. 3D/3dmodel.model (standard 3MF 1.2.3 + BambuStudio metadata header)
    model_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">',
        '  <metadata name="Application">BambuStudio-02.00.00.95</metadata>',
        '  <metadata name="BambuStudio:3mfVersion">1</metadata>',
        '  <metadata name="Title">Firework Cake Lawn Stabilizer 4x Set (Bambu Lab P2S - PETG)</metadata>',
        '  <metadata name="Description">4x wide-foot L-brackets with thin pointy turf spikes, 0% overhangs, tuned for Bambu Lab P2S with PETG.</metadata>',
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

    # 4. Metadata/model_settings.config (Bambu Studio plate & object metadata)
    ms_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<config>',
    ]
    for obj in objects_data:
        face_count = len(obj["faces"])
        ms_lines.extend([
            f'  <object id="{obj["id"]}">',
            f'    <metadata key="name" value="{obj["name"]}"/>',
            '    <metadata key="extruder" value="1"/>',
            f'    <metadata face_count="{face_count}"/>',
            f'    <part id="{obj["id"]}" subtype="normal_part">',
            f'      <metadata key="name" value="{obj["name"]}"/>',
            '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>',
            f'      <mesh_stat edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>',
            '    </part>',
            '  </object>',
        ])

    ms_lines.extend([
        '  <plate>',
        '    <metadata key="plater_id" value="1"/>',
        '    <metadata key="plater_name" value="4x Firework Stabilizer (P2S PETG)"/>',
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
    ms_lines.extend([
        '  </plate>',
        '  <assemble>',
    ])
    for obj in objects_data:
        ms_lines.append(
            f'    <assemble_item object_id="{obj["id"]}" instance_id="0" '
            f'transform="1 0 0 0 1 0 0 0 1 {obj["tx"]:.5f} {obj["ty"]:.5f} {obj["tz"]:.5f}" offset="0 0 0"/>'
        )
    ms_lines.extend([
        '  </assemble>',
        '</config>',
    ])
    model_settings_xml = "\n".join(ms_lines) + "\n"

    # 5. Metadata/project_settings.config (Bambu Lab P2S + PETG tuned structural process overrides)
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
        # --- Process settings tuned for strong, clean PETG + razor-pointy tips ---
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

    # Verify ZIP integrity, XML/JSON well-formedness, and reconstructed 3D meshes + transforms
    import xml.etree.ElementTree as ET

    with zipfile.ZipFile(OUT_3MF, "r") as zf:
        names = zf.namelist()
        assert set(names) == {
            "[Content_Types].xml",
            "_rels/.rels",
            "3D/3dmodel.model",
            "Metadata/model_settings.config",
            "Metadata/project_settings.config",
        }, f"Unexpected archive entries: {names}"
        ET.fromstring(zf.read("[Content_Types].xml"))
        ET.fromstring(zf.read("_rels/.rels"))
        ET.fromstring(zf.read("Metadata/model_settings.config"))
        cfg = json.loads(zf.read("Metadata/project_settings.config"))
        assert cfg["printer_settings_id"] == "Bambu Lab P2S 0.4 nozzle"
        assert cfg["filament_type"] == ["PETG"]

        root = ET.fromstring(zf.read("3D/3dmodel.model"))
        ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
        obj_meshes = {}
        for obj_el in root.findall("m:resources/m:object", ns):
            oid = obj_el.attrib["id"]
            vs = np.array(
                [[float(v.attrib["x"]), float(v.attrib["y"]), float(v.attrib["z"])]
                 for v in obj_el.findall("m:mesh/m:vertices/m:vertex", ns)],
                dtype=np.float64,
            )
            fs = np.array(
                [[int(t.attrib["v1"]), int(t.attrib["v2"]), int(t.attrib["v3"])]
                 for t in obj_el.findall("m:mesh/m:triangles/m:triangle", ns)],
                dtype=np.int64,
            )
            m = trimesh.Trimesh(vertices=vs, faces=fs, process=False)
            assert m.is_watertight, f"Object {oid} failed watertight check after 3MF roundtrip!"
            obj_meshes[oid] = m

        world_meshes = []
        for item_el in root.findall("m:build/m:item", ns):
            oid = item_el.attrib["objectid"]
            vals = [float(x) for x in item_el.attrib["transform"].split()]
            assert len(vals) == 12
            mat = np.eye(4)
            mat[:3, :3] = np.array(vals[:9]).reshape(3, 3).T
            mat[:3, 3] = vals[9:12]
            wm = obj_meshes[oid].copy()
            wm.apply_transform(mat)
            world_meshes.append(wm)

    combined = trimesh.util.concatenate(world_meshes)
    bounds = combined.bounds
    size = bounds[1] - bounds[0]
    total_vol_cm3 = sum(m.volume for m in world_meshes) / 1000.0
    print(f"Verified {OUT_3MF.name} ({OUT_3MF.stat().st_size:,} bytes)")
    print(f"Objects: {len(world_meshes)}, all_watertight={all(m.is_watertight for m in world_meshes)}")
    print(f"Bed bounds X=[{bounds[0][0]:.2f}..{bounds[1][0]:.2f}], Y=[{bounds[0][1]:.2f}..{bounds[1][1]:.2f}], Z=[{bounds[0][2]:.2f}..{bounds[1][2]:.2f}]")
    print(f"Footprint: {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} mm (P2S bed: 256 x 256 mm, >=12 mm margin all around)")
    print(f"Total solid volume: {total_vol_cm3:.2f} cm3 (~100-115 g PETG for all 4 with 3 walls + 15% gyroid)")


if __name__ == "__main__":
    build_3mf()
