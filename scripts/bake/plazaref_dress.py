"""
레퍼런스 버전 새로 만드는 것 (2026-12-21 사용자 지시 8, 9, 10). plaza-ref.blend 에서 plazaref_clean.py 다음에 실행한다.
다시 돌려도 된다 (fountain*, sb_*, cs_* 를 지우고 다시 만든다).

  8  분수대: 3단 수반, 빛나는 금
  9  카페 STARBUGS: 짙은 녹색 1층과 간판 띠, 흰 글자, 둥근 로고 간판 (사용자가 준 로고 그림)
  10 노인정: 공사 중. 유리 자리를 합판으로 막고, 인도에 비계와 OPENING SOON 현수막
"""

import os

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
exec(open(os.path.join(ROOT, "scripts", "bake", "lib.py"), encoding="utf-8").read())

D = bpy.data
props, plaza = D.collections["props"], D.collections["plaza"]
NO = {"nocollide": True}
for o in [o for o in D.objects if o.name.startswith(("fountain", "sb_", "cs_"))]:
    D.objects.remove(o)


def finish(bm, name, mats):
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.uv_layers.new(name="UVMap")
    for m in mats:
        me.materials.append(m)
    return me


# ---------------- 8. 분수대 ----------------
FX, FY, FZ = 0.0, 17.0, 0.2
GOLD = simple_mat("fountain_gold", (1.0, 0.71, 0.24), rough=0.16, metal=1.0)
LOBES = 20


def lathe(bm, prof, seg=80):
    """(반지름, 높이, 물결 깊이) 단면을 돌린다. 물결은 수반 가장자리를 꽃잎처럼 만든다."""
    rings = []
    for r, z, amp in prof:
        rings.append([
            bm.verts.new((
                math.cos(t) * r * (1 + amp * abs(math.cos(LOBES * t / 2))),
                math.sin(t) * r * (1 + amp * abs(math.cos(LOBES * t / 2))),
                z,
            ))
            for t in (2 * math.pi * k / seg for k in range(seg))
        ])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])).smooth = True


S = 0.07
bm = bmesh.new()
lathe(bm, [(2.85, 0, 0), (2.85, 0.5, 0), (2.9, 0.58, 0), (3.12, 0.6, 0), (3.24, 0.52, 0), (3.2, 0.42, 0), (3.1, 0.36, 0), (3.1, 0, 0)])
lathe(bm, [
    (1.0, 0, 0), (1.0, 0.12, 0), (0.85, 0.2, 0), (0.55, 0.3, 0), (0.42, 0.45, 0), (0.38, 0.8, 0), (0.45, 0.95, 0), (0.6, 1.0, 0),
    (1.2, 1.1, S / 2), (1.8, 1.3, S), (2.05, 1.5, S), (2.1, 1.6, S), (2.0, 1.6, S), (1.9, 1.5, 0), (1.0, 1.38, 0), (0.45, 1.36, 0),
    (0.36, 1.45, 0), (0.3, 1.9, 0), (0.36, 2.3, 0), (0.5, 2.4, 0),
    (0.8, 2.48, S / 2), (1.2, 2.62, S), (1.32, 2.78, S), (1.36, 2.86, S), (1.28, 2.86, S), (1.2, 2.78, 0), (0.6, 2.68, 0), (0.3, 2.68, 0),
    (0.24, 2.75, 0), (0.2, 3.1, 0), (0.26, 3.4, 0), (0.36, 3.48, 0),
    (0.55, 3.54, S / 2), (0.74, 3.64, S), (0.8, 3.76, S), (0.74, 3.76, S), (0.68, 3.7, 0), (0.3, 3.64, 0), (0.16, 3.64, 0),
    (0.14, 3.75, 0), (0.24, 3.9, 0), (0.28, 4.05, 0), (0.2, 4.2, 0), (0.1, 4.32, 0), (0.14, 4.4, 0), (0.1, 4.5, 0), (0.005, 4.62, 0),
])
# 금은 구운 빛을 받지 않으니 props 에 둔다 (라이트맵은 ground·plaza·buildings·interiors 만 굽는다)
put(finish(bm, "fountain", [GOLD]), Matrix.Translation((FX, FY, FZ)), "fountain", props)
SEA = D.materials["mat_sea.001"]
for nm, r, z in (("fountain_sea", 2.86, 0.46), ("fountain_low_sea", 1.92, 1.53), ("fountain_mid_sea", 1.22, 2.8), ("fountain_top_sea", 0.7, 3.72)):
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=r)
    put(finish(bm, nm, [SEA]), Matrix.Translation((FX, FY, FZ + z)), nm, plaza, NO)

