"""
레퍼런스 버전 정리 (2026-12-21 사용자 지시 12가지 중 지우고 옮기는 것).
plaza-ref.blend 에서 실행한다. 다시 돌려도 된다 (이미 없으면 건너뛴다).
앞선 스크립트(fronts, street, cinema_front)는 도시를 줄이기 전 좌표라 다시 돌릴 수 없어서, 지금 씬을 직접 고친다.

  1 자판기를 가리는 차 삭제            2 OFFDOT 광고판을 영화관 포스터 옆으로, 대로를 보게
  3 영화관 벽의 미색 세로 띠 삭제, 왼쪽 문 손잡이를 가운데로
  4 건물 앞 가로등·화분·미터기·소화전·표지판 삭제 (가로등은 건물 사이에만)
  5 옆벽 창·실외기 삭제                6 아스팔트를 금 없는 단색으로, 맨홀·배수구 삭제
  7 전광판 다리 삭제, 땅에 세움(높이 8m = 건물 높이)   11 산책로의 청록 판 삭제
  12 쓰레기통 자리에 감쓰
"""

import math

import bmesh
import bpy
from mathutils import Matrix, Vector

D = bpy.data


def rm(pred):
    for o in [o for o in D.objects if pred(o.name)]:
        D.objects.remove(o)


def islands(bm):
    seen, out = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, isl = [f], []
        seen.add(f.index)
        while stack:
            g = stack.pop()
            isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
        out.append(isl)
    return out


def prune(name, kill):
    """메시의 떨어진 덩어리마다 kill(최소점, 최대점, 재질 이름)을 물어 참이면 지운다 (오브젝트 좌표)."""
    ob = D.objects.get(name)
    if not ob:
        return 0
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.index_update()
    mats = [m.name for m in ob.data.materials]
    dead = []
    for isl in islands(bm):
        vs = {v for f in isl for v in f.verts}
        lo = Vector([min(v.co[i] for v in vs) for i in range(3)])
        hi = Vector([max(v.co[i] for v in vs) for i in range(3)])
        if kill(lo, hi, mats[isl[0].material_index], vs):
            dead += isl
    n = len(dead)
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    return n


# 1, 11, 12, 4: 통째로 지우는 것
rm(lambda n: n in ("refcar_0", "adboard", "billboard_pole") or n.startswith(("prop_trash", "prop_plant", "win_side_", "decal_")))

# 4: 가로등은 건물 사이 빈 자리에만 둔다 (대로 양쪽 x=±9)
for o in [o for o in D.objects if o.name.startswith("prop_lamp") and abs(abs(o.location.x) - 9) < 0.5]:
    west, y = o.location.x < 0, round(o.location.y, 1)
    move = {-14.5: -12.0, 7.5: 6.0 if west else 5.0, -12.0: -12.0, 6.0: 6.0, 5.0: 5.0}
    if west:
        move[-36.5] = -36.5
    if y in move:
        o.location.y = move[y]
    else:
        D.objects.remove(o)

# 4, 6: 거리 잡동사니는 주차 칸 선만 남긴다
prune("street_clutter", lambda lo, hi, m, vs: not (m == "ref_paint_white" and hi.z < 0.02))
sc = D.objects["street_clutter"]  # 덩어리로는 맨홀 받침이 남아서, 흰색이 아닌 면을 한 번 더 지운다
bm = bmesh.new()
bm.from_mesh(sc.data)
white = [m.name for m in sc.data.materials].index("ref_paint_white")
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != white], context="FACES")
bm.to_mesh(sc.data)
bm.free()

# 5: 옆벽에 붙은 창틀과 실외기. 정면이 아닌 벽 바깥으로 0.5m 안에 붙은 짧은 덩어리
FRONT = {"cafe": "x1", "senior": "x1", "company": "x1", "cinema": "x0", "court": "x0", "museum": "y0"}
for key, front in FRONT.items():
    b = D.objects["bld_" + key]
    ws = [b.matrix_world @ Vector(c) for c in b.bound_box]
    x0, x1 = min(w.x for w in ws), max(w.x for w in ws)
    y0, y1 = min(w.y for w in ws), max(w.y for w in ws)
    f = D.objects["front_bld_" + key]
    off = f.matrix_world.translation

    def side(lo, hi, m, vs, x0=x0, x1=x1, y0=y0, y1=y1, front=front, off=off):
        lo, hi = lo + off, hi + off
        if lo.z < 1.0 or hi.z - lo.z > 2.0:
            return False
        hits = {
            "x0": hi.x <= x0 + 0.03 and lo.x > x0 - 0.5 and hi.y - lo.y < 2.5,
            "x1": lo.x >= x1 - 0.03 and hi.x < x1 + 0.5 and hi.y - lo.y < 2.5,
            "y0": hi.y <= y0 + 0.03 and lo.y > y0 - 0.5 and hi.x - lo.x < 2.5,
            "y1": lo.y >= y1 - 0.03 and hi.y < y1 + 0.5 and hi.x - lo.x < 2.5,
        }
        return any(v for k, v in hits.items() if k != front)

    print(key, "side faces removed", prune("front_bld_" + key, side))

