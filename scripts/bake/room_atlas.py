"""
위층 창 뒤에 보이는 방 그림 8장을 Cycles로 렌더해 한 장(4x2, 칸당 512px)으로 묶는다.
결과: assets-src/rooms/rooms_atlas.png → pnpm assets가 public/textures/rooms.ktx2로 바꾼다.
웹의 창문 셰이더(InteriorWindows.tsx)가 이 그림을 방 상자 안쪽 면에 투영한다.

아무 .blend에서나 실행한다. 임시 장면을 만들어 렌더하고 지운다. 파일은 저장하지 않는다.
가구(fur_*)는 rooms.py의 need_furniture()가 plaza-ref.blend에서 가져온다.

약속(셰이더와 같아야 한다):
  - 방은 폭 W x 높이 H x 깊이 D. 창은 방의 앞면 전체.
  - 카메라는 창 한가운데에서 D만큼 밖. 화면에 앞면이 꽉 차고 뒷벽은 가운데 절반에 온다.
    그래서 셰이더는 uv = 0.5 + (hit.xy - 0.5) / (1 - hit.z) 로 읽는다.
  - 가구는 벽 가까이에 둔다. 방 한가운데 있는 물건은 보는 각도가 바뀌면 벽에 붙은 그림처럼 밀린다.
"""

import math
import os
import random
import tempfile

import numpy as np

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
exec(open(os.path.join(ROOT, "scripts", "bake", "lib.py"), encoding="utf-8").read())
exec(open(os.path.join(ROOT, "scripts", "bake", "rooms.py"), encoding="utf-8").read())
need_furniture()

W, H, D = 3.0, 3.0, 4.0
TILE_PX, COLS, ROWS = 512, 4, 2
GAP = 10.0  # 방 사이 간격. 서로 빛이 새지 않게 벽으로 막혀 있다
OUT = os.path.join(ROOT, "assets-src", "rooms", "rooms_atlas.png")

old_scene = bpy.context.window.scene
scene = bpy.data.scenes.new("room_atlas")
bpy.context.window.scene = scene
col = scene.collection
rng = random.Random(11)

WHITE = simple_mat("atlas_white", (0.85, 0.85, 0.83), rough=0.6)
FIXTURE = simple_mat("atlas_fixture", (1.0, 1.0, 1.0), emit=6.0)
SCREEN = simple_mat("atlas_tv", (0.35, 0.55, 0.9), emit=2.5)
FABRIC = [simple_mat(f"atlas_fabric_{k}", rgb, rough=0.9) for k, rgb in enumerate(
    [(0.55, 0.2, 0.18), (0.2, 0.3, 0.45), (0.75, 0.72, 0.65), (0.25, 0.4, 0.3), (0.8, 0.6, 0.3)])]
BOOKS = ITEMS + FABRIC
CARD = simple_mat("atlas_cardboard", (0.55, 0.4, 0.25), rough=0.85)
STEEL = simple_mat("atlas_steel", (0.6, 0.6, 0.62), rough=0.35, metal=1.0)
OAK = simple_mat("atlas_oak", (0.45, 0.3, 0.17), rough=0.5)
WALNUT = simple_mat("atlas_walnut", (0.2, 0.12, 0.07), rough=0.45)


