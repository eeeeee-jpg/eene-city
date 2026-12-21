"""
감쓰(감정 쓰레기통) 캐릭터를 길거리에 세운다. 모양은 앱 아이콘을 따른다:
파란 플라스틱 통, 흰 뚜껑 테, 파란 여닫이, 위에 눈알 둘.
  exec(open(이 파일).read(), {"AT": (x, y), "ROT": 도})   # Blender 좌표, 정면은 ROT=0일 때 -Y
다시 실행하면 지우고 새로 만든다. 예전 쓰레기통의 object 표시는 감쓰로 옮긴다.
"""

import math

import bmesh
import bpy
from mathutils import Matrix, Vector

AT = globals().get("AT", (0, 0))
ROT = globals().get("ROT", 0)
Z0 = globals().get("Z0", 0.15)  # 보도 높이
S = 1.15  # 실물 통보다 조금 크게. 멀리서도 캐릭터로 읽히게


def mat(name, color, rough):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    return m


MATS = [
    mat("gamss_blue", (0.012, 0.16, 0.78), 0.38),
    mat("gamss_white", (0.86, 0.86, 0.84), 0.42),
    mat("gamss_eye", (0.9, 0.9, 0.9), 0.12),
    mat("gamss_pupil", (0.004, 0.004, 0.004), 0.08),
]
BLUE, WHITE, EYE, PUPIL = range(4)

bm = bmesh.new()


def ring(w, d, z, r, seg=5):
    """둥근 모서리 사각형 한 바퀴"""
    vs = []
    for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            vs.append(bm.verts.new((cx * (w / 2 - r) + r * math.cos(a), cy * (d / 2 - r) + r * math.sin(a), z)))
    return vs


def loft(rings, mi):
    """rings: (폭, 깊이, 높이, 모서리 반지름). 위아래를 막은 통"""
    loops = [ring(*r) for r in rings]
    faces = [bm.faces.new(list(reversed(loops[0]))), bm.faces.new(loops[-1])]
    for a, b in zip(loops, loops[1:]):
        n = len(a)
        faces += [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
    for f in faces:
        f.material_index = mi
        f.smooth = True


def part(mi, matrix, make):
    """make()가 만든 면에 재질과 변환을 준다"""
    before = set(bm.verts)
    make()
    new = [v for v in bm.verts if v not in before]
    bmesh.ops.transform(bm, matrix=matrix, verts=new)
    for f in {f for v in new for f in v.link_faces}:
        f.material_index = mi
        f.smooth = True


def box(w, d, h):
    return lambda: bmesh.ops.scale(
        bm, vec=(w, d, h), verts=bmesh.ops.create_cube(bm, size=1)["verts"]
    )


def ball(r):
    return lambda: bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=r)


def cap(r, deg):
    """공의 +Z 꼭대기 둘레만 남긴 조각. 눈알 겉에 붙는 눈동자"""

    def make():
        vs = bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=32, radius=r)["verts"]
        far = [v for v in vs if v.co.z < r * math.cos(math.radians(deg)) - 1e-5]
        bmesh.ops.delete(bm, geom=far, context="VERTS")

    return make


# 몸통: 위로 갈수록 넓어진다
BW, BD, TW, TD, H = 0.36, 0.3, 0.46, 0.4, 0.62
loft([(BW - 0.02, BD - 0.02, 0.02, 0.04), (BW, BD, 0.04, 0.05), (TW, TD, H, 0.06)], BLUE)
for sx in (-1, 1):  # 발
    for sy in (-1, 1):
        part(BLUE, Matrix.Translation((sx * 0.13, sy * 0.1, 0.012)), box(0.05, 0.05, 0.024))

# 세로 골: 네 면에 볼록한 줄
for turn, wide, b_half, t_half in ((0, BW, BD / 2, TD / 2), (90, BD, BW / 2, TW / 2), (180, BW, BD / 2, TD / 2), (270, BD, BW / 2, TW / 2)):
    lean = math.atan2(t_half - b_half, H - 0.04)
    for i in range(5):
        x = (i - 2) * (wide - 0.12) / 4
        m = (
            Matrix.Rotation(math.radians(turn), 4, "Z")
            @ Matrix.Translation((x, -(b_half + t_half) / 2 + 0.006, 0.3))
            @ Matrix.Rotation(lean, 4, "X")
        )
        part(BLUE, m, box(0.016, 0.012, 0.4))

# 뚜껑: 흰 테와 위로 좁아지는 덮개
loft([(0.5, 0.44, H - 0.01, 0.06), (0.52, 0.46, H + 0.02, 0.07), (0.52, 0.46, H + 0.07, 0.07), (0.5, 0.44, H + 0.09, 0.07)], WHITE)
HOOD0, HOOD1 = H + 0.08, H + 0.3
loft([(0.46, 0.4, HOOD0, 0.07), (0.4, 0.3, HOOD1 - 0.03, 0.08), (0.36, 0.26, HOOD1, 0.08)], WHITE)
# 여닫이: 앞 경사면과 윗면의 파란 판
slope = math.atan2(0.05, HOOD1 - 0.03 - HOOD0)
part(
    BLUE,
    Matrix.Translation((0, -0.176, (HOOD0 + HOOD1) / 2 - 0.01)) @ Matrix.Rotation(-slope, 4, "X"),
    box(0.34, 0.012, 0.17),
)
part(BLUE, Matrix.Translation((0, 0, HOOD1)), box(0.26, 0.17, 0.012))

# 눈알: 덮개 위에 얹힌 흰 공과 아래를 보는 검은 눈동자
for sx in (-1, 1):
    c = Vector((sx * 0.125, -0.03, HOOD1 + 0.085))
    part(EYE, Matrix.Translation(c), ball(0.1))
    gaze = Vector((0, 0, 1)).rotation_difference(Vector((-sx * 0.12, -0.95, -0.22))).to_matrix().to_4x4()
    part(PUPIL, Matrix.Translation(c) @ gaze, cap(0.1015, 39.4))

bmesh.ops.scale(bm, vec=(S, S, S), verts=bm.verts)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

old = bpy.data.objects.get("gamss")
if old:
    bpy.data.objects.remove(old, do_unlink=True)
for o in bpy.context.scene.objects:  # 표시는 하나만
    if o.get("object") == "trashcan":
        del o["object"]
mesh = bpy.data.meshes.new("gamss")
bm.to_mesh(mesh)
bm.free()
for m in MATS:
    mesh.materials.append(m)
obj = bpy.data.objects.new("gamss", mesh)
obj.location = (*AT, Z0)
obj.rotation_euler.z = math.radians(ROT)
obj["object"] = "trashcan"
bpy.data.collections["props"].objects.link(obj)
print("gamss:", [round(v, 2) for v in obj.location], [round(d, 2) for d in obj.dimensions])
