"""
영화관 내부(상영관). 빈 파일에서 실행하고 assets-src/blend/cinema.blend 로 저장한다.
  exec(compile(open(이 파일).read(), "cinema", "exec"), {"__name__": "__main__"})
다음: court_lightmap.py (NAME="cinema") → export.py (SPACE="cinema") → pnpm assets cinema

참조(사용자가 준 사진 2장, 2026-12-21): 붉은 비닐 의자와 나무 팔걸이, 가운데 붉은 통로,
벽은 아래 테라초·초록 줄·위 나무 널, 뒷문에 짙은 초록 커튼, 어두운 초록 천장, 뒷벽 영사창의 불빛.
관객이 가운데 뒤쪽에 앉도록(사용자 요청) 가운데 통로 대신 가운데 블록을 두고 통로를 양옆으로 냈다.

좌표: Blender Z-up, 웹은 (x, z, -y). 스크린이 +Y(웹에서 -z), 출입문이 -Y.
스크린은 빈 흰 막으로 굽는다. 예고편이 생기면 웹(CinemaScene.tsx)이 그 앞에 영상을 건다. 자리는 src/spaces/cinema/layout.ts 와 같아야 한다.
관객은 앉아만 있어서 충돌은 쓰지 않는다.
"""

import math
import os

import bmesh
import bpy
from mathutils import Matrix

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
exec(open(os.path.join(ROOT, "scripts", "bake", "lib.py"), encoding="utf-8").read())

for c in list(bpy.data.collections):
    if c.name.startswith("cinema"):
        for o in list(c.objects):
            bpy.data.objects.remove(o)
purge()
room = coll("cinema")

W, D, H = 7.0, 10.0, 7.0  # 반폭, 반깊이, 높이
SCREEN = (8.8, 4.95, 1.35, D - 0.5)  # 폭, 높이(16:9), 아래 끝 높이, y. layout.ts 의 SCREEN 과 같다

WOOD = tex_mat("cinema_wood", "walnut_veneer", (0.95, 0.62, 0.36))
WOOD_D = tex_mat("cinema_wood_dark", "walnut_veneer", (0.36, 0.22, 0.14))
TERRAZZO = tex_mat("cinema_terrazzo", "concrete_floor_worn_001", (0.72, 0.84, 0.8))
FLOOR = tex_mat("cinema_floor", "concrete_floor_worn_001", (0.42, 0.42, 0.42))
CARPET = tex_mat("cinema_carpet", "rough_linen", (0.5, 0.07, 0.06))
GREEN = tex_mat("cinema_green", "painted_plaster_wall", (0.07, 0.17, 0.13))
DRAPE_G = tex_mat("cinema_drape_green", "velour_velvet", (0.06, 0.17, 0.13))
DRAPE_R = tex_mat("cinema_drape_red", "velour_velvet", (0.5, 0.05, 0.07))
VINYL = simple_mat("cinema_vinyl", (0.4, 0.04, 0.04), rough=0.38)
TEAL = simple_mat("cinema_teal", (0.04, 0.4, 0.3), rough=0.5)
BLACK = simple_mat("cinema_black", (0.012, 0.012, 0.014), rough=0.9)
BRASS = simple_mat("cinema_brass", (0.75, 0.55, 0.2), rough=0.35, metal=0.15)
LAMP = simple_mat("cinema_lamp", (1.0, 0.7, 0.4), emit=6.0)
BEAM = simple_mat("cinema_projector", (1.0, 0.75, 0.45), emit=30.0)
BOOTH = simple_mat("cinema_booth_green", (0.2, 0.8, 0.3), emit=1.5)
EXIT = simple_mat("cinema_exit", (0.2, 0.9, 0.4), emit=3.0)
SCREEN_M = simple_mat("cinema_screen", (0.8, 0.8, 0.78), rough=0.95)
ROW_GAP = 1.3  # 줄 간격. 빽빽해 보이지 않게 넉넉히 둔다
ROWS = [-7.4 + ROW_GAP * k for k in range(8)]  # 뒤에서 앞으로
STEP = 0.13  # 한 줄 뒤로 갈 때마다 올라가는 높이
TOP = STEP * (len(ROWS) - 1)  # 맨 뒷줄과 뒷문 앞의 높이
MID, AISLE, PITCH = 7, 1.2, 0.7  # 가운데 블록 좌석 수, 통로 폭, 좌석 간격
EDGE = MID * PITCH / 2  # 가운데 블록 반폭


