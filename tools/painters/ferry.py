"""7. 나루터 (#157에서 새로 그림 — docs/design.md "배경 화풍 기준", 붓 tools/painters/_brush.py).

느낄 것: 시간을 알 수 없는 곳. 안개가 걷히면 흰 백합 꽃밭(집 식탁의 그 꽃, #136)과 작은 나루터, 나룻배 한 척.
빛은 강 건너 오른쪽 낮은 곳에서 오는 흰 금빛 하나 — 꽃잎 가장자리·뱃전·물비늘이 그 빛을 받는다. 그늘은 어둡지 않고
옅은 하늘색(다른 장소와 반대로, 아래로 가도 어두워지지 않는다).
명암 세 단: 강 건너와 빛 길은 거의 흰색, 물과 꽃밭은 옅은 중간, 나룻배·데크·버드나무 줄기와 맨 앞 꽃은 따뜻하게 진하다.
장면마다 시선 한 곳:
- 7-1 꽃밭: 늙은 버드나무 아래로 빛을 머금은 백합이 길을 따라 핀다.
- 7-3 할아버지: 나룻배와 뱃머리 등불(할아버지가 그 옆에 선다). 배 뒤 물에 빛 길이 모인다.
- 7-4~7-7: 데크가 빛 속으로 뻗고, 강 건너가 하얗게 지워진다(배가 들어갈 곳).

게임과 맞춘 것(바꾸면 장소 씬 부품도 같이):
- 나루터 데크: dock_x = 7-3 - 260 (960)부터 오른쪽, 땅 y 792. 그 왼쪽이 꽃밭과 길. Gate_7-3(1050)은 데크 위.
- 나룻배: bx = 7-3 + 260 (1480) 가운데, 데크 뒤 물 위(뱃바닥 y 790). 할아버지 Grandpa_7-3(1380)이 그 옆에 선다.
- FerryCall_7-3(930)의 안개 위 높이 표시가 뜨는 자리(하늘 y 500~700)는 비워 둔다(조용한 하늘).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import placeholder_art as pa  # noqa: E402
import _brush as br  # noqa: E402
from _brush import col, mix, smooth  # noqa: E402

H = pa.H

LIGHT = col(255, 248, 228)      # 화면을 채우는 빛
LIGHT_GOLD = col(255, 228, 176)
HAZE = col(238, 240, 236)       # 먼 층이 녹는 빛 안개
SHADE = col(170, 186, 204)      # 그늘(옅은 하늘색)
PETAL = col(252, 250, 244)
PETAL_SHADE = col(206, 214, 222)
LEAF = col(112, 140, 96)
WOOD = col(150, 108, 74)
WOOD_LIT = col(238, 206, 150)

FOG = {"horizon": 0.86, "far": 0.7, "hills": 0.52, "mid": 0.3, "near": 0.16, "ground": 0.04, "props": 0.0, "front": 0.0}
SUN_WORLD_X = 3300.0            # 빛이 오는 곳(세계 x). 강 건너 오른쪽 낮은 곳.


def lx(world_x: float, layer: str) -> float:
    return pa.layer_x(world_x, layer)


def fogged(c, layer: str):
    return mix(c, HAZE, FOG[layer])


def mist_band(cv: br.Canvas, y: float, h: float, alpha: float, seed: int, color=None, x0=-200.0, x1=None):
    rng = br.rng_for("mist", seed)
    shapes = []
    x = x0
    end = cv.w + 200 if x1 is None else x1
    while x < end:
        w = rng.uniform(300, 900)
        shapes.append(br.blob(x + w / 2, y + rng.uniform(-h * 0.3, h * 0.3), w * 0.6, h * rng.uniform(0.4, 0.8), rng.randint(0, 9999), 0.2))
        x += w * rng.uniform(0.5, 0.9)
    cv.fill(shapes, LIGHT if color is None else color, alpha, blur=h * 0.5)


class Lilies:
    """백합 여러 포기를 모았다가 한 번에 칠한다(줄기·잎 → 뒤 꽃잎 → 앞 꽃잎 → 수술)."""

    def __init__(self):
        self.stems, self.leaves, self.back, self.front, self.hearts, self.buds = [], [], [], [], [], []

    def plant(self, rng, x: float, base: float, h: float, flowers: int = 1, lean: float = 0.0):
        top = (x + lean, base - h)
        self.stems.append(br.tapered([(x, base), (x + lean * 0.4, base - h * 0.55), top], max(2.0, h * 0.03), max(1.0, h * 0.014)))
        for k in range(rng.randint(3, 6)):  # 가늘고 긴 잎: 줄기에서 비스듬히
            t = rng.uniform(0.15, 0.75)
            px, py = x + lean * 0.4 * t, base - h * t
            ang = math.radians(rng.choice([-1, 1]) * rng.uniform(30, 70) - 90)
            self.leaves.append(br.leaf(px, py, h * rng.uniform(0.22, 0.34), ang, 0.18))
        for f in range(flowers):
            fx = top[0] + (f - (flowers - 1) / 2) * h * 0.22 + rng.uniform(-4, 4)
            fy = top[1] + f * h * 0.08
            if f:
                self.stems.append(br.tapered([(x + lean * 0.5, base - h * 0.8), (fx, fy)], max(1.5, h * 0.016), 1.0))
            if rng.random() < 0.18 and flowers > 1:
                self.buds.append(br.leaf(fx, fy, h * 0.16, math.radians(-80 + rng.uniform(-15, 15)), 0.32))
                continue
            self.flower(rng, fx, fy, h * rng.uniform(0.13, 0.18), math.radians(rng.uniform(-25, 25)))

    def flower(self, rng, x: float, y: float, r: float, tilt: float):
        """옆에서 본 나팔꼴: 뒤 꽃잎 셋(그늘), 앞 꽃잎 셋(흰빛). 꽃잎 끝이 바깥으로 젖혀진다."""
        up = -math.pi / 2 + tilt
        for k, spread in enumerate((-0.95, 0.0, 0.95)):
            a = up + spread * 0.9 + 0.35
            self.back.append(br.leaf(x, y, r * 1.05, a, 0.3))
        for spread in (-1.05, 0.0, 1.05):
            a = up + spread * 0.85
            self.front.append(br.leaf(x, y, r * 1.15, a, 0.34))
            tx, ty = x + math.cos(a) * r * 1.1, y + math.sin(a) * r * 1.1
            self.front.append(br.leaf(tx, ty, r * 0.32, a + (0.9 if spread >= 0 else -0.9), 0.4))  # 젖혀진 끝
        for k in range(4):
            a = up + (k - 1.5) * 0.18
            ex, ey = x + math.cos(a) * r * 0.85, y + math.sin(a) * r * 0.85
            self.hearts.append(br.tapered([(x, y), (ex, ey)], max(1.0, r * 0.05), 0.6))
            self.hearts.append(br.blob(ex, ey, r * 0.07, r * 0.05, int(ex * 3 + ey) % 997, 0.05, 10))

    def paint(self, cv: br.Canvas, layer: str, dark: float = 0.0, alpha: float = 1.0, blur: float = 0.0):
        """dark: 0 = 빛 속, 1 = 진하게(맨 앞). 빛은 오른쪽 아래(물 쪽)에서 와 꽃잎 오른쪽 가장자리가 밝다."""
        sun = lx(SUN_WORLD_X, layer)

        def petal(base_c, lit_amt):
            def f(xx, yy, a):
                n = br.noise2(xx, yy, 6, 6, 11, 2)
                toward = smooth(-600, 600, sun - xx) * lit_amt * (0.6 + 0.4 * n)
                c = mix(base_c, LIGHT, toward[..., None])
                c = mix(c, col(120, 130, 150), dark * 0.35)
                return fogged(c, layer)
            return f
        leafc = fogged(mix(LEAF, col(60, 80, 66), dark), layer)
        cv.fill(self.stems + self.leaves, leafc, alpha, blur)
        cv.fill(self.back, petal(PETAL_SHADE, 0.3), alpha, blur)
        cv.fill(self.buds, petal(mix(PETAL_SHADE, col(200, 220, 170), 0.4), 0.3), alpha, blur)
        cv.fill(self.front, petal(PETAL, 0.6), alpha, blur)
        cv.fill(self.hearts, fogged(mix(col(214, 168, 70), col(150, 110, 60), dark), layer), alpha, blur)


def glitter(cv: br.Canvas, rng, cx: float, y0: float, y1: float, spread: float, n: int, alpha: float):
    """물비늘: 빛 아래 물에 짧은 가로 반짝임. 가까울수록(아래) 넓게 퍼진다."""
    marks = []
    for _ in range(n):
        y = rng.uniform(y0, y1)
        t = (y - y0) / max(y1 - y0, 1)
        x = rng.gauss(cx, spread * (0.3 + t))
        ln = rng.uniform(6, 30) * (0.5 + t)
        marks.append(br.tapered([(x - ln, y), (x + ln, y + rng.uniform(-0.5, 0.5))], 1.4 + t * 1.6, 0.6))
    cv.fill(marks, LIGHT, alpha)


def paint(width: float, markers: dict[str, float]) -> dict[str, pa.Layer]:
    mk = markers.get
    layers: dict[str, pa.Layer] = {}
    x73 = mk("7-3", 1220)
    dock_x = x73 - 260
    bx = x73 + 260

    # ---------------------------------------------------------------- 하늘: 빛이 가득 찬 흰 금빛
    w = pa.layer_width(width, "sky")
    cv = br.Canvas(w, "sky")
    rng = br.rng_for("ferry", "sky")
    sx = lx(SUN_WORLD_X, "sky")
    cv.gradient_rect(-10, -10, w + 10, H + 10, [
        (0.0, col(196, 210, 226)), (0.3, col(226, 230, 232)), (0.5, col(246, 242, 230)),
        (0.62, col(255, 244, 222)), (0.7, col(255, 238, 206)), (1.0, col(244, 236, 220)),
    ])
    cv.fill([br.blob(sx, 640, 1100, 420, 3, 0.1)], LIGHT, 0.7, blur=200)
    cv.fill([br.blob(sx, 650, 360, 140, 4, 0.1)], col(255, 252, 240), 0.9, blur=70)
    cv.fill([br.blob(sx, 660, 700, 90, 5, 0.1)], LIGHT_GOLD, 0.55, blur=60)
    cv.fill([br.blob(sx, 652, 70, 60, 6, 0.05, 48)], col(255, 255, 250), 1.0, blur=18)
    rays = []
    for k in range(9):  # 빛살: 넓고 아주 옅게
        a = math.radians(196 + k * 17 + rng.uniform(-4, 4))
        a2 = a + math.radians(rng.uniform(3, 6))
        ln = rng.uniform(1200, 1800)
        rays.append([(sx, 650), (sx + math.cos(a) * ln, 650 + math.sin(a) * ln), (sx + math.cos(a2) * ln, 650 + math.sin(a2) * ln)])
    cv.fill(rays, LIGHT, 0.22, blur=24)
    for k in range(6):  # 높은 구름: 몸은 옅은 하늘색, 빛 쪽 아랫단이 금빛
        cx, cy = rng.uniform(0, w), rng.uniform(140, 400)
        rx, ry = rng.uniform(260, 560), rng.uniform(26, 60)
        poly = br.blob(cx, cy, rx, ry, 20 + k, 0.4, 96)
        near = float(np.clip(1 - abs(cx - sx) / 1200, 0, 1))

        def cf(xx, yy, a, cy=cy, ry=ry, near=near):
            v = smooth(cy - ry, cy + ry, yy)[..., None]
            c = mix(col(236, 236, 238), col(214, 220, 232), v * 0.6)
            c = mix(c, LIGHT_GOLD, (v * near * 0.5))
            return c, 0.7
        cv.fill([poly], cf, blur=6)
    layers["sky"] = cv.layer(0.0, 1)

    # ---------------------------------------------------------------- 지평선: 빛에 지워진 강 건너
    w = pa.layer_width(width, "horizon")
    cv = br.Canvas(w, "horizon")
    rng = br.rng_for("ferry", "horizon")
    hsx = lx(SUN_WORLD_X, "horizon")

    def far_shore(xx, yy, a):
        c = fogged(col(150, 168, 170), "horizon")
        return mix(c, LIGHT, smooth(800, 0, np.abs(xx - hsx))[..., None] * 0.9)
    cv.fill([br.edge_band(-20, w + 20, 640, 14, 11, 260, 10, down=False, far=700)], far_shore)
    poplars = []
    x = rng.uniform(20, 120)
    while x < w:
        hh = rng.uniform(40, 90)
        poplars.append(br.blob(x, 640 - hh * 0.5, hh * 0.13, hh * 0.5, rng.randint(0, 9999), 0.2, 30))
        x += rng.uniform(40, 220)
    cv.fill(poplars, far_shore)
    layers["horizon"] = cv.layer(2.6, 2)

    # ---------------------------------------------------------------- 먼 물가: 빛에 잠긴 낮은 섬과 둥근 나무
    w = pa.layer_width(width, "far")
    cv = br.Canvas(w, "far")
    rng = br.rng_for("ferry", "far")
    fsx = lx(SUN_WORLD_X, "far")

    def island(xx, yy, a):
        n = br.noise2(xx, yy, 40, 20, 21, 2)
        c = fogged(mix(col(120, 150, 128), col(150, 170, 140), n[..., None]), "far")
        return mix(c, LIGHT, smooth(900, 100, np.abs(xx - fsx))[..., None] * 0.85)
    shapes = [br.edge_band(-20, w + 20, 662, 6, 22, 200, 10, down=False, far=680)]
    x = rng.uniform(20, 160)
    while x < w:
        if abs(x - fsx) > 260:
            r = rng.uniform(22, 44)
            shapes.append(br.blob(x, 662 - r * 0.6, r, r * 0.7, rng.randint(0, 9999), 0.3, 48))
        x += rng.uniform(50, 200)
    cv.fill(shapes, island)
    mist_band(cv, 670, 40, 0.6, 1)
    layers["far"] = cv.layer(1.4, 3)

    # ---------------------------------------------------------------- 강 건너 가까운 둑: 버드나무 몇 그루(빛 쪽은 비운다)
    w = pa.layer_width(width, "hills")
    cv = br.Canvas(w, "hills")
    rng = br.rng_for("ferry", "hills")
    hsx2 = lx(SUN_WORLD_X, "hills")

    def willow_far(xx, yy, a):
        c = fogged(col(118, 146, 110), "hills")
        return mix(c, LIGHT, smooth(800, 200, np.abs(xx - hsx2))[..., None] * 0.8)
    shapes = []
    x = rng.uniform(0, 100)
    while x < hsx2 - 500:
        r = rng.uniform(40, 70)
        shapes.append(br.blob(x, 672 - r * 0.8, r, r * 0.9, rng.randint(0, 9999), 0.3, 60))
        for _ in range(16):  # 늘어진 가지
            dx = rng.uniform(-r, r)
            shapes.append(br.tapered([(x + dx, 672 - r * 0.8), (x + dx * 1.1, 676)], 3, 1))
        x += rng.uniform(220, 520)
    shapes.append(br.edge_band(-20, hsx2 - 300, 676, 4, 31, 160, 8, down=False, far=684))
    cv.fill(shapes, willow_far)
    layers["hills"] = cv.layer(0.8, 4)

    # ---------------------------------------------------------------- 강: 빛 길과 물안개
    w = pa.layer_width(width, "mid")
    cv = br.Canvas(w, "mid")
    rng = br.rng_for("ferry", "mid")
    msx = lx(SUN_WORLD_X, "mid")

    def river(xx, yy, a):
        d = smooth(660, 1080, yy)[..., None]
        c = mix(col(236, 238, 236), col(150, 178, 204), d)
        n = br.noise2(xx, yy, 300, 4, 41, 3)
        c = c * (0.96 + 0.08 * n)[..., None]
        path = smooth(500 + (yy - 660) * 0.6, 0, np.abs(xx - msx))[..., None]
        return mix(c, LIGHT, path * 0.85)
    cv.fill([[(-20, 660), (w + 20, 660), (w + 20, H + 10), (-20, H + 10)]], river)
    cv.fill([[(msx - 160, 662), (msx + 160, 662), (msx + 420, H + 10), (msx - 420, H + 10)]], LIGHT_GOLD, 0.35, blur=60)
    glitter(cv, rng, msx, 664, 1000, 240, 1600, 1.0)
    refl = []  # 물에 비친 건너편 버드나무(흐리게)
    for _ in range(10):
        cx = rng.uniform(0, msx - 500)
        refl.append(br.blob(cx, 700, rng.uniform(60, 120), 26, rng.randint(0, 9999), 0.3))
    cv.fill(refl, col(196, 212, 200), 0.4, blur=10)
    mist_band(cv, 672, 46, 0.55, 2)
    cv.fill([br.blob(msx, 668, 520, 26, 42, 0.1)], col(255, 250, 236), 0.85, blur=20)  # 물과 하늘이 닿는 자리, 빛 아래
    layers["mid"] = cv.layer(0.5, 5)

    # ---------------------------------------------------------------- 가까운 물: 물비늘, 떠 있는 꽃잎
    w = pa.layer_width(width, "near")
    cv = br.Canvas(w, "near")
    rng = br.rng_for("ferry", "near")
    nsx = lx(SUN_WORLD_X, "near")
    glitter(cv, rng, nsx, 760, H, 360, 1100, 0.9)
    ripples = []
    for _ in range(int(w / 12)):
        x, y = rng.uniform(0, w), rng.uniform(760, H)
        ln = rng.uniform(20, 80)
        ripples.append(br.tapered([(x - ln, y), (x, y + 1.2), (x + ln, y)], 2.0, 0.6))
    cv.fill(ripples, col(160, 182, 200), 0.35)
    petals = []
    for _ in range(40):
        x, y = rng.uniform(lx(dock_x, "near"), w), rng.uniform(800, H)
        petals.append(br.leaf(x, y, rng.uniform(8, 14), math.radians(rng.uniform(-20, 20)), 0.35))
    cv.fill(petals, PETAL, 0.9)
    layers["near"] = cv.layer(0.0, 6)

    # ---------------------------------------------------------------- 땅: 백합 꽃밭과 흰 흙길, 물가, 나루터 데크
    w = pa.layer_width(width, "ground")
    cv = br.Canvas(w, "ground")
    rng = br.rng_for("ferry", "ground")
    xs = np.arange(-20, dock_x + 30, 10)
    top = 748 + 6 * br.fbm1(xs, 51, 200, 3)
    meadow = list(zip(xs.tolist(), top.tolist())) + [(dock_x + 30, 790), (dock_x + 60, 830), (dock_x - 40, 900),
                                                      (dock_x - 180, 990), (dock_x - 280, H + 20), (-20, H + 20)]

    def meadow_col(xx, yy, a):
        n = br.noise2(xx, yy, 50, 14, 52, 3)
        c = mix(col(176, 196, 150), col(206, 218, 176), n[..., None])
        c = mix(c, LIGHT_GOLD, smooth(770, 748, yy)[..., None] * 0.5)        # 꽃밭 윗단이 빛을 받는다
        shore = smooth(dock_x - 400, dock_x + 40, xx + (yy - 790) * 0.9)[..., None]
        return mix(c, col(206, 196, 170), shore * 0.7)                       # 물가 쪽은 흙
    cv.fill([meadow], meadow_col)
    path = [(x, 792 + 2 * math.sin(x / 90)) for x in np.arange(-20, dock_x + 40, 20)]
    path += [(x, 856 + 4 * math.sin(x / 70 + 1)) for x in np.arange(dock_x + 40, -40, -20)]

    def path_col(xx, yy, a):
        n = br.noise2(xx, yy, 40, 8, 53, 3)
        c = mix(col(226, 216, 192), col(244, 236, 214), n[..., None])
        return mix(c, col(206, 196, 176), smooth(840, 856, yy)[..., None] * 0.5)
    cv.fill([path], path_col)
    grass = []
    for _ in range(int(dock_x * 1.2)):
        gx, gy = rng.uniform(-20, dock_x), rng.uniform(752, H)
        if 788 < gy < 860 or gx > dock_x - 280 + (H - gy) * 0.8:
            continue
        h = rng.uniform(8, 22) * (0.6 + (gy - 748) / 260)
        grass.append(br.tapered([(gx, gy), (gx + rng.uniform(-6, 2), gy - h)], 2.4, 0.5))
    cv.fill(grass, col(140, 168, 118), 0.8)
    back = Lilies()  # 길 뒤 꽃밭(작게, 빛 속)
    for _ in range(int(dock_x / 7)):
        back.plant(rng, rng.uniform(-10, dock_x - 30), rng.uniform(760, 790), rng.uniform(34, 60), 1, rng.uniform(-6, 6))
    back.paint(cv, "ground", 0.0, 0.92)
    front_l = Lilies()  # 길 앞 꽃밭(크게)
    for _ in range(int(dock_x / 12)):
        yb = rng.uniform(890, H + 10)
        front_l.plant(rng, rng.uniform(-20, dock_x - 300 + (H - yb) * 0.8), yb, rng.uniform(80, 130), rng.randint(1, 3), rng.uniform(-14, 8))
    front_l.paint(cv, "ground", 0.25)
    # 데크 아래 물과 기둥
    water = [(dock_x + 60, 830), (w + 30, 830), (w + 30, H + 20), (dock_x - 280, H + 20), (dock_x - 180, 990), (dock_x - 40, 900)]

    def water_col(xx, yy, a):
        c = mix(col(196, 212, 224), col(142, 170, 198), smooth(830, 1080, yy)[..., None])
        n = br.noise2(xx, yy, 220, 5, 57, 3)
        c = c * (0.95 + 0.1 * n)[..., None]
        return mix(c, LIGHT_GOLD, smooth(520, 0, np.abs(xx - SUN_WORLD_X))[..., None] * 0.55)
    cv.fill([water], water_col)
    cv.fill([br.edge_band(dock_x, w + 30, 838, 3, 54, 100, 8, down=True, far=830)], col(140, 150, 170), 0.35, blur=6)  # 데크 그늘
    posts, post_refl = [], []
    for x in np.arange(dock_x + 40, w, 260):
        posts.append(br.tapered([(x, 830), (x + 2, 950)], 22, 18))
        post_refl.append(br.tapered([(x + 1, 952), (x + 4, 1010)], 18, 6))
    cv.fill(posts, WOOD * 0.85)
    cv.fill(post_refl, WOOD, 0.25, blur=3)
    glitter(cv, rng, SUN_WORLD_X, 850, H, 380, 900, 0.85)
    # 데크: 널판, 위 끝이 빛을 받는다
    deck = br.edge_band(dock_x, w + 30, 792, 0.5, 55, 80, 8, down=False, far=834)

    def deck_col(xx, yy, a):
        n = br.noise2(xx, yy, 120, 3, 56, 3)
        c = mix(WOOD, col(178, 132, 90), n[..., None])
        c = mix(c, WOOD_LIT, smooth(800, 792, yy)[..., None] * 0.85)
        seam = smooth(0.0, 0.06, np.abs((xx / 44) % 1 - 0.5) - 0.44)
        c = c * (1 - 0.18 * seam)[..., None]
        return mix(c, col(120, 96, 80), smooth(818, 834, yy)[..., None] * 0.5)
    cv.fill([deck], deck_col)
    layers["ground"] = cv.layer(0.0, 7)

    # ---------------------------------------------------------------- 하윤 뒤: 늙은 버드나무, 나룻배, 말뚝, 등불
    w = pa.layer_width(width, "props")
    cv = br.Canvas(w, "props")
    rng = br.rng_for("ferry", "props")
    # 버드나무(7-1의 시선 틀): 굵은 줄기 하나, 가지가 꽃밭 위로 늘어진다
    wx = 170.0
    trunk = br.tapered([(wx, 800), (wx + 6, 680), (wx - 10, 560), (wx + 14, 470)], 76, 40)
    limbs = [br.tapered([(wx + 10, 500), (wx + 90, 410), (wx + 260, 330)], 26, 8),
             br.tapered([(wx, 520), (wx - 90, 430), (wx - 200, 380)], 22, 8),
             br.tapered([(wx + 12, 480), (wx + 40, 360), (wx + 80, 280)], 20, 6)]

    def bark(xx, yy, a):
        n = br.noise2(xx, yy, 6, 40, 61, 3)
        c = mix(col(110, 98, 86), col(140, 126, 108), n[..., None])
        return mix(c, col(236, 220, 190), smooth(wx + 10, wx + 36, xx)[..., None] * 0.7)
    cv.fill([trunk] + limbs, bark)
    crown = []
    for _ in range(12):
        cx, cy = wx + rng.uniform(-240, 320), rng.uniform(240, 420)
        crown.append(br.blob(cx, cy, rng.uniform(60, 110), rng.uniform(40, 70), rng.randint(0, 9999), 0.35, 64))
    cv.fill(crown, col(168, 192, 140), 0.7, blur=4)
    strands_d, strands_l = [], []
    for _ in range(110):  # 늘어진 버들가지: 바람 쪽으로 휘며 늘어지고, 잎이 줄줄이 달린다
        tx, ty = wx + rng.uniform(-250, 330), rng.uniform(250, 420)
        ln = rng.uniform(150, 360)
        sway = rng.uniform(-60, -10)
        p = [(tx + sway * (k / 8) ** 2 + 6 * math.sin(k * 0.9 + tx), ty + ln * k / 8) for k in range(9)]
        (strands_l if rng.random() < 0.4 else strands_d).append(br.tapered(p, 2.4, 0.8))
        for k in range(7):
            t = 0.25 + k * 0.11
            lxp, lyp = tx + sway * t * t + 6 * math.sin(t * 8 * 0.9 + tx), ty + ln * t
            (strands_l if rng.random() < 0.4 else strands_d).append(br.leaf(lxp, lyp, rng.uniform(9, 15), math.radians(100 + rng.uniform(-20, 20)), 0.28))
    cv.fill(strands_d, col(120, 152, 100), 0.85)
    cv.fill(strands_l, col(214, 232, 176), 0.85)
    # 나룻배: 판자 결, 갈빗대, 빛 받는 뱃전, 쉬는 노, 뱃머리 등불
    hull = [(bx - 300, 744), (bx - 120, 750), (bx + 120, 749), (bx + 304, 738), (bx + 258, 768), (bx + 204, 792),
            (bx - 212, 793), (bx - 266, 770)]

    def hull_col(xx, yy, a):
        n = br.noise2(xx, yy, 140, 4, 62, 3)
        c = mix(col(112, 80, 58), col(156, 112, 76), n[..., None])
        plank = smooth(0.0, 0.08, np.abs(((yy - 746) / 11) % 1 - 0.5) - 0.42)
        c = c * (1 - 0.2 * plank)[..., None]
        return mix(c, WOOD_LIT, smooth(bx + 120, bx + 300, xx)[..., None] * 0.4)
    cv.fill([hull], hull_col)
    cv.fill([br.tapered([(bx - 300, 744), (bx - 100, 750), (bx + 120, 749), (bx + 304, 738)], 8, 6)], WOOD_LIT)  # 뱃전
    ribs = [br.tapered([(rx, 752), (rx + 3, 788)], 5, 4) for rx in np.arange(bx - 200, bx + 220, 70)]
    cv.fill(ribs, col(110, 80, 58), 0.8)
    cv.fill([br.tapered([(bx - 80, 764), (bx + 90, 764)], 9, 9)], col(116, 86, 62))  # 가로 의자
    cv.fill([br.tapered([(bx + 30, 768), (bx + 250, 732)], 7, 6), br.leaf(bx + 250, 734, 34, math.radians(-10), 0.3)], col(176, 140, 100))
    cv.fill([br.tapered([(bx + 286, 752), (bx + 296, 680)], 6, 5)], col(110, 84, 60))
    lamp = (bx + 296, 676)
    cv.fill([br.blob(*lamp, 110, 100, 63, 0.1)], LIGHT_GOLD, 0.35, blur=40)
    cv.fill([br.blob(lamp[0], lamp[1], 11, 13, 64, 0.08, 24)], col(255, 236, 190), 1.0)
    cv.fill([br.blob(bx, 794, 300, 8, 65, 0.15)], col(120, 130, 150), 0.25, blur=6)  # 물에 진 배 그림자
    # 말뚝과 밧줄
    cv.fill([br.tapered([(dock_x + 48, 794), (dock_x + 50, 700)], 18, 15)], col(150, 116, 84))
    cv.fill([br.tapered([(dock_x + 50, 702), (dock_x + 56, 700)], 18, 18)], WOOD_LIT)
    rope = [(dock_x + 50 + (bx - 270 - dock_x - 50) * t, 712 + (768 - 712) * t + 26 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 16)]
    cv.fill([br.tapered(rope, 3, 3)], col(196, 176, 140))
    # 데크 난간 기둥과 등불: 빛 쪽으로 이어진다
    for x in np.arange(dock_x + 420, w, 420):
        cv.fill([br.tapered([(x, 794), (x, 700)], 14, 12), [(x - 14, 704), (x + 14, 704), (x + 12, 688), (x - 12, 688)]], col(166, 132, 96))
        cv.fill([br.blob(x, 676, 70, 64, int(x), 0.1)], LIGHT_GOLD, 0.28, blur=26)
        cv.fill([br.blob(x, 678, 8, 10, int(x) + 1, 0.08, 20)], col(255, 236, 190), 1.0)
    # 데크 옆 물가 백합
    lil = Lilies()
    for _ in range(16):
        lil.plant(rng, rng.uniform(dock_x - 80, dock_x + 24), rng.uniform(792, 800), rng.uniform(60, 96), rng.randint(1, 2), rng.uniform(-8, 6))
    lil.paint(cv, "props", 0.1)
    # 공기 중 빛: 꽃밭 위 아주 옅은 금빛 번짐
    cv.fill([br.blob(450, 700, 520, 140, 66, 0.2)], LIGHT_GOLD, 0.18, blur=60)
    layers["props"] = cv.layer(0.0, 8)

    # ---------------------------------------------------------------- 앞: 가까운 백합(흐리게), 떠다니는 꽃잎, 물안개
    w = pa.layer_width(width, "front")
    cv = br.Canvas(w, "front")
    rng = br.rng_for("ferry", "front")
    fend = lx(dock_x, "front")
    near = Lilies()
    x = 60.0
    while x < fend - 100:
        for _ in range(rng.randint(3, 6)):
            near.plant(rng, x + rng.gauss(0, 70), H + 40, rng.uniform(220, 300), rng.randint(1, 3), rng.uniform(-30, 20))
        x += rng.uniform(600, 1000)
    near.paint(cv, "front", 0.45, 0.95, blur=5)
    petals = []
    for _ in range(36):
        px, py = rng.uniform(0, w), rng.uniform(80, H - 120)
        petals.append(br.leaf(px, py, rng.uniform(9, 16), math.radians(rng.uniform(0, 360)), 0.35))
    cv.fill(petals, PETAL, 0.75, blur=1.5)
    mist_band(cv, H - 20, 130, 0.35, 9)
    layers["front"] = cv.layer(0.0, 9)
    return layers
