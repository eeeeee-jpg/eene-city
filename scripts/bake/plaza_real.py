"""
광장 실사화 1: 상자 건물을 Poly Haven 모듈식 외벽 키트로 다시 세운다.
plaza_graybox.py → plaza_texture.py 다음에 실행한다. 여러 번 실행해도 같은 결과다.

키트(assets-src/blend/kit_apartments.blend, CC0 modular_urban_apartments_facade):
  벽 모듈 3m x 3m, 원점은 오른쪽 아래, 앞면이 -Y. 창·문은 같은 원점에 겹쳐 놓는다.
  base(굽도리)·dado(띠)·cornice는 벽 위에 덧대는 장식, crown은 벽 꼭대기에 얹는다.

건물 = 속 상자(bld_*, 충돌·그림자·지붕) + 키트 모듈 인스턴스 + 창 뒤 가짜 방 평면(win_*)
  모듈은 메시를 공유해 glTF 인스턴싱(EXT_mesh_gpu_instancing)으로 나간다. 그래서 라이트맵은 못 쓴다.
  벽 색은 회색으로 바꾼 플래스터 텍스처에 색을 곱한다. 색마다 벽 메시를 하나씩 복제한다.
1층: 광장 쪽 면은 직접 만든 점포 전면(shop_*), 나머지 면은 1m 기단 + 키트 벽.
점포 유리 뒤는 진짜 앞방이다(rooms.py). 속 상자를 그만큼 파내고, 유리(glass_*)는 웹에서 반사 유리가 된다.
기단 먼지와 띠 밑 물자국은 데칼(decal_wall_*)로 붙인다.
"""

import os
import random

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
exec(open(os.path.join(ROOT, "scripts", "bake", "lib.py"), encoding="utf-8").read())

KIT = os.path.join(ROOT, "assets-src", "blend", "kit_apartments.blend")
PRE = "modular_urban_apartments_facade_"
exec(open(os.path.join(ROOT, "scripts", "bake", "plaza_layout.py"), encoding="utf-8").read())
# 건물 → rooms.py의 꾸밈
PLAZA_THEME = {"bld_cafe": "cafe", "bld_senior": "senior", "bld_court": "court", "bld_cinema": "cinema", "bld_museum": "museum",
               "bld_company": "company", "bld_filler_n1": "shoes", "bld_filler_n2": "sauna", "bld_filler_n3": "optical",
               "bld_filler_n4": "meat", "bld_filler_w": "mart", "bld_filler_e": "hair"}
ROOM_DEPTH, ROOM_H = 5.0, 3.05
STREAKS, DIRT = [], []  # 벽 데칼 사각형
# 회색 플래스터에 곱하는 색. 지중해 해안 도시의 바랜 파스텔
WALL = {
    "pink": (0.86, 0.52, 0.46),
    "mint": (0.5, 0.72, 0.62),
    "cream": (0.9, 0.84, 0.7),
    "terra": (0.72, 0.36, 0.24),
    "ochre": (0.88, 0.68, 0.34),
    "blue": (0.5, 0.64, 0.78),
}
FACES = ("y-", "x+", "y+", "x-")  # 면 번호 k = 회전 k*90도. 앞면 -Y가 이 방향을 본다

# ---- 이전 결과 지우기 ----
for o in list(bpy.data.objects):
    if o.name.startswith(("bld_", "win_bld_", "glass_bld_")):
        bpy.data.objects.remove(o)
facade = coll("facade")
shops = coll("shopfront")
interiors = coll("interiors")
buildings = bpy.data.collections["buildings"]
windows = bpy.data.collections["windows"]
purge()
# purge 뒤에 읽는다. 앞에서 읽으면 아직 안 쓴 방 재질이 같이 지워진다
exec(open(os.path.join(ROOT, "scripts", "bake", "rooms.py"), encoding="utf-8").read())
need_furniture()

