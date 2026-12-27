from pathlib import Path
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
(REPO_ROOT / "renders" / "blender").mkdir(parents=True, exist_ok=True)
import math
import bpy
from mathutils import Vector

RIB_STL = str(REPO_ROOT / "print/twin/twin_rib.stl")
BAR_STL = str(REPO_ROOT / "print/twin/twin_crossbar.stl")
OUT_PNG = str(REPO_ROOT / "renders/makerworld_01_twin_multisize_lawn.png")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 64
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.018
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.cycles.max_bounces = 6
scene.cycles.diffuse_bounces = 3
scene.cycles.glossy_bounces = 3
scene.render.resolution_x = 1600
scene.render.resolution_y = 1200
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
try:
    scene.view_settings.look = "AgX - Punchy"
except Exception:
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
scene.view_settings.exposure = -2.15  # Deep, rich natural winter afternoon sunlight (zero highlight blowout!)

# Crisp December Late-Afternoon Physical Nishita Sky
world = bpy.data.worlds.new("WinterOutdoorSky")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
wn.clear()
w_out = wn.new("ShaderNodeOutputWorld")
w_bg = wn.new("ShaderNodeBackground")
w_sky = wn.new("ShaderNodeTexSky")
w_sky.sky_type = "NISHITA"
w_sky.sun_disc = True
w_sky.sun_size = math.radians(2.2)     # Slightly softer winter sun shadows
w_sky.sun_intensity = 0.72
w_sky.sun_elevation = math.radians(20.0)
w_sky.sun_rotation = math.radians(135.0)
w_sky.altitude = 150.0
w_sky.air_density = 1.3
w_sky.dust_density = 1.5
w_sky.ozone_density = 1.3
w_bg.inputs["Strength"].default_value = 0.60
wl.new(w_sky.outputs["Color"], w_bg.inputs["Color"])
wl.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

