"""
레퍼런스 버전 광장 그레이박스. 기존 plaza_graybox.py와 별개의 비교용 안이다.

레퍼런스(사용자가 준 이미지 5장)에서 가져온 것:
  - 미드센추리 레트로 상가: 1~2층, 곡선 모서리, 차양, 지붕 슬래브 돌출, 가로 띠
  - 극장 앞 세로 간판 탑, 광장 입구 양쪽의 구기(Googie) 탑
  - 키 큰 야자수가 늘어선 대로, 원형 교차로와 분수, 축 끝의 상징 건물, 뒤의 큰 산
  - 핑크 지붕 주유소, 클래식 자동차, 금색·빨강·검정 증기기관차
  - 채도 높은 핑크·민트·크림·청록·빨강. 값은 0.85 이하로 둔다. 더 밝으면 AgX가 눌러 파스텔이 바랜다
기존 요구도 지킨다: 남쪽은 해변 없이 바로 바다.

배치 (Blender 좌표, Z 위, 남쪽 -y가 바다)
  바다 | 호안 y=-60 | 산책로 -60~-52 | 해안도로 -52~-40 | 대로(남북, x -10~10) -40~30
  원형 교차로 (0, 40) | 동서 도로 y 30~50 | 축 끝 미술관 y 58~82 | 산 y 350~650

실행: Blender에서 exec(open(이 파일).read())
"""

import math

import bmesh
import bpy
from mathutils import Vector

CURB = 0.15
GROUND = 4.5
FLOOR = 3.5
SUN_THREE = (-0.35, 0.82, 0.45)  # src/data/environment.ts NOON.sunDirection
SUN_DIR = Vector((SUN_THREE[0], -SUN_THREE[2], SUN_THREE[1])).normalized()

scene = bpy.context.scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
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


def mat(name, rgb, emit=0.0, rough=0.8, metal=0.0):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in [n for n in nt.nodes if n.type not in {"BSDF_PRINCIPLED", "OUTPUT_MATERIAL"}]:
        nt.nodes.remove(n)
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Emission Strength"].default_value = emit
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
    _mats[name] = m
    return m


def link(ob, c, m=None, props=None):
    for old in ob.users_collection:
        old.objects.unlink(ob)
    c.objects.link(ob)
    if m is not None:
        ob.data.materials.clear()
        ob.data.materials.append(m)
    for k, v in (props or {}).items():
        ob[k] = v
    return ob


def box(name, c, x0, y0, z0, x1, y1, z1, m, props=None):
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


def cyl(name, c, x, y, z0, r, h, m, verts=24, props=None, r_top=None):
    if r_top is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=(x, y, z0 + h / 2))
    else:
        bpy.ops.mesh.primitive_cone_add(
            vertices=verts, radius1=r, radius2=r_top, depth=h, location=(x, y, z0 + h / 2)
        )
    ob = bpy.context.active_object
    ob.name = name
    bpy.ops.object.transform_apply(location=False)
    return link(ob, c, m, props)


_ROT = {
    "y-": (math.pi / 2, 0, 0),
    "y+": (math.pi / 2, 0, math.pi),
    "x+": (math.pi / 2, 0, math.pi / 2),
    "x-": (math.pi / 2, 0, -math.pi / 2),
}


