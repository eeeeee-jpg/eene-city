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
# 키를 세 배(24m)로 (2026-12-22 사용자 지시. 두 배로는 모자랐다). 문은 사람 크기로 두고 층 높이·창·기둥을 키운다
X0, X1, YF, H = -18.0, 18.0, 28.0, 24.0  # 건물 정면 (남쪽을 본다)
body, roof = D.objects["bld_museum"], D.objects["bld_museum_roof"]
zs = [(body.matrix_world @ Vector(c)).z for c in body.bound_box]
if max(zs) < H - 1:  # 구운 덩어리는 다시 만들지 않고 늘인다. 지붕은 그만큼 올린다
    f = (H + 0.05 - min(zs)) / (max(zs) - min(zs))
    body.matrix_world = Matrix.Translation((0, 0, min(zs))) @ Matrix.Diagonal((1, 1, f, 1)) @ Matrix.Translation((0, 0, -min(zs))) @ body.matrix_world
    roof.location.z += H + 0.05 - min((roof.matrix_world @ Vector(c)).z for c in roof.bound_box)
PW, PD = 8.2, 3.6  # 현관 반폭, 내민 길이
POD = G + 0.3  # 현관 바닥
EZ0, EZ1 = 19.4, 21.6  # 엔타블러처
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
        window(sx * x, 2.0, 5.4, 1.5)
        window(sx * x, 8.8, 12.8, 1.5)
        window(sx * x, 16.2, 20.6, 1.5)
    for x in (2.6, 5.6):  # 현관 안쪽
        window(sx * x, 8.8, 12.4)
        window(sx * x, 14.8, 18.4)
    window(sx * 5.6, 2.0, 5.4)
window(0, 8.8, 12.4)
window(0, 14.8, 18.4)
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
COLS = [-7.2, -4.4, 4.4, 7.2]  # 가운데 둘은 뺐다 (2026-12-22 사용자 지시)
CY = YF - PD
for x in COLS:
    for r0, r1, z0, z1 in ((0.9, 0.9, POD, POD + 0.2), (0.82, 0.72, POD + 0.2, POD + 0.48), (0.68, 0.56, POD + 0.48, EZ0 - 0.6),
                           (0.6, 0.86, EZ0 - 0.6, EZ0 - 0.3)):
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
items.append((boxes_mesh("court_caps", [(x - 0.92, CY - 0.92, EZ0 - 0.3, x + 0.92, CY + 0.92, EZ0, TRIM) for x in COLS], bevel=0.02), Matrix()))

# 박공: 삼각 지붕과 안쪽 삼각 벽
bm = bmesh.new()
A, PZ, APEX = PW + 0.75, EZ1 + 0.18, EZ1 + 5.0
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

# 대로 입구에서도 읽히게 엔타블러처 높이를 거의 채운다
tm = text_mesh("court_name", "DISTRICT COURT", "timesbd.ttf", 1.7, 0.08, INK)
items.append((tm, Matrix.Translation((0, YF - PD - 0.35, EZ0 + 0.52))))
put(join_meshes("court_front", items), Matrix(), "court_front", props, NO)
for tmp, _ in items:
    D.meshes.remove(tmp)

# 동쪽 건물은 미술관이 된다. 남쪽 빈터까지 3층 새 동을 붙여 넓히고 높인다 (2026-12-21 사용자 지시).
# 대로 건물 선(x=12) 뒤라 높여도 법원 정면을 가리지 않는다. 옛 2층 건물은 북쪽 별관으로 남는다.
# 새 동은 정면 전체가 통유리이고, 안은 트인 홀에 나선 계단이 세 층을 잇는다 (2026-12-22 사용자 지시, 레퍼런스: 루브르 나선 계단)
WHITE, TEAL = D.materials["ref_white_tex"], D.materials["ref_teal_tex"]
bld = D.collections["buildings"]
# 옛 2층 건물과 단차 없이 한 건물로 합쳤다 (2026-12-22 사용자 지시). 법원 앞(y=22)까지 같은 높이, 같은 통유리
WY0, WY1, WH = -11.0, 22.0, 12.4  # 영화관과 3m 골목을 둔다
WM = (WY0 + WY1) / 2
WX = 11.97
FL, DECKS, DX0 = 0.17, (4.2, 8.2), 21.5  # 바닥, 2·3층 바닥 높이, 층 바닥이 시작하는 x (그 앞은 3층 높이로 트인 홀)
SX, SY, R0, R1, NSTEP = 16.6, WM, 1.2, 3.0, 24  # 나선 계단 중심, 안팎 반지름, 한 바퀴 단 수
ART = ((24.5, -7.0, 1.1), (27.5, -2.0, 1.0), (24.5, 0.5, 0.4), (27.5, 10.0, 1.1), (24.5, 14.0, 1.0), (27.5, 18.0, 0.4))  # 좌대 (x, y, 높이)


