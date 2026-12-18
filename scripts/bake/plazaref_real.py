"""
레퍼런스 버전 실사화. plaza-ref.blend에서 plazaref_graybox.py 다음에 실행한다.

그레이박스의 배치와 덩어리(레트로 상가, 차양 슬래브, 구기 탑)는 그대로 두고 표면과 소품을 바꾼다.
  - 재질: 단색 → Poly Haven PBR 세트. 외벽은 회색 플래스터에 레퍼런스 색을 곱한다
  - 점포 유리 → 가짜 방(웹 InteriorWindows), 창틀과 차양 위에 선 간판 글자
  - 야자수·차는 lib.py의 손으로 만든 것으로, 산은 굴곡 있는 메시로 다시 만든다
  - 가로등·벤치·쓰레기통은 plaza.blend에서 만든 소품 메시를 가져온다 (plaza_dress.py가 먼저 돌아 있어야 한다)
간판은 docs/style-bible.md의 '어긋난 영어'. 실제 상호·로고는 쓰지 않는다.
"""

import os
import random

from mathutils import noise

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
exec(open(os.path.join(ROOT, "scripts", "bake", "lib.py"), encoding="utf-8").read())

CURB, GROUND = 0.15, 4.5
C = bpy.data.collections
props = C["props"]

# ---- 재질 ----
# 그레이박스 재질 이름 → (텍스처 세트, 곱할 색, 텍스처 한 장이 덮는 길이 m)
WALLS = {"pink": (0.85, 0.32, 0.4), "mint": (0.25, 0.7, 0.58), "cream": (0.85, 0.74, 0.55), "teal": (0.04, 0.5, 0.55),
         "red": (0.7, 0.06, 0.05), "yellow": (0.9, 0.62, 0.15), "white": (0.8, 0.79, 0.76)}
SWAP = {
    "ref_asphalt": ("asphalt_02", None, 2),
    "ref_sidewalk": ("concrete_pavement_02", None, 2),
    "ref_curb_red": ("concrete_floor_worn_001", (0.95, 0.3, 0.25), 2),
    "ref_sand": ("dry_ground_01", (1.0, 0.92, 0.8), 4),
    "ref_mountain": ("cliff_side", (0.9, 0.8, 0.7), 60),  # 멀리 있어 크게 깐다
    # plaster_white: painted_plaster_wall의 색 텍스처를 평균 0.9의 무채색으로 밝힌 것 (plazaref_fronts.py 머리말).
    # grey_plaster는 이끼 얼룩이 색을 곱하면 녹색으로 떠서 버렸다
    **{f"ref_{k}": ("plaster_white", tuple(min(1.0, c / 0.9) for c in rgb), 2) for k, rgb in WALLS.items()},
}
tile_of = {}
for old, (set_name, tint, tile) in SWAP.items():
    new = tex_mat(old + "_tex", set_name, tint)
    tile_of[new.name] = tile
    new["tint"] = tint or (1.0, 1.0, 1.0)  # plazaref_fronts.py가 타일 색으로 읽는다
    for me in bpy.data.meshes:
        for i, m in enumerate(me.materials):
            if m and m.name == old:
                me.materials[i] = new


def world_box_uv(ob, tile):
    """면마다 가장 큰 법선 축을 버리고 나머지 두 월드 좌표를 UV로 쓴다 (plaza_texture.py와 같은 방식)."""
    me = ob.data
    uv = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name="UVMap")
    uv.name = "UVMap"
    mw = ob.matrix_world
    nm = mw.to_3x3().inverted().transposed()
    for poly in me.polygons:
        n = (nm @ poly.normal).normalized()
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = mw @ me.vertices[me.loops[li].vertex_index].co
            u, v = (co.x, co.y) if ax == 2 else (co.y, co.z) if ax == 0 else (co.x, co.z)
            uv.data[li].uv = (u / tile, v / tile)
    if len(me.polygons) > 12:  # 원기둥: 옆면은 둥글게, 뚜껑 모서리는 각지게
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(40))


# ---- 산: 원뿔 → 능선과 굴곡이 있는 덩어리 ----
for o in list(C["mountains"].objects):
    bpy.data.objects.remove(o)
