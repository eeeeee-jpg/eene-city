"""
영화관 전면을 옛 미국 극장식으로 다시 짓는다 (참조: 사용자가 준 극장 사진 3장, 2026-12-21).
  - 인도 위로 튀어나온 사다리꼴 간판 지붕(마키): 흰 글자판, 아래 전구 줄, 네온 띠
  - 그 위에 선 세로 간판
  - 문 두 쌍 사이, 밖으로 나온 매표소와 "TICKETS" 등판
  - 불 켜진 포스터 함
1층 유리와 안쪽 방은 없앤다(매표소가 밖으로 나왔다).
  exec(open(이 파일).read(), {"SPACE": "plaza"})   # 또는 "plaza-ref"
다시 실행하면 cinema_front를 지우고 새로 만든다.

로컬 좌표: x는 정면을 보는 사람의 오른쪽, -y는 건물 밖, z는 인도에서 위.
"""

import os

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
exec(open(os.path.join(ROOT, "scripts", "bake", "lib.py"), encoding="utf-8").read())

SPACE = globals().get("SPACE", "plaza")
CFG = {
    "plaza": {
        "origin": (34.0, 23.5, 0.15),  # 정면 벽 가운데, 인도 높이
        "width": 15,
        "wall_top": 3.78,  # 2층부터는 기존 벽돌과 창을 둔다
        "blade_top": 12.4,
        "blade_turn": 0,  # 광장에서 정면으로 다가온다
        "doors": (1.2, 3.2),
        "posters": (6.2,),
        "marquee": (4.8, 3.3, 3.0),  # 벽 쪽 반폭, 앞쪽 반폭, 내민 길이
        "wall": (0.33, 0.03, 0.035),
        "base": (0.02, 0.02, 0.022),
        "accent": (0.9, 0.62, 0.12),
        "remove": ("shop_bld_cinema", "glass_bld_cinema", "room_bld_cinema", "bld_cinema_o3_1_2", "bld_cinema_o3_2_2"),
        "trim": None,
        "collection": "shopfront",
    },
    "plaza-ref": {
        "origin": (12.0, -19.0, 0.15),
        "width": 22,
        "wall_top": 8.35,  # 정면 전체를 새 벽으로 덮는다
        "blade_top": 12.6,
        "blade_turn": 90,  # 대로를 따라 걷는 사람이 옆에서 읽는다
        "doors": (1.4, 3.6),
        "posters": (8.2, 9.9),
        "marquee": (5.6, 4.0, 3.0),
        "wall": (0.86, 0.47, 0.55),
        "base": (0.1, 0.42, 0.42),
        "accent": (0.1, 0.62, 0.6),
        "remove": (
            "cinema_pylon", "cinema_pylon_cap", "cinema_marquee", "sign_bld_cinema", "bld_cinema_awning",
            "bld_cinema_band", "glass_bld_cinema", "win_bld_cinema", "room_bld_cinema",
        ),
        "trim": "front_bld_cinema",  # 건물 둘레 장식이 한 메시라, 정면 앞으로 나온 면만 지운다
        "collection": "signs",
    },
}[SPACE]
W = CFG["width"]
HW = W / 2
TOP = CFG["wall_top"]
OX, OY, OZ = CFG["origin"]
PLACE = Matrix.Translation((OX, OY, OZ)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")  # 두 버전 모두 정면이 -X를 본다

# ---- 치우기 ----
for n in ("cinema_front", *CFG["remove"]):
    o = bpy.data.objects.get(n)
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
if CFG["trim"] and CFG["trim"] in bpy.data.objects:
    o = bpy.data.objects[CFG["trim"]]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    gone = [
        f for f in bm.faces
        if (c := o.matrix_world @ f.calc_center_median()).x < OX + 0.02 and abs(c.y - OY) < HW + 0.2
    ]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(o.data)
    bm.free()
purge()

# ---- 재질 ----
P = "cin_"
WALL = simple_mat(P + "wall", CFG["wall"], 0.32)
BASE = simple_mat(P + "base", CFG["base"], 0.2)
CREAM = simple_mat(P + "cream", (0.82, 0.76, 0.62), 0.5)
DARK = simple_mat(P + "dark", (0.03, 0.03, 0.035), 0.4)
WOOD = simple_mat(P + "wood", (0.3, 0.14, 0.05), 0.45)
BRASS = simple_mat(P + "brass", (0.75, 0.55, 0.2), 0.3, metal=1.0)
GLASS_DARK = simple_mat(P + "glass_dark", (0.02, 0.025, 0.03), 0.06)
GLASS = simple_mat(P + "glass", (0.75, 0.85, 0.85), 0.05, alpha=0.22)
RED = simple_mat(P + "red", (0.5, 0.03, 0.03), 0.3)
INK_RED = simple_mat(P + "ink_red", (0.55, 0.02, 0.02), 0.6)
INK = simple_mat(P + "ink", (0.02, 0.02, 0.02), 0.6)
BOARD = simple_mat(P + "board", (0.95, 0.93, 0.86), 0.5, emit=0.25)  # 글자판. 밝으면 번져서 글자가 묻힌다
BULB = simple_mat(P + "bulb", (1.0, 0.72, 0.3), 0.3, emit=5.0)
NEON_A = simple_mat(P + "neon_a", (1.0, 0.3, 0.08), 0.3, emit=4.0)
NEON_B = simple_mat(P + "neon_b", CFG["accent"], 0.3, emit=4.0)
SIGN_RED = simple_mat(P + "sign_red", (0.85, 0.05, 0.05), 0.4, emit=0.5)
SIGN_WHITE = simple_mat(P + "sign_white", (1.0, 0.97, 0.9), 0.4, emit=1.8)
WARM = simple_mat(P + "warm", (1.0, 0.8, 0.55), 0.5, emit=1.2)

parts = []  # 로컬 상자
extra = []  # (메시, 행렬): 글자, 전구, 기운 면


def B(x0, x1, y0, y1, z0, z1, m):
    parts.append((x0, y0, z0, x1, y1, z1, m))


def text(body, font, height, m, fit=None, depth=0.03):
    """가운데 아래가 원점인 글자 메시. fit보다 넓으면 가로로 줄인다."""
    me = text_mesh("cin_t", body, font, height, depth, m, res=3 if height < 0.5 else 5)
    xs = [v.co.x for v in me.vertices]
    wide = max(xs) - min(xs)
    if fit and wide > fit:
        me.transform(Matrix.Diagonal((fit / wide, 1, 1, 1)))
    return me


def T(body, font, height, x, y, z, m, fit=None, at=Matrix()):
    extra.append((text(body, font, height, m, fit), at @ Matrix.Translation((x, y, z))))


def prism(pts, z0, z1, m):
    """평면 다각형(반시계)을 위로 세운 기둥"""
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z0)) for x, y in pts]
    hi = [bm.verts.new((x, y, z1)) for x, y in pts]
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(hi)
    n = len(pts)
    for i in range(n):
        bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    me = bpy.data.meshes.new("cin_prism")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    return me


