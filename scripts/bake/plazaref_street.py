"""
레퍼런스 버전 거리의 때와 잡동사니. plaza-ref.blend에서 plazaref_fronts.py 다음에 실행한다. 다시 돌려도 된다.

  - 바닥 데칼: 연석 따라 낀 먼지, 주차 자리 기름 자국, 물웅덩이 (decal_*: 웹에서 표면 위에 겹쳐 그린다)
  - 맨홀, 주차 칸 선, 주차 미터기, 소화전, 정지 표지판 (street_clutter 메시 하나)
  - 동서 도로 북쪽의 전봇대와 늘어진 전선 (street_poles 메시 하나)
전부 extras.nocollide다. 메시 하나의 상자가 거리 전체를 덮어서 충돌에 넣으면 길이 막힌다.
"""

import os
import random

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
exec(open(os.path.join(ROOT, "scripts", "bake", "lib.py"), encoding="utf-8").read())

Z0 = 0.15  # 인도 높이
props = bpy.data.collections["props"]
for o in [o for o in props.objects if o.name.startswith(("decal_ground", "decal_puddle", "street_"))]:
    bpy.data.objects.remove(o)
rng = random.Random(11)
NO = {"nocollide": True}


def flat(x0, y0, x1, y1, z, u, v, flip=False):
    """바닥에 깔리는 사각형. flip이면 그림의 아래(진한 쪽)가 x1 쪽으로 간다."""
    pts = [(x0, y0, z), (x0, y1, z), (x1, y1, z), (x1, y0, z)]  # v가 +x로 자란다
    if flip:
        pts = [(x1, y1, z), (x1, y0, z), (x0, y0, z), (x0, y1, z)]
    return (pts, (u, v))


# ---- 바닥 데칼 ----
dirt = decal_mat("ref_decal_ground_dirt", decal_image("ref_dirt", "dirt"), (0.07, 0.06, 0.05))
oil = decal_mat("ref_decal_oil", decal_image("ref_blob", "blob"), (0.03, 0.03, 0.035), rough=0.5)
wet = decal_mat("ref_decal_puddle", decal_image("ref_blob2", "blob"), (0.05, 0.06, 0.07), rough=0.03)

quads = [flat(-8, -40, -6.8, 30, 0.012, 23, 1), flat(6.8, -40, 8, 30, 0.012, 23, 1, flip=True)]  # 대로 연석 밑
for ya, yb in ((30, 31.2), (50, 48.8)):  # 동서 도로 양쪽 연석 밑. 연석 쪽(ya)이 진하다
    for xa, xb in ((-160, -8), (8, 160)):
        quads.append(([(xa, ya, 0.012), (xb, ya, 0.012), (xb, yb, 0.012), (xa, yb, 0.012)], (50, 1)))
put(quads_mesh("decal_ground_dirt", quads, dirt), Matrix(), "decal_ground_dirt", props, {"decal": True} | NO)

blobs, puddles = [], []
for k in range(16):  # 주차 자리 기름 자국
    x, y, r = rng.choice((-1, 1)) * rng.uniform(6.2, 7.2), rng.uniform(-38, 28), rng.uniform(0.5, 1.3)
    blobs.append(flat(x - r, y - r * 1.3, x + r, y + r * 1.3, 0.013, 1, 1))
for x, y, r in ((-7.0, -31, 1.6), (6.9, 12, 2.2), (-3, 34, 2.5), (40, 31.5, 2.0), (-60, 48.6, 1.8), (2, -44, 2.6)):
    puddles.append(flat(x - r, y - r * 0.7, x + r, y + r * 0.7, 0.014, 1, 1))
put(quads_mesh("decal_ground_oil", blobs, oil), Matrix(), "decal_ground_oil", props, {"decal": True} | NO)
put(quads_mesh("decal_puddle", puddles, wet), Matrix(), "decal_puddle", props, {"decal": True} | NO)

# ---- 잡동사니 ----
IRON = simple_mat("ref_iron", (0.07, 0.07, 0.075), rough=0.55, metal=1.0)
STEEL = simple_mat("ref_frame", (0.75, 0.76, 0.78), rough=0.3, metal=1.0)
GREY = simple_mat("ref_meter_grey", (0.35, 0.37, 0.38), rough=0.5, metal=0.6)
REDP = simple_mat("ref_hydrant_red", (0.6, 0.06, 0.04), rough=0.45)
WHITE = simple_mat("ref_paint_white", (0.8, 0.8, 0.78), rough=0.7)
STOP = simple_mat("ref_stop_red", (0.65, 0.04, 0.04), rough=0.4)
parts = []
for sx in (-1, 1):
    for y in range(-36, 30, 6):
        a, b = sorted((sx * 5.4, sx * 7.9))
        parts.append((a, y - 0.05, 0.004, b, y + 0.05, 0.012, WHITE))  # 주차 칸 선
        x = sx * 8.45  # 주차 미터기
        parts.append((x - 0.03, y + 0.97, Z0, x + 0.03, y + 1.03, Z0 + 1.05, STEEL))
        parts.append((x - 0.09, y + 0.93, Z0 + 1.05, x + 0.09, y + 1.07, Z0 + 1.38, GREY))
        parts.append((x - 0.1, y + 0.95, Z0 + 1.2, x + 0.1, y + 1.05, Z0 + 1.32, IRON))
