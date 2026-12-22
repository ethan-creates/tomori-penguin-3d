import bpy, sys
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
D_HEAD = float(args[0]) if len(args) > 0 else 0.035
Z0 = float(args[1]) if len(args) > 1 else 0.55
K = float(args[2]) if len(args) > 2 else 0.12
OUT = args[3] if len(args) > 3 else "E:/projects/tomori-penguin-web/tomori_penguin_pm_short.blend"

# 1) move head meshes down (their vertices are bound to the head bones)
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('SMD/') and not o.name.startswith('SMD/body'):
        for v in o.data.vertices:
            v.co.z -= D_HEAD
        o.data.update()
        print("MOVED_MESH", o.name, "by", -D_HEAD)

# 2) collapse the penguin body's neck column (z > Z0) toward shoulder height
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('SMD/body')][0]
n = 0
for v in body.data.vertices:
    if v.co.z > Z0:
        v.co.z = Z0 + (v.co.z - Z0) * K
        n += 1
body.data.update()
print("COLLAPSED_VERTS", n, "top now", round(max(v.co.z for v in body.data.vertices), 4))

# 3) move head bone subtree rest down by the same amount (so the rotation pivot follows the head)
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
head_name = 'ValveBiped.Bip01_Head1'
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
root = arm.data.edit_bones[head_name]
sub = [root]
stack = list(root.children)
while stack:
    b = stack.pop(); sub.append(b); stack.extend(b.children)
for eb in sub:
    eb.head = eb.head + Vector((0, 0, -D_HEAD))
    eb.tail = eb.tail + Vector((0, 0, -D_HEAD))
print("MOVED_BONES", len(sub))
bpy.ops.object.mode_set(mode='OBJECT')

# clear any leftover pose so saved file is in rest pose
if arm.animation_data:
    arm.animation_data.action = None
for pb in arm.pose.bones:
    pb.matrix_basis.identity()
bpy.context.scene.frame_set(0)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