def bulbs(points, r, m=None):
    bm = bmesh.new()
    for p in points:
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation(p))
    me = bpy.data.meshes.new("cin_bulbs")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m or BULB)
    return me


# ---- 벽 ----
B(-HW, HW, -0.22, 0.02, 0, 0.55, BASE)
B(-HW, HW, -0.2, 0.02, 0.55, TOP, WALL)
B(-HW - 0.05, HW + 0.05, -0.26, 0.02, TOP, TOP + 0.14, CREAM)
D0, D1 = CFG["doors"]
ENT = D1 + 0.25  # 입구 반폭
for sx in (-1, 1):  # 입구 밖 벽의 세로 띠
    x = ENT + 0.5
    while x < HW - 0.2:
        B(sx * x - 0.09, sx * x + 0.09, -0.25, -0.2, 0.55, min(TOP, 3.2), CREAM)
        x += 1.15
if TOP > 5:  # 위층: 창 없는 극장 벽. 가로 줄과 세로 홈
    for z in (5.6, 5.85, 6.1):
        for sx in (-1, 1):
            B(sx * 1.6, sx * HW, -0.23, -0.2, z, z + 0.09, NEON_B if z == 5.85 else CREAM)
    for k in range(-2, 3):
        B(k * 0.36 - 0.07, k * 0.36 + 0.07, -0.27, -0.2, 5.0, TOP, CREAM)
