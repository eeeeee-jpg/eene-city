"""
굽기 스크립트 공용 도구. 각 스크립트 맨 위에서 불러 쓴다:
  exec(open(os.path.join(ROOT, "scripts", "bake", "lib.py"), encoding="utf-8").read())

단위는 미터, Blender 좌표(Z 위). 텍스처는 assets-src/textures/<세트>/ 의 Poly Haven 2K 세트
(diff, nor_gl, arm). ARM은 AO·러프니스·메탈 순이라 glTF ORM과 같다.
"""

import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = r"C:\Users\user\Documents\GitHub\eene-city"
TEX = os.path.join(ROOT, "assets-src", "textures")
FONTS = r"C:\Windows\Fonts"
TILE = 2.0  # 텍스처 한 장이 덮는 길이. 2K를 2m에 깔아 1024 px/m

scene = bpy.context.scene


def coll(name, clear=True):
    """컬렉션을 만들거나 찾는다. clear면 안의 오브젝트를 지운다."""
    c = bpy.data.collections.get(name)
    if c and clear:
        for o in list(c.objects):
            bpy.data.objects.remove(o)
    if not c:
        c = bpy.data.collections.new(name)
    if c.name not in scene.collection.children:
        scene.collection.children.link(c)
    return c


def purge():
    """안 쓰는 메시·재질을 지운다. 남으면 새 이름에 .001이 붙는다."""
    for block in (bpy.data.meshes, bpy.data.curves, bpy.data.materials):
        for d in list(block):
            if d.users == 0:
                block.remove(d)


def _bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def simple_mat(name, rgb, rough=0.8, metal=0.0, emit=0.0, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        m.blend_method = "BLEND"
    return m


def _image(set_name, kind, data):
    img = bpy.data.images.load(os.path.join(TEX, set_name, f"{set_name}_{kind}_2k.jpg"), check_existing=True)
    if data:
        img.colorspace_settings.is_data = True
    return img


def _multiply(nt, color_out, rgb, bsdf):
    """텍스처 x 색. glTF 내보내기가 baseColorFactor로 옮긴다."""
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs["B"].default_value = (*rgb, 1)
    nt.links.new(color_out, mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])


def tex_mat(name, set_name, tint=None):
    """Poly Haven 세트로 PBR 재질을 만든다. tint는 색 텍스처에 곱한다."""
    m = bpy.data.materials.get(name)
    if m and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes):
        return m
    m = m or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = _bsdf(m)
    col = nt.nodes.new("ShaderNodeTexImage")
    col.image = _image(set_name, "diff", False)
    if tint:
        _multiply(nt, col.outputs["Color"], tint, b)
    else:
        nt.links.new(col.outputs["Color"], b.inputs["Base Color"])
    arm = nt.nodes.new("ShaderNodeTexImage")
    arm.image = _image(set_name, "arm", True)
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(arm.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], b.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], b.inputs["Metallic"])
    nor = nt.nodes.new("ShaderNodeTexImage")
    nor.image = _image(set_name, "nor_gl", True)
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nor.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], b.inputs["Normal"])
    return m


def image_mat(name, img, rough=0.8, emit=0.0):
    """직접 만든 이미지(줄무늬 천, 간판 그림) 하나로 된 재질."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = _bsdf(m)
    tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None) or nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    return m


def stripes(name, a, b, n=8, size=256):
    """세로 줄무늬 이미지 (차양 천)."""
    img = bpy.data.images.get(name)
    if img:
        return img
    x = (np.arange(size) * n // size) % 2
    px = np.where(x[None, :, None] == 0, np.array([*a, 1.0]), np.array([*b, 1.0]))
    px = np.broadcast_to(px, (size, size, 4)).astype(np.float32)
    img = bpy.data.images.new(name, size, size)
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def box_uv(bm, tile=TILE):
    """면마다 가장 큰 법선 축을 버리고 남은 두 좌표를 UV로 쓴다 (메시 좌표 기준, 미터/tile)."""
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            co = l.vert.co
            if ax == 2:
                u, v = co.x, co.y
            elif ax == 0:
                u, v = co.y * (1 if n.x > 0 else -1), co.z
            else:
                u, v = co.x * (-1 if n.y > 0 else 1), co.z
            l[uv].uv = (u / tile, v / tile)


def boxes_mesh(name, parts, bevel=0.012, tile=TILE):
    """[(x0,y0,z0,x1,y1,z1, 재질)] → 메시 하나. 모서리를 살짝 깎아 빛이 걸리게 한다."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    mats = []
    for x0, y0, z0, x1, y1, z1, m in parts:
        if m.name not in mats:
            mats.append(m.name)
        idx = mats.index(m.name)
        geo = bmesh.ops.create_cube(bm, size=1.0)
        for v in geo["verts"]:
            v.co = Vector((x0 + (v.co.x + 0.5) * (x1 - x0), y0 + (v.co.y + 0.5) * (y1 - y0), z0 + (v.co.z + 0.5) * (z1 - z0)))
        for f in {f for v in geo["verts"] for f in v.link_faces}:
            f.material_index = idx
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect="EDGES")
    bm.normal_update()
    box_uv(bm, tile)
    bm.to_mesh(me)
    bm.free()
    me.uv_layers[0].name = "UVMap"
    for n in mats:
        me.materials.append(bpy.data.materials[n])
    return me


