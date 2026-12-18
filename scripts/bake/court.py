"""
법원 내부(연애재판 법정). 빈 파일에서 실행하고 assets-src/blend/court.blend 로 저장한다.
  exec(compile(open(이 파일).read(), "court", "exec"), {"__name__": "__main__"})
다음: court_lightmap.py → export.py (SPACE="court") → pnpm assets court

원작(assets-src/love-court)의 법정 배색을 따른다. 짙은 호두나무, 자주색 벽판과 금테, 금색 저울 문장,
가운데 붉은 카펫, 왼쪽 회청색·오른쪽 녹색 바닥.

좌표: Blender Z-up, 웹은 (x, z, -y). 재판장석이 +Y(웹에서 북쪽, -z), 출입문이 -Y.
인물은 여기 없다. 웹(CourtScene.tsx)이 픽셀 아바타를 세운다. 자리 좌표는 src/spaces/court/layout.ts 와 같아야 한다.

충돌: 웹은 메시마다 축 정렬 상자를 벽으로 쓴다. 그래서 벽 넷과 가구는 따로따로 오브젝트로 두고,
방 전체에 흩어진 장식(금테, 벽등)은 nocollide 를 붙인다.
"""

import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
exec(open(os.path.join(ROOT, "scripts", "bake", "lib.py"), encoding="utf-8").read())

for c in list(bpy.data.collections):
    if c.name.startswith("court"):
        for o in list(c.objects):
            bpy.data.objects.remove(o)
purge()
room = coll("court")

W, D, H = 8.0, 11.0, 6.0  # 반폭, 반깊이, 높이
DAIS = 0.6  # 단 높이. 웹의 STEP_HEIGHT(0.55)보다 높아야 올라서지 못한다

WOOD = tex_mat("court_wood", "walnut_veneer", (0.62, 0.5, 0.45))
WOOD_D = tex_mat("court_wood_dark", "walnut_veneer", (0.4, 0.3, 0.27))
BLUE = tex_mat("court_carpet_blue", "rough_linen", (0.36, 0.45, 0.56))
GREEN = tex_mat("court_carpet_green", "rough_linen", (0.24, 0.42, 0.33))
RED = tex_mat("court_velvet_red", "velour_velvet", (0.55, 0.1, 0.13))
WINE = tex_mat("court_velvet_wine", "velour_velvet", (0.36, 0.08, 0.11))
CREAM = tex_mat("court_plaster", "painted_plaster_wall", (0.95, 0.9, 0.8))
# 금속으로 두면 웹에서 어두운 실내 환경맵만 비쳐 검게 뜬다. 구운 빛을 받게 비금속에 가깝게 둔다
GOLD = simple_mat("court_gold", (0.83, 0.6, 0.18), rough=0.35, metal=0.15)
LEATHER = simple_mat("court_leather", (0.2, 0.06, 0.07), rough=0.45)
BLACK = simple_mat("court_black", (0.03, 0.03, 0.035), rough=0.5)
PAPER = simple_mat("court_paper", (0.9, 0.88, 0.8), rough=0.9)
LAMP = simple_mat("court_lamp", (1.0, 0.86, 0.66), emit=14.0)
DECO = {"nocollide": 1}


def B(name, parts, props=None, bevel=0.012):
    return put(boxes_mesh(name, parts, bevel=bevel), Matrix(), name, room, props)


# ---- 바닥과 천장 ----
RUN = 1.3  # 붉은 카펫 반폭
B("court_floor", [
    (-W, -D, -0.2, 0, D, 0, BLUE),
    (0, -D, -0.2, W, D, 0, GREEN),
    (-RUN, -D, 0, RUN, 7.0, 0.015, RED),
    (-RUN - 0.08, -D, 0, -RUN, 7.0, 0.02, GOLD),
    (RUN, -D, 0, RUN + 0.08, 7.0, 0.02, GOLD),
], bevel=0)
ceil = [(-W, -D, H, W, D, H + 0.2, CREAM)]
for x in (-4.0, 0.0, 4.0):  # 격자 보
    ceil.append((x - 0.18, -D, H - 0.32, x + 0.18, D, H, WOOD_D))
for y in (-7.3, -3.65, 0.0, 3.65, 7.3):
    ceil.append((-W, y - 0.18, H - 0.32, W, y + 0.18, H, WOOD_D))