def B(name, parts, bevel=0.0):
    return put(boxes_mesh(name, parts, bevel=bevel), Matrix(), name, room)


def pleats(x0, x1, y, z0, z1, m, toward=-1):
    """주름 커튼: 번갈아 앞뒤로 나온 세로 띠"""
    out, x, k = [], x0, 0
    while x < x1 - 1e-6:
        d = 0.09 if k % 2 else 0.0
        a, b = sorted((y + toward * d, y + toward * (d + 0.1)))
        out.append((x, a, z0, min(x + 0.17, x1), b, z1, m))
        x += 0.17
        k += 1
    return out


# ---- 바닥, 천장 ----
B("cinema_floor", [
    (-W, -D, -0.2, W, D, 0, FLOOR),
    (-EDGE - AISLE, ROWS[-1] + ROW_GAP / 2, 0, -EDGE, 8.4, 0.012, CARPET), (EDGE, ROWS[-1] + ROW_GAP / 2, 0, EDGE + AISLE, 8.4, 0.012, CARPET),  # 양옆 통로(맨 앞)
    (-W, -D, 0, W, ROWS[0] - ROW_GAP / 2, TOP, FLOOR), (-W, -D, TOP, W, ROWS[0] - ROW_GAP / 2, TOP + 0.012, CARPET),  # 뒷문 앞 단
    (-W, 8.4, 0, W, D, 0.7, WOOD_D),  # 무대
    (-W, 8.36, 0.62, W, 8.4, 0.7, BRASS),
])
ceil = [(-W, -D, H, W, D, H + 0.2, GREEN)]
for y in (-6.0, -2.0, 2.0, 6.0):
    ceil.append((-W, y - 0.2, H - 0.35, W, y + 0.2, H, WOOD_D))
B("cinema_ceiling", ceil)

# ---- 벽: 아래 테라초(1.5m), 초록 줄, 나무 널(4.6m까지), 위는 짙은 초록 ----
DADO, PANEL = 1.5, 4.6


def wall(name, x0, y0, x1, y1, ax, s, skip=None):
    """ax, s: 방 안쪽을 보는 축과 방향. 널 사이 졸대를 그쪽으로 내민다. skip: 졸대를 건너뛸 구간"""
    parts = [(x0, y0, 0, x1, y1, DADO, TERRAZZO), (x0, y0, DADO, x1, y1, PANEL, WOOD), (x0, y0, PANEL, x1, y1, H, GREEN)]
    face = (x1 if s > 0 else x0) if ax == "x" else (y1 if s > 0 else y0)
    lo, hi = (y0, y1) if ax == "x" else (x0, x1)

    def strip(a, b, z0, z1, d, m):
        f0, f1 = sorted((face, face + d * s))
        parts.append((f0, a, z0, f1, b, z1, m) if ax == "x" else (a, f0, z0, b, f1, z1, m))

    strip(lo, hi, DADO, DADO + 0.09, 0.02, TEAL)
    strip(lo, hi, PANEL, PANEL + 0.07, 0.03, BRASS)
    t = lo + 0.5
    while t < hi - 0.2:
        if not (skip and skip[0] < t < skip[1]):
            strip(t - 0.015, t + 0.015, DADO + 0.09, PANEL, 0.02, WOOD_D)
        t += 0.5
    return parts


for s in (-1, 1):
    side = wall("", *((-W - 0.3, -D, -W, D) if s < 0 else (W, -D, W + 0.3, D)), "x", -s)
    face = s * W
    for y in (-6.5, -1.5, 3.5):  # 벽등
        a, b = sorted((face, face - s * 0.14))
        side.append((a, y - 0.1, 3.0, b, y + 0.1, 3.35, LAMP))
        a, b = sorted((face, face - s * 0.17))
        side.append((a, y - 0.13, 2.94, b, y + 0.13, 3.0, BRASS))
    B(f"cinema_wall_{'w' if s < 0 else 'e'}", side)

