"""
레퍼런스 버전 건물 전면. plaza-ref.blend에서 plazaref_real.py 다음에 실행한다. 다시 돌려도 된다.

그레이박스 덩어리(본체, 차양, 띠, 지붕 슬래브)는 그대로 두고 그 위에 덧붙인다.
  - 1층: 끝기둥 마감(타일·벽돌·돌), 타일 징두리, 양여닫이 유리문, 차양 테두리·네온·매입등·가는 기둥
  - 2층: 띠창 틀과 창살, 건물마다 수직 루버 / 상자 틀 / 수평 루버
  - 옆면: 밑돌, 돌림띠, 창, 홈통
  - 때: 지붕·돌림띠·창대 밑 물자국, 벽 아래 먼지 (decal_* 메시, 웹에서 표면 위에 겹쳐 그린다). 옆벽 실외기
  - 극장: 차양 위 간판판 글자와 전구, 세로 간판 글자, 포스터 함. 미술관: 열주
  - 1층 앞방: 정면 벽을 뚫고 깊이 6m쯤의 진짜 방을 넣는다. 가게마다 꾸밈이 다르다 (rooms.py의 THEMES).
    가구는 Poly Haven 모델(fur_*)이다. MCP import_asset으로 받아 메시 하나로 합쳐 blend에 넣어 두었다:
    outdoor_table_chair_set_01, modern_arm_chair_01, sofa_02, modern_coffee_table_01, BarberShopChair_01,
    marble_bust_01, antique_ceramic_vase_01, bronze_whale_statue, metal_office_desk (전부 1k)
건물 하나의 전면은 메시 하나(front_<이름>), 방은 room_<이름>(조명을 굽는다)으로 합친다.
옆 창은 웹에서 가짜 방이 붙는 평면이고, glass_<이름>은 웹에서 반사 유리가 된다.
plazaref_real.py가 만든 <이름>_shop 평면과 shopkit_<이름>은 여기서 지우고 다시 만든다.
"""

import os

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
exec(open(os.path.join(ROOT, "scripts", "bake", "lib.py"), encoding="utf-8").read())

Z0, GROUND, FLOOR = 0.15, 4.5, 3.5  # plazaref_graybox.py와 같은 값
C = bpy.data.collections
props, windows = C["props"], C["windows"]
interiors = coll("interiors")  # 다시 돌리면 비우고 새로 채운다

# (이름, 정면, x0, y0, x1, y1, 층, 띠 색, 둥근 모서리, 끝기둥, 2층 창, 네온)  자리는 plazaref_graybox.py와 같다
FRONTS = [
    ("bld_gas_kiosk", "x+", -34, -38, -24, -30, 1, "pink", None, "tile", None, "pink"),
    ("bld_cafe", "x+", -30, -26, -12, -8, 2, "cream", None, "brick", "fins", "pink"),
    ("bld_senior", "x+", -28, -4, -12, 10, 1, "cream", None, "tile", None, "teal"),
    ("bld_company", "x+", -32, 14, -12, 28, 2, "red", "ne", "stone", "box", "red"),
    ("bld_cinema", "x-", 12, -30, 32, -8, 2, "pink", None, "tile", "louver", "pink"),
    ("bld_filler_e1", "x-", 12, -4, 26, 9, 1, "teal", None, "brick", None, "teal"),
    ("bld_court", "x-", 12, 13, 32, 28, 2, "teal", "nw", "stone", "fins", "teal"),
    ("bld_museum", "y-", -18, 58, 18, 82, 2, "white", None, "stone", "box", "warm"),
    ("bld_filler_nw", "y-", -52, 54, -26, 70, 2, "cream", "se", "tile", "louver", "pink"),
    ("bld_filler_ne", "y-", 26, 54, 52, 70, 2, "red", "sw", "brick", "fins", "red"),
    ("bld_filler_sw", "y+", -64, 6, -40, 26, 1, "red", None, "stone", None, "red"),
    ("bld_filler_se", "y+", 40, 6, 64, 26, 2, "teal", None, "tile", "box", "teal"),
]
ROT = {"y-": 0, "x+": 90, "y+": 180, "x-": -90}  # 글자 앞면(-Y)이 정면을 보게 돌리는 각
PLANE_ROT = {"y-": (math.pi / 2, 0, 0), "y+": (math.pi / 2, 0, math.pi),
             "x+": (math.pi / 2, 0, math.pi / 2), "x-": (math.pi / 2, 0, -math.pi / 2)}

