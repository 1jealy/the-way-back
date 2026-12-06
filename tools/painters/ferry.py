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
SHADE = col(132, 158, 188)      # 그늘(맑은 하늘색 — 예전 것은 너무 옅어 물 빠진 듯했다)
PETAL = col(252, 250, 244)
PETAL_SHADE = col(206, 214, 222)
LEAF = col(112, 140, 96)
WOOD = col(132, 92, 62)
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



# 하늘 색(위 → 아래). 흐르는 구름 색도 여기서 뽑는다(#158 — 구름이 하늘과 겉돌지 않게).
SKY_STOPS = [(0.0, col(206, 216, 226)), (0.22, col(226, 230, 232)), (0.42, col(242, 240, 234)),
             (0.55, col(250, 242, 226)), (0.62, col(255, 238, 206)), (0.7, col(250, 232, 204)), (1.0, col(240, 232, 218))]
# 등불 자리(장소 씬의 Fx_Lamp* 깜빡임이 같은 자리에 선다 — 바꾸면 ferry.tscn도 같이)
LAMP_OFF = (296.0, 664.0)       # 뱃머리 등불: 배 가운데(bx) 기준
POST_LAMP_Y = 690.0             # 데크 난간 등불 높이


def sky_at(y: float):
    t = y / H
    return np.array([np.interp(t, [s[0] for s in SKY_STOPS], [s[1][ch] for s in SKY_STOPS]) for ch in range(3)], np.float32)


def post_lamp_xs(dock_x: float, w: float):
    return list(np.arange(dock_x + 420, w, 420))


def lantern(cv: br.Canvas, x: float, y: float, s: float):
    """작은 등: 따뜻한 유리, 짙은 지붕·받침·살, 하얀 불꽃 심."""
    cv.fill([[(x - 11 * s, y - 13 * s), (x + 11 * s, y - 13 * s), (x + 9 * s, y + 12 * s), (x - 9 * s, y + 12 * s)]], col(255, 236, 190))
    cv.fill([[(x - 15 * s, y - 13 * s), (x + 15 * s, y - 13 * s), (x, y - 26 * s)],
             br.tapered([(x - 12 * s, y + 12 * s), (x + 12 * s, y + 12 * s)], 4 * s, 4 * s),
             br.tapered([(x, y - 13 * s), (x, y + 12 * s)], 1.6 * s, 1.6 * s)], col(58, 48, 40))
    cv.fill([br.blob(x, y, 4 * s, 5 * s, int(x) % 97, 0.05, 12)], col(255, 255, 242))


def far_treeline(cv: br.Canvas, rng, base: float, w: float, h0: float, h1: float, gap_c: float, gap_w: float,
                 color_f, seed: int, poplar: float = 0.12):
    """먼 물가의 나무 줄: 작은 덩이를 키를 흔들며 촘촘히 이어 하나의 줄로(도장처럼 따로 떨어진 덩이를 만들지 않는다).
    가끔 미루나무 뾰족 끝. 빛 쪽(gap_c ± gap_w)은 낮아져 빛에 지워진다."""
    shapes = [br.edge_band(-40, w + 40, base, 3, seed, 160, 8, down=False, far=base + 30)]
    x = -30.0
    while x < w + 30:
        hh = h0 + (h1 - h0) * (0.5 + 0.5 * br.fbm1(np.array([x]), seed + 1, 500, 3)[0])
        hh *= 1 - 0.75 * math.exp(-((x - gap_c) / gap_w) ** 2)
        if rng.random() < poplar:
            ph = hh * rng.uniform(1.5, 2.2)
            shapes.append(br.blob(x, base - ph * 0.5, ph * 0.1, ph * 0.52, rng.randint(0, 9999), 0.15, 28, flat_bottom=base + 2))
        r = hh * rng.uniform(0.35, 0.6)
        shapes.append(br.blob(x, base - hh + r, r * rng.uniform(1.0, 1.6), r, rng.randint(0, 9999), 0.25, 36, flat_bottom=base + 2))
        x += r * rng.uniform(0.7, 1.3)
    cv.fill(shapes, color_f)


def willow(cv: br.Canvas, rng, x: float, base: float, size: float, body, lit, dark, sun_x: float, alpha=1.0):
    """버드나무 한 그루(멀리): 종 모양 실루엣 — 둥근 머리에서 가지가 늘어져 아래로 갈수록 넓어진다.
    세로 결(늘어진 가지)과 해 쪽 위가 밝은 빛, 아랫단은 가지 끝이 들쭉날쭉하다."""
    sd = 1.0 if sun_x > x else -1.0
    top = base - size
    half = size * rng.uniform(0.42, 0.52)
    seed = rng.randint(0, 9999)
    head = br.blob(x, top + size * 0.3, half * 0.95, size * 0.3, seed, 0.12, 64)
    bot_y = base - size * 0.04
    body_ = [(x - half * 0.92, top + size * 0.32)]
    for k in range(9):  # 몸통 왼쪽 가장자리: 아래로 조금 벌어진다(늘어진 가지)
        t = k / 8
        body_.append((x - half * (0.92 + 0.22 * t) + 3 * math.sin(t * 9 + seed), top + size * 0.32 + (bot_y - top - size * 0.32) * t))
    for k in range(60):  # 가지 끝: 들쭉날쭉한 아랫단
        t = k / 59
        ex = x - half * 1.14 + half * 2.28 * t
        body_.append((ex, bot_y - abs(br.fbm1(np.array([ex * 7.0]), seed, 30, 2)[0]) * size * 0.18))
    for k in range(9):
        t = 1 - k / 8
        body_.append((x + half * (0.92 + 0.22 * t) + 3 * math.sin(t * 7 + seed), top + size * 0.32 + (bot_y - top - size * 0.32) * t))
    poly = body_

    def f(xx, yy, a):
        streak = br.noise2(xx, yy, 2.2, 40, seed, 2)
        c = mix(body * 0.86, body * 1.06, streak[..., None])
        sun = smooth(-half * 0.3, half, (xx - x) * sd) * smooth(base, top, yy)
        c = mix(c, lit, (sun * (0.4 + 0.6 * streak))[..., None] * 0.85)
        return mix(c, dark, smooth(base - size * 0.35, base, yy)[..., None] * 0.35)
    cv.fill([poly, head], f, alpha)
    trunk = br.tapered([(x, base), (x - sd * size * 0.03, base - size * 0.3)], size * 0.07, size * 0.04)
    cv.fill([trunk], dark, alpha * 0.8)


