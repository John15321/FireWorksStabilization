from pathlib import Path
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
(REPO_ROOT / "renders" / "blender").mkdir(parents=True, exist_ok=True)
import math
import bpy
from mathutils import Vector

RIB_STL = str(REPO_ROOT / "print/twin/twin_rib.stl")
BAR_STL = str(REPO_ROOT / "print/twin/twin_crossbar.stl")
OUT_PNG = str(REPO_ROOT / "renders/makerworld_02_twin_workbench_detail.png")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 72
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.015
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.render.resolution_x = 1600
scene.render.resolution_y = 1200
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
try:
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
scene.view_settings.exposure = -0.20

world = bpy.data.worlds.new("WorkshopWorld")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wn.clear()
w_out = wn.new("ShaderNodeOutputWorld")
w_bg = wn.new("ShaderNodeBackground")
w_bg.inputs["Color"].default_value = (0.18, 0.19, 0.22, 1.0)
w_bg.inputs["Strength"].default_value = 0.22
world.node_tree.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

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
    wave.inputs["Distortion"].default_value = 0.35
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.11
    bump.inputs["Distance"].default_value = 0.0004
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

mat_bench = bpy.data.materials.new("Honed_Concrete_Bench")
mat_bench.use_nodes = True
bnt = mat_bench.node_tree
bbsdf = bnt.nodes.get("Principled BSDF")
btc = bnt.nodes.new("ShaderNodeTexCoord")
bn1 = bnt.nodes.new("ShaderNodeTexNoise")
bn1.inputs["Scale"].default_value = 5.5
bn1.inputs["Detail"].default_value = 12.0
bn1.inputs["Roughness"].default_value = 0.68
bn2 = bnt.nodes.new("ShaderNodeTexNoise")
bn2.inputs["Scale"].default_value = 85.0
bn2.inputs["Detail"].default_value = 10.0
bramp = bnt.nodes.new("ShaderNodeValToRGB")
bramp.color_ramp.elements[0].position = 0.25
bramp.color_ramp.elements[0].color = (0.19, 0.195, 0.205, 1.0)
bramp.color_ramp.elements[1].position = 0.78
bramp.color_ramp.elements[1].color = (0.31, 0.315, 0.325, 1.0)
brmap = bnt.nodes.new("ShaderNodeMapRange")
brmap.inputs["To Min"].default_value = 0.42
brmap.inputs["To Max"].default_value = 0.68
bbump = bnt.nodes.new("ShaderNodeBump")
bbump.inputs["Strength"].default_value = 0.09
bbump.inputs["Distance"].default_value = 0.0015
bnt.links.new(btc.outputs["Object"], bn1.inputs["Vector"])
bnt.links.new(btc.outputs["Object"], bn2.inputs["Vector"])
bnt.links.new(bn1.outputs["Fac"], bramp.inputs["Fac"])
bnt.links.new(bramp.outputs["Color"], bbsdf.inputs["Base Color"])
bnt.links.new(bn1.outputs["Fac"], brmap.inputs["Value"])
bnt.links.new(brmap.outputs["Result"], bbsdf.inputs["Roughness"])
bnt.links.new(bn2.outputs["Fac"], bbump.inputs["Height"])
bnt.links.new(bbump.outputs["Normal"], bbsdf.inputs["Normal"])

mat_orange = make_fdm_petg_mat("PETG_Orange",   (0.86, 0.14, 0.01, 1.0), roughness=0.24, coat=0.45)
mat_bridge = make_fdm_petg_mat("PETG_Charcoal", (0.045, 0.050, 0.058, 1.0), roughness=0.28, coat=0.35)

bpy.ops.mesh.primitive_plane_add(size=3.0, location=(0.0, 0.0, 0.0))
bpy.context.active_object.data.materials.append(mat_bench)

mat_wall = bpy.data.materials.new("Workshop_Wall")
mat_wall.use_nodes = True
mat_wall.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.08, 0.09, 0.11, 1.0)
mat_wall.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.90
bpy.ops.mesh.primitive_plane_add(size=4.0, location=(0.0, 0.85, 0.5), rotation=(math.radians(90.0), 0.0, 0.0))
bpy.context.active_object.data.materials.append(mat_wall)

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

# 1) LEFT HERO: Fully assembled Bridged Twin-Rib standing flush on its 6 short 8 mm sharp spikes (Z = 0.008!)
root = bpy.data.objects.new("Assembled_Twin", None)
scene.collection.objects.link(root)
root.location = (-0.078, 0.008, 0.008)
root.rotation_euler = (0.0, 0.0, math.radians(-30.0))

for tag, y_off in [("L", -0.018), ("R", 0.028)]:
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

ub_h = bpy.data.objects.new("UB_H", None)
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

# 2) RIGHT: Print-flat orange rib + 2 self-tightening tapered charcoal dovetail bridges
r_flat = src_rib.copy()
r_flat.data = src_rib.data
r_flat.hide_render = False
r_flat.hide_viewport = False
scene.collection.objects.link(r_flat)
r_flat.location = (0.092, 0.048, 0.0)
r_flat.rotation_euler = (0.0, 0.0, math.radians(150.0))

for bx, by, bang in [(0.055, -0.048, 16.0), (0.088, -0.082, -10.0)]:
    b_flat = src_bar.copy()
    b_flat.data = src_bar.data
    b_flat.hide_render = False
    b_flat.hide_viewport = False
    scene.collection.objects.link(b_flat)
    b_flat.location = (bx, by, 0.0)
    b_flat.rotation_euler = (0.0, 0.0, math.radians(bang))

def add_light(name, loc, target, energy, sx, sy, color):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

add_light("WindowKey", (-0.55, -0.45, 0.45), (0.01, 0.0, 0.03), 18.0, 0.65, 0.55, (1.0, 0.96, 0.90))
add_light("CoolFill",  ( 0.60, -0.30, 0.48), (0.01, 0.0, 0.03),  6.5, 0.55, 0.40, (0.86, 0.93, 1.0))
add_light("BackRim",   ( 0.08,  0.55, 0.36), (0.01, 0.0, 0.04), 11.0, 0.60, 0.25, (1.0, 0.94, 0.86))

cam_data = bpy.data.cameras.new("WorkbenchCam")
cam_data.lens = 64.0
cam_data.dof.use_dof = True
cam_data.dof.focus_distance = 0.47
cam_data.dof.aperture_fstop = 4.0
cam_obj = bpy.data.objects.new("WorkbenchCam", cam_data)
scene.collection.objects.link(cam_obj)
cam_obj.location = (0.015, -0.46, 0.20)
cam_target = Vector((0.010, 0.002, 0.032))
cam_obj.rotation_euler = (cam_target - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam_obj

bpy.ops.wm.save_as_mainfile(filepath=str(REPO_ROOT / "renders" / "blender" / "makerworld_02_twin_workbench_detail.blend"))
scene.render.filepath = OUT_PNG
bpy.ops.render.render(write_still=True)