def YS(step):  # 건물 길이를 같은 간격으로 나눈 y 들
    n = round((WY1 - WY0 - 2.0) / step)
    return [WY0 + 1.0 + (WY1 - WY0 - 2.0) * (k + 0.5) / n for k in range(n)]


# 굽는 덩어리(껍데기와 실내)는 이미 있으면 다시 만들지 않는다 (다시 만들면 라이트맵 UV 가 사라져 굽기부터 해야 한다)
_w = D.objects.get("bld_court_wing")
if not _w or "room_bld_court_wing" not in D.objects or abs(max((_w.matrix_world @ Vector(c)).y for c in _w.bound_box) - WY1) > 0.1:
    # 옛 2층 건물과 그 실내, 전면 장식을 걷어낸다
    OLD = ("bld_court", "front_bld_court", "glass_bld_court", "win_bld_court", "room_bld_court", "fur_bld_court", "court_gallery", "court_art_", "court_wing_win", "court_wing_trim")
    for o in [o for o in D.objects if o.name.startswith(OLD)]:
        D.objects.remove(o)
    shell = [(12.0, WY0, 0.15, 32.0, WY0 + 0.3, WH, WHITE), (12.0, WY1 - 0.3, 0.15, 32.0, WY1, WH, WHITE),
             (31.7, WY0 + 0.3, 0.15, 32.0, WY1 - 0.3, WH, WHITE), (12.0, WY0, WH - 0.3, 32.0, WY1, WH, WHITE),
             (12.0, WY0 + 0.3, 10.9, 12.3, WY1 - 0.3, WH - 0.3, WHITE)]  # 옆벽 둘, 뒷벽, 지붕판, 간판을 다는 윗띠
    put(boxes_mesh("bld_court_wing", shell), Matrix(), "bld_court_wing", bld)
    put(boxes_mesh("bld_court_wing_roof", [(11.4, WY0 - 0.6, WH, 32.6, WY1, WH + 0.35, TEAL)]), Matrix(), "bld_court_wing_roof", bld)
    MFLOOR = simple_mat("mus_floor", (0.42, 0.42, 0.42), rough=0.25)  # 어두운 바닥이라야 흰 계단이 유리 너머로 읽힌다
    MWHITE = simple_mat("mus_white", (0.9, 0.9, 0.88), rough=0.6)
    MGRAY = simple_mat("mus_gray", (0.16, 0.17, 0.19), rough=0.45)
    LAMP, GOLD = D.materials["ref_downlight"], D.materials["ref_room_gold"]
    ya, yb = WY0 + 0.3, WY1 - 0.3
    room = [(12.0, ya, 0.05, 31.7, yb, FL, MFLOOR), (12.3, ya, WH - 0.36, 31.7, yb, WH - 0.3, MWHITE)]  # 바닥, 천장
    for dz in DECKS:  # 층 바닥과 계단에서 건너가는 다리
        room.append((DX0, ya, dz - 0.25, 31.7, yb, dz, MWHITE))
        room.append((SX + R1 - 0.3, SY - 0.9, dz - 0.2, DX0, SY + 0.9, dz, MWHITE))
    for top in (DECKS[0] - 0.25, DECKS[1] - 0.25, WH - 0.36):  # 천장 등판
        for x in ((24.0, 28.5) if top < 10 else (14.5, 19.0, 24.0, 28.5)):
            for y in YS(4.0):
                room.append((x - 0.7, y - 0.15, top - 0.03, x + 0.7, y + 0.15, top, LAMP))
    for lv, z in enumerate((FL, *DECKS)):  # 뒷벽 그림
        for k, y in enumerate(YS(3.3)):
            room.append((31.63, y - 1.05, z + 1.05, 31.7, y + 1.05, z + 2.75, GOLD))
            room.append((31.61, y - 0.95, z + 1.15, 31.63, y + 0.95, z + 2.65, D.materials[f"ref_item_{(k * 2 + lv) % 6}"]))
    for k, (x, y, h) in enumerate(ART):  # 좌대
        room.append((x - 0.35, y - 0.35, FL, x + 0.35, y + 0.35, FL + h, MWHITE))
    room += [(13.8, WM + 5.0, FL, 14.6, WM + 8.5, FL + 1.05, MGRAY), (13.75, WM + 4.95, FL + 1.05, 14.65, WM + 8.55, FL + 1.1, MWHITE)]  # 안내 데스크
    items = [(boxes_mesh("mus_tmp", room, bevel=0.006), Matrix())]
    # 나선 계단: 두 바퀴. 0도(+x, 다리 쪽)에서 시작해 한 바퀴마다 다음 층 다리에 닿는다
    step = boxes_mesh("mus_tmp", [(R0, 0, -0.12, R1, 0.84, 0, MWHITE), (R1, -0.02, -0.55, R1 + 0.07, 0.84, 0.12, MGRAY),
                                  (R0 - 0.06, -0.02, -0.45, R0, 0.36, 0.12, MGRAY)], bevel=0.004)
    for k in range(NSTEP * 2):
        lo, hi = ((FL, DECKS[0]) if k < NSTEP else DECKS)
        h = lo + (hi - lo) * ((k % NSTEP) + 1) / NSTEP
        items.append((step, Matrix.Translation((SX, SY, h)) @ Matrix.Rotation(2 * math.pi * k / NSTEP, 4, "Z")))
    put(join_meshes("room_bld_court_wing", items), Matrix(), "room_bld_court_wing", D.collections["interiors"])
    for me in [m for m in D.meshes if m.name.startswith("mus_tmp")]:
        D.meshes.remove(me)
