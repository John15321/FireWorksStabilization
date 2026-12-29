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

## 2. Upload Checklist (`dist/makerworld-upload/`)

All upload-ready files are staged in `dist/makerworld-upload/` in exact upload order:

- **Cover & Gallery Images (upload in this order; real physical print photo included for MakerWorld verification):**
  1. `01_print_plate_photo.jpg` *(Real Print Photo, native 4:3: all 4 stabilizers fresh off a Textured PEI plate, 0 supports, 0 brim. Also upload this as the mandatory **Print Profile Real Print Photo**!)*
  2. `02_lawn_multisize_render.png` *(4:3 Hero Render: compact 95x95 mm, medium 135x135 mm, and large 180x145 mm cakes stabilized on winter grass. Optional #1 cover if you prefer the outdoor lawn shot first.)*
  3. `03_cake_setup_photo.jpg` *(Real Print Photo: all 4 stabilizers locked around a square box)*
  4. `04_spikes_detail_photo.jpg` *(Real Print Photo: 3 units locked + 1 tilted showing the 8 alternating 14 mm needle darts and perimeter-tied flex panel)*
  5. `05_workbench_detail_render.png` *(4:3 Close-Up Render: side-print vs upright orientation detail)*
  6. `06_4x_plate_layout_render.png` *(4:3 Plate Layout Render: 212 x 212 x 64 mm 4x pinwheel)*
- **Print Profiles (`.3mf`), Pre-Sliced with Bambu Studio 2.9.2.65 (`Bambu Lab P2S 0.4 nozzle` + `Generic PETG @BBL P2S` + `Textured PEI`, `printer_model_id=N7`):**
  - **Primary (Full 4-Side Set):** `firework_stabilizer_4x_plate.3mf` *(281.2 g PETG, 9h 48m, 0 supports; attach `01_print_plate_photo.jpg` as the Print Profile photo)*
  - **Optional Single Test Print:** `firework_stabilizer_1x_single.3mf` *(70.9 g PETG, 2h 28m, 0 supports; attach `04_spikes_detail_photo.jpg`)*
- **Raw Model / Parametric CAD Files (for the "Download STL/CAD Files" & Customizer tabs):**
  - `firework_stabilizer.FCStd` *(Native parametric FreeCAD document with `Params` spreadsheet + live 4-side `App::Link` Orkan preview)*
  - `firework_stabilizer.scad` *(Upload to MakerWorld's **Parametric Model Maker** so users can customize dimensions or disable spikes for pavement directly in the browser)*
  - `firework_stabilizer.step` and `firework_stabilizer_upright.step` *(Universal STEP files for Fusion 360 / SolidWorks / Onshape)*
  - `firework_stabilizer_single.stl` and `firework_stabilizer_4x_plate.stl`
- **Suggested Category:** `Tools` -> `Outdoor` (or `Hobby & DIY` -> `Outdoor`)

---

## 3. Ready-to-Paste MakerWorld Listing

### Model Cover & Images (Step 2)
- **Web/App Cover (`4:3`, real photo):** `01_print_plate_photo.jpg` *(2048x1536, exact 4:3)*
- **App Cover (`3:4`, real photo):** `04_spikes_detail_photo.jpg` *(1536x2048, exact 3:4)* or `03_cake_setup_photo.jpg`
- **Real Photos (`>= 3` required):** `01_print_plate_photo.jpg`, `03_cake_setup_photo.jpg`, `04_spikes_detail_photo.jpg`
- **Model Images (`4:3` renders):** `02_lawn_multisize_render.png`, `05_workbench_detail_render.png`, `06_4x_plate_layout_render.png`

### Model Name
```text
Firework Cake Stabilizer Stand - No supports
```

### Category
```text
Tools > Outdoor (or Hobby & DIY > Outdoor)
```

### Tags (`10/10`)
```text
fireworks, safety, stabilizer, stand, lawn, outdoor, petg, no supports, parametric, new year
```

### Description (Copy & Paste into MakerWorld)

```markdown
These are stabilizers for firework cakes. They help keep cakes stable on the ground so they do not tip over when firing. The spikes go into the ground, and the panel that slides underneath the cake uses the firework's own weight to hold everything in place. Make sure to use one on all four sides and press them firmly into the ground (you can also put tent pegs through the cutouts if the ground is frozen). For bigger cakes, just print more of them and use 2 or more per side.

Please print these in PETG rather than PLA so they do not get brittle and snap in cold weather. They print flat on their side with no supports and no brim, which keeps the layer lines aligned for strength (THIS IS IMPORTANT, PRINT IT LAYING ON ITS SIDE!).

FreeCAD, OpenSCAD, and STEP files are included if you want to modify the dimensions or remove the spikes for flat ground.

This is a passive anti-tip stand only, meant for legal consumer firework cakes. Always follow local laws, keep a safe distance from people and buildings, keep fuses clear, and follow the manufacturer's instructions.

This is an AI aided design (following my instruction and turning them into API calls in FreeCAD), but tested and printed in real life.
```

### Tutorial Steps (Step 2)
```markdown
Step 1: Print 4 pieces flat on their sides
Print 4 stands flat on their sides in PETG with no supports and no brim (use the 4x plate profile to print all 4 at once, or test 1 piece first with the single profile). Pull them straight off the build plate once cool, no cleanup needed.

Step 2: Set the firework cake on level grass
Pick a flat, open patch of grass or soft soil well away from people, buildings, trees, and parked cars. Make sure the cake sits flat and does not rock on lumps or holes before you put the stands around it.

Step 3: Slide one stand under each side of the cake
Lift one side of the cake slightly, slide the flat panel underneath so the cake's weight rests on it, and press the stand firmly down until all the spikes are seated in the ground. Do this on all four sides (for larger cakes, use 2 or more stands per side). If the ground is frozen hard, drive tent pegs or nails through the arch cutouts to anchor them down.

Step 4: Make sure the fuse is clear before lighting
Give the cake a gentle nudge to confirm it feels solid and none of the stands are loose. Double-check that the fuse is completely unobstructed, nothing hangs over the top of the cake, and everyone is back at a safe distance before lighting.
```
