"""
초콜릿 자판기. 빈 파일에서 실행하고 assets-src/blend/vending.blend 로 저장한다.
  exec(compile(open(이 파일).read(), "vending", "exec"), {"__name__": "__main__"})
다음: court_lightmap.py (NAME="vending") → export.py (SPACE="vending") → pnpm assets vending

참조(사용자가 준 사진, 2026-12-21): 청록 윗몸과 연어색 아랫몸, 크롬 테, 불 켜진 간판 상자(붉은 굵은 글자가 꽉 찬다),
선반 세 층이 보이는 유리창, 오른쪽 크롬 조작부(표시창, 동전 투입구와 살창, 단추가 든 깊은 틀, 흰 단추, 둥근 다이얼, 반환구),
아래 배출구. 뒤는 청록 널벽과 타일 바닥.

좌표: Blender Z-up, 웹은 (x, z, -y). 자판기 앞면이 y=0 이고 -Y 쪽(웹 +z)에서 본다.
초콜릿, 다이얼 손잡이, 유리는 웹(VendingScene.tsx)이 그린다. 자리는 src/spaces/vending/layout.ts 와 같아야 한다.
"""

import math
import os

import bmesh
import bpy
from mathutils import Matrix

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
exec(open(os.path.join(ROOT, "scripts", "bake", "lib.py"), encoding="utf-8").read())

for c in list(bpy.data.collections):
    if c.name.startswith("vending"):
        for o in list(c.objects):
            bpy.data.objects.remove(o)
purge()
room = coll("vending")

W, D = 0.6275, 0.7  # 반폭, 깊이
S = 0.09  # 옆판 두께. 앞 모서리를 둥글게 굴린다
T = 0.03  # 앞판 두께
LEG, LOW, BAND, UP, TOP = 0.09, 0.60, 0.63, 1.90, 2.20  # 다리, 아랫몸 위, 띠 위, 윗몸 위, 간판 위
TX0, TX1, TZ0, TZ1 = -0.45, 0.07, 0.20, 0.42  # 배출구
WX0, WX1, WZ0, WZ1 = -0.5175, 0.1325, 0.70, 1.86  # 유리창
SHELVES = (0.73, 1.10, 1.47)  # 초콜릿이 서는 높이. layout.ts 의 ROWS 와 같다
PX0, PX1 = 0.1975, 0.5275  # 조작부
PC = (PX0 + PX1) / 2
DIAL = (PC, 0.93)  # layout.ts 의 DIAL 과 같다

# 몸통 칠: 흠집과 녹 자국이 있는 낡은 에나멜 (Poly Haven green_metal_rust 를 회색으로 펴서 색을 곱한다)
# 낡은 에나멜 텍스처는 뺐다 (2026-12-21 사용자: 낡은 텍스쳐 삭제). 깨끗한 단색
TEAL = simple_mat("vend_teal", (0.22, 0.52, 0.5), rough=0.4)
SALMON = simple_mat("vend_salmon", (0.9, 0.37, 0.28), rough=0.4)
SHELL = simple_mat("vend_shell", (0.92, 0.84, 0.66), rough=0.4)  # 간판 상자
CHROME = simple_mat("vend_chrome", (0.8, 0.79, 0.76), rough=0.2, metal=0.8)
STEEL = simple_mat("vend_steel", (0.6, 0.6, 0.57), rough=0.4, metal=1.0)  # 조작부의 무광 판
CREAM = simple_mat("vend_cream", (0.88, 0.8, 0.62), rough=0.5)
WHITE = simple_mat("vend_white", (0.9, 0.88, 0.82), rough=0.3)
DARK = simple_mat("vend_dark", (0.025, 0.025, 0.03), rough=0.5)
RED = simple_mat("vend_red", (0.72, 0.06, 0.04), rough=0.35)
RUBBER = simple_mat("vend_rubber", (0.02, 0.02, 0.02), rough=0.9)
SIGN = simple_mat("vend_sign", (1.0, 0.86, 0.6), emit=3.0)
LETTER = simple_mat("vend_letter", (0.6, 0.02, 0.012), emit=0.05)
LAMP = simple_mat("vend_lamp", (1.0, 0.92, 0.75), emit=8.0)
AMBER = simple_mat("vend_amber", (1.0, 0.55, 0.2), emit=1.6)
BLUE = simple_mat("vend_blue", (0.25, 0.7, 1.0), emit=2.0)
WALL = tex_mat("vend_wall", "painted_plaster_wall", (0.36, 0.52, 0.5))
WALL_LOW = tex_mat("vend_wall_low", "painted_plaster_wall", (0.22, 0.38, 0.37))
FLOOR = tex_mat("vend_floor", "square_tiles", (0.85, 0.72, 0.6))