def plane(name, c, center, w, h, facing, m, props=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(
        [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]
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
    "asphalt": mat("ref_asphalt", (0.22, 0.22, 0.23), rough=0.9),
    "walk": mat("ref_sidewalk", (0.62, 0.56, 0.5)),
    "curb_red": mat("ref_curb_red", (0.75, 0.3, 0.25)),
    "sand": mat("ref_sand", (0.85, 0.76, 0.6), rough=0.95),
    "pink": mat("ref_pink", (0.85, 0.32, 0.4)),
    "mint": mat("ref_mint", (0.25, 0.7, 0.58)),
    "cream": mat("ref_cream", (0.85, 0.74, 0.55)),
    "teal": mat("ref_teal", (0.04, 0.5, 0.55)),
    "red": mat("ref_red", (0.7, 0.06, 0.05)),
    "yellow": mat("ref_yellow", (0.9, 0.62, 0.15)),
    "white": mat("ref_white", (0.8, 0.79, 0.76)),
    "shop": mat("ref_shopfront", (0.1, 0.12, 0.14), rough=0.15),
    "window": mat("ref_window", (0.2, 0.25, 0.3), rough=0.1),
    "screen": mat("ref_screen", (0.55, 0.62, 0.8), emit=0.8, rough=0.3),  # 영상 전 자리
    "sign": mat("ref_sign_white", (1.0, 0.97, 0.9), emit=1.5),
    "water": mat("ref_fountain_water", (0.3, 0.75, 0.85), rough=0.05),
    "sea": mat("ref_sea", (0.0, 0.18, 0.28), rough=0.05),
    "trunk": mat("ref_palm_trunk", (0.45, 0.36, 0.26)),
    "leaf": mat("ref_palm_leaf", (0.06, 0.25, 0.05), rough=0.7),
    "mountain": mat("ref_mountain", (0.42, 0.3, 0.2), rough=0.95),
    "gold": mat("ref_gold", (0.9, 0.65, 0.25), rough=0.3, metal=1.0),
    "black": mat("ref_black", (0.04, 0.04, 0.05), rough=0.4),
    "chrome": mat("ref_chrome", (0.8, 0.8, 0.82), rough=0.15, metal=1.0),
    "rail": mat("ref_rail", (0.35, 0.35, 0.35), rough=0.35, metal=1.0),
    "car_mint": mat("ref_car_mint", (0.25, 0.62, 0.6), rough=0.25),
    "car_green": mat("ref_car_green", (0.35, 0.55, 0.42), rough=0.25),
    "car_pink": mat("ref_car_pink", (0.95, 0.6, 0.7), rough=0.25),
}

# ---- 바닥 ----
ground = coll("ground")
box("ref_land", ground, -160, -52, -0.2, 160, 220, 0, M["asphalt"])
box("ref_promenade", ground, -160, -60, 0, 160, -52, CURB, M["walk"])
box("ref_seawall", ground, -160, -61, -4, 160, -60, CURB, M["cream"])
box("ref_sea", ground, -800, -600, -1.4, 800, -61, -1.2, M["sea"])
# 블록과 인도 (도로는 그 사이의 빈 곳): 대로 x ±8 (차양이 2.2m 나와서 인도를 4m로 넓혔다), 동서 도로 y 30~50, 해안도로 y -52~-40
for name, r in {
    "lot_sw": (-160, -40, -8, 30),
    "lot_se": (8, -40, 160, 30),
    "lot_n": (-160, 50, 160, 220),
}.items():
    box("ref_" + name, ground, r[0], r[1], 0, r[2], r[3], CURB, M["walk"])
# 대로 인도 가장자리의 빨간 연석 (레퍼런스 1)
for x in (-8.15, 8.15):
    box(f"ref_curb_{x}", ground, x - 0.15, -40, 0, x + 0.15, 30, CURB + 0.01, M["curb_red"])
# 동서 도로는 블록 너머 사막으로 이어진다
box("ref_desert", ground, -900, 220, -0.3, 900, 900, -0.1, M["sand"])

# ---- 원형 교차로와 분수 (광장) ----
plaza = coll("plaza")
cyl("plaza_island", plaza, 0, 40, 0, 7, CURB, M["walk"], verts=48)
cyl("fountain_basin", plaza, 0, 40, CURB, 4.5, 0.6, M["cream"], verts=40)
cyl("fountain_water", plaza, 0, 40, CURB + 0.6, 4.2, 0.02, M["water"], verts=40)
cyl("fountain_tier1", plaza, 0, 40, CURB, 0.6, 2.2, M["cream"])
cyl("fountain_bowl", plaza, 0, 40, CURB + 2.2, 1.8, 0.35, M["cream"], r_top=1.1)
cyl("fountain_tier2", plaza, 0, 40, CURB + 2.5, 0.3, 1.4, M["cream"])
cyl("fountain_top", plaza, 0, 40, CURB + 3.9, 0.8, 0.25, M["cream"], r_top=0.4)


# ---- 건물 ----
buildings = coll("buildings")
windows = coll("windows")
signs = coll("signs")
_seed = [0]


def shop_building(name, space, face, x0, y0, x1, y1, floors, wall, trim, round_corner=None):
    """레트로 상가 하나: 본체, 지붕 슬래브 돌출, 가로 띠, 점포 유리, 차양, 위층 창."""
    h = GROUND + (floors - 1) * FLOOR
    props = {"space": space} if space else None
    if round_corner:
        # 한 모서리를 반지름 R의 원기둥으로 둥글린다 (스트림라인 모던)
        R = min(x1 - x0, y1 - y0) * 0.35
        cx = x0 + R if "w" in round_corner else x1 - R
        cy = y0 + R if "s" in round_corner else y1 - R
        if "w" in round_corner:
            box(name, buildings, x0 + R, y0, CURB, x1, y1, CURB + h, M[wall], props)
        else:
            box(name, buildings, x0, y0, CURB, x1 - R, y1, CURB + h, M[wall], props)
        if "s" in round_corner:
            box(name + "_b", buildings, min(cx, x0 + 0.01) if "w" in round_corner else cx, y0 + R,
                CURB, x0 + R if "w" in round_corner else x1, y1, CURB + h, M[wall])
        else:
            box(name + "_b", buildings, x0 if "w" in round_corner else cx, y0,
                CURB, x0 + R if "w" in round_corner else x1, y1 - R, CURB + h, M[wall])
        cyl(name + "_round", buildings, cx, cy, CURB, R, h, M[wall], verts=32)
        cyl(name + "_round_band", buildings, cx, cy, CURB + GROUND - 0.6, R + 0.25, 0.6, M[trim], verts=32)
    else:
        box(name, buildings, x0, y0, CURB, x1, y1, CURB + h, M[wall], props)
    # 지붕 슬래브: 사방으로 0.6m 돌출 (레퍼런스 3의 납작한 처마)
    box(name + "_roof", buildings, x0 - 0.6, y0 - 0.6, CURB + h, x1 + 0.6, y1 + 0.6, CURB + h + 0.35, M[trim])

    ax, sign = face[0], (1 if face[1] == "+" else -1)
    if ax == "y":
        fy = y1 if sign > 0 else y0
        width, c = x1 - x0, (x0 + x1) / 2
        at = lambda off, z: (c, fy + sign * off, z)  # noqa: E731
        span = lambda off, z0_, z1_, depth: box(  # noqa: E731
            "", buildings, x0 + 0.5, min(fy, fy + sign * depth), z0_, x1 - 0.5, max(fy, fy + sign * depth), z1_, M[trim]
        )
    else:
        fx = x1 if sign > 0 else x0
        width, c = y1 - y0, (y0 + y1) / 2
        at = lambda off, z: (fx + sign * off, c, z)  # noqa: E731
        span = lambda off, z0_, z1_, depth: box(  # noqa: E731
            "", buildings, min(fx, fx + sign * depth), y0 + 0.5, z0_, max(fx, fx + sign * depth), y1 - 0.5, z1_, M[trim]
        )
    # 점포 유리와 차양
    plane(f"{name}_shop", buildings, at(0.02, CURB + 1.8), width - 3, 3.0, face, M["shop"])
    aw = span(0, CURB + 3.3, CURB + 3.5, 2.2)
    aw.name = f"{name}_awning"
    # 가로 띠 (1층과 2층 사이)
    band = span(0, CURB + GROUND - 0.5, CURB + GROUND, 0.25)
    band.name = f"{name}_band"
    if floors > 1:
        _seed[0] += 1
        wh = h - GROUND - 0.8
        plane(f"win_{name}", windows, at(0.03, CURB + GROUND + 0.2 + wh / 2), width - 3, wh, face, M["window"],
              {"window": True, "cols": max(1, round((width - 3) / 2.5)), "rows": floors - 1, "seed": _seed[0]})


# 대로 서쪽 (동쪽을 본다)
shop_building("bld_gas_kiosk", "", "x+", -34, -38, -24, -30, 1, "cream", "pink")
shop_building("bld_cafe", "cafe", "x+", -30, -26, -12, -8, 2, "pink", "cream")
shop_building("bld_senior", "senior-center", "x+", -28, -4, -12, 10, 1, "mint", "cream")
shop_building("bld_company", "company", "x+", -32, 14, -12, 28, 2, "cream", "red", round_corner="ne")
# 대로 동쪽 (서쪽을 본다)
shop_building("bld_cinema", "cinema", "x-", 12, -30, 32, -8, 2, "cream", "pink")
shop_building("bld_filler_e1", "", "x-", 12, -4, 26, 9, 1, "yellow", "teal")
shop_building("bld_court", "court", "x-", 12, 13, 32, 28, 2, "white", "teal", round_corner="nw")
# 동서 도로 북쪽 (남쪽을 본다) — 축 끝 미술관과 양옆 상가
shop_building("bld_museum", "museum", "y-", -18, 58, 18, 82, 2, "teal", "white")
shop_building("bld_filler_nw", "", "y-", -52, 54, -26, 70, 2, "pink", "cream", round_corner="se")
shop_building("bld_filler_ne", "", "y-", 26, 54, 52, 70, 2, "mint", "red", round_corner="sw")
# 동서 도로 남쪽 바깥 (북쪽을 본다)
shop_building("bld_filler_sw", "", "y+", -64, 6, -40, 26, 1, "yellow", "red")
shop_building("bld_filler_se", "", "y+", 40, 6, 64, 26, 2, "pink", "teal")

# 주유소 캐노피 (레퍼런스 5): 핑크 지붕, 흰 기둥 넷, 펌프 둘
box("gas_canopy", buildings, -40, -40, CURB + 4.2, -18, -28, CURB + 4.8, M["pink"])
for x in (-38.5, -19.5):
    for y in (-38.5, -29.5):
        box(f"gas_col_{x}_{y}", buildings, x - 0.3, y - 0.3, CURB, x + 0.3, y + 0.3, CURB + 4.2, M["white"])
for x in (-21, -37):
    box(f"gas_pump_{x}", buildings, x - 0.4, -37, CURB, x + 0.4, -36.3, CURB + 1.8, M["pink"])

# 극장 세로 간판 탑 (레퍼런스 1)
box("cinema_pylon", signs, 11.2, -12, CURB + 3, 12.4, -9, CURB + 17, M["pink"], {"object": "cinema-sign"})
box("cinema_pylon_cap", signs, 11.0, -12.2, CURB + 17, 12.6, -8.8, CURB + 18.2, M["mint"])
box("cinema_marquee", signs, 9.6, -24, CURB + 4.6, 12, -14, CURB + 6.6, M["sign"])
# 광장 입구 양쪽 구기 탑 (레퍼런스 3)
for x in (-13, 13):
    cyl(f"googie_mast_{x}", signs, x, 32, CURB, 0.5, 14, M["red"])
    cyl(f"googie_ring_{x}", signs, x, 32, CURB + 9, 1.6, 0.5, M["teal"])
    box(f"googie_fin_{x}", signs, x - 0.2, 30.5, CURB + 11, x + 0.2, 33.5, CURB + 16, M["cream"])
    cyl(f"googie_star_{x}", signs, x, 32, CURB + 16.3, 0.6, 1.0, M["gold"], verts=8, r_top=0.0)
# 대형 전광판: 박물관과 정육점 사이 빈터에 기둥을 세우고 판은 두 지붕 위로 올린다.
# 정육점 정면 앞에 세웠을 때는 차양과 겹쳐 건물에 붙어 보였다
box("billboard_pole", signs, 21.4, 56, CURB, 22.6, 57, CURB + 9.3, M["chrome"], {"object": "billboard"})
box("billboard_frame", signs, 15, 56.2, CURB + 9.3, 29, 57.2, CURB + 17.3, M["chrome"])
plane("billboard_screen", signs, (22, 56.18, CURB + 13.3), 13.4, 7.4, "y-", M["screen"], {"object": "billboard"})

# ---- 길거리 오브젝트 ----
props_c = coll("props")
box("adboard", props_c, 20, -57.3, CURB, 22, -57, CURB + 2.6, M["teal"], {"object": "adboard"})
cyl("trashcan", props_c, -8, -57, CURB, 0.3, 0.9, M["pink"], props={"object": "trashcan"})


def classic_car(name, x, y, heading, m):
    """둥근 50년대 세단. heading: 'x' 또는 'y' 방향으로 길다."""
    L, W = 5.2, 2.0
    if heading == "x":
        b = box(name, props_c, x - L / 2, y - W / 2, 0.35, x + L / 2, y + W / 2, 1.15, m)
        box(name + "_cab", props_c, x - 1.3, y - W / 2 + 0.15, 1.15, x + 0.9, y + W / 2 - 0.15, 1.7, M["white"])
        box(name + "_bumper", props_c, x - L / 2 - 0.1, y - W / 2, 0.35, x + L / 2 + 0.1, y + W / 2, 0.5, M["chrome"])
        wheels = [(x + dx, y + dy) for dx in (-1.6, 1.6) for dy in (-W / 2, W / 2)]
    else:
        b = box(name, props_c, x - W / 2, y - L / 2, 0.35, x + W / 2, y + L / 2, 1.15, m)
        box(name + "_cab", props_c, x - W / 2 + 0.15, y - 1.3, 1.15, x + W / 2 - 0.15, y + 0.9, 1.7, M["white"])
        box(name + "_bumper", props_c, x - W / 2, y - L / 2 - 0.1, 0.35, x + W / 2, y + L / 2 + 0.1, 0.5, M["chrome"])
        wheels = [(x + dx, y + dy) for dx in (-W / 2, W / 2) for dy in (-1.6, 1.6)]
    for i, (wx, wy) in enumerate(wheels):
        w = cyl(f"{name}_wheel{i}", props_c, wx, wy, 0.0, 0.38, 0.3, M["black"], verts=16)
        w.rotation_euler = (0, math.pi / 2, 0) if heading == "y" else (math.pi / 2, 0, 0)
        w.location.z = 0.38
    return b


classic_car("car_start", -8, -44, "x", M["car_mint"])  # 첫 장면 옆 (레퍼런스 1)
classic_car("car_2", -8.2, -20, "y", M["car_mint"])
classic_car("car_3", 8.2, 4, "y", M["car_green"])
classic_car("car_4", -8.2, 18, "y", M["car_pink"])

# 증기기관차 (레퍼런스 4): 해안도로 가운데 선로
for y in (-46.7, -45.3):
    box(f"ref_rail_{y}", props_c, -160, y - 0.06, 0, 160, y + 0.06, 0.1, M["rail"])
TX, TY = 30, -46
cyl("train_boiler", props_c, TX, TY, 1.6, 1.0, 6.0, M["black"], props={"object": "train"})
bpy.context.active_object.rotation_euler = (0, math.pi / 2, 0)
bpy.context.active_object.location = (TX - 1, TY, 2.4)
for i, x in enumerate((TX - 3.2, TX - 0.5, TX + 1.2)):
    cyl(f"train_band{i}", props_c, x, TY, 0, 1.06, 0.15, M["gold"])
    ob = bpy.context.active_object
    ob.rotation_euler = (0, math.pi / 2, 0)
    ob.location = (x, TY, 2.4)
cyl("train_stack", props_c, TX - 3.0, TY, 3.3, 0.35, 1.8, M["gold"], r_top=0.6)
cyl("train_dome", props_c, TX - 1.0, TY, 3.3, 0.45, 0.6, M["gold"], r_top=0.3)
box("train_cab", props_c, TX + 2, TY - 1.2, 1.2, TX + 4.6, TY + 1.2, 4.2, M["red"])
box("train_cab_roof", props_c, TX + 1.8, TY - 1.4, 4.2, TX + 4.8, TY + 1.4, 4.45, M["black"])
box("train_frame", props_c, TX - 4.2, TY - 1.1, 0.9, TX + 4.6, TY + 1.1, 1.3, M["red"])
box("train_catcher", props_c, TX - 5.0, TY - 1.0, 0.15, TX - 4.2, TY + 1.0, 1.0, M["red"])
for i, (x, r) in enumerate(((TX - 2.6, 0.55), (TX - 0.6, 0.85), (TX + 1.6, 0.85), (TX + 3.6, 0.55))):
    for side in (-1, 1):
        w = cyl(f"train_wheel{i}_{side}", props_c, x, TY + side * 1.15, 0, r, 0.2, M["red"])
        w.rotation_euler = (math.pi / 2, 0, 0)
        w.location = (x, TY + side * 1.15, r)

# ---- 야자수: 키 크고 가는 줄기, 늘어진 잎 (레퍼런스 1·2) ----
palms = coll("palms")
bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.3, radius2=0.18, depth=15, location=(0, 0, 7.5))
trunk = bpy.context.active_object
bpy.ops.object.transform_apply(location=True)
trunk.data.name = "ref_palm_trunk"
trunk.data.materials.append(M["trunk"])
crown_me = bpy.data.meshes.new("ref_palm_crown")
bm = bmesh.new()
for i in range(8):
    leaf = bmesh.ops.create_cube(bm, size=1.0)["verts"]
    bmesh.ops.scale(bm, vec=(0.6, 4.2, 0.08), verts=leaf)
    bmesh.ops.translate(bm, vec=(0, 2.1, 0), verts=leaf)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Vector((1, 0, 0)).to_track_quat("X", "Z").to_matrix()
                     @ __import__("mathutils").Matrix.Rotation(math.radians(-28), 3, "X"), verts=leaf)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(i * math.pi / 4, 3, "Z"),
                     verts=leaf)