else:  # 세로 간판 뒤, 가운데 창 자리를 막는 벽기둥
    B(-1.15, 1.15, -0.24, 0.02, TOP + 0.14, CFG["blade_top"] - 1.6, WALL)

# ---- 문 두 쌍 ----
B(-ENT, ENT, -0.27, -0.2, 2.62, 3.2, DARK)  # 문 위 띠
B(-ENT + 0.1, ENT - 0.1, -0.29, -0.27, 2.72, 3.1, WARM)
for sx in (-1, 1):
    B(sx * D0 - 0.08, sx * D0 + 0.08, -0.3, -0.2, 0, 2.62, CREAM)
    B(sx * D1 - 0.08, sx * D1 + 0.08, -0.3, -0.2, 0, 2.62, CREAM)
    half = (D1 - D0 - 0.16) / 2
    for k in range(2):
        a = sx * (D0 + 0.08 + k * half) + (0 if sx > 0 else -half)
        b = a + half
        B(a + 0.01, b - 0.01, -0.27, -0.2, 0.04, 2.58, WOOD)
        B(a + 0.13, b - 0.13, -0.285, -0.27, 0.95, 2.4, GLASS_DARK)
        B(a + 0.01, b - 0.01, -0.285, -0.27, 0.04, 0.3, BRASS)
        handle = (b - 0.1 if k == 0 else a + 0.1) if sx > 0 else (a + 0.1 if k == 0 else b - 0.1)  # 두 문짝이 만나는 쪽. 왼쪽 문은 순서가 반대
        B(handle - 0.02, handle + 0.02, -0.33, -0.27, 0.95, 1.45, BRASS)

# ---- 매표소: 문 사이, 밖으로 나온다 ----
KX, KY = 0.9, -1.75
B(-KX, KX, KY, -0.2, 0, 1.05, RED)
for x in (-0.6, -0.2, 0.2, 0.6):
    B(x - 0.04, x + 0.04, KY - 0.02, KY, 0.1, 0.95, WARM)
for y in (-1.4, -1.0, -0.6):
    for sx in (-1, 1):
        B(sx * KX - 0.02 * (sx < 0), sx * KX + 0.02 * (sx > 0), y - 0.04, y + 0.04, 0.1, 0.95, WARM)
B(-KX - 0.1, KX + 0.1, KY - 0.12, -0.2, 1.05, 1.12, CREAM)  # 창구 선반
for sx in (-1, 1):
    B(sx * KX - 0.04, sx * KX + 0.04, KY - 0.0, KY + 0.08, 1.12, 2.2, BRASS)
B(-KX, KX, KY + 0.03, KY + 0.05, 1.3, 2.2, GLASS)  # 앞 유리. 아래는 표 내주는 틈
for sx in (-1, 1):
    B(sx * KX - 0.01, sx * KX + 0.01, KY + 0.08, -0.2, 1.12, 2.2, GLASS)
B(-KX + 0.05, KX - 0.05, KY + 0.1, -0.22, 2.17, 2.2, WARM)  # 안쪽 천장등
B(-0.3, 0.3, -1.3, -0.9, 1.12, 1.3, DARK)  # 발권기
B(-KX - 0.14, KX + 0.14, KY - 0.14, -0.2, 2.2, 2.36, RED)
B(-0.86, 0.86, KY - 0.02, KY + 0.28, 2.4, 2.98, DARK)  # TICKETS 등판
B(-0.74, 0.74, KY - 0.04, KY - 0.02, 2.5, 2.88, SIGN_RED)
for z in (2.44, 2.9):
    B(-0.8, 0.8, KY - 0.05, KY - 0.02, z, z + 0.035, BULB)
