"""
도시를 좁힌다: 건물을 한데 당기고, 그 사이에 있던 도로·교차로의 소품을 지우고, 빈 바닥을 인도로 메운다.
열린 blend에서 한 번만 실행한다 (두 번 돌리면 두 번 옮겨지므로 씬에 표시를 남겨 막는다).
  exec(open(이 파일).read(), {"SPACE": "plaza"})   # 또는 "plaza-ref"
그다음 enclose_run.py 로 언덕·라이트맵·내보내기를 다시 한다.

방문자는 도시가 아니라 작업을 보러 온다. 문에서 문까지 걷는 시간을 줄인다 (2026-12-21).
옮기는 거리는 모두 3m의 배수다 (건물 모듈 폭).
"""

import bmesh
import bpy
from mathutils import Vector

SPACE = globals().get("SPACE", "plaza")
CITY = {
    # 광장: 광장을 도는 차도를 없애고 건물을 광장 가장자리(x ±22, y 24)까지 당긴다
    "plaza": {
        "skip": ("ground", "terrain", "hills", "light"),
        "skip_names": ("decal_", "street_clutter", "bollards"),
        # (사각형, 이름 머리) 안의 소품을 지운다. 차도에 있던 차와 가로등
        "delete": [
            ((-60, -18, -22, 60), ("prop_lamp", "car_", "prop_covered_car")),
            ((22, -18, 60, 60), ("prop_lamp", "car_", "prop_covered_car")),
            ((-60, 22, 60, 60), ("prop_lamp", "car_", "prop_covered_car")),
        ],
        # (사각형, dx, dy). 중심이 사각형 안에 있는 물체를 옮긴다. 먼저 맞는 것 하나만
        "moves": [
            ((31.4, -13.5, 56, 12.5), -12, -6),  # 법원
            ((30.5, 13.5, 50, 33), -12, -9),  # 영화관
            ((-51, -19.5, -31.4, 0.5), 12, 0),  # 카페
            ((-48, 5.5, -31.4, 22.5), 12, 0),  # 노인정
            ((-16, 33.4, 16, 53), 9, -12),  # 미술관
            ((-42.5, 33.4, -19.5, 53), 15, -12),  # 회사
            ((-22, -16, -18.5, 22), 4, 0),  # 광장 가장자리 야자수·벤치: 가게 앞을 막지 않게 안으로
            ((18.5, -16, 22, 22), -4, 0),
        ],
        "vertex": (),
        # (이름, 지울 사각형들). 차도가 있던 곳의 인도·연석·차선·쓰레기
        "cuts": [
            (n, [(-200, -17.5, -22, 200), (22, -17.5, 200, 200), (-22, 22, 22, 200)])
            for n in ("ground_sidewalk", "ground_curb", "ground_road_paint", "street_clutter")
        ],
        # (사각형, 재질을 가져올 물체). 인도 높이의 판으로 메운다
        "fills": [
            ((-40, -18, -22, 41), "ground_sidewalk"),
            ((22, -18, 46, 41), "ground_sidewalk"),
            ((-22, 22, 22, 41), "ground_sidewalk"),
        ],
    },
    # 레퍼런스: 원형 교차로를 없애고 미술관을 대로 끝으로 당긴다. 대로 건물은 해안 쪽으로 6m
    "plaza-ref": {
        "skip": ("ground", "terrain", "mountains", "light"),
        "skip_names": ("ref_paint", "ref_rail", "decal_ground", "decal_puddle"),
        "delete": [((-60, 29, 60, 52), None)],
        "moves": [
            ((-60, 52, 60, 90), 0, -30),  # 미술관
            ((-60, -31, 60, 29), 0, -6),  # 대로 양쪽
        ],
        # 여러 건물에 걸친 메시는 점마다 같은 규칙으로 옮긴다
        "vertex": ("decal_wall_dirt", "decal_wall_streaks", "street_clutter"),
        "cuts": [],
        "fills": [((-8, 23, 8, 28), "ref_lot_sw")],  # 미술관 앞: 차도가 인도로 끝난다
    },
}
C = CITY[SPACE]
scene = bpy.context.scene
if scene.get("compacted"):
    raise RuntimeError("이미 좁힌 씬이다")


def inside(r, x, y):
    return r[0] <= x <= r[2] and r[1] <= y <= r[3]


def rule(x, y, name=""):
    """(지울지, dx, dy)"""
    for r, heads in C["delete"]:
        if inside(r, x, y) and (heads is None or name.startswith(heads)):
            return True, 0, 0
    for r, dx, dy in C["moves"]:
        if inside(r, x, y):
            return False, dx, dy
    return False, 0, 0


moved, gone = 0, []
for o in list(scene.objects):
    if o.parent or o.type != "MESH" or o.name in C["vertex"]:
        continue
    if any(c.name in C["skip"] for c in o.users_collection) or o.name.startswith(C["skip_names"]):
        continue
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    x = (min(c.x for c in cs) + max(c.x for c in cs)) / 2
    y = (min(c.y for c in cs) + max(c.y for c in cs)) / 2
    kill, dx, dy = rule(x, y, o.name)
    if kill:
        gone.append(o.name)
        bpy.data.objects.remove(o)
    elif dx or dy:
        o.matrix_world.translation += Vector((dx, dy, 0))
        moved += 1
print("옮김:", moved, "지움:", len(gone), sorted({n.rstrip("0123456789._-") for n in gone}))

for name in C["vertex"]:
    o = bpy.data.objects[name]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    mw, inv = o.matrix_world, o.matrix_world.inverted()
    dead = []
    for v in bm.verts:
        w = mw @ v.co
        kill, dx, dy = rule(w.x, w.y)
        if kill:
            dead.append(v)
        elif dx or dy:
            v.co = inv @ (w + Vector((dx, dy, 0)))
    bmesh.ops.delete(bm, geom=dead, context="VERTS")
    bm.to_mesh(o.data)
    bm.free()

for name, rects in C["cuts"]:
    o = bpy.data.objects[name]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    mw = o.matrix_world
    dead = [f for f in bm.faces if any(inside(r, *(mw @ f.calc_center_median()).xy) for r in rects)]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    print("자름:", name, len(dead))

for i, (r, src_name) in enumerate(C["fills"]):
    src = bpy.data.objects[src_name]
    top = max((src.matrix_world @ Vector(c)).z for c in src.bound_box)
    # 바닥 UV는 월드 좌표를 타일 길이로 나눈 값이다. 원본 윗면에서 타일 길이를 읽는다
    tile, uvs = 2.0, src.data.uv_layers[0].data
    for p in src.data.polygons:
        if p.normal.z > 0.9:
            li = p.loop_indices[0]
            co = src.matrix_world @ src.data.vertices[src.data.loops[li].vertex_index].co
            if abs(uvs[li].uv.x) > 1e-3 and abs(co.x) > 1e-3:
                tile = co.x / uvs[li].uv.x
                break
    me = bpy.data.meshes.new(f"ground_fill_{i}")
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((x, y, top)) for x, y in ((r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3]))])
    bm.to_mesh(me)
    bm.free()
    me.materials.append(src.data.materials[0])
    uv = me.uv_layers.new(name=src.data.uv_layers[0].name)
    for li, loop in enumerate(me.loops):
        co = me.vertices[loop.vertex_index].co
        uv.data[li].uv = (co.x / tile, co.y / tile)
    ob = bpy.data.objects.new(me.name, me)
    src.users_collection[0].objects.link(ob)
    print("메움:", me.name, r, "높이", round(top, 3), "타일", round(tile, 3))

scene["compacted"] = True
