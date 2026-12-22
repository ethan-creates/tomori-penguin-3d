import bpy, sys, time, os, addon_utils
from mathutils import Quaternion

addon_utils.enable("SourceIO", default_set=True, persistent=True)

# --- monkeypatch: apply delta animation d.a_proportions to every base animation ---
import SourceIO.library.models.mdl.load_animations as la
import SourceIO.blender_bindings.models.common as common

orig = la.load_all_animations
def patched(mdl, buffer_, cm, model_path=None):
    anims = orig(mdl, buffer_, cm, model_path)
    delta = None
    for _, lst in anims.items():
        for a in lst:
            if a.name == 'd.a_proportions':
                delta = a
    if delta is not None:
        dpos = {k: tuple(float(x) for x in v[0]['pos']) for k, v in delta.frames.items()}
        drot = {k: tuple(float(x) for x in v[0]['rot']) for k, v in delta.frames.items()}
        n_applied = 0
        for _, lst in anims.items():
            for a in lst:
                if a.is_delta:
                    continue
                for k, frames in a.frames.items():
                    if k not in dpos:
                        continue
                    dp = dpos[k]; dq = drot[k]
                    identity = abs(dq[3] - 1) < 1e-6 and abs(dq[0]) < 1e-6 and abs(dq[1]) < 1e-6 and abs(dq[2]) < 1e-6
                    q2 = Quaternion((dq[3], dq[0], dq[1], dq[2]))
                    for i in range(len(frames)):
                        p = frames[i]['pos']
                        frames[i]['pos'] = (p[0] + dp[0], p[1] + dp[1], p[2] + dp[2])
                        if not identity:
                            x1, y1, z1, w1 = frames[i]['rot']
                            q = Quaternion((w1, x1, y1, z1)) @ q2
                            frames[i]['rot'] = (q.x, q.y, q.z, q.w)
                    n_applied += 1
        print("DELTA_APPLIED bones:", n_applied)
    return anims

la.load_all_animations = patched
common.load_all_animations = patched

addon = "E:/SteamLibrary/steamapps/common/GarrysMod/garrysmod/addons/tomori_penguin"
mdl = addon + "/models/edward/tomori_penguin/pm/tomori_penguin_pm.mdl"

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.actions, bpy.data.armatures):
    for x in list(blk):
        blk.remove(x)

t0 = time.time()
r = bpy.ops.sourceio.mdl(
    filepath=mdl,
    directory=os.path.dirname(mdl),
    files=[{"name": os.path.basename(mdl)}],
    import_animations=True,
    import_include_animations=True,
    import_textures=True,
    discover_resources=True,
    create_flex_drivers=False,
    load_refpose=False,
)
print("IMPORT_RESULT", r, "secs=%.1f" % (time.time() - t0))
print("N_ACTIONS", len(bpy.data.actions))
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
act = bpy.data.actions['f_anm.mdl']
sl = [s for s in act.slots if s.name_display == '@idle_all_01'][0]
arm.animation_data.action = act
arm.animation_data.action_slot = sl
bpy.context.scene.frame_set(5)
bpy.context.view_layer.update()
for bn in ['ValveBiped.Bip01_Pelvis', 'ValveBiped.Bip01_Head1', 'ValveBiped.Bip01_L_Foot']:
    pb = arm.pose.bones.get(bn)
    print("POSE", bn, tuple(round(v, 3) for v in (arm.matrix_world @ pb.head)))
arm.animation_data.action = None
out = "E:/projects/tomori-penguin-web/tomori_penguin_pm_raw.blend"
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SAVED", out)
