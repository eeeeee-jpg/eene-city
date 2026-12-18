"""
광장 거리의 때와 잡동사니. plaza.blend에서 plaza_dress.py 다음에 실행한다. 다시 돌려도 된다.
  - 바닥 데칼: 연석 밑 먼지, 주차 자리 기름 자국, 물웅덩이 (decal_*: 웹에서 표면 위에 겹쳐 그린다)
  - 맨홀, 배수구 (street_clutter 메시 하나, extras.nocollide)
도로: 해안도로 y -32~-18, 서·동 도로 x ±22~±30, 북 도로 y 22~32 (plaza_dress.py).
"""

import os
import random

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
exec(open(os.path.join(ROOT, "scripts", "bake", "lib.py"), encoding="utf-8").read())

Z0 = 0.15
props = bpy.data.collections["props"]
for o in [o for o in props.objects if o.name.startswith(("decal_ground", "decal_puddle", "street_"))]:
    bpy.data.objects.remove(o)
rng = random.Random(3)
NO = {"nocollide": True}
Z = 0.016  # 차선 페인트(0.012) 위


def strip(a, b, fixed, toward, along_x):
    """연석(fixed)에서 도로 쪽(toward)으로 1.2m 번지는 먼지 띠. a~b는 연석을 따라가는 구간."""
    e = fixed + toward * 1.2
    pts = [(a, fixed, Z), (b, fixed, Z), (b, e, Z), (a, e, Z)] if along_x else [(fixed, a, Z), (fixed, b, Z), (e, b, Z), (e, a, Z)]
    return (pts, (abs(b - a) / 3.0, 1))


def blob(x, y, rx, ry, z):
    return ([(x - rx, y - ry, z), (x + rx, y - ry, z), (x + rx, y + ry, z), (x - rx, y + ry, z)], (1, 1))


dirt = decal_mat("mat_decal_ground_dirt", decal_image("img_dirt", "dirt"), (0.07, 0.06, 0.05))
oil = decal_mat("mat_decal_oil", decal_image("img_blob", "blob"), (0.03, 0.03, 0.035), rough=0.5)
wet = decal_mat("mat_decal_puddle", decal_image("img_blob2", "blob"), (0.05, 0.06, 0.07), rough=0.03)

quads = [strip(-120, 120, -18, -1, True), strip(-120, 120, -32, 1, True), strip(-22, 22, 22, 1, True), strip(-30, 30, 32, -1, True)]
for sx in (-1, 1):
    quads += [strip(-18, 32, sx * 30, -sx, False), strip(-18, 22, sx * 22, sx, False)]
put(quads_mesh("decal_ground_dirt", quads, dirt), Matrix(), "decal_ground_dirt", props, {"decal": True} | NO)

blobs = [blob(rng.choice((-1, 1)) * rng.uniform(22.6, 24), rng.uniform(-14, 18), r, r * 1.3, Z + 0.001) for r in [rng.uniform(0.5, 1.2) for _ in range(10)]]
blobs += [blob(rng.uniform(-18, 18), rng.uniform(22.6, 24), r * 1.3, r, Z + 0.001) for r in [rng.uniform(0.5, 1.2) for _ in range(5)]]
put(quads_mesh("decal_ground_oil", blobs, oil), Matrix(), "decal_ground_oil", props, {"decal": True} | NO)
puddles = [blob(x, y, r, r * 0.7, Z + 0.002) for x, y, r in ((-27, -3, 2.0), (28.5, 14, 1.8), (-8, 30.5, 2.4), (40, -19.6, 2.2), (-55, -30.5, 2.0), (10, -29, 1.6))]
put(quads_mesh("decal_puddle", puddles, wet), Matrix(), "decal_puddle", props, {"decal": True} | NO)

IRON = simple_mat("mat_iron", (0.07, 0.07, 0.075), rough=0.55, metal=1.0)
parts = []
for x, y in ((-26, 5), (26, -5), (0, 27), (-60, -29), (50, -21), (-26, -22)):  # 맨홀: 테두리와 뚜껑 격자
    parts.append((x - 0.42, y - 0.42, 0.002, x + 0.42, y + 0.42, 0.018, IRON))
    for k in range(5):
        parts.append((x - 0.34 + k * 0.15, y - 0.34, 0.018, x - 0.26 + k * 0.15, y + 0.34, 0.026, IRON))
for x, y in ((-22.5, -10), (22.5, 10), (-10, 22.4), (60, -18.4)):  # 배수구
    a, b = (0.25, 0.6) if abs(x) == 22.5 else (0.6, 0.25)
    parts.append((x - a, y - b, 0.002, x + a, y + b, 0.02, IRON))
put(boxes_mesh("street_clutter", parts, bevel=0.008), Matrix(), "street_clutter", props, NO)
purge()
print("plaza street:", len(quads) + len(blobs) + len(puddles), "decals")