def R(name, parts, r=0.004, seg=3):
    """[(x0,y0,z0,x1,y1,z1, 재질[, 반지름])] → 모서리를 둥글게 굴린 상자들을 메시 하나로. 면은 평평하고 모서리만 빛을 받는다"""
    items = []
    for p in parts:
        x0, y0, z0, x1, y1, z1, m = p[:7]
        rad = min(p[7] if len(p) > 7 else r, min(x1 - x0, y1 - y0, z1 - z0) * 0.45)
        bm = bmesh.new()
        geo = bmesh.ops.create_cube(bm, size=1.0)
        for v in geo["verts"]:
            v.co = Vector((x0 + (v.co.x + 0.5) * (x1 - x0), y0 + (v.co.y + 0.5) * (y1 - y0), z0 + (v.co.z + 0.5) * (z1 - z0)))
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=rad, segments=seg, profile=0.5, affect="EDGES")
        for f in bm.faces:
            f.smooth = True
        bm.normal_update()
        box_uv(bm)
        me = bpy.data.meshes.new(name + "_part")
        bm.to_mesh(me)
        bm.free()
        me.uv_layers[0].name = "UVMap"
        me.materials.append(m)
        items.append((me, Matrix()))
    joined = join_meshes(name + "_raw", items)
    # 넓은 면의 법선을 세워 평평하게 보이게 한다
    out = modified(joined, "WEIGHTED_NORMAL", keep_sharp=False, weight=100)
    out.name = name
    for me, _ in items:
        bpy.data.meshes.remove(me)
    bpy.data.meshes.remove(joined)
    return put(out, Matrix(), name, room)


def shell(z0, z1, x0, x1, hz0, hz1, m):
    """앞판에 구멍(x0~x1, hz0~hz1) 하나가 뚫린 상자. 옆판은 두껍고 둥글어 몸통 모서리가 된다"""
    y = 0.012  # 앞판은 옆판보다 조금 들어가 있다
    return [
        (-W, 0, z0, -W + S, D, z1, m, 0.04),
        (W - S, 0, z0, W, D, z1, m, 0.04),
        (-W + S - 0.01, D - T, z0, W - S + 0.01, D, z1, m),
        (-W + S - 0.01, y, z0, x0, y + T, z1, m),
        (x1, y, z0, W - S + 0.01, y + T, z1, m),
        (x0, y, z0, x1, y + T, hz0, m),
        (x0, y, hz1, x1, y + T, z1, m),
    ]


def niche(x0, x1, z0, z1, depth, m):
    """구멍 안쪽 벽: 뒤, 바닥, 천장, 양옆"""
    t = 0.02
    return [
        (x0 - t, depth, z0 - t, x1 + t, depth + t, z1 + t, m),
        (x0 - t, T, z0 - t, x1 + t, depth, z0, m),
        (x0 - t, T, z1, x1 + t, depth, z1 + t, m),
        (x0 - t, T, z0, x0, depth, z1, m),
        (x1, T, z0, x1 + t, depth, z1, m),
    ]


def frame(x0, x1, z0, z1, w, out, m, r=0.008):
    """구멍 둘레의 테. 앞으로 out 만큼 나온다"""
    return [
        (x0 - w, -out, z0 - w, x1 + w, 0.02, z0, m, r),
        (x0 - w, -out, z1, x1 + w, 0.02, z1 + w, m, r),
        (x0 - w, -out, z0, x0, 0.02, z1, m, r),
        (x1, -out, z0, x1 + w, 0.02, z1, m, r),
    ]