B("court_ceiling", ceil, bevel=0)
# 천장에는 등기구를 그리지 않는다. 밝은 판이 웹에서 번져 보여서, 보이지 않는 면광원으로 굽기만 한다.
# 따로 court_lights 컬렉션에 두어 내보내기에서 빠진다
lights = bpy.data.collections.get("court_lights") or bpy.data.collections.new("court_lights")
if lights.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(lights)
for x in (-6, -2, 2, 6):
    for y in (-9.1, -5.5, -1.8, 1.8, 5.5, 9.1):
        data = bpy.data.lights.new("court_ceiling_light", "AREA")
        data.size, data.energy, data.color = 1.1, 65.0, (1.0, 0.86, 0.66)  # 없앤 천장 발광판과 옆벽 창이 내던 빛만큼
        lamp = bpy.data.objects.new("court_ceiling_light", data)
        lamp.location = (x, y, H - 0.06)  # 면광원은 기본이 아래(-Z)를 본다
        lights.objects.link(lamp)

# ---- 벽: 아래는 호두나무 징두리, 위는 크림색 회벽 ----
WAIN = 2.7


def wall(name, x0, y0, x1, y1, inner):
    """inner: 방 안쪽을 보는 축과 방향 ('x', 1) 등. 징두리 틀을 그쪽으로 3cm 내민다."""
    ax, s = inner
    parts = [(x0, y0, 0, x1, y1, WAIN, WOOD), (x0, y0, WAIN, x1, y1, H, CREAM)]
    t = 0.03 * s
    lo, hi = (y0, y1) if ax == "x" else (x0, x1)
    face = (x1 if s > 0 else x0) if ax == "x" else (y1 if s > 0 else y0)

    def strip(a, b, z0, z1, d, m):
        if ax == "x":
            parts.append((min(face, face + d), a, z0, max(face, face + d), b, z1, m))
        else:
            parts.append((a, min(face, face + d), z0, b, max(face, face + d), z1, m))

    strip(lo, hi, 0, 0.22, t * 1.5, WOOD_D)  # 걸레받이
    strip(lo, hi, WAIN - 0.12, WAIN + 0.06, t * 2.5, WOOD_D)  # 윗몰딩
    strip(lo, hi, H - 0.35, H, t * 4, WOOD_D)  # 천장 몰딩
    n = round((hi - lo) / 1.6)
    step = (hi - lo) / n
    for i in range(n):  # 징두리 널: 위아래 두 칸
        a, b = lo + i * step + 0.14, lo + (i + 1) * step - 0.14
        strip(a, b, 0.36, 1.25, t, WOOD_D)
        strip(a, b, 1.4, WAIN - 0.26, t, WOOD_D)
    return B(name, parts)


wall("court_wall_w", -W - 0.3, -D, -W, D, ("x", 1))
wall("court_wall_e", W, -D, W + 0.3, D, ("x", -1))
wall("court_wall_n", -W, D, W, D + 0.3, ("y", -1))
# 남쪽 벽은 문 자리(폭 2.4, 높이 3)를 비운다
wall("court_wall_s1", -W, -D - 0.3, -1.2, -D, ("y", 1))
wall("court_wall_s2", 1.2, -D - 0.3, W, -D, ("y", 1))
B("court_wall_s3", [(-1.2, -D - 0.3, 3.0, 1.2, -D, WAIN, WOOD), (-1.2, -D - 0.3, WAIN, 1.2, -D, H, CREAM)])

# 출입문: 양여닫이. 웹에서 extras.exit 근처에 서면 나가기가 뜬다
door = [(-1.2, -D - 0.2, 0, 1.2, -D - 0.12, 3.0, WOOD)]
for s in (-1, 1):
    x0, x1 = sorted((s * 0.06, s * 1.14))
    for z0, z1 in ((0.3, 1.3), (1.5, 2.75)):
        door.append((x0 + 0.12, -D - 0.12, z0, x1 - 0.12, -D - 0.09, z1, WOOD_D))
    door.append((s * 0.16 - 0.02, -D - 0.12, 1.25, s * 0.16 + 0.02, -D - 0.05, 1.5, GOLD))
door += [(-1.36, -D - 0.02, 0, -1.2, -D + 0.05, 3.16, WOOD_D), (1.2, -D - 0.02, 0, 1.36, -D + 0.05, 3.16, WOOD_D),
         (-1.36, -D - 0.02, 3.0, 1.36, -D + 0.05, 3.16, WOOD_D), (-1.3, -D, 3.16, 1.3, -D + 0.07, 3.5, GOLD)]
B("court_door", door, {"exit": 1, "nocollide": 1})

