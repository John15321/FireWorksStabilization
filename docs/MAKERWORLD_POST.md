# MakerWorld Upload & Publishing Kit

Everything you need to publish the **Universal Bridged Twin-Rib Firework Cake Stabilizer** on MakerWorld cleanly, safely, and with full parametric CAD support for the community.

---

## 1. MakerWorld Terms of Use & Policy Check (Is This Allowed?)

**Short answer:** **Yes — as a standard free community model**, passive safety stands and ground stabilizers for legal consumer fireworks are permitted and already widely hosted on MakerWorld (e.g., sparkler holders, Roman candle stands, ground stability stakes).

**Important policy boundaries to respect:**
1. **Passive safety stand ONLY (not a weapon, explosive, or launcher):** MakerWorld's Community Guidelines (*Illegal Activities & Regulated Goods* and *Violent or Dangerous Content*) prohibit weapons, hazardous materials, working firearm/explosive components, or instructions that create safety hazards. Because this model is purely a **passive anti-tip ground brace** that makes legal consumer cakes *safer* (never alters, fires, or contains pyrotechnics), it stays on the right side of the line.
2. **Avoid misleading keywords in the title/tags:** Do **not** use words like `"launcher"`, `"mortar"`, `"cannon"`, `"explosive"`, `"bomb"`, or `"weapon"` anywhere in the title, tags, or description — those can trigger automated moderation filters. Stick to **"Firework Cake Stabilizer"**, **"Anti-Tip Stand"**, **"Safety Brace"**, and **"Lawn Support"**.
3. **Include a clear safety disclaimer** (included in the ready-to-paste description below).
4. **Standard free upload (no Crowdfunding):** MakerWorld's *Crowdfunding Prohibited Items* policy has a stricter blanket ban on anything pyrotechnic/regulated-adjacent, so publish as a normal free community model.
5. **Recommended License:** **Standard Digital File License** or **CC BY-SA 4.0** (CC BY-SA 4.0 pairs great with sharing the FreeCAD `.FCStd` and OpenSCAD `.scad` files so people can remix and share improvements).

---

## 2. Upload Checklist (Which Files to Upload Where)

- **Cover & Gallery Images (1600×1200, 4:3 — upload in this order):**
  1. `renders/makerworld_01_twin_multisize_lawn.png` *(Cover Hero — shows 3 cake sizes on a winter lawn)*
  2. `renders/makerworld_02_twin_workbench_detail.png` *(Close-up — assembled 6-spike unit + dovetail bridge assembly)*
  3. `renders/makerworld_03_twin_p2s_plate.png` *(Print Plate — 2 complete units nested on a Bambu Lab P2S Textured PEI plate)*
- **Print Profile (`.3mf`):**
  - `print/twin/firework_stabilizer_twin_2x_P2S_PETG.3mf` *(Primary: Bambu Lab P2S, PETG, 0.24 mm, 3 walls, Arachne, 15% Gyroid, 0 supports — print twice for all 4 sides)*
  - *(Optional 2nd profile — Lightweight Single-Rib Edition):* `print/firework_stabilizer_4x_P2S_PETG.3mf`