bmesh.ops.translate(bm, vec=(0, 0, 15), verts=bm.verts)
bm.to_mesh(crown_me)
bm.free()
crown_me.materials.append(M["leaf"])
spots = [(x, -56) for x in range(-150, 151, 15)]  # 산책로
spots += [(s * 12.5, y) for s in (-1, 1) for y in range(-36, 29, 11)]  # 대로 양쪽 (레퍼런스 1)
spots += [(x, 52) for x in (-70, -60, 60, 70)] + [(x, 28) for x in (-36, 36)]
for i, (x, y) in enumerate(spots):
    for data, kind in ((trunk.data, "trunk"), (crown_me, "crown")):
        ob = bpy.data.objects.new(f"palm_{kind}_{i}", data)
        ob.location = (x, y, CURB)
        ob.rotation_euler = (0, 0, (i * 0.7) % (2 * math.pi))
        palms.objects.link(ob)
bpy.data.objects.remove(trunk)

# ---- 산 (레퍼런스 1·3): 대로 축 뒤로 크게 ----
mountains = coll("mountains")
for i, (x, y, rx, ry, h) in enumerate(
    [(-420, 520, 300, 140, 230), (-80, 600, 340, 160, 300), (260, 540, 280, 130, 250),
     (560, 470, 240, 120, 180), (-700, 430, 220, 110, 160)]
):
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=1, radius2=0.05, depth=1, location=(x, y, h / 2 - 20))
    mt = bpy.context.active_object
    mt.name = f"mountain_{i}"
    mt.scale = (rx, ry, h)
    bpy.ops.object.transform_apply(scale=True)
    link(mt, mountains, M["mountain"])