# ---------------------------------------------------------------- 데크 위 작은 소품(#163). 조용하게 — 엔딩 장소라 몇 개만.
SIGN_POST_X = 640.0             # 꽃밭 길가 이정표 기둥(세계 x). 판은 따로 된 그림 sprite_ferry_sign.png(Fx_Sign이 흔든다)
SIGN_HANG = (SIGN_POST_X + 30.0, 612.0)   # 판을 매단 점(세계 좌표)
DECK_PROPS = {"rope": 2420.0, "crate": 2500.0, "oar": 2665.0, "basket": 1960.0}   # 한 무더기로 묶고 데크 끝 쪽은 비운다(#166)


def wood_col(x0: float, x1: float, dark=col(96, 70, 50), lit=WOOD_LIT, grain_seed: int = 70):
    def f(xx, yy, a):
        n = br.noise2(xx, yy, 40, 3, grain_seed, 3)
        c = mix(dark, mix(dark, lit, 0.55), n[..., None])
        return mix(c, lit, smooth(x0 + (x1 - x0) * 0.55, x1, xx)[..., None] * 0.6)
    return f


def rope_coil(cv: br.Canvas, x: float, y: float):
    """데크에 감아 둔 밧줄: 납작한 고리 세 겹, 위가 빛을 받는다."""
    cv.fill([br.blob(x, y - 2, 52, 6, 71, 0.1)], col(60, 70, 74), 0.35, blur=4)          # 그늘
    for k, (rx, ry, dy) in enumerate([(46, 15, 0), (40, 13, -8), (32, 11, -15)]):
        ring = br.blob(x, y - 10 + dy, rx, ry, 72 + k, 0.04, 48)
        hole = br.blob(x + 2, y - 11 + dy, rx - 11, ry - 6, 75 + k, 0.04, 40)
        cv.fill([ring], lambda X, Y, a, cy=y - 10 + dy: mix(col(150, 126, 92), col(232, 212, 166), smooth(cy + 6, cy - 12, Y)[..., None]))
        cv.fill([hole], col(120, 98, 70), 0.85)
    tail = [(x + 30, y - 6), (x + 58, y - 2), (x + 84, y - 1)]
    cv.fill([br.tapered(tail, 7, 6)], col(190, 168, 126))


def crate(cv: br.Canvas, x: float, y: float, w: float, h: float, seed: int):
    """나무 상자: 널 세 줄, 앞면 위 끝에 빛, 모서리 띠."""
    box = [(x - w / 2, y), (x + w / 2, y), (x + w / 2 - 2, y - h), (x - w / 2 + 2, y - h)]
    cv.fill([br.blob(x + 8, y, w * 0.62, 6, seed, 0.1)], col(52, 64, 72), 0.3, blur=4)
    cv.fill([box], wood_col(x - w / 2, x + w / 2, grain_seed=seed))
    seams = [br.tapered([(x - w / 2 + 3, y - h * t), (x + w / 2 - 3, y - h * t)], 2, 2) for t in (0.34, 0.67)]
    cv.fill(seams, col(70, 50, 38), 0.7)
    cv.fill([br.tapered([(x - w / 2 + 6, y - 2), (x - w / 2 + 6, y - h + 2)], 5, 5),
             br.tapered([(x + w / 2 - 6, y - 2), (x + w / 2 - 6, y - h + 2)], 5, 5)], col(84, 60, 44), 0.85)
    cv.fill([br.tapered([(x - w / 2 + 2, y - h), (x + w / 2 - 2, y - h)], 4, 4)], WOOD_LIT, 0.8)


def basket(cv: br.Canvas, x: float, y: float):
    """버들 바구니: 엮은 결, 위에 하얀 천이 반쯤 덮였다."""
    body = [(x - 34, y - 40), (x + 34, y - 40), (x + 28, y), (x - 28, y)]
    cv.fill([br.blob(x + 6, y, 40, 5, 81, 0.1)], col(52, 64, 72), 0.3, blur=4)

    def weave(xx, yy, a):
        u = np.sin((xx - x) / 4.0 + np.floor((yy - y) / 7.0) * 1.6)
        c = mix(col(150, 112, 66), col(214, 176, 112), (0.5 + 0.35 * u)[..., None])
        return mix(c, col(110, 80, 50), smooth(y - 14, y, yy)[..., None] * 0.5)
    cv.fill([body], weave)
    cv.fill([br.tapered([(x - 36, y - 40), (x + 36, y - 40)], 6, 6)], col(232, 200, 140))
    cloth = br.blob(x - 6, y - 44, 26, 9, 83, 0.25, 30, flat_bottom=y - 38)
    cv.fill([cloth], lambda X, Y, a: mix(PETAL_SHADE, PETAL, smooth(y - 38, y - 52, Y)[..., None]))
    handle = [(x - 24, y - 40), (x - 14, y - 66), (x + 14, y - 66), (x + 24, y - 40)]
    cv.fill([br.tapered(handle, 4, 4)], col(170, 130, 80), 0.9)


def oar_leaning(cv: br.Canvas, x: float, y: float):
    """난간 기둥에 기대 둔 노."""
    # 손잡이를 데크에 대고 노 날을 위로 해서 기둥에 기댄다(날이 데크 아래로 빠져 보이지 않게)
    shaft = br.tapered([(x - 40, y - 2), (x + 6, y - 120)], 7, 6)
    a = math.atan2(-118, 46)
    blade = br.leaf(x + 2, y - 110, 54, a, 0.3)
    cv.fill([shaft, blade], lambda X, Y, a: mix(col(140, 102, 68), WOOD_LIT, smooth(x - 60, x + 6, X)[..., None] * 0.7))