RINGS, SEGS = 28, 72
for i, (x, y, rx, ry, h) in enumerate(
    [(-420, 520, 300, 140, 230), (-80, 600, 340, 160, 300), (260, 540, 280, 130, 250),
     (560, 470, 240, 120, 180), (-700, 430, 220, 110, 160)]
):
    bm = bmesh.new()
    rows = []
    for r in range(RINGS + 1):
        t = r / RINGS  # 0 꼭대기, 1 기슭
        row = []
        for s in range(SEGS):
            a = 2 * math.pi * s / SEGS
            p = Vector((math.cos(a), math.sin(a), i * 7.3))
            ridge = 1 + 0.45 * noise.fractal(p * 2.2, 1.0, 2.0, 5)  # 방향마다 능선이 들쭉날쭉
            bump = noise.fractal(Vector((p.x * t, p.y * t, i * 3.1)) * 4, 1.0, 2.0, 5)
            # 꼭대기는 뭉툭하게, 어깨는 넓게. 뾰족한 원뿔이면 피라미드로 보인다
            z = h * (1 - t * t) ** 1.6 * (0.55 + 0.45 * ridge) + h * 0.16 * bump * math.sin(math.pi * min(1, t * 1.4))
            row.append(bm.verts.new((x + p.x * rx * t * ridge, y + p.y * ry * t * ridge, z - 20)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for s in range(SEGS):
            bm.faces.new((a[s], b[s], b[(s + 1) % SEGS], a[(s + 1) % SEGS])).smooth = True
    bmesh.ops.remove_doubles(bm, verts=rows[0], dist=1.0)
    me = bpy.data.meshes.new(f"mountain_{i}")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bpy.data.materials["ref_mountain_tex"])
    put(me, Matrix(), f"mountain_{i}", C["mountains"])

for name in ("ground", "plaza", "buildings", "mountains", "signs"):
    for ob in C[name].objects:
        m = ob.data.materials[0] if ob.data.materials else None
        if ob.name.endswith(("_shop", "_screen")) or m is None:
            continue
        world_box_uv(ob, tile_of.get(m.name, 2))

# 분수 물: 이름이 sea로 끝나면 웹에서 바다 셰이더가 붙는다
fw = bpy.data.objects["fountain_water"]
fw.name = "fountain_sea"
fw.data.materials[0] = bpy.data.materials["ref_sea"]

# ---- 점포: 유리 뒤 가짜 방, 창틀, 차양 위 간판 ----
# (이름, 정면, x0, y0, x1, y1, 간판, 글꼴, 글자 색)  plazaref_graybox.py의 shop_building 호출과 같은 자리
WHITE, RED, TEAL = (0.95, 0.93, 0.88), (0.75, 0.07, 0.05), (0.03, 0.4, 0.45)
SHOPS = [
    ("bld_gas_kiosk", "x+", -34, -38, -24, -30, "HAPPY GAS", "BAUHS93.TTF", RED),
    ("bld_cafe", "x+", -30, -26, -12, -8, "FRESH FEELING COFFEE", "ROCKB.TTF", WHITE),
    ("bld_senior", "x+", -28, -4, -12, 10, "8090 노인정", "malgunbd.ttf", RED),
    ("bld_company", "x+", -32, 14, -12, 28, "KIM & FUTURE GLOBAL", "FRAHV.TTF", RED),
    ("bld_cinema", "x-", 12, -30, 32, -8, "NICE DAY CINEMA", "BROADW.TTF", RED),
    ("bld_filler_e1", "x-", 12, -4, 26, 9, "HAPPY SHOES", "impact.ttf", TEAL),
    ("bld_court", "x-", 12, 13, 32, 28, "DISTRICT COURT", "timesbd.ttf", TEAL),
    ("bld_museum", "y-", -18, 58, 18, 82, "MUSEUM OF MODERN FEELING", "GOTHIC.TTF", WHITE),
    ("bld_filler_nw", "y-", -52, 54, -26, 70, "SUNNY HAIR TOWN", "SHOWG.TTF", WHITE),
    ("bld_filler_ne", "y-", 26, 54, 52, 70, "FRESH MEAT ZONE", "STENCIL.TTF", RED),
    ("bld_filler_sw", "y+", -64, 6, -40, 26, "CLEAN BODY SAUNA", "BAUHS93.TTF", RED),
    ("bld_filler_se", "y+", 40, 6, 64, 26, "SMART LIFE OPTICAL", "arialbd.ttf", TEAL),
]
ROT = {"y-": 0, "x+": 90, "y+": 180, "x-": -90}  # 글자 앞면(-Y)이 정면을 보게 돌리는 각
M_FRAME = simple_mat("ref_frame", (0.75, 0.76, 0.78), rough=0.3, metal=1.0)  # 알루미늄 창틀
M_BASE = tex_mat("ref_shop_base", "concrete_wall_008", (0.5, 0.5, 0.5))
for o in [o for o in props.objects if o.name.startswith(("shopkit_", "sign_"))]:
    bpy.data.objects.remove(o)
for i, (name, face, x0, y0, x1, y1, text, font, rgb) in enumerate(SHOPS):
    along_y = face[0] == "x"
    sgn = 1 if face[1] == "+" else -1
    f0 = (x1 if sgn > 0 else x0) if along_y else (y1 if sgn > 0 else y0)  # 정면 벽의 좌표
    a0, a1 = (y0, y1) if along_y else (x0, x1)
    width = a1 - a0 - 3  # 유리 폭 (그레이박스와 같다)
    cols = max(1, round(width / 4))

    def seg(s0, s1, out0, out1, z0, z1, m):
        """정면을 따라 s0~s1, 벽에서 밖으로 out0~out1인 상자."""
        o0, o1 = sorted((f0 + sgn * out0, f0 + sgn * out1))
        return (o0, s0, z0, o1, s1, z1, m) if along_y else (s0, o0, z0, s1, o1, z1, m)

    glass = bpy.data.objects[f"{name}_shop"]
    for k, v in {"window": True, "cols": cols, "rows": 1, "seed": 50 + i, "shop": True}.items():
        glass[k] = v
    s0, s1 = a0 + 1.5, a1 - 1.5
    parts = [seg(s0, s1, 0, 0.12, CURB, CURB + 0.3, M_BASE), seg(s0, s1, 0, 0.08, CURB + 3.22, CURB + 3.3, M_FRAME)]
    for k in range(cols + 1):
        s = s0 + (s1 - s0) * k / cols
        parts.append(seg(s - 0.04, s + 0.04, 0, 0.08, CURB + 0.3, CURB + 3.3, M_FRAME))
    put(boxes_mesh(f"shopkit_{name}", parts), Matrix(), f"shopkit_{name}", props)
    # 간판: 차양 슬래브 앞 가장자리에 선 낱글자 (레퍼런스 3의 구기 간판)
    letter = simple_mat(f"ref_letter_{i % 3}", rgb, rough=0.35, emit=0.4)
    tm = text_mesh(f"sign_{name}", text, font, 0.75, 0.12, letter)
    tw = max(v.co.x for v in tm.vertices) - min(v.co.x for v in tm.vertices)
    mid = (a0 + a1) / 2
    pos = (f0 + sgn * 2.05, mid, CURB + 3.5) if along_y else (mid, f0 + sgn * 2.05, CURB + 3.5)
    put(tm, Matrix.Translation(pos) @ Matrix.Rotation(math.radians(ROT[face]), 4, "Z") @ Matrix.Scale(min(1.0, (a1 - a0 - 2) / tw), 4),
        f"sign_{name}", props)

# 전광판: 어두운 바탕에 밝은 글자 (영상이 들어오기 전 자리)
sb = next(n for n in bpy.data.materials["ref_screen"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
sb.inputs["Base Color"].default_value = sb.inputs["Emission Color"].default_value = (0.02, 0.05, 0.1, 1)
AD = simple_mat("mat_ad_text", (1.0, 0.8, 0.55), rough=0.4, emit=3.0)
put(join_meshes("billboard_text", [
    (text_mesh("ad1", "ENJOY YOUR", "impact.ttf", 1.7, 0.04, AD), Matrix.Translation((22, 56.15, CURB + 13.9))),
    (text_mesh("ad2", "HAPPY TIME", "impact.ttf", 2.5, 0.04, AD), Matrix.Translation((22, 56.15, CURB + 11.0))),
]), Matrix(), "billboard_text", props)

# ---- 차선 ----
M_YELLOW = simple_mat("ref_paint_yellow", (0.75, 0.55, 0.08), rough=0.7)
M_WHITE = simple_mat("ref_paint_white", (0.8, 0.8, 0.78), rough=0.7)
PAINT = [(sx * 0.14 - 0.05, -40, 0.004, sx * 0.14 + 0.05, 30, 0.012, M_YELLOW) for sx in (-1, 1)]  # 대로 겹황색선
PAINT += [(xa, 39.95, 0.004, xb, 40.05, 0.012, M_YELLOW) for xa, xb in ((-160, -9), (9, 160))]
PAINT += [(-9 + k * 1.2, -39.5, 0.004, -9 + k * 1.2 + 0.6, -36.5, 0.012, M_WHITE) for k in range(16)]  # 횡단보도
put(boxes_mesh("ref_paint", PAINT, bevel=0), Matrix(), "ref_paint", props)

# ---- 야자수: 키 크고 가는 줄기 (레퍼런스 1·2) ----
for o in list(C["palms"].objects):
    bpy.data.objects.remove(o)
PALMS = [palm_mesh(f"refpalm_{k}", 31 + k, h, radius=0.22, fronds=26) for k, h in enumerate((14.0, 16.0, 12.5))]
spots = [(x, -56) for x in range(-150, 151, 15)]
spots += [(s * 9.0, y) for s in (-1, 1) for y in range(-36, 29, 11)]  # 인도(8~12)의 차도 쪽. 9.8부터는 차양 밑이다
spots += [(x, 52) for x in (-70, -60, 60, 70)] + [(x, 28) for x in (-36, 36)]
rng = random.Random(5)
for i, (x, y) in enumerate(spots):
    put(rng.choice(PALMS), Matrix.Translation((x, y, CURB)) @ Matrix.Rotation(rng.uniform(0, 6.28), 4, "Z"), f"palm_{i}", C["palms"])

# ---- 차: 상자 → lib.py 세단, 레퍼런스의 파스텔 도색 ----
for o in [o for o in props.objects if o.name.startswith(("car_", "refcar_"))]:
    bpy.data.objects.remove(o)
for i, (x, y, rot, rgb) in enumerate([(-8, -44, 0, (0.25, 0.62, 0.6)), (-6.6, -20, 90, (0.25, 0.62, 0.6)),
                                      (6.6, 4, -90, (0.35, 0.55, 0.42)), (-6.6, 18, 90, (0.95, 0.6, 0.7)), (-29, -34, 0, (0.85, 0.78, 0.6))]):
    car = car_mesh(f"refcar_{i}", simple_mat(f"ref_paint_{i}", rgb, rough=0.25, metal=0.2), L=5.0, W=1.9, H=1.5)
    put(car, Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, "Z"), f"refcar_{i}", props)

# ---- 소품: plaza.blend에서 만든 메시를 가져온다 ----
WANT = ("prop_lamp", "prop_bench", "prop_trash", "prop_plant1")
missing = [n for n in WANT if n not in bpy.data.meshes]
if missing:
    with bpy.data.libraries.load(os.path.join(ROOT, "assets-src", "blend", "plaza.blend")) as (src, dst):
        dst.meshes = [n for n in src.meshes if n in missing]
for o in [o for o in props.objects if o.name.startswith("prop_") or o.name == "trashcan"]:
    bpy.data.objects.remove(o)
P = {n: bpy.data.meshes[n] for n in WANT}


def place(me, x, y, rot=0.0, scale=1.0, extras=None):
    m4 = Matrix.Translation((x, y, CURB)) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ Matrix.Scale(scale, 4)
    return put(me, m4, f"{me.name}_{len(props.objects)}", props, extras)


for s in (-1, 1):  # 대로 양쪽 가로등: 야자수 사이
    for y in range(-30, 29, 11):
        place(P["prop_lamp"], s * 9.0, y - 0.5, 90 if s > 0 else -90)
for x in range(-142, 150, 15):  # 산책로
    place(P["prop_lamp"], x, -59.2, 90)
    if x % 2 == 0:
        place(P["prop_bench"], x + 4, -58.8, 0)
place(P["prop_trash"], -8, -57, 20, extras={"object": "trashcan"})
for i, (name, face, x0, y0, x1, y1, *_rest) in enumerate(SHOPS):  # 가게 앞 화분 둘
    sgn = 1 if face[1] == "+" else -1
    for t in (0.2, 0.8):
        if face[0] == "x":
            place(P["prop_plant1"], (x1 if sgn > 0 else x0) + sgn * 0.6, y0 + (y1 - y0) * t, i * 70 + t * 100, 1.4)
        else:
            place(P["prop_plant1"], x0 + (x1 - x0) * t, (y1 if sgn > 0 else y0) + sgn * 0.6, i * 70 + t * 100, 1.4)

purge()
print("plaza-ref real:", len(scene.objects), "objects,", len(SHOPS), "shops,", len(spots), "palms")