def disc(name, x, z, r0, r1, y0, y1, m, seg=64):
    """앞을 보는 원판(또는 원뿔대). y0 이 앞"""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r0, depth=y1 - y0)
    for f in bm.faces:
        f.smooth = len(f.verts) == 4
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    me.uv_layers.new(name="UVMap")
    # 원뿔 축(+Z, radius2 쪽)을 앞(-Y)으로 눕힌다
    return put(me, Matrix.Translation((x, (y0 + y1) / 2, z)) @ Matrix.Rotation(math.pi / 2, 4, "X"), name, room)


# ---- 몸통 ----
R("vend_low", shell(LEG, LOW, TX0, TX1, TZ0, TZ1, SALMON) + [(-W + S, T, LEG, W - S, D - T, LEG + T, SALMON)])
R("vend_tray", niche(TX0, TX1, TZ0, TZ1, 0.24, DARK) + frame(TX0, TX1, TZ0, TZ1, 0.028, 0.012, CHROME))
R("vend_band", [(-W - 0.012, -0.014, LOW, W + 0.012, D, BAND, CHROME, 0.012)])
R("vend_up", shell(BAND, UP, WX0, WX1, WZ0, WZ1, TEAL))
cabinet = niche(WX0, WX1, WZ0, WZ1, 0.42, CREAM)
for z in SHELVES:
    cabinet.append((WX0, 0.05, z - 0.014, WX1, 0.42, z, WHITE, 0.003))
    cabinet.append((WX0, 0.04, z - 0.04, WX1, 0.052, z, RED, 0.003))  # 선반 앞 가격 띠
R("vend_cabinet", cabinet, r=0.001, seg=1)
R("vend_window", frame(WX0, WX1, WZ0, WZ1, 0.032, 0.018, CHROME, 0.012))
R("vend_lamp", [(WX0 + 0.03, 0.06, WZ1 - 0.03, WX1 - 0.03, 0.12, WZ1 - 0.008, LAMP)])
R(
    "vend_feet",
    [(sx * 0.48 - 0.045, y - 0.045, 0, sx * 0.48 + 0.045, y + 0.045, LEG, RUBBER, 0.012) for sx in (-1, 1) for y in (0.09, D - 0.09)]
    + [(-W + 0.03, 0.05, LEG - 0.03, W - 0.03, D - 0.03, LEG, DARK)],  # 바닥판 그늘
)
# 문 자물쇠와 문틈
R("vend_lock", [(WX0 - 0.03, -0.006, 1.2, WX0 - 0.014, 0.014, 1.26, CHROME, 0.004), (WX0 - 0.024, -0.008, 1.225, WX0 - 0.02, -0.004, 1.245, DARK, 0.001)])

# ---- 조작부: 위에서 아래로 표시창, 동전 투입구와 살창, 단추가 든 깊은 틀, 흰 단추와 받침, 다이얼, 반환구 ----
F = -0.012  # 조작부 판의 앞면
panel = [(PX0, F, WZ0 - 0.02, PX1, 0.02, WZ1, STEEL, 0.012)]


def bezel(z0, z1, inset, depth, m_frame=CHROME, m_in=DARK, pad=0.03):
    """테 두른 칸. 안쪽이 depth 만큼 들어간 것처럼 어두운 판을 댄다"""
    panel.append((PX0 + pad, F - 0.012, z0, PX1 - pad, F, z1, m_frame, 0.008))
    panel.append((PX0 + pad + inset, F - 0.013 + depth, z0 + inset, PX1 - pad - inset, F - 0.012 + depth + 0.002, z1 - inset, m_in, 0.002))
    return PX0 + pad + inset, PX1 - pad - inset