# 3: 영화관. 메시 좌표는 x가 정면을 따라가고 -y가 앞, z가 높이
print("pilaster faces", prune("cinema_front", lambda lo, hi, m, vs: m == "cin_cream" and abs(hi.x - lo.x - 0.18) < 0.01 and abs(lo.z - 0.55) < 0.01 and abs(hi.z - 3.2) < 0.01))
cin = D.objects["cinema_front"]
for v in cin.data.vertices:  # 왼쪽 문 손잡이 둘을 두 문짝이 만나는 자리(-2.5) 양옆으로
    if 0.94 < v.co.z < 1.46 and -0.34 < v.co.y < -0.26:
        if abs(v.co.x + 1.58) < 0.03:
            v.co.x += 1.58 - 2.4
        elif abs(v.co.x + 3.42) < 0.03:
            v.co.x += 3.42 - 2.6

# 6: 아스팔트는 금·얼룩 없는 단색
m = D.materials["ref_asphalt_tex"]
bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
for nm, val in (("Base Color", (0.115, 0.118, 0.125, 1)), ("Roughness", 0.9), ("Metallic", 0.0)):
    for l in list(bsdf.inputs[nm].links):
        m.node_tree.links.remove(l)
    bsdf.inputs[nm].default_value = val
for l in list(bsdf.inputs["Normal"].links):
    m.node_tree.links.remove(l)

# 7: 전광판을 땅에 세운다. 크기(14 x 8)는 그대로
fr = D.objects["billboard_frame"]
drop = min((fr.matrix_world @ Vector(c)).z for c in fr.bound_box) - 0.2
if drop > 0.01:
    for n in ("billboard_frame", "billboard_screen", "billboard_text"):
        D.objects[n].location.z -= drop

# 2: 광고판을 영화관 남쪽 끝 포스터 옆으로. 면이 대로(서쪽)와 건물 쪽을 본다
AD = (11.2, -37.5)
ad = D.objects["ad_offdot"]
if abs(ad.location.x - AD[0]) > 0.01:
    piv = ad.location.copy()
    T = Matrix.Translation((AD[0], AD[1], piv.z)) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Translation(-piv)
    for o in [o for o in D.objects if o.name.startswith("ad_offdot")]:
        o.matrix_world = T @ o.matrix_world

# 12: 감쓰를 쓰레기통 자리(산책로)로. 도시 쪽을 본다
g = D.objects["gamss"]
g.location.x, g.location.y = -8.0, -57.0
g.rotation_euler.z = math.pi
# 자판기: 낡은 에나멜 텍스처를 떼고 단색으로. 바닥에 누운 다이얼(웹이 따로 그린다)도 지운다
rm(lambda n: n.startswith("vend_dial"))
for m in [m for m in D.materials if m.name.startswith(("vend_teal", "vend_salmon", "vend_shell", "vend_steel"))]:
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    mix = next((n for n in nt.nodes if n.type == "MIX"), None)
    if not mix:
        continue
    rgb = tuple(next(i for i in mix.inputs if i.name == "B" and i.type == "RGBA").default_value)
    for nm in ("Base Color", "Roughness", "Normal", "Metallic"):
        for l in list(bsdf.inputs[nm].links):
            nt.links.remove(l)
    bsdf.inputs["Base Color"].default_value = rgb
    bsdf.inputs["Roughness"].default_value = 0.4
    bsdf.inputs["Metallic"].default_value = 1.0 if "steel" in m.name else 0.0
    for n in [n for n in nt.nodes if n.type in ("MIX", "TEX_IMAGE", "NORMAL_MAP", "SEPARATE_COLOR")]:
        nt.nodes.remove(n)
print("clean done")