def shell(i, wall_rgb, floor_m):
    """방 껍데기와 천장등. 앞면(y=0)은 뚫려 있다. 돌려주는 것: 상자 목록과 상자 추가 함수."""
    x = i * GAP
    wall = tex_mat(f"atlas_wall_{i}", "plaster_white", wall_rgb)
    parts = []

    def B(x0, x1, y0, y1, z0, z1, m):
        parts.append((x + x0, y0, z0, x + x1, y1, z1, m))

    B(-0.2, W + 0.2, 0, D + 0.2, -0.2, 0, floor_m)
    B(-0.2, W + 0.2, 0, D + 0.2, H, H + 0.2, WHITE)
    B(-0.2, W + 0.2, D, D + 0.2, 0, H, wall)
    B(-0.2, 0, 0, D, 0, H, wall)
    B(W, W + 0.2, 0, D, 0, H, wall)
    B(0, W, D - 0.02, D, 0, 0.1, WHITE)  # 걸레받이
    B(W / 2 - 0.25, W / 2 + 0.25, D / 2 - 0.25, D / 2 + 0.25, H - 0.06, H, FIXTURE)
    light = bpy.data.lights.new(f"atlas_light_{i}", "AREA")
    light.size, light.energy = 0.6, 110
    ob = bpy.data.objects.new(light.name, light)
    ob.location = (x + W / 2, D / 2, H - 0.1)
    col.objects.link(ob)
    B.parts = parts
    return B


def fur(i, kind, x, y, deg=0.0, scale=1.0):
    me = bpy.data.meshes.get("fur_" + kind) or bpy.data.meshes[kind]
    m4 = Matrix.Translation((i * GAP + x, y, 0)) @ Matrix.Rotation(math.radians(deg), 4, "Z") @ Matrix.Scale(scale, 4)
    put(me, m4, f"atlas_fur_{i}_{kind}", col)


def frame(B, x, z, w, h, m):
    B(x - w / 2 - 0.04, x + w / 2 + 0.04, D - 0.04, D, z - h / 2 - 0.04, z + h / 2 + 0.04, WALNUT)
    B(x - w / 2, x + w / 2, D - 0.05, D - 0.04, z - h / 2, z + h / 2, m)


def bookcase(B, x0, x1, h=2.2, d=0.32, fill=BOOKS):
    B(x0, x0 + 0.03, D - d, D, 0, h, OAK)
    B(x1 - 0.03, x1, D - d, D, 0, h, OAK)
    n = int(h / 0.36)
    for k in range(n + 1):
        z = k * (h - 0.03) / n
        B(x0, x1, D - d, D, z, z + 0.03, OAK)
        x = x0 + 0.05
        while k < n and x < x1 - 0.1:
            w = rng.uniform(0.03, 0.07)
            if rng.random() < 0.9:
                B(x, x + w, D - d + 0.04, D - 0.03, z + 0.03, z + 0.03 + rng.uniform(0.2, 0.3), rng.choice(fill))
            x += w + 0.004


def floor_lamp(B, x, y):
    B(x - 0.12, x + 0.12, y - 0.12, y + 0.12, 0, 0.03, WALNUT)
    B(x - 0.012, x + 0.012, y - 0.012, y + 0.012, 0.03, 1.45, WALNUT)
    B(x - 0.16, x + 0.16, y - 0.16, y + 0.16, 1.45, 1.75, simple_mat("atlas_shade", (1.0, 0.85, 0.6), emit=3.0))


def living(i, B):
    fur(i, "sofa", 1.25, D - 0.5)
    fur(i, "coffee", 1.25, D - 1.45)
    fur(i, "prop_plant1", 2.6, D - 0.45)
    floor_lamp(B, 0.3, D - 0.35)
    frame(B, 1.25, 1.65, 1.1, 0.6, FABRIC[1])
    B(0.3, 2.3, D - 2.2, D - 0.9, 0, 0.012, FABRIC[2])  # 러그


def bedroom(i, B):
    B(0.55, 2.15, D - 2.05, D - 0.06, 0.12, 0.32, WALNUT)
    B(0.57, 2.13, D - 2.03, D - 0.08, 0.32, 0.52, WHITE)
    B(0.55, 2.15, D - 2.05, D - 0.75, 0.5, 0.58, FABRIC[1])  # 이불
    for x in (0.7, 1.45):
        B(x, x + 0.6, D - 0.55, D - 0.15, 0.52, 0.66, WHITE)
    B(0.5, 2.2, D - 0.06, D, 0, 1.15, WALNUT)  # 머리판
    B(2.3, 2.75, D - 0.45, D - 0.05, 0, 0.5, OAK)
    B(2.45, 2.6, D - 0.32, D - 0.18, 0.5, 0.62, WHITE)
    B(2.4, 2.65, D - 0.38, D - 0.12, 0.62, 0.85, simple_mat("atlas_shade", (1.0, 0.85, 0.6), emit=3.0))
    frame(B, 1.35, 1.9, 0.7, 0.5, FABRIC[4])
    B(0, 0.6, D - 1.9, D - 0.9, 0, 2.1, OAK)  # 옷장


