# Bio-Organic Monolith Firework Cake Stabilizer

Universal, single-piece, **support-free continuous-fiber 3D-printable anti-tip lawn stabilizers** for square and rectangular consumer firework cakes (from compact `95 x 95 mm` 16-shot cakes like Triplex Orkan up to large rectangular 30+ shot batteries) on cold, compacted winter grass.

Designed as **parametric CAD-as-code** (`Build123d` + native `FreeCAD` + `OpenSCAD`) with **zero binary bloat in Git**: every `.stl`, `.step`, Bambu Studio `.3mf`, `.FCStd`, `.blend`, and full-res render regenerates deterministically from a single command, or downloads directly from [**GitHub Releases**](https://github.com/John15321/FireWorksStabilization/releases/latest).

![Bio-Organic Monolith Firework Cake Stabilizers holding compact 95x95 mm, medium 135x135 mm, and large 180x145 mm firework cakes on winter grass](docs/images/01_lawn_multisize.jpg)

---

## Why the Side-Printed Continuous-Fiber Monolith (v2)?

Printing flat **on its side (`Z = 0..64 mm`)** aligns **100% of continuous unbroken PETG filament loops** directly along the real tipping, arch, tongue-root, and spike-root load paths, eliminating interlayer snap risk in freezing winter weather while requiring **zero supports and zero brim**:

| Workbench Detail (Split Bio-Feather Tongues, 8 Needle Darts & Side-Print Layout) | Bambu Lab P2S Plate (Full 4x Pinwheel = 212 x 212 x 64 mm, 0 Supports) |
| :---: | :---: |
| ![Two Bio-Organic Monolith stabilizers on a concrete workbench showing the perimeter-tied bio-flex panel, 8 alternating 14 mm needle darts, and flat side-print orientation](docs/images/02_workbench_detail.jpg) | ![All 4 Bio-Organic Monolith units nested flat on their sides in a 212 x 212 x 64 mm pinwheel on a 256 x 256 mm Textured PEI plate](docs/images/03_4x_plate_render.jpg) |

### Physical Print Proof (Bambu Lab P2S, PETG, 0 Supports, 0 Brim)

| Fresh Off the Bambu Lab P2S Textured PEI Plate | 4-Side Fit Check & Needle Dart / Flex Panel Detail |
| :---: | :---: |
| ![Real physical PETG print of all 4 Bio-Organic Monolith stabilizers fresh off a Bambu Lab P2S Textured PEI build plate with zero supports and zero brim](docs/images/04_print_plate_photo.jpg) | ![Real physical PETG stabilizers supporting a square box with one unit tilted to show the 8 alternating 14 mm needle darts and perimeter-tied bio-flex panel](docs/images/06_spikes_detail_photo.jpg) |

### Key Features
- **Continuous-Fiber Monolithic Strength (Zero Joints, Zero Wobble):** Single-piece `64 mm` wide, `96 mm` tall hollow concave bio-arch exoskeleton (`100 mm` outward foot expanding a `95 x 95 mm` cake to a **`295 x 295 mm`** ground stance). Because it prints flat on its side (`Z = 0..64 mm`), continuous XY extrusion loops run uninterrupted from the needle spikes through the foot, concave arch, backrest, and under-cake tongues.
- **Closed-Box Trabecular Rigidity with Zero Supports:** Sculpted 3-cell organic bone-trabeculae walls close **both** sides (`4.0 mm` bed-side wall flat on PEI + `4.0 mm` top wall supported internally by a `45°` vaulted Gothic ceiling -> zero flat bridges, `1.23%` overhangs > `45°`, `0` knife edges).
- **Perimeter-Tied `45°` Mitered Bio-Flex Under-Cake Panel:** `3.0 mm` thick panel with five `42.5°` self-supporting diagonal flex windows framed inside a continuous **`4.5 mm` outer mitered tie-rim**, `4.5 mm` solid root band, and an unbroken `64 mm` x `2.6 mm` in-plane root gusset. Retains compliance and vibration damping on uneven turf while sharing load across all ribs so individual tongues cannot snap off. Verified **`4.24 mm` adjacent** and **`22.00 mm` opposite** clearance on a `95 x 95 mm` Triplex Orkan cake.
- **8 Alternating `14 mm` Needle Darts (32 Total per Set):** Staggered `3-2-3` grid of ultra-slender darts (`5.4 mm` root -> `0.85 x 1.00 mm` sharp tip) buttressed by `48°` self-supporting `-Z` root ribs. Prints 100% support-free with continuous XY fibers from foot to tip.
- **Self-Supporting Bio-Leaf Cutouts & Peg Access:** Vertical vesica-piscis cutouts aligned with `+Z_print` lighten the backrest, foot deck, and concave arch (`93.1 cm³`, `70.9 g` PETG / `2h 28m` per unit, `281.2 g` / `9h 48m` for a full 4-side set in Bambu Studio) and double as tent-peg/nail holes on frozen ground.
- **Single-Plate Full 4-Side Print (0 Supports, 0 Brim):** All **4 units** nest in a `212 x 212 x 64 mm` pinwheel (`7.68 mm` part gap, `22 mm` bed margin all around on a `256 x 256 mm` Bambu Lab P2S Textured PEI plate).

---

## Quick Start: Download or Rebuild Artifacts

Heavy binary outputs (`.stl`, `.step`, `.3mf`, `.FCStd`, `.blend`, uncompressed `.png`) are `.gitignore`d to keep Git history lean.

### Option A: Download Pre-Built Files
Grab ready-to-slice Bambu Lab P2S `.3mf` plates (`1x` test unit and full `4x` pinwheel), native parametric FreeCAD `.FCStd`, STLs, and STEPs from the [**Latest GitHub Release**](https://github.com/John15321/FireWorksStabilization/releases/latest).

### Option B: Rebuild Everything Programmatically from Source
```bash
# 1. One-time Python CAD environment setup (Python 3.11 / 3.12 recommended)
make setup
# (equivalent: python3 -m venv .venv && .venv/bin/pip install -r requirements-cad.txt)

# 2. Rebuild flagship Monolith STEP, STL, Bambu .3mf, and FreeCAD .FCStd files
make all
# (equivalent: python3 scripts/build_all.py)
```

#### Selective Targets
```bash
make monolith  # Only Build123d STEP, STL, and Bambu P2S .3mf plates
make freecad   # Native parametric FreeCAD (.FCStd) project (requires FreeCAD)
make openscad  # Compile & verify OpenSCAD customizer (.scad -> watertight STL)
make renders   # Regenerate Blender 4.x Cycles .blend scenes & 1600x1200 PNG renders
make bundle    # Build all artifacts + dist/ release ZIP & MakerWorld upload kit
make clean     # Remove all generated artifacts
```

> `scripts/build_all.py` automatically detects `.venv`, `$CAD_PYTHON`, native or Flatpak `freecadcmd`, `openscad`, and `blender`.

---

## Parametric Customization

Three native parametric CAD workflows are included:

1. **Native FreeCAD (`cad/firework_stabilizer.FCStd`):**
   Rebuild via `make freecad` (or download from Releases). Edit any green cell in the **`Params`** spreadsheet (`Width`, `UprightHeight`, `FootLength`, `SpikeDepth`, `TongueMiterLim`, `PreviewCakeW`, etc.); `BioMonolith` (`PartDesign::Body`) and the live 4-side `Orkan4Side_Preview` (`App::Link`) recompute automatically.
2. **OpenSCAD / MakerWorld Customizer ([`cad/firework_stabilizer.scad`](cad/firework_stabilizer.scad)):**
   Tracked in Git as plain text. Supports `side_single`, `p2s_plate_4x`, `upright_single`, and `assembled_4x_cake` modes plus an `enable_spikes = false` toggle for flat pavement.
3. **Build123d Python Source ([`src/monolith/bio_monolith.py`](src/monolith/bio_monolith.py)):**
   Edit top-level constants and run `make monolith` to re-export STEP, STL, and collision-verified Bambu Lab P2S `.3mf` plates.

---

## Recommended Print Settings (Embedded in `.3mf`)

| Setting | Recommended Value | Why |
| --- | --- | --- |
| **Printer / Plate** | Bambu Lab P2S (`256 x 256 mm`, Textured PEI) | `212 x 212 x 64 mm` 4x pinwheel (`22 mm` bed margin) |
| **Orientation** | **Flat on side (`Z = 0..64 mm`)** | Continuous XY extrusion loops across arch, tongues, and spikes |
| **Material** | **PETG** (PLA also works) | Better impact toughness in freezing winter air |
| **Layer Height** | `0.24 mm` | Fast print with strong layer bonding |
| **Wall Generator** | **`Arachne`** | Keeps `0.85 x 1.00 mm` needle dart tips sharp |
| **Wall Loops** | `3` | Solid `3.0-4.0 mm` shells and trabecular walls |
| **Top / Bottom Shells** | `4` / `4` | Solid bed-side and top trabecular side walls |
| **Sparse Infill** | `15% Gyroid` | Smooth PETG extrusion with zero grid crossings |
| **Supports / Brim** | **None / No Brim** | `1.28%` overhangs > `45°`; >`1,800 mm²` flat PEI contact per unit |
| **Avoid Crossing Walls** | **Enabled** | Minimizes PETG stringing across needle darts and slots |

---

## Repository Layout

```text
├── scripts/
│   └── build_all.py                 # Programmable artifact restorer CLI (STEP/STL/3MF/FCStd/Blender)
├── Makefile                         # Convenience targets (setup, all, monolith, freecad, renders, bundle, clean)
├── requirements-cad.txt             # Python dependencies for Build123d / Trimesh / Shapely
├── src/
│   ├── monolith/                    # Bio-Organic Monolith Build123d, FreeCAD & 3MF generators
│   └── renders/                     # Reproducible Blender 4.x Cycles showcase scene scripts
├── cad/
│   └── firework_stabilizer.scad     # OpenSCAD / MakerWorld Customizer
├── docs/
│   ├── images/                      # Web-optimized JPEG previews for this README
│   └── MAKERWORLD_POST.md           # MakerWorld upload kit, policy checklist & listing copy
└── LICENSE                          # CC BY-SA 4.0
```

*(Generated outputs in `print/`, `cad/*.step`, `cad/*.FCStd`, `renders/*.png`, `renders/blender/`, and `dist/` are recreated automatically by `make all` / `make renders`.)*

---

## Safety Disclaimer

This project is a **passive anti-tip ground stabilizer only**, intended solely to improve physical stability of legal, commercially manufactured consumer firework cakes. It never alters, contains, or fires pyrotechnic components. Always follow local laws, set up on level ground well away from people, buildings, and vehicles, never lean over a firework, keep fuses unobstructed, and follow the firework manufacturer's instructions at all times. Use at your own risk.

## License

Licensed under [CC BY-SA 4.0](LICENSE): free to print, modify, and remix with attribution.
