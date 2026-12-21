"""
레퍼런스 버전: 법원과 미술관의 자리를 바꾼다 (2026-12-21 사용자 지시, 법원 레퍼런스 사진: 기둥 현관·박공·돔이 있는 석조 법원).
plaza-ref.blend 에서 plazaref_dress.py 다음에 실행한다. 다시 돌려도 된다 (court_* 를 지우고 다시 만든다).

건물 덩어리는 크기가 달라 옮기지 않는다. 대로 끝 큰 건물(bld_museum)을 법원으로 새로 입히고,
동쪽 건물(bld_court)은 간판만 미술관으로 바꾼다. 이름은 그대로 둔다 (라이트맵·충돌이 이름을 쓴다).
"""

import os

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
exec(open(os.path.join(ROOT, "scripts", "bake", "lib.py"), encoding="utf-8").read())

D = bpy.data
props = D.collections["props"]
NO = {"nocollide": True}
for o in [o for o in D.objects if o.name.startswith("court_") or o.name in (
    "front_bld_museum", "sign_bld_museum", "glass_bld_museum", "win_bld_museum", "room_bld_museum",
    "bld_museum_awning", "bld_museum_band", "sign_bld_court",
) or o.name.startswith("fur_bld_museum")]:
    D.objects.remove(o)

STONE = simple_mat("court_stone", (0.78, 0.78, 0.75), rough=0.75)
TRIM = simple_mat("court_trim", (0.88, 0.88, 0.85), rough=0.7)
SLATE = simple_mat("court_slate", (0.1, 0.13, 0.15), rough=0.45, metal=0.3)
GLASS = simple_mat("court_glass", (0.05, 0.1, 0.11), rough=0.08)
FRAME = simple_mat("court_frame", (0.12, 0.3, 0.3), rough=0.5)
WOOD = simple_mat("court_wood", (0.3, 0.14, 0.05), rough=0.5)
INK = simple_mat("court_ink", (0.12, 0.12, 0.12), rough=0.6)
for n in ("bld_museum", "bld_museum_roof"):
    D.objects[n].data.materials[0] = STONE

G = 0.2  # 인도 윗면
X0, X1, YF, H = -18.0, 18.0, 28.0, 8.1  # 건물 정면 (남쪽을 본다)
PW, PD = 8.2, 3.6  # 현관 반폭, 내민 길이
POD = G + 0.3  # 현관 바닥
EZ0, EZ1 = 6.3, 7.4  # 엔타블러처
parts = [(X0, YF - 0.12, G, X1, YF + 0.3, H, STONE)]  # 유리 정면을 막는 새 벽
parts += [(X0 - 0.1, YF - 0.3, H - 0.35, X1 + 0.1, YF + 0.3, H + 0.1, TRIM)]  # 처마 돌림띠
parts += [(X0 - 0.05, YF - 0.2, G, X1 + 0.05, YF + 0.3, G + 0.7, TRIM)]  # 밑돌


def window(x, z0, z1, w=1.3, y=YF - 0.12):
    parts.append((x - w / 2 - 0.14, y - 0.1, z0 - 0.14, x + w / 2 + 0.14, y + 0.05, z1 + 0.14, TRIM))
    parts.append((x - w / 2, y - 0.13, z0, x + w / 2, y + 0.05, z1, GLASS))
    parts.append((x - 0.03, y - 0.15, z0, x + 0.03, y, z1, FRAME))
    for k in (1, 2):
        z = z0 + (z1 - z0) * k / 3
        parts.append((x - w / 2, y - 0.15, z - 0.025, x + w / 2, y, z + 0.025, FRAME))
    parts.append((x - w / 2 - 0.25, y - 0.22, z0 - 0.26, x + w / 2 + 0.25, y, z0 - 0.14, TRIM))  # 창대


for sx in (-1, 1):
    for x in (10.6, 13.4, 16.2):
        window(sx * x, 1.5, 3.5)
        window(sx * x, 4.9, 7.0)
    for x in (2.6, 5.6):  # 현관 안쪽
        window(sx * x, 4.5, 6.0)
    window(sx * 5.6, 1.6, 3.6)
window(0, 4.5, 6.0)
# 문: 나무 두 짝, 돌 테두리
parts.append((-1.25, YF - 0.3, POD, 1.25, YF, 3.75, TRIM))
parts.append((-0.95, YF - 0.34, POD, 0.95, YF, 3.4, WOOD))
parts.append((-0.015, YF - 0.36, POD, 0.015, YF, 3.4, INK))
for sx in (-1, 1):
    for z0, z1 in ((POD + 0.25, 1.4), (1.6, 2.3), (2.5, 3.2)):
        parts.append((sx * 0.5 - 0.3, YF - 0.37, z0, sx * 0.5 + 0.3, YF - 0.34, z1, GLASS if z0 > 1.5 else INK))
    parts.append((sx * 0.1 - 0.02, YF - 0.42, 1.45, sx * 0.1 + 0.02, YF - 0.34, 1.55, std("chrome")))
# 현관 바닥과 계단 (보기만 한다. 걷는 높이는 그대로)
parts.append((-PW - 0.6, YF - PD - 0.5, G, PW + 0.6, YF, POD, TRIM))
for k in range(2):
    d = 0.35 * (k + 1)
    parts.append((-PW - 0.6 - d, YF - PD - 0.5 - d, G, PW + 0.6 + d, YF, POD - 0.1 * (k + 1), TRIM))