exec(open(os.path.join(ROOT, "scripts", "bake", "rooms.py"), encoding="utf-8").read())
# 건물 → rooms.py의 꾸밈
REF_THEME = {"bld_gas_kiosk": "mart", "bld_cafe": "cafe", "bld_senior": "senior", "bld_company": "company", "bld_cinema": "cinema",
             "bld_filler_e1": "shoes", "bld_court": "court", "bld_museum": "museum", "bld_filler_nw": "hair", "bld_filler_ne": "meat",
             "bld_filler_sw": "sauna", "bld_filler_se": "optical"}
PIER = {
    "tile": lambda trim: tex_mat(f"ref_tile_{trim}", "square_tiles", bpy.data.materials[f"ref_{trim}_tex"]["tint"]),
    "brick": lambda trim: tex_mat("ref_brick", "red_brick"),
    "stone": lambda trim: tex_mat("ref_stone_pier", "concrete_wall_008", (0.85, 0.82, 0.76)),
}
# 극장 간판판: 그레이박스 값(1.5)은 하얗게 날아간다
_bsdf(bpy.data.materials["ref_sign_white"]).inputs["Emission Strength"].default_value = 0.8

STREAKS, DIRT = [], []  # 벽 데칼 사각형. 건물을 다 돈 뒤 메시 둘로 만든다


def open_wall(name, lo, hi):
    """건물 덩어리(본체, _b, _round)에서 월드 상자 lo~hi 안에 든 면을 지워 방 자리를 낸다."""
    planes = [((lo[0], 0, 0), (1, 0, 0)), ((hi[0], 0, 0), (1, 0, 0)), ((0, lo[1], 0), (0, 1, 0)),
              ((0, hi[1], 0), (0, 1, 0)), ((0, 0, hi[2]), (0, 0, 1))]
    e = 0.02
    for suffix in ("", "_b", "_round"):
        ob = bpy.data.objects.get(name + suffix)
        if not ob:
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.transform(ob.matrix_world)
        for co, no in planes:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
        inside = [f for f in bm.faces if all(lo[k] - e < f.calc_center_median()[k] < hi[k] + e for k in range(3))]
        bmesh.ops.delete(bm, geom=inside, context="FACES")
        bm.transform(ob.matrix_world.inverted())
        bm.to_mesh(ob.data)
        bm.free()


for o in [o for o in props.objects if o.name.startswith(("front_", "shopkit_"))] + [
        o for o in windows.objects if o.name.startswith(("win_side_", "glass_"))] + [
        o for o in C["buildings"].objects if o.name.endswith("_shop")]:
    bpy.data.objects.remove(o)