# 뒷벽: 가운데 문과 초록 커튼, 위에 영사창
back = wall("", -W, -D - 0.3, W, -D, "y", 1, skip=(-1.5, 1.5))
back += [
    (-0.75, -D, TOP, 0.75, -D + 0.05, TOP + 2.35, WOOD_D),  # 문짝. 맨 뒷줄 높이에 있다
    (-0.02, -D + 0.05, TOP, 0.02, -D + 0.06, TOP + 2.35, BLACK),
    (-0.1, -D + 0.05, TOP + 1.0, -0.06, -D + 0.09, TOP + 1.3, BRASS), (0.06, -D + 0.05, TOP + 1.0, 0.1, -D + 0.09, TOP + 1.3, BRASS),
    (-1.5, -D, TOP + 2.55, 1.5, -D + 0.3, TOP + 2.9, DRAPE_G),  # 커튼 상자
    (-1.5, -D + 0.3, TOP + 2.55, 1.5, -D + 0.32, TOP + 2.6, BRASS),
    (-0.3, -D, TOP + 3.05, 0.3, -D + 0.04, TOP + 3.27, BLACK), (-0.26, -D + 0.04, TOP + 3.09, 0.26, -D + 0.05, TOP + 3.23, EXIT),  # 비상구 등
    (2.0, -D, 6.0, 2.9, -D + 0.03, 6.55, BLACK), (2.25, -D + 0.03, 6.16, 2.65, -D + 0.05, 6.4, BEAM),  # 영사창과 렌즈 불빛
    (-2.9, -D, 6.05, -2.1, -D + 0.03, 6.5, BLACK), (-2.84, -D + 0.03, 6.1, -2.16, -D + 0.04, 6.45, BOOTH),  # 영사실 창
]
back += pleats(-1.5, -0.75, -D + 0.12, TOP, TOP + 2.6, DRAPE_G, toward=1) + pleats(0.75, 1.5, -D + 0.12, TOP, TOP + 2.6, DRAPE_G, toward=1)
B("cinema_wall_back", back)

# 앞벽: 검은 벽, 스크린 테두리, 양옆 붉은 커튼과 위 드림천
SW, SH, SZ, SY = SCREEN
front = [
    (-W, D, 0, W, D + 0.3, H, BLACK),
    (-SW / 2 - 0.25, SY, SZ - 0.25, SW / 2 + 0.25, SY + 0.08, SZ, BLACK), (-SW / 2 - 0.25, SY, SZ + SH, SW / 2 + 0.25, SY + 0.08, SZ + SH + 0.25, BLACK),
    (-SW / 2 - 0.25, SY, SZ, -SW / 2, SY + 0.08, SZ + SH, BLACK), (SW / 2, SY, SZ, SW / 2 + 0.25, SY + 0.08, SZ + SH, BLACK),
    (-SW / 2, SY + 0.04, SZ, SW / 2, SY + 0.08, SZ + SH, SCREEN_M),  # 빈 스크린. 웹의 영상이 이 앞에 선다
    (-W, SY - 0.65, SZ + SH + 0.05, W, SY - 0.25, H, DRAPE_R),  # 드림천
    (-W, SY - 0.67, SZ + SH + 0.05, W, SY - 0.65, SZ + SH + 0.12, BRASS),
]
front += pleats(-W, -SW / 2 - 0.1, SY - 0.3, 0.7, SZ + SH + 0.1, DRAPE_R) + pleats(SW / 2 + 0.1, W, SY - 0.3, 0.7, SZ + SH + 0.1, DRAPE_R)
B("cinema_wall_front", front)

# ---- 의자: 가운데 7석, 통로, 양옆 3석씩. 8줄. 스크린(+Y)을 본다. 뒤로 갈수록 한 단씩 높다 ----
def rbox(w, d, h, r, m, at, tilt=0.0, wrap=0.0):
    """모서리를 둥글게 굴린 상자. at: 가운데. tilt: X축으로 뒤로 젖힌 각. wrap: 양옆이 앞으로 휘는 깊이"""
    half = (w / 2, d / 2, h / 2)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True)
    for v in bm.verts:
        c, o = [], []
        for co, hf in zip(v.co, half):
            k = round((co + 0.5) * 6)  # 축마다 7칸. 바깥 두 칸이 둥근 모서리가 된다
            sg = -1 if k < 3 else 1
            c.append(sg * (hf - r) * (k != 3))
            o.append(sg * (1.0, 0.6, 0.0, 0.0)[min(k, 6 - k)])
        n = max(math.sqrt(sum(x * x for x in o)), 1e-9)
        v.co = [ci + oi / n * r for ci, oi in zip(c, o)]
        v.co.y += wrap * (v.co.x / half[0]) ** 2
    for f in bm.faces:
        f.smooth = True
    bm.normal_update()
    box_uv(bm)
    me = bpy.data.meshes.new("cinema_rbox")
    bm.to_mesh(me)
    bm.free()
    me.uv_layers[0].name = "UVMap"
    me.materials.append(m)
    return me, Matrix.Translation(at) @ Matrix.Rotation(tilt, 4, "X")


