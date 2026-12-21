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
    # 광장: compact.py 로 좁힌 뒤의 값. 해가 남동쪽 바다 위에 낮게 떠 있어 그쪽 곶은 낮춘다
    "plaza": {
        "flat": [(-22, -41, 22, 24), (-40, -41, 46, -18)],
        "keep": (-54, -45, 60, 42),
        "sea_y": -41,
        "portals": [("x", -40, -31, -19, -1), ("x", 46, -31, -19, 1)],
        "sun": (0.779, -0.603),
    },
    # 레퍼런스: 대로, 미술관 앞, 해안도로만 남긴다 (compact.py 로 좁힌 뒤의 값). 한낮이라 해 쪽을 낮출 필요가 없다
    "plaza-ref": {
        # 뒤의 다섯 칸: 건물 사이와 옆을 막던 옹벽 턱을 없앴다 (plazaref_entry.py 의 LEDGES 와 같다)
        "flat": [(-12, -61, 12, 28), (-18.3, 22.9, 18.3, 28), (-36, -61, 36, -40), (12, -14, 22, 7)]
        + [(12, -40, 33, -36), (-33, -40, -12, -32), (-30, -14, -12, -10), (-30, 4, -12, 8), (22, -14, 32, 7)],
        "keep": (-50, -65, 50, 55),
        "sea_y": -61,
        "portals": [("x", -36, -52, -40, -1), ("x", 36, -52, -40, 1)],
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