# 표시창: 붉은 틀 안에 불 켜진 이름표
a, b = bezel(1.755, 1.835, 0.012, -0.004, m_frame=RED, m_in=AMBER)
panel += [(a + 0.012 + i * 0.07, F - 0.019, 1.78, a + 0.06 + i * 0.07, F - 0.016, 1.81, (RED, CREAM, RED)[i], 0.002) for i in range(3)]
# 동전 투입구와 살창
a, b = bezel(1.635, 1.72, 0.01, 0.0)
panel.append((a + 0.012, F - 0.016, 1.665, a + 0.085, F - 0.012, 1.69, RED, 0.002))
panel.append((a + 0.1, F - 0.016, 1.655, a + 0.108, F - 0.012, 1.7, CHROME, 0.001))  # 투입구
panel += [(b - 0.085 + i * 0.016, F - 0.016, 1.652, b - 0.077 + i * 0.016, F - 0.012, 1.703, CHROME, 0.002) for i in range(5)]
# 깊은 틀: 파란 화면, 이름표, 붉은 단추 두 줄
a, b = bezel(1.2, 1.6, 0.016, 0.0, pad=0.045)
w = b - a
panel.append((a + 0.02, F - 0.017, 1.515, b - 0.02, F - 0.012, 1.565, BLUE, 0.003))
panel.append((a + 0.01, F - 0.016, 1.475, b - 0.01, F - 0.012, 1.497, CREAM, 0.002))
panel += [(a + 0.012 + i * w / 3, F - 0.022, 1.415, a - 0.012 + (i + 1) * w / 3, F - 0.012, 1.46, RED, 0.004) for i in range(3)]
panel.append((a + 0.01, F - 0.016, 1.375, b - 0.01, F - 0.012, 1.397, WHITE, 0.002))
panel += [(a + 0.012 + i * w / 4, F - 0.017, 1.32, a - 0.006 + (i + 1) * w / 4, F - 0.012, 1.36, (TEAL, CREAM, SALMON, TEAL)[i], 0.002) for i in range(4)]
panel += [(a + 0.012 + i * w / 3, F - 0.022, 1.235, a - 0.012 + (i + 1) * w / 3, F - 0.012, 1.28, (RED, CREAM, RED)[i], 0.004) for i in range(3)]
# 흰 단추 둘과 어두운 받침
panel += [(PC - 0.05 + i * 0.06, F - 0.024, 1.125, PC - 0.01 + i * 0.06, F - 0.01, 1.165, WHITE, 0.006) for i in range(2)]
a, b = bezel(1.045, 1.105, 0.008, 0.0, pad=0.085)
# 반환구
a, b = bezel(0.715, 0.8, 0.012, 0.0, pad=0.1)
panel.append((a, F - 0.02, 0.715, b, F - 0.006, 0.735, CHROME, 0.004))
R("vend_panel", panel)
# 다이얼 받침: 겹친 고리. 손잡이는 웹이 돌린다
disc("vend_dial_ring", DIAL[0], DIAL[1], 0.098, 0.106, F - 0.012, F, CHROME)
disc("vend_dial_well", DIAL[0], DIAL[1], 0.082, 0.082, F - 0.014, F - 0.01, DARK)

# ---- 간판: 둥근 틀 안에 불 켜진 판, 붉은 굵은 글자가 꽉 찬다 ----
R("vend_signbox", [(-W, -0.01, UP, W, D, TOP, SHELL, 0.035)], seg=5)
R("vend_signtrim", [(-W - 0.008, -0.016, UP - 0.012, W + 0.008, D, UP + 0.012, CHROME, 0.008)])
FX, FZ0, FZ1 = W - 0.055, UP + 0.045, TOP - 0.04
R("vend_sign", [(-FX, -0.018, FZ0, FX, -0.008, FZ1, SIGN, 0.004)])
cu = bpy.data.curves.new("vend_sign_text", "FONT")
cu.body = "CANDY"
cu.font = bpy.data.fonts.load(os.path.join(FONTS, "ariblk.ttf"), check_existing=True)
cu.size, cu.resolution_u, cu.extrude, cu.space_character = 1.0, 6, 0.004, 1.25
tmp = bpy.data.objects.new("vend_text_tmp", cu)
scene.collection.objects.link(tmp)
letters = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
bpy.data.objects.remove(tmp)
bpy.data.curves.remove(cu)
xs = [v.co.x for v in letters.vertices]
zs = [v.co.y for v in letters.vertices]
sx = (2 * FX - 0.12) / (max(xs) - min(xs))  # 판 폭에 꽉 채운다
sz = min((FZ1 - FZ0 - 0.07) / (max(zs) - min(zs)), sx)
letters.transform(
    Matrix.Translation((0, -0.022, (FZ0 + FZ1) / 2))
    @ Matrix.Rotation(math.pi / 2, 4, "X")
    @ Matrix.Diagonal((sx, sz, 1, 1))
    @ Matrix.Translation((-(max(xs) + min(xs)) / 2, -(max(zs) + min(zs)) / 2, 0))
)
letters.materials.append(LETTER)
letters.uv_layers.new(name="UVMap")
put(letters, Matrix(), "vend_sign_text", room)

