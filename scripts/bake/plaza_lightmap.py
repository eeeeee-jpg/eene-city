"""
광장 라이트맵 굽기. plaza_graybox.py → plaza_texture.py 다음에 실행한다.

직사광(태양)은 웹에서 실시간으로 그리니 라이트맵에는 넣지 않는다. 라이트맵 = 하늘빛 + 태양 반사광.
  1) 태양 끄고 하늘만: DIRECT + INDIRECT  → 하늘빛과 그 반사
  2) 하늘 끄고 태양만: INDIRECT           → 태양 반사광(GI)
  둘을 더해 PNG로 쓴다. pnpm lightmap 이 KTX2로 바꿔 public/models/plaza/에 둔다.

UV: 두 번째 UV 'Lightmap'에 모든 대상을 한 장으로 펼친다. glTF에서 TEXCOORD_1 → three uv1.
값은 ENCODE로 나눠 8비트에 담는다. 웹은 lightMapIntensity = ENCODE * π 로 되돌린다
(Cycles 색 없는 DIFFUSE 굽기 값은 흰 면의 반사 휘도, three lightMap은 조도라 π배).
"""

import os
import time

import bpy
import numpy as np

ENCODE = 2.0  # src/spaces/plaza/PlazaScene.tsx LIGHTMAP_ENCODE 와 같아야 한다

# 공간별 설정. 다른 공간은 exec 전에 CFG를 정의해 덮는다 (plaza-ref: 아래 REF 참고)
CFG = {
    "name": "plaza",
    # 바닥만 굽는다. 건물 외벽은 키트 모듈 인스턴스라 고유 UV가 없고, 속 상자와 지붕은 안 보인다
    "collections": ("ground", "interiors"),  # interiors: 1층 앞방 껍데기 (rooms.py). 천장등 빛이 같이 구워진다
    "skip": ("sea", "paint", "rail", "fur_"),  # 바다는 셰이더로. 차선과 레일은 얇아서 뺀다. 가구는 인스턴스라 못 굽는다
    "size": 4096,
    "samples": 256,
    # src/data/environment.ts DUSK.skyIntensity. HDRI 하늘이라 웹과 같은 세기로 굽는다
    "sky_strength": 0.35,
    # Blender 물리 하늘(Nishita)처럼 웹과 단위가 다른 하늘은 세기를 맞출 수 없어
    # 하늘빛 평균을 이 값으로 맞춘다. None이면 그대로
    "sky_mean": None,
} | globals().get("CFG", {})
# plaza-ref: CFG = {"name": "plaza-ref", "collections": ("ground", "plaza", "buildings", "interiors"),
#                   "skip": ("sea", "desert", "fur_"), "sky_strength": 1.0, "sky_mean": 0.12,
#                   "size": 1024, "samples": 64}
SKY_STRENGTH = CFG["sky_strength"]
SIZE = CFG["size"]
SAMPLES = CFG["samples"]
OUT = rf"C:\Users\user\Documents\GitHub\eene-city\assets-src\lightmap\{CFG['name']}_lightmap.png"
COLLECTIONS = CFG["collections"]
SKIP = CFG["skip"]

scene = bpy.context.scene
targets = [
    o for n in COLLECTIONS if n in bpy.data.collections for o in bpy.data.collections[n].objects
    if o.type == "MESH" and not any(s in o.name for s in SKIP)
]

# ---- 안 보이는 밑면 지우기 ----
# 바닥·건물 상자의 아랫면은 아무도 못 본다. 남겨 두면 라이트맵 절반을 검은 면이 먹는다
import bmesh  # noqa: E402

for o in targets:
    if o.name.startswith("room_"):  # 실내는 천장과 선반 밑면이 보인다
        continue
    bm = bmesh.new()
    bm.from_mesh(o.data)
    down = [f for f in bm.faces if f.normal.z < -0.9]
    bmesh.ops.delete(bm, geom=down, context="FACES_ONLY")
    bm.to_mesh(o.data)
    bm.free()

# ---- UV ----
for o in targets:
    uvs = o.data.uv_layers
    if "Lightmap" not in uvs:
        uvs.new(name="Lightmap")
    uvs["Lightmap"].active = True  # 굽기는 활성 UV에 쓴다
    uvs[0].active_render = True  # 내보낼 때 TEXCOORD_0은 텍스처 UV
