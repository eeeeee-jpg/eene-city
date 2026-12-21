"""
레퍼런스 버전의 배치 손질 (2026-12-21 사용자 지시). plaza-ref.blend 에서 실행한다. 다시 돌려도 된다.
  exec(compile(open(이 파일).read(), "entry", "exec"), {"__name__": "__main__"})
다음: enclose_run.py (SPACE="plaza-ref") → pnpm assets plaza-ref

- 미술관 앞에 광장 버전의 분수대를 놓는다 (plaza.blend 의 fountain*)
- 건물 사이와 옆을 막던 옹벽 턱(영화관 남쪽의 터널에서 이어지던 것 포함)을 없애고 인도로 메운다 (평지는 enclose_run.py 의 flat 에 같이 넣었다)
- 그 자리에 거리 광고판(뒤에서 불이 켜지는 포스터 틀)을 세운다. OFFDOT 프로젝트 자리
- 대로 입구 왼쪽 인도에 초콜릿 자판기를 놓는다 (vending.blend 의 자판기. 초콜릿과 다이얼은 웹이 그린다)

좌표: Blender Z-up, 웹은 (x, z, -y). 자리는 웹의 src/sandbox/pages/plaza-ref.tsx, src/spaces/vending/layout.ts 와 같아야 한다.
"""

import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
exec(open(os.path.join(ROOT, "scripts", "bake", "lib.py"), encoding="utf-8").read())
BLEND = os.path.join(ROOT, "assets-src", "blend")

GROUND = 0.2  # 인도 윗면
FOUNTAIN = (0.0, 17.0)  # 미술관 앞 대로 끝
FOUNTAIN_SIZE = 6.5  # 지름. 차도 폭 16m 안에 선다
# 없앨 턱: 영화관 남쪽, 카페 남쪽, 카페와 노인정 사이, 노인정과 회사 사이, 영화관과 법원 사이 빈터의 안쪽
LEDGES = [(12, -40, 33, -36), (-33, -40, -12, -32), (-30, -14, -12, -10), (-30, 4, -12, 8), (22, -14, 32, 7)]
AD = (20.0, -37.6)  # 광고판. 해안도로 쪽(-Y)을 본다
VENDING = (-10.6, -39.2, 0.15)  # layout.ts 의 VENDING_SPOTS['plaza-ref'] 와 같다

props = bpy.data.collections["props"]
# 라이트맵은 ground, plaza, buildings 만 굽는다. 바닥과 분수는 거기에, 나머지 소품은 해 그림자만 받는다
ground, square = bpy.data.collections["ground"], bpy.data.collections["plaza"]
for o in list(bpy.data.objects):
    if o.name.startswith(("fountain", "entry_", "vend_", "ad_offdot")):
        bpy.data.objects.remove(o)


def append(path, names=None, collection=None, into=None):
    """다른 파일의 물체를 가져와 into(기본 props)에 넣는다"""
    with bpy.data.libraries.load(path) as (src, dst):
        if collection:
            dst.collections = [collection]
        else:
            dst.objects = [n for n in src.objects if n in names]
    obs = list(dst.collections[0].objects) if collection else list(dst.objects)
    for o in obs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        (into or props).objects.link(o)
    if collection:
        bpy.data.collections.remove(dst.collections[0])
    return obs


def bounds(obs):
    pts = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]


def disc(name, x, y, r, z0, z1, mat, into, tile=2.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=r, radius2=r, depth=z1 - z0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y, (z0 + z1) / 2))
    box_uv(bm, tile)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.uv_layers[0].name = "UVMap"
    me.materials.append(mat)
    return put(me, Matrix(), name, into)


# ---- 분수대: 광장 버전의 것을 가져와 미술관 앞에 ----
fountain = append(os.path.join(BLEND, "plaza.blend"), names=("fountain", "fountain_sea", "fountain_top_sea"), into=square)
bpy.context.view_layer.update()
lo, hi = bounds(fountain)
k = FOUNTAIN_SIZE / max(hi[0] - lo[0], hi[1] - lo[1])
cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
move = Matrix.Translation((FOUNTAIN[0], FOUNTAIN[1], GROUND)) @ Matrix.Scale(k, 4) @ Matrix.Translation((-cx, -cy, -lo[2]))
for o in fountain:
    o.matrix_world = move @ o.matrix_world
