"""
레퍼런스 버전: 레퍼런스 사진이 있는 법원(court.jpg)과 카페(cafe.jpg)의 디테일을 올린다 (2026-12-21 사용자 지시).
plaza-ref.blend 에서 plazaref_court.py 다음에 실행한다. 다시 돌려도 된다 (det_* 를 지우고 다시 만든다).
전부 굽지 않는 소품이라 export.py 만 돌리면 된다.

법원: 돌 줄눈과 모서리 귀돌, 처마 밑 이빨 장식, 박공 테두리와 메달, 이오니아식 기둥머리, 창과 문 위 처마,
      지붕 난간, 돔 갈빗대·북통 기둥·꼭대기 등, 문 옆 벽등.
카페: 남쪽 옆벽으로 돌아가는 간판 띠와 글자, 유리 사이 돌기둥, 유리의 로고, 창가 펜던트 등. 위층은 돌 건물로 (돌기둥, 창 밑 판, 처마).
영화관(2026-12-22 레퍼런스): 가운데 머리벽, 반원 벽감, 벽기둥과 벽등, 돌림띠, 마키 격자, 매표소 디테일.
"""

import os

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
exec(open(os.path.join(ROOT, "scripts", "bake", "lib.py"), encoding="utf-8").read())

D = bpy.data
M = D.materials
props = D.collections["props"]
NO = {"nocollide": True}
for o in [o for o in D.objects if o.name.startswith("det_")]:
    D.objects.remove(o)


