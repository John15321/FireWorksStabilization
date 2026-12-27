from pathlib import Path
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
(REPO_ROOT / "renders" / "blender").mkdir(parents=True, exist_ok=True)
import math
import bpy
from mathutils import Vector

RIB_STL = str(REPO_ROOT / "print/twin/twin_rib.stl")
BAR_STL = str(REPO_ROOT / "print/twin/twin_crossbar.stl")
OUT_PNG = str(REPO_ROOT / "renders/makerworld_03_twin_p2s_plate.png")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 64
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
scene.view_settings.exposure = -0.22

world = bpy.data.worlds.new("DeskWorld")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wn.clear()
w_out = wn.new("ShaderNodeOutputWorld")
w_bg = wn.new("ShaderNodeBackground")
w_bg.inputs["Color"].default_value = (0.16, 0.18, 0.21, 1.0)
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
    wave.inputs["Distortion"].default_value = 0.30
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.10
    bump.inputs["Distance"].default_value = 0.0004
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

mat_pei = bpy.data.materials.new("Bambu_Textured_PEI")
mat_pei.use_nodes = True
pnt = mat_pei.node_tree
pbsdf = pnt.nodes.get("Principled BSDF")
pbsdf.inputs["Metallic"].default_value = 0.72
ptc = pnt.nodes.new("ShaderNodeTexCoord")
pvor = pnt.nodes.new("ShaderNodeTexVoronoi")
pvor.inputs["Scale"].default_value = 1800.0
pnoise = pnt.nodes.new("ShaderNodeTexNoise")
pnoise.inputs["Scale"].default_value = 950.0
pnoise.inputs["Detail"].default_value = 10.0
pramp = pnt.nodes.new("ShaderNodeValToRGB")
pramp.color_ramp.elements[0].position = 0.15
pramp.color_ramp.elements[0].color = (0.09, 0.068, 0.025, 1.0)
pramp.color_ramp.elements[1].position = 0.85
pramp.color_ramp.elements[1].color = (0.28, 0.21, 0.085, 1.0)
pr_map = pnt.nodes.new("ShaderNodeMapRange")
pr_map.inputs["To Min"].default_value = 0.26
pr_map.inputs["To Max"].default_value = 0.52
pbump = pnt.nodes.new("ShaderNodeBump")
pbump.inputs["Strength"].default_value = 0.28
pbump.inputs["Distance"].default_value = 0.0008
pnt.links.new(ptc.outputs["Object"], pvor.inputs["Vector"])
pnt.links.new(ptc.outputs["Object"], pnoise.inputs["Vector"])
pnt.links.new(pvor.outputs["Distance"], pramp.inputs["Fac"])
pnt.links.new(pramp.outputs["Color"], pbsdf.inputs["Base Color"])
pnt.links.new(pnoise.outputs["Fac"], pr_map.inputs["Value"])
pnt.links.new(pr_map.outputs["Result"], pbsdf.inputs["Roughness"])
pnt.links.new(pvor.outputs["Distance"], pbump.inputs["Height"])
pnt.links.new(pbump.outputs["Normal"], pbsdf.inputs["Normal"])

mat_desk = bpy.data.materials.new("Dark_Slate_Desk")
mat_desk.use_nodes = True
dnt = mat_desk.node_tree
dbsdf = dnt.nodes.get("Principled BSDF")
dtc = dnt.nodes.new("ShaderNodeTexCoord")
dn1 = dnt.nodes.new("ShaderNodeTexNoise")
dn1.inputs["Scale"].default_value = 6.0
dn1.inputs["Detail"].default_value = 10.0
dn2 = dnt.nodes.new("ShaderNodeTexNoise")
dn2.inputs["Scale"].default_value = 90.0
dn2.inputs["Detail"].default_value = 8.0
dramp = dnt.nodes.new("ShaderNodeValToRGB")
dramp.color_ramp.elements[0].position = 0.25
dramp.color_ramp.elements[0].color = (0.055, 0.060, 0.068, 1.0)
dramp.color_ramp.elements[1].position = 0.78
dramp.color_ramp.elements[1].color = (0.105, 0.112, 0.122, 1.0)
drmap = dnt.nodes.new("ShaderNodeMapRange")
drmap.inputs["To Min"].default_value = 0.48
drmap.inputs["To Max"].default_value = 0.72
dbump = dnt.nodes.new("ShaderNodeBump")
dbump.inputs["Strength"].default_value = 0.07
dbump.inputs["Distance"].default_value = 0.001
dnt.links.new(dtc.outputs["Object"], dn1.inputs["Vector"])
dnt.links.new(dtc.outputs["Object"], dn2.inputs["Vector"])
dnt.links.new(dn1.outputs["Fac"], dramp.inputs["Fac"])
dnt.links.new(dramp.outputs["Color"], dbsdf.inputs["Base Color"])
dnt.links.new(dn1.outputs["Fac"], drmap.inputs["Value"])
dnt.links.new(drmap.outputs["Result"], dbsdf.inputs["Roughness"])
dnt.links.new(dn2.outputs["Fac"], dbump.inputs["Height"])
dnt.links.new(dbump.outputs["Normal"], dbsdf.inputs["Normal"])

