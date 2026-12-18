"""
1층 점포의 진짜 앞방. plazaref_fronts.py와 plaza_real.py가 lib.py 다음에 exec로 읽는다.

방은 로컬 틀로 만든다: s는 정면을 따라, o는 벽에서 밖으로(방 안은 음수), z는 바닥이 0.
부르는 쪽이 P(s, o, z) → 월드 좌표 함수와 정면 방향 각도를 준다.
껍데기(바닥·천장·벽·천장등)와 상자로 만든 가구는 room_<이름> 메시 하나로 합쳐 조명을 굽고,
Poly Haven 가구(fur_*)는 인스턴스로 놓는다. fur_* 메시는 plaza-ref.blend에 들어 있다.
"""

import random
from types import SimpleNamespace

ALU = simple_mat("ref_frame", (0.75, 0.76, 0.78), rough=0.3, metal=1.0)
DARK = simple_mat("ref_dark_metal", (0.05, 0.05, 0.055), rough=0.45, metal=1.0)
STONE = tex_mat("ref_shop_base", "concrete_wall_008", (0.5, 0.5, 0.5))
LAMP = simple_mat("ref_downlight", (1.0, 0.85, 0.65), rough=0.4, emit=4.0)
INK = simple_mat("ref_marquee_ink", (0.03, 0.03, 0.03), rough=0.6)
NEON = {k: simple_mat(f"ref_neon_{k}", rgb, rough=0.4, emit=3.0) for k, rgb in
        {"pink": (1.0, 0.25, 0.5), "teal": (0.1, 0.9, 0.85), "red": (1.0, 0.12, 0.08), "warm": (1.0, 0.8, 0.5)}.items()}
GLASS = simple_mat("ref_glass", (0.6, 0.75, 0.8), rough=0.05, alpha=0.08)  # 굽기에서 빛이 지나가게 거의 투명
CEIL = tex_mat("ref_room_ceiling", "plaster_white", (0.9, 0.9, 0.88))
WOOD = tex_mat("ref_room_wood", "black_painted_planks", None)
ITEMS = [simple_mat(f"ref_item_{k}", rgb, rough=0.6) for k, rgb in enumerate(
    [(0.75, 0.15, 0.12), (0.9, 0.7, 0.2), (0.15, 0.45, 0.6), (0.85, 0.85, 0.8), (0.2, 0.5, 0.3), (0.85, 0.45, 0.55), (0.1, 0.1, 0.12)])]
GOLD = simple_mat("ref_room_gold", (0.85, 0.62, 0.25), rough=0.3, metal=1.0)


# ---- 앞방 꾸밈. c: 방 하나의 도구 모음 (room() 참고). s는 정면을 따라, o는 벽에서 안쪽이 음수 ----
def counter(c, s0, s1, o0, o1, body=None, h=1.05):
    c.B(s0, s1, o0, o1, 0.02, h - 0.05, body or WOOD)
    c.B(s0 - 0.04, s1 + 0.04, o0 - 0.04, o1 + 0.04, h - 0.05, h, STONE)


def shelf(c, s0, s1, items=ITEMS, h=2.2, d=0.4):
    """뒷벽에 붙는 선반장과 물건."""
    o0, o1 = -c.dep, -c.dep + d
    for s in (s0, s1 - 0.04):
        c.B(s, s + 0.04, o0, o1, 0.02, h, WOOD)
    for k in range(5):
        z = 0.1 + k * (h - 0.15) / 4
        c.B(s0, s1, o0, o1, z, z + 0.04, WOOD)
        s = s0 + 0.1
        while k < 4 and s < s1 - 0.5:
            w = c.rng.uniform(0.15, 0.4)
            if c.rng.random() < 0.85:
                c.B(s, s + w, o0 + 0.05, o1 - 0.05, z + 0.04, z + 0.04 + c.rng.uniform(0.15, 0.38), c.rng.choice(items))
            s += w + c.rng.uniform(0.03, 0.12)


def picture(c, s, z, w, h, m, frame=None):
    c.B(s - w / 2 - 0.05, s + w / 2 + 0.05, -c.dep, -c.dep + 0.04, z - h / 2 - 0.05, z + h / 2 + 0.05, frame or DARK)
    c.B(s - w / 2, s + w / 2, -c.dep + 0.04, -c.dep + 0.05, z - h / 2, z + h / 2, m)


def bench(c, s0, s1, o):
    c.B(s0, s1, o - 0.2, o + 0.2, 0.4, 0.46, WOOD)
    for s in (s0 + 0.1, s1 - 0.16):
        c.B(s, s + 0.06, o - 0.18, o + 0.18, 0.02, 0.4, DARK)


