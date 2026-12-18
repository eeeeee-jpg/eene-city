"""
광장 그레이박스. Blender에서 실행하면 씬을 비우고 바다에 붙은 광장 한 블록을 새로 세운다.

  Blender 스크립트 창에서 실행하거나, MCP로 exec(open(이 파일).read())

단위는 미터, Blender 좌표(Z 위). glTF로 내보내면 Y 위로 바뀐다.
  남쪽이 바다. 해변 없이 호안 벽 위 산책로에서 바로 물이다 (코트다쥐르 해안 도시처럼)
  광장 44x40, 남쪽은 해안도로를 건너 바다로 열리고 북·동·서 세 면에만 건물
  건물 1~5층, 바다에서 멀수록 높다. 1층 점포 4.5m + 위층 3.5m
  야자수: 산책로와 광장 양옆 도로

창문은 win_* 평면으로 둔다. 웹에서 이 평면에 가짜 방 셰이더를 입힌다.
평면의 custom property(width, height, cols, rows, seed)가 glTF extras로 넘어간다.
"""

import math

import bmesh
import bpy
from mathutils import Vector

GROUND = 4.5  # 1층 높이
FLOOR = 3.5  # 위층 한 층 높이
CURB = 0.15

# 태양 방향. src/data/environment.ts 의 sunDirection 과 같다 (three 좌표 → Blender 좌표)
SUN_THREE = (0.779, 0.174, 0.603)
SUN_DIR = Vector((SUN_THREE[0], -SUN_THREE[2], SUN_THREE[1])).normalized()

scene = bpy.context.scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
# 지운 오브젝트의 메시가 남으면 새 메시 이름에 .001이 붙는다
for me in list(bpy.data.meshes):
    if me.users == 0:
        bpy.data.meshes.remove(me)
for m in list(bpy.data.materials):
    if m.users == 0:
        bpy.data.materials.remove(m)