# 한 자리: 뒤로 젖힌 둥근 등받이, 도톰한 방석, 기둥 하나
SEAT = join_meshes("cinema_seat", [
    rbox(0.58, 0.17, 0.72, 0.08, VINYL, (0, -0.36, 0.86), tilt=0.2, wrap=0.05),
    rbox(0.56, 0.5, 0.17, 0.08, VINYL, (0, -0.04, 0.47)),
    rbox(0.1, 0.12, 0.4, 0.02, BLACK, (0, -0.06, 0.2)),
])
ARM = join_meshes("cinema_arm", [
    rbox(0.085, 0.52, 0.06, 0.028, WOOD, (0, -0.06, 0.68)),
    rbox(0.05, 0.3, 0.5, 0.02, WOOD_D, (0, -0.14, 0.42)),
])
BLOCKS = [(-EDGE, MID), (EDGE + AISLE, 3), (-EDGE - AISLE - 3 * PITCH, 3)]  # (왼쪽 끝 x, 좌석 수)
G = ROW_GAP / 2
steps = []
for r, y in enumerate(ROWS):
    h = TOP - STEP * r
    if h > 0:
        steps += [(-W, y - G, 0, W, y + G, h, FLOOR), (-W, y + G - 0.02, h - 0.02, W, y + G, h + 0.014, BRASS)]  # 단과 미끄럼막이
    steps += [(-EDGE - AISLE, y - G, h, -EDGE, y + G, h + 0.012, CARPET), (EDGE, y - G, h, EDGE + AISLE, y + G, h + 0.012, CARPET)]
    seats, arms = [], []
    for x0, n in BLOCKS:
        seats += [(SEAT, Matrix.Translation((x0 + PITCH * (i + 0.5), y, h))) for i in range(n)]
        arms += [(ARM, Matrix.Translation((x0 + PITCH * i, y, h))) for i in range(n + 1)]
    put(join_meshes(f"cinema_seats_{r}", seats), Matrix(), f"cinema_seats_{r}", room)
    put(join_meshes(f"cinema_arms_{r}", arms), Matrix(), f"cinema_arms_{r}", room)
B("cinema_steps", steps)
bpy.data.meshes.remove(SEAT)
bpy.data.meshes.remove(ARM)

# ---- 굽기용 빛 (내보내기에는 안 나간다) ----
lights = bpy.data.collections.get("cinema_lights") or bpy.data.collections.new("cinema_lights")
if lights.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(lights)
for o in list(lights.objects):
    bpy.data.objects.remove(o)


def area(name, loc, size, energy, color, rot=(0, 0, 0)):
    data = bpy.data.lights.new(name, "AREA")
    data.shape, data.size, data.size_y = "RECTANGLE", size[0], size[1]
    data.energy, data.color = energy, color
    ob = bpy.data.objects.new(name, data)
    ob.location, ob.rotation_euler = loc, rot
    lights.objects.link(ob)


area("cinema_fill", (0, 0, H - 0.4), (8, 14), 95, (1.0, 0.8, 0.6))  # 상영 중 켜 둔 희미한 등
area("cinema_cove", (0, -D + 1.2, H - 0.4), (9, 1.2), 70, (0.35, 0.9, 0.75))  # 뒤쪽 천장의 청록 간접등
# 스크린은 비어 있어 빛을 내지 않는다
world = bpy.context.scene.world or bpy.data.worlds.new("cinema_world")
bpy.context.scene.world = world
world.use_nodes = True
next(n for n in world.node_tree.nodes if n.type == "BACKGROUND").inputs["Strength"].default_value = 0.0

print("cinema:", len(room.objects), "objects", sum(len(o.data.polygons) for o in room.objects), "면")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "assets-src", "blend", "cinema.blend"))