# ---------------- 9. STARBUGS ----------------
GREEN = simple_mat("sb_green", (0.0, 0.135, 0.085), rough=0.45)
WHITE = simple_mat("sb_white", (1.0, 1.0, 0.97), rough=0.5, emit=1.0)
front = D.objects["front_bld_cafe"]
for i, m in enumerate(front.data.materials):
    if m.name in ("ref_brick", "ref_cream_tex", "ref_shop_base", "ref_pink_tex"):
        front.data.materials[i] = GREEN
    elif m.name == "ref_neon_pink":
        front.data.materials[i] = WHITE
for n in ("bld_cafe_awning", "bld_cafe_band"):
    D.objects[n].data.materials[0] = GREEN
D.objects["bld_cafe"].data.materials[0] = D.materials["ref_white_tex"]
old = D.objects.get("sign_bld_cafe")
if old:
    D.objects.remove(old)
# 차양 앞 끝에 세운 간판 띠와 글자 (정면은 +x)
put(boxes_mesh("sb_fascia", [(-9.98, -29.5, 3.65, -9.86, -16.5, 4.65, GREEN)]), Matrix(), "sb_fascia", props, NO)
tm = text_mesh("sb_sign", "STARBUGS COFFEE", "arialbd.ttf", 0.78, 0.05, WHITE)
tw = max(v.co.x for v in tm.vertices) - min(v.co.x for v in tm.vertices)
put(tm, Matrix.Translation((-9.86, -23.0, 3.87)) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Scale(min(1, 11.6 / tw), 4), "sb_sign", props, NO)

# 둥근 로고 간판: 남쪽 모서리에서 대로 쪽으로 내민다. 대로를 걸어오면 정면으로 보인다 (원판의 축은 y)
bm = bmesh.new()
R, TH, E = 1.15, 0.1, 0.012
ring(bm, 0, R, -TH, TH, 0, seg=64)
bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 4, "X"))


def poly(pts, mi, lift=1):
    """원판 양면에 같은 도형을 붙인다. pts 는 (가로, 세로)."""
    for sy in (-1, 1):
        vs = [bm.verts.new((u * -sy, sy * (TH + E * lift), v)) for u, v in pts]
        bm.faces.new(vs if sy < 0 else vs[::-1]).material_index = mi


def oval(cx, cy, rx, ry, n=32):
    return [(cx + math.cos(2 * math.pi * k / n) * rx, cy + math.sin(2 * math.pi * k / n) * ry) for k in range(n)]


def bar(x0, y0, x1, y1, w):
    dx, dy = x1 - x0, y1 - y0
    k = w / 2 / math.hypot(dx, dy)
    nx, ny = -dy * k, dx * k
    return [(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)]


# 원판 양면에 사용자가 준 로고 그림을 붙인다 (assets-src/signs/cafe-logo.png, 2026-12-21 사용자 결정. 닮은꼴 안은 버렸다)
img = D.images.load(os.path.join(ROOT, "assets-src", "signs", "cafe-logo.png"), check_existing=True)
IW, IH = img.size
px = np.array(img.pixels[:]).reshape(IH, IW, 4)
ys, xs = np.nonzero(px[:, :, 0] < 0.6)  # 흰 바탕이 아닌 곳 = 녹색 원
CU, CV = (xs.min() + xs.max()) / 2 / IW, (ys.min() + ys.max()) / 2 / IH
RU, RV = (xs.max() - xs.min()) / 2 / IW * 0.985, (ys.max() - ys.min()) / 2 / IH * 0.985
LOGO = image_mat("sb_logo_img", img, 0.5, emit=0.6)
uvl = bm.loops.layers.uv.verify()
for sy in (-1, 1):
    pts = [(math.cos(2 * math.pi * k / 64), math.sin(2 * math.pi * k / 64)) for k in range(64)]
    vs = [bm.verts.new((u * R * 0.97 * -sy, sy * (TH + E), v * R * 0.97)) for u, v in pts]
    f = bm.faces.new(vs if sy < 0 else vs[::-1])
    f.material_index = 1
    for lp, (u, v) in zip(f.loops, pts if sy < 0 else pts[::-1]):
        lp[uvl].uv = (CU + u * RU, CV + v * RV)