def coll(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c


_mats = {}


def mat(name, rgb, emit=0.0, rough=0.85, metal=0.0):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    _mats[name] = m
    return m


def box(name, c, x0, y0, z0, x1, y1, z1, m, props=None):
    """축 정렬 박스. 스케일 없이 실제 크기로 메시를 만든다 (라이트맵 UV가 깨지지 않게)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = x0 + (v.co.x + 0.5) * (x1 - x0)
        v.co.y = y0 + (v.co.y + 0.5) * (y1 - y0)
        v.co.z = z0 + (v.co.z + 0.5) * (z1 - z0)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    c.objects.link(ob)
    me.materials.append(m)
    for k, v in (props or {}).items():
        ob[k] = v
    return ob


# 평면의 바깥 방향별 회전. 평면 u는 바깥에서 볼 때 오른쪽, v는 위가 되게 맞춘다
_ROT = {
    "y-": (math.pi / 2, 0, 0),
    "y+": (math.pi / 2, 0, math.pi),
    "x+": (math.pi / 2, 0, math.pi / 2),
    "x-": (math.pi / 2, 0, -math.pi / 2),
}


def plane(name, c, center, w, h, facing, m, props=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(
        [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)],
        [],
        [(0, 1, 2, 3)],
    )
    uv = me.uv_layers.new(name="UVMap")
    for i, co in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = co
    ob = bpy.data.objects.new(name, me)
    c.objects.link(ob)
    ob.location = center
    ob.rotation_euler = _ROT[facing]
    me.materials.append(m)
    for k, v in (props or {}).items():
        ob[k] = v
    return ob


M = {
    "asphalt": mat("mat_asphalt", (0.05, 0.05, 0.055), rough=0.9),
    "pavement": mat("mat_pavement", (0.45, 0.43, 0.4)),
    "concrete": mat("mat_concrete", (0.55, 0.53, 0.5)),
    "white": mat("mat_wall_white", (0.85, 0.84, 0.8)),
    "pink": mat("mat_wall_pink", (0.85, 0.55, 0.55)),
    "mint": mat("mat_wall_mint", (0.55, 0.78, 0.68)),
    "yellow": mat("mat_wall_yellow", (0.9, 0.8, 0.45)),
    "blue": mat("mat_wall_blue", (0.55, 0.68, 0.85)),
    "red": mat("mat_wall_red", (0.7, 0.15, 0.12)),
    "shop": mat("mat_shopfront", (0.12, 0.12, 0.13), rough=0.4),
    "window": mat("mat_window", (0.2, 0.25, 0.3), rough=0.1),
    "screen": mat("mat_screen", (0.55, 0.62, 0.8), emit=0.8, rough=0.3),  # 영상 전 자리. 3이면 블룸으로 하얗게 탄다
    "metal": mat("mat_metal", (0.5, 0.5, 0.52), rough=0.4, metal=1.0),
    "rail": mat("mat_rail", (0.3, 0.3, 0.3), rough=0.35, metal=1.0),
    "taxi": mat("mat_taxi", (0.8, 0.55, 0.08), rough=0.3),
    "tram": mat("mat_tram", (0.85, 0.85, 0.82), rough=0.4),
    "sea": mat("mat_sea", (0.01, 0.06, 0.1), rough=0.06),
    "trunk": mat("mat_palm_trunk", (0.35, 0.27, 0.2)),
    "leaf": mat("mat_palm_leaf", (0.12, 0.3, 0.1), rough=0.7),
    "hill": mat("mat_hill", (0.25, 0.3, 0.2), rough=0.95),
}

# ---- 바닥 ----
# 남쪽(-y)이 바다다. 해변 없이 호안 벽 위 산책로에서 바로 물이다.
#   바다 | 호안 y=-40 | 산책로 -40~-32 | 해안도로 -32~-18 | 광장 -18~22 | 북쪽 도로 22~32 | 북쪽 블록
ground = coll("ground")
box("land_road", ground, -120, -32, -0.2, 120, 120, 0, M["asphalt"])
box("promenade", ground, -120, -40, 0, 120, -32, CURB, M["pavement"])
box("seawall", ground, -120, -41, -4, 120, -40, CURB, M["concrete"])
box("plaza_floor", ground, -22, -18, 0, 22, 22, CURB, M["concrete"])
# 건물 블록과 인도. 사이 빈 곳이 도로다 (서쪽 -30~-22, 동쪽 22~30, 북쪽 22~32)
box("lot_w", ground, -120, -18, 0, -30, 120, CURB, M["pavement"])
box("lot_e", ground, 30, -18, 0, 120, 120, CURB, M["pavement"])
box("lot_n", ground, -30, 32, 0, 30, 120, CURB, M["pavement"])
box("sea", ground, -700, -500, -1.4, 700, -41, -1.2, M["sea"])
# 먼 언덕. 지평선을 채운다. 안개에 반쯤 묻히는 거리
hills = coll("hills")
for i, (x, y, rx, ry, h) in enumerate(
    [(-260, 320, 180, 80, 45), (-40, 380, 220, 90, 60), (220, 330, 200, 80, 50), (420, 260, 160, 70, 35)]
):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=(x, y, -h * 0.4))
    hl = bpy.context.active_object
    hl.name = f"hill_{i}"
    hl.scale = (rx, ry, h)
    bpy.ops.object.transform_apply(scale=True)
    hl.data.materials.append(M["hill"])
    for c in hl.users_collection:
        c.objects.unlink(hl)
    hills.objects.link(hl)

# ---- 건물 ----
# 낮게, 바다에서 멀수록 높게. 건물 사이를 띄워 바다와 하늘이 보이게 한다.
# (이름, 공간 id, 광장을 보는 면, x0, y0, x1, y1, 층수, 외벽)
BUILDINGS = [
    ("bld_cafe", "cafe", "x+", -48, -16, -34, -2, 2, "pink"),
    ("bld_senior", "senior-center", "x+", -46, 8, -34, 20, 1, "mint"),
    ("bld_court", "court", "x-", 34, -12, 54, 10, 3, "white"),
    ("bld_cinema", "cinema", "x-", 34, 16, 50, 30, 3, "red"),
    ("bld_museum", "museum", "y-", -14, 36, 14, 52, 2, "white"),
    ("bld_company", "company", "y-", -40, 36, -22, 52, 4, "yellow"),
    ("bld_filler_n1", "", "y-", 22, 36, 40, 52, 3, "blue"),
    ("bld_filler_n2", "", "y-", -36, 62, -12, 76, 5, "white"),
    ("bld_filler_n3", "", "y-", -4, 64, 18, 80, 4, "pink"),
    ("bld_filler_n4", "", "y-", 26, 60, 46, 74, 5, "white"),
    ("bld_filler_w", "", "x+", -64, 30, -50, 46, 3, "yellow"),
    ("bld_filler_e", "", "x-", 58, 26, 72, 42, 4, "mint"),
]
buildings = coll("buildings")
windows = coll("windows")
for i, (name, space, face, x0, y0, x1, y1, floors, wall) in enumerate(BUILDINGS):
    h = GROUND + (floors - 1) * FLOOR
    props = {"space": space} if space else None
    box(name, buildings, x0, y0, CURB, x1, y1, CURB + h, M[wall], props)

    # 1층 점포 유리. 광장 쪽 면에 얇게 붙인다
    ax = face[0]
    sign = 1 if face[1] == "+" else -1
    if ax == "y":
        y = y1 if sign > 0 else y0
        width = x1 - x0
        cx = (x0 + x1) / 2
        shop_center = (cx, y + sign * 0.02, CURB + GROUND / 2)
        win_center = (cx, y + sign * 0.03, CURB + GROUND + (h - GROUND) / 2)
    else:
        x = x1 if sign > 0 else x0
        width = y1 - y0
        cy = (y0 + y1) / 2
        shop_center = (x + sign * 0.02, cy, CURB + GROUND / 2)
        win_center = (x + sign * 0.03, cy, CURB + GROUND + (h - GROUND) / 2)

    plane(f"{name}_shop", buildings, shop_center, width - 2, GROUND - 1, face, M["shop"])
    if floors > 1:
        wh = h - GROUND - 0.6
        plane(
            f"win_{name}",
            windows,
            win_center,
            width - 2,
            wh,
            face,
            M["window"],
            {
                "window": True,
                "width": width - 2,
                "height": wh,
                "cols": max(1, round((width - 2) / 3)),
                "rows": floors - 1,
                "seed": i + 1,
            },
        )

# ---- 길거리 오브젝트 ----
props_c = coll("props")
# 대형 전광판: 광장 북동쪽 모서리, 광장을 바라본다
box("billboard_pole", props_c, 13.4, 17, CURB, 14.6, 18.2, CURB + 7, M["metal"], {"object": "billboard"})
box("billboard_frame", props_c, 7, 17.2, CURB + 7, 21, 18.2, CURB + 15, M["metal"])
plane("billboard_screen", props_c, (14, 17.18, CURB + 11), 13.4, 7.4, "y-", M["screen"], {"object": "billboard"})
# 길거리 광고판과 쓰레기통: 산책로
box("adboard", props_c, 10, -37.3, CURB, 12, -37, CURB + 2.6, M["metal"], {"object": "adboard"})
bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=0.9, location=(-8, -37, CURB + 0.45))
tc = bpy.context.active_object
tc.name = "trashcan"
tc["object"] = "trashcan"
tc.data.materials.append(M["metal"])
for c in tc.users_collection:
    c.objects.unlink(tc)
props_c.objects.link(tc)
# 트램: 해안도로 가운데 선로
for y in (-25.7, -24.3):
    box(f"rail_{y}", props_c, -120, y - 0.05, 0, 120, y + 0.05, 0.08, M["rail"])
box("tram", props_c, 8, -26.3, 0.3, 22, -23.7, 3.7, M["tram"], {"object": "train"})
# 택시: 첫 장면 하차 지점. 해안도로 서쪽, 동쪽을 보고 선다
box("taxi", props_c, -31, -21.6, 0.2, -26.5, -19.8, 1.7, M["taxi"])

# ---- 야자수 ----
# 줄기와 잎 메시를 하나씩 만들어 모든 나무가 공유한다. glTF에서 인스턴싱으로 묶인다
palms = coll("palms")
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.22, depth=9, location=(0, 0, 4.5))
trunk_src = bpy.context.active_object
bpy.ops.object.transform_apply(location=True)
trunk_src.data.name = "palm_trunk"
trunk_src.data.materials.append(M["trunk"])
bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=1, location=(0, 0, 9))
crown_src = bpy.context.active_object
crown_src.scale = (3, 3, 0.9)
bpy.ops.object.transform_apply(location=True, scale=True)
crown_src.data.name = "palm_crown"
crown_src.data.materials.append(M["leaf"])
spots = [(x, -36) for x in range(-110, 111, 12)]  # 산책로 한 줄
spots += [(-26, y) for y in range(-8, 21, 12)] + [(26, y) for y in range(-8, 21, 12)]  # 광장 양옆 도로
for i, (x, y) in enumerate(spots):
    for src, kind in ((trunk_src, "trunk"), (crown_src, "crown")):
        ob = bpy.data.objects.new(f"palm_{kind}_{i}", src.data)
        ob.location = (x, y, CURB)
        palms.objects.link(ob)
for src in (trunk_src, crown_src):
    bpy.data.objects.remove(src)

# ---- 조명 ----
light_c = coll("light")
sun_data = bpy.data.lights.new("sun", "SUN")
sun_data.color = (1.0, 0.698, 0.478)  # #ffb27a
sun_data.energy = 3.0
sun_data.angle = math.radians(1.5)
sun = bpy.data.objects.new("sun", sun_data)
light_c.objects.link(sun)
# 썬은 로컬 -Z로 빛을 쏜다. +Z가 태양을 보게 돌린다
sun.rotation_euler = SUN_DIR.to_track_quat("Z", "Y").to_euler()

# ---- 카메라: 웹 첫 화면과 같은 자리 (택시 옆, 눈높이) ----
cam_data = bpy.data.cameras.new("player")
cam_data.lens = 18
cam = bpy.data.objects.new("player_cam", cam_data)
light_c.objects.link(cam)
cam.location = (-25, -20.7, 1.65)
cam.rotation_euler = (math.radians(90), 0, math.radians(-90))
scene.camera = cam

print("graybox:", len(bpy.data.objects), "objects")
