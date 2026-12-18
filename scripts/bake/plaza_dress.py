"""
광장 실사화 2: 바닥·난간·야자수·차량·소품. plaza_real.py 다음에 실행한다. 여러 번 실행해도 같은 결과다.

바닥: 아스팔트 한 장 위에 인도·광장·산책로 판을 얹고 가장자리에 돌 연석을 두른다. 차선·횡단보도는 얇은 판.
소품: Poly Haven 모델(가로등·벤치·화분·쓰레기통·덮개 씌운 차)은 library 컬렉션에 있고, 부품을 메시 하나로 합쳐 인스턴스로 놓는다.
야자수·택시·트램·주차 차량은 Poly Haven에 없어 여기서 직접 만든다 (docs/decisions.md 2026-12-18).

남쪽(-y)이 바다:  바다 | 호안 y=-40 | 산책로 -40~-32 | 해안도로 -32~-18 | 광장 -18~22 | 북쪽 도로 22~32 | 북쪽 블록
"""

import os
import random

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
exec(open(os.path.join(ROOT, "scripts", "bake", "lib.py"), encoding="utf-8").read())
exec(open(os.path.join(ROOT, "scripts", "bake", "plaza_layout.py"), encoding="utf-8").read())

rng = random.Random(3)
LIB = {o.name: o for o in bpy.data.collections["library"].objects}

# ---- 이전 결과 지우기 ----
ground = coll("ground")
props = coll("props")
palms = coll("palms")
purge()

# ---- 재질 ----
M_ASPHALT = tex_mat("mat_asphalt2", "asphalt_02")
M_SIDEWALK = tex_mat("mat_sidewalk", "concrete_pavement_02")
M_PLAZA = tex_mat("mat_plaza", "square_tiles")
M_CURB = tex_mat("mat_curb", "concrete_floor_worn_001", (0.85, 0.85, 0.85))
M_CONCRETE = tex_mat("mat_concrete2", "concrete_floor_worn_001")
M_PAINT = simple_mat("mat_road_paint", (0.62, 0.62, 0.58), rough=0.7)
M_STEEL = simple_mat("mat_rail", (0.35, 0.35, 0.36), rough=0.3, metal=1.0)
M_RAILING = simple_mat("mat_railing", (0.04, 0.09, 0.08), rough=0.45, metal=0.6)
M_SEA = simple_mat("mat_sea", (0.01, 0.06, 0.1), rough=0.06)
M_METAL = simple_mat("mat_metal", (0.05, 0.055, 0.06), rough=0.6, metal=0.3)  # 칠한 철. 금속 1이면 하늘이 비쳐 하얗게 뜬다
M_SCREEN = simple_mat("mat_screen", (0.02, 0.05, 0.1), rough=0.3, emit=1.0)  # 영상 전 자리. 어두운 남색 바탕에 글자만 밝다

# ---- 바닥 ----
G = []  # (x0,y0,z0,x1,y1,z1,재질): 바닥 판은 재질별로 메시 하나씩


def slab(x0, y0, x1, y1, m, curbs=""):
    """인도 판. curbs의 방향(N,S,E,W) 가장자리는 폭 0.25m 돌 연석으로 바꾼다."""
    w = 0.25
    ix0, iy0, ix1, iy1 = x0 + w * ("W" in curbs), y0 + w * ("S" in curbs), x1 - w * ("E" in curbs), y1 - w * ("N" in curbs)
    G.append((ix0, iy0, 0, ix1, iy1, CURB, m))
    if "W" in curbs:
        G.append((x0, y0, 0, ix0, y1, CURB + 0.01, M_CURB))
    if "E" in curbs:
        G.append((ix1, y0, 0, x1, y1, CURB + 0.01, M_CURB))
    if "S" in curbs:
        G.append((ix0, y0, 0, ix1, iy0, CURB + 0.01, M_CURB))
    if "N" in curbs:
        G.append((ix0, iy1, 0, ix1, y1, CURB + 0.01, M_CURB))