logo = D.meshes.new("sb_logo")
bm.to_mesh(logo)
bm.free()
logo.materials.append(GREEN)
logo.materials.append(LOGO)
put(logo, Matrix.Translation((-10.6, -31.3, 6.1)), "sb_logo", props, NO)
put(boxes_mesh("sb_arm", [(-12.0, -31.34, 6.6, -11.4, -31.26, 6.68, std("chrome")), (-12.0, -31.34, 5.5, -11.4, -31.26, 5.58, std("chrome"))]), Matrix(), "sb_arm", props, NO)

# ---------------- 10. 노인정: 공사 중 ----------------
for o in [o for o in D.objects if o.name in ("room_bld_senior", "glass_bld_senior") or o.name.startswith("fur_bld_senior")]:
    D.objects.remove(o)
PLY = simple_mat("cs_ply", (0.55, 0.38, 0.2), rough=0.8)
SEAM = simple_mat("cs_seam", (0.2, 0.13, 0.07), rough=0.9)
TUBE = simple_mat("cs_tube", (0.62, 0.64, 0.66), rough=0.35, metal=1.0)
PLANK = simple_mat("cs_plank", (0.66, 0.5, 0.3), rough=0.85)
SHEET = simple_mat("cs_banner", (0.96, 0.95, 0.9), rough=0.7)
INK = simple_mat("cs_ink", (0.75, 0.05, 0.03), rough=0.6)
G = 0.2  # 인도 윗면
parts = [(-12.03, -8.6, G, -11.975, 2.6, 3.6, PLY)]  # 유리 자리를 막는 합판
y = -8.6 + 1.22
while y < 2.6:
    parts.append((-11.98, y - 0.008, G, -11.97, y + 0.008, 3.6, SEAM))
    y += 1.22
put(boxes_mesh("cs_hoarding", parts, bevel=0), Matrix(), "cs_hoarding", props, NO)

# 비계: 차양 바깥 인도에 선다. 차양 밑으로는 지나다닌다
XA, XB = -9.6, -8.8
YS = [-9.6 + 2.2 * k for k in range(7)]
bm = bmesh.new()


def tube(p, q, r=0.028):
    p, q = Vector(p), Vector(q)
    d = q - p
    m = Matrix.Translation((p + q) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r, radius2=r, depth=d.length, matrix=m)


TOP = 5.9
for y in YS:
    for x in (XA, XB):
        tube((x, y, G), (x, y, TOP))
    for z in (2.2, 4.0, 5.7):
        tube((XA, y, z), (XB, y, z))
for z in (2.2, 4.0, 5.7):
    for x in (XA, XB):
        tube((x, YS[0] - 0.15, z), (x, YS[-1] + 0.15, z))
for k, (ya, yb) in enumerate(zip(YS, YS[1:])):  # 가새
    lo, hi = (G + 0.1, 4.0) if k % 2 == 0 else (4.0, G + 0.1)
    tube((XB, ya, lo), (XB, yb, hi), 0.022)
for f in bm.faces:
    f.smooth = True
put(finish(bm, "cs_scaffold", [TUBE]), Matrix(), "cs_scaffold", props, NO)
deck = [(XA + 0.03, YS[0], 4.03, XB - 0.03, YS[-1], 4.08, PLANK), (XB - 0.04, YS[0], 4.08, XB - 0.01, YS[-1], 4.24, PLANK)]
deck.append((XB + 0.03, -7.0, 4.35, XB + 0.045, 1.0, 5.55, SHEET))  # 현수막
deck.append((XB + 0.03, -5.1, 3.1, XB + 0.045, -0.9, 3.95, SHEET))  # 한글 간판 받침. 발판에 가려서 간판을 비계 앞으로 옮긴다
sign = D.objects["sign_bld_senior"]
sign.location.x, sign.location.z = XB + 0.1, 3.27
put(boxes_mesh("cs_deck", deck, bevel=0.004), Matrix(), "cs_deck", props, NO)
tm = text_mesh("cs_text", "OPENING SOON", "impact.ttf", 0.78, 0.02, INK)
tw = max(v.co.x for v in tm.vertices) - min(v.co.x for v in tm.vertices)
put(tm, Matrix.Translation((XB + 0.045, -3.0, 4.62)) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Scale(min(1, 7.2 / tw), 4), "cs_text", props, NO)

purge()
print("dress done")
