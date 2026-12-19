"""
enclose.py → 라이트맵 → 내보내기를 한 번에 돌린다. 굽기가 길어 타이머로 돌리고 로그를 남긴다.
  exec(open(이 파일).read(), {"SPACE": "plaza"})   # 또는 "plaza-ref"
로그: assets-src/lightmap/<SPACE>_enclose.log (끝나면 ALLDONE)
"""

import contextlib
import logging
import traceback

import bpy

SPACE = globals().get("SPACE", "plaza")
BAKE = r"C:\Users\user\Documents\GitHub\eene-city\scripts\bake"
LOG = rf"C:\Users\user\Documents\GitHub\eene-city\assets-src\lightmap\{SPACE}_enclose.log"
ENCLOSE = {
    # 광장: 해가 남동쪽 바다 위에 낮게 떠 있어 그쪽 곶은 낮춘다
    "plaza": {
        "flat": [(-34, -41, 34, 36), (-56, -41, 62, -17)],
        "keep": (-70, -45, 76, 53),
        "sea_y": -41,
        "portals": [("x", -56, -31, -19, -1), ("x", 62, -31, -19, 1)],
        "sun": (0.779, -0.603),
    },
    # 레퍼런스: 대로, 원형 교차로, 해안도로만 남긴다. 한낮이라 해 쪽을 낮출 필요가 없다
    "plaza-ref": {
        "flat": [(-12, -61, 12, 30), (-36, 30, 36, 52), (-18.3, 52, 18.3, 58), (-36, -61, 36, -40), (12, -8, 22, 13)],
        "keep": (-50, -65, 50, 84),
        "sea_y": -61,
        "portals": [("x", -36, 30, 50, -1), ("x", 36, 30, 50, 1), ("x", -36, -52, -40, -1), ("x", 36, -52, -40, 1)],
        "rock": ("cliff_side", (0.9, 0.8, 0.7), 8.0),
        "rise": 30.0,
    },
}
LIGHTMAP = {
    "plaza": {},
    "plaza-ref": {
        "name": "plaza-ref",
        "collections": ("ground", "plaza", "buildings", "interiors"),
        "skip": ("sea", "desert", "fur_"),
        "sky_strength": 1.0,
        "sky_mean": 0.12,
        "size": 4096,
        "samples": 96,
    },
}


def run():
    logging.disable(logging.CRITICAL)
    with open(LOG, "w", encoding="utf-8") as f, contextlib.redirect_stdout(f):
        try:
            for name, g in (
                ("enclose.py", {"CFG": ENCLOSE[SPACE]}),
                ("plaza_lightmap.py", {"CFG": LIGHTMAP[SPACE]}),
                ("export.py", {"SPACE": SPACE}),
            ):
                exec(open(rf"{BAKE}\{name}", encoding="utf-8").read(), dict(g))
                f.flush()
            bpy.ops.wm.save_mainfile()
            print("ALLDONE")
        except Exception:
            print(traceback.format_exc())
    return None


bpy.app.timers.register(run, first_interval=0.5)
