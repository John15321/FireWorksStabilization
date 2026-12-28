# MakerWorld Upload & Publishing Kit

Everything needed to publish the **Bio-Organic Monolith Firework Cake Stabilizer (v2)** on MakerWorld cleanly, safely, and with full parametric CAD support for the community.

---

## 1. MakerWorld Terms of Use & Policy Check

**Short answer:** **Yes, as a standard free community model**, passive safety stands and ground stabilizers for legal consumer fireworks are permitted and widely hosted on MakerWorld (e.g., sparkler holders, ground stability stakes, cake braces).

**Important policy boundaries to respect:**
1. **Passive safety stand ONLY:** MakerWorld's Community Guidelines (*Illegal Activities & Regulated Goods* and *Violent or Dangerous Content*) prohibit regulated items, hazardous materials, or instructions that create safety hazards. Because this model is purely a **passive anti-tip ground brace** that makes legal consumer cakes *safer* (never alters, fires, or contains pyrotechnics), it stays cleanly within guidelines.
2. **Stick to clear safety terminology in titles, tags, and descriptions:** Avoid misleading or unrelated regulated keywords that can trip automated moderation filters. Stick to **"Firework Cake Stabilizer"**, **"Anti-Tip Stand"**, **"Safety Brace"**, and **"Lawn Support"**.
3. **Include a clear safety disclaimer** (included in the ready-to-paste description below).
4. **Standard free upload (no Crowdfunding):** Publish as a standard free community model.
5. **Recommended License:** **Standard Digital File License** or **CC BY-SA 4.0** (CC BY-SA 4.0 pairs well with sharing the native FreeCAD `.FCStd` and OpenSCAD `.scad` files).

---

## 2. Upload Checklist (Which Files to Upload Where)

- **Cover & Gallery Images (1600x1200, 4:3, upload in this order):**
  1. `renders/makerworld_01_monolith_multisize_lawn.png` *(Cover Hero: compact 95x95 mm, medium 135x135 mm, and large 180x145 mm cakes stabilized on winter grass)*
  2. `renders/makerworld_02_monolith_workbench_detail.png` *(Close-up: 5 split 45-deg mitered bio-feather tongues, 8 alternating 14 mm needle darts, concave bio-arch, and flat side-print orientation)*
  3. `renders/makerworld_03_monolith_p2s_plate.png` *(Print Plate: full 4x pinwheel set flat on its side on a Bambu Lab P2S Textured PEI plate, 0 supports)*
- **Print Profiles (`.3mf`):**
  - **Primary (Full 4-Side Set):** `print/firework_stabilizer_monolith_4x_P2S_PETG.3mf` *(Bambu Lab P2S, PETG, 0.24 mm, 3 walls, Arachne, 15% Gyroid, ZERO supports, ZERO brim, 212 x 212 x 64 mm)*
  - **Single Test Print:** `print/firework_stabilizer_monolith_1x_test_P2S_PETG.3mf` *(1 unit centered on bed for quick fit check)*
