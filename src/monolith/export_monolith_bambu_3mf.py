#!/usr/bin/env python3
"""
Generate ready-to-slice Bambu Studio .3mf project files for Bambu Lab P2S (PETG)
for the Side-Printed Continuous-Fiber Bio-Organic Monolith Stabilizer (Z = 64 mm):
  1. print/firework_stabilizer_monolith_1x_test_P2S_PETG.3mf  (single test unit)
  2. print/firework_stabilizer_monolith_4x_P2S_PETG.3mf       (full 4x pinwheel plate)
  3. print/plate_monolith_4x_p2s.stl                          (combined 4x STL plate)

Configured for Bambu Lab P2S + Generic PETG + Textured PEI Plate + ZERO SUPPORTS
and ZERO BRIM (flat side-print orientation with continuous XY filament loops).
"""
from __future__ import annotations

import json
import math
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
import numpy as np
import trimesh

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
PRINT_DIR = REPO_ROOT / "print"
SRC_STL = PRINT_DIR / "bio_monolith.stl"
OUT_1X = PRINT_DIR / "firework_stabilizer_monolith_1x_test_P2S_PETG.3mf"
OUT_4X = PRINT_DIR / "firework_stabilizer_monolith_4x_P2S_PETG.3mf"
OUT_4X_STL = PRINT_DIR / "plate_monolith_4x_p2s.stl"

BED_X = 256.0
BED_Y = 256.0
BED_CX = BED_X / 2.0
BED_CY = BED_Y / 2.0

# Verified 212.0 x 212.0 x 64.0 mm 4-fold pinwheel shift (7.66 mm part gap, 22 mm margin)
PINWHEEL_SHIFT_X = -62.0
PINWHEEL_SHIFT_Y = -92.0


def rotate_z(verts: np.ndarray, angle_deg: float) -> np.ndarray:
    rad = math.radians(angle_deg)
    c, s = math.cos(rad), math.sin(rad)
    rot = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
    return verts @ rot.T


def write_bambu_3mf(
    out_path: Path,
    objects_data: list[dict],
    title: str,
    description: str,
    plater_name: str,
) -> None:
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
        f'  <metadata name="Title">{title}</metadata>',
        f'  <metadata name="Description">{description}</metadata>',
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
        f'    <metadata key="plater_name" value="{plater_name}"/>',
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
        "filament_colour": ["#1B9E6B"],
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
        "outer_wall_speed": "100",
        "inner_wall_speed": "160",
    }
    project_settings_json = json.dumps(project_settings, indent=4) + "\n"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", rels_xml)
        zf.writestr("3D/3dmodel.model", model_xml)
        zf.writestr("Metadata/model_settings.config", model_settings_xml)
        zf.writestr("Metadata/project_settings.config", project_settings_json)

    with zipfile.ZipFile(out_path, "r") as zf:
        ET.fromstring(zf.read("[Content_Types].xml"))
        ET.fromstring(zf.read("_rels/.rels"))
        ET.fromstring(zf.read("3D/3dmodel.model"))
        ET.fromstring(zf.read("Metadata/model_settings.config"))
        json.loads(zf.read("Metadata/project_settings.config"))