def office(i, B):
    fur(i, "desk", 1.2, D - 0.9)
    bookcase(B, 2.1, 2.95, fill=ITEMS)
    B(0.75, 1.35, D - 0.5, D - 0.44, 0.82, 1.2, INK)  # 모니터
    B(1.0, 1.1, D - 0.5, D - 0.42, 0.79, 0.84, INK)
    fur(i, "prop_plant2", 0.3, D - 0.4)
    frame(B, 0.9, 1.9, 0.9, 0.55, WHITE)
    B(0.05, 0.5, D - 2.4, D - 1.6, 0, 1.3, STEEL)  # 서류함


def kitchen(i, B):
    B(0, 2.3, D - 0.6, D, 0, 0.86, WHITE)
    B(0, 2.3, D - 0.63, D, 0.86, 0.9, STONE)
    B(0, 2.3, D - 0.35, D, 1.45, 2.2, WHITE)
    for x in (0.57, 1.15, 1.72):
        B(x, x + 0.01, D - 0.61, D - 0.6, 0.05, 0.84, INK)
        B(x, x + 0.01, D - 0.36, D - 0.35, 1.47, 2.18, INK)
    B(2.32, 2.98, D - 0.68, D, 0, 1.85, STEEL)  # 냉장고
    B(0.3, 0.6, D - 0.45, D - 0.15, 0.9, 1.15, ITEMS[0])
    B(1.3, 1.5, D - 0.4, D - 0.2, 0.9, 1.2, STEEL)
    fur(i, "cafeset", 1.2, D - 1.9, 90)


def library(i, B):
    bookcase(B, 0.05, 1.5, h=2.5)
    bookcase(B, 1.5, 2.95, h=2.5)
    fur(i, "armchair", 0.75, D - 1.15, 25)
    floor_lamp(B, 0.25, D - 0.7)
    B(1.4, 2.6, D - 1.9, D - 0.9, 0, 0.012, FABRIC[0])


def dining(i, B):
    fur(i, "cafeset", 1.5, D - 1.3, 90, 1.15)
    B(0.3, 2.0, D - 0.45, D, 0, 0.85, WALNUT)  # 장식장
    fur(i, "vase", 0.7, D - 0.22)
    bpy.data.objects[f"atlas_fur_{i}_vase"].location.z = 0.85
    fur(i, "prop_plant1", 2.6, D - 0.4)
    frame(B, 1.15, 1.75, 1.3, 0.7, FABRIC[3])


def storage(i, B):
    for x, y, s, n in ((0.2, 0.55, 0.5, 3), (0.8, 0.5, 0.45, 2), (2.3, 0.6, 0.55, 3), (1.5, 0.45, 0.4, 1)):
        for k in range(n):
            j = rng.uniform(-0.04, 0.04)
            B(x + j, x + s + j, D - y, D - y + s, k * s, (k + 1) * s - 0.01, CARD)
    B(1.25, 2.1, D - 0.05, D, 0.9, 2.0, STEEL)  # 벽 선반
    B(0.05, 0.1, D - 1.6, D - 1.55, 0, 1.9, STEEL)
    B(0.05, 0.5, D - 1.6, D - 1.2, 1.2, 1.24, STEEL)