# ---- 키트 불러오기 ----
if not bpy.data.objects.get("wall_standard_standard_01"):
    with bpy.data.libraries.load(KIT) as (src, dst):
        dst.objects = list(src.objects)
    for o in dst.objects:
        o.use_fake_user = True  # 씬에 넣지 않고 메시만 쓴다
K = {o.name: o.data for o in bpy.data.objects if o.users_scene == () and o.type == "MESH"}


def kit_mat(kind):
    return bpy.data.materials[PRE + kind]


# 키트 재질은 알파를 해시로 쓴다. 벽·장식은 불투명이라 glTF에서 OPAQUE로 나가게 한다
for kind in ("plaster", "trim_01", "trim_02"):
    m = kit_mat(kind)
    m.blend_method = "OPAQUE"
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for l in list(b.inputs["Alpha"].links):
        m.node_tree.links.remove(l)
# 유리: 어둡고 매끈한 반투명. 뒤의 가짜 방이 비친다
g = kit_mat("glass")
gb = next(n for n in g.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
for inp in ("Base Color", "Roughness", "Metallic", "Alpha", "Normal"):
    for l in list(gb.inputs[inp].links):
        g.node_tree.links.remove(l)
gb.inputs["Base Color"].default_value = (0.03, 0.04, 0.05, 1)
gb.inputs["Roughness"].default_value = 0.05
gb.inputs["Metallic"].default_value = 0.0
gb.inputs["Alpha"].default_value = 0.35
g.blend_method = "BLEND"


def gray(kind):
    """키트 텍스처 색(테라코타)을 밝은 회색으로. 때와 얼룩의 명암만 남겨 색을 곱할 수 있게 한다."""
    name = f"{kind}_gray_diff"
    img = bpy.data.images.get(name)
    if img:
        return img
    src = bpy.data.images[PRE + f"{kind}_diff.png"]
    w, h = src.size
    px = np.empty(w * h * 4, dtype=np.float32)
    src.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    lum = px[:, :3] @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    lum = np.clip(lum / np.percentile(lum, 90) * 0.92, 0, 1)
    px[:, :3] = lum[:, None]
    img = bpy.data.images.new(name, w, h)
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def tint(m, kind, rgb):  # 키트 재질용. lib의 tex_mat은 파일 텍스처용
    """회색 텍스처 x 색 (plaza_texture.py와 같은 곱하기 노드 → glTF baseColorFactor)."""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    src = b.inputs["Base Color"].links[0].from_node
    if src.type != "TEX_IMAGE":
        return  # 이미 입혔다
    src.image = gray(kind)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(src.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = (*rgb, 1)
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])


def wall_mat(color):
    name = f"mat_plaster_{color}"
    m = bpy.data.materials.get(name)
    if not m:
        m = kit_mat("plaster").copy()
        m.name = name
        tint(m, "plaster", WALL[color])
    return m


# 띠·굽도리 장식(trim_01)도 테라코타라 파스텔 벽과 부딪힌다. 석회석 색으로
tint(kit_mat("trim_01"), "trim_01", (0.82, 0.78, 0.7))


_tinted = {}


def mesh_for(module, color):
    """플래스터를 쓰는 모듈은 색마다 메시를 복제한다. 나머지는 원본을 공유한다."""
    me = K[module]
    plaster = kit_mat("plaster")
    if plaster.name not in [m.name for m in me.materials if m]:
        return me
    key = (module, color)
    if key not in _tinted:
        c = me.copy()
        c.name = f"{module}_{color}"
        for i, m in enumerate(c.materials):
            if m and m.name == plaster.name:
                c.materials[i] = wall_mat(color)
        _tinted[key] = c
    return _tinted[key]


def kit(module, color, mat4, name):
    return put(mesh_for(module, color), mat4, name, facade)