def spread(c, n, margin=1.5):
    return [c.g0 + margin + (c.g1 - c.g0 - 2 * margin) * (k + 0.5) / n for k in range(n)]


def t_cafe(c):
    counter(c, c.mid - 3, c.mid + 3, -c.dep + 1.3, -c.dep + 1.9)
    shelf(c, c.mid - 3, c.mid + 3, h=1.9)
    c.T("COFFEE   TEA   CAKE", "ROCKB.TTF", 0.32, c.mid, -c.dep + 0.02, 2.5, GOLD)
    for o in (-1.5, -3.2):
        for s in spread(c, max(2, int((c.g1 - c.g0) / 3))):
            if abs(s - c.mid) > 1.6 or o < -2:
                c.F("cafeset", s, o, c.rng.choice((0, 90, 35)))


def t_senior(c):
    for s in (c.mid - 3, c.mid + 3):
        c.F("sofa", s, -c.dep + 0.7)
        c.F("coffee", s, -c.dep + 1.9)
        c.F("armchair", s + 2.0, -c.dep + 2.0, -70)
    shelf(c, c.mid - 0.9, c.mid + 0.9)
    picture(c, c.g0 + 1.5, 1.7, 1.6, 0.9, ITEMS[6])  # 텔레비전
    c.T("어르신 쉼터", "malgunbd.ttf", 0.35, c.mid, -c.dep + 0.02, 2.6, ITEMS[0])
    c.F("prop_plant1", c.g1 - 0.8, -c.dep + 0.6, 0, 1.5)


def t_company(c):
    counter(c, c.mid - 2, c.mid + 2, -c.dep + 1.8, -c.dep + 2.5, STONE)
    c.T("KIM & FUTURE", "FRAHV.TTF", 0.5, c.mid, -c.dep + 0.02, 2.2, std("chrome"))
    c.T("GLOBAL", "FRAHV.TTF", 0.22, c.mid, -c.dep + 0.02, 1.85, ITEMS[0])
    for sg in (-1, 1):
        s = c.mid + sg * min(4.5, (c.g1 - c.g0) / 2 - 1.5)
        c.F("armchair", s, -c.dep + 1.0)
        c.F("coffee", s, -c.dep + 2.3)
        c.F("prop_plant1", s + sg * 1.1, -c.dep + 0.6, 0, 1.6)


def t_cinema(c):
    L = c.g1 - c.g0
    counter(c, c.g0 + 1, c.g0 + 1 + L * 0.3, -c.dep + 1.5, -c.dep + 2.1, ITEMS[0])
    c.T("TICKETS", "BROADW.TTF", 0.4, c.g0 + 1 + L * 0.15, -c.dep + 0.02, 2.5, GOLD)
    counter(c, c.g1 - 1 - L * 0.3, c.g1 - 1, -c.dep + 1.5, -c.dep + 2.1, ITEMS[1])
    c.T("POPCORN & COLA", "BROADW.TTF", 0.32, c.g1 - 1 - L * 0.15, -c.dep + 0.02, 2.5, ITEMS[0])
    for k, s in enumerate(spread(c, 4, margin=L * 0.36)):
        picture(c, s, 1.6, 0.9, 1.4, NEON[("warm", "teal", "pink", "red")[k]], GOLD)
    for s in spread(c, 3):  # 줄 서는 기둥
        c.B(s - 0.03, s + 0.03, -2.03, -1.97, 0.02, 0.95, GOLD)


def t_shoes(c):
    shelf(c, c.g0 + 0.3, c.g1 - 0.3)
    for s in spread(c, 2, margin=2.5):
        bench(c, s - 1, s + 1, -2.6)
    counter(c, c.g1 - 2.2, c.g1 - 0.6, -2.2, -1.6)


def t_court(c):
    c.F("desk", c.mid, -c.dep + 1.6)
    c.T("INFORMATION", "timesbd.ttf", 0.3, c.mid, -c.dep + 0.02, 2.4, GOLD)
    for sg in (-1, 1):
        picture(c, c.mid + sg * 3.2, 1.7, 1.0, 1.3, ITEMS[2 if sg < 0 else 4], GOLD)
        for o in (-1.8, -3.0):
            s = c.mid + sg * min(4.2, (c.g1 - c.g0) / 2 - 2)
            bench(c, s - 1.2, s + 1.2, o)