G.append((-120, -32, -0.2, 120, 120, 0, M_ASPHALT))
slab(-120, -40, 120, -32, M_SIDEWALK, "N")  # 산책로
G.append((-120, -41, -4, 120, -40, CURB + 0.35, M_CONCRETE))  # 호안 벽 + 난간 받침
slab(-22, -18, 22, 22, M_PLAZA, "NSEW")
slab(-120, -18, -30, 120, M_SIDEWALK, "SE")
slab(30, -18, 120, 120, M_SIDEWALK, "SW")
slab(-30, 32, 30, 120, M_SIDEWALK, "S")
G.append((-120, -26.6, 0, 120, -23.4, 0.012, M_CONCRETE))  # 트램 선로 바닥
for y in (-25.7, -24.3):
    G.append((-120, y - 0.035, 0, 120, y + 0.035, 0.03, M_STEEL))


def paint(x0, y0, x1, y1):
    G.append((x0, y0, 0, x1, y1, 0.008, M_PAINT))


def dashes(a, b, fixed, along_x, step=6.0, length=3.0, w=0.12):
    t = a
    while t + length <= b:
        paint(t, fixed - w / 2, t + length, fixed + w / 2) if along_x else paint(fixed - w / 2, t, fixed + w / 2, t + length)
        t += step


def zebra(x0, y0, x1, y1, along_x):
    """횡단보도. along_x면 보행 방향이 x, 줄은 y로 늘어선다."""
    if along_x:
        y = y0
        while y + 0.45 <= y1:
            paint(x0, y, x1, y + 0.45)
            y += 0.9
    else:
        x = x0
        while x + 0.45 <= x1:
            paint(x, y0, x + 0.45, y1)
            x += 0.9


for y in (-26.75, -23.25):  # 트램 선로 양옆 실선
    paint(-120, y - 0.06, 120, y + 0.06)
dashes(-16, 20, -26, False)  # 서쪽 도로 중앙선
dashes(-16, 20, 26, False)
dashes(-118, -32, 27, True)
dashes(-20, 20, 27, True)
dashes(32, 118, 27, True)
for x in (-26, 26):  # 해안도로를 건너 산책로로
    zebra(x - 2, -31.6, x + 2, -27.2, False)
    zebra(x - 2, -22.8, x + 2, -18.4, False)
zebra(-29.6, -14, -22.4, -10, True)  # 카페 앞
zebra(22.4, -14, 29.6, -10, True)
zebra(-29.6, 14, -22.4, 18, True)
zebra(-4, 22.4, 0, 31.6, False)  # 미술관 앞
zebra(8, 22.4, 12, 31.6, False)

by_mat = {}
for p in G:
    by_mat.setdefault(p[6].name, []).append(p)
for mname, parts in by_mat.items():
    flat = mname in ("mat_road_paint", "mat_rail")
    put(boxes_mesh(f"ground_{mname[4:]}", parts, bevel=0 if flat else 0.01), Matrix(), f"ground_{mname[4:]}", ground)
put(boxes_mesh("sea", [(-700, -500, -1.4, 700, -41, -1.2, M_SEA)], bevel=0), Matrix(), "sea", ground)

# 산책로 난간: 호안 위 2m 간격 기둥 + 가로대 셋
R = []
for i in range(121):
    x = -120 + i * 2
    R.append((x - 0.03, -40.53, CURB + 0.35, x + 0.03, -40.47, CURB + 1.25, M_RAILING))
for z, t in ((1.25, 0.035), (0.95, 0.015), (0.65, 0.015)):
    R.append((-120, -40.5 - t, CURB + z - t, 120, -40.5 + t, CURB + z + t, M_RAILING))
put(boxes_mesh("railing", R, bevel=0.004), Matrix(), "railing", props)

# ---- 소품: 라이브러리 부품을 메시 하나로 ----


def prop(name, parts, offset=(0, 0, 0), ratio=None):
    """library 오브젝트들을 합친다. parts: 이름 목록 또는 {이름: 줄일 비율}."""
    items = []
    for n in parts:
        o = LIB[n]
        me = o.data
        r = parts[n] if isinstance(parts, dict) else ratio
        if r:
            me = modified(me, "DECIMATE", ratio=r)
        items.append((me, Matrix.Translation(offset) @ o.matrix_world))
    out = join_meshes(name, items)
    for p in out.polygons:
        p.use_smooth = True
    return out


