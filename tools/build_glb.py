import bpy, bmesh, os, json, struct, time

OUT_DIR = "E:/projects/tomori-penguin-web"
GLB_RAW = OUT_DIR + "/tomori_penguin_raw.glb"
GLB_FINAL = OUT_DIR + "/tomori_penguin.glb"
GLB_FINAL = os.environ.get("OUT_GLB", GLB_FINAL)

# --- 1. strip outline hull faces ---
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    me = o.data
    idx = [i for i, m in enumerate(me.materials) if m and m.name in ('OH_Outline_Material', 'outline_off')]
    if idx:
        bm = bmesh.new(); bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        kill = [f for f in bm.faces if f.material_index in idx]
        bmesh.ops.delete(bm, geom=kill, context='FACES')
        bm.to_mesh(me); bm.free()
        print("outline faces removed from", o.name, len(kill))

# --- 2. drop helper empties ---
for o in list(bpy.data.objects):
    if o.type == 'EMPTY':
        bpy.data.objects.remove(o, do_unlink=True)

# --- 3. single-slot actions for chosen animations ---
src = bpy.data.actions['f_anm.mdl']
wanted = [
    ('idle_01', '@idle_all_01'),
    ('idle_02', '@idle_all_02'),
    ('idle_angry', '@idle_all_angry'),
    ('idle_scared', '@idle_all_scared'),
    ('walk', 'a_WalkN'),
    ('run', 'a_RunN'),
    ('jump', '@jump_passive'),
    ('sit', '@sit'),
    ('wave', '@gesture_wave_original'),
    ('bow', '@gesture_bow_original'),
    ('salute', '@gesture_salute_original'),
    ('agree', '@gesture_agree_original'),
]
sheet = {s.name_display: s for s in src.slots}
for act in list(bpy.data.actions):
    if act != src:
        bpy.data.actions.remove(act)
made = []
for newname, slotname in wanted:
    if slotname not in sheet:
        print("MISSING SLOT", slotname); continue
    t = time.time()
    b = src.copy()
    sl = {s.name_display: s for s in b.slots}[slotname]
    for other in list(b.slots):
        if other != sl:
            b.slots.remove(other)
    b.name = newname
    made.append(newname)
    print("ACTION", newname, "<-", slotname, "range", tuple(b.frame_range), "in %.1fs" % (time.time() - t))
bpy.data.actions.remove(src)

# --- 4. export GLB ---
scene = bpy.context.scene
scene.render.fps = 30
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
if arm.animation_data:
    arm.animation_data.action = None

res = bpy.ops.export_scene.gltf(
    filepath=GLB_RAW,
    export_format='GLB',
    export_animations=True,
    export_animation_mode='ACTIONS',
    export_force_sampling=True,
    export_frame_range=False,
    export_optimize_animation_size=True,
    export_anim_slide_to_zero=True,
    export_skins=True,
    export_materials='EXPORT',
    export_image_format='AUTO',
    export_yup=True,
)
print("EXPORT", res, os.path.getsize(GLB_RAW) // 1024, "KB")

# --- 5. post-process GLB: alphaMode MASK for cutout materials; report ---
data = open(GLB_RAW, 'rb').read()
magic, ver, length = struct.unpack('<4sII', data[:12])
off = 12
chunks = []
while off < length:
    clen, ctype = struct.unpack('<I4s', data[off:off+8])
    chunks.append((ctype, data[off+8:off+8+clen]))
    off += 8 + clen
js = json.loads(chunks[0][1].decode('utf-8'))
MASK_MATS = {'face', 'eyes', 'body_alphatest'}
for m in js.get('materials', []):
    nm = m.get('name', '')
    base = nm.split('.')[0]
    if base in MASK_MATS or nm in MASK_MATS:
        m['alphaMode'] = 'MASK'
        m['alphaCutoff'] = 0.5
    print("GLTFMAT", nm, m.get('alphaMode', 'OPAQUE'), 'doubleSided=', m.get('doubleSided', False))
print("ANIMATIONS", len(js.get('animations', [])))
for a in js.get('animations', []):
    print("  ANIM", a.get('name'), "channels", len(a.get('channels', [])), "samplers", len(a.get('samplers', [])))
print("MESHES", [(m.get('name'), len(m.get('primitives', []))) for m in js.get('meshes', [])])
print("IMAGES", len(js.get('images', [])), [i.get('mimeType') for i in js.get('images', [])])
print("NODES", len(js.get('nodes', [])), "SKINS", len(js.get('skins', [])))

new_js = json.dumps(js, separators=(',', ':')).encode('utf-8')
pad = (4 - len(new_js) % 4) % 4
new_js += b' ' * pad
out = struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(new_js) + 8 + len(chunks[1][1]))
out += struct.pack('<I4s', len(new_js), b'JSON') + new_js
out += struct.pack('<I4s', len(chunks[1][1]), b'BIN\x00') + chunks[1][1]
open(GLB_FINAL, 'wb').write(out)
print("WROTE", GLB_FINAL, len(out) // 1024, "KB")
