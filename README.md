# Universal Bridged Twin-Rib Firework Cake Stabilizer

Universal, support-free, low-filament **3D-printable anti-tip lawn stabilizers** for square and rectangular consumer firework cakes (16-shot, 25-shot, 30+ shot) on cold, hard winter grass.

Designed as **parametric CAD-as-code** (`Build123d` + native `FreeCAD` + `OpenSCAD`) with **zero binary bloat in Git**: every `.stl`, `.step`, Bambu Studio `.3mf`, `.FCStd`, `.blend`, and full-res render is regenerable with a single command — or ready to download directly from [**GitHub Releases**](https://github.com/John15321/FireWorksStabilization/releases/latest).

![Universal Bridged Twin-Rib Firework Cake Stabilizers holding small 10x10 cm, medium 13.5x13.5 cm, and large 18x14.5 cm firework cakes on winter grass](docs/images/01_twin_multisize_lawn.jpg)

---

## Why This Design?

Small consumer firework cakes have a narrow base and can wobble or tip over on uneven, compacted December grass. Instead of printing a bulky custom box that fits only one firework size, this system uses **4 identical bridged twin-rib outrigger stands** — one placed against each side of the cake — so the **exact same print fits any cake from `10 × 10 cm` up to large rectangular multi-shot batteries**.

| Workbench Detail (Assembled & Dovetail Bridges) | Bambu Lab P2S Plate (2 Complete Units = 212 × 212 × 10 mm) |
| :---: | :---: |
| ![Assembled Bridged Twin-Rib standing on its 6 short 8 mm sharp cleats beside a print-flat rib and two self-tightening dovetail bridges](docs/images/02_twin_workbench_detail.jpg) | ![4 ribs and 4 dovetail bridges nested on a 256 x 256 mm Bambu Lab P2S Textured PEI plate](docs/images/03_twin_p2s_plate.jpg) |

### Key Features
- **Bridged Twin-Rib Anti-Wobble Frame:** Two parallel `10 mm` triangulated L-ribs spaced `36 mm` apart (`56 mm` outer stance) locked together by **two identical self-tightening tapered dovetail bridges**. Eliminates sideways twisting on uneven grass.
- **Wide Ground-First Anti-Tip Base:** `125 mm` ground base (`105 mm` outward foot + `20 mm` under-cake tongues) expands a typical `13 × 13 cm` cake's footprint to **`34 × 34 cm`**. The cake's own weight pins the tongues down while clearing adjacent sides even on compact `10 × 10 cm` cakes (`2.83 mm` clearance).
- **6 Short, Razor-Pointy `8 mm` Turf Cleats per Side (24 Total):** Tapered in **both axes** (`4.0 mm` root → `0.7 × 0.9 mm` sharp needle tip) with `0%` overhangs. Short enough to sink completely into hard/compacted winter soil so the flat `125 × 56 mm` bridged foot seats flush rather than wobbling on stilts.
- **Zero Glue, Zero Screws, Zero Supports:** Self-tightening dovetail tenons (`10.20 mm` tip → `10.65 mm` shoulder) slide on smoothly by hand and lock tight against positive center stops.
- **Built-In Frozen-Ground Backups:**
  - The **lower bridge** acts as a boot step pad (press all 6 cleats in at once) with a centered **`Ø6.5 mm` hole** for a standard tent peg or carpenter's nail.
  - The **upper bridge** includes a centered **`Ø6.5 mm` hole** plus `3 mm` top retention lips for optional tie-down cord or tape.
- **Fast, Flat Print:** Every part prints **100% flat at `10 mm` Z-height**. One plate (`212 × 212 × 10 mm`, ~70 g PETG) holds **2 complete bridged units** — fits `256 × 256 mm` (Bambu Lab P2S / X1 / P1 / A1) with `22 mm` margin and even fits `220 × 220 mm` beds. Print twice (~140 g PETG total) for all 4 sides.

---

## Quick Start: Download or Rebuild Artifacts

This repository intentionally `.gitignore`s heavy binary outputs (`.stl`, `.step`, `.3mf`, `.FCStd`, `.blend`, uncompressed `.png`) to keep Git history fast and clean. You have **two easy ways** to get every file:

### Option A — Download Pre-Built Files (No Coding Required)
Grab the ready-to-slice Bambu Lab P2S `.3mf`, native parametric FreeCAD `.FCStd`, STLs, and STEPs directly from the [**Latest GitHub Release**](https://github.com/John15321/FireWorksStabilization/releases/latest).

### Option B — Rebuild Everything Programmatically from Source
One command regenerates **every** `.step`, `.stl`, Bambu Studio `.3mf`, and native parametric FreeCAD `.FCStd` deterministically:

```bash
# 1. One-time Python CAD environment setup (Python 3.11 / 3.12 recommended)
make setup
# (equivalent: python3 -m venv .venv && .venv/bin/pip install -r requirements-cad.txt)

# 2. Rebuild ALL CAD (STEP), Print (STL), Bambu Studio (.3mf), and FreeCAD (.FCStd) artifacts
make all
# (equivalent: python3 scripts/build_all.py)
```

#### Selective Targets
```bash
make twin       # Only the flagship Bridged Twin-Rib STEP, STL, and P2S .3mf
make freecad    # Only the native parametric FreeCAD (.FCStd) document (requires FreeCAD)
make single     # Lightweight single-rib edition STEP, STL, and P2S .3mf
make variants   # Flat-bottom (pavement) and 75 mm deep-stake (soft mud) STLs/STEPs
make openscad   # Compile & verify the OpenSCAD customizer (.scad -> STL)
make renders    # Regenerate Blender 4.x Cycles .blend scenes & 1600x1200 PNG renders
make bundle     # Build all CAD/print artifacts + dist/FireWorksStabilization-artifacts.zip
make clean      # Remove all generated artifacts
```

> **Note:** `scripts/build_all.py` automatically detects `.venv`, `$CAD_PYTHON`, native or Flatpak `freecadcmd`, `openscad`, and `blender`.

---

## Parametric Customization (Edit Dimensions Easily)

Three parametric CAD workflows are supported out of the box:

1. **Native FreeCAD (`cad/twin/firework_stabilizer_twin_parametric.FCStd`):**
   Rebuild via `make freecad` (or download from Releases). Open the **`Params`** spreadsheet inside FreeCAD and edit any parameter (`UprightHeight`, `FootLength`, `SpikeDepth`, `BridgeInnerSpan`, `DoveClearance`, `PegHoleDia`, etc.) — `TwinRib`, `TwinCrossbar`, and the live `AssembledUnit_Preview` (`App::Link`) recompute automatically.
2. **OpenSCAD / MakerWorld Customizer ([`cad/twin/firework_stabilizer_twin_makerworld.scad`](cad/twin/firework_stabilizer_twin_makerworld.scad)):**
   Tracked directly in Git (plain text). Open in OpenSCAD or upload to MakerWorld's Parametric Model Maker to tweak dimensions with sliders — including an `enable_spikes = false` toggle for flat concrete/pavement.
3. **Build123d Python Source ([`src/twin/twin_rib.py`](src/twin/twin_rib.py), [`src/twin/twin_crossbar.py`](src/twin/twin_crossbar.py)):**
   Edit top-level constants in Python and run `make twin` to re-export STEP, STL, and the collision-checked Bambu Lab P2S `.3mf`.

---

## Recommended Print Settings (Embedded in `.3mf`)

| Setting | Recommended Value | Why |
| --- | --- | --- |
| **Printer / Plate** | Bambu Lab P2S (`256×256`, Textured PEI) or any `≥220×220` bed | `212 × 212 × 10 mm` footprint (`22 mm` margin on P2S) |
| **Material** | **PETG** (PLA also works) | Better impact toughness in freezing winter air |
| **Layer Height** | `0.24 mm` | Fast print with strong layer adhesion |
| **Wall Generator** | **`Arachne`** | Keeps the `0.7 mm` sharp cleat tips crisp |
| **Wall Loops** | `3` | Solid truss arms and cleat roots |
| **Top / Bottom Shells** | `4` / `4` | Fully solid under-cake tongues |
| **Sparse Infill** | `15% Gyroid` | Smooth PETG extrusion with zero grid-crossing blobs |
| **Supports / Brim** | **None** / **No Brim** | `0%` overhangs; clean sharp tips straight off the plate |
| **Avoid Crossing Walls** | **Enabled** | Minimizes PETG stringing across cleats |

---

## Repository Layout

```text
├── scripts/
│   └── build_all.py                 # Programmable artifact restorer CLI (STEP/STL/3MF/FCStd/Blender)
├── Makefile                         # Convenience targets (setup, all, twin, freecad, renders, bundle, clean)
├── requirements-cad.txt             # Python dependencies for Build123d / Trimesh / Shapely
├── src/
│   ├── twin/                        # Flagship Bridged Twin-Rib Build123d, FreeCAD & 3MF generators
│   ├── renders/                     # Reproducible Blender 4.x Cycles showcase scene scripts
│   ├── variants/                    # Flat-bottom (pavement) & deep-stake (soft soil) Build123d scripts
│   └── *.py                         # Lightweight Single-Rib edition & multi-size assembly scripts
├── cad/
│   └── twin/
│       └── firework_stabilizer_twin_makerworld.scad   # OpenSCAD / MakerWorld Parametric Customizer
├── docs/
│   ├── images/                      # Lightweight web-optimized JPEG previews for this README
│   └── MAKERWORLD_POST.md           # MakerWorld upload kit, policy checklist & listing copy
└── LICENSE                          # CC BY-SA 4.0
```

*(Generated directories `print/`, `cad/**/*.step`, `cad/**/*.FCStd`, `renders/*.png`, `renders/blender/`, and `dist/` are recreated automatically by `make all` / `make renders`.)*

---

## Safety Disclaimer

This project is a **passive anti-tip ground stabilizer only**, intended solely to improve physical stability of legal, commercially manufactured consumer firework cakes. It is not a launcher, mortar, or pyrotechnic component. Always follow all local laws, set up on level ground well away from people, buildings, and vehicles, never lean over a firework, keep fuses unobstructed, and follow the firework manufacturer's instructions at all times. Use at your own risk.

## License

Licensed under [CC BY-SA 4.0](LICENSE) — free to print, modify, and remix with attribution.