def sign_post(cv: br.Canvas, x: float, y: float):
    """꽃밭 길가 이정표 기둥과 팔. 판(글씨 없음)은 따로 매달아 흔든다."""
    cv.fill([br.blob(x + 10, y, 30, 5, 91, 0.1)], col(70, 92, 70), 0.35, blur=4)
    cv.fill([br.tapered([(x, y), (x + 1, SIGN_HANG[1] - 22)], 12, 10)],
            lambda X, Y, a: mix(col(96, 72, 52), col(206, 168, 116), smooth(x - 4, x + 6, X)[..., None]))
    cv.fill([br.tapered([(x - 4, SIGN_HANG[1] - 16), (SIGN_HANG[0] + 34, SIGN_HANG[1] - 16)], 7, 6)], col(150, 114, 80))
    cv.fill([br.tapered([(x + 4, SIGN_HANG[1] - 10), (x + 22, SIGN_HANG[1] - 20)], 4, 3)], col(120, 90, 64))
    ivy = []
    rng = br.rng_for("ferry", "ivy")
    for k in range(9):
        ivy.append(br.leaf(x + rng.uniform(-6, 6), y - 10 - k * 14, rng.uniform(9, 13), math.radians(rng.uniform(-160, -20)), 0.45))
    cv.fill(ivy, col(110, 148, 96), 0.9)


def _sign_sprite() -> None:
    """이정표 판(#163): 매단 점이 그림 위 가운데(0, 0)에서 아래로 늘어진다. 글씨 없이 나뭇결과 빛바랜 화살표 자국만."""
    W, Hh = 120, 92
    cv = br.Canvas(W, "sign")
    cv.fill([br.tapered([(36, 2), (36, 22)], 2.2, 2.2), br.tapered([(84, 2), (84, 22)], 2.2, 2.2)], col(150, 130, 100))
    board = [(8, 22), (100, 22), (116, 46), (100, 70), (8, 70)]

    def f(xx, yy, a):
        n = br.noise2(xx, yy, 30, 3, 95, 3)
        c = mix(col(150, 112, 74), col(214, 178, 126), n[..., None])
        return mix(c, col(238, 214, 170), smooth(40, 24, yy)[..., None] * 0.6)
    cv.fill([board], f)
    cv.fill([br.tapered([(8, 46), (110, 46)], 1.4, 1.4)], col(120, 88, 60), 0.5)
    cv.fill([br.tapered([(10, 70), (100, 70)], 3, 3)], col(110, 80, 56), 0.7)
    img = cv.image(grain=0).crop((0, 0, W, Hh))
    out = pa.OUT_DIR / "ferry"
    out.mkdir(parents=True, exist_ok=True)
    img.save(out / "sprite_ferry_sign.png", optimize=True)