mat_silk = bpy.data.materials.new("PEI_Silkscreen")
mat_silk.use_nodes = True
mat_silk.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.85, 0.80, 0.65, 1.0)
mat_silk.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.45

mat_orange = make_fdm_petg_mat("PETG_Orange",   (0.86, 0.14, 0.01, 1.0), roughness=0.24, coat=0.45)
mat_bridge = make_fdm_petg_mat("PETG_Charcoal", (0.045, 0.050, 0.058, 1.0), roughness=0.28, coat=0.35)

bpy.ops.mesh.primitive_plane_add(size=3.0, location=(0.0, 0.0, -0.0022))
bpy.context.active_object.data.materials.append(mat_desk)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -0.0011))
plate = bpy.context.active_object
plate.scale = (0.256, 0.256, 0.0022)
bpy.ops.object.transform_apply(scale=True)
bv = plate.modifiers.new("Bevel", "BEVEL")
bv.width = 0.0008
bv.segments = 2
plate.data.materials.append(mat_pei)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.136, -0.0011))
tab = bpy.context.active_object
tab.scale = (0.076, 0.018, 0.0020)
bpy.ops.object.transform_apply(scale=True)
tab.data.materials.append(mat_pei)

for x_pos in (-0.123, 0.123):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x_pos, 0.0, 0.0001))
    ln = bpy.context.active_object
    ln.scale = (0.001, 0.247, 0.00015)
    bpy.ops.object.transform_apply(scale=True)
    ln.data.materials.append(mat_silk)
for y_pos in (-0.123, 0.123):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, y_pos, 0.0001))
    ln = bpy.context.active_object
    ln.scale = (0.247, 0.001, 0.00015)
    bpy.ops.object.transform_apply(scale=True)
    ln.data.materials.append(mat_silk)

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

for idx, ang in enumerate([0, 90, 180, 270]):
    piv = bpy.data.objects.new(f"RibPivot_{idx}", None)
    scene.collection.objects.link(piv)
    piv.rotation_euler = (0.0, 0.0, math.radians(ang))
    r = src_rib.copy()
    r.data = src_rib.data
    r.hide_render = False
    r.hide_viewport = False
    scene.collection.objects.link(r)
    r.parent = piv
    r.location = (-0.080, -0.098, 0.0)

for dy in [-0.030, -0.010, 0.010, 0.030]:
    b = src_bar.copy()
    b.data = src_bar.data
    b.hide_render = False
    b.hide_viewport = False
    scene.collection.objects.link(b)
    b.location = (0.0, dy, 0.0)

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

add_light("Key",  (-0.35, -0.45, 0.58), (0.0, 0.0, 0.008), 18.0, 0.55, 0.45, (1.0, 0.96, 0.90))
add_light("Fill", ( 0.45, -0.30, 0.48), (0.0, 0.0, 0.008),  7.0, 0.65, 0.45, (0.86, 0.93, 1.0))
add_light("Rim",  ( 0.05,  0.55, 0.40), (0.0, 0.0, 0.008), 11.0, 0.70, 0.30, (1.0, 0.95, 0.88))

cam_data = bpy.data.cameras.new("PlateCam")
cam_data.lens = 54.0
cam_data.dof.use_dof = True
cam_data.dof.focus_distance = 0.54
cam_data.dof.aperture_fstop = 4.5
cam_obj = bpy.data.objects.new("PlateCam", cam_data)
scene.collection.objects.link(cam_obj)
cam_obj.location = (0.05, -0.38, 0.39)
cam_target = Vector((0.0, -0.010, 0.005))
cam_obj.rotation_euler = (cam_target - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam_obj

bpy.ops.wm.save_as_mainfile(filepath=str(REPO_ROOT / "renders" / "blender" / "makerworld_03_twin_p2s_plate.blend"))
scene.render.filepath = OUT_PNG
bpy.ops.render.render(write_still=True)