def make_fdm_petg_mat(name, base_rgba, roughness=0.25, coat=0.45):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = base_rgba
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.16
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = 640.0
    wave.inputs["Distortion"].default_value = 0.30
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.10
    bump.inputs["Distance"].default_value = 0.0004
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def make_paper_wrap_mat(name, col_dark, col_light):
    """Authentic matte printed firework box paper with subtle organic mottled grain & crease bump."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.74
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 18.0
    n1.inputs["Detail"].default_value = 8.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = col_dark
    ramp.color_ramp.elements[1].position = 0.80
    ramp.color_ramp.elements[1].color = col_light
    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 42.0
    n2.inputs["Detail"].default_value = 8.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.09
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def make_simple_mat(name, rgba, roughness=0.75, metallic=0.0, noise_scale=0.0, bump_str=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if noise_scale > 0 and bump_str > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = noise_scale
        n.inputs["Detail"].default_value = 8.0
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump_str
        b.inputs["Distance"].default_value = 0.003
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        nt.links.new(n.outputs["Fac"], b.inputs["Height"])
        nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

# Deep, rich safety-orange PETG + dark charcoal bridges
mat_orange = make_fdm_petg_mat("PETG_SafetyOrange", (0.78, 0.11, 0.006, 1.0), roughness=0.26, coat=0.42)
mat_bridge = make_fdm_petg_mat("PETG_Charcoal",     (0.032, 0.036, 0.042, 1.0), roughness=0.30, coat=0.30)

# Authentic consumer firework cake matte paper colors (rich navy, crimson, forest green)
mat_cake_blue  = make_paper_wrap_mat("Wrap_Navy",    (0.015, 0.055, 0.22, 1.0), (0.030, 0.095, 0.34, 1.0))
mat_cake_red   = make_paper_wrap_mat("Wrap_Crimson", (0.28,  0.015, 0.015, 1.0), (0.46,  0.032, 0.025, 1.0))
mat_cake_green = make_paper_wrap_mat("Wrap_Forest",  (0.012, 0.11,  0.068, 1.0), (0.028, 0.18,  0.11,  1.0))

mat_kraft     = make_simple_mat("Kraft_Cardboard", (0.26, 0.16, 0.075, 1.0), roughness=0.86, noise_scale=180.0, bump_str=0.06)
mat_tube_dark = make_simple_mat("Tube_Bore", (0.010, 0.008, 0.008, 1.0), roughness=0.92)
mat_gold      = make_simple_mat("Foil_Gold", (0.72, 0.45, 0.07, 1.0), roughness=0.28, metallic=0.80, noise_scale=90.0, bump_str=0.02)
mat_fuse      = make_simple_mat("Visco_Fuse", (0.06, 0.28, 0.04, 1.0), roughness=0.68, noise_scale=400.0, bump_str=0.08)
mat_tape      = make_simple_mat("Fuse_Tape", (0.76, 0.20, 0.02, 1.0), roughness=0.42)

# Rich dark mossy winter earth underneath dense grass
mat_soil = bpy.data.materials.new("Winter_Earth")
mat_soil.use_nodes = True
snt = mat_soil.node_tree
sbsdf = snt.nodes.get("Principled BSDF")
sbsdf.inputs["Roughness"].default_value = 0.94
stc = snt.nodes.new("ShaderNodeTexCoord")
sn = snt.nodes.new("ShaderNodeTexNoise")
sn.inputs["Scale"].default_value = 16.0
sn.inputs["Detail"].default_value = 12.0
sn.inputs["Roughness"].default_value = 0.78
sramp = snt.nodes.new("ShaderNodeValToRGB")
sramp.color_ramp.elements[0].position = 0.25
sramp.color_ramp.elements[0].color = (0.028, 0.024, 0.012, 1.0)
sramp.color_ramp.elements[1].position = 0.75
sramp.color_ramp.elements[1].color = (0.026, 0.056, 0.014, 1.0)
sbump = snt.nodes.new("ShaderNodeBump")
sbump.inputs["Strength"].default_value = 0.75
sbump.inputs["Distance"].default_value = 0.008
snt.links.new(stc.outputs["Object"], sn.inputs["Vector"])
snt.links.new(sn.outputs["Fac"], sramp.inputs["Fac"])
snt.links.new(sramp.outputs["Color"], sbsdf.inputs["Base Color"])
snt.links.new(sn.outputs["Fac"], sbump.inputs["Height"])
snt.links.new(sbump.outputs["Normal"], sbsdf.inputs["Normal"])

# Dense winter grass blade shader (lush olive-green + dormant straw accents)
mat_grass = bpy.data.materials.new("Winter_Grass_Blades")
mat_grass.use_nodes = True
gnt = mat_grass.node_tree
gbsdf = gnt.nodes.get("Principled BSDF")
gbsdf.inputs["Roughness"].default_value = 0.56
if "Subsurface Weight" in gbsdf.inputs:
    gbsdf.inputs["Subsurface Weight"].default_value = 0.16
    gbsdf.inputs["Subsurface Scale"].default_value = 0.005
hinfo = gnt.nodes.new("ShaderNodeHairInfo")
gramp = gnt.nodes.new("ShaderNodeValToRGB")
gramp.color_ramp.elements[0].position = 0.0
gramp.color_ramp.elements[0].color = (0.026, 0.078, 0.014, 1.0)
em = gramp.color_ramp.elements.new(0.66)
em.color = (0.072, 0.130, 0.024, 1.0)
gramp.color_ramp.elements[2].position = 0.94
gramp.color_ramp.elements[2].color = (0.20, 0.155, 0.055, 1.0)
mix_root = gnt.nodes.new("ShaderNodeMix")
mix_root.data_type = "RGBA"
mix_root.inputs["A"].default_value = (0.018, 0.036, 0.008, 1.0)
gnt.links.new(hinfo.outputs["Random"], gramp.inputs["Fac"])
gnt.links.new(hinfo.outputs["Intercept"], mix_root.inputs["Factor"])
gnt.links.new(gramp.outputs["Color"], mix_root.inputs["B"])
gnt.links.new(mix_root.outputs["Result"], gbsdf.inputs["Base Color"])

# 1) SINGLE SEAMLESS BACKYARD LAWN (no separate overlapping patch edge!)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=36, y_subdivisions=36, size=1.0, location=(0.0, 1.35, -0.003))
lawn = bpy.context.active_object
lawn.name = "Backyard_Lawn"
lawn.scale = (6.5, 5.4, 1.0)
bpy.ops.object.transform_apply(scale=True)
lawn.data.materials.append(mat_soil)
lawn.data.materials.append(mat_grass)

ps_mod = lawn.modifiers.new("GrassHair", "PARTICLE_SYSTEM")
pset = lawn.particle_systems[-1].settings
pset.type = "HAIR"
pset.use_advanced_hair = False
pset.count = 11000
pset.hair_length = 0.026          # 2.6 cm crisp winter turf all the way to the fence!
pset.hair_step = 3
pset.root_radius = 0.0022
pset.tip_radius = 0.00035
pset.radius_scale = 1.0
pset.material = 2
pset.child_type = "SIMPLE"
pset.rendered_child_count = 13    # 143,000 dense grass blades across the entire yard!
pset.child_radius = 0.038
pset.child_length = 0.85
pset.child_length_threshold = 0.25
pset.roughness_1 = 0.009
pset.roughness_2 = 0.014
pset.clump_factor = 0.18

# 2) Authentic Weathered Timber Backyard Fence far in background (Y = 3.85 m, softly blurred by f/2.6 bokeh!)
mat_fence = make_simple_mat("Weathered_Timber_Fence", (0.11, 0.085, 0.062, 1.0), roughness=0.88, noise_scale=18.0, bump_str=0.25)
mat_post  = make_simple_mat("Fence_Post_Dark", (0.075, 0.058, 0.042, 1.0), roughness=0.90, noise_scale=15.0, bump_str=0.22)
for slat_i in range(-28, 29):
    sx = slat_i * 0.125
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, 3.85, 0.65))
    slat = bpy.context.active_object
    slat.scale = (0.118, 0.018, 1.35)
    slat.data.materials.append(mat_fence)
for px in (-2.4, 0.0, 2.4):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(px, 3.80, 0.68))
    post = bpy.context.active_object
    post.scale = (0.09, 0.09, 1.40)
    post.data.materials.append(mat_post)
for rz in (0.35, 1.05):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 3.82, rz))
    rail = bpy.context.active_object
    rail.scale = (7.2, 0.04, 0.075)
    rail.data.materials.append(mat_post)

# 3) Import STL templates & build 3 differently-sized cakes with Bridged Twin-Rib stabilizers!
bpy.ops.wm.stl_import(filepath=RIB_STL, global_scale=0.001)
src_rib = bpy.context.active_object
src_rib.data.materials.append(mat_orange)
src_rib.hide_render = True
src_rib.hide_viewport = True

bpy.ops.wm.stl_import(filepath=BAR_STL, global_scale=0.001)
src_bar = bpy.context.active_object
src_bar.data.materials.append(mat_bridge)
src_bar.hide_render = True
src_bar.hide_viewport = True

def spawn_twin_unit(name, parent, loc, yaw_deg):
    root = bpy.data.objects.new(name, None)
    scene.collection.objects.link(root)
    if parent:
        root.parent = parent
    root.location = loc
    root.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))

    for side_tag, y_off in [("L", -0.018), ("R", 0.028)]:
        r = src_rib.copy()
        r.data = src_rib.data
        r.hide_render = False
        r.hide_viewport = False
        scene.collection.objects.link(r)
        r.parent = root
        r.location = (0.0, y_off, 0.0)
        r.rotation_euler = (math.radians(90.0), 0.0, 0.0)

    fb = src_bar.copy()
    fb.data = src_bar.data
    fb.hide_render = False
    fb.hide_viewport = False
    scene.collection.objects.link(fb)
    fb.parent = root
    fb.location = (0.084, 0.0, 0.0036)
    fb.rotation_euler = (0.0, 0.0, math.radians(90.0))

    ub_h = bpy.data.objects.new(f"{name}_UBH", None)
    scene.collection.objects.link(ub_h)
    ub_h.parent = root
    ub_h.location = (0.0041, 0.0, 0.084)
    ub_h.rotation_euler = (0.0, math.radians(90.0), 0.0)
    ub = src_bar.copy()
    ub.data = src_bar.data
    ub.hide_render = False
    ub.hide_viewport = False
    scene.collection.objects.link(ub)
    ub.parent = ub_h
    ub.rotation_euler = (0.0, 0.0, math.radians(90.0))

TONGUE_H = 0.0028

def build_cake_setup(name, wx, wy, h, nx, ny, tube_r, cx, cy, yaw_deg, wrap_mat):
    grp = bpy.data.objects.new(f"Cake_{name}", None)
    scene.collection.objects.link(grp)
    grp.location = (cx, cy, 0.0)
    grp.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, TONGUE_H + h * 0.5))
    box = bpy.context.active_object
    box.scale = (wx, wy, h)
    bpy.ops.object.transform_apply(scale=True)
    bm = box.modifiers.new("Bevel", "BEVEL")
    bm.width = 0.0028
    bm.segments = 3
    box.data.materials.append(wrap_mat)
    box.parent = grp

    # Two thin metallic foil accent bands
    for band_z, band_h in [(0.78, 0.014), (0.14, 0.006)]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, TONGUE_H + h * band_z))
        band = bpy.context.active_object
        band.scale = (wx + 0.0008, wy + 0.0008, band_h)
        bpy.ops.object.transform_apply(scale=True)
        band.data.materials.append(mat_gold)
        band.parent = grp

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, TONGUE_H + h + 0.0004))
    top_cap = bpy.context.active_object
    top_cap.scale = (wx - 0.006, wy - 0.006, 0.001)
    bpy.ops.object.transform_apply(scale=True)
    top_cap.data.materials.append(mat_kraft)
    top_cap.parent = grp

    px = (wx - 0.016) / nx
    py = (wy - 0.016) / ny
    for ix in range(nx):
        for iy in range(ny):
            tx = -((nx - 1) * 0.5) * px + ix * px
            ty = -((ny - 1) * 0.5) * py + iy * py
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=tube_r, depth=0.005, location=(tx, ty, TONGUE_H + h + 0.0016))
            rim = bpy.context.active_object
            rim.data.materials.append(mat_kraft)
            rim.parent = grp
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=tube_r * 0.78, depth=0.0054, location=(tx, ty, TONGUE_H + h + 0.0019))
            bore = bpy.context.active_object
            bore.data.materials.append(mat_tube_dark)
            bore.parent = grp

    cd = bpy.data.curves.new(f"{name}_Fuse", type="CURVE")
    cd.dimensions = "3D"
    cd.bevel_depth = 0.0018
    cd.bevel_resolution = 4
    sp = cd.splines.new("BEZIER")
    pts = [
        (wx * 0.42, -wy * 0.42, TONGUE_H + h * 0.85),
        (wx * 0.54, -wy * 0.51, TONGUE_H + h * 0.90),
        (wx * 0.60, -wy * 0.54, TONGUE_H + h * 0.74),
    ]
    sp.bezier_points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.bezier_points[i].co = p
        sp.bezier_points[i].handle_left_type = "AUTO"
        sp.bezier_points[i].handle_right_type = "AUTO"
    fobj = bpy.data.objects.new(f"{name}_FuseObj", cd)
    fobj.data.materials.append(mat_fuse)
    scene.collection.objects.link(fobj)
    fobj.parent = grp

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(wx * 0.48, -wy * 0.47, TONGUE_H + h * 0.86))
    ftape = bpy.context.active_object
    ftape.scale = (0.012, 0.004, 0.010)
    ftape.rotation_euler = (0.0, 0.0, math.radians(-42.0))
    ftape.data.materials.append(mat_tape)
    ftape.parent = grp

    for dx, dy, ang, tag in [(wx/2, 0, 0, "E"), (-wx/2, 0, 180, "W"), (0, wy/2, 90, "N"), (0, -wy/2, 270, "S")]:
        spawn_twin_unit(f"{name}_{tag}", grp, (dx, dy, 0.0), ang)

build_cake_setup("Small_16shot",  0.100, 0.100, 0.120, 4, 4, 0.0095, -0.355,  0.045,  18.0, mat_cake_blue)
build_cake_setup("Medium_16shot", 0.135, 0.135, 0.150, 4, 4, 0.0122,  0.000, -0.025, -14.0, mat_cake_red)
build_cake_setup("Large_30shot",  0.180, 0.145, 0.165, 6, 5, 0.0108,  0.385,  0.050, -24.0, mat_cake_green)

cam_data = bpy.data.cameras.new("DSLR_Hero")
cam_data.lens = 52.0
cam_data.dof.use_dof = True
cam_data.dof.focus_distance = 1.50
cam_data.dof.aperture_fstop = 2.6
cam_obj = bpy.data.objects.new("DSLR_Hero", cam_data)
scene.collection.objects.link(cam_obj)
cam_obj.location = (0.02, -1.52, 0.42)
cam_target = Vector((0.015, 0.02, 0.065))
cam_obj.rotation_euler = (cam_target - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam_obj

bpy.ops.wm.save_as_mainfile(filepath=str(REPO_ROOT / "renders" / "blender" / "makerworld_01_twin_multisize_lawn.blend"))
scene.render.filepath = OUT_PNG
bpy.ops.render.render(write_still=True)