def lounge(i, B):
    B(0.6, 2.4, D - 0.45, D - 0.05, 0, 0.45, WALNUT)  # TV장
    B(0.8, 2.2, D - 0.2, D - 0.15, 0.55, 1.35, INK)
    B(0.83, 2.17, D - 0.21, D - 0.2, 0.58, 1.32, SCREEN)
    fur(i, "armchair", 0.5, D - 1.6, -50)
    fur(i, "armchair", 2.5, D - 1.6, 50)
    fur(i, "prop_plant2", 2.75, D - 0.35)
    B(0.9, 2.1, D - 2.1, D - 1.1, 0, 0.012, FABRIC[4])


ROOMS = [  # (꾸밈, 벽 색, 바닥)
    (living, (0.86, 0.82, 0.74), OAK),
    (bedroom, (0.7, 0.76, 0.8), simple_mat("atlas_carpet", (0.5, 0.47, 0.42), rough=0.95)),
    (office, (0.85, 0.85, 0.83), simple_mat("atlas_lino", (0.35, 0.36, 0.38), rough=0.5)),
    (kitchen, (0.88, 0.84, 0.72), tex_mat("atlas_tiles", "square_tiles", None)),
    (library, (0.45, 0.52, 0.45), WALNUT),
    (dining, (0.8, 0.62, 0.5), OAK),
    (storage, (0.7, 0.7, 0.68), tex_mat("atlas_concrete", "concrete_floor_worn_001", None)),
    (lounge, (0.62, 0.55, 0.62), WALNUT),
]
assert len(ROOMS) == COLS * ROWS

for i, (fn, wall_rgb, floor_m) in enumerate(ROOMS):
    B = shell(i, wall_rgb, floor_m)
    fn(i, B)
    put(boxes_mesh(f"atlas_room_{i}", B.parts, bevel=0.006), Matrix(), f"atlas_room_{i}", col)

# ---- 렌더 ----
cam = bpy.data.objects.new("atlas_cam", bpy.data.cameras.new("atlas_cam"))
col.objects.link(cam)
scene.camera = cam
cam.rotation_euler = (math.pi / 2, 0, 0)  # +Y를 본다
cam.data.sensor_fit = "HORIZONTAL"
cam.data.angle = 2 * math.atan(W / 2 / D)
cam.data.clip_start = D - 0.01  # 창 앞면부터 그린다
scene.world = bpy.data.worlds.new("atlas_world")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
r = scene.render
r.engine = "CYCLES"
r.resolution_x = r.resolution_y = TILE_PX
r.resolution_percentage = 100
r.image_settings.file_format = "PNG"
scene.cycles.device = "GPU"
scene.cycles.samples = 256
scene.cycles.use_denoising = True
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"

atlas = np.zeros((ROWS * TILE_PX, COLS * TILE_PX, 4), np.float32)
tmp = os.path.join(tempfile.gettempdir(), "atlas_tile.png")
for i in range(len(ROOMS)):
    cam.location = (i * GAP + W / 2, -D, H / 2)
    r.filepath = tmp
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(tmp)
    px = np.empty(TILE_PX * TILE_PX * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    cx, cy = i % COLS, ROWS - 1 - i // COLS  # 0번이 왼쪽 위. 픽셀 배열은 아래 줄부터다
    atlas[cy * TILE_PX:(cy + 1) * TILE_PX, cx * TILE_PX:(cx + 1) * TILE_PX] = px.reshape(TILE_PX, TILE_PX, 4)
atlas[..., 3] = 1
os.makedirs(os.path.dirname(OUT), exist_ok=True)
out = bpy.data.images.new("rooms_atlas", COLS * TILE_PX, ROWS * TILE_PX)
out.pixels.foreach_set(atlas.ravel())
out.filepath_raw, out.file_format = OUT, "PNG"
out.save()
bpy.data.images.remove(out)

# ---- 뒷정리: 임시 장면과 거기 만든 것 ----
bpy.context.window.scene = old_scene
for ob in list(scene.collection.objects):
    bpy.data.objects.remove(ob)
bpy.data.scenes.remove(scene)
purge()
print("room atlas:", OUT)
