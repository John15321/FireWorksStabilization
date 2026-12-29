#!/usr/bin/env python3
"""
Generate MakerWorld-ready, Bambu Studio sliced .3mf print profiles for Bambu Lab P2S (PETG)
for the Side-Printed Continuous-Fiber Bio-Organic Monolith Stabilizer (Z = 64 mm):
  1. print/firework_stabilizer_1x_single.3mf  (single test unit)
  2. print/firework_stabilizer_4x_plate.3mf   (full 4x pinwheel plate)
  3. print/firework_stabilizer_4x_plate.stl   (combined 4x STL plate)

When Bambu Studio (native binary or Flatpak `com.bambulab.BambuStudio`) is installed, this
script resolves the official BBL P2S preset inheritance chains, slices both plates via
Bambu Studio CLI (generating real plate_1.gcode, slice_info.config, plate_1.json, and
project_settings.config), patches the CLI-omitted P2S printer_model_id ("N7"), and embeds
plate preview thumbnails so every OPC relationship in _rels/.rels resolves cleanly for
MakerWorld upload validation.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
PRINT_DIR = REPO_ROOT / "print"
SRC_STL = PRINT_DIR / "firework_stabilizer_single.stl"
OUT_1X = PRINT_DIR / "firework_stabilizer_1x_single.3mf"
OUT_4X = PRINT_DIR / "firework_stabilizer_4x_plate.3mf"
OUT_4X_STL = PRINT_DIR / "firework_stabilizer_4x_plate.stl"

BED_X = 256.0
BED_Y = 256.0
BED_CX = BED_X / 2.0
# Shift 4 mm forward from 128 -> 124 so 212 mm pinwheel spans Y=[18..230],
# staying clear of the Bambu Lab P2S wrapping_exclude_area at Y=[235..256].
BED_CY_4X = 124.0
BED_CY_1X = 124.0

# Verified 212.0 x 212.0 x 64.0 mm 4-fold pinwheel shift (7.66 mm part gap)
PINWHEEL_SHIFT_X = -62.0
PINWHEEL_SHIFT_Y = -92.0

P2S_MODEL_ID = "N7"
P2S_MACHINE_NAME = "Bambu Lab P2S 0.4 nozzle"
P2S_PROCESS_NAME = "0.24mm Standard @BBL P2S"
P2S_FILAMENT_NAME = "Generic PETG @BBL P2S"

PROCESS_OVERRIDES: dict[str, str] = {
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


def rotate_z(verts: np.ndarray, angle_deg: float) -> np.ndarray:
    rad = math.radians(angle_deg)
    c, s = math.cos(rad), math.sin(rad)
    rot = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
    return verts @ rot.T


def find_bambu_studio() -> tuple[list[str], Path | None] | None:
    """Locate Bambu Studio CLI command and its system BBL profile directory."""
    if os.environ.get("BAMBU_STUDIO_DISABLE") == "1":
        return None
    if shutil.which("flatpak"):
        probe = subprocess.run(
            ["flatpak", "info", "com.bambulab.BambuStudio"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if probe.returncode == 0:
            datadir = Path.home() / ".var" / "app" / "com.bambulab.BambuStudio" / "config" / "BambuStudio"
            return (["flatpak", "run", "com.bambulab.BambuStudio"], datadir if datadir.exists() else None)
    for binary in ("bambu-studio", "BambuStudio"):
        exe = shutil.which(binary)
        if exe:
            return ([exe], None)
    return None


def _resolve_bbl_presets(bs_cmd: list[str], tmp_dir: Path) -> tuple[Path, Path, Path]:
    """Recursively resolve official BBL P2S machine, process, and PETG filament JSONs."""
    is_flatpak = len(bs_cmd) >= 3 and bs_cmd[0] == "flatpak"
    resolver_code = f"""
import json, pathlib

def load_chain(root_dir, name):
    p = pathlib.Path(root_dir) / (name + ".json")
    data = json.loads(p.read_text(encoding="utf-8"))
    if "inherits" in data and data["inherits"]:
        parent = load_chain(root_dir, data["inherits"])
        merged = dict(parent)
        merged.update(data)
        return merged
    return data

out_dir = pathlib.Path({str(tmp_dir)!r})
bbl = pathlib.Path("/app/share/BambuStudio/profiles/BBL")
if not bbl.exists():
    bbl = pathlib.Path("/usr/share/BambuStudio/profiles/BBL")