# ---- 직접 만드는 부분의 재질 ----
M_CORE = simple_mat("mat_core", (0.05, 0.05, 0.05), rough=0.9)
M_ROOF = tex_mat("mat_roof", "concrete_floor_worn_001")
M_STONE = tex_mat("mat_stone", "concrete_wall_008", (0.8, 0.77, 0.7))
M_WOOD = tex_mat("mat_shop_wood", "black_painted_planks")
M_BRASS = simple_mat("mat_brass", (0.75, 0.55, 0.25), rough=0.35, metal=1.0)
M_WINDOW = bpy.data.materials.get("mat_window") or simple_mat("mat_window", (0.2, 0.25, 0.3), rough=0.1)
# 간판 조명 색 셋 (docs/style-bible.md). 선형 값
LIGHT = {"warm": (1.0, 0.445, 0.195), "white": (0.89, 0.91, 1.0), "red": (1.0, 0.102, 0.069)}
# 간판: (글, 글꼴, 조명 색 또는 None=금속 글자, 차양 색). 어긋난 영어, 노인정만 한국어
SIGNS = {
    "bld_cafe": ("FRESH FEELING COFFEE", "ROCKB.TTF", "warm", (0.5, 0.09, 0.08)),
    "bld_senior": ("8090 노인정", "malgunbd.ttf", "white", (0.08, 0.3, 0.22)),
    "bld_court": ("DISTRICT COURT", "timesbd.ttf", None, None),
    "bld_cinema": ("NICE DAY CINEMA", "BROADW.TTF", "red", (0.45, 0.06, 0.06)),
    "bld_museum": ("MUSEUM OF MODERN FEELING", "GOTHIC.TTF", None, None),
    "bld_company": ("KIM & FUTURE GLOBAL", "FRAHV.TTF", "white", None),
    "bld_filler_n1": ("HAPPY SHOES", "impact.ttf", "warm", (0.1, 0.2, 0.4)),
    "bld_filler_n2": ("CLEAN BODY SAUNA", "BAUHS93.TTF", "red", (0.4, 0.3, 0.1)),
    "bld_filler_n3": ("SMART LIFE OPTICAL", "arialbd.ttf", "white", (0.1, 0.1, 0.12)),
    "bld_filler_n4": ("FRESH MEAT ZONE", "STENCIL.TTF", "red", (0.5, 0.1, 0.1)),
    "bld_filler_w": ("MR. KIM GLOBAL CHICKEN", "ROCKEB.TTF", "warm", (0.55, 0.35, 0.05)),
    "bld_filler_e": ("SUNNY HAIR TOWN", "SHOWG.TTF", "warm", (0.35, 0.1, 0.3)),
}
CREAM = (0.85, 0.8, 0.68)


