"""
도시를 건물 둘레까지만 남기고 그 밖을 언덕으로 막는다. 열린 blend에서 실행한다. 다시 돌려도 된다.
  exec(open(이 파일).read(), {"CFG": {...}})

포트폴리오가 없는 건물을 빼고 나니 빈 포장 바닥이 지평선까지 보였다 (2026-12-20).
  - 평지(CFG["flat"] + 건물 자리) 밖의 소품을 지우고 바닥을 keep 범위로 자른다
  - 평지 경계에 옹벽을 세우고 그 뒤로 암반 언덕을 올린다 (terrain, 높이장 메시 하나)
  - 도로가 평지를 벗어나는 곳은 터널 입구로 막는다 (CFG["portals"])
  - 바다 쪽(sea_y 남쪽)은 열어 두고, 언덕이 곶처럼 바다로 내려간다
terrain과 tunnel은 nocollide다. 걷는 범위는 웹의 bounds가 막는다.
"""

import os

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
_cfg = globals().get("CFG", {})
exec(open(os.path.join(ROOT, "scripts", "bake", "lib.py"), encoding="utf-8").read())

CFG = {
    "flat": [],  # 평지 사각형 (x0, y0, x1, y1). 건물 자리는 자동으로 더한다
    "keep": (-80, -45, 80, 60),  # 바닥 메시를 남길 범위. 터널 속 도로까지
    "sea_y": None,  # 이 남쪽은 바다
    "portals": [],  # (축 "x"|"y", 위치, 폭 시작, 폭 끝, 바깥 방향 ±1)
    "rock": ("cliff_side", (0.55, 0.6, 0.55), 8.0),  # 세트, 색, 타일 길이
    "wall": ("concrete_wall_008", (0.6, 0.6, 0.6), 2.0),
    "wall_h": 1.1,  # 낮은 옹벽. 그 위로 바로 비탈이 선다
    "rise": 26.0,  # 언덕이 올라가는 높이
    "sun": None,  # 해가 있는 쪽 (x, y). 그쪽 언덕은 낮춰서 광장에 그늘이 지지 않게 한다
    "sun_slope": 0.15,
    "extent": (-260, -150, 260, 220),
    "protect": ("hill", "sea", "mountain", "desert", "sky"),  # 이름에 들어 있으면 건드리지 않는다
    "dry": False,  # True면 지울 것만 출력한다
} | _cfg
WALL_H, PORTAL_H, MOUTH_H = CFG["wall_h"], 9.0, 6.5


def bounds(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [min(c[i] for c in cs) for i in range(3)] + [max(c[i] for c in cs) for i in range(3)]


for name in ("terrain", "tunnel"):
    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name])
for name in ("mat_terrain_rock", "mat_terrain_wall"):  # 색을 바꿔 다시 돌릴 수 있게
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name])

flat = list(CFG["flat"])
for o in bpy.data.collections["buildings"].objects:
    b = bounds(o)
    if b[5] - b[2] > 2:  # 지붕 판은 뺀다
        flat.append((b[0] - 0.3, b[1] - 0.3, b[3] + 0.3, b[4] + 0.3))
SEA = CFG["sea_y"]


def in_flat(x, y, pad=0.0):
    return any(r[0] - pad <= x <= r[2] + pad and r[1] - pad <= y <= r[3] + pad for r in flat)


# ---- 1. 평지 밖 소품 지우기, 바닥 자르기 ----
K = CFG["keep"]
gone, cut = [], []
for o in list(bpy.context.scene.objects):
    if o.type != "MESH" or any(p in o.name for p in CFG["protect"]):
        continue
    if any(c.name == "light" for c in o.users_collection):
        continue
    b = bounds(o)
    cx, cy = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2
    big = max(b[3] - b[0], b[4] - b[1]) > 40
    if big:
        if b[0] < K[0] - 0.01 or b[3] > K[2] + 0.01 or b[1] < K[1] - 0.01 or b[4] > K[3] + 0.01:
            cut.append(o)
    elif not in_flat(cx, cy, 1.0):
        gone.append(o)