# ---- 북쪽 벽: 자주색 벽판 셋, 금테, 저울 문장 ----
back = []
Y = D - 0.02
for cx, hw in ((-5.2, 2.2), (0.0, 2.4), (5.2, 2.2)):
    x0, x1, z0, z1 = cx - hw, cx + hw, 1.0, 5.3
    back.append((x0, Y - 0.05, z0, x1, Y, z1, WINE))
    for a, b, c, d in ((x0 + 0.2, z0 + 0.2, x1 - 0.2, z0 + 0.24), (x0 + 0.2, z1 - 0.24, x1 - 0.2, z1 - 0.2),
                       (x0 + 0.2, z0 + 0.2, x0 + 0.24, z1 - 0.2), (x1 - 0.24, z0 + 0.2, x1 - 0.2, z1 - 0.2)):
        back.append((a, Y - 0.07, b, c, Y - 0.05, d, GOLD))
for x in (-7.7, -2.7, 2.7, 7.7):  # 벽기둥
    back.append((x - 0.28, Y - 0.14, 0, x + 0.28, Y, H - 0.35, WOOD))
B("court_back_panels", back, DECO)

bm = bmesh.new()


def penta(r, y0, y1, mi):
    geo = bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=r, radius2=r, depth=y1 - y0)
    # 원뿔 축(Z)을 -Y로 눕힌다. 첫 꼭짓점이 +Y에 있어서 눕히면 그대로 위를 본다
    m = Matrix.Translation((0, (y0 + y1) / 2, 4.05)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    bmesh.ops.transform(bm, matrix=m, verts=geo["verts"])
    for f in {f for v in geo["verts"] for f in v.link_faces}:
        f.material_index = mi


penta(0.95, Y - 0.14, Y - 0.05, 0)
penta(0.78, Y - 0.17, Y - 0.14, 1)
bm.normal_update()
box_uv(bm)
me = bpy.data.meshes.new("court_emblem")
bm.to_mesh(me)
bm.free()
me.materials.append(GOLD)
me.materials.append(WOOD_D)
put(me, Matrix(), "court_emblem", room, DECO)
ys = (Y - 0.2, Y - 0.17)
B("court_scales", [
    (-0.03, ys[0], 3.6, 0.03, ys[1], 4.55, GOLD), (-0.2, ys[0], 3.55, 0.2, ys[1], 3.62, GOLD),
    (-0.46, ys[0], 4.38, 0.46, ys[1], 4.43, GOLD),
    (-0.455, ys[0], 4.02, -0.445, ys[1], 4.4, GOLD), (0.445, ys[0], 4.02, 0.455, ys[1], 4.4, GOLD),
    (-0.62, ys[0], 3.96, -0.28, ys[1], 4.02, GOLD), (0.28, ys[0], 3.96, 0.62, ys[1], 4.02, GOLD),
], DECO, bevel=0.004)

# ---- 옆벽: 벽등. 창은 두지 않는다 ----
side = []
for s in (-1, 1):
    X = s * W
    for y in (-6.0, -2.0, 2.0, 6.0):
        a, b = sorted((X - s * 0.02, X - s * 0.2))
        side.append((a, y - 0.05, 2.9, b, y + 0.05, 2.96, GOLD))
        a, b = sorted((X - s * 0.12, X - s * 0.3))
        side.append((a, y - 0.09, 2.96, b, y + 0.09, 3.2, LAMP))
B("court_side_deco", side, DECO, bevel=0.006)

# ---- 재판장 단, 법대, 의자 ----
dais = [(-5.0, 6.6, 0, 5.0, D, DAIS, WOOD_D), (-5.0, 6.6, DAIS, 5.0, D, DAIS + 0.015, RED),
        (-5.3, 6.25, 0, 5.3, 6.6, DAIS / 2, WOOD_D)]
B("court_dais", dais)
Z = DAIS
bench = [(-3.4, 7.5, Z, 3.4, 8.5, Z + 1.18, WOOD), (-3.6, 7.4, Z + 1.18, 3.6, 8.6, Z + 1.26, WOOD_D),
         (-3.9, 7.9, Z, -3.4, 8.5, Z + 1.05, WOOD), (3.4, 7.9, Z, 3.9, 8.5, Z + 1.05, WOOD),
         (-3.5, 7.46, Z, 3.5, 7.5, Z + 0.16, WOOD_D)]
for cx in (-2.2, 0.0, 2.2):
    bench.append((cx - 0.9, 7.47, Z + 0.3, cx + 0.9, 7.5, Z + 0.98, WOOD_D))
B("court_judge_bench", bench)
B("court_judge_chair", [(-0.42, 9.0, Z, 0.42, 9.75, Z + 0.55, LEATHER), (-0.45, 9.62, Z + 0.55, 0.45, 9.8, Z + 1.75, LEATHER),
                        (-0.5, 9.0, Z + 0.55, -0.42, 9.7, Z + 0.8, LEATHER), (0.42, 9.0, Z + 0.55, 0.5, 9.7, Z + 0.8, LEATHER)], bevel=0.04)
B("court_judge_props", [(-0.5, 7.42, Z + 0.52, 0.5, 7.47, Z + 0.78, BLACK), (-0.52, 7.41, Z + 0.5, 0.52, 7.43, Z + 0.52, GOLD),
                        (-0.52, 7.41, Z + 0.78, 0.52, 7.43, Z + 0.8, GOLD),
                        (0.9, 7.75, Z + 1.26, 1.2, 7.95, Z + 1.3, WOOD_D),  # 의사봉 받침
                        (0.98, 7.82, Z + 1.3, 1.12, 7.88, Z + 1.36, WOOD), (1.03, 7.6, Z + 1.31, 1.07, 7.82, Z + 1.35, WOOD),
                        (-1.5, 7.7, Z + 1.26, -1.05, 8.0, Z + 1.275, PAPER)], DECO, bevel=0.004)
GOLD_TXT = simple_mat("court_gold_text", (0.95, 0.75, 0.3), rough=0.4, emit=0.6)
put(text_mesh("court_plate_judge", "재판장", "malgunbd.ttf", 0.17, 0.012, GOLD_TXT),
    Matrix.Translation((0, 7.415, Z + 0.59)), "court_plate_judge", room, DECO)

# ---- 검사석(왼쪽)과 변호인석(오른쪽): 가운데를 보고 선다 ----
for s, label, tag in ((-1, "검사", "prosecutor"), (1, "변호인", "defender")):
    x_in, x_out = s * 4.3, s * 5.5  # 책상의 안쪽 면, 바깥 면
    a, b = sorted((x_in, x_out))
    desk = [(a, 1.2, 0, b, 4.2, 1.02, WOOD), (a - 0.08, 1.1, 1.02, b + 0.08, 4.3, 1.09, WOOD_D)]
    c, d = sorted((x_in, x_in - s * 0.03))
    for y0, y1 in ((1.4, 2.6), (2.8, 4.0)):
        desk.append((c, y0, 0.25, d, y1, 0.9, WOOD_D))
    B(f"court_desk_{tag}", desk)
    cx = s * 6.3
    B(f"court_chair_{tag}", [(cx - 0.28, 2.4, 0, cx + 0.28, 3.0, 0.48, LEATHER),
                             (min(cx + s * 0.2, cx + s * 0.3), 2.4, 0.48, max(cx + s * 0.2, cx + s * 0.3), 3.0, 1.15, LEATHER)], bevel=0.03)
    px = x_in - s * 0.035
    c, d = sorted((x_in, px))
    props = [(c, 2.2, 0.42, d, 3.2, 0.68, BLACK)]
    ax = s * 4.9
    props += [(ax - 0.16, 1.6, 1.09, ax + 0.16, 2.02, 1.105, PAPER), (ax - 0.12, 3.3, 1.09, ax + 0.2, 3.75, 1.13, PAPER),
              (ax - 0.3, 2.55, 1.09, ax - 0.24, 2.85, 1.22, GOLD)]
    B(f"court_desk_props_{tag}", props, DECO, bevel=0.004)
    put(text_mesh(f"court_plate_{tag}", label, "malgunbd.ttf", 0.15, 0.012, GOLD_TXT),
        Matrix.Translation((px - s * 0.006, 2.7, 0.485)) @ Matrix.Rotation(-s * math.pi / 2, 4, "Z"), f"court_plate_{tag}", room, DECO)

# ---- 배심원석: 앞줄 3자리, 뒷줄 4자리. 앞에 난간, 뒤에 등받이 ----
for name, y, half in (("front", -2.0, 2.9), ("back", -4.4, 3.7)):
    B(f"court_jury_{name}", [
        (-half, y - 0.25, 0, half, y + 0.25, 0.46, WOOD),  # 앉는 널
        (-half, y - 0.38, 0, half, y - 0.25, 1.0, WOOD),  # 등받이
        (-half - 0.1, y - 0.42, 1.0, half + 0.1, y - 0.2, 1.06, WOOD_D),
        (-half, y + 0.85, 0, half, y + 0.97, 0.78, WOOD),  # 앞 난간. 앉은 눈높이(1.2)에서 법정이 가리지 않게 낮다
        (-half - 0.1, y + 0.8, 0.78, half + 0.1, y + 1.02, 0.85, WOOD_D),
        (-half, y - 0.38, 0, -half + 0.1, y + 0.97, 0.7, WOOD_D), (half - 0.1, y - 0.38, 0, half, y + 0.97, 0.7, WOOD_D),
    ])

print("court:", len(room.objects), "objects")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "assets-src", "blend", "court.blend"))