def interior_plane(name, mat4, width, height, cols, rows, seed, shop=False):
    """창 뒤 가짜 방. 웹에서 InteriorWindows 셰이더가 붙는다 (extras: window, cols, rows, seed, shop)."""
    me = bpy.data.meshes.new(name)
    # 로컬: 벽과 같은 틀 (x: -width..0, z: 0..height), 앞면 -Y
    me.from_pydata([(-width, 0, 0), (0, 0, 0), (0, 0, height), (-width, 0, height)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for i, co in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = co
    me.materials.append(M_WINDOW)
    props = {"window": True, "width": width, "height": height, "cols": cols, "rows": rows, "seed": seed}
    if shop:
        props["shop"] = True
    put(me, mat4, name, windows, props)


def awning_mesh(name, x0, x1, top, mat):
    """기울어진 천 차양 + 앞 드림 + 옆 삼각. 줄무늬는 UV의 u(가로)를 따라 간다."""
    low, out, drop = top - 0.6, -1.25, 0.2
    me = bpy.data.meshes.new(name)
    v = [(x0, -0.14, top), (x1, -0.14, top), (x1, out, low), (x0, out, low), (x1, out, low - drop), (x0, out, low - drop), (x0, -0.14, low), (x1, -0.14, low)]
    faces = [(0, 3, 2, 1), (3, 5, 4, 2), (0, 6, 3), (1, 2, 7)]
    me.from_pydata(v, [], faces)
    uv = me.uv_layers.new(name="UVMap")
    w = (x1 - x0) / 1.6  # 줄무늬 한 벌이 1.6m
    co = {0: (0, 1), 1: (w, 1), 2: (w, 0.3), 3: (0, 0.3), 4: (w, 0.2), 5: (0, 0.2), 6: (0, 0.6), 7: (w, 0.6)}
    for poly in me.polygons:
        for li in poly.loop_indices:
            uv.data[li].uv = co[me.loops[li].vertex_index]
    me.materials.append(mat)
    return me


def shopfront(name, width, color, seed):
    """1층 점포 전면. 로컬 틀은 벽과 같다 (x: -width..0, z: 0..GROUND, 앞면 -Y).
    기둥 사이에 나무 징두리 + 유리 + 나무 창살, 가운데 칸은 양여닫이 문, 위에 간판 띠와 글자."""
    text, font, light, awn_rgb = SIGNS[name]
    plaster = wall_mat(color)
    fascia = tex_mat(f"mat_fascia_{name}", "grey_plaster", tuple(c * 0.3 for c in (awn_rgb or (0.3, 0.3, 0.32))))
    parts = []
    bays = round(width / MOD)
    sill, transom, head = 0.5, 2.4, 3.0  # 징두리 위, 고창 아래, 유리 위 끝
    f = 0.07  # 창살 굵기
    for i in range(bays + 1):  # 기둥과 기둥 밑돌
        x = -i * MOD
        a, b = max(-width, x - 0.2), min(0, x + 0.2)
        parts.append((a, -0.12, 0.3, b, 0.05, head + 0.05, plaster))
        parts.append((max(-width, x - 0.24), -0.16, 0, min(0, x + 0.24), 0.05, 0.3, M_STONE))
    parts.append((-width, -0.14, head + 0.05, 0, 0.05, GROUND - 0.15, fascia))  # 간판 띠
    parts.append((-width, -0.25, GROUND - 0.15, 0, 0.05, GROUND, M_STONE))  # 띠 위 돌림띠
    parts.append((-width, -0.17, head + 0.02, 0, 0.05, head + 0.08, M_STONE))  # 띠 아래 턱
    door = bays // 2
    for i in range(bays):
        x0, x1 = -(i + 1) * MOD + 0.2, -i * MOD - 0.2
        cx = (x0 + x1) / 2
        parts.append((x0, -0.06, head - f, x1, 0.0, head, M_WOOD))  # 위 틀
        parts.append((x0, -0.06, transom, x1, 0.0, transom + f, M_WOOD))  # 고창 가로대
        for x in (x0, x1 - f):  # 양옆 선틀
            parts.append((x, -0.06, 0, x + f, 0.0, head, M_WOOD))
        if i == door:
            parts.append((x0, -0.2, 0, x1, 0.0, 0.04, M_STONE))  # 문지방 돌
            for lx0, lx1, hx in ((x0 + f, cx - 0.01, cx - 0.12), (cx + 0.01, x1 - f, cx + 0.08)):  # 문짝 둘
                for x in (lx0, lx1 - 0.1):
                    parts.append((x, -0.05, 0.04, x + 0.1, -0.01, transom, M_WOOD))
                parts.append((lx0, -0.05, 0.04, lx1, -0.01, 0.34, M_WOOD))  # 아래 막이
                parts.append((lx0, -0.05, transom - 0.1, lx1, -0.01, transom, M_WOOD))
                parts.append((hx, -0.1, 0.95, hx + 0.04, -0.06, 1.45, M_BRASS))  # 손잡이
        else:
            parts.append((x0, -0.09, 0, x1, 0.0, sill, M_WOOD))  # 징두리
            parts.append((x0 - 0.02, -0.12, sill, x1 + 0.02, 0.0, sill + 0.05, M_WOOD))  # 창대
            parts.append((cx - f / 2, -0.06, sill, cx + f / 2, 0.0, transom, M_WOOD))  # 가운데 선틀
    items = [(boxes_mesh(f"{name}_shop_boxes", parts), Matrix())]
    if awn_rgb:
        cloth = image_mat(f"mat_awning_{name}", stripes(f"awning_{name}", awn_rgb, CREAM), rough=0.95)
        for i in range(bays):
            if i != door:
                items.append((awning_mesh(f"{name}_awn{i}", -(i + 1) * MOD + 0.22, -i * MOD - 0.22, head + 0.04, cloth), Matrix()))
    # 간판 글자: 띠 가운데. 폭이 넘치면 줄인다
    if light:
        letter = simple_mat(f"mat_sign_{light}", LIGHT[light], rough=0.4, emit=2.5)
    else:
        letter = M_BRASS
    tm = text_mesh(f"{name}_sign", text, font, 0.5, 0.06, letter)
    tw = max(v.co.x for v in tm.vertices) - min(v.co.x for v in tm.vertices)
    s = min(1.0, width * 0.8 / tw)
    band = (head + 0.05 + GROUND - 0.15) / 2
    items.append((tm, Matrix.Translation((-width / 2, -0.14, band - 0.18 * s)) @ Matrix.Scale(s, 4)))
    me = join_meshes(f"shop_{name}", items)
    for tmp, _ in items:
        bpy.data.meshes.remove(tmp)
    return me


def build(i, name, space, front, x0, y0, x1, y1, floors, color, wtype):
    rng = random.Random(i + 7)
    top = CURB + GROUND + (floors - 1) * MOD
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    kf = FACES.index(front)
    Lf, Df = ((x1 - x0), (y1 - y0)) if kf % 2 == 0 else ((y1 - y0), (x1 - x0))
    basef = Matrix.Translation((*corners[kf], 0)) @ Matrix.Rotation(kf * math.pi / 2, 4, "Z")

    def wbox(lx0, ly0, z0, lx1, ly1, z1, m):
        """정면 기준 로컬 상자(x: 정면을 따라, y: 안쪽) → 월드 상자."""
        p, q = basef @ Vector((lx0, ly0, z0)), basef @ Vector((lx1, ly1, z1))
        return (min(p.x, q.x), min(p.y, q.y), z0, max(p.x, q.x), max(p.y, q.y), z1, m)

    # 속 상자: 벽 6cm 안쪽. 충돌과 그림자, 창 틈으로 보이는 어둠. 1층 앞쪽은 앞방 자리라 비운다
    # 위층은 30cm 안쪽. 창 뒤 가짜 방 평면(25cm 안쪽)을 가리면 창이 전부 어두운 판으로 보인다
    core = [wbox(0.06, 0.06, CURB + ROOM_H + 0.12, Lf - 0.06, Df - 0.06, CURB + GROUND, M_CORE),
            wbox(0.3, 0.3, CURB + GROUND, Lf - 0.3, Df - 0.3, top - 0.02, M_CORE),
            wbox(0.06, 0.06 + ROOM_DEPTH + 0.12, CURB, Lf - 0.06, Df - 0.06, CURB + ROOM_H + 0.12, M_CORE)]
    put(boxes_mesh(name, core, bevel=0), Matrix(), name, buildings, {"space": space} if space else None)
    build_room(name, PLAZA_THEME[name], lambda s, o, z: tuple(basef @ Vector((s, 0.06 - o, CURB + z))), kf * 90,
               0.2, Lf - 0.2, ROOM_DEPTH, ROOM_H, interiors, i)
    put(boxes_mesh(f"{name}_roof", [(x0, y0, top - 0.02, x1, y1, top + 0.1, M_ROOF)], bevel=0), Matrix(), f"{name}_roof", buildings)

    for k, face in enumerate(FACES):
        sx, sy = corners[k]
        length = (x1 - x0) if k % 2 == 0 else (y1 - y0)
        n = round(length / MOD)
        base = Matrix.Translation((sx, sy, 0)) @ Matrix.Rotation(k * math.pi / 2, 4, "Z")

        def at(lx, z):
            return base @ Matrix.Translation((lx, 0, z))

        # 1층
        if face == front:
            put(shopfront(name, length, color, i), at(length, CURB), f"shop_{name}", shops)
            gm = bpy.data.meshes.new(f"glass_{name}")
            gm.from_pydata([(-length, 0, 0), (0, 0, 0), (0, 0, 3.0), (-length, 0, 3.0)], [], [(0, 1, 2, 3)])
            gm.uv_layers.new(name="UVMap")
            gm.materials.append(GLASS)
            put(gm, at(length, CURB) @ Matrix.Translation((0, 0.01, 0)), f"glass_{name}", windows, {"glass": True})
        else:
            put(boxes_mesh(f"{name}_plinth{k}", [(0, -0.1, 0, length, 0.0, PLINTH, M_STONE)]), at(0, CURB), f"{name}_plinth{k}", facade)
            for j in range(n):
                kit("wall_standard_standard_01", color, at((j + 1) * MOD, CURB + PLINTH), f"{name}_g{k}_{j}")
            for kind, ly, za, zb in ((DIRT, -0.108, CURB, CURB + 1.0), (STREAKS, -0.02, CURB + GROUND - 2.05, CURB + GROUND - 0.25)):
                kind.append(([tuple(base @ Vector(v)) for v in ((0, ly, za), (length, ly, za), (length, ly, zb), (0, ly, zb))], (length / 3.0, 1)))
        # 1층과 위층 사이 띠
        for j in range(n):
            kit("dado_standard_standard_01", color, at((j + 1) * MOD, CURB + GROUND - 0.25), f"{name}_d{k}_{j}")
        # 위층: 열마다 창 종류를 정해 층끼리 맞춘다. 광장 쪽이 아닌 면은 가끔 민벽
        cols = [wtype if (face == front or rng.random() < 0.7) else None for _ in range(n)]
        for f in range(1, floors):
            z = CURB + GROUND + (f - 1) * MOD
            v = "01" if f % 2 else "02"
            for j, t in enumerate(cols):
                m4 = at((j + 1) * MOD, z)
                if t:
                    kit(f"wall_window_centered_{t}_{v}", color, m4, f"{name}_w{k}_{f}_{j}")
                    kit(f"window_centered_{t}_{v}", color, m4, f"{name}_o{k}_{f}_{j}")
                else:
                    kit("wall_standard_standard_01", color, m4, f"{name}_w{k}_{f}_{j}")
        if floors > 1:
            interior_plane(f"win_{name}_{k}", at(length, CURB + GROUND) @ Matrix.Translation((0, 0.25, 0)), length, (floors - 1) * MOD, n, floors - 1, i * 4 + k + 1)
        # 꼭대기
        for j in range(n):
            kit("cornice_standard_standard_01", color, at((j + 1) * MOD, top - 0.2), f"{name}_c{k}_{j}")
            kit("crown_standard_standard_01", color, at((j + 1) * MOD, top), f"{name}_t{k}_{j}")
        # 모서리 기둥머리: 크라운이 모서리에서 끊기는 자리를 덮는다
        kit("crown_pier_corner_01", color, at(0, top), f"{name}_tc{k}")


for i, b in enumerate(BUILDINGS):
    build(i, *b)
for nm, quads, kind, rgb in (("decal_wall_streaks", STREAKS, "streak", (0.16, 0.13, 0.1)), ("decal_wall_dirt", DIRT, "dirt", (0.22, 0.19, 0.15))):
    put(quads_mesh(nm, quads, decal_mat(f"mat_{nm}", decal_image(f"img_{kind}", kind), rgb)), Matrix(), nm, facade, {"decal": True, "nocollide": True})
purge()
print("facade:", len(facade.objects), "modules,", len({o.data.name for o in facade.objects}), "meshes")