def quad(name, w, h, center, facing, mat, extras):
    """정면을 보는 평면 하나. UV는 0~1 (웹 창문 셰이더가 읽는다)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for li, co in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[li].uv = co
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    windows.objects.link(ob)
    ob.location = center
    ob.rotation_euler = PLANE_ROT[facing]
    for k, v in extras.items():
        ob[k] = v
    return ob


def room(name, i, face, g0, g1, dep, P):
    """정면 벽을 뚫고 유리를 끼운 뒤 앞방을 넣는다 (rooms.py)."""
    a, b = P(g0, -dep, -0.5), P(g1, 0.0, 3.3)
    open_wall(name, [min(a[k], b[k]) for k in range(3)], [max(a[k], b[k]) for k in range(3)])
    quad(f"glass_{name}", g1 - g0, 3.28, P((g0 + g1) / 2, 0.03, 1.66), face, GLASS, {"glass": True})
    build_room(name, REF_THEME[name], P, ROT[face], g0, g1, dep, 3.3, interiors, i)


def front(i, name, face, x0, y0, x1, y1, floors, trim_name, corner, pier, upper, neon):
    along_y = face[0] == "x"
    sgn = 1 if face[1] == "+" else -1
    f0 = (x1 if sgn > 0 else x0) if along_y else (y1 if sgn > 0 else y0)
    a0, W, D = (y0, y1 - y0, x1 - x0) if along_y else (x0, x1 - x0, y1 - y0)
    h = GROUND + (floors - 1) * FLOOR
    R = 0.35 * min(W, D) if corner else 0.0
    hi_round = bool(corner) and (("n" if along_y else "e") in corner)
    lo_round = bool(corner) and not hi_round
    trim = bpy.data.materials[f"ref_{trim_name}_tex"]
    pier_m = PIER[pier](trim_name)
    neon_m = NEON[neon]
    parts, texts = [], []

    def P(s, o, z):
        """로컬(정면을 따라 s, 벽에서 밖으로 o, 높이 z) → 월드. z는 인도 윗면이 0."""
        return (f0 + sgn * o, a0 + s, Z0 + z) if along_y else (a0 + s, f0 + sgn * o, Z0 + z)

    def B(s0, s1, o0, o1, z0, z1, m):
        p, q = P(s0, o0, z0), P(s1, o1, z1)
        parts.append((min(p[0], q[0]), min(p[1], q[1]), p[2], max(p[0], q[0]), max(p[1], q[1]), q[2], m))

    def Q(kind, s0, o0, s1, o1, z0, z1):
        """벽에 붙는 세로 데칼. (s0,o0)~(s1,o1)은 벽을 따라가는 선, 벽에서 8mm 띄운 값으로 준다."""
        w = math.hypot(s1 - s0, o1 - o0)
        kind.append(([P(s0, o0, z0), P(s1, o1, z0), P(s1, o1, z1), P(s0, o0, z1)], (w / 3.0, 1)))

    def T(body, font, height, s, o, z, m, fit=None):
        """정면을 보는 글자. s는 가운데, z는 글줄."""
        tm = text_mesh(f"t_{name}_{len(texts)}", body, font, height, 0.06, m)
        tw = max(v.co.x for v in tm.vertices) - min(v.co.x for v in tm.vertices)
        k = min(1.0, fit / tw) if fit else 1.0
        texts.append((tm, Matrix.Translation(P(s, o, z)) @ Matrix.Rotation(math.radians(ROT[face]), 4, "Z") @ Matrix.Scale(k, 4)))

    # 유리 구간: 둥근 모서리 쪽은 벽이 뒤로 휘니 상자 부분까지만
    g0 = R + 0.3 if lo_round else 1.5
    g1 = W - R - 0.3 if hi_round else W - 1.5
    mid = (g0 + g1) / 2
    # ---- 1층 ----
    for a, b, rounded in ((0, 1.5, lo_round), (W - 1.5, W, hi_round)):  # 끝기둥 마감
        if not rounded:
            B(a, b, 0, 0.14, 0, 3.3, pier_m)
    d0, d1 = mid - 1.0, mid + 1.0  # 문
    for a, b in ((g0, d0 - 0.06), (d1 + 0.06, g1)):  # 징두리와 창대
        B(a, b, 0, 0.16, 0, 0.45, pier_m)
        B(a, b, 0, 0.2, 0.45, 0.49, ALU)
    for s in (d0 - 0.06, d1):  # 문틀
        B(s, s + 0.06, 0.02, 0.14, 0, 2.5, DARK)
    B(d0 - 0.06, d1 + 0.06, 0.02, 0.14, 2.44, 2.5, DARK)
    for a, b, hx in ((d0, mid - 0.01, mid - 0.8), (mid + 0.01, d1, mid + 0.15)):  # 문짝 둘
        B(a, a + 0.08, 0.04, 0.1, 0.02, 2.44, ALU)
        B(b - 0.08, b, 0.04, 0.1, 0.02, 2.44, ALU)
        B(a, b, 0.04, 0.1, 0.02, 0.3, ALU)
        B(a, b, 0.04, 0.1, 2.34, 2.44, ALU)
        B(hx, hx + 0.65, 0.12, 0.16, 1.0, 1.05, std("chrome"))  # 미는 손잡이
    B(d0, d1, 0.14, 1.1, 0, 0.015, DARK)  # 발판
    B(g0, g1, 0, 0.08, 3.22, 3.3, ALU)  # 유리 위 틀과 선틀
    for k in range(round((g1 - g0) / 4) + 1):
        s = g0 + (g1 - g0) * k / round((g1 - g0) / 4)
        if abs(s - mid) > 1.2:
            B(s - 0.04, s + 0.04, 0, 0.08, 0.45, 3.22, ALU)
    room(name, i, face, g0, g1, min(6.0, D - 1.0), P)

    # 차양: 테두리, 네온 줄, 밑면 매입등, 앞 기둥
    B(0.45, W - 0.45, 2.2, 2.26, 3.24, 3.5, ALU)
    for s in (0.44, W - 0.5):
        B(s, s + 0.06, 0, 2.26, 3.24, 3.5, ALU)
    B(0.6, W - 0.6, 2.26, 2.29, 3.3, 3.34, neon_m)
    n = max(2, round((W - 3) / 2.5))
    for k in range(n):
        s = 1.5 + (W - 3) * (k + 0.5) / n
        B(s - 0.15, s + 0.15, 0.95, 1.25, 3.27, 3.3, LAMP)
    if name != "bld_museum":
        for s in [0.7, W - 0.7] + ([mid - 4, mid + 4] if W > 20 else []):
            B(s - 0.04, s + 0.04, 2.04, 2.12, 0, 3.3, ALU)

    # ---- 2층 띠창 ----
    if floors > 1:
        w0, w1 = GROUND + 0.2, GROUND + 0.2 + FLOOR - 0.8
        cols = max(1, round((W - 3) / 2.5))
        xs = [1.5 + (W - 3) * k / cols for k in range(cols + 1)]
        B(1.3, W - 1.3, 0, 0.18, w0 - 0.12, w0, trim)
        B(1.3, W - 1.3, 0, 0.18, w1, w1 + 0.12, trim)
        for s in (1.3, W - 1.5):
            B(s, s + 0.2, 0, 0.18, w0, w1, trim)
        for s in xs[1:-1]:
            B(s - 0.03, s + 0.03, 0.03, 0.1, w0, w1, ALU)
        B(1.5, W - 1.5, 0.03, 0.09, w0 + 0.9, w0 + 0.96, ALU)
        if upper == "fins":  # 수직 루버
            for s in xs:
                B(s - 0.05, s + 0.05, 0, 0.55, w0 - 0.12, w1 + 0.12, trim)
        elif upper == "box":  # 튀어나온 상자 틀
            B(1.1, W - 1.1, 0, 0.6, w1, w1 + 0.15, trim)
            B(1.1, W - 1.1, 0, 0.6, w0 - 0.15, w0, trim)
            for s in (1.1, W - 1.25):
                B(s, s + 0.15, 0, 0.6, w0, w1, trim)
        elif upper == "louver":  # 수평 차양 날
            for k in range(4):
                B(1.4, W - 1.4, 0.25, 0.5, w1 - 0.15 - k * 0.25, w1 - 0.1 - k * 0.25, ALU)
            for s in xs:
                B(s - 0.03, s + 0.03, 0, 0.5, w1 - 0.95, w1, ALU)

    # ---- 지붕 테두리 ----
    top = h + 0.3
    B(-0.65, W + 0.65, 0.5, 0.66, top, top + 0.13, ALU)
    for s in (-0.66, W + 0.5):
        B(s, s + 0.16, -D - 0.6, 0.66, top, top + 0.13, ALU)

    # ---- 옆면: 밑돌, 돌림띠, 홈통, 창 ----
    for lo, rounded in ((True, lo_round), (False, hi_round)):
        s_in, s_out = (0, -1) if lo else (W, 1)
        o_front = -R if rounded else 0.0

        def S(t, o_a, o_b, z0, z1, m, s_in=s_in, s_out=s_out):
            B(min(s_in, s_in + s_out * t), max(s_in, s_in + s_out * t), o_a, o_b, z0, z1, m)

        S(0.05, -D, o_front, 0, 0.45, STONE)
        S(0.1, -D, o_front, GROUND - 0.5, GROUND, trim)
        S(0.1, -D + 0.6, -D + 0.72, 0, h, DARK)
        S(0.4, -D + 1.6, -D + 2.5, 2.3, 3.0, ALU)  # 실외기와 받침
        S(0.42, -D + 1.7, -D + 2.4, 2.38, 2.92, DARK)
        S(0.4, -D + 1.6, -D + 2.5, 2.24, 2.3, DARK)
        sq = s_in + s_out * 0.008
        Q(STREAKS, sq, -D, sq, o_front, h - 1.6, h)
        Q(STREAKS, sq, -D, sq, o_front, GROUND - 2.0, GROUND - 0.5)
        Q(DIRT, sq, -D, sq, o_front, 0, 1.0)
        span = D - 3.5 + o_front  # 창을 둘 수 있는 길이 (둥근 모서리와 뒤 끝은 뺀다)
        side_face = (("y-" if lo else "y+") if along_y else ("x-" if lo else "x+"))
        nwin = max(1, int(span / 8))
        for k in range(nwin):
            oc = o_front - 2 - span * (k + 0.5) / nwin
            for fl in range(floors):
                zc = 1.9 if fl == 0 else GROUND + 1.55
                S(0.1, oc - 1.0, oc + 1.0, zc + 0.75, zc + 0.85, trim)
                S(0.14, oc - 1.05, oc + 1.05, zc - 0.85, zc - 0.75, trim)
                for o in (oc - 1.0, oc + 0.9):
                    S(0.1, o, o + 0.1, zc - 0.75, zc + 0.75, trim)
                S(0.06, oc - 0.025, oc + 0.025, zc - 0.75, zc + 0.75, ALU)
                me = bpy.data.meshes.new(f"win_side_{name}")
                me.from_pydata([(-0.9, -0.75, 0), (0.9, -0.75, 0), (0.9, 0.75, 0), (-0.9, 0.75, 0)], [], [(0, 1, 2, 3)])
                uv = me.uv_layers.new(name="UVMap")
                for li, co in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
                    uv.data[li].uv = co
                me.materials.append(bpy.data.materials["ref_window"])
                ob = bpy.data.objects.new(f"win_side_{name}_{'a' if lo else 'b'}{k}{fl}", me)
                windows.objects.link(ob)
                ob.location = P(s_in + s_out * 0.02, oc, zc)
                ob.rotation_euler = PLANE_ROT[side_face]
                for key, v in {"window": True, "cols": 2, "rows": 1, "seed": 200 + i * 20 + k * 2 + fl}.items():
                    ob[key] = v

    # 정면과 뒷벽의 물자국
    c0, c1 = (R if lo_round else 0), (W - R if hi_round else W)
    Q(STREAKS, c0, 0.008, c1, 0.008, h - 1.2, h)
    Q(STREAKS, 0, -D - 0.008, W, -D - 0.008, h - 1.8, h)
    Q(DIRT, 0, -D - 0.008, W, -D - 0.008, 0, 1.0)

    # ---- 건물별 ----
    if name == "bld_museum":  # 열주: 지붕을 앞으로 늘이고 가는 기둥을 세운다
        B(-0.6, W + 0.6, 0.6, 3.5, h, h + 0.35, trim)
        B(-0.65, W + 0.65, 3.5, 3.56, h - 0.02, h + 0.4, ALU)
        for k in range(10):
            s = 1 + (W - 2) * k / 9
            B(s - 0.2, s + 0.2, 2.75, 3.15, 0, h, trim)
            B(s - 0.28, s + 0.28, 2.67, 3.23, 0, 0.25, STONE)
    if name == "bld_cinema":
        # 간판판(cinema_marquee): 로컬 s 6~16, 밖으로 2.4, 높이 4.6~6.6
        for z in (4.5, 6.5):
            B(5.9, 16.1, 0, 2.46, z, z + 0.2, neon_m)
        for k in range(20):
            B(6.2 + k * 0.5, 6.3 + k * 0.5, 2.46, 2.5, 4.55, 4.65, LAMP)
        T("NOW SHOWING", "arialbd.ttf", 0.5, 11, 2.41, 5.85, INK)
        T("HAPPY END FOREVER", "impact.ttf", 1.0, 11, 2.41, 4.8, INK, fit=9.4)
        # 세로 간판 탑(cinema_pylon): 로컬 s 18~21, 앞면 0.8, 높이 3~17
        for k, ch in enumerate("CINEMA"):
            T(ch, "BROADW.TTF", 1.6, 19.5, 0.81, 14.6 - k * 1.95, NEON["warm"])
        for s in (18.0, 20.9):
            B(s, s + 0.1, 0.8, 0.86, 3.4, 16.8, neon_m)
        # 포스터 함: 끝기둥마다
        for c, title, rgb in ((0.75, "SUMMER LOVE", "teal"), (W - 0.75, "THE LAST BUS", "red")):
            B(c - 0.5, c + 0.5, 0.14, 0.2, 0.9, 2.5, DARK)
            B(c - 0.43, c + 0.43, 0.2, 0.21, 0.97, 2.43, NEON["warm"])
            T(title, "impact.ttf", 0.16, c, 0.21, 1.6, INK, fit=0.78)
            T("COMING SOON", "arialbd.ttf", 0.09, c, 0.21, 2.6, NEON[rgb])

    items = [(boxes_mesh(f"front_{name}_boxes", parts), Matrix())] + texts
    # 상자가 차양 끝까지 덮어 인도를 막으니 충돌에서 뺀다 (src/core/player/collision.ts)
    put(join_meshes(f"front_{name}", items), Matrix(), f"front_{name}", props, {"nocollide": True})
    for tmp, _ in items:
        bpy.data.meshes.remove(tmp)
    return len(parts)


for o in [o for o in props.objects if o.name.startswith("decal_wall")]:
    bpy.data.objects.remove(o)
total = sum(front(i, *row) for i, row in enumerate(FRONTS))
for nm, quads, kind, rgb in (("decal_wall_streaks", STREAKS, "streak", (0.16, 0.13, 0.1)), ("decal_wall_dirt", DIRT, "dirt", (0.22, 0.19, 0.15))):
    m = decal_mat(f"ref_{nm}", decal_image(f"ref_{kind}", kind), rgb)
    put(quads_mesh(nm, quads, m), Matrix(), nm, props, {"decal": True, "nocollide": True})
purge()
print("plaza-ref fronts:", len(FRONTS), "fronts,", total, "boxes,",
      len([o for o in windows.objects if o.name.startswith("win_side_")]), "side windows")