print("지움:", len(gone), sorted({o.name.rstrip("0123456789._") for o in gone}))
print("자름:", [o.name for o in cut])
if not CFG["dry"]:
    for o in gone:
        bpy.data.objects.remove(o)
    for o in cut:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        inv = o.matrix_world.inverted()
        for co, no in (
            ((K[0], 0, 0), (-1, 0, 0)),
            ((K[2], 0, 0), (1, 0, 0)),
            ((0, K[1], 0), (0, -1, 0)),
            ((0, K[3], 0), (0, 1, 0)),
        ):
            g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(
                bm, geom=g, plane_co=inv @ Vector(co), plane_no=inv.to_3x3() @ Vector(no), clear_outer=True
            )
        # 잘린 모서리에 겹친 점이 남으면 내보낼 때 삼각형이 빠진다
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.002)
        bm.to_mesh(o.data)
        bm.free()
        if not o.data.polygons:
            bpy.data.objects.remove(o)

# ---- 2. 언덕 ----
E = CFG["extent"]


def axis(lo, hi, marks):
    """평지 근처는 3m, 멀리는 10m 간격. 평지 모서리 좌표에는 줄을 맞춘다."""
    a, v = [], lo
    while v < hi:
        a.append(v)
        v += 3.0 if -110 < v < 110 else 10.0
    a.append(hi)
    for m in marks:
        i = min(range(len(a)), key=lambda j: abs(a[j] - m))
        if abs(a[i] - m) < 1e-6:
            continue
        if any(abs(a[i] - n) < 1e-6 for n in marks):
            a.append(m)  # 가까운 줄이 이미 다른 모서리다
        else:
            a[i] = m
        a.sort()
    return a


mx = [r[0] for r in flat] + [r[2] for r in flat]
my = [r[1] for r in flat] + [r[3] for r in flat] + ([SEA] if SEA is not None else [])
for ax, pos, a, b, _ in CFG["portals"]:
    (my if ax == "x" else mx).extend([a, b])
    (mx if ax == "x" else my).append(pos)
xs, ys = axis(E[0], E[2], mx), axis(E[1], E[3], my)
flat_cx = sum((r[0] + r[2]) / 2 for r in flat) / len(flat)
flat_cy = sum((r[1] + r[3]) / 2 for r in flat) / len(flat)


def dist_rect(x, y, r):
    return math.hypot(max(r[0] - x, 0, x - r[2]), max(r[1] - y, 0, y - r[3]))


def portal_dist(x, y):
    best = 1e9
    for ax, pos, a, b, _ in CFG["portals"]:
        r = (pos, a, pos, b) if ax == "x" else (a, pos, b, pos)
        best = min(best, dist_rect(x, y, r))
    return best


def height(x, y):
    d = min(dist_rect(x, y, r) for r in flat)
    n = (
        math.sin(x * 0.07 + 1.3) * math.cos(y * 0.09 + 0.4) * 0.5
        + math.sin(x * 0.19 + y * 0.13) * 0.3
        + math.sin(x * 0.41 - y * 0.37) * 0.2
    )
    t = max(0.0, 1 - portal_dist(x, y) / 14)
    base = WALL_H + (PORTAL_H - WALL_H) * t * t * (3 - 2 * t)
    steep = 3.5 * (1 - math.exp(-d / 2.5))  # 옹벽 바로 뒤는 가파르게
    h = base + steep + CFG["rise"] * (1 - math.exp(-d / 28)) * (1 + 0.25 * n) + 1.5 * n * min(1, d / 8)
    if CFG["sun"]:
        vx, vy = x - flat_cx, y - flat_cy
        ln = math.hypot(vx, vy) or 1
        sl = math.hypot(*CFG["sun"])
        c = (vx * CFG["sun"][0] + vy * CFG["sun"][1]) / (ln * sl)
        w = min(1, max(0, (c - 0.2) / 0.4))
        w = w * w * (3 - 2 * w)
        low = base + steep + CFG["sun_slope"] * d + 0.8 * n * min(1, d / 8)
        h = h * (1 - w) + min(h, low) * w
    if SEA is not None and y < SEA:
        s = min(1, (SEA - y) / 80)
        h = h * (1 - s) ** 2 - 5 * s
    return h


def is_open(cx, cy):
    """언덕을 두지 않는 칸: 평지와 바다."""
    if in_flat(cx, cy):
        return True
    if SEA is not None and cy < SEA:
        lo = min(r[0] for r in flat)
        hi = max(r[2] for r in flat)
        return lo < cx < hi
    return False