- **Raw Model / Parametric CAD Files (for the "Download STL/CAD Files" & Customizer tabs):**
  - `cad/twin/firework_stabilizer_twin_parametric.FCStd` *(Native parametric FreeCAD file with `Params` spreadsheet + live `App::Link` assembly)*
  - `cad/twin/firework_stabilizer_twin_makerworld.scad` *(Optional: upload to MakerWorld's built-in **Parametric Model Maker** so users can customize dimensions directly in their browser!)*
  - `cad/twin/twin_rib.step` and `cad/twin/twin_crossbar.step` *(Universal STEP files for Fusion 360 / SolidWorks / Onshape users)*
  - `print/twin/twin_rib.stl` and `print/twin/twin_crossbar.stl`
- **Suggested Category:** `Tools` → `Outdoor` (or `Hobby & DIY` → `Outdoor`)

---

## 3. Ready-to-Paste MakerWorld Listing

### Title
```text
Universal Bridged Twin-Rib Firework Cake Stabilizer (Anti-Tip Lawn Safety Stand – No Glue, No Supports)
```

### Short Summary (1–2 sentences)
```text
Universal 3D-printable anti-tip ground stabilizers for square and rectangular consumer firework cakes on winter lawns. Two parallel pointy-spike ribs locked by self-tightening dovetail bridges per side — 0 supports, no glue, fits any cake ≥10×10 cm, full parametric FreeCAD & OpenSCAD source included.
```

### Tags
```text
fireworks, new year, safety, stabilizer, stand, lawn, petg, no supports, dovetail, parametric, freecad, outdoor
```

### Full Description (Copy & Paste directly into MakerWorld)

```markdown
## Why I Designed This
Small consumer firework cakes (like 16-shot or 25-shot square boxes) have a narrow footprint and can easily wobble or tip over on uneven or cold winter grass during firing.

Instead of printing a bulky custom box that only fits one firework size, this design uses **4 identical bridged twin-rib outrigger stands** — one placed against each side of the cake. Because they are separate outriggers, the **exact same print fits small 10×10 cm cakes, medium 13.5×13.5 cm cakes, and large rectangular multi-shot cakes alike.**

---

## Key Features
- **Rock-Solid Bridged Twin-Rib Stance:** Each side pairs two slim `10 mm` triangulated L-ribs spaced `36 mm` apart (`56 mm` outer width) connected by **two identical self-tightening dovetail bridges**. Unlike single flat brackets, the bridged frame will not twist or flop sideways on bumpy grass.
- **Wide Ground-First Anti-Tip Base:** `125 mm` ground base (`105 mm` outward foot + `20 mm` under-cake tongues) expands a typical `13 × 13 cm` firework cake's footprint to **`34 × 34 cm`**. The cake's own weight pins the tongues down, and the `20 mm` tongue length clears adjacent sides even on compact `10 × 10 cm` cakes.
- **6 Short, Razor-Pointy Turf Cleats per Side (24 Total):** Each rib has three **`8 mm` short turf cleats** (`4 mm` root tapered in **both axes** down to a crisp `0.7 × 0.9 mm` needle point). Unlike long spikes that jam on hard/frozen winter ground and leave a stand wobbling on stilts, short cleats bite fully into compacted turf so the wide `125 × 56 mm` bridged foot seats flush against the ground.
- **Tool-Free, Glue-Free Dovetail Assembly:** Both bridges use a self-tightening micro-taper (`10.20 mm` tip → `10.65 mm` shoulder) so ribs slide on smoothly by hand and wedge tight against the positive center shoulder stops.
- **Built-In Backups for Frozen Ground:**
  - The **lower foot bridge** doubles as a wide boot step pad (press all 6 spikes in at once) and includes a centered **`Ø6.5 mm` hole** for a standard tent peg or carpenter's nail if the soil is frozen hard.
  - The **upper backrest bridge** includes a centered **`Ø6.5 mm` hole** plus `3 mm` top retention lips if you want to wrap cord or tape around all 4 stands.
- **Fast, Support-Free Print:** Every part prints **100% flat at just `10 mm` Z-height** (`0%` overhangs). Continuous filament loops run along the entire truss and spikes for maximum bending strength.

---

## Printing Instructions (Bambu Lab P2S / 256×256 & 220×220 Beds)
The included `.3mf` plate holds **2 complete bridged units** (`4 ribs + 4 bridges`, `212 × 212 × 10 mm`, ~70 g PETG — fits `256 × 256 mm` P2S beds with 22 mm margin all around, and even fits `220 × 220 mm` beds). **Print the plate twice** for a full 4-side set (**~140 g PETG total**).

| Setting | Recommended Value | Why |
| --- | --- | --- |
| **Material** | **PETG** (PLA also works) | Less brittle in freezing winter temperatures |
| **Layer Height** | `0.24 mm` | Fast print with strong inter-layer bonding |
| **Wall Generator** | **`Arachne`** | Keeps the sharp `0.7 mm` pointy cleat tips crisp |
| **Wall Loops** | `3` | Makes the truss arms and spike roots solid |
| **Top / Bottom Shells** | `4` / `4` | Keeps the under-cake tongues completely solid |
| **Sparse Infill** | `15% Gyroid` | Smooth PETG extrusion with zero grid-crossing blobs |
| **Supports / Brim** | **None / No Brim** | 0% overhangs; clean sharp tips right off the PEI plate |
| **Avoid Crossing Walls** | **On** | Keeps PETG stringing off the pointy spikes |

*Tip:* Print the ribs in bright **Safety Orange** (easy to spot in the dark after midnight!) and the dovetail bridges in **Charcoal/Black** for high contrast.

---

## Assembly & Setup (Takes 30 Seconds)
1. **Assemble each side (4×):** Slide one `twin_rib` onto the left tapered dovetail ends of two `twin_crossbar` bridges until it seats snugly against the center shoulder stops, then slide the second `twin_rib` onto the right ends. No glue or screws needed.
2. **Place on flat lawn:** Set your firework cake on a level patch of grass well away from people, buildings, and vehicles.
3. **Lock all 4 sides:** Slide the under-cake tongues beneath each of the 4 sides of the cake and step lightly onto each lower bridge to press all 24 spikes into the turf.
4. **Final check:** Make sure the fuse is completely unobstructed and nothing overhangs the top mortar tubes.

---

## Fully Parametric CAD Files Included (Edit & Remix!)
Want taller arms for huge cakes, longer spikes, tighter/looser dovetail fit for your printer, or a completely flat bottom for pavement? Both native parametric CAD sources are included:

- **Native FreeCAD (`firework_stabilizer_twin_parametric.FCStd`):** Built with clean `PartDesign` bodies (`TwinRib`, `TwinCrossbar`), live `App::Link` assembly preview (`AssembledUnit_Preview`), and a master **`Params` spreadsheet**. Just open the `Params` spreadsheet, edit any green cell (`UprightHeight`, `FootLength`, `SpikeDepth`, `BridgeInnerSpan`, `DoveClearance`, `PegHoleDia`, etc.), and the entire assembly updates automatically.
- **OpenSCAD / MakerWorld Customizer (`firework_stabilizer_twin_makerworld.scad`):** Adjust all parameters with sliders (including an `enable_spikes = false` toggle for flat concrete/pavement!).
- **STEP files (`twin_rib.step`, `twin_crossbar.step`):** Ready for Fusion 360, Onshape, or SolidWorks.

---

## Safety Disclaimer
This is a **passive anti-tip ground stabilizer only**, intended solely to improve stability of legal, commercially manufactured consumer firework cakes. It is not a launcher, mortar, or pyrotechnic component. Always follow all local laws, keep safe spectator distances, never lean over a firework, keep fuses unobstructed, and follow the firework manufacturer's instructions at all times. Use at your own risk.
```