for x in (-0.8, 0.765):
    B(x, x + 0.035, KY - 0.05, KY - 0.02, 2.44, 2.935, BULB)
T("TICKETS", "impact.ttf", 0.26, 0, KY - 0.04, 2.56, SIGN_WHITE, fit=1.3)

# ---- 포스터 함: 사용자가 준 포스터 한 장을 모든 함에 건다 (assets-src/posters/mr-snow.png, 2:3) ----
POSTER = image_mat(P + "poster", bpy.data.images.load(os.path.join(ROOT, "assets-src", "posters", "mr-snow.png"), check_existing=True), 0.5, emit=0.15)
# 함의 불빛은 약하게. 세면 포스터의 흰 글자와 테두리가 번진다
CASE_LIGHT = simple_mat(P + "case_light", (1.0, 0.85, 0.65), 0.5, emit=0.3)
CASE_INK = simple_mat(P + "case_ink", (0.95, 0.93, 0.88), 0.6, emit=0.2)
spots = [sx * p for p in CFG["posters"] for sx in (-1, 1)]
for i, c in enumerate(spots):
    B(c - 0.62, c + 0.62, -0.3, -0.2, 0.72, 2.6, BRASS)
    B(c - 0.54, c + 0.54, -0.31, -0.3, 0.8, 2.52, CASE_LIGHT)
    quad = [(c - 0.52, -0.315, 0.88), (c + 0.52, -0.315, 0.88), (c + 0.52, -0.315, 2.44), (c - 0.52, -0.315, 2.44)]
    extra.append((quads_mesh("cin_poster", [(quad, (1, 1))], POSTER), Matrix()))
    T("NOW SHOWING" if i < 2 else "COMING SOON", "arialbd.ttf", 0.1, c, -0.3, 2.68, CASE_INK)

# ---- 마키 ----
MA, MB, MD = CFG["marquee"]
MZ0, MZ1 = 3.3, 5.1
extra.append((prism([(-MA, 0), (-MB, -MD), (MB, -MD), (MA, 0)], MZ0, MZ1, RED), Matrix()))
turn = math.atan2(MD, MA - MB)
side_len = math.hypot(MA - MB, MD)
FACES = [
    (Matrix.Translation((0, -MD, 0)), 2 * MB, [("NOW SHOWING", "arialbd.ttf", 0.2, INK), ("ALIEN FRIEND", "impact.ttf", 0.45, INK_RED), ("A PAL FROM VERY FAR AWAY", "arialbd.ttf", 0.18, INK)]),
    (Matrix.Translation(((MA + MB) / 2, -MD / 2, 0)) @ Matrix.Rotation(turn, 4, "Z"), side_len, [("TICKETS", "impact.ttf", 0.48, INK_RED), ("AT THE DOOR", "arialbd.ttf", 0.26, INK)]),
    (Matrix.Translation((-(MA + MB) / 2, -MD / 2, 0)) @ Matrix.Rotation(-turn, 4, "Z"), side_len, [("OPEN", "impact.ttf", 0.48, INK_RED), ("EVERY NITE", "arialbd.ttf", 0.26, INK)]),
]
for m4, length, lines in FACES:
    h = length / 2
    face = [
        (-h + 0.08, -0.05, MZ0 + 0.3, h - 0.08, 0.0, MZ1 - 0.3, BOARD),
        (-h, -0.07, MZ1 - 0.2, h, -0.04, MZ1 - 0.14, NEON_A),
        (-h, -0.07, MZ1 - 0.1, h, -0.04, MZ1 - 0.05, NEON_B),
        (-h, -0.07, MZ0 + 0.22, h, -0.04, MZ0 + 0.27, NEON_A),
    ]
    face += [(-h + 0.08, -0.06, z, h - 0.08, -0.05, z + 0.012, DARK) for z in (MZ0 + 0.6, MZ0 + 0.9, MZ0 + 1.2)]  # 글자 레일
    extra.append((boxes_mesh("cin_face", face, bevel=0), m4))
    extra.append((bulbs([(-h + 0.12 + k * 0.24, -0.07, MZ0 + 0.11) for k in range(int((length - 0.2) / 0.24) + 1)], 0.05), m4))
    z = MZ1 - 0.32 - (MZ1 - MZ0 - 0.6 - sum(size + 0.09 for _, _, size, _ in lines)) / 2  # 글자판 가운데에 모은다
    for body, font, size, m in lines:
        z -= size + 0.09
        T(body, font, size, 0, -0.05, z, m, fit=length - 0.5, at=m4)