def join_meshes(name, items):
    """[(메시, 4x4 행렬)] → 메시 하나. 재질 슬롯은 이름으로 합친다."""
    bm = bmesh.new()
    mats = []
    for me, m4 in items:
        remap = []
        for m in me.materials:
            if m.name not in mats:
                mats.append(m.name)
            remap.append(mats.index(m.name))
        start = len(bm.faces)
        tmp = me.copy()
        tmp.transform(m4)
        if tmp.uv_layers:  # 이름이 같아야 한 층으로 합쳐진다
            tmp.uv_layers[0].name = "UVMap"
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[start:]:
            f.material_index = remap[f.material_index] if remap else 0
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    # 둘째 UV 층은 웹에서 라이트맵 UV로 읽힌다. 소품이 딸고 온 여분 층은 지운다
    while len(out.uv_layers) > 1:
        out.uv_layers.remove(out.uv_layers[-1])
    for n in mats:
        out.materials.append(bpy.data.materials[n])
    return out


def text_mesh(name, body, font, height, depth, material, res=12):
    """돌출 글자 메시. 서 있는 글자: 글줄은 +X, 위는 +Z, 앞면은 -Y. 가운데 아래가 원점."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(os.path.join(FONTS, font), check_existing=True)
    cu.size = height
    cu.resolution_u = res  # 곡선을 나누는 수. 작은 글자는 낮춰 면을 줄인다
    cu.extrude = depth / 2
    cu.align_x = "CENTER"
    ob = bpy.data.objects.new(name + "_tmp", cu)
    scene.collection.objects.link(ob)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    me.name = name
    me.transform(Matrix.Translation((0, -depth / 2, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    me.materials.append(material)
    return me


def put(mesh, mat4, name, collection, props=None):
    ob = bpy.data.objects.new(name, mesh)
    ob.matrix_world = mat4
    collection.objects.link(ob)
    for k, v in (props or {}).items():
        ob[k] = v
    return ob


# ---- 때·얼룩 데칼: 알파가 있는 그림을 얇은 사각형에 입혀 표면 바로 위에 띄운다 ----
def _smooth(a, n):
    for _ in range(n):
        a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a


def decal_image(name, kind, size=512):
    """알파 무늬. streak: 위에서 흘러내린 물자국, dirt: 아래가 진한 먼지 띠, blob: 얼룩 한 점. 가로·세로로 이어진다(blob 제외)."""
    img = bpy.data.images.get(name)
    if img:
        return img
    rng = np.random.default_rng(len(name))
    v = np.linspace(0, 1, size)[:, None]  # 0 아래, 1 위
    fine = _smooth(rng.random((size, size)), 6)
    fine = (fine - fine.min()) / (fine.max() - fine.min())
    if kind == "streak":
        col = _smooth(rng.random((1, size)).repeat(4, 0), 5)[0:1]
        col = (col - col.min()) / (col.max() - col.min())
        length = 0.25 + 0.75 * _smooth(rng.random((1, size)).repeat(4, 0), 12)[0:1]
        a = np.clip((col - 0.45) * 3, 0, 1) * np.clip((v - (1 - length)) / length, 0, 1) ** 1.5 * (0.6 + 0.4 * fine)
    elif kind == "dirt":
        a = (1 - v) ** 2.2 * (0.35 + 0.65 * fine)
    else:
        y, x = np.mgrid[-1:1:size * 1j, -1:1:size * 1j]
        r = np.hypot(x, y) + (_smooth(rng.random((size, size)), 40) - 0.5) * 6
        a = np.clip((0.75 - r) * 4, 0, 1) * (0.7 + 0.3 * fine)
    px = np.ones((size, size, 4), np.float32)
    px[..., 3] = a
    img = bpy.data.images.new(name, size, size, alpha=True)
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def decal_mat(name, img, rgb, rough=0.9):
    """색은 단색, 모양은 그림의 알파. 웹은 extras.decal 메시를 그림자 없이 표면 위에 겹쳐 그린다."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = _bsdf(m)
    tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None) or nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    mix = next((n for n in nt.nodes if n.type == "MIX"), None)
    if not mix:
        _multiply(nt, tex.outputs["Color"], rgb, b)
    nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = rough
    m.blend_method = "BLEND"
    return m