# 차도 위에 그냥 서지 않게 둥근 섬을 깐다
disc("entry_fountain_island", FOUNTAIN[0], FOUNTAIN[1], FOUNTAIN_SIZE / 2 + 1.0, 0.0, GROUND, bpy.data.materials["ref_sidewalk_tex"], ground)

# ---- 턱 자리: 인도 높이의 판 ----
put(boxes_mesh("entry_ledge_fill", [(x0, y0, 0.0, x1, y1, GROUND, bpy.data.materials["ref_sidewalk_tex"]) for x0, y0, x1, y1 in LEDGES], bevel=0), Matrix(), "entry_ledge_fill", ground)

# ---- 거리 광고판: 검은 틀과 받침, 앞뒤로 불 켜진 포스터 ----
FRAME = simple_mat("ad_frame", (0.015, 0.015, 0.018), rough=0.35)
FACE = simple_mat("ad_face", (0.98, 0.86, 0.9), emit=1.6)
PINK = simple_mat("ad_pink", (0.95, 0.18, 0.5), emit=1.2)
INK = simple_mat("ad_ink", (0.02, 0.02, 0.025), rough=0.6)
W, H, D, BASE = 1.3, 1.9, 0.18, 0.75  # 틀 폭, 높이, 두께, 받침 높이
parts = [
    (-0.42, -0.14, 0, 0.42, 0.14, BASE, FRAME),
    (-W / 2, -D / 2, BASE, W / 2, D / 2, BASE + H, FRAME),
]
for s in (-1, 1):  # 앞(-Y)과 뒤
    y = s * (D / 2 + 0.002)
    parts.append((-W / 2 + 0.09, min(y, y - s * 0.004), BASE + 0.1, W / 2 - 0.09, max(y, y - s * 0.004), BASE + H - 0.1, FACE))
at = Matrix.Translation((AD[0], AD[1], GROUND))
put(boxes_mesh("ad_offdot", parts, bevel=0.012), at, "ad_offdot", props, {"portfolio": "offdot"})
for s in (-1, 1):
    side = at @ Matrix.Rotation(0 if s < 0 else math.pi, 4, "Z") @ Matrix.Translation((0, -D / 2 - 0.004, 0))
    disc_me = bmesh.new()
    bmesh.ops.create_circle(disc_me, cap_ends=True, segments=48, radius=0.44)
    me = bpy.data.meshes.new("ad_offdot_dot")
    disc_me.to_mesh(me)
    disc_me.free()
    me.materials.append(PINK)
    me.uv_layers.new(name="UVMap")
    put(me, side @ Matrix.Translation((0, 0, BASE + 1.12)) @ Matrix.Rotation(math.pi / 2, 4, "X"), f"ad_offdot_dot_{s}", props)
    for body, z, h in (("OFF", BASE + 1.16, 0.42), ("DOT", BASE + 0.74, 0.42)):
        put(text_mesh("ad_offdot_text", body, "impact.ttf", h, 0.006, INK, res=6), side @ Matrix.Translation((0, -0.004, z)), f"ad_offdot_{body}_{s}", props)
    put(text_mesh("ad_offdot_small", "K-POP PILGRIMAGE GUIDE", "arialbd.ttf", 0.062, 0.004, INK, res=4), side @ Matrix.Translation((0, -0.002, BASE + 0.3)), f"ad_offdot_line_{s}", props)

# ---- 자판기: 방(벽, 바닥, 때)은 빼고 몸통만 ----
machine = append(os.path.join(BLEND, "vending.blend"), collection="vending")
for o in machine:
    if o.name.startswith(("vend_wall", "vend_floor", "vend_dirt", "vend_streak", "vend_dial")):
        bpy.data.objects.remove(o)
    else:
        o.matrix_world = Matrix.Translation(VENDING) @ o.matrix_world
        for uv in list(o.data.uv_layers)[1:]:  # 방에서 구운 라이트맵 UV. 도시 굽기가 새로 편다
            o.data.uv_layers.remove(uv)

print("entry:", len([o for o in bpy.data.objects if o.name.startswith(("fountain", "entry_", "vend_", "ad_offdot"))]), "objects, 분수 배율", round(k, 2))
bpy.ops.wm.save_mainfile()