# 지붕 밑 전구
soffit = [(x, y, MZ0 - 0.01) for y in (-0.6, -1.4, -2.2) for x in [k * 0.9 for k in range(-5, 6)] if abs(x) < MA - (MA - MB) * (-y / MD) - 0.4]
extra.append((bulbs(soffit, 0.07), Matrix()))

# ---- 세로 간판 ----
BZ0, BZ1 = MZ1, CFG["blade_top"] - 0.75
blade = [
    (-0.75, -0.25, BZ0, 0.75, 0.25, BZ1, RED),
    *[  # 네온 줄: 앞뒤 면의 양옆
        (sx * x0, sy * 0.25, BZ0 + 0.1, sx * x1, sy * 0.28, BZ1, m)
        for sx in (-1, 1) for sy in (-1, 1) for x0, x1, m in ((0.7, 0.75, NEON_B), (0.59, 0.63, NEON_A))
    ],
]
TURN = math.radians(CFG["blade_turn"])
BLADE = Matrix.Translation((0, -1.1 if TURN else -0.5, 0)) @ Matrix.Rotation(TURN, 4, "Z")
extra.append((boxes_mesh("cin_blade", blade, bevel=0), BLADE))
# 둥근 머리: 반원을 세워 두께만큼 민다
arc = [(0.75 * math.cos(math.radians(a)), 0.75 * math.sin(math.radians(a))) for a in range(0, 181, 15)]
UP = Matrix.Rotation(math.pi / 2, 4, "X")  # (x, y, z) → (x, -z, y)
extra.append((prism(arc, -0.25, 0.25, RED), BLADE @ Matrix.Translation((0, 0, BZ1)) @ UP))
rim = [(0.78 * math.cos(math.radians(a)), 0.78 * math.sin(math.radians(a))) for a in range(0, 181, 15)]
inner = [(0.7 * math.cos(math.radians(a)), 0.7 * math.sin(math.radians(a))) for a in range(180, -1, -15)]
extra.append((prism(rim + inner, -0.28, 0.28, NEON_B), BLADE @ Matrix.Translation((0, 0, BZ1)) @ UP))
step = (BZ1 - BZ0 - 0.5) / 6
for k, ch in enumerate("CINEMA"):
    z = BZ1 - 0.2 - (k + 1) * step + 0.12
    T(ch, "BROADW.TTF", step * 0.78, 0, -0.25, z, SIGN_WHITE, at=BLADE)
    if TURN:  # 옆으로 선 간판은 양쪽에서 읽는다
        T(ch, "BROADW.TTF", step * 0.78, 0, -0.25, z, SIGN_WHITE, at=BLADE @ Matrix.Rotation(math.pi, 4, "Z"))
B(-0.12, 0.12, -0.5 if not TURN else -0.4, -0.2, BZ0 + 1.0, BZ0 + 1.15, DARK)  # 벽에 무는 팔
B(-0.12, 0.12, -0.5 if not TURN else -0.4, -0.2, min(BZ1, TOP if TOP > 5 else BZ1) - 0.8, min(BZ1, TOP if TOP > 5 else BZ1) - 0.65, DARK)

# ---- 합치기 ----
items = [(boxes_mesh("cin_boxes", parts, bevel=0), Matrix())] + extra
me = join_meshes("cinema_front", items)
for tmp, _ in items:
    bpy.data.meshes.remove(tmp)
put(me, PLACE, "cinema_front", bpy.data.collections[CFG["collection"]])
print("cinema_front:", SPACE, len(me.polygons), "면")