def quads_mesh(name, quads, mat):
    """[(네 꼭짓점: 왼아래, 오른아래, 오른위, 왼위), (u 길이, v 길이)] → 메시 하나. UV는 0~u, 0~v."""
    verts, faces, uvs = [], [], []
    for pts, (u, v) in quads:
        k = len(verts)
        verts += pts
        faces.append((k, k + 1, k + 2, k + 3))
        uvs += [(0, 0), (u, 0), (u, v), (0, v)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    layer = me.uv_layers.new(name="UVMap")
    for i, uv in enumerate(uvs):
        layer.data[i].uv = uv
    me.materials.append(mat)
    return me


# ---- 여러 공간이 같이 쓰는 만들기 도구 ----
_STD = {
    "glass": lambda: simple_mat("mat_car_glass", (0.02, 0.03, 0.04), rough=0.05),
    "tire": lambda: simple_mat("mat_tire", (0.02, 0.02, 0.02), rough=0.9),
    "trim": lambda: simple_mat("mat_car_trim", (0.03, 0.03, 0.035), rough=0.6),
    "chrome": lambda: simple_mat("mat_chrome", (0.7, 0.7, 0.72), rough=0.2, metal=1.0),
    "head": lambda: simple_mat("mat_headlight", (1.0, 0.85, 0.6), rough=0.2, emit=4.0),
    "tail": lambda: simple_mat("mat_taillight", (1.0, 0.05, 0.03), rough=0.3, emit=2.0),
}


def std(name):
    """공용 재질. purge() 뒤에도 안전하게 부를 때마다 찾거나 만든다."""
    return _STD[name]()


def modified(me, kind, **kw):
    """모디파이어를 적용한 새 메시 (임시 오브젝트로 평가)."""
    ob = bpy.data.objects.new("tmp", me)
    scene.collection.objects.link(ob)
    mod = ob.modifiers.new("m", kind)
    for k, v in kw.items():
        setattr(mod, k, v)
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    return out


def ring(bm, r0, r1, z0, z1, mi, seg=48):
    """안쪽 반지름 r0, 바깥 r1인 고리 기둥 (r0=0이면 원기둥)."""
    def circle(r, z):
        return [bm.verts.new((math.cos(2 * math.pi * k / seg) * r, math.sin(2 * math.pi * k / seg) * r, z)) for k in range(seg)]
    loops = [circle(r1, z0), circle(r1, z1)] + ([circle(r0, z1), circle(r0, z0)] if r0 else [])
    for a, b in zip(loops, loops[1:]):
        for k in range(seg):
            f = bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
            f.material_index = mi
            f.smooth = abs(a[0].co.z - b[0].co.z) > 1e-6
    if not r0:
        bm.faces.new(loops[1]).material_index = mi


def shaped_box(bm, cuts, fn, mat_fn):
    """잘게 나눈 정육면체의 점을 fn(u,v,w)(각 -1..1)로 옮긴다. mat_fn(면 중심 u,v,w, 법선) → 재질 번호."""
    geo = bmesh.ops.create_cube(bm, size=2.0)
    edges = list({e for v in geo["verts"] for e in v.link_edges})
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=cuts, use_grid_fill=True)
    verts = [v for v in bm.verts if not v.tag]
    faces = [f for f in bm.faces if not f.tag]
    for f in faces:
        c = f.calc_center_median()
        f.material_index = mat_fn(c.x, c.y, c.z, f.normal.copy())
        f.tag = True
    for v in verts:
        v.co = Vector(fn(v.co.x, v.co.y, v.co.z))
        v.tag = True


