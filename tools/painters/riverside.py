"""5. 강가 (#157에서 예전 배치 없이 새로 그림 — docs/design.md "배경 화풍 기준", 붓 _brush.py).

느낄 것: 해가 막 진 푸른 황혼, 넓고 조용한 강. 빛은 하늘에서 오지 않고 **물에서 올라온다** — 물이 하늘을 비춘다.
따뜻한 빛 하나(왼쪽 낮게 남은 노을)와 차가운 빛 하나(오른쪽 위 초승달)가 강 위에 각자의 빛 길을 놓는다.
명암 세 단: 강 건너 산·언덕은 밝은 은빛 안개, 강물과 건너편 둑은 중간, 하윤이 걷는 젖은 조약돌 길과 맨 앞 갈대는 어둡다.
장면마다 시선 한 곳:
- 5-1 강가: 물안개 속 갈대 사이로 열린 강. 조용히 시작한다.
- 5-2 물그림자: 노을이 물에 비친 빛 길이 얕은 물가까지 내려와, 하윤 발밑 물이 화면에서 가장 밝은 거울이 된다.
- 5-3 징검다리: 둑이 끊기고 물살이 지나는 자리, 물살에 흰 테를 두른 디딤돌 일곱.
- 5-4 여울: 달빛 길이 여울에서 은빛으로 부서진다(물수제비 돌이 튀는 물). 물안개 위로 왜가리가 난다.

게임 자리와 맞춘 것(바꾸면 장소 씬 부품도 같이):
- 땅 층: 조약돌 길 792~864, 그 앞은 물(물수제비 돌이 닿는 물 y 930, StoneSkip.water_y).
- 5-2 얕은 물가(Reflection_5-2, x 2040 ± 380, 물 위 선 y 816): 길이 물에 잠겨 하윤이 비칠 거울 물이 된다.
- 5-3 징검다리(Gate_5-3 x 3510, 부탁 자리 3450 → 하늘이는 첫 돌 3570): 물길 x 3510~4470, 돌 x 3570 + 140k(일곱).
- 5-4 여울(Skip_5-4 x 6390): 하윤 오른쪽 앞 물(x 6700~7250, y 930)은 비워 둔다. 앞 층도 그 자리를 비운다.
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

AFTERGLOW = col(255, 196, 160)    # 왼쪽 낮게 남은 노을
AFTERGLOW_HOT = col(255, 226, 196)
MOON = col(226, 234, 250)         # 달빛(은빛)
HAZE = col(172, 180, 214)         # 물안개·먼 층(은빛 라벤더)
HAZE_WARM = col(226, 196, 206)    # 지평선 가까운 분홍 안개
DEEP = col(24, 32, 66)            # 가까운 그늘(남색)
WATER_HI = col(176, 168, 204)     # 하늘을 비춘 먼 물
WATER_LO = col(58, 76, 132)       # 가까운 깊은 물

FOG = {"horizon": 0.72, "far": 0.55, "hills": 0.38, "mid": 0.2, "near": 0.08, "ground": 0.0, "props": 0.0, "front": 0.0}

X51, X52, X53, X54 = 840.0, 2040.0, 3990.0, 6390.0
STONE_XS = [3570.0 + 140.0 * k for k in range(7)]
CH_X0, CH_X1 = 3510.0, 4470.0     # 징검다리 물길
SKIP_LANE = (6680.0, 7300.0)      # 물수제비 돌이 닿는 앞 물


def lx(world_x: float, layer: str) -> float:
    return pa.layer_x(world_x, layer)


def fogged(c, layer: str, yy=None, amount: float | None = None):
    f = FOG[layer] if amount is None else amount
    if yy is not None:
        f = np.clip(f + smooth(560, 700, yy) * 0.2 * (1 - f), 0, 1)[..., None]
        haze = mix(HAZE, HAZE_WARM, smooth(520, 660, yy)[..., None] * 0.6)
        return mix(c, haze, f)
    return mix(c, HAZE, f)


def gauss(x, c, w):
    return np.exp(-((x - c) / w) ** 2)


def ridge(x0: float, x1: float, y: float, amp: float, seed: int, scale: float, step: float = 8):
    xs = np.arange(x0 - step, x1 + step * 2, step)
    ys = y + amp * br.fbm1(xs, seed, scale, 4)
    return xs, ys


def land(xs, ys, bottom: float):
    pts = list(zip(xs.tolist(), ys.tolist()))
    return pts + [(float(xs[-1]), bottom), (float(xs[0]), bottom)]


def ry(xs, ys, x: float) -> float:
    return float(np.interp(x, xs, ys))


# ---------------------------------------------------------------- 물


def water_color(layer: str, top: float, glow_x: float, moon_x: float, seed: int, glow_w: float, moon_w: float,
                lo=WATER_LO, hi=WATER_HI, bright: float = 1.0):
    """강물 색: 하늘을 비춘다(먼 쪽 밝은 라벤더 → 가까운 쪽 남색). 노을 빛 길(따뜻)과 달빛 길(은빛)이
    가로 물결 결에 부서져 반짝인다."""

    def f(xx, yy, a):
        t = smooth(top, H, yy)
        c = mix(hi, lo, (t ** 0.7)[..., None])
        # 가로로 긴 물결 결(어둡고 밝은 띠가 번갈아)
        wave = br.noise2(xx, yy, 260, 3 + t * 9, seed, 3)
        c = c * (0.9 + 0.2 * wave)[..., None]
        sparkle = smooth(0.62, 0.8, br.noise2(xx, yy, 90 + t * 120, 2 + t * 4, seed + 7, 2))
        g = gauss(xx, glow_x, glow_w * (0.6 + 0.7 * t))
        c = mix(c, AFTERGLOW, (g * (0.42 - 0.18 * t))[..., None] * bright)
        c = mix(c, AFTERGLOW_HOT, (g * sparkle * 0.85)[..., None] * bright)
        m = gauss(xx, moon_x, moon_w * (0.5 + 0.8 * t))
        c = mix(c, MOON, (m * sparkle * 0.9)[..., None] * bright)
        c = mix(c, MOON, (m * 0.12)[..., None] * bright)
        return c

    return f


def streaks(cv: br.Canvas, rng, x0, x1, y0, y1, n, color, alpha, length=(30, 160), thick=(1.0, 3.0)):
    """물결 반짝임 획: 가로로 긴 가는 렌즈 모양. 멀수록(위) 짧고 가늘다."""
    polys = []
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        t = (y - y0) / max(y1 - y0, 1)
        ln = rng.uniform(*length) * (0.35 + t)
        th = thick[0] + (thick[1] - thick[0]) * t
        polys.append([(x, y), (x + ln * 0.5, y - th * 0.5), (x + ln, y + rng.uniform(-0.6, 0.6)), (x + ln * 0.5, y + th * 0.5)])
    if polys:
        cv.fill(polys, color, alpha)


def mist(cv: br.Canvas, rng, x0, x1, y, h, n, color, alpha, blur=18):
    """물안개: 납작하게 흔들린 덩어리를 흐리게 겹친다."""
    for _ in range(n):
        cx = rng.uniform(x0, x1)
        cv.fill([br.blob(cx, y + rng.uniform(-h * 0.3, h * 0.3), rng.uniform(160, 420), h * rng.uniform(0.18, 0.35),
                         rng.randint(0, 9999), 0.35)], color, alpha * rng.uniform(0.5, 1.0), blur=blur)


# ---------------------------------------------------------------- 풀·돌·나무


def reeds(cv: br.Canvas, rng, x: float, base: float, scale: float, dark, lit, n: int | None = None, heads: bool = True,
          lean_dir: float = -1.0, spread: float = 40.0):
    """갈대·부들: 끝이 가늘어지는 휜 잎, 몇 줄기 끝에 부들 이삭. 위쪽은 하늘빛을 받아 밝다."""
    polys, head_polys = [], []
    for _ in range(n or rng.randint(9, 16)):
        bx = x + rng.gauss(0, spread * scale)
        h = rng.uniform(150, 340) * scale
        lean = rng.uniform(0.05, 0.3) * h * lean_dir + rng.uniform(-0.08, 0.08) * h
        path = [(bx + lean * t * t, base - h * t) for t in np.linspace(0, 1, 9)]
        polys.append(br.tapered(path, max(2.0, 5.5 * scale), 0.6))
        if heads and rng.random() < 0.3:
            k = rng.uniform(0.62, 0.78)
            hx, hy = bx + lean * k * k, base - h * k
            head_polys.append(br.blob(hx, hy, 4.2 * scale + 1.2, 22 * scale + 4, rng.randint(0, 9999), 0.08, 24))
        elif rng.random() < 0.35:  # 휘어 꺾인 잎
            sx, sy = bx + lean * 0.3, base - h * 0.55
            d = rng.choice((-1, 1))
            p2 = [(sx + d * h * 0.28 * t, sy - h * 0.18 * math.sin(t * 2.4)) for t in np.linspace(0, 1, 7)]
            polys.append(br.tapered(p2, max(1.8, 4 * scale), 0.5))
    top = base - 340 * scale

    def f(xx, yy, a):
        t = smooth(base, top, yy)
        return mix(dark, lit, (t ** 1.6)[..., None])

    cv.fill(polys, f)
    if head_polys:
        cv.fill(head_polys, mix(dark, col(110, 78, 62), 0.55))


def rock(cv: br.Canvas, rng, x: float, base: float, rx: float, ry_: float, body, lit, wet: float = 0.0, moss: float = 0.0,
         light_dir: float = -1.0):
    """둥근 바위: 아래가 땅(물)에 닿아 평평하고, 빛 쪽 위 가장자리가 밝고, 젖은 곳은 하늘을 비춘다."""
    seed = rng.randint(0, 99999)
    poly = br.blob(x, base - ry_ * 0.55, rx, ry_, seed, 0.16, 64, flat_bottom=base)

    def f(xx, yy, a):
        u = (xx - x) / rx
        v = (yy - (base - ry_ * 0.55)) / ry_
        c = body * (0.85 + 0.25 * br.noise2(xx, yy, 18, 12, seed, 2))[..., None]
        litk = smooth(0.1, -0.85, v) * (0.55 + 0.45 * smooth(0.8, -0.8, u * -light_dir))
        c = mix(c, lit, (litk * 0.75)[..., None])
        c = mix(c, body * 0.55, smooth(0.0, 0.9, v)[..., None] * 0.6)
        if moss:
            mz = smooth(-0.2, -0.75, v) * smooth(0.45, 0.62, br.noise2(xx, yy, 14, 9, seed + 3, 2))
            c = mix(c, col(70, 98, 84), (mz * moss)[..., None])
        if wet:
            c = mix(c, WATER_HI * 0.9, (smooth(0.35, 0.95, v) * wet)[..., None])
        return c

    cv.fill([poly], f)


def willow(cv: br.Canvas, rng, x: float, base: float, h: float, body, lit, glow_side: float,
           wide: float | None = None, droop: float | None = None, density: float = 1.0, lean_k: float | None = None):
    """수양버들: 둥글게 솟은 머리에서 가는 가지가 사방으로 흘러내려 종 모양 윤곽을 만든다.
    가지는 머리 위쪽에서 시작해 바깥으로 살짝 휘었다가 물가 가까이까지 늘어지고, 끝이 들쭉날쭉하다.
    가지 사이로 두 갈래 줄기가 비친다. glow_side 쪽에서 오는 빛이 머리 위와 그쪽 가지를 밝힌다."""
    seed = rng.randint(0, 99999)
    lean = (lean_k if lean_k is not None else rng.uniform(-0.06, 0.06)) * h
    cx, cy = x + lean, base - h * 0.74
    cw, ch = h * (wide if wide is not None else rng.uniform(0.36, 0.46)), h * rng.uniform(0.2, 0.3)
    droop = droop if droop is not None else 0.38
    trunks = []
    for d in (-1, 1):
        path = [(x + d * h * 0.015 + (lean + d * h * 0.09) * t * t, base - h * 0.66 * t) for t in np.linspace(0, 1, 8)]
        trunks.append(br.tapered(path, h * 0.06, h * 0.02))
    cv.fill(trunks, body * 0.75)
    crown = [br.blob(cx + rng.uniform(-0.2, 0.2) * cw, cy, cw * rng.uniform(0.75, 0.95), ch, seed, 0.28, 64)]
    for _ in range(rng.randint(3, 7)):
        u = rng.uniform(-0.8, 0.8)
        crown.append(br.blob(cx + u * cw * 0.7, cy - ch * 0.6 * (1 - u * u), cw * rng.uniform(0.3, 0.45),
                             ch * rng.uniform(0.5, 0.8), rng.randint(0, 9999), 0.3, 40))
    strands = []
    n = int(h * 1.1 * density)
    for i in range(n):
        ang = math.pi * (0.04 + 0.92 * rng.random())  # 머리 둘레 위쪽 반원에서 시작
        u = -math.cos(ang)
        sx = cx + u * cw * 0.92
        sy = cy - math.sin(ang) * ch * 0.9
        out = u * cw * rng.uniform(0.12, 0.3)  # 바깥으로 흘렀다가
        floor = base - rng.uniform(4, droop * h) * (1 - abs(u) * 0.6)
        pts = []
        for t in np.linspace(0, 1, 10):
            px = sx + out * math.sin(min(t * 2.2, 1.0) * math.pi / 2) + rng.uniform(-1.5, 1.5)
            py = sy - ch * 0.15 * math.sin(min(t * 3, 1) * math.pi) + (floor - sy) * t ** 1.25
            pts.append((px, py))
        strands.append(br.tapered(pts, max(1.8, h * 0.012), 0.5))

    def sf(xx, yy, a):
        c = body * (0.85 + 0.25 * br.noise2(xx, yy, 5, 30, seed + 1, 2))[..., None]
        side = np.clip(0.5 + 0.5 * (xx - cx) / cw * glow_side, 0, 1)
        top = smooth(cy + h * 0.25, cy - ch, yy)
        return mix(c, lit, (top * (0.15 + 0.55 * side) * 0.75)[..., None])

    def cf(xx, yy, a):
        c = body * (0.82 + 0.3 * br.noise2(xx, yy, 8, 8, seed, 2))[..., None]
        top = smooth(cy + ch * 0.3, cy - ch * 1.3, yy)
        side = np.clip(0.5 + 0.5 * (xx - cx) / cw * glow_side, 0, 1)
        return mix(c, lit, (top * (0.35 + 0.5 * side) * 0.85)[..., None])

    cv.fill(crown, cf)
    cv.fill(strands, sf)
    return cx, cw


def alder(cv: br.Canvas, rng, x: float, base: float, h: float, body, lit, glow_side: float):
    """둑의 오리나무·관목: 줄기 하나에 둥근 잎 덩어리 몇. 버드나무 사이 둑을 끊어 준다."""
    seed = rng.randint(0, 99999)
    polys = [br.tapered([(x, base), (x + rng.uniform(-6, 6), base - h * 0.5)], h * 0.05, h * 0.02)]
    blobs = [br.blob(x + rng.uniform(-0.3, 0.3) * h, base - h * rng.uniform(0.45, 0.85), h * rng.uniform(0.16, 0.28),
                     h * rng.uniform(0.14, 0.22), rng.randint(0, 9999), 0.32, 40) for _ in range(rng.randint(3, 6))]
    cv.fill(polys, body * 0.8)

    def f(xx, yy, a):
        c = body * (0.85 + 0.25 * br.noise2(xx, yy, 6, 6, seed, 2))[..., None]
        top = smooth(base - h * 0.5, base - h * 1.05, yy)
        return mix(c, lit, (top * 0.55)[..., None])

    cv.fill(blobs, f)


def round_tree(cv: br.Canvas, rng, x: float, base: float, h: float, body, lit, glow_side: float):
    """둥근 머리 물푸레·참나무: 굵은 줄기 하나, 잎 덩어리가 겹친 넓은 머리. 버들의 종 모양과 실루엣을 바꾼다."""
    seed = rng.randint(0, 99999)
    tw = h * 0.07
    trunk = br.tapered([(x, base), (x + rng.uniform(-6, 6), base - h * 0.3), (x + rng.uniform(-10, 10), base - h * 0.45)], tw, tw * 0.45)
    cv.fill([trunk], body * 0.7)
    cx, cy, rw = x, base - h * 0.6, h * rng.uniform(0.42, 0.58)
    # 한 덩어리 머리(#163 평가 — 혹마다 위가 밝아 솜뭉치처럼 보였다): 큰 불규칙 실루엣 하나에 들쭉날쭉한 잎 무리 가장자리.
    asym = rng.uniform(-0.25, 0.25)
    blobs = [br.blob(cx + asym * rw * 0.4, cy, rw, h * rng.uniform(0.26, 0.34), seed, 0.42, 96)]
    for _ in range(rng.randint(4, 7)):
        u = rng.uniform(-1, 1)
        blobs.append(br.blob(cx + u * rw * 0.85, cy - h * 0.2 * (1 - u * u) + rng.uniform(-8, 8),
                             rw * rng.uniform(0.18, 0.3), h * rng.uniform(0.1, 0.16), rng.randint(0, 9999), 0.55, 36))

    def f(xx, yy, a):
        c = body * (0.88 + 0.18 * br.noise2(xx, yy, 7, 7, seed, 2))[..., None]
        top = smooth(cy - h * 0.18, cy - h * 0.42, yy)
        side = np.clip(0.5 + 0.5 * (xx - cx) / rw * glow_side, 0, 1)
        return mix(c, lit, (top * side * 0.3)[..., None])

    cv.fill(blobs, f)


def tall_poplar(cv: br.Canvas, rng, x: float, base: float, h: float, body, lit, glow_side: float):
    """미루나무: 가늘고 높은 기둥 머리. 둑 선에 세로 박자를 준다."""
    seed = rng.randint(0, 9999)
    w = h * rng.uniform(0.09, 0.13)
    # 불꽃 모양(#163 평가 — 매끈한 긴 타원이었다): 아래 1/3이 가장 넓고 끝이 뾰족하며 살짝 휜다. 외곽은 톱니로 흔든다.
    bend = rng.uniform(-0.06, 0.06) * h
    left, right = [], []
    ts = np.linspace(0, 1, 40)
    jls, jrs = br.fbm1(ts * 40.0, seed, 2.5, 2) * 5, br.fbm1(ts * 40.0, seed + 7, 2.5, 2) * 5
    for t, jl, jr in zip(ts, jls, jrs):
        yy_ = base - h * 0.08 - h * 0.92 * t
        wid = w * 1.25 * (math.sin(min(t / 0.33, 1) * math.pi / 2) if t < 0.33 else (1 - (t - 0.33) / 0.67) ** 0.8)
        wid = max(wid, 0.5)
        cxp = x + bend * t * t
        left.append((cxp - wid - jl, yy_))
        right.append((cxp + wid + jr, yy_))
    polys = [left + right[::-1]]
    polys.append(br.tapered([(x, base), (x, base - h * 0.2)], h * 0.025, h * 0.02))

    def f(xx, yy, a):
        c = body * (0.86 + 0.24 * br.noise2(xx, yy, 4, 14, seed, 2))[..., None]
        side = np.clip(0.5 + 0.5 * (xx - x) / w * glow_side, 0, 1)
        return mix(c, lit, (side * 0.45 * smooth(base - h * 0.1, base - h, yy))[..., None])

    cv.fill(polys, f)


def stone_bridge(cv: br.Canvas, x: float, base: float, w: float, h: float, body, lit, arches: int = 3):
    """먼 돌다리: 낮은 아치 셋. 다리 아래로 물빛이 비친다(아치 구멍은 비워 둔다)."""
    xs = np.linspace(x, x + w, 160)
    deck_top = base - h
    bottom = []
    for xv in xs:
        k = (xv - x) / w * arches
        u = k - math.floor(k) - 0.5
        ah = h * 0.72
        aw = 0.4
        depth = ah * math.sqrt(max(0.0, 1 - (u / aw) ** 2)) if abs(u) < aw else 0.0
        bottom.append(base - depth)
    top = [(float(xv), deck_top + 2 * math.sin(xv * 0.05)) for xv in xs]
    poly = top + list(zip(xs[::-1].tolist(), bottom[::-1]))

    def f(xx, yy, a):
        c = mix(body, lit, smooth(deck_top + 8, deck_top, yy)[..., None] * 0.7)
        return c * (0.92 + 0.12 * br.noise2(xx, yy, 6, 4, 77, 2))[..., None]

    cv.fill([poly], f)
    # 난간 기둥
    cv.fill([[(xv - 1.5, deck_top), (xv + 1.5, deck_top), (xv + 1.5, deck_top - 7), (xv - 1.5, deck_top - 7)]
             for xv in np.arange(x + 6, x + w, 14)], body)


def village(cv: br.Canvas, rng, x: float, ground, body, lit, window):
    """언덕 위 작은 마을: 가파른 지붕 집 몇 채와 첨탑 하나, 창 몇 개에 불."""
    polys, wins = [], []
    xx = x
    for k in range(rng.randint(5, 8)):
        hw = rng.uniform(14, 26)
        hh = rng.uniform(16, 26)
        g = ground(xx + hw) + 6
        j = rng.uniform(-1.5, 1.5)
        polys.append([(xx, g), (xx + j, g - hh), (xx + hw, g - hh - hw * rng.uniform(0.7, 1.0)),
                      (xx + hw * 2 - j, g - hh), (xx + hw * 2, g)])
        for _ in range(rng.randint(0, 2)):
            wx = xx + rng.uniform(4, hw * 2 - 8)
            wy = g - hh * rng.uniform(0.35, 0.7)
            wins.append([(wx, wy), (wx + 4, wy), (wx + 4, wy + 5), (wx, wy + 5)])
        xx += hw * 2 + rng.uniform(-4, 10)
        if k == 2:  # 첨탑
            g = ground(xx + 10) + 6
            polys.append([(xx, g), (xx, g - 46), (xx + 7, g - 90), (xx + 14, g - 46), (xx + 14, g)])
            xx += 18
    cv.fill(polys, body)
    cv.fill(wins, window)
    for p in wins:  # 창 불빛 번짐
        cv.fill([br.blob(p[0][0] + 2, p[0][1] + 2, 9, 7, 3, 0.1)], window, 0.25, blur=4)


def poplar(cv: br.Canvas, rng, x: float, base: float, h: float, color):
    seed = rng.randint(0, 9999)
    cv.fill([br.blob(x, base - h * 0.5, h * rng.uniform(0.09, 0.13), h * 0.5, seed, 0.18, 40, flat_bottom=base)], color)


# ---------------------------------------------------------------- 그리기


def paint(width: float, markers: dict[str, float]) -> dict[str, pa.Layer]:
    mk = markers.get
    x52, x53, x54 = mk("5-2", X52), mk("5-3", X53), mk("5-4", X54)
    layers: dict[str, pa.Layer] = {}

    # ------------------------------------------------ 하늘: 위는 짙은 푸른 저녁, 지평선은 노을빛. 노을은 5-2 쪽, 달은 5-4 쪽.
    w = pa.layer_width(width, "sky")
    cv = br.Canvas(w, "sky")
    gx = lx(x52, "sky") - 120
    mx, my = lx(x54, "sky") + 380, 170
    stops = [(0.0, col(26, 34, 78)), (0.25, col(52, 66, 124)), (0.45, col(112, 120, 178)),
             (0.56, col(178, 168, 204)), (0.62, col(232, 196, 196)), (0.68, col(244, 206, 186)), (1.0, col(170, 172, 206))]

    def sky_f(xx, yy, a):
        t = yy / H
        out = np.zeros(xx.shape + (3,), np.float32)
        for ch in range(3):
            out[:, :, ch] = np.interp(t, [s[0] for s in stops], [s[1][ch] for s in stops])
        g = np.exp(-((xx - gx) / 900) ** 2 - ((yy - 680) / 300) ** 2)
        out = mix(out, AFTERGLOW, (g * 0.75)[..., None])
        out = mix(out, AFTERGLOW_HOT, (np.exp(-((xx - gx) / 380) ** 2 - ((yy - 690) / 110) ** 2) * 0.7)[..., None])
        m = np.exp(-(((xx - mx) ** 2 + (yy - my) ** 2) / 120 ** 2))  # 둥근 달무리(넓으면 위쪽이 잘려 세로 빛기둥으로 보였다)
        out = mix(out, col(120, 136, 190), (m * 0.3)[..., None])
        return out

    cv.fill([[(-10, -10), (w + 10, -10), (w + 10, H + 10), (-10, H + 10)]], sky_f)
    rng = br.rng_for("riverside", "sky")
    stars = []
    for _ in range(140):
        sx, sy = rng.uniform(0, w), rng.uniform(10, 360) ** 1.0
        if abs(sx - gx) < 500 and sy > 220:
            continue
        r = rng.uniform(0.8, 2.0)
        stars.append([(sx, sy - r * 1.6), (sx + r * 0.5, sy), (sx, sy + r * 1.6), (sx - r * 0.5, sy)])
        stars.append([(sx - r * 1.6, sy), (sx, sy - r * 0.5), (sx + r * 1.6, sy), (sx, sy + r * 0.5)])
    cv.fill(stars, col(236, 240, 255), 0.75)
    # 초승달과 달무리
    cv.fill([br.blob(mx, my, 84, 84, 3, 0.02)], col(200, 210, 240), 0.1, blur=30)
    cv.fill([br.blob(mx, my, 60, 60, 4, 0.02)], col(220, 226, 246), 0.12, blur=16)

    def moon_f(xx, yy, a):
        d = np.sqrt((xx - (mx + 10)) ** 2 + (yy - (my - 6)) ** 2)
        return MOON * 1.06, smooth(20.5, 23.5, d)

    cv.fill([br.blob(mx, my, 26, 26, 5, 0.0, 64)], moon_f)
    layers["sky"] = cv.layer(0.0, 1)

    # ------------------------------------------------ 흐르는 구름 띠(#158): 낮고 긴 층구름. 아래쪽이 노을빛, 윗면은 푸른 그늘.
    # 장소 씬 Layers/Sky/Fx_Clouds(DriftLayer)가 왼쪽으로 천천히 민다. 양 끝이 이어진다.
    cw_ = 4096
    cv = br.Canvas(cw_, "fx_clouds")
    rng = br.rng_for("riverside", "clouds")
    for k in range(8):
        cx = (k + rng.uniform(0.1, 0.9)) * cw_ / 8
        cy = rng.uniform(300, 520)
        rx, ryy = rng.uniform(220, 560), rng.uniform(14, 34)
        seed = rng.randint(0, 9999)
        warm = rng.uniform(0.15, 0.8) * smooth(300, 520, cy)

        def cf(xx, yy, a, cy=cy, ryy=ryy, warm=warm, seed=seed):
            v = (yy - cy) / ryy
            base_c = mix(col(98, 104, 160), col(150, 146, 190), 0.5)
            under = smooth(-0.3, 0.9, v)
            c = mix(base_c, mix(col(214, 170, 186), AFTERGLOW, warm), (under * (0.4 + 0.6 * warm))[..., None])
            c = c * (0.94 + 0.1 * br.noise2(xx, yy, 60, 8, seed, 2))[..., None]
            return c, 0.55 + 0.4 * smooth(-1.0, 0.2, v)

        polys = [br.blob(cx, cy, rx, ryy, seed, 0.35, 90)]
        for _ in range(rng.randint(1, 3)):
            polys.append(br.blob(cx + rng.uniform(-rx * 0.6, rx * 0.6), cy + rng.uniform(-ryy, ryy * 0.4),
                                 rx * rng.uniform(0.3, 0.6), ryy * rng.uniform(0.7, 1.2), rng.randint(0, 9999), 0.3, 60))
        cv.fill(br.wrapped(polys, cw_), cf, 0.9, blur=3)
        # 가는 꼬리 구름(새털)
        tail = br.blob(cx + rx * rng.uniform(0.6, 1.2), cy - ryy * rng.uniform(1.5, 3), rx * 0.7, 3.5, seed + 1, 0.4, 60)
        cv.fill(br.wrapped([tail], cw_), mix(col(150, 146, 190), col(214, 170, 186), warm), 0.45, blur=2)
    layers["fx_clouds"] = cv.layer(0.0, 11)

    # ------------------------------------------------ 흐르는 물안개 띠(#158): 강 위에 낮게 깔려 천천히 흐른다(가운데 층 위).
    cv = br.Canvas(cw_, "fx_mist")
    rng = br.rng_for("riverside", "mistfx")
    for _ in range(26):
        mx_ = rng.uniform(0, cw_)
        cv.fill(br.wrapped([br.blob(mx_, rng.uniform(40, 70), rng.uniform(180, 480), rng.uniform(10, 24), rng.randint(0, 9999), 0.35, 60)], cw_),
                col(206, 210, 236), rng.uniform(0.18, 0.34), blur=14)
    layers["fx_mist"] = cv.layer(0.0, 12)

    # ------------------------------------------------ 지평선: 먼 푸른 산 두 겹, 노을 쪽 능선이 살짝 분홍.
    w = pa.layer_width(width, "horizon")
    cv = br.Canvas(w, "horizon")
    g_h = lx(x52, "horizon") - 100
    for y0, amp, seed, c0 in ((548, 90, 11, col(84, 96, 150)), (590, 50, 12, col(74, 86, 138))):
        xs, ys = ridge(-20, w + 20, y0, amp, seed, 520)

        def hf(xx, yy, a, c0=c0, ys0=y0):
            c = fogged(c0, "horizon", yy)
            c = mix(c, col(206, 170, 190), (gauss(xx, g_h, 700) * smooth(ys0 + 60, ys0 - 70, yy) * 0.35)[..., None])
            return c * (0.96 + 0.06 * br.noise2(xx, yy, 120, 40, seed, 2))[..., None]

        cv.fill([land(xs, ys, H + 20)], hf)
    layers["horizon"] = cv.layer(2.6, 2)

    # ------------------------------------------------ 먼 언덕: 강 건너 낮은 언덕, 미루나무 줄, 불 켜진 마을, 먼 돌다리.
    w = pa.layer_width(width, "far")
    cv = br.Canvas(w, "far")
    rng = br.rng_for("riverside", "far")
    xs, ys = ridge(-20, w + 20, 618, 22, 21, 380)
    body = fogged(col(66, 76, 120), "far")
    cv.fill([land(xs, ys, H + 20)], lambda X, Y, a: fogged(col(66, 76, 120), "far", Y))
    x = rng.uniform(40, 200)
    while x < w:
        for _ in range(rng.randint(2, 6)):
            poplar(cv, rng, x, ry(xs, ys, x) + 6, rng.uniform(46, 80), body)
            x += rng.uniform(10, 22)
        x += rng.uniform(160, 460)
    window = col(255, 210, 140)
    for vx in (lx(x53, "far") - 380, lx(x54, "far") + 260):
        village(cv, rng, vx, lambda gx_: ry(xs, ys, gx_), body * 0.97, body, window)
    stone_bridge(cv, lx(x53, "far") + 140, 640, 260, 26, fogged(col(90, 92, 122), "far"), fogged(col(170, 160, 186), "far"))
    mist(cv, rng, 0, w, 636, 50, int(w / 260), HAZE, 0.5, blur=14)
    layers["far"] = cv.layer(1.4, 3)

    # ------------------------------------------------ 구릉: 건너편 둑 뒤 나무 숲, 윗가장자리만 하늘빛을 받는다.
    w = pa.layer_width(width, "hills")
    cv = br.Canvas(w, "hills")
    rng = br.rng_for("riverside", "hills")
    hb = br.edge_band(-20, w + 20, 626, 16, 31, 240, 6, down=False, far=H + 20, bumps=9, bump_w=70)
    top_y = 628 - 26

    def hill_f(xx, yy, a):
        c = fogged(col(40, 54, 90), "hills", yy)
        c = c * (0.88 + 0.22 * br.noise2(xx, yy, 22, 18, 33, 3))[..., None]
        rim = smooth(top_y + 22, top_y - 4, yy)
        return mix(c, mix(col(170, 170, 206), col(214, 180, 196), gauss(xx, lx(x52, "hills"), 900)[..., None]), (rim * 0.45)[..., None])

    cv.fill([hb], hill_f)
    mist(cv, rng, 0, w, 644, 30, int(w / 240), HAZE, 0.45, blur=12)
    layers["hills"] = cv.layer(1.0, 4)

    # ------------------------------------------------ 가운데: 넓은 강과 건너편 둑(버드나무, 물레방앗간). 물이 하늘을 비춘다.
    w = pa.layer_width(width, "mid")
    cv = br.Canvas(w, "mid")
    rng = br.rng_for("riverside", "mid")
    wtop = 650.0
    g_m, m_m = lx(x52, "mid") - 60, lx(x54, "mid") + 230
    cv.fill([[(-20, wtop - 4), (w + 20, wtop - 4), (w + 20, H + 20), (-20, H + 20)]],
            water_color("mid", wtop, g_m, m_m, 41, 300, 150, hi=WATER_HI * 0.86, bright=1.1))
    # 건너편 둑 그림자(물에 비친 어두운 띠)와 둑
    bx_, by_ = ridge(-20, w + 20, 648, 2.5, 43, 200)
    trees = []
    mill_x = lx(x53, "mid") + 520
    # 나무는 무리 지어 선다(#158 — 같은 버들이 줄지어 도장처럼 보였다): 무리마다 키 큰 것 하나에 작은 것이 기대고,
    # 종류(버들·둥근 나무·미루나무·오리나무)와 크기·모양이 섞인다. 무리 사이로 둑과 물이 트인다.
    x = rng.uniform(40, 200)
    while x < w:
        if abs(x - mill_x) < 320:
            x = mill_x + 330
            continue
        lead = rng.choices(["willow", "round", "poplar"], [0.4, 0.4, 0.2])[0]
        n = rng.choice((1, 2, 2, 3, 3, 4))
        gx = x
        for k in range(n):
            kind = lead if k == 0 else rng.choices(["willow", "round", "alder", "poplar"], [0.3, 0.25, 0.35, 0.1])[0]
            if kind == "willow":
                th = rng.uniform(170, 260) if k == 0 else rng.uniform(110, 190)
            elif kind == "round":
                th = rng.uniform(140, 210) if k == 0 else rng.uniform(90, 150)
            elif kind == "poplar":
                th = rng.uniform(220, 320)
            else:
                th = rng.uniform(60, 120)
            if abs(gx - mill_x) > 300:
                trees.append((gx, th, kind))
            gx += rng.uniform(50, 130)
        for _ in range(rng.randint(1, 3)):  # 무리 발치의 낮은 덤불
            sbx_ = rng.uniform(x - 60, gx)
            if abs(sbx_ - mill_x) > 300:
                trees.append((sbx_, rng.uniform(40, 70), "alder"))
        x = gx + rng.uniform(260, 760)
    # 비친 나무: 물에 세로로 번진 어두운 그림자(물결에 가로로 조금 끊긴다)
    refl = []
    for tx, th, kind in trees:
        rw = th * {"willow": 0.45, "round": 0.4, "poplar": 0.12}.get(kind, 0.3)
        refl.append(br.blob(tx, wtop + th * 0.4, rw * 0.85, th * 0.42, rng.randint(0, 9999), 0.25, 48))
    refl.append(br.blob(mill_x + 60, wtop + 54, 110, 54, 9, 0.2))

    def refl_f(xx, yy, a):
        broken = 0.35 + 0.65 * smooth(0.3, 0.7, br.noise2(xx, yy, 60, 3.5, 47, 2))
        return col(40, 50, 92), (0.5 * broken * smooth(wtop + 230, wtop + 4, yy))

    cv.fill(refl, refl_f, blur=4)
    cv.fill([land(bx_, by_, wtop + 3)], fogged(col(34, 44, 74), "mid"))
    rim_lit = col(204, 186, 210)
    shrubs = []
    for _ in range(int(w / 70)):  # 둑의 낮은 덤불(둑 선을 흔든다)
        sx_ = rng.uniform(0, w)
        shrubs.append(br.blob(sx_, wtop - 2, rng.uniform(10, 46), rng.uniform(4, 16), rng.randint(0, 9999), 0.35, 24, flat_bottom=wtop + 2))
    cv.fill(shrubs, fogged(col(36, 48, 76), "mid"))
    for tx, th, kind in sorted(trees, key=lambda t: -t[1]):
        glow_side = -1.0 if tx > g_m else 1.0
        tint = rng.uniform(-0.06, 0.08)  # 나무마다 조금씩 다른 그늘 색
        body = fogged(col(34, 48, 76) * (1 + tint), "mid")
        if kind == "willow":
            shape = rng.choice(("tall", "wide", "trunk"))  # 버들마다 모양을 달리한다(#163 평가 — 셋이 같은 돔이었다)
            if shape == "wide":
                th *= 0.78
            willow(cv, rng, tx, wtop, th * rng.uniform(0.8, 1.2), body, rim_lit, glow_side,
                   wide={"tall": rng.uniform(0.24, 0.34), "wide": rng.uniform(0.5, 0.64), "trunk": rng.uniform(0.32, 0.44)}[shape],
                   droop={"tall": rng.uniform(0.4, 0.6), "wide": rng.uniform(0.3, 0.5), "trunk": rng.uniform(0.14, 0.24)}[shape],
                   density=rng.uniform(0.5, 1.2), lean_k=rng.uniform(-0.16, 0.16))
        elif kind == "round":
            round_tree(cv, rng, tx, wtop, th, fogged(col(30, 46, 72) * (1 + tint), "mid"), rim_lit, glow_side)
        elif kind == "poplar":
            tall_poplar(cv, rng, tx, wtop, th, fogged(col(40, 52, 82), "mid", amount=0.32), rim_lit, glow_side)
        else:
            alder(cv, rng, tx, wtop, th, fogged(col(30, 42, 70) * (1 + tint), "mid"), rim_lit, glow_side)
    # 물레방앗간(5-3 건너편, 강가의 따뜻한 초점 하나): 따뜻한 빛 번짐이 둑과 물을 물들이고,
    # 돌벽·가파른 지붕·굴뚝(연기는 장소 씬 Fx_MillSmoke)·불 켜진 창 셋·문 앞 등불·물가 바퀴와 작은 선창.
    S_ = 1.45
    halo = [br.blob(mill_x + 60 * S_, wtop - 40, 420, 150, 61, 0.2)]
    cv.fill(halo, lambda X, Y, a: (col(255, 190, 130), 0.22 * np.exp(-((X - mill_x - 90) / 260) ** 2 - ((Y - wtop + 50) / 110) ** 2)), blur=30)
    mb = fogged(col(104, 98, 120), "mid")

    def wall_f(X, Y, a):
        c = mb * (0.84 + 0.22 * br.noise2(X, Y, 7, 5, 51, 2))[..., None]
        stones = smooth(0.55, 0.62, br.noise2(X, Y, 9, 5, 52, 1))
        c = c * (1 - 0.12 * stones)[..., None]
        warm = np.exp(-((X - mill_x - 70) / 150) ** 2)
        return mix(c, col(206, 150, 120), (warm * 0.25 * smooth(wtop - 110, wtop, Y))[..., None])

    mwall = [[(mill_x, wtop), (mill_x - 1, wtop - 74 * S_), (mill_x + 122 * S_, wtop - 76 * S_), (mill_x + 124 * S_, wtop)]]
    cv.fill(mwall, wall_f)
    roof = [(mill_x - 14 * S_, wtop - 72 * S_), (mill_x + 60 * S_, wtop - 136 * S_), (mill_x + 138 * S_, wtop - 74 * S_)]
    cv.fill([roof], lambda X, Y, a: mix(fogged(col(60, 52, 78), "mid"), rim_lit, (smooth(wtop - 100 * S_, wtop - 136 * S_, Y) * 0.35)[..., None]))
    chim = (mill_x + 92 * S_, wtop - 124 * S_)
    cv.fill([[(chim[0] - 8, chim[1] + 26), (chim[0] + 9, chim[1] + 22), (chim[0] + 9, chim[1] - 8), (chim[0] - 8, chim[1] - 8)]],
            fogged(col(70, 60, 80), "mid"))
    for wx, wy in ((mill_x + 18 * S_, 48), (mill_x + 52 * S_, 48), (mill_x + 92 * S_, 48), (mill_x + 60 * S_, 94)):
        cv.fill([br.blob(wx + 12, wtop - wy * S_ + 10, 34, 26, 7, 0.1)], col(255, 196, 124), 0.32, blur=8)
        cv.fill([[(wx, wtop - wy * S_ - 6), (wx + 20, wtop - wy * S_ - 6), (wx + 20, wtop - wy * S_ + 20), (wx, wtop - wy * S_ + 20)]],
                lambda X, Y, a: mix(col(255, 226, 160), col(240, 160, 90), smooth(wtop - 90, wtop - 20, Y)[..., None]))
        cv.fill([[(wx + 9, wtop - wy * S_ - 6), (wx + 11, wtop - wy * S_ - 6), (wx + 11, wtop - wy * S_ + 20), (wx + 9, wtop - wy * S_ + 20)]],
                col(90, 66, 70))
        if wy < 60:  # 창빛이 물에 세로로 흔들린다
            cv.fill([br.blob(wx + 10, wtop + 40, 7, 34, int(wx), 0.25)], col(255, 206, 140), 0.55, blur=3)
            streaks(cv, rng, wx - 14, wx + 34, wtop + 8, wtop + 90, 10, col(255, 220, 160), 0.7, (8, 30))
    door = (mill_x + 70 * S_, wtop)
    cv.fill([[(door[0] - 10, door[1]), (door[0] - 10, door[1] - 30), (door[0] + 10, door[1] - 30), (door[0] + 10, door[1])]], col(70, 50, 56))
    lamp = (door[0] + 22, wtop - 34)
    cv.fill([br.blob(lamp[0], lamp[1], 24, 24, 9, 0.05)], col(255, 200, 120), 0.35, blur=8)
    cv.fill([br.blob(lamp[0], lamp[1], 4, 5, 9, 0.05)], col(255, 236, 180))
    # 선창: 물 위 짧은 널판과 말뚝
    dk = (mill_x + 110 * S_, wtop + 4)
    cv.fill([[(dk[0], dk[1]), (dk[0] + 120, dk[1] + 2), (dk[0] + 120, dk[1] + 8), (dk[0], dk[1] + 6)]], col(70, 56, 64))
    cv.fill([[(dk[0] + px, dk[1]), (dk[0] + px + 5, dk[1]), (dk[0] + px + 5, dk[1] + 26), (dk[0] + px, dk[1] + 26)] for px in (10, 60, 110)],
            col(48, 40, 54))
    R = 46 * S_
    wc = (mill_x - 30 * S_, wtop - R * 0.38)  # 아래 1/3이 물에 잠긴다
    ring = [(wc[0] + math.cos(a) * R, wc[1] + math.sin(a) * R) for a in np.linspace(0, math.tau, 64)]
    inner = [(wc[0] + math.cos(a) * (R - 9), wc[1] + math.sin(a) * (R - 9)) for a in np.linspace(math.tau, 0, 64)]
    wheel = fogged(col(58, 52, 66), "mid")
    cv.fill([ring + inner], wheel)
    # 굵은 나무 살 여섯과 넓은 날개판(#163 평가 — 가는 바큇살이 자전거 바퀴 같았다)
    cv.fill([br.tapered([(wc[0], wc[1]), (wc[0] + math.cos(a) * (R - 2), wc[1] + math.sin(a) * (R - 2))], 11, 8)
             for a in np.linspace(0.3, math.tau + 0.3, 6, endpoint=False)], wheel)
    cv.fill([br.blob(wc[0], wc[1], 12, 12, 67, 0.05)], wheel * 0.8)
    pw = 11
    paddles = [[(wc[0] + math.cos(a) * (R - 14) + math.cos(a + 1.57) * pw, wc[1] + math.sin(a) * (R - 14) + math.sin(a + 1.57) * pw),
                (wc[0] + math.cos(a) * (R + 14) + math.cos(a + 1.57) * pw, wc[1] + math.sin(a) * (R + 14) + math.sin(a + 1.57) * pw),
                (wc[0] + math.cos(a) * (R + 14) - math.cos(a + 1.57) * pw, wc[1] + math.sin(a) * (R + 14) - math.sin(a + 1.57) * pw),
                (wc[0] + math.cos(a) * (R - 14) - math.cos(a + 1.57) * pw, wc[1] + math.sin(a) * (R - 14) - math.sin(a + 1.57) * pw)]
               for a in np.linspace(0, math.tau, 10, endpoint=False)]
    cv.fill(paddles, lambda X, Y, a: mix(wheel * 1.15, rim_lit, (smooth(wc[1], wc[1] - R, Y) * 0.25)[..., None]))
    # 물에 잠긴 아래쪽을 물빛으로 덮는다
    sub = [[(wc[0] - R - 24, wtop + 2), (wc[0] + R + 24, wtop + 2), (wc[0] + R + 24, wc[1] + R + 24), (wc[0] - R - 24, wc[1] + R + 24)]]
    cv.fill(sub, lambda X, Y, a: (water_color("mid", wtop, g_m, m_m, 41, 300, 150, hi=WATER_HI * 0.86, bright=1.1)(X, Y, a), smooth(wtop - 1, wtop + 8, Y) * 0.92))
    cv.fill([br.blob(wc[0], wtop + 4, 70, 9, 66, 0.3)], col(210, 216, 240), 0.5, blur=3)  # 바퀴 아래 흰 물살
    reeds(cv, rng, mill_x + 260 * S_, wtop + 2, 0.25, fogged(col(40, 50, 70), "mid"), rim_lit, 14)
    # 강 가운데 모래톱: 갈대 몇 포기와 수련, 물 위 화면을 끊어 준다(빛 길·물레방앗간은 피한다)
    for sbx in (lx(x52, "mid") + 900, lx(x54, "mid") - 700, lx(x53, "mid") - 900):
        if sbx < 80 or sbx > w - 80 or abs(sbx - mill_x) < 500 or abs(sbx - g_m) < 400 or abs(sbx - m_m) < 300:
            continue
        sy_ = wtop + 46
        cv.fill([br.blob(sbx, sy_, 130, 7, int(sbx), 0.25, 60, flat_bottom=sy_ + 3)], fogged(col(70, 72, 96), "mid"))
        cv.fill([br.blob(sbx + 6, sy_ + 6, 140, 4, int(sbx) + 1, 0.3)], col(160, 160, 200), 0.35, blur=2)
        reeds(cv, rng, sbx + rng.uniform(-40, 40), sy_ + 1, 0.22, fogged(col(36, 46, 68), "mid"), rim_lit, 10)
        pads = [br.blob(sbx + rng.uniform(-200, 200), sy_ + rng.uniform(10, 40), rng.uniform(8, 14), 2.5, rng.randint(0, 999), 0.1, 20)
                for _ in range(7)]
        cv.fill(pads, col(60, 86, 92))
    # 물에 비친 별(위쪽 잔잔한 물)
    stars_w = []
    for _ in range(int(w / 60)):
        sx_, sy2 = rng.uniform(0, w), rng.uniform(wtop + 10, wtop + 70)
        stars_w.append(br.blob(sx_, sy2, rng.uniform(1.5, 3.5), 0.9, rng.randint(0, 999), 0.1, 10))
    cv.fill(stars_w, col(220, 226, 250), 0.55)
    # 물결: 빛 길 안은 밝게 부서지고, 나머지는 은은하게
    streaks(cv, rng, 0, w, wtop + 6, H, int(w / 7), col(214, 216, 238), 0.35, (24, 120))
    streaks(cv, rng, g_m - 260, g_m + 260, wtop + 4, 800, 140, AFTERGLOW_HOT, 0.7, (14, 70))
    streaks(cv, rng, m_m - 150, m_m + 150, wtop + 4, 820, 110, col(240, 244, 255), 0.8, (10, 60))
    mist(cv, rng, 0, w, wtop + 14, 34, int(w / 260), col(200, 204, 230), 0.26, blur=16)
    layers["mid"] = cv.layer(0.6, 5)

    # ------------------------------------------------ 가까운 물가: 길 바로 뒤 얕은 물, 잠긴 돌, 갈대 무리, 수련 잎.
    w = pa.layer_width(width, "near")
    cv = br.Canvas(w, "near")
    rng = br.rng_for("riverside", "near")
    keep = [lx(x52, "near"), lx(x53, "near"), lx(x54, "near")]

    def shore_f(xx, yy, a):  # 길 가까이 갈수록 물이 어두워진다(가까운 그늘)
        t = smooth(730, 800, yy)
        c = mix(col(78, 92, 146), col(40, 52, 96), t[..., None])
        return c, 0.0 + t * 0.75

    cv.fill([[(-20, 720), (w + 20, 720), (w + 20, 806), (-20, 806)]], shore_f)
    x = rng.uniform(0, 300)
    while x < w:
        if all(abs(x - k) > 460 for k in keep):
            for _ in range(rng.randint(1, 3)):
                rock(cv, rng, x + rng.uniform(-90, 90), rng.uniform(782, 794), rng.uniform(16, 32), rng.uniform(10, 16),
                     col(54, 60, 88), col(140, 140, 176), wet=0.3)
            pads = []
            for _ in range(rng.randint(3, 7)):
                px, py = x + rng.uniform(-170, 170), rng.uniform(752, 784)
                pr = rng.uniform(10, 20)
                pads.append(br.blob(px, py, pr, pr * 0.28, rng.randint(0, 9999), 0.08, 28))
            cv.fill(pads, lambda X, Y, a: mix(col(50, 82, 76), col(110, 138, 120), smooth(0.4, 0.8, br.noise2(X, Y, 8, 3, 9, 1))[..., None]))
            for p in pads[: rng.randint(0, 2)]:
                cx_, cy_ = p[0][0] - 10, p[0][1] - 3
                cv.fill([br.leaf(cx_, cy_, 8, a_, 0.45) for a_ in (-2.4, -1.9, -1.2, -0.7)], col(244, 236, 240))
            reeds(cv, rng, x + rng.uniform(-60, 60), 796, rng.uniform(0.45, 0.7), col(38, 50, 66), col(150, 150, 180))
        x += rng.uniform(420, 900)
    mist(cv, rng, 0, w, 760, 36, int(w / 300), col(196, 200, 228), 0.28, blur=14)
    layers["near"] = cv.layer(0.3, 6)

    # ------------------------------------------------ 땅: 젖은 조약돌 길과 그 앞 물. 5-2 얕은 물가, 5-3 징검다리.
    w = pa.layer_width(width, "ground")
    cv = br.Canvas(w, "ground")
    rng = br.rng_for("riverside", "ground")
    g_g, m_g = x52 - 40, x54 + 560
    # 앞 물(길 아래부터 화면 끝까지)
    cv.fill([[(-20, 798), (w + 20, 798), (w + 20, H + 20), (-20, H + 20)]],
            water_color("ground", 800, g_g, m_g, 61, 300, 220, lo=col(30, 42, 86), hi=col(92, 104, 156), bright=0.9))
    # 길: 물가에 잠기는 곳(5-2)과 물길(5-3)은 끊는다
    seg = [(-20.0, x52 - 430), (x52 + 430, CH_X0 - 20), (CH_X1 + 20, w + 20)]
    for a0, a1 in seg:
        xs = np.arange(a0, a1 + 8, 8)
        top = 792 + 3 * br.fbm1(xs, 71, 120, 3)
        bot = 866 + 6 * br.fbm1(xs, 72, 90, 3)
        # 끝은 둥글게 물에 잠긴다
        k0 = np.clip((xs - a0) / 90, 0, 1)
        k1 = np.clip((a1 - xs) / 90, 0, 1)
        end = np.minimum(k0 if a0 > 0 else 1, k1 if a1 < w else 1)
        top = top + (1 - np.sqrt(end)) * 30
        bot = bot - (1 - np.sqrt(end)) * 40
        poly = list(zip(xs.tolist(), top.tolist())) + list(zip(xs[::-1].tolist(), bot[::-1].tolist()))

        def path_f(xx, yy, a):
            n = br.noise2(xx, yy, 16, 9, 73, 3)
            c = mix(col(62, 66, 92), col(108, 110, 136), n[..., None])
            c = mix(c, col(40, 44, 70), smooth(820, 866, yy)[..., None] * 0.6)
            return c

        cv.fill([poly], path_f)
    # 조약돌: 작은 덩어리를 색 무리로 나눠 한꺼번에 칠하고, 위쪽에 젖은 반짝임.
    groups = [[], [], []]
    shines = []
    for _ in range(int(w / 2.2)):
        x = rng.uniform(0, w)
        if x52 - 400 < x < x52 + 400 or CH_X0 - 10 < x < CH_X1 + 10:
            continue
        y = rng.uniform(800, 862)
        if br.noise2(np.array([[x]]), np.array([[y]]), 140, 30, 75, 2)[0, 0] > 0.62:  # 모래색 빈자리
            continue
        r = (rng.uniform(2.5, 7) if rng.random() < 0.85 else rng.uniform(9, 15)) * (0.7 + (y - 800) / 100)
        groups[rng.randrange(3)].append(br.blob(x, y, r * 1.3, r * 0.7, rng.randint(0, 99999), 0.22, 16))
        if rng.random() < 0.1:  # 젖은 반짝임은 드물게(#163 평가 — 물방울무늬 천처럼 보였다)
            shines.append(br.blob(x - r * 0.3, y - r * 0.35, r * 0.45, r * 0.15, rng.randint(0, 9999), 0.1, 12))
    for gcol, poly in zip((col(84, 86, 110), col(124, 122, 140), col(64, 70, 96)), groups):
        cv.fill(poly, lambda X, Y, a, gcol=gcol: gcol * (0.8 + 0.3 * smooth(860, 800, Y))[..., None])
    cv.fill(shines, col(190, 196, 224), 0.45)
    # 길 위쪽 젖은 어두운 테두리와 풀 몇 포기(자로 그은 가로선을 끊는다)
    for a0, a1 in seg:
        xs = np.arange(a0, a1 + 8, 8)
        top = 792 + 3 * br.fbm1(xs, 71, 120, 3)
        wet = list(zip(xs.tolist(), (top - 1).tolist())) + list(zip(xs[::-1].tolist(), (top + 5 + 3 * br.fbm1(xs[::-1], 76, 40, 2)).tolist()))
        cv.fill([wet], col(34, 40, 66), 0.6, blur=1.5)
        tufts = []
        for _ in range(int((a1 - a0) / 160)):
            tx_ = rng.uniform(a0 + 60, a1 - 60)
            for _ in range(rng.randint(3, 6)):
                hgt = rng.uniform(8, 20)
                tufts.append(br.tapered([(tx_ + rng.uniform(-6, 6), 795), (tx_ + rng.uniform(-10, 4), 795 - hgt)], 2.2, 0.4))
        cv.fill(tufts, col(52, 64, 80))
    # 물가 거품 선(길 아래 끝)
    fx = np.arange(-20, w + 20, 6)
    fy = 866 + 6 * br.fbm1(fx, 72, 90, 3)
    foam = []
    for i in range(0, len(fx) - 1, 3):
        if rng.random() < 0.7:
            foam.append([(fx[i], fy[i] + 2), (fx[i] + rng.uniform(10, 26), fy[i] + 2.5), (fx[i] + 12, fy[i] + 5)])
    cv.fill(foam, col(190, 196, 226), 0.5)
    # 5-2 얕은 물가: 길이 물에 잠겨 하늘(노을)을 비춘다. 물 아래 젖은 모래와 돌이 비친다.
    sx0, sx1 = x52 - 470, x52 + 470
    sxs = np.arange(sx0, sx1 + 6, 6)
    stop = 796 + 3 * br.fbm1(sxs, 81, 140, 2)
    shallow = list(zip(sxs.tolist(), stop.tolist())) + [(sx1, 896), (sx0, 896)]

    def shallow_f(xx, yy, a):
        t = smooth(796, 880, yy)
        edge = np.minimum(smooth(sx0, sx0 + 160, xx), smooth(sx1, sx1 - 160, xx))
        sand = mix(col(96, 92, 108), col(66, 66, 90), t[..., None])
        sky = mix(col(232, 196, 196), col(152, 150, 196), t[..., None])
        g = gauss(xx, g_g, 220)
        sky = mix(sky, AFTERGLOW_HOT, (g * (0.55 - 0.3 * t))[..., None])
        wave = br.noise2(xx, yy, 220, 2.5, 83, 3)
        c = mix(sand, sky, (0.72 + 0.18 * wave)[..., None])
        return c, edge * smooth(892, 846, yy)

    cv.fill([shallow], shallow_f)
    under = []
    for _ in range(80):  # 물 아래 조약돌(흐릿하게)
        x, y = rng.uniform(sx0 + 40, sx1 - 40), rng.uniform(806, 872)
        r = rng.uniform(4, 9)
        under.append(br.blob(x, y, r * 1.3, r * 0.6, rng.randint(0, 9999), 0.2, 14))
    cv.fill(under, col(88, 84, 110), 0.35, blur=1.2)
    streaks(cv, rng, sx0 + 60, sx1 - 60, 800, 878, 60, col(255, 236, 220), 0.55, (16, 80), (0.8, 2.0))
    # 5-3 징검다리: 물길(둑이 끊긴 자리)에 물살, 돌 일곱. 물은 오른쪽(하류)으로 흐른다.
    cxs = np.arange(CH_X0 - 30, CH_X1 + 36, 6)
    ctop = 786 + 3 * br.fbm1(cxs, 91, 100, 2)
    chan = list(zip(cxs.tolist(), ctop.tolist())) + [(CH_X1 + 30, 888), (CH_X0 - 30, 888)]
    chan_c = water_color("ground", 786, -9999, -9999, 93, 1, 1, lo=col(44, 58, 104), hi=col(118, 128, 176))
    cv.fill([chan], lambda X, Y, a: (chan_c(X, Y, a), smooth(884, 846, Y) * np.minimum(smooth(CH_X0 - 40, CH_X0 + 30, X), smooth(CH_X1 + 40, CH_X1 - 30, X))))
    flow = []
    for _ in range(90):
        x, y = rng.uniform(CH_X0, CH_X1), rng.uniform(792, 876)
        ln = rng.uniform(30, 110)
        flow.append(br.tapered([(x, y), (x + ln * 0.5, y + rng.uniform(-1.5, 1.5)), (x + ln, y + rng.uniform(-2, 2))], 2.2, 0.4))
    cv.fill(flow, col(190, 200, 236), 0.4)
    # 돌마다 폭·높이·기울기·높낮이가 다르고 윗선이 각졌다(#163 평가 — 같은 알약 일곱이 버튼처럼 줄 섰다). 가운데 x는 그대로.
    srng = br.rng_for("riverside", "stones")
    for sx in STONE_XS:
        rw, rh = srng.uniform(40, 75), srng.uniform(14, 23)
        by = 824 + srng.uniform(-6, 6)
        cv.fill([br.blob(sx - 4, by - 8, rw + 16, 12, int(sx), 0.3)], col(196, 206, 238), 0.4, blur=2)  # 돌 둘레 흰 물살
        for k in range(srng.randint(2, 3)):  # 하류로 갈라지는 짧은 물살
            yk = by - 8 + srng.uniform(-6, 8)
            x0 = sx + rw * 0.7
            cv.fill([br.tapered([(x0, yk), (x0 + srng.uniform(30, 50), yk + srng.uniform(-2, 3)), (x0 + srng.uniform(70, 120), yk + srng.uniform(-3, 4))], 3.5, 0.4)],
                    col(206, 214, 244), 0.5)
        tilt = math.radians(srng.uniform(-4, 4))
        n_ = srng.randint(6, 9)
        pts = []
        for i in range(n_):
            a = math.pi + math.pi * i / (n_ - 1)  # 윗반원(왼→오)
            r = srng.uniform(0.82, 1.08)
            px, py = math.cos(a) * rw * r, math.sin(a) * rh * 2 * r
            pts.append((sx + px * math.cos(tilt) - py * math.sin(tilt), by - rh * 0.3 + px * math.sin(tilt) + py * math.cos(tilt)))
        pts += [(sx + rw * 0.92, by + 2), (sx - rw * 0.9, by + 2)]
        seed_ = srng.randint(0, 9999)
        mz_x = sx + srng.uniform(-0.5, 0.5) * rw

        def stone_f(xx, yy, a, sx=sx, by=by, rh=rh, rw=rw, seed_=seed_, mz_x=mz_x):
            v = (yy - (by - rh)) / (rh * 1.6)
            c = col(70, 70, 92) * (0.85 + 0.25 * br.noise2(xx, yy, 14, 9, seed_, 2))[..., None]
            c = mix(c, col(168, 166, 192), (smooth(0.45, -0.3, v) * 0.6)[..., None])
            c = mix(c, col(70, 98, 84), (np.exp(-((xx - mz_x) / (rw * 0.4)) ** 2) * smooth(0.4, -0.2, v) * 0.6)[..., None])
            return mix(c, WATER_HI * 0.85, (smooth(0.6, 1.0, v) * 0.45)[..., None])

        cv.fill([pts], stone_f)
    # 앞 물: 물결 반짝임과 달빛 길(5-4), 비친 하늘
    streaks(cv, rng, 0, w, 880, H, int(w / 9), col(150, 160, 210), 0.35, (40, 200), (1.2, 3.5))
    streaks(cv, rng, m_g - 260, m_g + 260, 880, H, 160, col(236, 242, 255), 0.7, (20, 110), (1.2, 3.5))
    streaks(cv, rng, g_g - 300, g_g + 300, 880, H, 110, AFTERGLOW_HOT, 0.5, (20, 110), (1.2, 3.5))
    layers["ground"] = cv.layer(0.0, 7)

    # ------------------------------------------------ 하윤 뒤 물건: 큰 갈대 무리, 이끼 바위, 매어 둔 작은 배(나루터 복선).
    w = pa.layer_width(width, "props")
    cv = br.Canvas(w, "props")
    rng = br.rng_for("riverside", "props")
    x = rng.uniform(80, 300)
    while x < w:
        if abs(x - x53) > 640 and abs(x - x52) > 520 and abs(x - x54) > 300:
            reeds(cv, rng, x, 798, rng.uniform(0.55, 0.8), col(30, 38, 58), col(122, 124, 164), spread=50)
        x += rng.uniform(560, 1300)
    for rx_ in (1250.0, 5420.0):
        rock(cv, rng, rx_, 800, 92, 58, col(54, 58, 84), col(156, 150, 180), moss=0.8)
        reeds(cv, rng, rx_ + 70, 800, 0.4, col(30, 38, 58), col(120, 122, 160), 8, heads=False)
    bx = 4980.0  # 매어 둔 작은 나룻배(빈 배): 말뚝에 밧줄
    hull = [(bx - 120, 774), (bx + 118, 772), (bx + 96, 800), (bx - 92, 802)]

    def hull_f(xx, yy, a):
        c = mix(col(110, 84, 70), col(56, 44, 50), smooth(776, 800, yy)[..., None])
        return c * (0.9 + 0.15 * br.noise2(xx, yy, 40, 3, 101, 2))[..., None]

    cv.fill([hull], hull_f)
    cv.fill([[(bx - 120, 772), (bx + 118, 770), (bx + 116, 777), (bx - 117, 779)]], col(170, 140, 120))
    cv.fill([br.blob(bx, 806, 130, 6, 3, 0.2)], col(20, 26, 50), 0.4, blur=3)
    cv.fill([br.tapered([(bx + 168, 806), (bx + 166, 760), (bx + 165, 700)], 12, 9)], col(70, 56, 52))
    rope = [(bx + 110 + 56 * t, 776 - 60 * t + 18 * math.sin(t * math.pi)) for t in np.linspace(0, 1, 10)]
    cv.fill([br.tapered(rope, 2.6, 2.0)], col(176, 156, 136))
    # 물가 살림살이(#163): 하윤 뒤 길가에 작게. 게임 자리(5-2 물가, 5-3 물길, 조약돌 6050, 여울 6390)는 피한다.
    wood, wood_lit = col(66, 54, 58), col(176, 150, 140)
    # 꽂아 둔 낚싯대와 양동이(5-1 쪽)
    fx_ = 640.0
    cv.fill([br.tapered([(fx_, 806), (fx_ - 70, 700), (fx_ - 170, 588)], 5, 1.6)], wood)
    line = [(fx_ - 170 + 6 * t, 588 + 200 * t * t + 10 * math.sin(t * 3)) for t in np.linspace(0, 1, 14)]
    cv.fill([br.tapered(line, 1.0, 1.0)], col(190, 196, 220), 0.55)
    cv.fill([br.blob(fx_ - 160, 790, 3, 2.4, 41, 0.1, 10)], col(220, 90, 70))  # 찌
    bx_, by_ = 700.0, 806.0
    bucket = [(bx_ - 18, by_ - 34), (bx_ + 18, by_ - 34), (bx_ + 14, by_), (bx_ - 14, by_)]
    cv.fill([bucket], lambda xx, yy, a: mix(col(86, 96, 120), col(40, 46, 70), smooth(bx_ - 18, bx_ + 18, xx)[..., None] * 0.7))
    cv.fill([[(bx_ - 19, by_ - 36), (bx_ + 19, by_ - 36), (bx_ + 19, by_ - 31), (bx_ - 19, by_ - 31)]], col(150, 158, 188))
    cv.fill([br.tapered([(bx_ - 16, by_ - 34), (bx_ - 8, by_ - 52), (bx_ + 8, by_ - 52), (bx_ + 16, by_ - 34)], 1.6, 1.6)], col(130, 136, 164))
    # 조약돌 탑(누가 쌓아 둔 돌 네 개)
    cx_ = 1420.0
    y = 806.0
    for k, (rw, rh) in enumerate(((26, 11), (21, 9), (16, 8), (10, 7))):
        rock(cv, rng, cx_ + rng.uniform(-3, 3), y, rw, rh * 1.6, col(80, 84, 110), col(184, 182, 206), wet=0.1)
        y -= rh * 1.55
    # 말뚝과 감긴 밧줄(5-2와 물길 사이)
    mx_ = 2960.0
    cv.fill([br.tapered([(mx_, 808), (mx_ + 2, 730)], 13, 11)], wood)
    cv.fill([br.tapered([(mx_ + 5, 806), (mx_ + 6, 732)], 3, 3)], wood_lit, 0.5)
    coils = [br.tapered([(mx_ - 30 + 60 * t, 802 - 6 * math.sin(t * math.pi) - k * 4) for t in np.linspace(0, 1, 10)], 3.2, 3.2) for k in range(3)]
    coils.append(br.tapered([(mx_ - 6, 790), (mx_ - 2, 760), (mx_ + 4, 754)], 3, 3))
    cv.fill(coils, col(170, 150, 128))
    # 이끼 바위 위 개구리(5-4 앞 큰 바위)
    fgx, fgy = 5440.0, 705.0
    frog = [br.blob(fgx, fgy, 15, 9, 51, 0.08, 24), br.blob(fgx + 12, fgy - 7, 8, 6, 52, 0.08, 18),
            br.blob(fgx - 10, fgy + 5, 9, 4, 53, 0.1, 14)]
    cv.fill(frog, col(42, 60, 62))
    cv.fill([br.blob(fgx + 15, fgy - 11, 2.4, 2.4, 54, 0.05, 10)], col(220, 214, 150))
    cv.fill([br.blob(fgx + 2, fgy - 7, 10, 2.4, 55, 0.1, 12)], col(120, 150, 150), 0.6)
    # 말려 둔 그물(장대 둘 사이에 늘어진 그물코) — 여울 지나 끝 쪽
    n0, n1 = 7180.0, 7440.0
    poles = [br.tapered([(n0, 808), (n0 - 4, 640)], 8, 6), br.tapered([(n1, 808), (n1 + 3, 650)], 8, 6)]
    cv.fill(poles, wood)
    mesh = []
    tops = lambda t: 646 + 60 * math.sin(t * math.pi) * 0.9
    for k in range(9):
        t = k / 8
        x = n0 + (n1 - n0) * t
        mesh.append(br.tapered([(x, tops(t)), (x + rng.uniform(-4, 4), 700 + 50 * math.sin(t * math.pi))], 1.2, 1.2))
    for row in range(5):
        pts = [(n0 + (n1 - n0) * t, tops(t) + row * 12 + 8 * math.sin(t * math.pi) * row / 4) for t in np.linspace(0, 1, 14)]
        mesh.append(br.tapered(pts, 1.2, 1.2))
    cv.fill(mesh, col(52, 56, 84), 0.8)
    cv.fill(mesh, col(170, 172, 200), 0.25)  # 젖은 그물에 하늘빛
    cv.fill([br.tapered([(n0, 646), (n0 + 130, 700), (n1, 652)], 2.4, 2.4)], col(70, 62, 70))
    corks = [br.blob(n0 + (n1 - n0) * t, tops(t) + 2, 5, 3.4, 60 + k, 0.1, 12) for k, t in enumerate(np.linspace(0.1, 0.9, 6))]
    cv.fill(corks, col(196, 140, 96))
    # 등불 매단 굽은 장대(등은 장소 씬 Fx_Lantern이 매달아 흔든다)
    lpx = 6960.0
    cv.fill([br.tapered([(lpx, 808), (lpx - 6, 640), (lpx + 8, 596)], 9, 6), br.tapered([(lpx + 6, 600), (lpx + 58, 604)], 5, 4)], col(48, 42, 54))
    layers["props"] = cv.layer(0.0, 8)

    # ------------------------------------------------ 앞: 흐린 갈대와 물가 바위의 실루엣(하윤을 가리지 않게 듬성듬성, 5-4 물은 비운다).
    w = pa.layer_width(width, "front")
    cv = br.Canvas(w, "front")
    rng = br.rng_for("riverside", "front")
    lane0, lane1 = lx(SKIP_LANE[0], "front") - 300, lx(SKIP_LANE[1], "front") + 300
    x = rng.uniform(300, 700)
    while x < w:
        # 하윤 발치 앞(마커 자리)은 비우고, 검은 둥근 바위는 두지 않는다(#163 평가 — 화면 아래 가운데 정체 모를 덩어리였다).
        clear = all(abs(x - lx(k, "front")) > 520 for k in (X51, x52, x53, x54))
        if not (lane0 < x < lane1) and clear:
            reeds(cv, rng, x, H + 30, rng.uniform(0.9, 1.3), col(16, 20, 38), col(54, 60, 92), spread=60)
            if rng.random() < 0.5:  # 납작하고 넓은 짙은 남색 바위(아래로 크게 잘린다)
                rx_ = x + rng.choice((-1, 1)) * rng.uniform(260, 420)
                cv.fill([br.blob(rx_, H + 14, rng.uniform(200, 260), 34, rng.randint(0, 9999), 0.3, 64)], col(29, 34, 66))
        x += rng.uniform(1000, 1900)
    layers["front"] = cv.layer(3.5, 9)
    return layers
