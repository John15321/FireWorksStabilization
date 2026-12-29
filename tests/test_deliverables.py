#!/usr/bin/env python3
"""
Regression and deliverable contract tests for FireWorksStabilization.

Verifies the real failure modes caught during physical printing and MakerWorld upload:
  1. Continuous-fiber side-print orientation (Z = 0..64 mm) and perimeter-tied under-cake rim.
  2. Bambu Lab P2S 4x plate bounds clear of the Y >= 235 mm wrapping exclusion zone.
  3. MakerWorld-ready sliced .3mf contract (G-code + MD5, printer_model_id, object count,
     zero dangling _rels/.rels thumbnail targets, PETG overrides).
  4. OpenSCAD MakerWorld Customizer dropdown syntax (no unquoted commas inside labels).
  5. Docs, image EXIF, naming hygiene, and zero stray CLI outputs in repo root.
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
PRINT_DIR = REPO_ROOT / "print"
CAD_DIR = REPO_ROOT / "cad"
DOCS_DIR = REPO_ROOT / "docs"

BANNED_FILTER_WORDS = ("mortar", "launcher", "cannon", "explosive", "bomb", "weapon")
STALE_NAME_TOKENS = ("bio_monolith", "p2s_petg", "twin_")


def validate_3mf_bytes(data: bytes, expected_objects: int) -> list[str]:
    """Validate MakerWorld / Bambu Studio sliced .3mf contract; returns list of errors."""
    errors: list[str] = []
    with zipfile.ZipFile(io.BytesIO(data), "r") as z:
        names = set(z.namelist())
        required = {
            "[Content_Types].xml",
            "_rels/.rels",
            "3D/3dmodel.model",
            "Metadata/plate_1.gcode",
            "Metadata/plate_1.gcode.md5",
            "Metadata/plate_1.json",
            "Metadata/slice_info.config",
            "Metadata/model_settings.config",
            "Metadata/project_settings.config",
        }
        missing = sorted(required - names)
        if missing:
            errors.append(f"Missing required sliced 3MF members: {missing}")
            return errors

        rels_root = ET.fromstring(z.read("_rels/.rels"))
        for rel in rels_root:
            target = rel.attrib["Target"].lstrip("/")
            if target not in names:
                errors.append(f"Dangling _rels/.rels target: {target}")
            elif target.endswith(".png"):
                try:
                    with Image.open(io.BytesIO(z.read(target))) as im:
                        im.verify()
                except Exception as exc:
                    errors.append(f"Corrupt PNG {target}: {exc}")

        md5_expected = z.read("Metadata/plate_1.gcode.md5").decode("utf-8").strip().lower()
        md5_actual = hashlib.md5(z.read("Metadata/plate_1.gcode")).hexdigest().lower()
        if md5_actual != md5_expected:
            errors.append(f"plate_1.gcode MD5 mismatch ({md5_actual} != {md5_expected})")

        slice_xml = ET.fromstring(z.read("Metadata/slice_info.config"))
        meta = {m.attrib["key"]: m.attrib["value"] for m in slice_xml.findall(".//plate/metadata")}
        if not meta.get("printer_model_id"):
            errors.append("Empty printer_model_id in Metadata/slice_info.config")
        if meta.get("outside") != "false":
            errors.append(f"Expected outside=false, got {meta.get('outside')!r}")
        if meta.get("support_used") != "false":
            errors.append(f"Expected support_used=false, got {meta.get('support_used')!r}")

        objs = slice_xml.findall(".//plate/object")
        if len(objs) != expected_objects:
            errors.append(f"Expected {expected_objects} sliced <object> entries, got {len(objs)}")

        filaments = slice_xml.findall(".//plate/filament")
        if not filaments or filaments[0].attrib.get("type") != "PETG":
            errors.append(f"Expected PETG filament in slice_info.config, got {filaments}")

        ps = json.loads(z.read("Metadata/project_settings.config"))
        if ps.get("filament_type") != ["PETG"]:
            errors.append(f"Expected project_settings filament_type=['PETG'], got {ps.get('filament_type')!r}")
        diff_sys = ps.get("different_settings_to_system") or [""]
        if not diff_sys[0]:
            errors.append("different_settings_to_system[0] is empty (GUI would reset wall/infill overrides)")

        plate_json = json.loads(z.read("Metadata/plate_1.json"))
        bx0, by0, bx1, by1 = plate_json["bbox_all"]
        if bx0 < 15.0 or bx1 > 241.0 or by0 < 15.0 or by1 > 234.5:
            errors.append(f"Plate bbox_all {[bx0, by0, bx1, by1]} intrudes into bed margin or Y>=235 exclude zone")

    return errors


def validate_scad_customizer_syntax(scad_text: str) -> list[str]:
    """Catch unquoted commas inside OpenSCAD Customizer [val:label, ...] annotations."""
    errors: list[str] = []
    for lineno, line in enumerate(scad_text.splitlines(), start=1):
        m = re.search(r"//\s*\[([^\]]+)\]\s*$", line)
        if not m or ":" not in m.group(1):
            continue
        entries = [part.strip() for part in m.group(1).split(",")]
        for entry in entries:
            if ":" not in entry:
                errors.append(
                    f"Line {lineno}: comma splits Customizer dropdown label into invalid token {entry!r}"
                )
    return errors


def check_under_panel_perimeter_connected(mesh: trimesh.Trimesh) -> tuple[bool, int]:
    """
    Slice near the outer tip of the under-cake panel (X = -34.0 mm) to verify the outer
    mitered tie-rim forms 1 connected strip instead of 5 disconnected cantilever fingers.
    """
    section = mesh.section(plane_origin=[-34.0, 0.0, 32.0], plane_normal=[1.0, 0.0, 0.0])
    if section is None:
        return (False, 0)
    loops = list(section.discrete)
    return (len(loops) == 1, len(loops))


class DeliverableContractTests(unittest.TestCase):
    def test_single_stl_side_print_and_tied_under_panel(self) -> None:
        stl_path = PRINT_DIR / "firework_stabilizer_single.stl"
        self.assertTrue(stl_path.exists(), f"Missing {stl_path}; run `make all` first")
        mesh = trimesh.load(str(stl_path), force="mesh")
        self.assertTrue(mesh.is_watertight, "Single STL must be watertight")
        bmin, bmax = mesh.bounds
        self.assertAlmostEqual(float(bmin[2]), 0.0, places=3, msg="STL must sit flush on Z=0")
        # Side-print continuous-fiber orientation puts part width (64 mm) on Z, not height (96+ mm)
        self.assertAlmostEqual(float(bmax[2] - bmin[2]), 64.0, delta=0.5, msg="Expected Z=64 mm side-print height")
        connected, loop_count = check_under_panel_perimeter_connected(mesh)
        self.assertTrue(
            connected,
            f"Under-cake outer tie-rim at X=-34 mm should be 1 connected loop, found {loop_count} separate pieces",
        )

    def test_3mf_profiles_satisfy_makerworld_contract(self) -> None:
        for fname, expected_objs in [
            ("firework_stabilizer_4x_plate.3mf", 4),
            ("firework_stabilizer_1x_single.3mf", 1),
        ]:
            path = PRINT_DIR / fname
            self.assertTrue(path.exists(), f"Missing {path}")
            errs = validate_3mf_bytes(path.read_bytes(), expected_objects=expected_objs)
            self.assertEqual(errs, [], f"{fname} failed MakerWorld contract: {errs}")

    def test_openscad_customizer_dropdowns_valid(self) -> None:
        scad_path = CAD_DIR / "firework_stabilizer.scad"
        self.assertTrue(scad_path.exists(), f"Missing {scad_path}")
        errs = validate_scad_customizer_syntax(scad_path.read_text(encoding="utf-8"))
        self.assertEqual(errs, [], f"OpenSCAD Customizer syntax errors: {errs}")

    def test_docs_links_limits_and_filter_hygiene(self) -> None:
        for doc in [REPO_ROOT / "README.md", DOCS_DIR / "MAKERWORLD_POST.md"]:
            text = doc.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, f"Em-dash found in {doc.name}")
            lower = text.lower()
            for word in BANNED_FILTER_WORDS:
                self.assertNotRegex(lower, rf"\b{re.escape(word)}\b", f"Banned filter word {word!r} in {doc.name}")

        # Verify every relative markdown link/image in README.md exists
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^)#]+)\)", readme):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = REPO_ROOT / target
            self.assertTrue(resolved.exists(), f"Broken README link: {target}")

        # Verify MakerWorld Model Name <= 50 chars and Tags <= 10 in MAKERWORLD_POST.md
        mw_text = (DOCS_DIR / "MAKERWORLD_POST.md").read_text(encoding="utf-8")
        name_m = re.search(r"### Model Name[^\n]*\n```text\n([^\n]+)\n```", mw_text)
        self.assertIsNotNone(name_m, "Missing Model Name block in MAKERWORLD_POST.md")
        assert name_m is not None
        self.assertLessEqual(len(name_m.group(1).strip()), 50, f"Model Name exceeds 50 chars: {name_m.group(1)!r}")

        tags_m = re.search(r"### Tags[^\n]*\n```text\n([^\n]+)\n```", mw_text)
        self.assertIsNotNone(tags_m, "Missing Tags block in MAKERWORLD_POST.md")
        assert tags_m is not None
        tags = [t.strip() for t in tags_m.group(1).split(",") if t.strip()]
        self.assertLessEqual(len(tags), 10, f"Too many MakerWorld tags ({len(tags)} > 10): {tags}")

    def test_images_exif_clean_and_no_stale_filenames_or_cli_junk(self) -> None:
        self.assertFalse((REPO_ROOT / "result.json").exists(), "Stray Bambu Studio CLI result.json in repo root")
        for img_path in (DOCS_DIR / "images").glob("*.jpg"):
            with Image.open(img_path) as im:
                exif = im.getexif()
                self.assertNotIn(34853, exif, f"GPS EXIF tag found in {img_path.name}")

        for folder in (PRINT_DIR, REPO_ROOT / "dist" / "makerworld-upload"):
            if not folder.exists():
                continue
            for p in folder.iterdir():
                low = p.name.lower()
                for tok in STALE_NAME_TOKENS:
                    self.assertNotIn(tok, low, f"Stale/device-specific token {tok!r} in {p}")


if __name__ == "__main__":
    unittest.main()
