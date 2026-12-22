"""
초콜릿 포장을 렌더한다. 띠지 그림(assets-src/chocolate/<id>.png, 50:72)을
템플릿(assets-src/blend/chocolate-bar.blend)의 SLEEVE_FRONT 에 끼워 정면으로 찍는다.
도시 파일이 열린 Blender 에서 돌려도 된다: 템플릿 장면을 잠깐 들였다가 다시 뺀다.
  exec(open(이 파일).read(), {"IDS": ["offdot", "gamss", "foil"]})
결과: assets-src/render/chocolate-<id>.png (1500x2700, 투명 배경).
웹은 은박 렌더(foil)와 띠지 그림을 따로 쓴다: public/vending/foil.webp, public/vending/<id>.webp (src/spaces/vending/wrappers.ts).
"""

import os

import bpy

IDS = globals().get("IDS", [])
ROOT = r"C:\Users\user\Documents\GitHub\eene-city\assets-src"

with bpy.data.libraries.load(os.path.join(ROOT, "blend", "chocolate-bar.blend"), link=False) as (src, dst):
    dst.scenes = ["chocolate_bar"]
sc = dst.scenes[0]
tex = bpy.data.materials["choc_sleeve_front"].node_tree.nodes["SLEEVE_FRONT"]
loaded = []
for id in IDS:
    # "foil" 은 띠지 없이 은박 본체만 찍는다 (웹의 초콜릿 몸통 그림)
    sc.objects["choc_sleeve"].hide_render = id == "foil"
    if id != "foil":
        tex.image = bpy.data.images.load(os.path.join(ROOT, "chocolate", id + ".png"))
        loaded.append(tex.image)
    sc.render.filepath = os.path.join(ROOT, "render", "chocolate-" + id + ".png")
    bpy.ops.render.render(scene=sc.name, write_still=True)
    print("chocolate:", sc.render.filepath)

# 들인 것을 다시 뺀다
kinds = {"MESH": "meshes", "CAMERA": "cameras", "LIGHT": "lights"}
for o in list(sc.collection.all_objects):
    d = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    if d and d.users == 0:
        getattr(bpy.data, kinds[d.id_type]).remove(d)
world = sc.world
bpy.data.scenes.remove(sc)
if world and world.users == 0:
    bpy.data.worlds.remove(world)
for c in [c for c in bpy.data.collections if c.name.startswith("chocolate_bar")]:
    bpy.data.collections.remove(c)
for m in [m for m in bpy.data.materials if m.name.startswith("choc_")]:
    bpy.data.materials.remove(m)
for i in loaded + [i for i in bpy.data.images if i.name.startswith("sleeve_placeholder")]:
    bpy.data.images.remove(i)