def wheel(bm, x, y, r, w, mats):
    for rad, half, mi in ((r, w / 2, mats[0]), (r * 0.62, w / 2 + 0.012, mats[1])):
        geo = bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=rad, radius2=rad, depth=half * 2, matrix=Matrix.Translation((x, y, r)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
        for f in {f for v in geo["verts"] for f in v.link_faces}:
            f.material_index = mi
            f.tag = True
        for v in geo["verts"]:
            v.tag = True


def car_mesh(name, paint, L=4.5, W=1.78, H=1.42, taxi=False):
    """평범한 세단. 앞이 +X. 차체와 지붕을 따로 빚어 서브디비전으로 둥글린다."""
    mats = [paint, std("glass"), std("trim"), std("tire"), std("chrome"), std("head"), std("tail")]
    belt = 0.86  # 유리가 시작하는 높이

    def body(u, v, w):
        x = u * L / 2
        y = v * W / 2 * (1 - 0.1 * abs(u) ** 3) * (1 - 0.04 * max(w, 0))
        z = 0.25 + (w + 1) / 2 * (belt - 0.25)
        if w > 0.5:
            z -= 0.07 * u * u + (0.06 if u > 0.55 else 0.0)  # 보닛이 트렁크보다 낮다
        return x, y, z

    def body_mat(u, v, w, n):
        if w < -0.55:
            return 2  # 아래 띠(범퍼·사이드실)
        return 0

    def cabin(u, v, w):
        t = (w + 1) / 2
        x = -0.25 + u * 1.25 + (-0.5 * u * t if u > 0 else -0.28 * u * t)  # 앞유리·뒷유리 기울기
        y = v * W / 2 * (0.93 - 0.16 * t)
        z = belt - 0.04 + t * (H - belt + 0.04)
        return x, y, z

    def cabin_mat(u, v, w, n):
        return 1 if abs(n.z) < 0.5 and -0.6 < w < 0.75 else 0

    bm = bmesh.new()
    shaped_box(bm, 3, body, body_mat)
    shaped_box(bm, 2, cabin, cabin_mat)
    tmp = bpy.data.meshes.new("tmp_car")
    bm.to_mesh(tmp)
    bm.free()
    smooth = modified(tmp, "SUBSURF", levels=2)
    bpy.data.meshes.remove(tmp)
    bm = bmesh.new()
    bm.from_mesh(smooth)
    bpy.data.meshes.remove(smooth)
    for f in bm.faces:
        f.smooth = True
        f.tag = True
    for v in bm.verts:
        v.tag = True
    for sx in (-1, 1):
        for sy in (-1, 1):
            wheel(bm, sx * L * 0.3, sy * (W / 2 - 0.1), 0.32, 0.22, (3, 4))
    bm.to_mesh(tmp := bpy.data.meshes.new(name + "_body"))
    bm.free()
    for m in mats:
        tmp.materials.append(m)
    # 등, 번호판, 택시 표시등은 작은 상자로
    small = []
    for sy in (-1, 1):
        small.append((L / 2 - 0.1, sy * 0.62 - 0.14, 0.6, L / 2 - 0.02, sy * 0.62 + 0.14, 0.7, std("head")))
        small.append((-L / 2 + 0.03, sy * 0.6 - 0.16, 0.66, -L / 2 + 0.1, sy * 0.6 + 0.16, 0.76, std("tail")))
    small.append((-L / 2 + 0.01, -0.26, 0.42, -L / 2 + 0.04, 0.26, 0.54, std("chrome")))
    small.append((L / 2 - 0.05, -0.26, 0.36, L / 2 - 0.01, 0.26, 0.48, std("chrome")))
    if taxi:
        small.append((-0.42, -0.22, H - 0.02, -0.12, 0.22, H + 0.14, simple_mat("mat_taxi_sign", (1.0, 0.85, 0.35), rough=0.4, emit=2.0)))
    extra = boxes_mesh(name + "_extra", small, bevel=0.01)
    out = join_meshes(name, [(tmp, Matrix()), (extra, Matrix())])
    bpy.data.meshes.remove(tmp)
    bpy.data.meshes.remove(extra)
    return out


def leaf_mat():
    """잎 재질. 색은 버텍스 컬러에서 온다 (glTF COLOR_0). 양면."""
    m = bpy.data.materials.get("mat_palm_leaf2") or bpy.data.materials.new("mat_palm_leaf2")
    m.use_nodes = True
    m.use_backface_culling = False
    b = _bsdf(m)
    b.inputs["Roughness"].default_value = 0.55
    if not b.inputs["Base Color"].links:
        ca = m.node_tree.nodes.new("ShaderNodeVertexColor")
        ca.layer_name = "Color"
        m.node_tree.links.new(ca.outputs["Color"], b.inputs["Base Color"])
    return m


def palm_mesh(name, seed, height, radius=0.3, fronds=30):
    """대추야자 꼴. 줄기는 마디가 있는 굽은 원통, 잎은 잎줄기 양옆에 실제 잔잎을 단다(알파 카드 없음)."""
    r = random.Random(seed)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    col = bm.loops.layers.color.new("Color")
    bend = (r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6))
    SEG, RINGS = 12, int(height / 0.22)

    def axis(t):
        return Vector((bend[0] * t * t, bend[1] * t * t, height * t))

    rings = []
    for i in range(RINGS + 1):
        t = i / RINGS
        rad = (radius - radius / 3 * t + 0.12 * max(0, 1 - t * 8) ** 2) * (1.0 + (0.035 if i % 2 else 0.0))
        c = axis(t)
        rings.append([bm.verts.new(c + Vector((math.cos(a) * rad, math.sin(a) * rad, 0))) for a in (2 * math.pi * k / SEG for k in range(SEG))])
    for i in range(RINGS):
        for k in range(SEG):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % SEG], rings[i + 1][(k + 1) % SEG], rings[i + 1][k]))
            f.smooth = True
            for l, (du, dv) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                l[uv].uv = ((k + du) / SEG * 1.0, (i + dv) * 0.22 / 1.3)
                l[col] = (1, 1, 1, 1)
    top = axis(1.0)
    # 잎: 어린 잎은 위로, 늙은 잎은 처진다
    N = fronds
    for j in range(N):
        age = j / (N - 1)
        az = j * 2.39996 + r.uniform(-0.2, 0.2)
        elev = math.radians(75 - 115 * age + r.uniform(-8, 8))
        length = r.uniform(3.0, 3.9) * (0.75 if age > 0.9 else 1.0)
        droop = math.radians(55 + 40 * age)
        dead = age > 0.93
        green = (0.2, 0.06, 0.02) if dead else (0.05 + 0.03 * r.random(), 0.16 + 0.08 * r.random(), 0.035)
        h = Vector((math.cos(az), math.sin(az), 0))
        side = Vector((-h.y, h.x, 0))
        pts, p = [], top + Vector((0, 0, 0.1))
        STEPS = 22
        for s in range(STEPS + 1):
            t = s / STEPS
            a = elev - droop * t ** 1.6
            pts.append((p.copy(), a))
            p = p + (h * math.cos(a) + Vector((0, 0, math.sin(a)))) * (length / STEPS)
        prev = None
        for s, (q, a) in enumerate(pts):  # 잎줄기: 얇은 띠
            wv = 0.035 * (1 - s / STEPS) + 0.006
            cur = (bm.verts.new(q - side * wv), bm.verts.new(q + side * wv))
            if prev:
                f = bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
                f.material_index = 1
                for l in f.loops:
                    l[col] = (*[c * 0.6 for c in green], 1)
            prev = cur
        for s in range(1, STEPS):  # 잔잎
            t = s / STEPS
            q, a = pts[s]
            fwd = h * math.cos(a) + Vector((0, 0, math.sin(a)))
            ll = (0.25 + 0.75 * math.sin(math.pi * min(1, t * 1.15)) ** 0.7) * 0.85
            for sg in (-1, 1):
                for off in (0.0, 0.5):  # 한 마디에 둘씩 촘촘히
                    base = q + fwd * (length / STEPS) * off
                    d = (side * sg * 0.8 + fwd * 0.55 + Vector((0, 0, -0.35 - 0.3 * age))).normalized()
                    tip = base + d * ll * r.uniform(0.85, 1.1)
                    wv = fwd * 0.035
                    f = bm.faces.new((bm.verts.new(base - wv), bm.verts.new(base + wv), bm.verts.new(tip)))
                    f.material_index = 1
                    shade = r.uniform(0.8, 1.15)
                    for l, k in zip(f.loops, (0.75, 0.75, 1.25)):
                        l[col] = (*[min(1, c * shade * k) for c in green], 1)
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.materials.append(tex_mat("mat_palm_bark", "palm_tree_bark"))
    me.materials.append(leaf_mat())
    return me
