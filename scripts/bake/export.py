"""
씬을 glb로 내보낸다. Blender에서 SPACE 전역을 정하고 실행한다 (기본 plaza).
  exec(open(이 파일).read(), {"SPACE": "plaza-ref"})
조명·카메라는 빼고 씬에 놓인 메시만 고른다.
"""

import os

import bpy

SPACE = globals().get("SPACE", "plaza")
ROOT = r"C:\Users\user\Documents\GitHub\eene-city\assets-src"
SKIP = ("light",)

bpy.ops.object.select_all(action="DESELECT")
for o in bpy.context.scene.objects:
    if o.type == "MESH" and not any(c.name in SKIP for c in o.users_collection):
        o.select_set(True)
out = os.path.join(ROOT, "glb", SPACE, f"{SPACE}.glb")
bpy.ops.export_scene.gltf(
    filepath=out,
    export_format="GLB",
    use_selection=True,
    export_extras=True,
    export_cameras=False,
    export_lights=False,
    export_apply=True,
)
print("export:", out, round(os.path.getsize(out) / 1e6, 1), "MB")