def t_museum(c):
    for k, s in enumerate(spread(c, 7, margin=2)):
        kind, h, sc = (("bust", 1.1, 1.3), ("vase", 1.0, 1.2), ("whale", 0.35, 1.0))[k % 3]
        o = -2.6 if k % 2 else -3.6
        c.B(s - 0.3, s + 0.3, o - 0.3, o + 0.3, 0.02, h, CEIL)
        c.F(kind, s, o, 0, sc, z=h)
    for k, s in enumerate(spread(c, 8, margin=1)):
        picture(c, s, 1.7, 1.5, 1.1, ITEMS[(k * 3) % 6], GOLD)
    bench(c, c.mid - 1.5, c.mid + 1.5, -1.5)


def t_hair(c):
    for s in spread(c, max(2, int((c.g1 - c.g0) / 2.8))):
        c.F("barber", s, -c.dep + 1.5, 180)
        picture(c, s, 1.6, 0.9, 1.2, std("chrome"), WOOD)  # 거울
        c.B(s - 0.6, s + 0.6, -c.dep, -c.dep + 0.35, 0.85, 0.9, STONE)
    c.F("sofa", c.g0 + 1.6, -1.2, 180)


def t_meat(c):
    counter(c, c.g0 + 1, c.g1 - 1, -3.0, -2.2, CEIL, h=1.2)
    s = c.g0 + 1.2
    while s < c.g1 - 1.6:  # 진열대 위 고기 쟁반
        c.B(s, s + 0.5, -2.9, -2.3, 1.2, 1.26, c.rng.choice((ITEMS[0], ITEMS[5], ITEMS[3])))
        s += 0.65
    shelf(c, c.g0 + 0.5, c.g1 - 0.5, items=[ITEMS[0], ITEMS[3], ITEMS[1]], h=1.8)
    c.T("TODAY'S BEST CUT", "STENCIL.TTF", 0.3, c.mid, -c.dep + 0.02, 2.5, ITEMS[0])


def t_sauna(c):
    counter(c, c.mid - 1.8, c.mid + 1.8, -c.dep + 1.4, -c.dep + 2.0)
    shelf(c, c.mid - 3.5, c.mid + 3.5, items=[ITEMS[3], ITEMS[2], ITEMS[5]], h=1.9)  # 수건
    c.T("WELCOME   24 HOURS", "BAUHS93.TTF", 0.32, c.mid, -c.dep + 0.02, 2.5, ITEMS[0])
    c.F("sofa", c.g0 + 1.6, -1.6, 90)
    c.F("prop_plant1", c.g1 - 0.9, -1.0, 0, 1.6)


def t_optical(c):
    shelf(c, c.g0 + 0.4, c.g1 - 0.4, items=[ITEMS[6], ITEMS[3], GOLD], h=1.9)
    for s in spread(c, 3, margin=2.5):
        counter(c, s - 0.8, s + 0.8, -3.0, -2.2, CEIL, h=0.95)
        for k in range(4):
            c.B(s - 0.65 + k * 0.36, s - 0.45 + k * 0.36, -2.7, -2.5, 0.95, 1.0, c.rng.choice((ITEMS[6], GOLD, ITEMS[0])))
    c.F("armchair", c.g1 - 1.3, -1.3, -120)


def t_mart(c):
    shelf(c, c.g0 + 0.3, c.g1 - 0.3)
    counter(c, c.g0 + 0.6, c.g0 + 2.2, -2.4, -1.8)
    c.T("SNACK & DRINK", "BAUHS93.TTF", 0.25, c.mid, -c.dep + 0.02, 2.55, ITEMS[0])


# 꾸밈 이름 → (꾸밈 함수, 바닥 재질 세트, 바닥 색, 벽 색)
THEMES = {
    "mart": (t_mart, "square_tiles", (0.9, 0.9, 0.9), (0.9, 0.86, 0.75)),
    "cafe": (t_cafe, "square_tiles", (0.75, 0.6, 0.5), (0.85, 0.72, 0.6)),
    "senior": (t_senior, "concrete_floor_worn_001", (0.9, 0.8, 0.65), (0.8, 0.85, 0.75)),
    "company": (t_company, "concrete_floor_worn_001", (0.8, 0.8, 0.82), (0.88, 0.88, 0.9)),
    "cinema": (t_cinema, "square_tiles", (0.6, 0.12, 0.12), (0.5, 0.2, 0.25)),
    "shoes": (t_shoes, "concrete_floor_worn_001", (0.85, 0.8, 0.7), (0.9, 0.85, 0.7)),
    "court": (t_court, "square_tiles", (0.85, 0.85, 0.82), (0.8, 0.8, 0.76)),
    "museum": (t_museum, "concrete_floor_worn_001", (0.95, 0.95, 0.95), (0.92, 0.92, 0.9)),
    "hair": (t_hair, "square_tiles", (0.9, 0.75, 0.8), (0.95, 0.8, 0.82)),
    "meat": (t_meat, "square_tiles", (0.95, 0.95, 0.95), (0.9, 0.9, 0.88)),
    "sauna": (t_sauna, "square_tiles", (0.7, 0.8, 0.85), (0.8, 0.88, 0.9)),
    "optical": (t_optical, "concrete_floor_worn_001", (0.85, 0.85, 0.88), (0.85, 0.9, 0.9)),
}