# ---- 방: 청록 널벽과 타일 바닥 ----
Y = D + 0.02
walls = [
    (-5, Y, 0, 5, Y + 0.1, 3.4, WALL),
    (-5, Y - 0.02, 0, 5, Y, 1.05, WALL_LOW),
    (-5, Y - 0.035, 1.05, 5, Y, 1.11, WALL_LOW),
    (-5, Y - 0.04, 0, 5, Y, 0.14, WALL_LOW),
]
for x in (-3.5, -2.3, -1.1, 1.1, 2.3, 3.5):
    walls.append((x - 0.06, Y - 0.03, 1.11, x + 0.06, Y, 3.4, WALL))
put(boxes_mesh("vend_wall", walls, bevel=0.004), Matrix(), "vend_wall", room)
put(boxes_mesh("vend_floor", [(-5, -6, -0.05, 5, Y + 0.1, 0, FLOOR)], bevel=0, tile=0.7), Matrix(), "vend_floor", room)

# ---- 때: 아랫몸 밑의 먼지, 띠 아래로 흘러내린 물자국, 벽 아래 먼지 ----
def q(x0, x1, z0, z1, y, tile=1.0):
    return ([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], ((x1 - x0) / tile, 1))


I0, I1, FY = -W + S, W - S, 0.011  # 앞판의 폭과 면
dirt = decal_mat("vend_decal_dirt", decal_image("vend_img_dirt", "dirt"), (0.06, 0.05, 0.04))
streak = decal_mat("vend_decal_streak", decal_image("vend_img_streak", "streak"), (0.07, 0.05, 0.04))
NO = {"decal": True, "nocollide": True}
put(
    quads_mesh(
        "vend_dirt",
        [q(I0, I1, LEG, TZ0 - 0.035, FY), q(I0, TX0 - 0.035, LEG, 0.4, FY), q(TX1 + 0.035, I1, LEG, 0.4, FY), q(-5, 5, 0.14, 0.7, Y - 0.041, 2.0)],
        dirt,
    ),
    Matrix(), "vend_dirt", room, NO,
)
put(
    quads_mesh("vend_streak", [q(I0, I1, TZ1 + 0.035, LOW, FY, 0.6), q(-5, -W - 0.05, 0.72, 1.05, Y - 0.021, 4.3), q(W + 0.05, 5, 0.6, 1.05, Y - 0.021, 3.4)], streak),
    Matrix(), "vend_streak", room, NO,
)

lights = bpy.data.collections.get("vending_lights") or bpy.data.collections.new("vending_lights")
if lights.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(lights)
for o in list(lights.objects):
    bpy.data.objects.remove(o)
data = bpy.data.lights.new("vending_ceiling", "SPOT")
# 위 앞에서 자판기를 비추는 따뜻한 등 하나. 벽 가장자리는 어둡게 떨어진다
data.spot_size, data.spot_blend, data.shadow_soft_size = math.radians(64), 0.7, 0.25
# 세면 라이트맵이 잘려 벽이 고르게 하얘진다
data.energy, data.color = 320, (1.0, 0.86, 0.68)
ob = bpy.data.objects.new("vending_ceiling", data)
ob.location = (-0.5, -2.1, 3.2)
ob.rotation_euler = (Vector((0.0, 0.3, 1.15)) - Vector(ob.location)).to_track_quat("-Z", "Y").to_euler()
lights.objects.link(ob)
world = bpy.context.scene.world or bpy.data.worlds.new("vending_world")
bpy.context.scene.world = world
world.use_nodes = True
next(n for n in world.node_tree.nodes if n.type == "BACKGROUND").inputs["Strength"].default_value = 0.0

print("vending:", len(room.objects), "objects", sum(len(o.data.polygons) for o in room.objects), "면")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "assets-src", "blend", "vending.blend"))