# ---- 조명과 카메라 ----
light_c = coll("light")
sun_data = bpy.data.lights.new("sun", "SUN")
sun_data.color = (1.0, 0.953, 0.878)  # #fff3e0
sun_data.energy = 4.0
sun = bpy.data.objects.new("sun", sun_data)
light_c.objects.link(sun)
sun.rotation_euler = SUN_DIR.to_track_quat("Z", "Y").to_euler()
cam_data = bpy.data.cameras.new("player")
cam_data.lens = 20
cam = bpy.data.objects.new("player_cam", cam_data)
light_c.objects.link(cam)
cam.location = (-6, -55, 1.65 + CURB)
cam.rotation_euler = (math.radians(90), 0, 0)
scene.camera = cam

# 월드: 맑은 하늘 (HDRI 없음)
w = scene.world or bpy.data.worlds.new("World")
scene.world = w
w.use_nodes = True
nt = w.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
sky = nt.nodes.new("ShaderNodeTexSky")
bg = nt.nodes.new("ShaderNodeBackground")
out = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(sky.outputs[0], bg.inputs[0])
nt.links.new(bg.outputs[0], out.inputs[0])
try:
    sky.sun_elevation = math.asin(SUN_DIR.z)
    sky.sun_rotation = math.atan2(SUN_DIR.x, SUN_DIR.y)
except AttributeError:
    pass

print("plaza-ref:", len(bpy.data.objects), "objects")
