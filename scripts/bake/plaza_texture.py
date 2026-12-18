"""
광장 그레이박스에 텍스처를 입힌다. plaza_graybox.py 다음에 실행한다.

- UV: 월드 좌표 박스 투영. 텍스처 한 장이 TILE 미터를 덮는다.
  1K 텍스처를 2m에 깔면 512 px/m (docs/style-bible.md 텍셀 밀도)
- 재질: assets-src/textures/ 의 Poly Haven 세트 (색, 노멀, ARM)
  ARM은 AO·러프니스·메탈 순이라 glTF의 ORM 배치와 같다. G→러프니스, B→메탈
- 파스텔 외벽은 회색 플래스터 텍스처에 벽 색을 곱한다. glTF에서 baseColorFactor가 된다
"""

import os

import bpy

TILE = 2.0  # m
TEX = r"C:\Users\user\Documents\GitHub\eene-city\assets-src\textures"

# 재질 이름 → (텍스처 세트, 곱할 색 또는 None)
ASSIGN = {
    "mat_asphalt": ("asphalt_01", None),
    "mat_pavement": ("pavement_02", None),
    "mat_concrete": ("concrete_floor_worn_001", None),
    "mat_wall_white": ("grey_plaster", (1.0, 0.98, 0.94)),
    "mat_wall_pink": ("grey_plaster", (1.0, 0.62, 0.62)),
    "mat_wall_mint": ("grey_plaster", (0.62, 0.92, 0.8)),
    "mat_wall_yellow": ("grey_plaster", (1.0, 0.88, 0.5)),
    "mat_wall_blue": ("grey_plaster", (0.62, 0.78, 1.0)),
    "mat_wall_red": ("red_brick", None),
}
# 텍스처를 입히는 오브젝트가 있는 컬렉션. 창문·전광판·소품은 자기 UV를 쓴다
COLLECTIONS = ("ground", "buildings")


def image(set_name, kind, data):
    path = os.path.join(TEX, set_name, f"{set_name}_{kind}_2k.jpg")
    img = bpy.data.images.load(path, check_existing=True)
    if data:
        img.colorspace_settings.is_data = True
    return img


def world_box_uv(ob):
    """면마다 가장 큰 법선 축을 버리고 나머지 두 월드 좌표를 UV로 쓴다."""
    me = ob.data
    uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    mw = ob.matrix_world
    nm = mw.to_3x3().inverted().transposed()
    for poly in me.polygons:
        n = (nm @ poly.normal).normalized()
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = mw @ me.vertices[me.loops[li].vertex_index].co
            if ax == 2:  # 바닥·지붕
                u, v = co.x, co.y
            elif ax == 0:  # 동서를 보는 벽
                u, v = co.y * (1 if n.x > 0 else -1), co.z
            else:  # 남북을 보는 벽
                u, v = co.x * (-1 if n.y > 0 else 1), co.z
            uv.data[li].uv = (u / TILE, v / TILE)


def textured(mat_name, set_name, tint):
    m = bpy.data.materials[mat_name]
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    for n in [n for n in nt.nodes if n.type in {"TEX_IMAGE", "NORMAL_MAP", "SEPARATE_COLOR", "MIX"}]:
        nt.nodes.remove(n)

    col = nt.nodes.new("ShaderNodeTexImage")
    col.image = image(set_name, "diff", False)
    if tint:
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.inputs["B"].default_value = (*tint, 1)
        nt.links.new(col.outputs["Color"], mix.inputs["A"])
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    else:
        nt.links.new(col.outputs["Color"], bsdf.inputs["Base Color"])

    arm = nt.nodes.new("ShaderNodeTexImage")
    arm.image = image(set_name, "arm", True)
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(arm.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])

    nor = nt.nodes.new("ShaderNodeTexImage")
    nor.image = image(set_name, "nor_gl", True)
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nor.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])


for name in COLLECTIONS:
    for ob in bpy.data.collections[name].objects:
        if ob.type == "MESH":
            world_box_uv(ob)
for mat_name, (set_name, tint) in ASSIGN.items():
    textured(mat_name, set_name, tint)

print("textured", len(ASSIGN), "materials")
