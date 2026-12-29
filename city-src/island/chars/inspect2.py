# One-off probe of the CC0 sources for chars2.py: bones, sizes, clip ranges, native gait speeds, a quick look render.
import bpy, os, sys, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, 'cc0_src')
OUT = sys.argv[sys.argv.index('--') + 1]
UBC = os.path.join(SRC, 'ubc', 'Universal Base Characters[Standard]')
HERO = os.path.join(UBC, 'Base Characters', 'Godot - UE', 'Superhero_Male_FullBody.gltf')
UAL = os.path.join(SRC, 'ual', 'Universal Animation Library[Standard]', 'Unreal-Godot', 'UAL1_Standard.glb')
DOG = os.path.join(SRC, 'polypizza_shiba', 'ShibaInu.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 60


def imp(p):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p); return [o for o in bpy.data.objects if o not in before]


def bbox(objs):
    dg = bpy.context.evaluated_depsgraph_get(); lo = Vector((9, 9, 9)); hi = -lo
    for o in objs:
        if o.type != 'MESH': continue
        e = o.evaluated_get(dg); m = e.to_mesh()
        for v in m.vertices:
            w = o.matrix_world @ v.co; lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
        e.to_mesh_clear()
    return lo, hi


def gait(arm, act, feet):
    ad = arm.animation_data or arm.animation_data_create(); ad.action = act
    if ad.action_slot is None and len(act.slots): ad.action_slot = act.slots[0]
    f0, f1 = map(int, act.frame_range); P = {f: [] for f in feet}; pz = []
    for fr in range(f0, f1 + 1):
        sc.frame_set(fr)
        for f in feet: P[f].append(arm.matrix_world @ arm.pose.bones[f].head)
        pz.append((arm.matrix_world @ arm.pose.bones[arm.pose.bones[0].name].head).z)
    out = []
    for f in feet:
        S = P[f]; z0 = min(p.z for p in S)
        v = [(S[i + 1] - S[i - 1]).length * sc.render.fps / 2 for i in range(1, len(S) - 1) if S[i].z < z0 + 0.01]
        v.sort(); out.append((f, len(v), round(v[len(v) // 2], 3) if v else None, round(v[0], 3) if v else None, round(v[-1], 3) if v else None))
    return f0, f1, round((f1 - f0) / sc.render.fps, 3), out, round(min(pz), 3), round(max(pz), 3)


h = imp(HERO); arm = next(o for o in h if o.type == 'ARMATURE')
print('REPORT hero objs', [(o.name, o.type, o.parent.name if o.parent else None, [m.name for m in o.data.materials] if o.type == 'MESH' else '', len(o.data.vertices) if o.type == 'MESH' else '') for o in h])
lo, hi = bbox(h); print('REPORT hero bbox', lo, hi, 'arm scale', arm.scale, arm.rotation_euler)
for b in ('root', 'pelvis', 'spine_01', 'spine_03', 'neck_01', 'Head', 'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r', 'thigh_r', 'calf_r', 'foot_r', 'ball_r'):
    bb = arm.data.bones[b]; print('REPORT bone', b, tuple(round(x, 3) for x in arm.matrix_world @ bb.head_local), tuple(round(x, 3) for x in arm.matrix_world @ bb.tail_local))
u = imp(UAL); uarm = next(o for o in u if o.type == 'ARMATURE')
print('REPORT ual bbox', bbox(u), 'acts', len(bpy.data.actions))
for a in bpy.data.actions:
    if any(k in a.name for k in ('Walk', 'Jog', 'Sprint', 'Jump', 'Sit', 'Driv', 'Idle_Loop', 'Crouch_Idle', 'Interact')):
        print('REPORT clip', a.name, gait(arm, a, ['foot_l', 'foot_r', 'ball_l', 'ball_r']))
d = imp(DOG); darm = next(o for o in d if o.type == 'ARMATURE')
print('REPORT dog objs', [(o.name, o.type, tuple(round(x, 3) for x in o.scale), [m.name for m in o.data.materials] if o.type == 'MESH' else '') for o in d])
print('REPORT dog bbox', bbox(d))
for b in darm.data.bones:
    print('REPORT dbone', b.name, b.parent.name if b.parent else None, b.use_deform, tuple(round(x, 3) for x in darm.matrix_world @ b.head_local), tuple(round(x, 3) for x in darm.matrix_world @ b.tail_local))
for a in bpy.data.actions:
    if a.name.startswith(('Walk', 'Idle', 'Gallop')) and '|' not in a.name and 'Armature' not in a.name or a.name.startswith('AnimalArmature|Walk'):
        try: print('REPORT dclip', a.name, gait(darm, a, ['FF.L', 'FF.R', 'FFB.L', 'FFB.R']))
        except Exception as e: print('REPORT dclip err', a.name, e)
# quick look
for o in u: o.hide_render = True
d0 = d[0]
for o in d:
    if o.parent is None: o.location.x += 1.2
sc.frame_set(1)
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'MATERIAL'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.6; cam.location = (0.9, -6, 1.0); cam.rotation_euler = (math.radians(90), 0, 0)
sc.render.resolution_x, sc.render.resolution_y = 900, 900; sc.render.filepath = os.path.join(OUT, '_inspect2.png')
bpy.ops.render.render(write_still=True); print('REPORT render', sc.render.filepath)
