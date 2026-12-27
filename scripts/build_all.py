#!/usr/bin/env python3
"""
Programmable artifact builder & restorer for FireWorksStabilization.

Regenerates all gitignored binary artifacts deterministically from source:
  - Build123d B-Rep STEP & watertight STL meshes (Bridged Twin-Rib, Single-Rib, Variants)
  - Ready-to-slice Bambu Lab P2S PETG .3mf project files
  - Native parametric FreeCAD .FCStd document (with Params spreadsheet + live App::Link assembly)
  - Optional OpenSCAD verification / STL export
  - Optional Blender 4.x Cycles photorealistic .blend scenes & 1600x1200 PNG renders
  - Optional release artifact ZIP bundle in dist/

Examples:
  python3 scripts/build_all.py                 # Rebuild all CAD, STL, STEP, 3MF & FreeCAD files
  python3 scripts/build_all.py --only twin     # Rebuild only the flagship Bridged Twin-Rib files
  python3 scripts/build_all.py --only freecad  # Rebuild only the parametric FreeCAD .FCStd
  python3 scripts/build_all.py --all           # Rebuild everything including Blender renders
  python3 scripts/build_all.py --bundle        # Build CAD/FreeCAD + create dist/ release ZIP
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import textwrap
import time
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


# Declarative Build123d export manifest: (group, script_relpath, symbol, step_out, stl_out)
CAD_TARGETS: list[tuple[str, str, str, str | None, str | None]] = [
    # Flagship Bridged Twin-Rib Edition
    ("twin", "src/twin/twin_rib.py", "part", "cad/twin/twin_rib.step", "print/twin/twin_rib.stl"),
    ("twin", "src/twin/twin_crossbar.py", "part", "cad/twin/twin_crossbar.step", "print/twin/twin_crossbar.stl"),
    ("twin", "src/twin/twin_setup_preview.py", "result", "cad/assemblies/twin_setup_preview.step", None),
    # Lightweight Single-Rib Edition
    ("single", "src/firework_stabilizer_lawn.py", "part", "cad/firework_stabilizer_lawn.step", "print/firework_stabilizer_lawn.stl"),
    ("single", "src/plate_4x_lawn_p2s.py", "result", "cad/plate_4x_lawn_p2s.step", "print/plate_4x_lawn_p2s.stl"),
    ("single", "src/plate_2x_lawn.py", "result", "cad/plate_2x_lawn.step", "print/plate_2x_lawn.stl"),
    ("single", "src/firework_setup_preview.py", "result", "cad/assemblies/firework_setup_preview.step", None),
    ("single", "src/showcase_multisize.py", "result", "cad/assemblies/showcase_multisize.step", None),
    # Alternative Variants
    ("variants", "src/variants/firework_stabilizer_flat_peg.py", "part", "cad/variants/firework_stabilizer_flat_peg.step", "print/variants/firework_stabilizer_flat_peg.stl"),
    ("variants", "src/variants/plate_4x_flat_peg.py", "result", "cad/variants/plate_4x_flat_peg.step", "print/variants/plate_4x_flat_peg.stl"),
    ("variants", "src/variants/firework_stabilizer_spike.py", "part", "cad/variants/firework_stabilizer_spike.step", "print/variants/firework_stabilizer_spike.stl"),
    ("variants", "src/variants/plate_4x_spike.py", "result", "cad/variants/plate_4x_spike.step", "print/variants/plate_4x_spike.stl"),
]

THREEMF_SCRIPTS: list[tuple[str, str]] = [
    ("twin", "src/twin/export_twin_bambu_3mf.py"),
    ("single", "src/export_bambu_3mf.py"),
]

BLENDER_SCRIPTS: list[str] = [
    "src/renders/render_01_lawn.py",
    "src/renders/render_02_workbench.py",
    "src/renders/render_03_p2s_plate.py",
]


def _has_cad_modules(python_bin: str) -> bool:
    try:
        res = subprocess.run(
            [python_bin, "-c", "import build123d, trimesh, shapely"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=20,
        )
        return res.returncode == 0
    except Exception:
        return False


def find_cad_python() -> str:
    """Locate a Python interpreter with build123d, trimesh, and shapely installed."""
    candidates: list[str] = []
    if os.environ.get("CAD_PYTHON"):
        candidates.append(os.environ["CAD_PYTHON"])
    candidates.extend([
        str(REPO_ROOT / ".venv" / "bin" / "python"),
        str(REPO_ROOT / ".venv" / "Scripts" / "python.exe"),
        sys.executable,
        str(Path.home() / ".gemini" / "antigravity" / "plugin_data" / "cad" / "venv" / "bin" / "python"),
    ])
    seen: set[str] = set()
    for cand in candidates:
        if not cand or cand in seen:
            continue
        seen.add(cand)
        if Path(cand).exists() and _has_cad_modules(cand):
            return cand
    raise SystemExit(
        "ERROR: Could not find a Python environment with build123d, trimesh, and shapely.\n"
        "Set up a local venv and retry:\n"
        "  python3 -m venv .venv && .venv/bin/pip install -r requirements-cad.txt\n"
        "Or pass CAD_PYTHON=/path/to/python python3 scripts/build_all.py"
    )


def find_freecadcmd() -> list[str] | None:
    """Locate freecadcmd (native binary or Flatpak)."""
    if os.environ.get("FREECADCMD"):
        return [os.environ["FREECADCMD"]]
    for name in ("freecadcmd", "FreeCADCmd"):
        path = shutil.which(name)
        if path:
            return [path]
    if shutil.which("flatpak"):
        probe = subprocess.run(
            ["flatpak", "info", "org.freecad.FreeCAD"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if probe.returncode == 0:
            return ["flatpak", "run", "--command=freecadcmd", "org.freecad.FreeCAD"]
    return None


def build_cad_groups(cad_python: str, groups: set[str]) -> None:
    selected = [t for t in CAD_TARGETS if t[0] in groups]
    if not selected:
        return

    print(f"\n=== [1/4] Building Build123d STEP/STL targets ({', '.join(sorted(groups))}) ===")
    # Execute all selected Build123d scripts inside one Python process for speed
    worker_code = textwrap.dedent(
        """
        import json, runpy, sys
        from pathlib import Path
        from build123d import export_step, export_stl

        repo = Path(sys.argv[1])
        targets = json.loads(sys.argv[2])

        for group, script_rel, sym, step_rel, stl_rel in targets:
            script_path = repo / script_rel
            print(f"  -> [{group}] {script_rel}", flush=True)
            ns = runpy.run_path(str(script_path), run_name="__main__")
            shape = ns.get(sym)
            if shape is None:
                raise RuntimeError(f"{script_rel} did not define `{sym}`")
            if step_rel:
                out_step = repo / step_rel
                out_step.parent.mkdir(parents=True, exist_ok=True)
                export_step(shape, str(out_step))
                print(f"       STEP: {step_rel} ({out_step.stat().st_size:,} B)", flush=True)
            if stl_rel:
                out_stl = repo / stl_rel
                out_stl.parent.mkdir(parents=True, exist_ok=True)
                export_stl(shape, str(out_stl), tolerance=0.01, angular_tolerance=0.1)
                print(f"       STL:  {stl_rel} ({out_stl.stat().st_size:,} B)", flush=True)
        """
    )
    import json

    subprocess.run(
        [cad_python, "-c", worker_code, str(REPO_ROOT), json.dumps(selected)],
        cwd=str(REPO_ROOT),
        check=True,
    )

    # Export Bambu Studio .3mf plates
    mf_selected = [s for g, s in THREEMF_SCRIPTS if g in groups]
    if mf_selected:
        print("\n=== [2/4] Generating Bambu Lab P2S PETG .3mf plates ===")
        for script_rel in mf_selected:
            print(f"  -> {script_rel}", flush=True)
            subprocess.run([cad_python, str(REPO_ROOT / script_rel)], cwd=str(REPO_ROOT), check=True)


def build_freecad() -> None:
    print("\n=== [3/4] Building Native Parametric FreeCAD (.FCStd) ===")
    cmd = find_freecadcmd()
    if not cmd:
        print("  SKIP: freecadcmd not found in PATH or Flatpak (install FreeCAD to rebuild .FCStd).")
        return
    script = REPO_ROOT / "src" / "twin" / "build_freecad_parametric.py"
    subprocess.run(cmd + [str(script)], cwd=str(REPO_ROOT), check=True)
    # Remove any .FCBak files FreeCAD may leave beside the .FCStd
    for bak in (REPO_ROOT / "cad" / "twin").glob("*.FCBak"):
        bak.unlink(missing_ok=True)


def verify_openscad() -> None:
    print("\n=== [Optional] Verifying OpenSCAD Parametric Customizer ===")
    openscad = shutil.which("openscad")
    if not openscad:
        print("  SKIP: openscad not found in PATH.")
        return
    scad = REPO_ROOT / "cad" / "twin" / "firework_stabilizer_twin_makerworld.scad"
    out_stl = REPO_ROOT / "print" / "twin" / "twin_openscad_plate.stl"
    out_stl.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([openscad, "-o", str(out_stl), str(scad)], cwd=str(REPO_ROOT), check=True)
    print(f"  -> Verified OpenSCAD output: {out_stl.relative_to(REPO_ROOT)} ({out_stl.stat().st_size:,} B)")


def build_blender_renders(update_readme_jpgs: bool = False) -> None:
    print("\n=== [4/4] Rendering Photorealistic Blender Cycles Showcase ===")
    blender = os.environ.get("BLENDER") or shutil.which("blender")
    if not blender:
        print("  SKIP: blender not found in PATH (install Blender 4.x to regenerate .blend/.png renders).")
        return
    for script_rel in BLENDER_SCRIPTS:
        script = REPO_ROOT / script_rel
        print(f"  -> blender --background --python {script_rel}", flush=True)
        subprocess.run([blender, "--background", "--python", str(script)], cwd=str(REPO_ROOT), check=True)

    if update_readme_jpgs:
        cad_py = find_cad_python()
        jpg_code = textwrap.dedent(
            """
            from pathlib import Path
            from PIL import Image
            repo = Path(".")
            pairs = [
                ("renders/makerworld_01_twin_multisize_lawn.png", "docs/images/01_twin_multisize_lawn.jpg"),
                ("renders/makerworld_02_twin_workbench_detail.png", "docs/images/02_twin_workbench_detail.jpg"),
                ("renders/makerworld_03_twin_p2s_plate.png", "docs/images/03_twin_p2s_plate.jpg"),
            ]
            (repo / "docs" / "images").mkdir(parents=True, exist_ok=True)
            for src, dst in pairs:
                im = Image.open(repo / src).convert("RGB")
                im.save(repo / dst, "JPEG", quality=88, optimize=True, progressive=True)
                print(f"  -> Updated {dst} ({(repo / dst).stat().st_size / 1024:.1f} KB)")
            """
        )
        subprocess.run([cad_py, "-c", jpg_code], cwd=str(REPO_ROOT), check=True)


def create_release_bundle() -> Path:
    print("\n=== Packaging Release Artifacts Bundle ===")
    dist_dir = REPO_ROOT / "dist"
    dist_dir.mkdir(parents=True, exist_ok=True)
    bundle_path = dist_dir / "FireWorksStabilization-artifacts.zip"

    include_globs = [
        "print/twin/*.3mf",
        "print/twin/*.stl",
        "print/*.3mf",
        "print/*.stl",
        "print/variants/*.stl",
        "cad/twin/*.FCStd",
        "cad/twin/*.scad",
        "cad/twin/*.step",
        "cad/assemblies/*.step",
        "cad/*.step",
        "cad/variants/*.step",
    ]
    files: list[Path] = []
    for pattern in include_globs:
        for p in sorted(REPO_ROOT.glob(pattern)):
            if p.is_file() and p not in files:
                files.append(p)

    with zipfile.ZipFile(bundle_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for f in files:
            zf.write(f, f.relative_to(REPO_ROOT))
    print(f"  -> Created {bundle_path.relative_to(REPO_ROOT)} ({bundle_path.stat().st_size / 1024:.1f} KB, {len(files)} files)")
    return bundle_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Rebuild all FireWorksStabilization CAD, print, FreeCAD, and Blender artifacts.")
    parser.add_argument(
        "--only",
        nargs="+",
        choices=["twin", "single", "variants", "freecad", "openscad", "renders"],
        help="Build only the specified component(s).",
    )
    parser.add_argument("--all", action="store_true", help="Build everything including slow Blender Cycles renders.")
    parser.add_argument("--update-readme-images", action="store_true", help="Re-encode docs/images/*.jpg after Blender renders.")
    parser.add_argument("--bundle", action="store_true", help="Create dist/FireWorksStabilization-artifacts.zip.")
    args = parser.parse_args()

    t0 = time.time()
    if args.only:
        steps = set(args.only)
    elif args.all:
        steps = {"twin", "single", "variants", "freecad", "renders"}
    else:
        steps = {"twin", "single", "variants", "freecad"}

    cad_groups = steps & {"twin", "single", "variants"}
    if cad_groups:
        cad_py = find_cad_python()
        print(f"Using CAD Python: {cad_py}")
        build_cad_groups(cad_py, cad_groups)

    if "freecad" in steps:
        build_freecad()

    if "openscad" in steps:
        verify_openscad()

    if "renders" in steps:
        build_blender_renders(update_readme_jpgs=args.update_readme_images)

    if args.bundle:
        create_release_bundle()

    print(f"\nDone in {time.time() - t0:.1f}s.")


if __name__ == "__main__":
    main()