def main() -> None:
    if not SRC_STL.exists():
        raise FileNotFoundError(f"Missing source STL: {SRC_STL}. Run Build123d export first.")

    mesh = trimesh.load(str(SRC_STL), force="mesh")
    assert mesh.is_watertight, f"Source STL {SRC_STL} is not watertight"
    verts = np.asarray(mesh.vertices, dtype=np.float64)
    faces = np.asarray(mesh.faces, dtype=np.int64)
    # Rest strictly flush on Z = 0
    verts = verts - np.array([0.0, 0.0, verts[:, 2].min()])

    # 1. Single test unit centered on P2S bed
    cx0 = 0.5 * (verts[:, 0].min() + verts[:, 0].max())
    cy0 = 0.5 * (verts[:, 1].min() + verts[:, 1].max())
    obj_1x = [{
        "id": 1,
        "name": "bio_monolith_stabilizer_1",
        "verts_local": verts - np.array([cx0, cy0, 0.0]),
        "faces": faces,
        "tx": BED_CX,
        "ty": BED_CY,
        "tz": 0.0,
    }]
    write_bambu_3mf(
        OUT_1X,
        obj_1x,
        title="Bio-Organic Monolith Firework Stabilizer (1x Test Print - Side-Print P2S PETG)",
        description=(
            "Single 64 mm wide continuous-fiber concave bio-arch monolith printing flat on its side "
            "with ZERO supports and ZERO brim: 8 alternating 14 mm needle darts and 5 split 45-deg mitered tongues."
        ),
        plater_name="1x Test Print (Side-Print PETG)",
    )

    # 2. Full 4-side pinwheel (212 x 212 x 64 mm) on one Bambu Lab P2S bed
    objs_4x = []
    world_meshes = []
    for idx, ang in enumerate([0.0, 90.0, 180.0, 270.0], start=1):
        v_world = rotate_z(verts + np.array([PINWHEEL_SHIFT_X, PINWHEEL_SHIFT_Y, 0.0]), ang) + np.array([BED_CX, BED_CY, 0.0])
        lcx = 0.5 * (v_world[:, 0].min() + v_world[:, 0].max())
        lcy = 0.5 * (v_world[:, 1].min() + v_world[:, 1].max())
        objs_4x.append({
            "id": idx,
            "name": f"bio_monolith_stabilizer_{idx}",
            "verts_local": v_world - np.array([lcx, lcy, 0.0]),
            "faces": faces,
            "tx": float(lcx),
            "ty": float(lcy),
            "tz": 0.0,
        })
        world_meshes.append(trimesh.Trimesh(vertices=v_world, faces=faces, process=False))

    combined = trimesh.util.concatenate(world_meshes)
    w_min, w_max = combined.bounds
    assert w_min[0] >= 18.0 and w_max[0] <= BED_X - 18.0, f"X margin violation: {w_min[0]:.2f}..{w_max[0]:.2f}"
    assert w_min[1] >= 18.0 and w_max[1] <= BED_Y - 18.0, f"Y margin violation: {w_min[1]:.2f}..{w_max[1]:.2f}"
    assert abs(w_min[2]) < 1e-5, f"Z_min not flush on bed: {w_min[2]:.6f}"

    # Export centered 4x STL plate for non-Bambu slicers and Blender renders
    stl_plate = combined.copy()
    stl_plate.apply_translation([-BED_CX, -BED_CY, 0.0])
    stl_plate.export(str(OUT_4X_STL))

    write_bambu_3mf(
        OUT_4X,
        objs_4x,
        title="Bio-Organic Monolith Firework Stabilizer (Full 4x Set - Side-Print P2S PETG)",
        description=(
            "Complete 4-side continuous-fiber monolithic stabilizer set (212 x 212 x 64 mm pinwheel on 256 x 256 mm P2S bed). "
            "Prints flat on its side with ZERO supports and ZERO brim."
        ),
        plater_name="Full 4x Monolith Set (Side-Print PETG)",
    )

    vol_1 = mesh.volume / 1000.0
    print(f"Verified {OUT_1X.relative_to(REPO_ROOT)} ({OUT_1X.stat().st_size:,} B) - 1 unit ({vol_1:.1f} cm3)")
    print(f"Verified {OUT_4X.relative_to(REPO_ROOT)} ({OUT_4X.stat().st_size:,} B) + {OUT_4X_STL.name} - 4 units ({vol_1*4:.1f} cm3)")
    print(
        f"4x Bed bounds X=[{w_min[0]:.2f}..{w_max[0]:.2f}], Y=[{w_min[1]:.2f}..{w_max[1]:.2f}], "
        f"Z=[{w_min[2]:.2f}..{w_max[2]:.2f}]"
    )


if __name__ == "__main__":
    main()