bulb = bpy.data.materials["street_lamp_01_bulb"]
b = next(n for n in bulb.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Emission Color"].default_value = (1.0, 0.6, 0.3, 1)
b.inputs["Emission Strength"].default_value = 6.0

P_LAMP = prop("prop_lamp", ["street_lamp_01"], ratio=0.35)
P_BENCH = prop("prop_bench", [n for n in LIB if LIB[n].data.materials and LIB[n].data.materials[0].name.startswith("modular_street_seating") and not n.startswith("connector")], offset=(0.2, 0, 0))
P_CAR = prop("prop_covered_car", [n for n in LIB if n.startswith("covered_car")])
P_PLANT1 = prop("prop_plant1", {"potted_plant_01_stem": None, "potted_plant_01_pot": None, "potted_plant_01_leaves": None, "potted_plant_01_pebbles": 0.04})
P_PLANT2 = prop("prop_plant2", {"potted_plant_02_pot": None, "potted_plant_02_leaves": None, "potted_plant_02_dirt": 0.03})
P_TRASH = prop("prop_trash", ["metal_trash_can", "metal_trash_can_handle_left", "metal_trash_can_handle_right"], offset=(-0.5, 0, 0))


def place(me, x, y, rot=0.0, scale=1.0, name=None, c=None, z=CURB, extras=None):
    m4 = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ Matrix.Scale(scale, 4)
    return put(me, m4, name or f"{me.name}_{len((c or props).objects)}", c or props, extras)


# 가로등: 산책로 도로 쪽, 광장 둘레
for x in range(-114, 115, 12):
    place(P_LAMP, x, -32.7, 90)
for x, y in [(-21, -17), (21, -17), (-21, 21), (21, 21), (-21, 2), (21, 2), (0, -17), (0, 21)]:
    place(P_LAMP, x, y, rng.choice((0, 90)))
for x in (-31, 31):
    for y in (-10, 14, 40):
        place(P_LAMP, x, y, 0)
# 벤치: 산책로에서 바다를 보고, 광장 안쪽을 보고
for x in range(-102, 103, 24):
    place(P_BENCH, x, -38.9, 0, extras={"object": "bench"} if x == -6 else None)
    place(P_TRASH, x + 3.2, -39.1, rng.uniform(0, 360), extras={"object": "trashcan"} if x == -6 else None)
for x, y, r in [(-19.5, -8, 90), (19.5, -8, -90), (-19.5, 12, 90), (19.5, 12, -90), (-8, 20, 180), (8, 20, 180)]:
    place(P_BENCH, x, y, r)
# 화분: 점포 문 양옆
for name, space, front, x0, y0, x1, y1, *_ in BUILDINGS:
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ax, sg = front[0], (1 if front[1] == "+" else -1)
    for k, side in enumerate((-1.75, 1.75)):
        me = P_PLANT1 if (k + len(name)) % 2 else P_PLANT2
        if ax == "x":
            place(me, (x1 if sg > 0 else x0) + sg * 0.5, cy + side, rng.uniform(0, 360), 1.3)
        else:
            place(me, cx + side, (y1 if sg > 0 else y0) + sg * 0.5, rng.uniform(0, 360), 1.3)
# 덮개 씌운 차: 해안도로 북쪽 갓길, 서쪽 도로
place(P_CAR, -10, -19.3, 90, z=0)
place(P_CAR, -23.3, 6, 180, z=0)

# 대형 전광판: 광장 북동쪽 모서리, 광장을 바라본다. 화면(billboard_screen)은 나중에 영상으로 바꾼다
BB = [(13.6, 17.3, CURB, 14.4, 18.1, CURB + 7.2, M_METAL), (6.9, 17.25, CURB + 7, 21.1, 18.15, CURB + 15.1, M_METAL)]
for x in (9, 12, 16, 19):  # 뒤 보강대
    BB.append((x - 0.06, 18.15, CURB + 7, x + 0.06, 18.35, CURB + 15.1, M_METAL))
put(boxes_mesh("billboard_frame", BB, bevel=0.02), Matrix(), "billboard_frame", props, {"object": "billboard"})
scr = bpy.data.meshes.new("billboard_screen")
scr.from_pydata([(7.3, 17.23, CURB + 7.3), (20.7, 17.23, CURB + 7.3), (20.7, 17.23, CURB + 14.7), (7.3, 17.23, CURB + 14.7)], [], [(0, 1, 2, 3)])
uvl = scr.uv_layers.new(name="UVMap")
for i, co in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
    uvl.data[i].uv = co
scr.materials.append(M_SCREEN)
put(scr, Matrix(), "billboard_screen", props, {"object": "billboard"})
# 영상이 들어오기 전 자리를 채우는 광고 문구 (어긋난 영어, docs/style-bible.md)
AD = simple_mat("mat_ad_text", (1.0, 0.8, 0.55), rough=0.4, emit=3.0)
ad = join_meshes("billboard_text", [
    (text_mesh("ad1", "ENJOY YOUR", "impact.ttf", 1.7, 0.04, AD), Matrix.Translation((14, 17.2, CURB + 11.6))),
    (text_mesh("ad2", "HAPPY TIME", "impact.ttf", 2.5, 0.04, AD), Matrix.Translation((14, 17.2, CURB + 8.7))),
])
put(ad, Matrix(), "billboard_text", props)

# 광장 가운데 분수: 돌 수반 둘 + 물. 물은 이름이 sea로 끝나 웹에서 바다 셰이더가 붙는다
M_BASIN = tex_mat("mat_basin", "concrete_wall_008", (0.8, 0.77, 0.7))


bm = bmesh.new()
ring(bm, 3.6, 4.1, 0, 0.55, 0)  # 아래 수반 벽
ring(bm, 4.05, 4.25, 0.5, 0.62, 0)  # 벽 머리
ring(bm, 0, 0.45, 0, 1.5, 0)  # 기둥
ring(bm, 0, 1.5, 1.5, 1.62, 0)  # 위 수반
ring(bm, 1.3, 1.55, 1.6, 1.8, 0)
ring(bm, 0, 0.18, 1.6, 2.5, 0)
bm.normal_update()
box_uv(bm)
fm = bpy.data.meshes.new("fountain")
bm.to_mesh(fm)
bm.free()
fm.uv_layers[0].name = "UVMap"
fm.materials.append(M_BASIN)
place(fm, 0, 2, name="fountain")
for nm, r, z in (("fountain_sea", 3.62, 0.42), ("fountain_top_sea", 1.32, 1.72)):
    bm = bmesh.new()
    ring(bm, 0, r, z - 0.02, z, 0, seg=32)
    wm = bpy.data.meshes.new(nm)
    bm.to_mesh(wm)
    bm.free()
    wm.materials.append(M_SEA)
    place(wm, 0, 2, name=nm)
# 분수 둘레 벤치와 화분, 광장과 해안도로 사이 돌 볼라드
for k in range(6):
    a = math.radians(30 + k * 60)
    place(P_BENCH, math.cos(a) * 7.5, 2 + math.sin(a) * 7.5, math.degrees(a) - 90)
    a2 = a + math.radians(30)
    place(P_PLANT1 if k % 2 else P_PLANT2, math.cos(a2) * 6.5, 2 + math.sin(a2) * 6.5, k * 50, 1.6)
BO = []
for i in range(15):
    x = -21 + i * 3
    if abs(x) > 1.6:
        BO.append((x - 0.14, -17.6, CURB, x + 0.14, -17.32, CURB + 0.8, M_BASIN))
        BO.append((x - 0.17, -17.63, CURB + 0.8, x + 0.17, -17.29, CURB + 0.9, M_BASIN))
put(boxes_mesh("bollards", BO, bevel=0.03), Matrix(), "bollards", props)
# 길거리 광고판: 산책로
put(boxes_mesh("adboard", [(10, -37.3, CURB, 12, -37.15, CURB + 2.6, M_METAL)], bevel=0.02), Matrix(), "adboard", props, {"object": "adboard"})

# ---- 차량 (직접 만든다. 세단은 lib.py car_mesh) ----


def paint_mat(name, rgb):
    return simple_mat(name, rgb, rough=0.28, metal=0.35)


# 택시: 첫 장면 하차 지점. 해안도로 서쪽, 동쪽을 보고 선다
place(car_mesh("taxi", paint_mat("mat_taxi", (0.75, 0.48, 0.03)), taxi=True), -28.75, -20.7, 0, name="taxi", z=0)
for i, (x, y, r, rgb) in enumerate([(-23.2, -6, 90, (0.5, 0.52, 0.55)), (23.2, 8, -90, (0.08, 0.1, 0.16)), (6, 23.3, 180, (0.42, 0.06, 0.05)), (38, -19.2, 0, (0.75, 0.74, 0.7))]):
    place(car_mesh(f"car_{i}", paint_mat(f"mat_car_{i}", rgb)), x, y, r, name=f"car_{i}", z=0)


def tram_mesh():
    """저상 트램 두 칸. 길이 방향 X. 둥근 상자 + 띠 유리 + 문."""
    cream = simple_mat("mat_tram", (0.82, 0.8, 0.72), rough=0.35, metal=0.2)
    teal = simple_mat("mat_tram_stripe", (0.02, 0.3, 0.32), rough=0.35, metal=0.2)
    hull = []
    for x0, x1 in ((-7.1, -0.15), (0.15, 7.1)):
        hull.append((x0, -1.2, 0.32, x1, 1.2, 3.25, cream))
    bm = bmesh.new()
    tmp = boxes_mesh("tram_hull", hull, bevel=0)
    bm.from_mesh(tmp)
    bpy.data.meshes.remove(tmp)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.28, segments=5, affect="EDGES", profile=0.5)
    for f in bm.faces:
        f.smooth = True
    out = bpy.data.meshes.new("tram_hull")
    bm.to_mesh(out)
    bm.free()
    out.materials.append(cream)
    d = []
    for sy in (-1, 1):
        y0, y1 = (sy * 1.2 - 0.012, sy * 1.2 + 0.012)
        for x0, x1 in ((-6.6, -0.45), (0.45, 6.6)):
            d.append((x0, y0, 1.35, x1, y1, 2.65, std("glass")))  # 띠 유리
            d.append((x0, y0 - 0.002, 0.75, x1, y1 + 0.002, 1.02, teal))  # 색 띠
        for x in (-5.2, -2.2, 2.2, 5.2):  # 문
            d.append((x - 0.65, y0 - 0.006, 0.42, x + 0.65, y1 + 0.006, 2.75, std("glass")))
            d.append((x - 0.02, y0 - 0.01, 0.42, x + 0.02, y1 + 0.01, 2.75, std("trim")))
    for sx in (-1, 1):  # 앞뒤 유리와 등
        d.append((sx * 7.1 - 0.012, -0.95, 1.3, sx * 7.1 + 0.012, 0.95, 2.75, std("glass")))
        for y in (-0.8, 0.8):
            d.append((sx * 7.1 - 0.02, y - 0.12, 0.8, sx * 7.1 + 0.02, y + 0.12, 0.95, std("head") if sx > 0 else std("tail")))
    d.append((-0.15, -1.05, 0.5, 0.15, 1.05, 3.1, std("trim")))  # 관절
    d.append((-7.0, -1.1, 0.12, 7.0, 1.1, 0.4, std("trim")))  # 하부
    d.append((1.5, -0.6, 3.25, 5.5, 0.6, 3.5, std("trim")))  # 지붕 기기
    for x in (2.6, 4.2):  # 집전기
        d.append((x - 0.02, -0.02, 3.5, x + 0.02, 0.02, 4.3, std("trim")))
    d.append((2.4, -0.7, 4.28, 4.4, 0.7, 4.32, std("trim")))
    det = boxes_mesh("tram_det", d, bevel=0.005)
    me = join_meshes("tram", [(out, Matrix()), (det, Matrix())])
    bpy.data.meshes.remove(out)
    bpy.data.meshes.remove(det)
    return me


place(tram_mesh(), 15, -25, 0, name="tram", z=0, extras={"object": "train"})

# ---- 야자수 (lib.py palm_mesh) ----
PALMS = [palm_mesh(f"palm_{k}", 11 + k, h) for k, h in enumerate((9.5, 11.0, 8.2))]
spots = [(x, -36) for x in range(-108, 109, 12)]  # 산책로 한 줄
spots += [(sx * 20.3, y) for sx in (-1, 1) for y in (-12, 0, 12)]  # 광장 양옆
for i, (x, y) in enumerate(spots):
    place(PALMS[i % 3], x + rng.uniform(-0.4, 0.4), y, rng.uniform(0, 360), rng.uniform(0.9, 1.1), name=f"palm_{i}", c=palms)

purge()
print("dress:", len(ground.objects), "ground,", len(props.objects), "props,", len(palms.objects), "palms")
