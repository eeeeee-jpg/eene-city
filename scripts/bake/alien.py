"""
외계인(alien-friend의 젤리 외계인). 빈 씬에서 실행한다.
  bpy.ops.wm.read_homefile(use_empty=True)  # 따로 한 번
  exec(open(이 파일).read())

바탕은 ufo-friend 프로젝트에서 Blender로 만든 모델이다 (assets-src/alien/alien_base.glb, 직접 만든 것).
몸 모양과 팔·장갑·신발은 그대로 쓰고 여기서 더하는 것:
  - 병뚜껑 눈 두 개 (파랑, 흰색). 바탕 모델에는 자리(eyeL, eyeR)만 있었다
  - 몸속의 빛나는 핵과 기포
젤리 재질(투과)은 웹에서 입힌다: src/spaces/plaza/Alien.tsx. 여기 jelly 재질은 이름만 쓴다.
생김새의 원본: 캐릭터시트 "01 외계인". 키 0.75m.
"""

import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "assets-src", "alien", "alien_base.glb"))
obj = bpy.data.objects
scene = bpy.context.scene


def mat(name, rgb, rough, emit=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        m.blend_method = "BLEND"
    return m


def add(name, bm, material, parent, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    ob.parent = parent  # 부모 기준 좌표로 놓는다
    return ob


def cap(name, radius, height, material, parent):
    """병뚜껑: 옆면에 톱니가 있는 얕은 원통. 축은 부모의 +Z(얼굴 바깥쪽)."""
    bm = bmesh.new()
    seg = 72
    rings = []
    for z, shrink in ((0, 1.0), (height * 0.85, 1.0), (height, 0.9)):
        ring = []
        for i in range(seg):
            a = i / seg * math.tau
            r = radius * shrink * (1 + (0.035 if (i // 2) % 2 else 0) * (shrink == 1.0))
            ring.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(rings[-1])
    bm.faces.new(reversed(rings[0]))
    ob = add(name, bm, material, parent)
    ob.location = (0, 0, -height * 0.35)  # 젤리에 조금 박힌다
    ob.data.set_sharp_from_angle(angle=math.radians(35))
    return ob


cap("eye_blue", 0.07, 0.034, mat("cap_blue", (0.03, 0.09, 0.36), 0.45), obj["eyeL"])
cap("eye_white", 0.054, 0.028, mat("cap_white", (0.72, 0.68, 0.6), 0.6), obj["eyeR"])

# 핵: 몸속에서 빛난다. 웹에서 블룸이 번지게 세게 둔다
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.05)
add("core_glow", bm, mat("core", (0.96, 0.97, 0.69), 0.4, emit=12.0), obj["core"])

# 기포: 몸 안쪽에 흩는다. 몸 표면에서 2.5cm 넘게 안쪽인 자리만 쓴다
body = obj["body"]
rng = random.Random(7)
inv = body.matrix_world.inverted()
bm = bmesh.new()
n = 0
while n < 46:
    p = Vector((rng.uniform(-0.28, 0.28), rng.uniform(-0.28, 0.28), rng.uniform(0.1, 0.72)))
    ok, hit, normal, _ = body.closest_point_on_mesh(inv @ p)
    if not ok or (hit - inv @ p).dot(normal) < 0.025:  # 바깥이거나 표면에 너무 가깝다
        continue
    r = rng.choice((0.005, 0.006, 0.008, 0.008, 0.011, 0.016))
    made = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
    bmesh.ops.translate(bm, verts=made["verts"], vec=inv @ p)
    n += 1
add("bubbles", bm, mat("bubble", (0.9, 1.0, 1.0), 0.05, alpha=0.35), body)

out = os.path.join(ROOT, "assets-src", "glb", "alien", "alien.glb")
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_extras=True, export_apply=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "assets-src", "blend", "alien.blend"))
print("alien:", round(os.path.getsize(out) / 1e3), "KB")