def paint(width: float, markers: dict[str, float]) -> dict[str, pa.Layer]:
    mk = markers.get
    layers: dict[str, pa.Layer] = {}
    x73 = mk("7-3", 1220)
    dock_x = x73 - 260
    bx = x73 + 260

    # ---------------------------------------------------------------- 하늘: 위는 맑은 하늘빛, 아래로 흰 금빛. 해는 원판이 아니라 번진 빛.
    w = pa.layer_width(width, "sky")
    cv = br.Canvas(w, "sky")
    rng = br.rng_for("ferry", "sky")
    sx = lx(SUN_WORLD_X, "sky")
    cv.gradient_rect(-10, -10, w + 10, H + 10, SKY_STOPS)

    def sun_f(xx, yy, a):
        d2 = (xx - sx) ** 2 + ((yy - 650) * 1.8) ** 2
        c = mix(col(255, 236, 200), col(255, 252, 240), np.exp(-d2 / 260 ** 2)[..., None])
        return c, np.clip(np.exp(-d2 / 900 ** 2) * 0.55 + np.exp(-d2 / 260 ** 2) * 0.5 + np.exp(-d2 / 60 ** 2) * 0.6, 0, 1)
    cv.fill([[(-10, -10), (w + 10, -10), (w + 10, H + 10), (-10, H + 10)]], sun_f)
    rays = []
    for k in range(10):  # 빛살: 넓고 아주 옅게
        a = math.radians(192 + k * 16 + rng.uniform(-4, 4))
        a2 = a + math.radians(rng.uniform(2.5, 5))
        ln = rng.uniform(1200, 1800)
        rays.append([(sx, 650), (sx + math.cos(a) * ln, 650 + math.sin(a) * ln), (sx + math.cos(a2) * ln, 650 + math.sin(a2) * ln)])
    cv.fill(rays, LIGHT, 0.16, blur=30)
    for k in range(5):  # 지평선 가까이 낮게 깔린 옅은 층구름(멀어서 움직이지 않는다)
        cx, cy = rng.uniform(0, w), rng.uniform(540, 600)
        cv.fill([br.blob(cx, cy, rng.uniform(300, 600), rng.uniform(5, 10), rng.randint(0, 9999), 0.3, 80)],
                mix(col(255, 240, 214), LIGHT_GOLD, 0.4), 0.45, blur=5)
    layers["sky"] = cv.layer(0.0, 1)

    # ---------------------------------------------------------------- 흐르는 구름 띠(Fx_Clouds). 색은 이 하늘에서 뽑고 대비를 작게.
    cw = 3200
    cv = br.Canvas(cw, "fx_clouds")
    rng = br.rng_for("ferry", "clouds")
    for k, (cx, cy, ww, hh) in enumerate([(300, 250, 520, 60), (1150, 175, 700, 70), (1900, 330, 440, 48),
                                          (2600, 215, 620, 64), (3050, 380, 360, 40)]):
        sky_c = sky_at(cy)
        # 빛이 지평선 낮은 곳에서 오므로 구름 아랫면이 따뜻하게 받는다. 윗면은 하늘보다 조금만 밝게.
        br.cloud(cv, cx, cy, ww, hh, 700 + k, top=mix(sky_c, col(250, 250, 248), 0.5), bottom=mix(sky_c, col(255, 236, 208), 0.5),
                 rim=mix(sky_c, col(255, 242, 216), 0.75), sun_dx=1.0, alpha=0.72, soft=8.0)
    for k in range(4):  # 지평선 위 길고 얇은 구름(빛을 받은 아랫면)
        cx, cy = rng.uniform(0, cw), rng.uniform(450, 520)
        sky_c = sky_at(cy)
        br.cloud(cv, cx, cy, rng.uniform(500, 900), rng.uniform(14, 20), 800 + k, top=mix(sky_c, col(255, 250, 238), 0.6),
                 bottom=mix(sky_c, col(255, 230, 196), 0.5), rim=mix(sky_c, LIGHT, 0.7), alpha=0.55, tails=3)
    layers["fx_clouds"] = cv.layer(0.0, 11)

    # ---------------------------------------------------------------- 지평선: 빛에 지워진 아주 먼 강 건너
    w = pa.layer_width(width, "horizon")
    cv = br.Canvas(w, "horizon")
    rng = br.rng_for("ferry", "horizon")
    hsx = lx(SUN_WORLD_X, "horizon")

    def far_shore(xx, yy, a):
        c = mix(col(170, 188, 198), HAZE, 0.5)
        return mix(c, LIGHT, smooth(800, 0, np.abs(xx - hsx))[..., None] * 0.92)
    far_treeline(cv, rng, 642, w, 12, 30, hsx, 500, far_shore, 11, 0.0)
    layers["horizon"] = cv.layer(2.4, 2)

    # ---------------------------------------------------------------- 먼 물가: 이어진 나무 줄(위는 진하고 밑동은 물안개에 녹는다)
    w = pa.layer_width(width, "far")
    cv = br.Canvas(w, "far")
    rng = br.rng_for("ferry", "far")
    fsx = lx(SUN_WORLD_X, "far")

    def trees_far(xx, yy, a):
        n = br.noise2(xx, yy, 30, 16, 21, 2)
        c = mix(col(104, 134, 128), col(136, 162, 146), n[..., None])
        c = mix(c, col(200, 216, 212), smooth(636, 664, yy)[..., None] * 0.75)
        c = mix(c, HAZE, 0.42)
        return mix(c, LIGHT, smooth(900, 120, np.abs(xx - fsx))[..., None] * 0.88)
    far_treeline(cv, rng, 664, w, 20, 54, fsx, 650, trees_far, 22, 0.0)
    mist_band(cv, 668, 30, 0.55, 1)
    layers["far"] = cv.layer(1.2, 3)

    # ---------------------------------------------------------------- 강 건너 가까운 둑: 버드나무 몇 그루와 물에 비친 그림자
    w = pa.layer_width(width, "hills")
    cv = br.Canvas(w, "hills")
    rng = br.rng_for("ferry", "hills")
    hsx2 = lx(SUN_WORLD_X, "hills")
    bank = br.edge_band(-20, hsx2 - 380, 680, 3, 31, 160, 8, down=False, far=688)

    def bank_c(xx, yy, a):
        return mix(fogged(col(104, 130, 100), "hills"), LIGHT, smooth(hsx2 - 900, hsx2 - 300, xx)[..., None] * 0.7)
    cv.fill([bank], bank_c)
    # 강 건너 섬 셋(#166 평가: 같은 버들 덩이가 도장처럼 되풀이됐다) — 높이·폭·모양을 다르게, 가로 결, 안개에 녹게.
    for k, (ix, iw, ih, dip) in enumerate([(hsx2 * 0.12, 520, 46, 0.0), (hsx2 * 0.42, 340, 70, 0.55), (hsx2 * 0.66, 120, 26, 0.0)]):
        fade = float(np.clip((ix - (hsx2 - 1200)) / 700, 0, 1))
        xs_i = np.linspace(ix - iw / 2, ix + iw / 2, 60)
        t = (xs_i - ix) / (iw / 2)
        prof = (1 - t ** 2) ** 0.6 * (1 - dip * np.exp(-(t / 0.35) ** 2))
        tops = 684 - ih * prof * (0.85 + 0.15 * br.fbm1(xs_i * 3, 900 + k, 40, 3))
        poly = list(zip(xs_i.tolist(), tops.tolist())) + [(ix + iw / 2, 688), (ix - iw / 2, 688)]

        def isl(xx, yy, a, ix=ix, ih=ih, fade=fade):
            n = br.noise2(xx, yy, 40, 4, 910, 2)   # 가로 결
            c = mix(col(110, 136, 112), col(146, 168, 138), n[..., None])
            c = mix(c, col(214, 222, 200), smooth(684 - ih, 684 - ih * 0.5, yy)[..., None] * smooth(ix - 40, ix + 120, xx)[..., None] * 0.5)
            return mix(mix(c, HAZE, 0.62), LIGHT, fade * 0.7)
        cv.fill([poly], isl)
        cv.fill([br.blob(ix, 694, iw * 0.45, 6, 920 + k, 0.2)], mix(HAZE, col(150, 170, 160), 0.25), 0.5, blur=6)
    layers["hills"] = cv.layer(0.6, 4)

    # ---------------------------------------------------------------- 강: 빛 길, 물결, 비친 하늘
    w = pa.layer_width(width, "mid")
    cv = br.Canvas(w, "mid")
    rng = br.rng_for("ferry", "mid")
    msx = lx(SUN_WORLD_X, "mid")

    def river(xx, yy, a):
        d = smooth(664, 1080, yy)[..., None]
        c = mix(col(236, 238, 234), col(156, 176, 194), d ** 0.75)
        n = br.noise2(xx, yy, 360, 3 + (yy - 660) / 40, 41, 3)
        c = c * (0.95 + 0.1 * n)[..., None]
        path = smooth(560 + (yy - 660) * 0.7, 0, np.abs(xx - msx))[..., None]
        c = mix(c, LIGHT_GOLD, path * 0.55)
        return mix(c, LIGHT, (path ** 2) * 0.6)
    cv.fill([[(-20, 664), (w + 20, 664), (w + 20, H + 10), (-20, H + 10)]], river)
    dark_l, lite_l = [], []
    for _ in range(int(w / 3)):  # 가로 물결 결: 짙은 결과 빛 길의 밝은 결
        x0, y0 = rng.uniform(0, w), rng.uniform(690, H)
        t = (y0 - 690) / 390
        ln = rng.uniform(30, 140) * (0.4 + t)
        pts = [(x0, y0), (x0 + ln * 0.5, y0 + rng.uniform(-0.6, 0.6)), (x0 + ln, y0)]
        if abs(x0 - msx) < 260 + t * 500 and rng.random() < 0.7:
            lite_l.append(br.tapered(pts, 1.2 + t * 2.0, 0.4))
        else:
            dark_l.append(br.tapered(pts, 1.0 + t * 2.2, 0.4))
    cv.fill(dark_l, col(120, 144, 168), 0.22)
    cv.fill(lite_l, LIGHT, 0.7)
    mist_band(cv, 676, 40, 0.5, 2)
    cv.fill([br.blob(msx, 668, 560, 24, 42, 0.1)], col(255, 250, 236), 0.9, blur=20)
    layers["mid"] = cv.layer(0.4, 5)

    # ---------------------------------------------------------------- 가까운 물: 짙은 물결 결과 떠 있는 꽃잎
    w = pa.layer_width(width, "near")
    cv = br.Canvas(w, "near")
    rng = br.rng_for("ferry", "near")
    nsx = lx(SUN_WORLD_X, "near")
    glitter(cv, rng, nsx, 770, H, 200, 700, 0.85)
    ripples = []
    for _ in range(int(w / 10)):
        x, y = rng.uniform(0, w), rng.uniform(780, H)
        ln = rng.uniform(30, 110)
        ripples.append(br.tapered([(x - ln, y), (x, y + 1.4), (x + ln, y)], 2.6, 0.6))
    cv.fill(ripples, col(118, 142, 166), 0.2)
    petals = []
    for _ in range(40):
        x, y = rng.uniform(lx(dock_x, "near"), w), rng.uniform(820, H)
        petals.append(br.leaf(x, y, rng.uniform(8, 14), math.radians(rng.uniform(-20, 20)), 0.35))
    cv.fill(petals, PETAL, 0.9)
    layers["near"] = cv.layer(0.0, 6)

    # ---------------------------------------------------------------- 땅: 백합 꽃밭과 흙길, 물가, 나루터 데크
    w = pa.layer_width(width, "ground")
    cv = br.Canvas(w, "ground")
    rng = br.rng_for("ferry", "ground")
    xs = np.arange(-20, dock_x + 30, 10)
    top = 748 + 6 * br.fbm1(xs, 51, 200, 3)
    shore_rng = br.rng_for("ferry", "shore")
    shore_pts = []
    for k in range(16):  # 물가: 자로 그은 사선 대신 들고 나는 곡선(#166)
        t = k / 15
        sxp = dock_x + 60 - t * 340 + 22 * math.sin(t * 9.0) + shore_rng.uniform(-10, 10)
        shore_pts.append((sxp, 830 + t * (H + 20 - 830)))
    meadow = list(zip(xs.tolist(), top.tolist())) + [(dock_x + 30, 790)] + shore_pts + [(-20, H + 20)]

    def meadow_col(xx, yy, a):
        n = br.noise2(xx, yy, 50, 14, 52, 3)
        c = mix(col(122, 156, 104), col(170, 194, 130), n[..., None])
        c = mix(c, col(84, 118, 82), smooth(880, 1080, yy)[..., None] * 0.6)      # 앞으로 올수록 짙은 풀
        c = mix(c, LIGHT_GOLD, smooth(772, 748, yy)[..., None] * 0.55)           # 꽃밭 윗단이 빛을 받는다
        shore = smooth(dock_x - 380, dock_x + 40, xx + (yy - 790) * 0.9)[..., None]
        return mix(c, col(176, 160, 126), shore * 0.75)                         # 물가 쪽은 젖은 흙
    cv.fill([meadow], meadow_col)
    path = [(x, 792 + 2 * math.sin(x / 90)) for x in np.arange(-20, dock_x + 40, 20)]
    path += [(x, 856 + 4 * math.sin(x / 70 + 1)) for x in np.arange(dock_x + 40, -40, -20)]

    def path_col(xx, yy, a):
        n = br.noise2(xx, yy, 40, 8, 53, 3)
        c = mix(col(212, 194, 160), col(238, 224, 194), n[..., None])
        c = mix(c, LIGHT_GOLD, smooth(806, 792, yy)[..., None] * 0.4)
        return mix(c, col(168, 150, 118), smooth(836, 856, yy)[..., None] * 0.6)
    cv.fill([path], path_col)
    pebbles = []
    for _ in range(int(dock_x / 6)):
        px, py = rng.uniform(0, dock_x), rng.uniform(798, 852)
        pebbles.append(br.blob(px, py, rng.uniform(2, 5), rng.uniform(1.5, 3), rng.randint(0, 9999), 0.2, 12))
    cv.fill(pebbles, col(176, 160, 132), 0.6)
    petals_g = []
    for _ in range(int(dock_x / 14)):  # 길에 떨어진 백합 꽃잎(#163)
        px, py = rng.uniform(0, dock_x), rng.uniform(796, 850)
        petals_g.append(br.leaf(px, py, rng.uniform(6, 10), rng.uniform(0, math.tau), 0.35))
    cv.fill(petals_g, PETAL, 0.75)
    grass = []
    for _ in range(int(dock_x * 1.4)):
        gx, gy = rng.uniform(-20, dock_x), rng.uniform(752, H)
        if 788 < gy < 860 or gx > dock_x - 280 + (H - gy) * 0.8:
            continue
        h = rng.uniform(8, 22) * (0.6 + (gy - 748) / 260)
        grass.append(br.tapered([(gx, gy), (gx + rng.uniform(-6, 2), gy - h)], 2.4, 0.5))
    cv.fill(grass, col(96, 132, 86), 0.8)
    back = Lilies()  # 길 뒤 꽃밭(작게, 빛 속)
    for _ in range(int(dock_x / 7)):
        back.plant(rng, rng.uniform(-10, dock_x - 30), rng.uniform(760, 790), rng.uniform(34, 60), 1, rng.uniform(-6, 6))
    back.paint(cv, "ground", 0.0, 0.95)
    front_l = Lilies()  # 길 앞 꽃밭(크게)
    for _ in range(int(dock_x / 12)):
        yb = rng.uniform(890, H + 10)
        front_l.plant(rng, rng.uniform(-20, dock_x - 300 + (H - yb) * 0.8), yb, rng.uniform(80, 130), rng.randint(1, 3), rng.uniform(-14, 8))
    front_l.paint(cv, "ground", 0.4)
    water = [(w + 30, 830), (w + 30, H + 20)] + shore_pts[::-1]

    def water_col(xx, yy, a):
        c = mix(col(232, 234, 228), col(150, 170, 190), smooth(830, 1080, yy)[..., None] ** 0.8)
        n = br.noise2(xx, yy, 260, 4, 57, 3)
        c = c * (0.94 + 0.12 * n)[..., None]
        c = mix(c, LIGHT_GOLD, smooth(560, 0, np.abs(xx - SUN_WORLD_X))[..., None] * 0.6)
        shore = smooth(dock_x - 120, dock_x - 300, xx - (yy - 830) * 0.8)[..., None]
        return mix(c, col(176, 168, 140), shore * 0.5)
    cv.fill([water], water_col)
    wet = [[(x + 4, y) for x, y in shore_pts] + [(x + 26, y) for x, y in shore_pts[::-1]]]
    cv.fill(wet, col(196, 184, 156), 0.55, blur=4)   # 젖은 모래 띠
    reeds = []
    for k in range(5):
        x, y = shore_pts[3 + k * 2]
        for _ in range(shore_rng.randint(4, 7)):
            h_ = shore_rng.uniform(40, 80)
            bx_ = x - shore_rng.uniform(0, 30)
            reeds.append(br.tapered([(bx_, y), (bx_ + shore_rng.uniform(-10, 4), y - h_)], 3.0, 0.8))
    cv.fill(reeds, col(98, 120, 82), 0.9)
    lines_d = []
    for _ in range(int(w / 3)):
        x0, y0 = rng.uniform(dock_x - 200, w), rng.uniform(842, H)
        ln = rng.uniform(30, 150) * (0.5 + (y0 - 842) / 240)
        lines_d.append(br.tapered([(x0, y0), (x0 + ln * 0.5, y0 + rng.uniform(-0.6, 0.6)), (x0 + ln, y0)], 1.2 + (y0 - 842) / 90, 0.4))
    cv.fill(lines_d, col(112, 136, 162), 0.22)
    glitter(cv, rng, SUN_WORLD_X, 850, H, 210, 800, 0.9)
    cv.fill([br.edge_band(dock_x + 20, w + 30, 872, 4, 54, 100, 8, down=True, far=830)], col(82, 92, 112), 0.5, blur=10)  # 데크 그늘(#166: 데크가 물 위에 붙인 띠처럼 보였다)
    # 물에 비친 것(#166): 배 밑 어두운 반사, 등불 아래 따뜻한 빛기둥
    cv.fill([br.blob(bx, 864, 270, 26, 81, 0.25)], col(96, 92, 92), 0.35, blur=14)
    lamp_rng = br.rng_for("ferry", "lamp_refl")
    for lx_ in post_lamp_xs(dock_x, w) + [bx + LAMP_OFF[0]]:
        dashes = []
        for k in range(14):
            yy_ = 882 + k * 11 + lamp_rng.uniform(-2, 2)
            ln = 10 + (1 - k / 14) * 16
            dashes.append(br.tapered([(lx_ - ln + lamp_rng.uniform(-4, 4), yy_), (lx_ + ln, yy_ + 0.5)], 3.2, 1.0))
        cv.fill(dashes, col(255, 214, 140), 0.75, blur=1.5)
    post_rng = br.rng_for("ferry", "posts")
    post_xs, px_ = [], dock_x + 40
    while px_ < w:  # 말뚝 간격을 흔든다(#166: 자로 잰 듯 같은 간격이었다)
        post_xs.append(px_)
        px_ += 260 * post_rng.uniform(0.85, 1.15)
    tilts = {x: post_rng.uniform(-3, 3) for x in post_xs}
    braces = []
    for i, (x0, x1) in enumerate(zip(post_xs, post_xs[1:])):  # 가로대·엇대(몇 칸은 빼고, 방향을 바꾼다)
        braces.append(br.tapered([(x0, 846), (x1, 846 + post_rng.uniform(-2, 2))], 9, 9))
        r = post_rng.random()
        if r < 0.55:
            braces.append(br.tapered([(x0 + 6, 852), (x1 - 6, 912)], 7, 7))
        elif r < 0.85:
            braces.append(br.tapered([(x1 - 6, 852), (x0 + 6, 912)], 7, 7))
    cv.fill(braces, col(78, 60, 46), 0.9)
    for x in post_xs:
        refl = [(x + 1 + 4 * math.sin(k * 1.1 + x), 952 + k * 12) for k in range(10)]
        cv.fill([br.tapered(refl, 20, 6)], col(96, 98, 108), 0.4, blur=4)

        def post_c(xx, yy, a, x=x):
            c = mix(col(86, 64, 48), col(150, 112, 78), smooth(x - 6, x + 9, xx)[..., None])
            c = mix(c, col(70, 92, 70), smooth(920, 950, yy)[..., None] * 0.6)      # 물에 닿는 아랫단: 젖고 이끼
            return c * (0.9 + 0.15 * br.noise2(xx, yy, 3, 30, 88, 2))[..., None]
        dx_ = math.tan(math.radians(tilts[x])) * 120
        cv.fill([br.tapered([(x, 832), (x + 2 + dx_, 952)], 22, 19)], post_c)
        cv.fill([br.blob(x + 1, 952, 22, 4, int(x) % 997, 0.2)], col(220, 232, 236), 0.55, blur=1.5)  # 물에 닿는 테
    deck_top = br.edge_band(dock_x, w + 30, 792, 0.9, 55, 60, 8, down=False, far=812)
    sag_x = dock_x + 1500.0   # 살짝 내려앉은 판 하나(#166)
    deck_top = [(x, y + (2.5 if abs(x - sag_x) < 46 else 0.0)) if y < 800 else (x, y) for x, y in deck_top]
    plank_w = 46.0
    tone_rng = br.rng_for("ferry", "planks")
    tones = np.array([tone_rng.uniform(-1, 1) for _ in range(int(w / plank_w) + 4)], np.float32)

    def deck_col(xx, yy, a):
        idx = np.clip(((xx - dock_x) // plank_w).astype(int), 0, len(tones) - 1)
        grain = br.noise2(xx, yy, 90, 2.5, 56, 3)
        c = mix(col(150, 106, 70), col(196, 150, 104), (0.5 + 0.3 * tones[idx] + 0.3 * (grain - 0.5))[..., None])
        c = mix(c, WOOD_LIT, smooth(800, 792, yy)[..., None] * 0.8)
        u = ((xx - dock_x) / plank_w) % 1
        seam = np.clip(smooth(0.06, 0.0, u) + smooth(0.94, 1.0, u), 0, 1)
        return c * (1 - 0.45 * seam)[..., None]
    cv.fill([deck_top], deck_col)

    def beam_col(xx, yy, a):
        n = br.noise2(xx, yy, 160, 3, 58, 3)
        c = mix(col(98, 70, 50), col(130, 94, 64), n[..., None])
        c = mix(c, col(176, 136, 92), smooth(814, 810, yy)[..., None] * 0.8)
        return mix(c, col(58, 72, 62), smooth(826, 836, yy)[..., None] * 0.7)
    cv.fill([[(dock_x, 810), (w + 30, 810), (w + 30, 836), (dock_x, 836)]], beam_col)
    nails = [br.blob(x, 822, 2.2, 2.2, int(x) % 991, 0.05, 10) for x in np.arange(dock_x + 23, w, plank_w)]
    cv.fill(nails, col(64, 52, 44), 0.9)
    joints = [br.tapered([(x, 811), (x + 1, 835)], 2.2, 2.2) for x in (dock_x + 610, dock_x + 1330, dock_x + 2240)]  # 앞 보 이음새
    cv.fill(joints, col(56, 42, 34), 0.8)
    moss = []
    for _ in range(int(w / 40)):
        mx = rng.uniform(dock_x, w)
        moss.append(br.blob(mx, 836, rng.uniform(8, 26), rng.uniform(2, 5), rng.randint(0, 9999), 0.4, 20))
    cv.fill(moss, col(96, 128, 82), 0.7)
    layers["ground"] = cv.layer(0.0, 7)

    # ---------------------------------------------------------------- 하윤 뒤: 늙은 버드나무, 나룻배, 말뚝, 등불
    w = pa.layer_width(width, "props")
    cv = br.Canvas(w, "props")
    rng = br.rng_for("ferry", "props")
    wx = 170.0
    trunk = br.tapered([(wx, 800), (wx + 6, 680), (wx - 10, 560), (wx + 14, 470)], 76, 40)
    limbs = [br.tapered([(wx + 10, 500), (wx + 90, 410), (wx + 260, 330)], 26, 8),
             br.tapered([(wx, 520), (wx - 90, 430), (wx - 200, 380)], 22, 8),
             br.tapered([(wx + 12, 480), (wx + 40, 360), (wx + 80, 280)], 20, 6)]

    def bark(xx, yy, a):
        n = br.noise2(xx, yy, 6, 40, 61, 3)
        c = mix(col(84, 72, 62), col(122, 106, 90), n[..., None])
        return mix(c, col(236, 214, 176), smooth(wx + 8, wx + 36, xx)[..., None] * 0.75)
    cv.fill([trunk] + limbs, bark)
    cv.fill([br.blob(wx, 802, 120, 10, 67, 0.2)], col(70, 92, 70), 0.4, blur=6)
    inner, mids, lits, leaves_l, leaves_d = [], [], [], [], []
    for _ in range(170):  # 지붕: 가지 다발이 겹친 덩어리 — 안쪽은 짙고 해 쪽 가장자리가 밝다
        tx, ty = wx + rng.uniform(-260, 330), rng.uniform(230, 430)
        ln = rng.uniform(150, 380)
        sway = rng.uniform(-60, -10)
        p = [(tx + sway * (k / 8) ** 2 + 6 * math.sin(k * 0.9 + tx), ty + ln * k / 8) for k in range(9)]
        side = (tx - wx) / 300
        bucket = lits if side > 0.35 and rng.random() < 0.7 else (inner if rng.random() < 0.45 else mids)
        bucket.append(br.tapered(p, 2.6, 0.8))
        for k in range(7):
            t = 0.25 + k * 0.11
            lxp, lyp = tx + sway * t * t + 6 * math.sin(t * 8 * 0.9 + tx), ty + ln * t
            (leaves_l if bucket is lits or rng.random() < 0.2 else leaves_d).append(
                br.leaf(lxp, lyp, rng.uniform(9, 16), math.radians(100 + rng.uniform(-20, 20)), 0.28))
    cv.fill(inner + leaves_d, col(70, 104, 72), 0.95)
    cv.fill(mids, col(112, 150, 92), 0.9)
    cv.fill(lits + leaves_l, col(206, 228, 156), 0.9)
    hull = [(bx - 300, 744), (bx - 120, 750), (bx + 120, 749), (bx + 304, 738), (bx + 258, 768), (bx + 204, 792),
            (bx - 212, 793), (bx - 266, 770)]

    def hull_col(xx, yy, a):
        n = br.noise2(xx, yy, 140, 4, 62, 3)
        c = mix(col(78, 54, 40), col(120, 84, 56), n[..., None])
        plank = smooth(0.0, 0.08, np.abs(((yy - 746) / 11) % 1 - 0.5) - 0.42)
        c = c * (1 - 0.25 * plank)[..., None]
        c = mix(c, col(214, 168, 110), (smooth(bx + 120, bx + 300, xx) * smooth(790, 746, yy))[..., None] * 0.55)
        return mix(c, col(52, 64, 66), smooth(780, 793, yy)[..., None] * 0.6)
    cv.fill([hull], hull_col)
    cv.fill([br.tapered([(bx - 300, 744), (bx - 100, 750), (bx + 120, 749), (bx + 304, 738)], 8, 6)],
            lambda X, Y, a: mix(col(168, 126, 84), WOOD_LIT, smooth(bx - 300, bx + 300, X)[..., None]))  # 뱃전
    ribs = [br.tapered([(rx, 752), (rx + 3, 788)], 5, 4) for rx in np.arange(bx - 200, bx + 220, 70)]
    cv.fill(ribs, col(62, 44, 34), 0.8)
    cv.fill([br.tapered([(bx - 80, 764), (bx + 90, 764)], 9, 9)], col(92, 66, 48))
    cv.fill([br.tapered([(bx + 30, 768), (bx + 250, 732)], 7, 6), br.leaf(bx + 250, 734, 34, math.radians(-10), 0.3)], col(170, 130, 88))
    cv.fill([br.tapered([(bx + 286, 752), (bx + 296, 680)], 6, 5)], col(80, 60, 44))
    lamp = LAMP_OFF
    lamp = (bx + lamp[0], lamp[1])
    cv.fill([br.blob(*lamp, 150, 130, 63, 0.1)], LIGHT_GOLD, 0.42, blur=50)
    cv.fill([br.blob(*lamp, 46, 42, 69, 0.1)], col(255, 220, 150), 0.55, blur=12)
    lantern(cv, lamp[0], lamp[1], 1.0)
    cv.fill([br.blob(bx, 796, 300, 7, 65, 0.15)], col(40, 56, 80), 0.35, blur=5)
    cv.fill([br.tapered([(dock_x + 48, 794), (dock_x + 50, 700)], 18, 15)],
            lambda X, Y, a: mix(col(96, 72, 52), col(186, 146, 100), smooth(dock_x + 46, dock_x + 58, X)[..., None]))
    cv.fill([br.tapered([(dock_x + 50, 702), (dock_x + 56, 700)], 18, 18)], WOOD_LIT)
    rope = [(dock_x + 50 + (bx - 270 - dock_x - 50) * t, 712 + (768 - 712) * t + 26 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 16)]
    cv.fill([br.tapered(rope, 3, 3)], col(196, 176, 140))
    for x in post_lamp_xs(dock_x, w):  # 데크 난간 기둥과 등불
        cv.fill([br.tapered([(x, 794), (x, 704)], 14, 12)],
                lambda X, Y, a, x=x: mix(col(100, 76, 54), col(190, 150, 104), smooth(x - 3, x + 6, X)[..., None]))
        cv.fill([br.blob(x, POST_LAMP_Y, 90, 80, int(x), 0.1)], LIGHT_GOLD, 0.3, blur=30)
        lantern(cv, x, POST_LAMP_Y, 0.75)
    # 데크 위 소품(#163): 감은 밧줄, 상자, 기대 둔 노, 바구니. 엔딩 인물(1380)·막는 벽(1050)과는 떨어뜨린다.
    rope_coil(cv, DECK_PROPS["rope"], 794)
    crate(cv, DECK_PROPS["crate"], 794, 74, 54, 77)
    crate(cv, DECK_PROPS["crate"] + 60, 794, 50, 36, 78)
    oar_leaning(cv, DECK_PROPS["oar"] - 20, 794)
    basket(cv, DECK_PROPS["basket"], 794)
    sign_post(cv, SIGN_POST_X, 800)
    _sign_sprite()
    lil = Lilies()
    for _ in range(16):
        lil.plant(rng, rng.uniform(dock_x - 80, dock_x + 24), rng.uniform(792, 800), rng.uniform(60, 96), rng.randint(1, 2), rng.uniform(-8, 6))
    lil.paint(cv, "props", 0.15)
    cv.fill([br.blob(450, 700, 520, 140, 66, 0.2)], LIGHT_GOLD, 0.14, blur=60)
    layers["props"] = cv.layer(0.0, 8)

    # ---------------------------------------------------------------- 앞: 가까운 백합(흐리게, Fx_Sway로 바람에 흔들린다)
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
    near.paint(cv, "front", 0.55, 0.95, blur=5)
    # 데크 구간 앞 층(#166: 비어서 무대 세트 같았다) — 초점이 나간 하얀 물안개와 흩날리는 꽃잎 몇 장
    mist_band(cv, 1050, 70, 0.6, 61, color=col(255, 252, 246), x0=fend - 200)
    fp = []
    for _ in range(int((w - fend) / 260)):
        fp.append(br.leaf(rng.uniform(fend, w), rng.uniform(880, 1060), rng.uniform(16, 26), rng.uniform(0, math.tau), 0.35))
    cv.fill(fp, PETAL, 0.75, blur=3)
    layers["front"] = cv.layer(0.0, 9)

    # ---------------------------------------------------------------- 흐르는 물안개 띠(Fx_Mist, 강 층)
    mw = 2600
    cv = br.Canvas(mw, "fx_mist")
    rng = br.rng_for("ferry", "mist")
    blobs = []
    x = 0.0
    while x < mw:
        ww = rng.uniform(260, 620)
        blobs.append(br.blob(x + ww / 2, 690 + rng.uniform(-10, 10), ww * 0.6, rng.uniform(10, 22), rng.randint(0, 9999), 0.25))
        x += ww * rng.uniform(0.7, 1.4)
    cv.fill(br.wrapped(blobs, mw), col(255, 252, 244), 0.5, blur=14)
    layers["fx_mist"] = cv.layer(0.0, 12)
    return layers