# 엔타블러처와 박공 밑
parts.append((-PW - 0.5, YF - PD - 0.35, EZ0, PW + 0.5, YF, EZ1, TRIM))
parts.append((-PW - 0.75, YF - PD - 0.6, EZ1, PW + 0.75, YF, EZ1 + 0.18, TRIM))
items = [(boxes_mesh("court_boxes", parts, bevel=0.01), Matrix())]

# 기둥 여섯: 살짝 가는 원통, 받침과 머리
bm = bmesh.new()
COLS = [-7.2, -4.4, -1.5, 1.5, 4.4, 7.2]
CY = YF - PD
for x in COLS:
    for r0, r1, z0, z1 in ((0.62, 0.62, POD, POD + 0.14), (0.55, 0.5, POD + 0.14, POD + 0.3), (0.46, 0.38, POD + 0.3, EZ0 - 0.4),
                           (0.42, 0.6, EZ0 - 0.4, EZ0 - 0.2)):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=r0, radius2=r1, depth=z1 - z0,
                              matrix=Matrix.Translation((x, CY, (z0 + z1) / 2)))
for f in bm.faces:
    f.smooth = abs(f.normal.z) < 0.9
cols = D.meshes.new("court_cols")
bm.to_mesh(cols)
bm.free()
cols.uv_layers.new(name="UVMap")
cols.materials.append(TRIM)
items.append((cols, Matrix()))
items.append((boxes_mesh("court_caps", [(x - 0.66, CY - 0.66, EZ0 - 0.2, x + 0.66, CY + 0.66, EZ0, TRIM) for x in COLS], bevel=0.02), Matrix()))

# 박공: 삼각 지붕과 안쪽 삼각 벽
bm = bmesh.new()
A, PZ, APEX = PW + 0.75, EZ1 + 0.18, EZ1 + 2.6
ya, yb = YF - PD - 0.6, YF + 0.3
vs = [bm.verts.new(p) for p in ((-A, ya, PZ), (A, ya, PZ), (0, ya, APEX), (-A, yb, PZ), (A, yb, PZ), (0, yb, APEX))]
for idx, mi in (((0, 1, 2), 0), ((4, 3, 5), 0), ((0, 2, 5, 3), 1), ((2, 1, 4, 5), 1), ((1, 0, 3, 4), 0)):
    bm.faces.new([vs[i] for i in idx]).material_index = mi
ped = D.meshes.new("court_pediment")
bm.to_mesh(ped)
bm.free()
ped.uv_layers.new(name="UVMap")
ped.materials.append(TRIM)
ped.materials.append(SLATE)
items.append((ped, Matrix()))

# 돔: 북통, 반구, 꼭대기 등과 첨탑
bm = bmesh.new()
DX, DY, DR = 0.0, 34.0, 3.4
ring(bm, 0, DR, H, H + 2.6, 0)
ring(bm, 0, DR + 0.25, H + 2.6, H + 2.85, 0)
n0 = len(bm.verts)
bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=DR, matrix=Matrix.Translation((0, 0, H + 2.85)) @ Matrix.Diagonal((1, 1, 0.85, 1)))
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts[n0:] if v.co.z < H + 2.84], context="VERTS")
top = H + 2.85 + DR * 0.85
ring(bm, 0, 0.55, top - 0.15, top + 0.9, 0, seg=16)
ring(bm, 0, 0.75, top + 0.9, top + 1.0, 2, seg=16)
ring(bm, 0, 0.04, top + 1.0, top + 3.4, 2, seg=6)
for f in bm.faces:
    if f.calc_center_median().z > H + 2.86 and f.material_index == 0 and f.calc_center_median().z < top - 0.1 and len(f.verts) <= 4 and abs(f.normal.z) < 0.999:
        f.material_index = 2
        f.smooth = True
dome = D.meshes.new("court_dome")
bm.to_mesh(dome)
bm.free()
dome.uv_layers.new(name="UVMap")
for m in (TRIM, GLASS, SLATE):
    dome.materials.append(m)
items.append((dome, Matrix.Translation((DX, DY, 0))))
wins = []
for k in range(12):  # 북통의 창
    a = 2 * math.pi * k / 12
    wins.append((boxes_mesh("court_dw", [(-0.3, -0.06, H + 0.7, 0.3, 0.06, H + 2.1, GLASS)], bevel=0), Matrix.Translation((DX + math.sin(a) * DR, DY - math.cos(a) * DR, 0)) @ Matrix.Rotation(a, 4, "Z")))
items += wins

tm = text_mesh("court_name", "DISTRICT COURT", "timesbd.ttf", 0.62, 0.04, INK)
items.append((tm, Matrix.Translation((0, YF - PD - 0.35, EZ0 + 0.32))))
put(join_meshes("court_front", items), Matrix(), "court_front", props, NO)
for tmp, _ in items:
    D.meshes.remove(tmp)

# 동쪽 건물은 미술관이 된다: 차양 끝의 글자만 바꾼다 (정면은 -x)
tm = text_mesh("sign_bld_court", "MUSEUM OF MODERN FEELING", "GOTHIC.TTF", 0.5, 0.06, D.materials.get("ref_letter_1") or INK)
tw = max(v.co.x for v in tm.vertices) - min(v.co.x for v in tm.vertices)
put(tm, Matrix.Translation((9.9, 14.5, 3.65)) @ Matrix.Rotation(-math.pi / 2, 4, "Z") @ Matrix.Scale(min(1, 11.5 / tw), 4), "sign_bld_court", props, NO)
purge()
print("court done")
