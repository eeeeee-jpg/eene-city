"""광장 배치 값. plaza_real.py와 plaza_dress.py가 같이 읽는다. 단위 미터, Blender 좌표(남쪽 -Y가 바다)."""

CURB = 0.15
MOD = 3.0  # 모듈 폭·높이
PLINTH = 1.0  # 1층 기단. 1층 높이 = PLINTH + MOD
GROUND = PLINTH + MOD

# (이름, 공간 id, 광장을 보는 면, x0, y0, x1, y1, 층수, 벽 색, 창 종류). 변 길이는 3의 배수
BUILDINGS = [
    ("bld_cafe", "cafe", "x+", -49, -17, -34, -2, 2, "pink", "large"),
    ("bld_senior", "senior-center", "x+", -46, 8, -34, 20, 2, "mint", "double"),
    ("bld_court", "court", "x-", 34, -11, 55, 10, 3, "cream", "large"),
    ("bld_cinema", "cinema", "x-", 34, 16, 49, 31, 3, "terra", "small"),
    ("bld_museum", "museum", "y-", -13.5, 36, 13.5, 51, 2, "cream", "large"),
    ("bld_company", "company", "y-", -40, 36, -22, 51, 4, "ochre", "double"),
    ("bld_filler_n1", "", "y-", 22, 36, 40, 51, 3, "blue", "small"),
    ("bld_filler_n2", "", "y-", -36, 62, -12, 77, 5, "cream", "double"),
    ("bld_filler_n3", "", "y-", -4, 64, 17, 79, 4, "pink", "large"),
    ("bld_filler_n4", "", "y-", 26, 60, 47, 75, 5, "ochre", "small"),
    ("bld_filler_w", "", "x+", -65, 30, -50, 45, 3, "ochre", "large"),
    ("bld_filler_e", "", "x-", 58, 26, 73, 41, 4, "mint", "double"),
]