def cyl(r0, r1, depth, mat, seg=20, half=False):
    """z축 원기둥(뿔대). 가운데가 원점. half 면 +x 쪽 절반만."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1, depth=depth)
    if half:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True)
    for f in bm.faces:
        f.smooth = abs(f.normal.z) < 0.9
    me = D.meshes.new("det_tmp")
    bm.to_mesh(me)
    bm.free()
    me.uv_layers.new(name="UVMap")
    me.materials.append(mat)
    return me


def prism(w, h, d, mat):
    """삼각 지붕 꼴. 밑변 w(x), 높이 h(z), 두께 d(y). 밑변 가운데 앞이 원점."""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in ((-w / 2, 0, 0), (w / 2, 0, 0), (0, 0, h), (-w / 2, d, 0), (w / 2, d, 0), (0, d, h))]
    for idx in ((0, 1, 2), (4, 3, 5), (0, 2, 5, 3), (2, 1, 4, 5), (1, 0, 3, 4)):
        bm.faces.new([vs[i] for i in idx])
    me = D.meshes.new("det_tmp")
    bm.to_mesh(me)
    bm.free()
    me.uv_layers.new(name="UVMap")
    me.materials.append(mat)
    return me


RX = Matrix.Rotation(math.pi / 2, 4, "X")  # z축 원기둥을 y축으로 눕힌다
T = Matrix.Translation

# ================= 법원 (plazaref_court.py 의 치수와 같다) =================
TRIM, SLATE, GLASS, INK = M["court_trim"], M["court_slate"], M["court_glass"], M["court_ink"]
JOINT = simple_mat("det_joint", (0.64, 0.64, 0.61), rough=0.85)
RIB = simple_mat("det_rib", (0.2, 0.24, 0.27), rough=0.4, metal=0.4)
LAMP = M["ref_downlight"]
G = 0.2
X0, X1, YF, H = -18.0, 18.0, 28.0, 24.0
PW, PD = 8.2, 3.6
EZ0, EZ1 = 19.4, 21.6
WF = YF - 0.12  # 정면 벽의 앞면
COLS = [-7.2, -4.4, 4.4, 7.2]  # 가운데 둘은 뺐다 (2026-12-22 사용자 지시)
CY = YF - PD

flat, soft = [], []  # 깎지 않는 얇은 것, 모서리를 깎는 것
# 돌 줄눈(가로)과 모서리 귀돌
k = 1
while G + 0.7 + k * 0.6 < H - 0.4:
    z = G + 0.7 + k * 0.6
    flat.append((X0, WF - 0.006, z - 0.012, X1, WF, z + 0.012, JOINT))
    k += 1
for sx in (-1, 1):
    for k in range(int((H - 1.1 - G) / 0.6)):
        z0, w = G + 0.7 + k * 0.6, (0.95 if k % 2 else 0.6)
        xa, xb = sorted((sx * 18.0, sx * (18.0 - w)))
        soft.append((xa, WF - 0.04, z0 + 0.02, xb, WF, z0 + 0.58, TRIM))
# 이빨 장식: 현관 엔타블러처 앞과 옆, 본체 처마 밑
x = -8.55
while x < 8.5:
    flat.append((x, YF - PD - 0.43, EZ1 - 0.17, x + 0.16, YF - PD - 0.35, EZ1 - 0.03, TRIM))
    x += 0.3
for sx in (-1, 1):
    y = YF - PD - 0.2
    while y < YF - 0.3:
        xa, xb = sorted((sx * (PW + 0.5), sx * (PW + 0.58)))
        flat.append((xa, y, EZ1 - 0.17, xb, y + 0.16, EZ1 - 0.03, TRIM))
        y += 0.3
    x = PW + 0.9
    while x < 17.9:
        xa, xb = sorted((sx * x, sx * (x + 0.16)))
        flat.append((xa, WF - 0.08, H - 0.5, xb, WF, H - 0.37, TRIM))
        x += 0.3
# 창 위 처마. (x, 창 윗변)
HOODS = [(sx * x, z) for sx in (-1, 1) for x in (10.6, 13.4, 16.2) for z in (5.4, 12.8, 20.6)]
HOODS += [(sx * x, z) for sx in (-1, 1) for x in (2.6, 5.6) for z in (12.4, 18.4)] + [(0, 12.4), (0, 18.4)] + [(sx * 5.6, 5.4) for sx in (-1, 1)]
for x, z in HOODS:
    soft.append((x - 1.1, WF - 0.26, z + 0.14, x + 1.1, WF, z + 0.28, TRIM))
# 지붕 난간 (박공 양옆)
for sx in (-1, 1):
    xa, xb = sorted((sx * 9.3, sx * 18.0))
    soft.append((xa, YF - 0.22, H + 0.1, xb, YF + 0.1, H + 0.22, TRIM))
    soft.append((xa, YF - 0.25, H + 0.78, xb, YF + 0.13, H + 0.9, TRIM))
    x = 9.4
    while x < 18.0:
        wide = 0.4 if int(round((x - 9.4) / 0.43)) % 5 == 0 else 0.13
        xa, xb = sorted((sx * x, sx * (x + wide)))
        soft.append((xa, YF - 0.15, H + 0.22, xb, YF - 0.15 + min(wide, 0.2), H + 0.78, TRIM))
        x += 0.43
# 문 옆 벽등
for sx in (-1, 1):
    x = sx * 1.8
    flat.append((x - 0.04, WF - 0.26, 2.52, x + 0.04, WF, 2.58, INK))
    flat.append((x - 0.11, WF - 0.37, 2.58, x + 0.11, WF - 0.15, 2.95, LAMP))
    flat.append((x - 0.14, WF - 0.4, 2.95, x + 0.14, WF - 0.12, 3.0, INK))
items = [(boxes_mesh("det_tmp", flat, bevel=0), Matrix()), (boxes_mesh("det_tmp", soft, bevel=0.012), Matrix())]

# 박공: 비탈 테두리와 가운데 메달, 문과 현관 아래 창의 삼각 처마
A, PZ, APEX, YA = PW + 0.75, EZ1 + 0.18, EZ1 + 5.0, YF - PD - 0.6
L, t = math.hypot(A, APEX - PZ), math.atan2(APEX - PZ, A)
rake = boxes_mesh("det_tmp", [(0, YA - 0.16, 0, L + 0.12, YF + 0.3, 0.2, TRIM)])
items.append((rake, T((-A, 0, PZ)) @ Matrix.Rotation(-t, 4, "Y")))
rake_r = boxes_mesh("det_tmp", [(-L - 0.12, YA - 0.16, 0, 0, YF + 0.3, 0.2, TRIM)])
items.append((rake_r, T((A, 0, PZ)) @ Matrix.Rotation(t, 4, "Y")))
items.append((cyl(1.3, 1.3, 0.08, TRIM, 32), T((0, YA - 0.03, PZ + 1.9)) @ RX))
items.append((cyl(1.05, 1.05, 0.1, SLATE, 32), T((0, YA - 0.05, PZ + 1.9)) @ RX))
items.append((prism(3.1, 0.5, 0.3, TRIM), T((0, WF - 0.32, 3.78))))
for sx in (-1, 1):
    items.append((prism(2.3, 0.4, 0.26, TRIM), T((sx * 5.6, WF - 0.26, 5.68))))
# 이오니아식 기둥머리: 양옆의 두루마리
vol = cyl(0.31, 0.31, 1.5, TRIM, 16)
for x in COLS:
    for sx in (-1, 1):
        items.append((vol, T((x + sx * 0.72, CY, EZ0 - 0.5)) @ RX))

# 돔: 갈빗대, 북통 기둥과 돌림띠, 꼭대기 등
DX, DY, DR = 0.0, 34.0, 3.4
ZB = H + 2.85
TOP = ZB + DR * 0.85
rib = boxes_mesh("det_tmp", [(-0.03, -0.05, 0, 0.06, 0.05, 1, RIB)], bevel=0)
pil = cyl(0.17, 0.15, 2.3, TRIM, 12)
lw = boxes_mesh("det_tmp", [(-0.13, -0.03, TOP + 0.08, 0.13, 0.03, TOP + 0.78, GLASS)], bevel=0)
dome = T((DX, DY, 0))
for k in range(16):
    a = Matrix.Rotation(2 * math.pi * k / 16, 4, "Z")
    for j in range(9):
        f0, f1 = math.radians(j * 9.5), math.radians((j + 1) * 9.5)
        r0, z0, r1, z1 = DR * math.cos(f0), ZB + DR * 0.85 * math.sin(f0), DR * math.cos(f1), ZB + DR * 0.85 * math.sin(f1)
        tilt = math.atan2(r0 - r1, z1 - z0)
        items.append((rib, dome @ a @ T((r0, 0, z0)) @ Matrix.Rotation(-tilt, 4, "Y") @ Matrix.Diagonal((1, 1, math.hypot(r0 - r1, z1 - z0), 1))))
for k in range(12):
    a = Matrix.Rotation(2 * math.pi * (k + 0.5) / 12, 4, "Z")
    items.append((pil, dome @ a @ T((DR + 0.03, 0, H + 1.4))))
for k in range(8):
    items.append((lw, dome @ Matrix.Rotation(2 * math.pi * k / 8, 4, "Z") @ T((0, -0.55, 0))))
bm = bmesh.new()
ring(bm, 0, DR + 0.32, H, H + 0.25, 0)
ring(bm, 0, DR + 0.45, H + 2.76, H + 2.88, 0)
n0 = len(bm.verts)
bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.72, matrix=T((0, 0, TOP + 1.0)) @ Matrix.Diagonal((1, 1, 0.7, 1)))
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts[n0:] if v.co.z < TOP + 0.99], context="VERTS")
for f in bm.faces:
    if f.calc_center_median().z > TOP + 1.0:
        f.material_index, f.smooth = 1, True
rings = D.meshes.new("det_tmp")
bm.to_mesh(rings)
bm.free()
rings.uv_layers.new(name="UVMap")
rings.materials.append(TRIM)
rings.materials.append(SLATE)
items.append((rings, dome))
put(join_meshes("det_court", items), Matrix(), "det_court", props, NO)

# ================= 카페 (정면은 +x, 남쪽 옆벽은 y=-32) =================
GREEN, WHITE = M["sb_green"], M["sb_white"]
CSTONE = simple_mat("det_cafe_stone", (0.76, 0.72, 0.64), rough=0.8)
WARM = M["ref_neon_warm"]
items = []
soft = []  # 남쪽 옆벽의 간판 띠와 가게 이름은 뺐다 (2026-12-22 사용자 지시)
for y in (-27.6, -18.4):  # 유리 사이 돌기둥: 띠 줄눈이 있는 일곱 단
    for k in range(7):
        z0 = 0.17 + k * 3.28 / 7
        soft.append((-12.07, y - 0.36, z0 + 0.015, -11.89, y + 0.36, z0 + 3.28 / 7 - 0.015, CSTONE))
items.append((boxes_mesh("det_tmp", soft, bevel=0.015), Matrix()))
# 창가 펜던트 등
shade = cyl(0.24, 0.07, 0.26, GREEN, 16)
bits = []
for y in (-29.2, -26.4, -24.6, -21.4, -19.6, -16.8):
    bits.append((-13.31, y - 0.01, 2.78, -13.29, y + 0.01, 3.5, INK))
    bits.append((-13.36, y - 0.06, 2.5, -13.24, y + 0.06, 2.6, WARM))
    items.append((shade, T((-13.3, y, 2.68))))
items.append((boxes_mesh("det_tmp", bits, bevel=0), Matrix()))
put(join_meshes("det_cafe", items), Matrix(), "det_cafe", props, NO)
# 유리에 붙인 작은 로고 (간판 원판 메시를 줄여 쓴다)
put(D.objects["sb_logo"].data, T((-11.94, -20.4, 1.75)) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Scale(0.3, 4), "det_sb_decal", props, NO)

# ---- 카페 2차 (cafe.jpg): 위층을 돌 건물로. 베이지 돌벽과 줄눈, 창 사이 돌기둥, 창 밑 녹색 판과 둥근 장식, 돌 처마, 유리 위 살창 ----
CWALL = simple_mat("det_cafe_wall", (0.74, 0.69, 0.6), rough=0.85)
CJOINT = simple_mat("det_cafe_joint", (0.6, 0.55, 0.47), rough=0.9)
D.objects["bld_cafe"].data.materials[0] = CWALL
soft, flat, items = [], [], []
z = 0.8
while z < 7.7:  # 남쪽 옆벽 가로 줄눈
    flat.append((-30.0, -32.008, z - 0.015, -12.0, -32.0, z + 0.015, CJOINT))
    z += 0.5
for k in range(6):  # 위층 창 사이 돌기둥 (창 다섯 칸의 경계)
    y = -30.5 + 3.0 * k
    for j in range(6):
        z0 = 4.75 + j * 0.5
        soft.append((-12.0, y - 0.3, z0 + 0.012, -11.8, y + 0.3, z0 + 0.488, CSTONE))
for k in range(5):  # 창 밑 녹색 판과 둥근 장식 둘
    y = -30.5 + 3.0 * k
    soft.append((-11.96, y + 0.3, 4.85, -11.88, y + 2.7, 5.4, GREEN))
    flat += [(-11.99, y + 1.46, 5.4, -11.93, y + 1.54, 7.55, GREEN), (-11.99, y + 0.3, 6.85, -11.93, y + 2.7, 6.92, GREEN)]  # 창살
# 돌 처마와 받침 (정면과 남쪽 옆벽)
soft.append((-12.25, -32.25, 7.78, -11.75, -13.9, 8.12, CSTONE))
soft.append((-30.0, -32.25, 7.78, -12.25, -31.95, 8.12, CSTONE))
y = -31.9
while y < -14.0:
    soft.append((-12.16, y, 7.58, -11.9, y + 0.16, 7.78, CSTONE))
    y += 0.6
x = -29.8
while x < -12.3:
    soft.append((x, -32.16, 7.58, x + 0.16, -31.95, 7.78, CSTONE))
    x += 0.6
for y0, y1 in ((-30.4, -27.96), (-27.24, -24.0), (-22.0, -18.76), (-18.04, -15.6)):  # 유리 윗부분 살창
    for j in range(6):
        flat.append((-11.995, y0, 3.02 + j * 0.07, -11.93, y1, 3.06 + j * 0.07, GREEN))
items += [(boxes_mesh("det_tmp", soft, bevel=0.012), Matrix()), (boxes_mesh("det_tmp", flat, bevel=0), Matrix())]
put(join_meshes("det_cafe2", items), Matrix(), "det_cafe2", props, NO)

# ================= 영화관 (정면은 -x, 벽 앞면 x=11.8, 가운데 y=-25) =================
# 레퍼런스: 분홍 아르데코 극장. 가운데 높은 머리벽, 반원 벽감, 세로 홈 벽기둥과 층층 벽등, 돌림띠. 매표소는 그대로 두고 살린다
CW, CCREAM, CRED, CBULB, CBRASS, CDARK = M["cin_wall"], M["cin_cream"], M["cin_sign_red"], M["cin_bulb"], M["cin_brass"], M["cin_dark"]
CTRIM = simple_mat("det_cin_trim", (0.96, 0.78, 0.78), rough=0.5)
CARCH = simple_mat("det_cin_arch", (0.7, 0.82, 0.8), rough=0.5)
CLAMP = simple_mat("det_cin_lamp", (1.0, 0.78, 0.5), rough=0.4, emit=2.5)
CY0, FX = -25.0, 11.8
soft, flat, items = [], [], []
# 머리벽: 가운데가 높고 양 어깨가 한 단 낮다
soft += [(FX - 0.25, CY0 - 6.6, 8.15, 12.7, CY0 + 6.6, 10.5, CW), (FX - 0.35, CY0 - 6.8, 10.5, 12.8, CY0 + 6.8, 10.75, CTRIM),
         (FX - 0.4, CY0 - 6.9, 10.75, 12.85, CY0 + 6.9, 10.85, CTRIM)]
for sg in (-1, 1):
    ya, yb = sorted((CY0 + sg * 6.6, CY0 + sg * 9.7))
    soft += [(FX - 0.15, ya, 8.15, 12.6, yb, 9.2, CW), (FX - 0.25, ya - 0.1, 9.2, 12.7, yb + 0.1, 9.4, CTRIM)]
soft.append((FX - 0.1, -36.0, 7.3, FX, -14.0, 7.5, CTRIM))  # 돌림띠
soft.append((FX - 0.06, -36.0, 7.1, FX, -14.0, 7.18, CTRIM))
for sg in (-1, 1):  # 세로 홈 벽기둥과 층층 벽등
    yc = CY0 + sg * 8.6  # 포스터를 문 쪽으로 당기고 벽기둥은 그 바깥에 세운다
    soft.append((FX - 0.14, yc - 0.8, 3.3, FX, yc + 0.8, 8.15, CW))
    soft.append((FX - 0.2, yc - 0.9, 3.1, FX, yc + 0.9, 3.3, CTRIM))
    for j in range(5):
        flat.append((FX - 0.19, yc - 0.6 + j * 0.3 - 0.05, 3.5, FX - 0.14, yc - 0.6 + j * 0.3 + 0.05, 6.9, CTRIM))
    for j in range(5):
        soft.append((FX - 0.42, yc - 0.16, 4.5 + j * 0.42, FX - 0.19, yc + 0.16, 4.84 + j * 0.42, CLAMP))
    soft += [(FX - 0.46, yc - 0.2, 4.36, FX - 0.19, yc + 0.2, 4.5, CRED), (FX - 0.46, yc - 0.2, 6.6, FX - 0.19, yc + 0.2, 6.78, CRED),
             (FX - 0.38, yc - 0.1, 6.78, FX - 0.19, yc + 0.1, 6.95, CRED)]
# 마키 위 반원 벽감: 연한 민트 판과 분홍 테
RYN = Matrix.Rotation(-math.pi / 2, 4, "Y")  # z축 원기둥을 x축으로. 남긴 반쪽이 위로 온다
items.append((cyl(3.25, 3.25, 0.1, CTRIM, 48, half=True), T((FX - 0.05, CY0, 5.2)) @ RYN))
items.append((cyl(2.95, 2.95, 0.12, CARCH, 48, half=True), T((FX - 0.06, CY0, 5.2)) @ RYN))
# 마키 글자판의 격자 (앞면)
for j in range(11):
    flat.append((8.938, CY0 - 4.0 + j * 0.8 - 0.01, 3.76, 8.95, CY0 - 4.0 + j * 0.8 + 0.01, 4.94, CDARK))
for z in (4.15, 4.55):
    flat.append((8.938, CY0 - 4.0, z - 0.008, 8.95, CY0 + 4.0, z + 0.008, CDARK))
# 매표소 (x 10.1~11.5, y -26.04~-23.96): 지붕 테와 전구 줄, 놋쇠 선반, 말하는 구멍, 표 내는 틈, 요금판
soft += [(10.02, -26.14, 2.38, 11.5, -23.86, 2.46, CCREAM), (10.06, -26.1, 2.46, 11.5, -23.9, 2.52, CRED)]
y = -26.05
while y < -23.9:
    flat.append((10.0, y, 2.3, 10.04, y + 0.06, 2.36, CBULB))
    y += 0.19
soft.append((9.98, -25.7, 1.2, 10.16, -24.3, 1.25, CBRASS))
flat += [(10.245, -25.22, 1.28, 10.27, -24.78, 1.35, CDARK), (10.19, -25.5, 0.62, 10.22, -24.5, 0.98, CCREAM)]
items.append((cyl(0.1, 0.1, 0.03, CBRASS, 20), T((10.25, CY0, 1.82)) @ RYN))
items.append((cyl(0.06, 0.06, 0.04, CDARK, 16), T((10.25, CY0, 1.82)) @ RYN))
tm = text_mesh("det_tmp", "ADMIT ONE", "impact.ttf", 0.2, 0.02, CRED)
items.append((tm, T((10.19, CY0, 0.7)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")))
items += [(boxes_mesh("det_tmp", soft, bevel=0.012), Matrix()), (boxes_mesh("det_tmp", flat, bevel=0), Matrix())]
put(join_meshes("det_cinema", items), Matrix(), "det_cinema", props, NO)

# 카페 남쪽 옆벽의 녹색 띠(옛 전면 장식의 일부)를 떼어낸다. 가게 이름 영역을 다 없앤다 (2026-12-22 사용자 지시)
_f = D.objects["front_bld_cafe"]
bm = bmesh.new()
bm.from_mesh(_f.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if (c := _f.matrix_world @ f.calc_center_median()).y < -31.95 and c.x < -12.3 and 3.9 < c.z < 4.9], context="FACES")
bm.to_mesh(_f.data)
bm.free()

# 영화관 문 유리 하나가 삼각형으로 찌그러져 있었다 (꼭짓점 둘이 y=-22.43 으로 밀려 있음). 제자리로 돌린다
_c = D.objects["cinema_front"]
for v in _c.data.vertices:
    w = _c.matrix_world @ v.co
    if abs(w.y + 22.43) < 0.005 and abs(w.z - 1.1) < 0.005 and 11.7 < w.x < 11.74:
        v.co = _c.matrix_world.inverted() @ Vector((w.x, -21.61, w.z))
_c.data.update()

# 포스터 진열장 두 쌍을 문 옆으로 3.3m 당긴다 (2026-12-22 사용자 지시). 옮긴 뒤에는 범위를 벗어나 다시 돌려도 그대로다
_cm = {i for i, m in enumerate(_c.data.materials) if m.name in ("cin_poster", "cin_case_light", "cin_case_ink", "cin_brass")}
for vi in {v for p in _c.data.polygons if p.material_index in _cm for v in p.vertices}:
    w = _c.matrix_world @ _c.data.vertices[vi].co
    dy = 3.3 if -35.6 < w.y < -32.5 else -3.3 if -17.5 < w.y < -14.4 else 0
    if dy:
        _c.data.vertices[vi].co = _c.matrix_world.inverted() @ Vector((w.x, w.y + dy, w.z))
_c.data.update()

# ================= 기차 (앞이 -x, 보일러 축 y=-46 z=2.4 반지름 1.0, x 26~32) =================
# 덩어리뿐이던 기관차에 부품을 붙인다: 연실 문, 전조등, 굴뚝 테, 종과 기적, 손잡이, 발판, 실린더와 연결봉, 바퀴 살, 운전실 창과 금테, 배장기 살
GOLD, BLACK, RED, STEEL = M["ref_gold"], M["ref_black"], M["ref_red_tex"], M["mat_chrome"]
TGLASS = simple_mat("det_train_glass", (0.05, 0.08, 0.1), rough=0.1)
TLAMP = simple_mat("det_train_lamp", (1.0, 0.85, 0.55), rough=0.3, emit=3.0)
AX, AY = Matrix.Rotation(math.pi / 2, 4, "Y"), Matrix.Rotation(math.pi / 2, 4, "X")  # z축 원기둥을 x축, y축으로
TY, TZ = -46.0, 2.4
soft, flat, items = [], [], []
items += [(cyl(0.9, 0.9, 0.1, BLACK, 32), T((25.97, TY, TZ)) @ AX), (cyl(0.96, 0.96, 0.06, GOLD, 32), T((26.0, TY, TZ)) @ AX),
          (cyl(0.13, 0.13, 0.1, GOLD, 16), T((25.9, TY, TZ)) @ AX)]  # 연실 문과 테, 손잡이
flat += [(25.9, TY - 0.6, TZ - 0.03, 25.93, TY + 0.6, TZ + 0.03, GOLD), (25.9, TY - 0.03, TZ - 0.6, 25.93, TY + 0.03, TZ + 0.6, GOLD)]
soft += [(25.75, TY - 0.3, 3.42, 26.35, TY + 0.3, 4.02, BLACK), (25.72, TY - 0.34, 4.02, 26.38, TY + 0.34, 4.08, GOLD)]  # 전조등
items.append((cyl(0.24, 0.24, 0.06, TLAMP, 20), T((25.73, TY, 3.72)) @ AX))
items += [(cyl(0.6, 0.8, 0.3, GOLD, 24), T((27.0, TY, 5.2))), (cyl(0.66, 0.66, 0.1, BLACK, 24), T((27.0, TY, 3.42)))]  # 굴뚝 테
items += [(cyl(0.2, 0.12, 0.3, GOLD, 16), T((30.3, TY, 3.75))), (cyl(0.05, 0.05, 0.6, GOLD, 8), T((31.5, TY, 3.6))), (cyl(0.09, 0.09, 0.16, GOLD, 10), T((31.5, TY, 3.95)))]
soft += [(30.26, TY - 0.3, 3.38, 30.34, TY - 0.24, 3.95, BLACK), (30.26, TY + 0.24, 3.38, 30.34, TY + 0.3, 3.95, BLACK), (30.26, TY - 0.3, 3.92, 30.34, TY + 0.3, 3.98, BLACK)]  # 종 걸이
for sg in (-1, 1):
    y = TY + sg * 1.0
    flat.append((26.4, y + sg * 0.06 - 0.02, 2.95, 31.9, y + sg * 0.06 + 0.02, 2.99, GOLD))  # 손잡이
    flat += [(x - 0.02, y - 0.02, 2.6, x + 0.02, y + sg * 0.08, 2.99, GOLD) for x in (26.5, 28.3, 30.1, 31.8)]
    ya, yb = sorted((y, y + sg * 0.28))
    soft.append((26.0, ya, 1.3, 32.0, yb, 1.38, BLACK))  # 발판
    yo = TY + sg * 1.3  # 바퀴 바깥쪽
    items += [(cyl(0.36, 0.36, 1.1, BLACK, 20), T((26.95, yo - sg * 0.05, 0.95)) @ AX), (cyl(0.39, 0.39, 0.06, GOLD, 20), T((26.4, yo - sg * 0.05, 0.95)) @ AX),
              (cyl(0.39, 0.39, 0.06, GOLD, 20), T((27.5, yo - sg * 0.05, 0.95)) @ AX)]  # 실린더
    soft += [(27.5, yo - 0.04, 0.9, 29.4, yo + 0.04, 1.0, STEEL), (29.3, yo + sg * 0.06 - 0.04, 0.8, 31.7, yo + sg * 0.06 + 0.04, 0.92, STEEL)]  # 주연결봉, 연결봉
    for wx, wr in ((27.4, 0.55), (29.4, 0.85), (31.6, 0.85), (33.6, 0.55)):  # 바퀴 살과 굴대
        items.append((cyl(0.16, 0.16, 0.14, GOLD, 14), T((wx, yo - sg * 0.02, wr)) @ AY))
        for k in range(4):
            items.append((boxes_mesh("det_tmp", [(-wr * 0.88, -0.012, -0.035, wr * 0.88, 0.012, 0.035, GOLD)], bevel=0),
                          T((wx, yo - sg * 0.04, wr)) @ Matrix.Rotation(k * math.pi / 4, 4, "Y")))
    yc = TY + sg * 1.2  # 운전실 옆면
    ya, yb = sorted((yc, yc + sg * 0.02))
    flat += [(32.45, ya, 2.65, 33.2, yb, 3.65, TGLASS), (33.4, ya, 2.65, 34.15, yb, 3.65, TGLASS)]
    ya, yb = sorted((yc, yc + sg * 0.035))
    flat += [(32.35, ya, 3.65, 34.25, yb, 3.75, GOLD), (32.35, ya, 2.55, 34.25, yb, 2.65, GOLD), (32.1, ya, 1.95, 34.5, yb, 2.05, GOLD)]
    flat += [(x - 0.05, ya, 2.65, x + 0.05, yb, 3.65, GOLD) for x in (32.4, 33.3, 34.2)]
    flat.append((31.97, TY + sg * 0.75 - 0.3, 3.5, 32.0, TY + sg * 0.75 + 0.3, 4.0, TGLASS))  # 앞창 (보일러 위)
    tm = text_mesh("det_tmp", "7", "timesbd.ttf", 0.5, 0.02, GOLD)
    items.append((tm, T((33.3, yc + sg * 0.02, 2.1)) @ (Matrix.Rotation(math.pi, 4, "Z") if sg > 0 else Matrix())))  # 글자 앞면은 -y
flat += [(24.97, TY - 0.9 + k * 0.3 - 0.04, 0.2, 25.0, TY - 0.9 + k * 0.3 + 0.04, 0.95, GOLD) for k in range(7)]  # 배장기 살
soft += [(25.6, TY - 1.15, 1.0, 25.85, TY + 1.15, 1.3, RED), (34.6, TY - 0.2, 0.95, 34.95, TY + 0.2, 1.2, BLACK)]  # 완충 보, 뒤 연결기
items += [(boxes_mesh("det_tmp", soft, bevel=0.012), Matrix()), (boxes_mesh("det_tmp", flat, bevel=0), Matrix())]
put(join_meshes("det_train", items), Matrix(), "det_train", props, NO)

for me in [m for m in D.meshes if m.name.startswith("det_tmp")]:
    D.meshes.remove(me)
print("detail done")