def need_furniture():
    """fur_* 가구 메시가 이 파일에 없으면 plaza-ref.blend에서 가져온다."""
    if bpy.data.meshes.get("fur_sofa"):
        return
    with bpy.data.libraries.load(os.path.join(ROOT, "assets-src", "blend", "plaza-ref.blend")) as (src, dst):
        dst.meshes = [n for n in src.meshes if n.startswith("fur_") or n == "prop_plant1"]
    for me in dst.meshes:
        me.use_fake_user = True
    slim_furniture()


def slim_furniture():
    """가구의 노멀맵을 뗀다. 유리 너머로만 보여 티가 안 나는데 장당 1MB가 넘는다 (초기 로딩 예산)."""
    for me in bpy.data.meshes:
        if not me.name.startswith("fur_"):
            continue
        for m in me.materials:
            b = _bsdf(m)
            for link in list(b.inputs["Normal"].links):
                m.node_tree.links.remove(link)


def build_room(name, theme, P, rot, g0, g1, dep, height, collection, seed):
    """방 하나. 정면 벽(o=0)의 s g0~g1 구간 뒤로 깊이 dep, 천장 높이 height. rot은 글자·가구가 정면을 보는 각(도)."""
    fn, floor_set, floor_rgb, wall_rgb = THEMES[theme]
    parts, texts = [], []

    def B(s0, s1, o0, o1, z0, z1, m):
        p, q = P(s0, o0, z0), P(s1, o1, z1)
        parts.append((min(p[0], q[0]), min(p[1], q[1]), p[2], max(p[0], q[0]), max(p[1], q[1]), q[2], m))

    def T(body, font, size, s, o, z, m):
        tm = text_mesh(f"t_room_{name}_{len(texts)}", body, font, size, 0.04, m)
        texts.append((tm, Matrix.Translation(P(s, o, z)) @ Matrix.Rotation(math.radians(rot), 4, "Z")))

    def F(kind, s, o, turn=0, scale=1.0, z=0.02):
        me = bpy.data.meshes.get("fur_" + kind) or bpy.data.meshes[kind]
        m4 = Matrix.Translation(P(s, o, z)) @ Matrix.Rotation(math.radians(rot + turn), 4, "Z") @ Matrix.Scale(scale, 4)
        put(me, m4, f"fur_{name}_{len(collection.objects)}", collection)

    floor = tex_mat(f"ref_floor_{name}", floor_set, floor_rgb)
    wall = tex_mat(f"ref_roomwall_{name}", "plaster_white", tuple(v * 0.75 for v in wall_rgb))  # 구운 실내등이 밝아 색을 누른다
    for m in (wall, CEIL):  # 실내 벽은 매끈해도 된다. 노멀맵 한 장(1MB)을 아낀다
        for link in list(_bsdf(m).inputs["Normal"].links):
            m.node_tree.links.remove(link)
    B(g0, g1, -dep, 0, -0.1, 0.02, floor)
    B(g0, g1, -dep, -0.01, height, height + 0.1, CEIL)
    B(g0, g1, -dep - 0.1, -dep, 0, height, wall)
    B(g0 - 0.1, g0, -dep, -0.01, 0, height, wall)
    B(g1, g1 + 0.1, -dep, -0.01, 0, height, wall)
    B(g0, g1, -dep, -dep + 0.02, 0.02, 0.12, DARK)  # 걸레받이
    n = max(1, round((g1 - g0) / 3.5))
    for k in range(n):
        s = g0 + (g1 - g0) * (k + 0.5) / n
        for o in (-dep * 0.28, -dep * 0.72):
            B(s - 0.6, s + 0.6, o - 0.15, o + 0.15, height - 0.03, height, LAMP)
    fn(SimpleNamespace(B=B, T=T, F=F, g0=g0, g1=g1, mid=(g0 + g1) / 2, dep=dep, rng=random.Random(seed)))
    items = [(boxes_mesh(f"room_{name}_boxes", parts, bevel=0.006), Matrix())] + texts
    put(join_meshes(f"room_{name}", items), Matrix(), f"room_{name}", collection)
    for tmp, _ in items:
        bpy.data.meshes.remove(tmp)