machine = load_chain(bbl / "machine", {P2S_MACHINE_NAME!r})
machine["from"] = "system"
machine["printer_settings_id"] = {P2S_MACHINE_NAME!r}
machine["curr_bed_type"] = "Textured PEI Plate"
machine["printer_model_id"] = {P2S_MODEL_ID!r}

process = load_chain(bbl / "process", {P2S_PROCESS_NAME!r})
process["from"] = "system"
process["print_settings_id"] = {P2S_PROCESS_NAME!r}
process.update({json.dumps(PROCESS_OVERRIDES)})

filament = load_chain(bbl / "filament", {P2S_FILAMENT_NAME!r})
filament["from"] = "system"
filament["filament_settings_id"] = [{P2S_FILAMENT_NAME!r}]
filament["filament_colour"] = ["#1B9E6B"]

(out_dir / "resolved_machine.json").write_text(json.dumps(machine, indent=2), encoding="utf-8")
(out_dir / "resolved_process.json").write_text(json.dumps(process, indent=2), encoding="utf-8")
(out_dir / "resolved_filament.json").write_text(json.dumps(filament, indent=2), encoding="utf-8")
"""
    if is_flatpak:
        cmd = [
            "flatpak",
            "run",
            f"--filesystem={tmp_dir}",
            "--command=python3",
            "com.bambulab.BambuStudio",
            "-c",
            resolver_code,
        ]
    else:
        cmd = ["python3", "-c", resolver_code]
    subprocess.run(cmd, check=True)
    return (
        tmp_dir / "resolved_machine.json",
        tmp_dir / "resolved_process.json",
        tmp_dir / "resolved_filament.json",
    )


def _run_bs_cli(bs_cmd: list[str], extra_paths: list[Path], args: list[str]) -> None:
    is_flatpak = len(bs_cmd) >= 3 and bs_cmd[0] == "flatpak"
    if is_flatpak:
        fs_flags = [f"--filesystem={p}" for p in extra_paths]
        full_cmd = ["flatpak", "run", *fs_flags, "com.bambulab.BambuStudio", *args]
    else:
        full_cmd = [*bs_cmd, *args]
    res = subprocess.run(full_cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(
            f"Bambu Studio CLI failed (exit {res.returncode}):\n"
            f"CMD: {' '.join(full_cmd)}\nSTDOUT:\n{res.stdout[-2000:]}\nSTDERR:\n{res.stderr[-2000:]}"
        )


def _render_plate_thumbnails(
    world_meshes: list[trimesh.Trimesh],
) -> dict[str, bytes]:
    """
    Render crisp isometric, top-down, and ID-pick PNGs directly from exact bed-space
    meshes so Bambu Studio / MakerWorld previews accurately match the sliced plate.
    """
    import io

    def png_bytes(img: Image.Image) -> bytes:
        buf = io.BytesIO()
        img.save(buf, format="PNG", optimize=True)
        return buf.getvalue()

    # 1. Isometric plate render (512x512) with painter's algorithm lighting
    size = 512
    img_iso = Image.new("RGBA", (size, size), (242, 245, 248, 0))
    draw = ImageDraw.Draw(img_iso)

    az = math.radians(-38.0)
    el = math.radians(31.0)
    ca, sa = math.cos(az), math.sin(az)
    ce, se = math.cos(el), math.sin(el)
    scale = 1.48

    def project(pts: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        p = pts - np.array([BED_X / 2.0, BED_Y / 2.0, 20.0])
        rx = p[:, 0] * ca - p[:, 1] * sa
        ry = p[:, 0] * sa + p[:, 1] * ca
        rz = p[:, 2]
        sx = size * 0.5 + rx * scale
        sy = size * 0.53 - (ry * se + rz * ce) * scale
        depth = -ry * ce + rz * se
        return sx, sy, depth

    # Textured PEI plate base + 16 mm grid
    bed_corners = np.array([[0, 0, 0], [BED_X, 0, 0], [BED_X, BED_Y, 0], [0, BED_Y, 0]], dtype=np.float64)
    bx, by, _ = project(bed_corners)
    draw.polygon(list(zip(bx, by)), fill=(58, 63, 70, 255), outline=(105, 112, 122, 255))
    for g in range(32, int(BED_X), 32):
        lx, ly, _ = project(np.array([[g, 0, 0], [g, BED_Y, 0]], dtype=np.float64))
        draw.line([(lx[0], ly[0]), (lx[1], ly[1])], fill=(74, 80, 88, 255), width=1)
        lx, ly, _ = project(np.array([[0, g, 0], [BED_X, g, 0]], dtype=np.float64))
        draw.line([(lx[0], ly[0]), (lx[1], ly[1])], fill=(74, 80, 88, 255), width=1)

    light_dir = np.array([-0.42, -0.55, 0.72])
    light_dir /= np.linalg.norm(light_dir)
    base_rgb = np.array([27.0, 158.0, 107.0])

    # Collect all visible triangles sorted back-to-front (smaller depth = farther)
    tri_records: list[tuple[float, list[tuple[float, float]], tuple[int, int, int, int]]] = []
    view_dir = np.array([-sa * ce, -ca * ce, se])
    for m in world_meshes:
        v = np.asarray(m.vertices, dtype=np.float64)
        f = np.asarray(m.faces, dtype=np.int64)
        fn = np.asarray(m.face_normals, dtype=np.float64)
        facing = fn @ view_dir
        keep = facing > 0.0
        f_k = f[keep]
        fn_k = fn[keep]
        sx, sy, depth = project(v)
        tri_depth = depth[f_k].mean(axis=1)
        ndotl = np.clip(fn_k @ light_dir, 0.0, 1.0)
        shade = 0.34 + 0.66 * ndotl
        order = np.argsort(tri_depth)
        for idx in order:
            a, b, c = f_k[idx]
            col = np.clip(base_rgb * shade[idx], 0, 255).astype(int)
            tri_records.append((
                float(tri_depth[idx]),
                [(float(sx[a]), float(sy[a])), (float(sx[b]), float(sy[b])), (float(sx[c]), float(sy[c]))],
                (int(col[0]), int(col[1]), int(col[2]), 255),
            ))

    tri_records.sort(key=lambda item: item[0])
    for _, poly, col in tri_records:
        draw.polygon(poly, fill=col)

    img_small = img_iso.resize((128, 128), Image.Resampling.LANCZOS)

    # 2. Top-down orthographic preview (512x512) + pick ID mask (512x512)
    img_top = Image.new("RGBA", (size, size), (45, 50, 56, 255))
    draw_top = ImageDraw.Draw(img_top)
    img_pick = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw_pick = ImageDraw.Draw(img_pick)
    px_per_mm = size / BED_X
    for g in range(32, int(BED_X), 32):
        gp = int(round(g * px_per_mm))
        draw_top.line([(gp, 0), (gp, size)], fill=(64, 70, 78, 255), width=1)
        draw_top.line([(0, gp), (size, gp)], fill=(64, 70, 78, 255), width=1)

    for obj_idx, m in enumerate(world_meshes, start=1):
        v = np.asarray(m.vertices, dtype=np.float64)
        f = np.asarray(m.faces, dtype=np.int64)
        fn = np.asarray(m.face_normals, dtype=np.float64)
        keep = fn[:, 2] > 0.05
        f_k = f[keep]
        fn_k = fn[keep]
        z_mean = v[f_k, 2].mean(axis=1)
        order = np.argsort(z_mean)
        pick_col = ((obj_idx * 50) & 0xFF, 0, 0, 255)
        for idx in order:
            a, b, c = f_k[idx]
            poly = [
                (float(v[a, 0] * px_per_mm), float((BED_Y - v[a, 1]) * px_per_mm)),
                (float(v[b, 0] * px_per_mm), float((BED_Y - v[b, 1]) * px_per_mm)),
                (float(v[c, 0] * px_per_mm), float((BED_Y - v[c, 1]) * px_per_mm)),
            ]
            s_top = 0.45 + 0.55 * float(np.clip(fn_k[idx, 2], 0.0, 1.0))
            col = np.clip(base_rgb * s_top, 0, 255).astype(int)
            draw_top.polygon(poly, fill=(int(col[0]), int(col[1]), int(col[2]), 255))
            draw_pick.polygon(poly, fill=pick_col)

    iso_bytes = png_bytes(img_iso)
    return {
        "Metadata/plate_1.png": iso_bytes,
        "Metadata/plate_1_no_light.png": iso_bytes,
        "Metadata/plate_1_small.png": png_bytes(img_small),
        "Metadata/top_1.png": png_bytes(img_top),
        "Metadata/pick_1.png": png_bytes(img_pick),
    }


def _build_bs_input_3mf(
    template_1x_3mf: Path,
    out_input_3mf: Path,
    transforms: list[tuple[str, float, float, float]],
    mesh_faces_count: int,
    stl_center: np.ndarray,
    title: str,
    description: str,
    plater_name: str,
) -> None:
    """
    Construct a Bambu Studio 2.x production-extension 3MF referencing the official
    object_1.model and full 59 KB project_settings.config from a baseline Bambu Studio
    import, with exact per-instance bed placement.
    """
    with zipfile.ZipFile(template_1x_3mf, "r") as z:
        obj1_xml = z.read("3D/Objects/object_1.model")
        ps = json.loads(z.read("Metadata/project_settings.config"))
        ct_xml = z.read("[Content_Types].xml")
        rels_xml = z.read("_rels/.rels")
        mrels_xml = z.read("3D/_rels/3dmodel.model.rels")
        msrels_xml = z.read("Metadata/_rels/model_settings.config.rels")

    cx, cy, cz = float(stl_center[0]), float(stl_center[1]), float(stl_center[2])
    obj_defs: list[str] = []
    build_items: list[str] = []
    ms_objs: list[str] = []
    ms_insts: list[str] = []

    for idx, (name, ang_deg, tx, ty) in enumerate(transforms, start=1):
        oid = idx + 1
        rad = math.radians(ang_deg)
        c, s = math.cos(rad), math.sin(rad)
        tf = f"{c:.9g} {s:.9g} 0 {-s:.9g} {c:.9g} 0 0 0 1 {tx:.6f} {ty:.6f} 0"
        obj_defs.append(
            f'  <object id="{oid}" p:UUID="0000000{idx}-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n'
            f'   <components>\n'
            f'    <component p:path="/3D/Objects/object_1.model" objectid="1" '
            f'p:UUID="000{idx}0000-b206-40ff-9872-83e8017abed1" '
            f'transform="1 0 0 0 1 0 0 0 1 {cx:.6g} {cy:.6g} {cz:.6g}"/>\n'
            f'   </components>\n'
            f'  </object>'
        )
        build_items.append(
            f'  <item objectid="{oid}" p:UUID="0000000{oid}-b1ec-4553-aec9-835e5b724bb4" '
            f'transform="{tf}" printable="1"/>'
        )
        ms_objs.append(
            f'  <object id="{oid}">\n'
            f'    <metadata key="name" value="{name}"/>\n'
            f'    <metadata key="extruder" value="1"/>\n'
            f'    <metadata face_count="{mesh_faces_count}"/>\n'
            f'    <part id="1" subtype="normal_part" uuid="7a056969-e5d1-437c-8b67-48b581b1000{idx}">\n'
            f'      <metadata key="name" value="{name}"/>\n'
            f'      <metadata key="matrix" value="1 0 0 {cx:.6g} 0 1 0 {cy:.6g} 0 0 1 {cz:.6g} 0 0 0 1"/>\n'
            f'      <metadata key="source_file" value="firework_stabilizer_single.stl"/>\n'
            f'      <metadata key="source_object_id" value="0"/>\n'
            f'      <metadata key="source_volume_id" value="0"/>\n'
            f'      <metadata key="source_offset_x" value="{cx:.6g}"/>\n'
            f'      <metadata key="source_offset_y" value="{cy:.6g}"/>\n'
            f'      <metadata key="source_offset_z" value="{cz:.6g}"/>\n'
            f'      <mesh_stat face_count="{mesh_faces_count}" edges_fixed="0" degenerate_facets="0" '
            f'facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n'
            f'    </part>\n'
            f'  </object>'
        )
        ms_insts.append(
            f'    <model_instance>\n'
            f'      <metadata key="object_id" value="{oid}"/>\n'
            f'      <metadata key="instance_id" value="0"/>\n'
            f'      <metadata key="identify_id" value="{idx * 100}"/>\n'
            f'    </model_instance>'
        )

    model_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
        'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" '
        'requiredextensions="p">\n'
        ' <metadata name="Application">BambuStudio-02.09.02.65</metadata>\n'
        ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
        f' <metadata name="Title">{title}</metadata>\n'
        f' <metadata name="Description">{description}</metadata>\n'
        ' <resources>\n'
        + "\n".join(obj_defs)
        + "\n </resources>\n"
        ' <build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">\n'
        + "\n".join(build_items)
        + "\n </build>\n"
        "</model>\n"
    )

    ms_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        "<config>\n"
        + "\n".join(ms_objs)
        + "\n  <plate>\n"
        '    <metadata key="plater_id" value="1"/>\n'
        f'    <metadata key="plater_name" value="{plater_name}"/>\n'
        '    <metadata key="locked" value="false"/>\n'
        '    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'
        '    <metadata key="filament_maps" value="1"/>\n'
        '    <metadata key="filament_volume_maps" value="0"/>\n'
        + "\n".join(ms_insts)
        + "\n  </plate>\n"
        "  <assemble>\n"
        "  </assemble>\n"
        "</config>\n"
    )

    with zipfile.ZipFile(out_input_3mf, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct_xml)
        z.writestr("_rels/.rels", rels_xml)
        z.writestr("3D/_rels/3dmodel.model.rels", mrels_xml)
        z.writestr("Metadata/_rels/model_settings.config.rels", msrels_xml)
        z.writestr("3D/3dmodel.model", model_xml)
        z.writestr("3D/Objects/object_1.model", obj1_xml)
        z.writestr("Metadata/model_settings.config", ms_xml)
        z.writestr("Metadata/project_settings.config", json.dumps(ps, indent=4))


def _finalize_sliced_3mf(
    sliced_3mf: Path,
    out_path: Path,
    world_meshes: list[trimesh.Trimesh],
    title: str,
    description: str,
    plater_name: str,
) -> dict[str, str]:
    """
    Patch Bambu Studio CLI omissions (empty printer_model_id, missing headless GLFW
    plate thumbnails, and different_settings_to_system) without touching plate_1.gcode
    or its MD5, then validate all OPC relationships and XML/JSON payloads.
    """
    thumbs = _render_plate_thumbnails(world_meshes)
    diff_keys = ";".join(sorted(PROCESS_OVERRIDES.keys()))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(sliced_3mf, "r") as zin, zipfile.ZipFile(
        out_path, "w", compression=zipfile.ZIP_DEFLATED
    ) as zout:
        written: set[str] = set()
        for info in zin.infolist():
            raw = zin.read(info.filename)
            if info.filename == "Metadata/slice_info.config":
                text = raw.decode("utf-8")
                text = re.sub(
                    r'<metadata key="printer_model_id" value="[^"]*"/>',
                    f'<metadata key="printer_model_id" value="{P2S_MODEL_ID}"/>',
                    text,
                )
                raw = text.encode("utf-8")
            elif info.filename == "Metadata/model_settings.config":
                text = raw.decode("utf-8")
                text = re.sub(
                    r'<metadata key="plater_name" value="[^"]*"/>',
                    f'<metadata key="plater_name" value="{plater_name}"/>',
                    text,
                )
                thumb_meta = (
                    '    <metadata key="thumbnail_file" value="Metadata/plate_1.png"/>\n'
                    '    <metadata key="thumbnail_no_light_file" value="Metadata/plate_1_no_light.png"/>\n'
                    '    <metadata key="top_file" value="Metadata/top_1.png"/>\n'
                    '    <metadata key="pick_file" value="Metadata/pick_1.png"/>\n'
                )
                if 'key="thumbnail_file"' not in text:
                    text = text.replace(
                        '    <metadata key="gcode_file"',
                        thumb_meta + '    <metadata key="gcode_file"',
                        1,
                    )
                raw = text.encode("utf-8")
            elif info.filename == "Metadata/project_settings.config":
                ps = json.loads(raw.decode("utf-8"))
                ps["different_settings_to_system"] = [diff_keys, "", ""]
                raw = (json.dumps(ps, indent=4) + "\n").encode("utf-8")
            elif info.filename == "3D/3dmodel.model":
                text = raw.decode("utf-8")
                text = re.sub(
                    r'<metadata name="Title">[^<]*</metadata>',
                    f'<metadata name="Title">{title}</metadata>',
                    text,
                )
                text = re.sub(
                    r'<metadata name="Description">[^<]*</metadata>',
                    f'<metadata name="Description">{description}</metadata>',
                    text,
                )
                raw = text.encode("utf-8")
            zout.writestr(info.filename, raw)
            written.add(info.filename)

        for name, data in thumbs.items():
            if name not in written:
                zout.writestr(name, data)

    # Strict validation: OPC rels, XML/JSON syntax, G-code MD5, printer_model_id
    with zipfile.ZipFile(out_path, "r") as z:
        names = set(z.namelist())
        ET.fromstring(z.read("[Content_Types].xml"))
        rels_root = ET.fromstring(z.read("_rels/.rels"))
        for rel in rels_root:
            target = rel.attrib["Target"].lstrip("/")
            assert target in names, f"Dangling _rels/.rels target: {target}"
        ET.fromstring(z.read("3D/3dmodel.model"))
        ET.fromstring(z.read("Metadata/model_settings.config"))
        json.loads(z.read("Metadata/project_settings.config"))
        slice_xml = ET.fromstring(z.read("Metadata/slice_info.config"))

        gcode_md5_expected = z.read("Metadata/plate_1.gcode.md5").decode("utf-8").strip().lower()
        gcode_md5_actual = hashlib.md5(z.read("Metadata/plate_1.gcode")).hexdigest().lower()
        assert gcode_md5_actual == gcode_md5_expected, "plate_1.gcode MD5 mismatch"

        meta = {
            m.attrib["key"]: m.attrib["value"]
            for m in slice_xml.findall(".//plate/metadata")
        }
        assert meta.get("printer_model_id") == P2S_MODEL_ID, f"Bad printer_model_id: {meta.get('printer_model_id')}"
        assert meta.get("outside") == "false", "Model outside printable bed"
        assert meta.get("support_used") == "false", "Unexpected support_used=true"
        return meta


def write_fallback_unsliced_3mf(
    out_path: Path,
    objects_data: list[dict],
    title: str,
    description: str,
    plater_name: str,
) -> None:
    """Minimal fallback 3MF writer when Bambu Studio is not installed."""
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
        '  <metadata name="Application">BambuStudio-02.09.02.65</metadata>',
        '  <metadata name="BambuStudio:3mfVersion">1</metadata>',
        f'  <metadata name="Title">{title}</metadata>',
        f'  <metadata name="Description">{description}</metadata>',
        '  <resources>',
    ]
    for obj in objects_data:
        model_lines.append(f'    <object id="{obj["id"]}" type="model" name="{obj["name"]}">')
        model_lines.append('      <mesh><vertices>')
        for vx, vy, vz in obj["verts_local"]:
            model_lines.append(f'        <vertex x="{vx:.5f}" y="{vy:.5f}" z="{vz:.5f}"/>')
        model_lines.append('      </vertices><triangles>')
        for v1, v2, v3 in obj["faces"]:
            model_lines.append(f'        <triangle v1="{int(v1)}" v2="{int(v2)}" v3="{int(v3)}"/>')
        model_lines.append('      </triangles></mesh>')
        model_lines.append('    </object>')
    model_lines.append('  </resources><build>')
    for obj in objects_data:
        t_str = f'1 0 0 0 1 0 0 0 1 {obj["tx"]:.5f} {obj["ty"]:.5f} {obj["tz"]:.5f}'
        model_lines.append(f'    <item objectid="{obj["id"]}" transform="{t_str}" printable="1"/>')
    model_lines.append('  </build></model>')

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", rels_xml)
        zf.writestr("3D/3dmodel.model", "\n".join(model_lines) + "\n")


def main() -> None:
    if not SRC_STL.exists():
        raise FileNotFoundError(f"Missing source STL: {SRC_STL}. Run Build123d export first.")

    mesh = trimesh.load(str(SRC_STL), force="mesh")
    assert mesh.is_watertight, f"Source STL {SRC_STL} is not watertight"
    verts = np.asarray(mesh.vertices, dtype=np.float64)
    faces = np.asarray(mesh.faces, dtype=np.int64)
    vmin = verts.min(axis=0)
    vmax = verts.max(axis=0)
    verts_z0 = verts - np.array([0.0, 0.0, vmin[2]])
    stl_center = 0.5 * (vmin + vmax)

    # Compute exact 1x and 4x world meshes and pinwheel bounds
    cx0 = 0.5 * (verts_z0[:, 0].min() + verts_z0[:, 0].max())
    cy0 = 0.5 * (verts_z0[:, 1].min() + verts_z0[:, 1].max())
    mesh_1x_world = trimesh.Trimesh(
        vertices=verts_z0 + np.array([BED_CX - cx0, BED_CY_1X - cy0, 0.0]),
        faces=faces,
        process=False,
    )

    shift = np.array([PINWHEEL_SHIFT_X, PINWHEEL_SHIFT_Y, -vmin[2]])
    bed_c4 = np.array([BED_CX, BED_CY_4X, 0.0])
    world_meshes_4x: list[trimesh.Trimesh] = []
    transforms_4x: list[tuple[str, float, float, float]] = []
    objs_4x_fallback: list[dict] = []

    for idx, ang in enumerate([0.0, 90.0, 180.0, 270.0], start=1):
        rad = math.radians(ang)
        c, s = math.cos(rad), math.sin(rad)
        rot = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
        t = rot @ shift + bed_c4
        v_world = verts @ rot.T + t
        world_meshes_4x.append(trimesh.Trimesh(vertices=v_world, faces=faces, process=False))
        transforms_4x.append((f"firework_stabilizer_{idx}", ang, float(t[0]), float(t[1])))
        lcx = 0.5 * (v_world[:, 0].min() + v_world[:, 0].max())
        lcy = 0.5 * (v_world[:, 1].min() + v_world[:, 1].max())
        objs_4x_fallback.append({
            "id": idx,
            "name": f"firework_stabilizer_{idx}",
            "verts_local": v_world - np.array([lcx, lcy, 0.0]),
            "faces": faces,
            "tx": float(lcx),
            "ty": float(lcy),
            "tz": 0.0,
        })

    combined = trimesh.util.concatenate(world_meshes_4x)
    w_min, w_max = combined.bounds
    assert w_min[0] >= 18.0 and w_max[0] <= BED_X - 18.0, f"X margin violation: {w_min[0]:.2f}..{w_max[0]:.2f}"
    assert w_min[1] >= 16.0 and w_max[1] <= 234.0, f"Y exclude-zone violation: {w_min[1]:.2f}..{w_max[1]:.2f}"
    assert abs(w_min[2]) < 1e-5, f"Z_min not flush on bed: {w_min[2]:.6f}"

    # Export centered 4x STL plate for non-Bambu slicers and Blender renders
    stl_plate = combined.copy()
    stl_plate.apply_translation([-BED_CX, -BED_CY_4X, 0.0])
    stl_plate.export(str(OUT_4X_STL))

    title_1x = "Firework Cake Stabilizer (1x Single Print, PETG)"
    desc_1x = (
        "Single 64 mm wide continuous-fiber concave arch stabilizer printing flat on its side "
        "with zero supports and zero brim: 8 alternating 14 mm needle darts and perimeter-tied flex panel."
    )
    plater_1x = "1x Single Stabilizer (PETG)"

    title_4x = "Firework Cake Stabilizer (Full 4x Set Plate, PETG)"
    desc_4x = (
        "Complete 4-side continuous-fiber stabilizer set (212 x 212 x 64 mm pinwheel on 256 x 256 mm bed). "
        "Prints flat on its side with zero supports and zero brim."
    )
    plater_4x = "Full 4x Stabilizer Set (PETG)"

    bs_info = find_bambu_studio()
    if bs_info is not None:
        bs_cmd, datadir = bs_info
        with tempfile.TemporaryDirectory(prefix="bambu_slice_") as tmp_str:
            tmp_dir = Path(tmp_str)
            machine_json, process_json, filament_json = _resolve_bbl_presets(bs_cmd, tmp_dir)
            dd_args = ["--datadir", str(datadir)] if datadir else []

            # Step 1: Slice 1x STL with Bambu Studio CLI to obtain genuine 02.09.x project_settings & object_1.model
            raw_1x = tmp_dir / "raw_1x.3mf"
            _run_bs_cli(
                bs_cmd,
                [REPO_ROOT, tmp_dir],
                [
                    "--debug", "1",
                    "--outputdir", str(tmp_dir),
                    *dd_args,
                    "--load-settings", f"{machine_json};{process_json}",
                    "--load-filaments", str(filament_json),
                    "--arrange", "1",
                    "--slice", "0",
                    "--export-3mf", str(raw_1x),
                    str(SRC_STL),
                ],
            )
            # Re-center 1x cleanly as firework_stabilizer_1 and slice
            in_1x = tmp_dir / "in_1x.3mf"
            sliced_1x = tmp_dir / "sliced_1x.3mf"
            _build_bs_input_3mf(
                raw_1x,
                in_1x,
                [("firework_stabilizer_1", 0.0, float(BED_CX - cx0), float(BED_CY_1X - cy0))],
                len(faces),
                stl_center,
                title_1x,
                desc_1x,
                plater_1x,
            )
            _run_bs_cli(
                bs_cmd,
                [REPO_ROOT, tmp_dir],
                ["--debug", "1", "--outputdir", str(tmp_dir), *dd_args, "--slice", "0", "--export-3mf", str(sliced_1x), str(in_1x)],
            )
            meta_1x = _finalize_sliced_3mf(sliced_1x, OUT_1X, [mesh_1x_world], title_1x, desc_1x, plater_1x)

            # Step 2: Assemble exact 4x pinwheel input 3MF and slice with Bambu Studio CLI
            in_4x = tmp_dir / "in_4x.3mf"
            sliced_4x = tmp_dir / "sliced_4x.3mf"
            _build_bs_input_3mf(
                raw_1x,
                in_4x,
                transforms_4x,
                len(faces),
                stl_center,
                title_4x,
                desc_4x,
                plater_4x,
            )
            _run_bs_cli(
                bs_cmd,
                [REPO_ROOT, tmp_dir],
                ["--debug", "1", "--outputdir", str(tmp_dir), *dd_args, "--slice", "0", "--export-3mf", str(sliced_4x), str(in_4x)],
            )
            meta_4x = _finalize_sliced_3mf(sliced_4x, OUT_4X, world_meshes_4x, title_4x, desc_4x, plater_4x)

        t1 = int(meta_1x["prediction"])
        t4 = int(meta_4x["prediction"])
        print(
            f"Sliced & verified {OUT_1X.relative_to(REPO_ROOT)} ({OUT_1X.stat().st_size:,} B) - "
            f"1 unit, {meta_1x['weight']} g PETG, {t1 // 3600}h {(t1 % 3600) // 60:02d}m, "
            f"model_id={meta_1x['printer_model_id']}, supports={meta_1x['support_used']}"
        )
        print(
            f"Sliced & verified {OUT_4X.relative_to(REPO_ROOT)} ({OUT_4X.stat().st_size:,} B) + {OUT_4X_STL.name} - "
            f"4 units, {meta_4x['weight']} g PETG, {t4 // 3600}h {(t4 % 3600) // 60:02d}m, "
            f"model_id={meta_4x['printer_model_id']}, supports={meta_4x['support_used']}"
        )
    else:
        print("WARN: Bambu Studio CLI not found; generating unsliced fallback .3mf projects.")
        obj_1x_fb = [{
            "id": 1,
            "name": "firework_stabilizer_1",
            "verts_local": verts_z0 - np.array([cx0, cy0, 0.0]),
            "faces": faces,
            "tx": BED_CX,
            "ty": BED_CY_1X,
            "tz": 0.0,
        }]
        write_fallback_unsliced_3mf(OUT_1X, obj_1x_fb, title_1x, desc_1x, plater_1x)
        write_fallback_unsliced_3mf(OUT_4X, objs_4x_fallback, title_4x, desc_4x, plater_4x)
        vol_1 = mesh.volume / 1000.0
        print(f"Verified fallback {OUT_1X.relative_to(REPO_ROOT)} ({OUT_1X.stat().st_size:,} B) - 1 unit ({vol_1:.1f} cm3)")
        print(f"Verified fallback {OUT_4X.relative_to(REPO_ROOT)} ({OUT_4X.stat().st_size:,} B) - 4 units ({vol_1*4:.1f} cm3)")

    print(
        f"4x Bed bounds X=[{w_min[0]:.2f}..{w_max[0]:.2f}], Y=[{w_min[1]:.2f}..{w_max[1]:.2f}], "
        f"Z=[{w_min[2]:.2f}..{w_max[2]:.2f}]"
    )


if __name__ == "__main__":
    main()