# 아래는 굽지 않는 것: 통유리, 창틀, 난간 유리, 전시물, 간판
for o in [o for o in D.objects if o.name == "glass_bld_court_wing"]:
    D.objects.remove(o)
gm = D.meshes.new("glass_bld_court_wing")
gm.from_pydata([(WX, WY1 - 0.3, 0.35), (WX, WY0 + 0.3, 0.35), (WX, WY0 + 0.3, 10.9), (WX, WY1 - 0.3, 10.9)], [], [(0, 1, 2, 3)])
gm.uv_layers.new(name="UVMap")
gm.materials.append(D.materials["ref_glass"])
put(gm, Matrix(), "glass_bld_court_wing", D.collections["windows"], {"glass": True})
ALU, PANE = D.materials["ref_frame"], D.materials["cin_glass"]
frame = [(WX - 0.1, WY0 + 0.3, 0.15, WX + 0.05, WY1 - 0.3, 0.35, ALU)]
frame += [(WX - 0.06, WY0 + 0.3 + k * 2.95 - 0.04, 0.35, WX + 0.04, WY0 + 0.3 + k * 2.95 + 0.04, 10.9, ALU) for k in range(12)]  # 32.4m 를 11칸으로
frame += [(WX - 0.06, WY0 + 0.3, z - 0.04, WX + 0.04, WY1 - 0.3, z + 0.04, ALU) for z in (3.0, DECKS[0], DECKS[1], 10.86)]
frame += [(WX - 0.1, WM + sg * 1.45 - 0.06, 0.35, WX + 0.05, WM + sg * 1.45 + 0.06, 3.0, D.materials["ref_dark_metal"]) for sg in (-1, 0, 1)]  # 문틀
# 법원 광장을 보는 북쪽 옆벽: 전시 현수막 셋
for k in range(3):
    frame.append((15.5 + k * 6.0 - 1.3, WY1, 3.2, 15.5 + k * 6.0 + 1.3, WY1 + 0.04, 10.6, D.materials[f"ref_item_{k * 2}"]))
    frame.append((15.5 + k * 6.0 - 1.4, WY1, 10.6, 15.5 + k * 6.0 + 1.4, WY1 + 0.1, 10.72, ALU))