bpy.ops.object.select_all(action="DESELECT")
for o in targets:
    o.select_set(True)
bpy.context.view_layer.objects.active = targets[0]
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
# 여러 오브젝트를 한 번에 펼치면 면적 비례로 한 장에 담긴다
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.004, area_weight=0.0, scale_to_bounds=False)
# smart_project는 오브젝트마다 따로 채워 서로 겹친다(법정에서 벽판에 남의 그림자가 찍혔다). 전부 한 번에 다시 채운다
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.pack_islands(margin=0.004, rotate=False, shape_method="AABB")
bpy.ops.object.mode_set(mode="OBJECT")

# ---- 굽기 대상 이미지 ----
img = bpy.data.images.get("plaza_lightmap") or bpy.data.images.new("plaza_lightmap", SIZE, SIZE, float_buffer=True)
img.scale(SIZE, SIZE)
mats = {s.material for o in targets for s in o.material_slots if s.material}
nodes = []
for m in mats:
    n = m.node_tree.nodes.new("ShaderNodeTexImage")
    n.image = img
    m.node_tree.nodes.active = n
    nodes.append((m, n))

try:
    scene.render.engine = "CYCLES"
except TypeError:
    pass
scene.cycles.samples = SAMPLES
# GPU(OptiX)로 굽는다. 없으면 CPU
prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    scene.cycles.device = "GPU" if any(d.use for d in prefs.devices) else "CPU"
except TypeError:
    scene.cycles.device = "CPU"
bake = scene.render.bake
bake.margin = 8
bake.use_clear = True

sun = bpy.data.objects["sun"]
bg = next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND")
sky_strength = bg.inputs["Strength"].default_value


def bake_pass(pass_filter):
    t = time.time()
    bpy.ops.object.bake(type="DIFFUSE", pass_filter=pass_filter, use_clear=True)
    px = np.empty(SIZE * SIZE * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    print("  bake", sorted(pass_filter), round(time.time() - t, 1), "s")
    return px.reshape(SIZE, SIZE, 4)


try:
    sun.hide_render = True
    bg.inputs["Strength"].default_value = SKY_STRENGTH
    sky = bake_pass({"DIRECT", "INDIRECT"})
    sun.hide_render = False
    bg.inputs["Strength"].default_value = 0.0
    bounce = bake_pass({"INDIRECT"})
finally:
    sun.hide_render = False
    bg.inputs["Strength"].default_value = sky_strength
    for m, n in nodes:
        m.node_tree.nodes.remove(n)

if CFG["sky_mean"]:
    lit = sky[..., :3].max(axis=2) > 1e-4  # 안 보이는 검은 면은 평균에서 뺀다
    sky[..., :3] *= CFG["sky_mean"] / sky[..., :3][lit].mean()
lm = sky[..., :3] + bounce[..., :3]
# shortcut: 샘플 노이즈를 3x3 가우시안으로만 누른다. 섬 경계는 margin 8px이 받아 준다. 얼룩이 보이면 OIDN 디노이즈로
k = np.array([1, 2, 1], np.float32) / 4
for ax in (0, 1):
    lm = sum(w * np.roll(lm, d, axis=ax) for w, d in zip(k, (-1, 0, 1)))
print("lightmap mean", lm.mean(axis=(0, 1)).round(3), "p99", np.percentile(lm, 99).round(3))
enc = np.clip(lm / ENCODE, 0, 1) ** (1 / 2.2)  # 8비트 정밀도를 어두운 쪽에 쓴다. 웹은 sRGB로 읽는다
out = np.concatenate([enc, np.ones((SIZE, SIZE, 1), np.float32)], axis=2)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
png = bpy.data.images.get("plaza_lightmap_png") or bpy.data.images.new("plaza_lightmap_png", SIZE, SIZE)
png.scale(SIZE, SIZE)
png.colorspace_settings.name = "Non-Color"  # 감마는 위에서 직접 걸었다
png.pixels.foreach_set(out.ravel())
png.filepath_raw = OUT
png.file_format = "PNG"
png.save()
print("saved", OUT)
