"""
법정 라이트맵. court.py 다음에 court.blend에서 실행한다.
다른 실내도 같이 쓴다: exec(open(이 파일).read(), {"NAME": "cinema"}) — 컬렉션과 결과 파일 이름이 NAME을 따른다.
실내라 해도 하늘도 없다. 빛은 보이지 않는 천장 면광원과 벽등뿐이라 한 번에 굽는다.
인코딩은 plaza_lightmap.py와 같다 (ENCODE로 나눠 감마 2.2). 웹의 Lightmap 컴포넌트를 같이 쓴다.
결과: assets-src/lightmap/<NAME>_lightmap.png
"""

import os
import time

import bpy
import numpy as np

ENCODE = 2.0
SIZE, SAMPLES = 4096, 256  # 2048은 벽판 한 칸이 20픽셀이라 그림자가 계단졌다
NAME = globals().get("NAME", "court")
OUT = rf"C:\Users\user\Documents\GitHub\eene-city\assets-src\lightmap\{NAME}_lightmap.png"

scene = bpy.context.scene
targets = [o for o in bpy.data.collections[NAME].objects if o.type == "MESH" and "plate" not in o.name]
for o in targets:
    uvs = o.data.uv_layers
    if "Lightmap" not in uvs:
        uvs.new(name="Lightmap")
    uvs["Lightmap"].active = True
    uvs[0].active_render = True
bpy.ops.object.select_all(action="DESELECT")
for o in targets:
    o.select_set(True)
bpy.context.view_layer.objects.active = targets[0]
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.002, area_weight=0.0, scale_to_bounds=False)
# smart_project는 오브젝트마다 따로 채워서 서로 겹친다(벽판에 남의 그림자가 찍혔다). 전부 한 번에 다시 채운다
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.pack_islands(margin=0.002, rotate=False, shape_method="AABB")
bpy.ops.object.mode_set(mode="OBJECT")

img = bpy.data.images.get(f"{NAME}_lightmap") or bpy.data.images.new(f"{NAME}_lightmap", SIZE, SIZE, float_buffer=True)
nodes = []
for m in {s.material for o in targets for s in o.material_slots if s.material}:
    n = m.node_tree.nodes.new("ShaderNodeTexImage")
    n.image = img
    m.node_tree.nodes.active = n
    nodes.append((m, n))

scene.render.engine = "CYCLES"
scene.cycles.samples = SAMPLES
prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    scene.cycles.device = "GPU"
except TypeError:
    scene.cycles.device = "CPU"
scene.render.bake.margin = 8
t = time.time()
try:
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, use_clear=True)
finally:
    for m, n in nodes:
        m.node_tree.nodes.remove(n)
px = np.empty(SIZE * SIZE * 4, dtype=np.float32)
img.pixels.foreach_get(px)
lm = px.reshape(SIZE, SIZE, 4)[..., :3]
# 가려진 면(벽에 붙은 널의 뒷면 등)은 빛이 0으로 구워진다. 그대로 두면 옆 섬으로 번져 검은 얼룩이 된다.
# 검은 텍셀을 둘레의 밝은 값으로 채운 뒤에 흐린다
ok = lm.sum(axis=2) > 1e-4
for _ in range(16):
    n = sum(np.roll(ok, d, axis=ax) for ax in (0, 1) for d in (-1, 1))
    s = sum(np.roll(lm * ok[..., None], d, axis=ax) for ax in (0, 1) for d in (-1, 1))
    fill = ~ok & (n > 0)
    lm[fill] = s[fill] / n[fill][:, None]
    ok |= fill
k = np.array([1, 2, 1], np.float32) / 4
for ax in (0, 1):
    lm = sum(w * np.roll(lm, d, axis=ax) for w, d in zip(k, (-1, 0, 1)))
print("bake", round(time.time() - t), "s, mean", lm.mean(axis=(0, 1)).round(3), "p99", np.percentile(lm, 99).round(3))
enc = np.clip(lm / ENCODE, 0, 1) ** (1 / 2.2)
out = np.concatenate([enc, np.ones((SIZE, SIZE, 1), np.float32)], axis=2)
png = bpy.data.images.get(f"{NAME}_lightmap_png") or bpy.data.images.new(f"{NAME}_lightmap_png", SIZE, SIZE)
png.colorspace_settings.name = "Non-Color"
png.pixels.foreach_set(out.ravel())
png.filepath_raw = OUT
png.file_format = "PNG"
png.save()
bpy.ops.wm.save_mainfile()
print("saved", OUT)