for dz in DECKS:  # 층 난간: 유리와 손잡이
    for y0, y1 in ((WY0 + 0.3, SY - 0.9), (SY + 0.9, WY1 - 0.3)):
        frame.append((DX0, y0, dz, DX0 + 0.03, y1, dz + 1.0, PANE))
        frame.append((DX0 - 0.02, y0, dz + 1.0, DX0 + 0.05, y1, dz + 1.05, ALU))
    for sg in (-1, 1):
        frame.append((SX + R1 - 0.3, SY + sg * 0.9 - 0.015, dz, DX0, SY + sg * 0.9 + 0.015, dz + 1.0, PANE))
items = [(boxes_mesh("mus_tmp", frame, bevel=0), Matrix())]
rail = boxes_mesh("mus_tmp", [(R1 + 0.02, -0.02, 0.12, R1 + 0.05, 0.84, 1.0, PANE), (R1 + 0.01, -0.02, 1.0, R1 + 0.07, 0.84, 1.05, ALU),
                              (R0 - 0.05, -0.02, 0.12, R0 - 0.02, 0.36, 1.0, PANE)], bevel=0)
for k in range(NSTEP * 2):
    lo, hi = ((FL, DECKS[0]) if k < NSTEP else DECKS)
    h = lo + (hi - lo) * ((k % NSTEP) + 1) / NSTEP
    items.append((rail, Matrix.Translation((SX, SY, h)) @ Matrix.Rotation(2 * math.pi * k / NSTEP, 4, "Z")))
put(join_meshes("court_wing_frame", items), Matrix(), "court_wing_frame", props, NO)
for me in [m for m in D.meshes if m.name.startswith("mus_tmp")]:
    D.meshes.remove(me)
for o in [o for o in D.objects if o.name.startswith("court_wing_art_")]:
    D.objects.remove(o)
for k, (x, y, h) in enumerate(ART):
    kind, sc = (("bust", 1.3), ("vase", 1.2), ("whale", 1.0))[k % 3]
    put(D.meshes["fur_" + kind], Matrix.Translation((x, y, FL + h)) @ Matrix.Rotation(-math.pi / 2, 4, "Z") @ Matrix.Scale(sc, 4), f"court_wing_art_{k}", props, NO)
# 간판: 윗띠에 MODERN MUSEUM 만
tm = text_mesh("sign_bld_court", "MODERN MUSEUM", "GOTHICB.TTF", 1.0, 0.1, D.materials.get("ref_letter_1") or INK)
tw = max(v.co.x for v in tm.vertices) - min(v.co.x for v in tm.vertices)
put(tm, Matrix.Translation((WX, WM, 11.2)) @ Matrix.Rotation(-math.pi / 2, 4, "Z") @ Matrix.Scale(14.0 / tw, 4), "sign_bld_court", props, NO)

# 전광판: 미술관이 빈터를 차지해서 영화관 남쪽 옆벽으로 옮긴다. 해안에 내리면 바로 보인다 (남쪽을 본다)
fr = D.objects["billboard_frame"]
bb = [fr.matrix_world @ Vector(c) for c in fr.bound_box]
if max(v.y for v in bb) > -30:
    piv = Vector(((min(v.x for v in bb) + max(v.x for v in bb)) / 2, (min(v.y for v in bb) + max(v.y for v in bb)) / 2, 0))
    depth = max(v.x for v in bb) - min(v.x for v in bb)
    T = Matrix.Translation((22.0, -36.0 - depth / 2, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Translation(-piv)
    for n in ("billboard_frame", "billboard_screen", "billboard_text"):
        D.objects[n].matrix_world = T @ D.objects[n].matrix_world
# 옆벽(폭 20m) 전체를 전광판으로 덮는다. 높이는 그대로, 글자는 같은 비율로 키운다
bb = [fr.matrix_world @ Vector(c) for c in fr.bound_box]
wide = max(v.x for v in bb) - min(v.x for v in bb)
if wide < 19.5:
    for n, sc in (("billboard_frame", (20.0 / wide, 1, 1)), ("billboard_screen", (20.0 / wide, 1, 1)), ("billboard_text", (1.3, 1, 1.3))):
        o = D.objects[n]
        c = sum((o.matrix_world @ Vector(v) for v in o.bound_box), Vector()) / 8
        c.x = 22.0
        o.matrix_world = Matrix.Translation(c) @ Matrix.Diagonal((*sc, 1)) @ Matrix.Translation(-c) @ o.matrix_world

purge()
print("court done")
