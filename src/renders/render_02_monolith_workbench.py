"""
Blender 4.3 Cycles photorealistic showcase render 02:
Honed concrete workbench close-up showing two Side-Printed Continuous-Fiber
Bio-Organic Monolith units:
  - Left (Bio-Emerald PETG, upright on its 8 needle tips): showcases the 5 split
    45-deg mitered bio-feather vibration-damping tongues, in-plane root gussets,
    sweeping hollow concave bio-arch, and sculpted 3-cell trabecular side wall.
  - Right (Safety Orange PETG, resting flat on its side in exact zero-support
    Z=64 mm print orientation): showcases the continuous XY filament flow,
    8 alternating 14 mm needle darts, 45-deg vaulted top trabecular wall, and
    self-supporting vertical bio-leaf cutouts.
"""
from pathlib import Path
import math
import bpy
from mathutils import Vector

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
(REPO_ROOT / "renders" / "blender").mkdir(parents=True, exist_ok=True)

UPRIGHT_STL = str(REPO_ROOT / "print" / "bio_monolith_upright.stl")
SIDE_STL = str(REPO_ROOT / "print" / "bio_monolith.stl")
OUT_PNG = str(REPO_ROOT / "renders" / "makerworld_02_monolith_workbench_detail.png")
OUT_BLEND = str(REPO_ROOT / "renders" / "blender" / "makerworld_02_monolith_workbench_detail.blend")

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
scene.view_settings.exposure = -0.26

world = bpy.data.worlds.new("WorkshopWorld")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wn.clear()
w_out = wn.new("ShaderNodeOutputWorld")
w_bg = wn.new("ShaderNodeBackground")
w_bg.inputs["Color"].default_value = (0.18, 0.19, 0.22, 1.0)
w_bg.inputs["Strength"].default_value = 0.24
world.node_tree.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])


def make_fdm_petg_mat(name, base_rgba, roughness=0.24, coat=0.45, layer_tilt_deg=0.0):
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
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Rotation"].default_value = (0.0, math.radians(layer_tilt_deg), 0.0)
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = 600.0
    wave.inputs["Distortion"].default_value = 0.30
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.10
    bump.inputs["Distance"].default_value = 0.0004
    nt.links.new(tc.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], wave.inputs["Vector"])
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

mat_emerald = make_fdm_petg_mat("PETG_BioEmerald", (0.010, 0.27, 0.13, 1.0), roughness=0.25, coat=0.40, layer_tilt_deg=90.0)
mat_orange = make_fdm_petg_mat("PETG_SafetyOrange", (0.82, 0.125, 0.008, 1.0), roughness=0.25, coat=0.42, layer_tilt_deg=0.0)

bpy.ops.mesh.primitive_plane_add(size=3.0, location=(0.0, 0.0, 0.0))
bpy.context.active_object.data.materials.append(mat_bench)

mat_wall = bpy.data.materials.new("Workshop_Wall")
mat_wall.use_nodes = True
mat_wall.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.08, 0.09, 0.11, 1.0)
mat_wall.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.90
bpy.ops.mesh.primitive_plane_add(size=4.0, location=(0.0, 0.85, 0.5), rotation=(math.radians(90.0), 0.0, 0.0))
bpy.context.active_object.data.materials.append(mat_wall)

# 1) LEFT HERO: Bio-Emerald Monolith standing upright on its 8 needle tips (Z = +0.014 m)
#    Yaw +142 deg aims the 5 split 45-deg mitered tongues & root gussets forward-right toward camera
#    while keeping the sweeping concave bio-arch and 3 trabecular cells in crisp 3/4 profile!
bpy.ops.wm.stl_import(filepath=UPRIGHT_STL, global_scale=0.001)
mono_left = bpy.context.active_object
mono_left.name = "Monolith_Upright_Emerald"
mono_left.data.materials.append(mat_emerald)
mono_left.location = (-0.068, -0.008, 0.014)
mono_left.rotation_euler = (0.0, 0.0, math.radians(142.0))

# 2) RIGHT HERO: Safety Orange Monolith lying FLAT ON ITS SIDE (exact Z=0..64 mm 0-support print pose!)
#    Rotated so all 8 alternating 14 mm needle darts, 3 trabecular cells & concave bio-arch face camera
bpy.ops.wm.stl_import(filepath=SIDE_STL, global_scale=0.001)
mono_right = bpy.context.active_object
mono_right.name = "Monolith_SidePrint_Orange"
mono_right.data.materials.append(mat_orange)
mono_right.location = (0.068, -0.024, 0.0)
mono_right.rotation_euler = (0.0, 0.0, math.radians(-18.0))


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


add_light("WindowKey", (-0.55, -0.48, 0.48), (0.01, 0.0, 0.04), 20.0, 0.65, 0.55, (1.0, 0.96, 0.90))
add_light("CoolFill",  ( 0.62, -0.35, 0.50), (0.01, 0.0, 0.04),  7.5, 0.55, 0.42, (0.86, 0.93, 1.0))
add_light("BackRim",   ( 0.08,  0.58, 0.40), (0.01, 0.0, 0.05), 13.0, 0.65, 0.28, (1.0, 0.94, 0.86))

cam_data = bpy.data.cameras.new("WorkbenchCam")
cam_data.lens = 54.0
cam_data.dof.use_dof = True
cam_data.dof.focus_distance = 0.58
cam_data.dof.aperture_fstop = 5.6
cam_obj = bpy.data.objects.new("WorkbenchCam", cam_data)
scene.collection.objects.link(cam_obj)
cam_obj.location = (0.015, -0.56, 0.25)
cam_target = Vector((0.012, 0.008, 0.044))
cam_obj.rotation_euler = (cam_target - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam_obj

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
scene.render.filepath = OUT_PNG
bpy.ops.render.render(write_still=True)