- **Raw Model / Parametric CAD Files (for the "Download STL/CAD Files" & Customizer tabs):**
  - `cad/firework_stabilizer_monolith_parametric.FCStd` *(Native parametric FreeCAD document with `Params` spreadsheet + live 4-side `App::Link` Orkan preview)*
  - `cad/firework_stabilizer_monolith_makerworld.scad` *(Upload to MakerWorld's **Parametric Model Maker** so users can customize dimensions or disable spikes for pavement directly in the browser)*
  - `cad/bio_monolith.step` and `cad/bio_monolith_upright.step` *(Universal STEP files for Fusion 360 / SolidWorks / Onshape)*
  - `print/bio_monolith.stl` and `print/plate_monolith_4x_p2s.stl`
- **Suggested Category:** `Tools` -> `Outdoor` (or `Hobby & DIY` -> `Outdoor`)

---

## 3. Ready-to-Paste MakerWorld Listing

### Title
```text
Bio-Organic Monolith Firework Cake Stabilizer (Anti-Tip Lawn Safety Stand, Zero Supports, Continuous-Fiber Side Print)
```

### Short Summary (1-2 sentences)
```text
Universal single-piece 3D-printable anti-tip lawn stabilizers for square and rectangular consumer firework cakes. Prints flat on its side with ZERO supports and ZERO brim so continuous filament loops reinforce the concave bio-arch, 8 alternating 14 mm needle darts, and 5 split 45-deg mitered vibration-damping tongues; fits compact 95x95 mm cakes up to large multi-shot batteries, with full parametric FreeCAD & OpenSCAD source included.
```

### Tags
```text
fireworks, new year, safety, stabilizer, stand, lawn, petg, monolith, no supports, parametric, freecad, openscad, outdoor
```

### Full Description (Copy & Paste directly into MakerWorld)

```markdown
## Why I Designed This
Compact consumer firework cakes (especially 16-shot 20 mm square boxes down to 95 x 95 mm) have a narrow base and can easily wobble or tip over on uneven, compacted December grass during firing.

Instead of printing a bulky custom box that only fits one firework size, or a clip-together bracket that develops joint play, this design uses **4 identical single-piece monolithic outrigger stands**, one placed against each side of the cake. Every unit prints **flat on its side (`Z = 0..64 mm`) with ZERO supports and ZERO brim**, aligning continuous unbroken PETG filament loops along all primary bending and tipping load paths.

---

## Key Features
- **Continuous-Fiber Side-Printed Concave Bio-Arch:** `64 mm` wide, `96 mm` tall hollow exoskeleton (`100 mm` outward foot expanding a `95 x 95 mm` cake to a **`295 x 295 mm`** stance). Zero joints, zero glue, zero hardware, and zero wobble.
- **Closed-Box Trabecular Rigidity, Zero Supports:** Sculpted 3-cell organic bone-trabeculae walls close both sides (`4.0 mm` bed-side wall flat on PEI + `4.0 mm` top wall supported internally by a `45°` vaulted Gothic ceiling with zero flat bridges).
- **Perimeter-Tied 45-deg Mitered Bio-Flex Under-Cake Panel:** `3.0 mm` thick panel with five `42.5°` self-supporting diagonal flex windows framed inside a continuous **`4.5 mm` outer tie-rim**, `4.5 mm` solid root band, and an unbroken `64 mm` x `2.6 mm` in-plane root gusset. Retains compliance on uneven turf while sharing load across all ribs so individual tongues cannot snap off. Fits beneath compact `95 x 95 mm` cakes (e.g. Triplex Orkan) with `4.24 mm` adjacent clearance.
- **8 Alternating 14 mm Needle Darts (32 Total per Set):** Staggered `3-2-3` grid of ultra-slender darts (`5.4 mm` root -> `0.85 x 1.00 mm` sharp tip) with `48°` self-supporting `-Z` root ribs and continuous XY fibers from foot to tip.
- **Lightened Bio-Leaf Cutouts & Frozen-Ground Peg Access:** Self-supporting vertical vesica-piscis cutouts cut weight (`93.1 cm³`, ~`95-100 g` PETG/unit) and double as openings for standard tent pegs or nails on frozen soil.

---

## Printing Instructions (Bambu Lab P2S / 256 x 256 mm Beds)
- **Full 4x Set Plate (`firework_stabilizer_monolith_4x_P2S_PETG.3mf`):** Fits all **4 stabilizers simultaneously** flat on their sides in a `212 x 212 x 64 mm` pinwheel (`7.68 mm` part gap, `22 mm` bed margin all around; ~`380-400 g` PETG total).
- **1x Test Plate (`firework_stabilizer_monolith_1x_test_P2S_PETG.3mf`):** Print one unit first (~`95-100 g` PETG) to verify fit on your cakes.

| Setting | Recommended Value | Why |
| --- | --- | --- |
| **Orientation** | **Flat on side (`Z = 0..64 mm`)** | Continuous XY extrusion loops through arch, tongues, and spikes |
| **Material** | **PETG** (PLA also works) | Better cold-weather toughness on winter lawns |
| **Layer Height** | `0.24 mm` | Fast print with strong inter-layer bonding |
| **Wall Generator** | **`Arachne`** | Keeps `0.85 x 1.00 mm` needle dart tips sharp |
| **Wall Loops** | `3` | Solid `3.0-4.0 mm` shells and trabecular walls |
| **Top / Bottom Shells** | `4` / `4` | Solid bed-side and vaulted top trabecular walls |
| **Sparse Infill** | `15% Gyroid` | Smooth PETG extrusion with zero grid crossings |
| **Supports / Brim** | **None / No Brim** | Verified support-free (`1.28%` > `45°`); >`1,800 mm²` flat bed contact |
| **Avoid Crossing Walls** | **Enabled** | Minimizes PETG stringing across needle darts and slots |

*Tip:* Print in bright **Safety Orange** or **Bio-Emerald** PETG so every unit is easy to spot and collect on dark grass after midnight.

---

## Setup (Takes 15 Seconds, Zero Post-Processing)
1. Lift straight off the Textured PEI plate (no supports or brim to clean up).
2. Place your firework cake on a level patch of grass well away from people, buildings, and vehicles.
3. Slide the 5 split tongues of each monolith snugly beneath each of the 4 sides of the cake and press down lightly to seat all 32 needle darts into the turf.
4. Confirm the fuse is completely unobstructed and nothing overhangs the top tubes.

---

## Fully Parametric CAD Files Included (Edit & Remix!)
- **Native FreeCAD (`firework_stabilizer_monolith_parametric.FCStd`):** Built with an expression-driven `PartDesign` body (`BioMonolith`), a master **`Params` spreadsheet**, and a live 4-side `App::Link` Orkan preview (`Orkan4Side_Preview`). Edit any green spreadsheet cell (`Width`, `UprightHeight`, `FootLength`, `SpikeDepth`, `TongueMiterLim`, `PreviewCakeW`, etc.) and recompute.
- **OpenSCAD / MakerWorld Customizer (`firework_stabilizer_monolith_makerworld.scad`):** Customize dimensions with sliders, switch between single unit and full 4x pinwheel plate, or toggle `enable_spikes = false` for flat concrete/pavement.
- **STEP files (`bio_monolith.step`, `bio_monolith_upright.step`):** Ready for Fusion 360, Onshape, or SolidWorks.

---

## Safety Disclaimer
This project is a **passive anti-tip ground stabilizer only**, intended solely to improve physical stability of legal, commercially manufactured consumer firework cakes. It never alters, contains, or fires pyrotechnic components. Always follow local laws, maintain safe spectator distances, never lean over a firework, keep fuses unobstructed, and follow the firework manufacturer's instructions at all times. Use at your own risk.
```