for x, y in ((-8.5, -38), (8.5, 27), (-30, 29.4), (45, 50.6)):  # 소화전
    parts.append((x - 0.13, y - 0.13, Z0, x + 0.13, y + 0.13, Z0 + 0.6, REDP))
    parts.append((x - 0.17, y - 0.17, Z0 + 0.6, x + 0.17, y + 0.17, Z0 + 0.68, REDP))
    parts.append((x - 0.09, y - 0.09, Z0 + 0.68, x + 0.09, y + 0.09, Z0 + 0.8, REDP))
    parts.append((x - 0.22, y - 0.06, Z0 + 0.38, x + 0.22, y + 0.06, Z0 + 0.5, REDP))
for x, y in ((0.0, -20), (-3.5, 5), (3.5, 22), (-40, 40), (60, 36), (0, -46)):  # 맨홀: 테두리와 뚜껑 격자
    parts.append((x - 0.42, y - 0.42, 0.002, x + 0.42, y + 0.42, 0.014, IRON))
    for k in range(5):
        parts.append((x - 0.34 + k * 0.15, y - 0.34, 0.014, x - 0.26 + k * 0.15, y + 0.34, 0.022, IRON))
for x, y in ((-8.6, 29.2), (8.6, -39.2)):  # 배수구
    parts.append((x - 0.6, y - 0.25, 0.002, x + 0.6, y + 0.25, 0.016, IRON))
items = [(boxes_mesh("street_boxes", parts, bevel=0.008), Matrix())]
for x, y, rot in ((-8.6, 28.6, 180), (8.6, -39.4, 0)):  # 정지 표지판: 팔각판 + 글자
    post = boxes_mesh("stop_post", [(-0.03, -0.03, 0, 0.03, 0.03, 2.2, STEEL)], bevel=0)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.4, radius2=0.4, depth=0.03,
                          matrix=Matrix.Translation((0, -0.05, 2.5)) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Rotation(math.pi / 8, 4, "Z"))
    plate = bpy.data.meshes.new("stop_plate")
    bm.to_mesh(plate)
    bm.free()
    plate.uv_layers.new(name="UVMap")
    plate.materials.append(STOP)
    txt = text_mesh("stop_txt", "STOP", "arialbd.ttf", 0.24, 0.01, WHITE)
    m4 = Matrix.Translation((x, y, Z0)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
    items += [(post, m4), (plate, m4), (txt, m4 @ Matrix.Translation((0, -0.07, 2.4)))]
put(join_meshes("street_clutter", items), Matrix(), "street_clutter", props, NO)

# ---- 전봇대와 전선 ----
WOODP = tex_mat("ref_pole_wood", "palm_tree_bark", (0.45, 0.35, 0.28))
poles = [x for x in range(-150, 151, 30) if abs(x) > 40]
parts = []
for x in poles:
    parts.append((x - 0.14, 51.36, Z0, x + 0.14, 51.64, Z0 + 9.5, WOODP))
    parts.append((x - 0.06, 50.3, Z0 + 8.6, x + 0.06, 52.7, Z0 + 8.74, WOODP))  # 가로대
    for y in (50.45, 51.1, 51.9, 52.55):
        parts.append((x - 0.04, y - 0.04, Z0 + 8.74, x + 0.04, y + 0.04, Z0 + 8.9, GREY))  # 애자
    parts.append((x - 0.25, 51.1, Z0 + 6.6, x + 0.25, 51.36, Z0 + 7.3, GREY))  # 변압기 통
verts, faces = [], []
for xa, xb in zip(poles, poles[1:]):
    if xb - xa > 30:  # 교차로 위는 건너뛴다
        continue
    for y in (50.45, 51.1, 51.9, 52.55):
        for k in range(12):  # 늘어진 선: 세로 띠와 가로 띠를 겹쳐 어느 쪽에서 봐도 보이게
            ts = [k / 12, (k + 1) / 12]
            pt = [(xa + (xb - xa) * t, Z0 + 8.9 - 1.1 * 4 * t * (1 - t)) for t in ts]
            for dy, dz in ((0, 0.012), (0.012, 0)):
                n = len(verts)
                verts += [(pt[0][0], y - dy, pt[0][1] - dz), (pt[1][0], y - dy, pt[1][1] - dz),
                          (pt[1][0], y + dy, pt[1][1] + dz), (pt[0][0], y + dy, pt[0][1] + dz)]
                faces.append((n, n + 1, n + 2, n + 3))
wires = bpy.data.meshes.new("street_wires")
wires.from_pydata(verts, [], faces)
wires.uv_layers.new(name="UVMap")
wires.materials.append(IRON)
put(join_meshes("street_poles", [(boxes_mesh("pole_boxes", parts, bevel=0.01), Matrix()), (wires, Matrix())]), Matrix(), "street_poles", props, NO)

purge()
print("plaza-ref street:", len(quads) + len(blobs) + len(puddles), "decals,", len(poles), "poles")