bm = bmesh.new()
grid = [[bm.verts.new((x, y, height(x, y))) for y in ys] for x in xs]
for i in range(len(xs) - 1):
    for j in range(len(ys) - 1):
        if not is_open((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
for f in bm.faces:
    f.smooth = True
    f.material_index = 0


def mouth(e):
    """터널 입구 위에 놓인 변인가."""
    (a, b) = (v.co for v in e.verts)
    for ax, pos, lo, hi, _ in CFG["portals"]:
        p, q = (0, 1) if ax == "x" else (1, 0)
        if abs(a[p] - pos) < 1e-4 and abs(b[p] - pos) < 1e-4 and lo - 1e-4 <= min(a[q], b[q]) and max(a[q], b[q]) <= hi + 1e-4:
            return True
    return False


# 경계 변을 아래로 내려 옹벽을 만든다. 바깥 테두리는 뺀다
rim = lambda v: v.co.x in (E[0], E[2]) or v.co.y in (E[1], E[3])  # noqa: E731
for e in [e for e in bm.edges if len(e.link_faces) == 1 and not (rim(e.verts[0]) and rim(e.verts[1]))]:
    a, b = e.verts
    z = MOUTH_H if mouth(e) else -4.0
    f = bm.faces.new((a, b, bm.verts.new((b.co.x, b.co.y, z)), bm.verts.new((a.co.x, a.co.y, z))))
    sea_side = SEA is not None and (a.co.y + b.co.y) / 2 < SEA - 1e-4
    f.material_index = 0 if sea_side else 1
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
if sum(f.normal.z for f in bm.faces if f.smooth) < 0:
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])

me = bpy.data.meshes.new("terrain")
bm.to_mesh(me)
bm.free()
rock_set, rock_rgb, rock_tile = CFG["rock"]
wall_set, wall_rgb, wall_tile = CFG["wall"]
me.materials.append(tex_mat("mat_terrain_rock", rock_set, rock_rgb))
me.materials.append(tex_mat("mat_terrain_wall", wall_set, wall_rgb))
uv = me.uv_layers.new(name="UVMap")
for p in me.polygons:
    tile = rock_tile if p.material_index == 0 else wall_tile
    ax = max(range(3), key=lambda i: abs(p.normal[i]))
    for li in p.loop_indices:
        co = me.vertices[me.loops[li].vertex_index].co
        u, v = (co.x, co.y) if ax == 2 else (co.y, co.z) if ax == 0 else (co.x, co.z)
        uv.data[li].uv = (u / tile, v / tile)
me.set_sharp_from_angle(angle=math.radians(50))
c = coll("terrain")
ob = bpy.data.objects.new("terrain", me)
ob["nocollide"] = True
c.objects.link(ob)

# ---- 3. 터널 속: 어두운 상자 ----
if CFG["portals"]:
    dark = simple_mat("mat_tunnel", (0.015, 0.015, 0.015), rough=1.0)
    quads = []
    for ax, pos, lo, hi, out in CFG["portals"]:
        far = pos + out * 14
        P = (lambda s, t, z: (s, t, z)) if ax == "x" else (lambda s, t, z: (t, s, z))
        for t in (lo, hi):  # 옆벽
            quads.append([P(pos, t, 0), P(far, t, 0), P(far, t, MOUTH_H), P(pos, t, MOUTH_H)])
        quads.append([P(pos, lo, MOUTH_H), P(far, lo, MOUTH_H), P(far, hi, MOUTH_H), P(pos, hi, MOUTH_H)])
        quads.append([P(far, lo, 0), P(far, hi, 0), P(far, hi, MOUTH_H), P(far, lo, MOUTH_H)])
    tm = bpy.data.meshes.new("tunnel")
    tb = bmesh.new()
    for q in quads:
        tb.faces.new([tb.verts.new(p) for p in q])
    tb.to_mesh(tm)
    tb.free()
    tm.materials.append(dark)
    tm.uv_layers.new(name="UVMap")
    to = bpy.data.objects.new("tunnel", tm)
    to["nocollide"] = True
    c.objects.link(to)

print("terrain:", len(me.polygons), "면, 평지", len(flat), "칸")
