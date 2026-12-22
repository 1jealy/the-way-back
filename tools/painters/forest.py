"""4. 빛이 많은 숲 (#154에서 새로 그림 — docs/design.md "배경 화풍 기준").

느낄 것: 해 진 직후, 큰 숲 안에 들어선 작은 아이. 무섭지 않고 경이롭다. 빛은 위에서, 오른쪽 위에서 비스듬히 내린다.
명암 세 단: 먼 숲은 밝은 금빛 안개(역광), 가운데 줄기는 중간, 하윤 바로 뒤와 맨 앞은 어둡다. 그래서 아이와 빛이 도드라진다.
장면마다 시선 한 곳:
- 4-1 숲 입구: 하늘이 열린 숲 밖(왼쪽)에서 잎 덮개 아래로 들어선다. 굵은 줄기 둘이 문처럼 선다.
- 4-2 빛 갈림길: 덤불 벽의 입구 셋. 입구마다 빛줄기가 내리고 땅에 빛 웅덩이. 어느 쪽인지는 그림이 알려 주지 않는다.
- 4-3 빈터: 잎 덮개가 열려 하늘이 보이고 가장 큰 빛. 꽃.
- 4-4 숲 끝: 줄기가 성글어지고 푸른 안개 너머가 밝다(다음은 강가).

게임 자리와 맞춘 것(바꾸면 장소 씬 부품도 같이):
- 4-2 갈림길 두 번(placeholder_art.FOREST_FORKS): 이끼 바위(갈림길 x), 덤불 벽, 입구 셋(바위 + 329·629·929 / 300·600·900).
  막는 덤불(Gate.art prop_thicket)은 벽 끝 x 4300·5800에 하윤 앞으로 따로 그린다.
- 4-3 빈터(x 6120~6266): ClearingLight가 빛기둥을 따로 그린다. 여기는 열린 하늘과 빛 웅덩이만.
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
GY = pa.GROUND_Y

# 빛과 공기
LIGHT = col(255, 216, 150)     # 해빛(금빛)
LIGHT_HOT = col(255, 238, 200)
HAZE = col(150, 190, 178)      # 먼 숲 안개(밝은 청록)
HAZE_GOLD = col(226, 206, 150)  # 지평선 쪽 금빛 안개
SHADE = col(20, 42, 44)        # 가까운 그늘(청록 검정)
DEEP = col(10, 24, 24)

# 층마다 안개에 얼마나 묻히나(0 = 제 색, 1 = 안개). 명암 세 단을 여기서 정한다.
FOG = {"horizon": 0.86, "far": 0.66, "hills": 0.46, "mid": 0.26, "near": 0.1, "props": 0.0, "front": 0.0}


def lx(world_x: float, layer: str) -> float:
    return pa.layer_x(world_x, layer)


def fogged(c, layer: str, yy=None):
    """색을 그 층의 안개에 묻는다. yy를 주면 아래(땅 근처)일수록 안개가 짙다."""
    f = FOG[layer]
    if yy is not None:
        f = np.clip(f + smooth(500, 780, yy) * 0.18 * (1 - f), 0, 1)[..., None]
        haze = mix(HAZE, HAZE_GOLD, smooth(420, 700, yy)[..., None] * 0.6)
        return mix(c, haze, f)
    return mix(c, HAZE, f)


def canopy_open(layer_px: float, layer: str) -> float:
    """잎 덮개가 열린 정도(0~1): 숲 입구(왼쪽 끝)와 4-3 빈터. 층 좌표로 재서 화면에서 같은 폭으로 열린다."""
    o = 1 - smooth(200, 1100, layer_px - lx(0, layer) + 960)
    o = max(o, math.exp(-((layer_px - lx(6266, layer)) / 560) ** 4))
    return float(o)


# ---------------------------------------------------------------- 나무


def trunk(cv: br.Canvas, rng, x: float, base: float, w: float, top: float, layer: str,
          body=None, rim: float = 1.0, roots: bool = True, moss: float = 0.0):
    """너도밤나무 줄기. 아래가 넓게 퍼지고(뿌리 자리) 위로 조금 가늘어지며 살짝 굽는다.
    색: 빛 쪽(오른쪽) 가장자리가 금빛, 왼쪽은 그늘, 세로 나무껍질 결, 아래는 이끼."""
    body = col(52, 72, 66) if body is None else body
    bend = rng.uniform(-0.05, 0.05) * (base - top)
    seed = rng.randint(0, 99999)
    n = 40
    ts = np.linspace(0, 1, n)

    def center(t):
        return x + bend * t * t + w * 0.06 * br.fbm1(np.asarray(t) * 900 + seed, seed, 300, 2)

    def half(t):
        return w * 0.5 * (1 - 0.22 * t) * (1 + 0.55 * np.exp(-np.asarray(t) * (base - top) / (w * 0.9)))

    ys = base - (base - top) * ts
    cx, hw = center(ts), half(ts)
    poly = list(zip((cx - hw).tolist(), ys.tolist())) + list(zip((cx + hw).tolist(), ys.tolist()))[::-1]
    polys = [poly]
    if roots:  # 땅으로 뻗는 뿌리 두세 갈래
        for d in (-1, 1):
            for _ in range(rng.randint(1, 2)):
                ln = w * rng.uniform(0.7, 1.5)
                sx = x + d * w * 0.35
                path = [(sx + d * ln * k / 6, base - w * 0.35 * (1 - k / 6) ** 1.6 + 3) for k in range(7)]
                polys.append(br.tapered(path, w * 0.32, 3))

    def f(xx, yy, a):
        t = np.clip((base - yy) / (base - top), 0, 1)
        u = (xx - center(t)) / np.maximum(half(t), 1)
        bark = br.noise2(xx * 1.0, yy, 5 + w * 0.05, 90, seed, 3)
        c = body * (0.82 + 0.3 * bark)[..., None]
        c = mix(c, body * 0.55, smooth(0.1, -0.9, u)[..., None])            # 왼쪽 그늘
        lit = smooth(0.55, 0.98, u) * rim * (0.45 + 0.55 * smooth(900, 150, yy))
        c = mix(c, LIGHT, (lit * 0.7)[..., None])                            # 오른쪽 금빛 가장자리
        if moss:
            mz = smooth(base - (base - top) * 0.28, base - 10, yy) * smooth(0.6, -0.4, u)
            mz = mz * smooth(0.35, 0.6, br.noise2(xx, yy, 26, 60, seed + 3))
            c = mix(c, mix(col(48, 80, 52), col(96, 132, 70), smooth(-0.2, 0.8, u)[..., None]), (mz * moss)[..., None])
        return fogged(c, layer, yy)

    cv.fill(polys, f)


def fir(cv: br.Canvas, rng, x: float, base: float, h: float, color):
    """먼 전나무: 층층이 처진 가지, 가지 끝이 흔들린다. 단 수·폭·기울기·꼭대기 굽음을 나무마다 섞는다(도장처럼 안 보이게)."""
    polys = []
    tiers = rng.randint(6, 12)
    slim = rng.uniform(0.13, 0.26)         # 가늘고 뾰족한 것 / 넓게 퍼진 것
    tilt = rng.uniform(-0.07, 0.07)        # 줄기가 살짝 기운다
    droop_k = rng.uniform(0.05, 0.11)
    for k in range(tiers):
        t0 = k / tiers
        y = base - h * (0.1 + t0 * 0.9)
        cx = x + tilt * (base - y)
        hw = h * slim * (1 - t0) ** rng.uniform(0.9, 1.3) * rng.uniform(0.82, 1.15) + 3
        droop = h * droop_k * rng.uniform(0.7, 1.3)
        jl, jr = rng.uniform(-0.15, 0.1) * hw, rng.uniform(-0.1, 0.15) * hw
        polys.append([(cx + jl - hw, y + droop), (cx - hw * 0.4, y + droop * 0.4), (cx, y - h * 0.05),
                      (cx + hw * 0.4, y + droop * 0.4), (cx + jr + hw, y + droop), (cx, y + droop * 0.7)])
    polys.append([(x - h * 0.012, base), (x + h * 0.012, base), (x + h * 0.012, base - h * 0.15), (x - h * 0.012, base - h * 0.15)])
    cv.fill(polys, color)


BACKLIT = col(170, 186, 92)   # 해를 등진 잎이 비쳐 보이는 금빛 초록


def _edge_glow(a: np.ndarray, r: float) -> np.ndarray:
    """모양 안쪽 가장자리(0~1): 덮개에서 흐린 덮개를 뺀다. 역광 테두리에 쓴다."""
    from PIL import Image, ImageFilter
    im = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))
    return np.clip(a - np.asarray(im).astype(np.float32) / 255.0, 0, 1) * 2.2


def canopy(cv: br.Canvas, layer: str, y: float, amp: float, seed: int, dark, lit_leaves: int, rng, bump: float = 34,
           scale: float = 1.0, swell: float = 0.0):
    """위를 덮는 잎. swell > 0이면 군데군데 큰 잎 덩어리가 아래로 처진다(덮개 아래 끝이 한 줄로 고르지 않게, #158). 열린 곳(canopy_open)에서는 위로 걷힌다.
    아래 가장자리는 크기가 제각각인 잎 덩어리: 위는 그늘, 아래·가장자리는 해를 등져 금빛 초록으로 비친다(역광)."""
    step = 8
    xs = np.arange(-40, cv.w + 48, step)
    ys = y + amp * br.fbm1(xs, seed, 260, 4)
    if swell:
        ys = ys + swell * np.clip(br.fbm1(xs, seed + 50, 1300, 2) * 1.6, 0, None) ** 1.3
    op = np.array([canopy_open(x, layer) for x in xs])
    ys = ys - op * (ys + 80 * scale + 60)
    poly = list(zip(xs.tolist(), ys.tolist())) + [(cv.w + 48, -60), (-40, -60)]

    def f(xx, yy, a):
        n = br.noise2(xx, yy, 120, 60, seed + 1, 3)
        c = dark * (0.7 + 0.5 * n)[..., None]
        holes = br.noise2(xx, yy, 30, 22, seed + 2, 3)  # 잎 사이로 하늘이 비치는 구멍
        c = mix(c, HAZE_GOLD, (smooth(0.68, 0.8, holes) * 0.6)[..., None])
        return fogged(c, layer)
    cv.fill([poly], f)
    # 잎 덩어리: 뒤(크고 어둡게) → 앞(작고 가장자리가 밝게) 두 겹
    for depth in (0, 1):
        x = rng.uniform(-60, 0)
        blobs = []
        while x < cv.w + 60:
            ey = float(np.interp(x, xs, ys))
            r = rng.uniform(46, 110) * scale * (1.15 if depth == 0 else 0.8)
            if ey + r * 0.5 > -10:
                cy = ey + r * (0.05 if depth == 0 else 0.35) + rng.uniform(-10, 10)
                blobs.append((x, cy, r, r * rng.uniform(0.55, 0.75)))
            x += r * rng.uniform(0.9, 1.5)
        for bx, by, rx, ry in blobs:
            bs = rng.randint(0, 99999)
            m = cv.mask([br.blob(bx, by, rx, ry, bs, 0.3, 64)])
            if m is None:
                continue

            def cf(xx, yy, a, by=by, ry=ry, bs=bs):
                v = np.clip((yy - (by - ry)) / (2 * ry), 0, 1)
                n = br.noise2(xx, yy, 22, 16, bs, 3)
                c = dark * (0.75 + 0.45 * n)[..., None] * (1.0 if depth else 0.85)
                lit = smooth(0.5, 1.0, v) * smooth(0.35, 0.7, n) * (0.55 if depth else 0.35)
                c = mix(c, BACKLIT, lit[..., None])
                rim = np.clip(_edge_glow(a, 3 * scale), 0, 1) * smooth(0.3, 0.9, v)
                c = mix(c, mix(BACKLIT, LIGHT_HOT, 0.4), (rim * 0.8)[..., None])
                return fogged(c, layer)
            cv.fill(None, cf, m=m)
    # 덩어리 아래로 삐져나온 낱잎: 대부분 그늘, 몇 장은 빛이 비친다
    leaves_dark, leaves_lit = [], []
    for _ in range(lit_leaves):
        ex = rng.uniform(0, cv.w)
        ey = float(np.interp(ex, xs, ys)) + 40 * scale
        if ey < 10:
            continue
        for _ in range(rng.randint(2, 5)):
            px, py = ex + rng.uniform(-24, 24) * scale, ey + rng.uniform(-6, 26) * scale
            lf = br.leaf(px, py, rng.uniform(9, 16) * scale, math.radians(rng.uniform(50, 130)))
            (leaves_lit if rng.random() < 0.3 else leaves_dark).append(lf)
    cv.fill(leaves_dark, fogged(dark * 1.05, layer))
    cv.fill(leaves_lit, fogged(BACKLIT, layer), 0.9)
    # 늘어진 덩굴
    vines = []
    for _ in range(int(cv.w / 300)):
        ex = rng.uniform(0, cv.w)
        ey = float(np.interp(ex, xs, ys)) + 50 * scale
        if ey < 20:
            continue
        ln = rng.uniform(60, 240) * scale
        path = [(ex + 8 * math.sin(k * 0.6), ey + ln * k / 10) for k in range(11)]
        vines.append(br.tapered(path, 1.6 * scale, 0.8))
        for k in range(3, 11, 3):
            px, py = path[k]
            vines.append(br.leaf(px, py, rng.uniform(6, 10) * scale, math.radians(rng.choice([30, 150]) + rng.uniform(-20, 20))))
    cv.fill(vines, fogged(col(44, 64, 48), layer), 0.55)


def mist_band(cv: br.Canvas, y: float, h: float, alpha: float, seed: int, color=None):
    """땅 위에 낮게 깔린 안개 띠(가로로 길고 군데군데 짙다)."""
    rng = br.rng_for("mist", seed)
    shapes = []
    x = -200.0
    while x < cv.w + 200:
        w = rng.uniform(300, 900)
        shapes.append(br.blob(x + w / 2, y + rng.uniform(-h * 0.3, h * 0.3), w * 0.6, h * rng.uniform(0.4, 0.8), rng.randint(0, 9999), 0.2))
        x += w * rng.uniform(0.5, 0.9)
    cv.fill(shapes, HAZE_GOLD if color is None else color, alpha, blur=h * 0.5)


def bokeh(cv: br.Canvas, rng, n: int, y0: float, y1: float):
    """초점이 나간 빛 동그라미(렌즈에 맺힌 빛). 맨 앞 층에만."""
    soft, ring = [], []
    for _ in range(n):
        x, y, r = rng.uniform(0, cv.w), rng.uniform(y0, y1), rng.uniform(14, 46)
        soft.append(br.blob(x, y, r, r, rng.randint(0, 9999), 0.01, 40))
    cv.fill(soft, LIGHT_HOT, 0.16, blur=2.5)


def fern(polys: list, rng, x: float, base: float, size: float, lean: float = 0.0, fronds=(4, 7)):
    """고사리: 활처럼 휜 잎줄기, 줄기마다 끝으로 갈수록 작아지는 잎."""
    for _ in range(rng.randint(*fronds)):
        a = math.radians(rng.uniform(-155, -25) + lean)
        ln = size * rng.uniform(0.6, 1.0)
        pts = []
        for i in range(12):
            t = i / 11
            pts.append((x + math.cos(a) * ln * t, base + math.sin(a) * ln * t + ln * 0.55 * t * t))
        polys.append(br.tapered(pts, max(2.0, size * 0.03), 1.0))
        for i in range(1, 11):
            px, py = pts[i]
            nx, ny = pts[i + 1][0] - px, pts[i + 1][1] - py
            ang = math.atan2(ny, nx)
            lf = size * 0.16 * (1 - i / 12)
            for d in (-1, 1):
                polys.append(br.leaf(px, py, lf, ang + d * 1.1, 0.3))


def shaft(cv: br.Canvas, x_top: float, w_top: float, w_bot: float, lean: float, y_bot: float, strength: float, blur: float = 22):
    """빛줄기: 위가 진하고 땅에 가까워질수록 옅어진다."""
    poly = [(x_top - w_top / 2, -30), (x_top + w_top / 2, -30), (x_top + lean + w_bot / 2, y_bot), (x_top + lean - w_bot / 2, y_bot)]

    def f(xx, yy, a):
        fade = 0.35 + 0.65 * smooth(y_bot, 0, yy)
        c = np.broadcast_to(LIGHT_HOT, xx.shape + (3,))
        return c, fade
    cv.fill([poly], f, strength, blur)


def pool(cv: br.Canvas, x: float, y: float, rx: float, ry: float, strength: float, seed: int):
    """땅에 떨어진 빛 웅덩이(가장자리가 흔들린 모양, 흐리게)."""
    cv.fill([br.blob(x, y, rx, ry, seed, 0.25)], LIGHT, strength, blur=ry * 0.5)


def motes(cv: br.Canvas, rng, x0, x1, y0, y1, n, alpha=0.9):
    glow, core = [], []
    for _ in range(n):
        px, py, r = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(1.5, 3.6)
        glow.append(br.blob(px, py, r * 4, r * 4, rng.randint(0, 9999), 0.05, 16))
        core.append(br.blob(px, py, r, r, rng.randint(0, 9999), 0.05, 12))
    cv.fill(glow, LIGHT, 0.22 * alpha, blur=5)
    cv.fill(core, LIGHT_HOT, alpha)


# ---------------------------------------------------------------- 갈림길


def moss_rock(cv: br.Canvas, x: float, seed: int, s: float = 1.0):
    """이끼 바위: 땅에 묻힌 덩어리, 위는 이끼, 빛 쪽(오른쪽 위)이 밝다."""
    base = 806
    rx, ry = 150 * s, 120 * s
    cy = base - ry * 0.62
    # 덩어리 셋이 겹친 울퉁불퉁한 바위(타원 하나면 회색 알처럼 보였다)
    polys = [br.blob(x, cy, rx, ry, seed, 0.3, 80, flat_bottom=base),
             br.blob(x + rx * 0.55, cy + ry * 0.28, rx * 0.55, ry * 0.62, seed + 7, 0.32, 60, flat_bottom=base),
             br.blob(x - rx * 0.5, cy + ry * 0.12, rx * 0.6, ry * 0.75, seed + 11, 0.3, 60, flat_bottom=base)]
    m = cv.mask(polys)

    def f(xx, yy, a):
        u, v = (xx - x) / rx, (yy - cy) / ry
        n = br.noise2(xx, yy, 40, 30, seed, 3)
        crack = smooth(0.48, 0.52, br.noise2(xx, yy, 18, 60, seed + 4, 2)) * 0.25
        c = mix(col(62, 60, 46), col(107, 110, 85), smooth(-0.8, 0.9, u - v * 0.8)[..., None])  # 따뜻한 갈녹색
        c = c * (0.82 + 0.32 * n - crack)[..., None]
        top = smooth(0.0, -0.6, v + 0.25 * (br.noise2(xx, yy, 30, 20, seed + 1, 2) - 0.5) * 4)
        moss = mix(col(62, 92, 52), col(146, 170, 90), smooth(-0.6, 0.8, u - v)[..., None])
        c = mix(c, moss, top[..., None])
        rim = np.clip(_edge_glow(a, 5), 0, 1) * smooth(-0.2, 0.7, u - v)   # 해 쪽(오른쪽 위) 밝은 테
        c = mix(c, LIGHT, (rim * 0.75)[..., None])
        c = mix(c, c * 0.5, smooth(0.45, 1.0, v)[..., None])  # 땅에 닿는 아래 그늘
        return c
    cv.fill(None, f, m=m)
    # 이끼에 돋은 작은 풀
    rng = br.rng_for("rock", seed)
    blades = []
    for _ in range(26):
        bx = x + rng.uniform(-rx * 0.6, rx * 0.7)
        by = cy - ry * 0.75 + abs(bx - x) / rx * ry * 0.5 + rng.uniform(-4, 8)
        h = rng.uniform(8, 20)
        blades.append(br.tapered([(bx, by), (bx + rng.uniform(-4, 6), by - h)], 3, 0.6))
    cv.fill(blades, col(120, 160, 84))
    cv.fill([br.blob(x + rx * 0.1, base + 4, rx * 1.5, 12, seed + 3, 0.1)], col(14, 24, 18), 0.5, blur=8)  # 땅 그늘


def thicket_wall(cv: br.Canvas, x0: float, x1: float, entrances: list[float], seed: int):
    """덤불 벽: 위가 들쭉날쭉한 잎 덩어리. 입구는 잎 테두리를 두른 굴이고, 안쪽 깊은 곳이 희미하게 밝다
    (길이 이어진다는 표시. 셋 다 같아서 어느 입구가 맞는지는 알려 주지 않는다)."""
    rng = br.rng_for("thicket", seed)
    top = 360
    xs = np.arange(x0, x1 + 6, 6)
    ph = xs / 120 + br.fbm1(xs, seed + 5, 260, 3) * 3.5
    amp = 22 + 26 * (br.fbm1(xs, seed + 9, 400, 2) + 1) / 2
    ys = top + 40 * br.fbm1(xs, seed, 260, 3) - amp * np.sqrt(np.abs(np.sin(ph * math.pi)))  # 크기가 제각각인 잎 덩어리 혹
    end = np.maximum(smooth(x0 + 220, x0, xs), smooth(x1 - 220, x1, xs))
    ys = ys + (806 - ys) * end ** 1.6  # 양 끝은 둥글게 땅으로 내려앉는다
    wall = list(zip(xs.tolist(), ys.tolist())) + [(x1, 812), (x0, 812)]

    def f(xx, yy, a):
        n = br.noise2(xx, yy, 46, 36, seed, 4)
        c = mix(col(18, 40, 36), col(42, 78, 58), n[..., None])
        c = mix(c, col(98, 128, 76), (smooth(470, 360, yy) * smooth(0.55, 0.85, n) * 0.8)[..., None])  # 위쪽 빛 받은 잎
        c = mix(c, DEEP, smooth(640, 812, yy)[..., None] * 0.5)
        return c
    cv.fill([wall], f)
    # 잎 결: 벽 전체에 낱잎(어두운 잎 + 빛 쪽 잎)
    dark, lit = [], []
    for _ in range(int((x1 - x0) * 1.6)):
        px = rng.uniform(x0 + 40, x1 - 40)
        e_y = float(np.interp(px, xs, ys)) + 14
        py = rng.uniform(e_y, 790)
        if any(abs(px - e) < 80 and py > 480 for e in entrances):
            continue
        lf = br.leaf(px, py, rng.uniform(10, 18), math.radians(rng.uniform(0, 360)))
        if rng.random() < 0.22 * (1 - (py - top) / 300):
            lit.append(lf)
        else:
            dark.append(lf)
    for _ in range(int((x1 - x0) / 5)):  # 윗가장자리에서 삐져나온 잎(외곽이 반듯하지 않게)
        px = rng.uniform(x0 + 60, x1 - 60)
        py = float(np.interp(px, xs, ys)) + rng.uniform(-6, 10)
        lf = br.leaf(px, py, rng.uniform(12, 22), math.radians(rng.uniform(200, 340)))
        (lit if rng.random() < 0.3 else dark).append(lf)
    cv.fill(dark, col(30, 60, 46), 0.75)
    cv.fill(lit, col(104, 136, 78), 0.85)
    # 입구 셋은 생김새가 다르다(폭·높이·기울기·잎 테). 어느 쪽이 맞는지는 생김새로 알려 주지 않는다.
    shapes = [(1.0, 0.0, -0.10), (0.87, 24.0, 0.08), (1.13, -20.0, -0.03)]
    for i, e in enumerate(entrances):
        sw, dtop, lean = shapes[i % len(shapes)]
        hw = 82 * sw
        hole_top = 492 + dtop
        n_ = 32
        arch = [(e - hw, 806)]
        for t in range(n_ + 1):
            ang = math.pi - t * math.pi / n_
            rr = hw * (1 + 0.07 * math.sin(t * 1.7 + i * 2.3) + rng.uniform(-0.04, 0.04))   # 잎이 들쭉날쭉한 테
            py = hole_top + hw - math.sin(ang) * rr * 0.95
            px = e + math.cos(ang) * rr + lean * (806 - py)                                  # 위가 비스듬히 기운다
            arch.append((px, py))
        arch.append((e + hw, 806))

        def inside(xx, yy, a, e=e, hw=hw, hole_top=hole_top, lean=lean, sw=sw):
            cxl = e + lean * (806 - yy)
            depth = smooth(806, hole_top, yy) * 0.45 + np.clip(1 - np.abs(xx - cxl) / hw, 0, 1) * 0.55  # 가운데·위로 갈수록 깊다
            c = mix(col(28, 42, 31), col(14, 22, 16), np.clip(depth, 0, 1)[..., None])
            c = mix(c, col(8, 14, 10), smooth(hw * 0.2, -hw * 0.3, np.abs(xx - cxl) - hw * 0.35)[..., None] * smooth(760, 600, yy)[..., None] * 0.6)
            far_light = np.exp(-(((xx - cxl) / (22 * sw)) ** 2 + ((yy - 720) / 60) ** 2))
            return mix(c, HAZE_GOLD * 0.75, (far_light * 0.32)[..., None])
        cv.fill([arch], inside)
        rim = []
        for k in range(44):  # 입구 둘레 잎(빛이 위에서 와서 위쪽 잎이 밝다)
            ang = math.pi - (k / 43) * math.pi
            r = hw + rng.uniform(-10, 14)
            py = hole_top + hw - math.sin(ang) * r * 0.95 + rng.uniform(-8, 8)
            px = e + math.cos(ang) * r + lean * (806 - py)
            rim.append((br.leaf(px, py, rng.uniform(12, 30), ang + math.pi / 2 + rng.uniform(-0.9, 0.9)), math.sin(ang) + rng.uniform(-0.2, 0.2)))
        for k in range(int((806 - hole_top - hw) / 20)):
            for d in (-1, 1):
                py = hole_top + hw + k * 20 + rng.uniform(-8, 8)
                px = e + d * (hw + rng.uniform(-10, 10)) + lean * (806 - py)
                rim.append((br.leaf(px, py, rng.uniform(12, 24), math.radians(90 + d * rng.uniform(30, 90))), 0.0))
        cv.fill([lf for lf, up in rim if up < 0.55], col(36, 70, 52))
        cv.fill([lf for lf, up in rim if up >= 0.55], col(108, 140, 80))


# ---------------------------------------------------------------- 층


def paint(width: float, markers: dict[str, float]) -> dict[str, pa.Layer]:
    mk = markers.get
    layers: dict[str, pa.Layer] = {}
    x42 = mk("4-2", 3171)
    x43 = mk("4-3", 6266)
    forks = [(x42 + rdx, [x42 + rdx + d for d in dxs]) for rdx, dxs in pa.FOREST_FORKS]

    # 하늘: 잎 사이로 보이는 해 진 하늘. 아래(지평선)가 가장 밝은 금빛(역광).
    w = pa.layer_width(width, "sky")
    cv = br.Canvas(w, "sky")
    cv.gradient_rect(-10, -10, w + 10, H + 10, [
        (0.0, col(201, 214, 196)), (0.32, col(214, 220, 194)), (0.52, col(230, 224, 188)),
        (0.64, col(240, 226, 184)), (0.74, col(228, 206, 156)), (1.0, col(128, 146, 120)),
    ])
    rng = br.rng_for("forest", "sky")
    for wx in (x43,):  # 빈터 위 하늘: 해 번짐이 가장 밝다
        cv.fill([br.blob(lx(wx, "sky") + 160, 420, 700, 520, 7, 0.1)], LIGHT_HOT, 0.55, blur=160)
    layers["sky"] = cv.layer(0.0, 1)

    # 흐르는 구름 띠(#158, Layers/Sky/Fx_Clouds): 잎 틈과 줄기 사이로만 보인다. 하늘빛에서 뽑아 대비를 작게.
    cw = 3000
    cv = br.Canvas(cw, "clouds")
    # 구름 띠 대신 안개가 천천히 흘러간다: 하늘빛과 거의 같은 색, 경계 없이 번진 덩어리(가로 띠로 안 읽히게 키를 크게)
    rng = br.rng_for("forest", "fx_clouds")
    for k in range(7):
        cx, cy = rng.uniform(0, cw), rng.uniform(160, 520)
        polys = br.wrapped([br.blob(cx, cy, rng.uniform(260, 460), rng.uniform(110, 200), 60 + k, 0.25, 64)], cw)
        cv.fill(polys, col(236, 232, 210), rng.uniform(0.12, 0.2), blur=70)
    layers["fx_clouds"] = cv.layer(0.0, 21)

    # 흐르는 안개 띠(#158, Layers/Hills/Fx_Mist): 숲 바닥 위로 옅은 안개가 천천히 흘러간다(짙은 곳·옅은 곳이 엇갈린다).
    mw = 2600
    cv = br.Canvas(mw, "mist")
    rng = br.rng_for("forest", "fx_mist")
    for k in range(9):
        cx, cy = rng.uniform(0, mw), rng.uniform(690, 760)
        rx, ry = rng.uniform(220, 420), rng.uniform(26, 48)
        polys = br.wrapped([br.blob(cx, cy, rx, ry, 300 + k, 0.2, 72)], mw)
        cv.fill(polys, lambda xx, yy, a, cy=cy: mix(col(214, 226, 200), col(176, 204, 186), smooth(cy - 40, cy + 40, yy)[..., None]),
                rng.uniform(0.18, 0.3), blur=22)
    layers["fx_mist"] = cv.layer(0.0, 22)

    # 지평선: 아주 먼 전나무 능선. 거의 안개.
    w = pa.layer_width(width, "horizon")
    cv = br.Canvas(w, "horizon")
    rng = br.rng_for("forest", "horizon")
    body = mix(fogged(col(40, 70, 72), "horizon"), HAZE_GOLD, 0.45)   # 블렌더 층들의 금빛 안개에 맞춘다(#166)
    cv.fill([br.edge_band(-20, w + 20, 690, 26, 11, 300, 10, down=False)], body)
    x = 0.0
    while x < w:
        fir(cv, rng, x, 700 + rng.uniform(-10, 10), rng.uniform(120, 230), body)
        x += rng.uniform(22, 56)
    layers["horizon"] = cv.layer(2.4, 2)

    # 먼 숲: 가는 줄기가 빽빽하다. 밝은 안개 속(역광)이라 줄기는 안개보다 조금 어둡기만 하다.
    w = pa.layer_width(width, "far")
    cv = br.Canvas(w, "far")
    rng = br.rng_for("forest", "far")
    cv.fill([br.edge_band(-20, w + 20, 712, 8, 21, 200, 10, down=False)], fogged(col(40, 64, 56), "far"))
    x = 0.0
    while x < w:  # 무리 지어 선 줄기(#158): 두셋~대여섯이 모이고 사이에 안개 빈터가 열린다
        for _ in range(rng.randint(2, 6)):
            tw = rng.uniform(6, 26) if rng.random() < 0.8 else rng.uniform(28, 36)
            trunk(cv, rng, x, 716, tw, -30, "far", col(46, 64, 62), rim=0.5, roots=False)
            x += rng.uniform(18, 48)
        x += rng.uniform(110, 300)
    for _ in range(int(w / 420)):
        fir(cv, rng, rng.uniform(0, w), 716, rng.uniform(360, 520), fogged(col(36, 60, 58), "far"))
    mist_band(cv, 700, 90, 0.35, 1)
    canopy(cv, "far", 70, 40, 23, col(30, 56, 52), int(w / 30), rng, scale=0.6, swell=70)
    for wx in [e for _, es in forks for e in es] + [x43]:
        shaft(cv, lx(wx, "far") + 60, 30, 120, -90, 720, 0.18, 14)
    layers["far"] = cv.layer(1.2, 3)

    # 구릉 층: 중간 거리 줄기, 비스듬한 빛줄기(오른쪽 위에서).
    w = pa.layer_width(width, "hills")
    cv = br.Canvas(w, "hills")
    rng = br.rng_for("forest", "hills")
    cv.fill([br.edge_band(-20, w + 20, 734, 8, 31, 200, 10, down=False)], fogged(col(44, 66, 54), "hills"))
    x = rng.uniform(0, 60)
    while x < w:
        tw = rng.uniform(20, 38)
        trunk(cv, rng, x, 738, tw, -30, "hills", col(50, 70, 66), rim=0.7)
        x += rng.uniform(90, 240)
    mist_band(cv, 728, 80, 0.3, 2)
    canopy(cv, "hills", 40, 70, 37, col(26, 50, 46), int(w / 24), rng, scale=0.85, swell=130)
    x = 300.0
    while x < w:
        shaft(cv, x, 50, 200, -170, 740, 0.13, 20)
        x += rng.uniform(800, 1500)
    layers["hills"] = cv.layer(0.6, 4)

    # 가운데: 굵은 너도밤나무, 블루벨 깔린 숲 바닥, 덮개.
    w = pa.layer_width(width, "mid")
    cv = br.Canvas(w, "mid")
    rng = br.rng_for("forest", "mid")
    floor = br.edge_band(-20, w + 20, 752, 6, 41, 160, 8, down=False)

    def floor_col(xx, yy, a):
        n = br.noise2(xx, yy, 60, 14, 42, 3)
        c = mix(col(44, 70, 56), col(70, 96, 66), n[..., None])
        return fogged(c, "mid", yy)
    cv.fill([floor], floor_col)
    x = rng.uniform(40, 200)
    while x < w:
        tw = rng.uniform(46, 84)
        trunk(cv, rng, x, 756, tw, -30, "mid", col(44, 62, 58), rim=0.85, moss=0.5)
        x += rng.uniform(240, 560)
    bells = []
    for _ in range(int(w / 2.5)):  # 블루벨: 바닥에 번진 보랏빛, 앞쪽일수록 크다
        bx, by = rng.uniform(0, w), rng.uniform(752, 792)
        r = 1.2 + (by - 752) / 40 * 1.6
        bells.append(br.blob(bx, by, r * 1.3, r, rng.randint(0, 9999), 0.1, 10))
    cv.fill(bells, fogged(col(120, 118, 220), "mid"), 0.85)
    ferns: list = []
    for _ in range(int(w / 300)):
        fern(ferns, rng, rng.uniform(0, w), 780, rng.uniform(50, 80))
    cv.fill(ferns, fogged(col(48, 86, 60), "mid"))
    mist_band(cv, 752, 60, 0.22, 3)
    canopy(cv, "mid", 10, 80, 47, col(18, 38, 36), int(w / 16), rng, scale=1.25, swell=210)
    for wx in [e for _, es in forks for e in es]:
        shaft(cv, lx(wx, "mid") + 80, 40, 150, -110, 760, 0.16, 18)
    layers["mid"] = cv.layer(0.3, 5)

    # 가까운 덤불: 하윤 뒤 길가. 고사리 무리, 쓰러진 통나무, 버섯. 어둡게(하윤이 앞에서 도드라지게).
    w = pa.layer_width(width, "near")
    cv = br.Canvas(w, "near")
    rng = br.rng_for("forest", "near")
    band = br.edge_band(-20, w + 20, 774, 8, 51, 140, 8, down=False)

    def under(xx, yy, a):
        n = br.noise2(xx, yy, 50, 12, 52, 3)
        return fogged(mix(col(26, 52, 42), col(46, 78, 54), n[..., None]), "near")
    cv.fill([band], under)
    logs = []
    for _ in range(int(w / 900)):
        lx0 = rng.uniform(0, w)
        ln = rng.uniform(220, 400)
        ly = 790
        log = br.tapered([(lx0 + ln * k / 8, ly - 22 + 8 * k / 8 + 3 * math.sin(k)) for k in range(9)], 46, 36)
        logs.append((log, lx0, ln, ly))

    for log, lx0, ln, ly in logs:
        def logc(xx, yy, a, ly=ly):
            v = smooth(ly - 44, ly, yy)
            c = mix(col(110, 98, 70), col(40, 38, 30), v[..., None])
            bark = br.noise2(xx, yy, 40, 4, 7, 3)
            c = c * (0.8 + 0.4 * bark)[..., None]
            moss = smooth(ly - 30, ly - 46, yy) * (br.noise2(xx, yy, 20, 10, 8, 2) > 0.45)
            return fogged(mix(c, col(84, 128, 66), moss[..., None]), "near")
        cv.fill([log], logc)
        cv.fill([br.blob(lx0 + ln + 2, ly - 20, 14, 20, 3, 0.08)], fogged(col(150, 124, 84), "near"))  # 잘린 면
        caps, stems = [], []
        mx0 = lx0 + ln * rng.uniform(0.3, 0.7)
        for _ in range(rng.randint(3, 5)):
            mx = mx0 + rng.uniform(-30, 30)
            h, r = rng.uniform(10, 20), rng.uniform(7, 12)
            stems.append(br.tapered([(mx, ly - 40), (mx, ly - 40 - h)], r * 0.45, r * 0.35))
            caps.append(br.blob(mx, ly - 40 - h, r, r * 0.55, rng.randint(0, 9999), 0.08, 20))
        cv.fill(stems, col(226, 214, 190))
        cv.fill(caps, col(204, 112, 66))
    ferns = []
    x = rng.uniform(0, 200)
    while x < w:
        for k in range(rng.randint(1, 3)):
            fern(ferns, rng, x + k * rng.uniform(30, 70), 796, rng.uniform(80, 140))
        x += rng.uniform(160, 420)
    cv.fill(ferns, fogged(col(34, 70, 50), "near"))
    lit_ferns: list = []
    for _ in range(int(w / 700)):
        fern(lit_ferns, rng, rng.uniform(0, w), 796, rng.uniform(70, 110), fronds=(2, 3))
    cv.fill(lit_ferns, col(96, 132, 74), 0.9)
    layers["near"] = cv.layer(0.0, 6)

    # 땅: 이끼 덮인 흙길. 빛줄기 아래 빛 웅덩이, 길을 건너는 뿌리, 낙엽.
    w = pa.layer_width(width, "ground")
    cv = br.Canvas(w, "ground")
    rng = br.rng_for("forest", "ground")

    def soil(xx, yy, a):
        n = br.noise2(xx, yy, 90, 22, 61, 4)
        path = smooth(784, 800, yy) * smooth(880, 852, yy + (n - 0.5) * 30)
        c = mix(col(30, 50, 40), col(48, 72, 50), n[..., None])                 # 이끼 바닥
        c = mix(c, mix(col(80, 74, 54), col(110, 98, 70), n[..., None]), path[..., None])  # 흙길
        c = mix(c, c * 0.62, smooth(880, H, yy)[..., None])                      # 앞으로 올수록 어둡다
        return c
    cv.fill([[(-20, 776), (w + 20, 776), (w + 20, H + 10), (-20, H + 10)]], soil)
    grass = []
    for _ in range(int(w / 2.2)):  # 길 위쪽 가장자리 풀
        gx = rng.uniform(0, w)
        gy = rng.uniform(778, 800)
        h = rng.uniform(8, 26)
        grass.append(br.tapered([(gx, gy), (gx + rng.uniform(-6, 8), gy - h)], 3, 0.6))
    cv.fill(grass, col(54, 92, 60))
    roots = []
    for _ in range(int(w / 420)):  # 길을 건너는 뿌리: 길가에서 굵게 나와 흙 속으로 묻힌다
        rx = rng.uniform(0, w)
        dx = rng.uniform(-200, 200)
        path = [(rx + dx * k / 10, 784 + 70 * (k / 10) ** 0.8 + 5 * math.sin(k * 0.9)) for k in range(11)]
        roots.append(br.tapered(path, rng.uniform(12, 18), 2))

    def rootc(xx, yy, a):
        return col(50, 42, 32) * (0.85 + 0.3 * br.noise2(xx, yy, 6, 30, 5, 2))[..., None], smooth(870, 800, yy)
    cv.fill(roots, rootc)
    leaves_warm, leaves_cool = [], []
    for _ in range(int(w / 5)):  # 낙엽은 길 위에 모인다
        px, py = rng.uniform(0, w), rng.gauss(836, 22)
        s = rng.uniform(6, 11)
        lf = br.leaf(px, py, s, math.radians(rng.uniform(0, 360)), 0.45)
        lf = [(x, py + (y - py) * 0.4) for x, y in lf]  # 누워 있어서 납작
        (leaves_warm if rng.random() < 0.45 else leaves_cool).append(lf)
    cv.fill(leaves_cool, col(60, 76, 50), 0.8)
    cv.fill(leaves_warm, col(150, 104, 58), 0.8)
    # 길 앞쪽 땅: 이끼 둔덕과 풀 무리(띄엄띄엄 무리 지어), 블루벨 무리
    mounds = []
    x = rng.uniform(0, 300)
    while x < w:
        mounds.append(br.blob(x, 1000 + rng.uniform(-30, 40), rng.uniform(160, 380), rng.uniform(60, 110), rng.randint(0, 9999), 0.2))
        x += rng.uniform(300, 700)

    def moundc(xx, yy, a):
        n = br.noise2(xx, yy, 40, 20, 63, 3)
        c = mix(col(28, 50, 36), col(50, 82, 50), n[..., None])
        c = mix(c, col(18, 30, 26), smooth(960, H, yy)[..., None])
        rim = np.clip(_edge_glow(a, 6), 0, 1) * smooth(1000, 900, yy)  # 둔덕 윗가장자리 이끼에 빛
        return mix(c, col(110, 140, 76), (rim * 0.6)[..., None])
    cv.fill(mounds, moundc, blur=8)
    tufts, tufts_lit, bells = [], [], []
    for _ in range(int(w / 140)):
        cx = rng.uniform(0, w)
        cy = rng.uniform(900, 1060)
        sc = 0.7 + (cy - 900) / 160 * 0.8
        for _ in range(rng.randint(18, 34)):
            gx = cx + rng.gauss(0, 22 * sc)
            h = rng.uniform(16, 60) * sc
            lean = (gx - cx) * 0.5 + rng.uniform(-10, 10) * sc  # 포기 가운데서 부채꼴로 벌어진다
            blade = br.tapered([(gx, cy), (gx + lean * 0.2, cy - h * 0.5), (gx + lean, cy - h)], 4.5 * sc, 0.6)
            (tufts_lit if rng.random() < 0.15 else tufts).append(blade)
        if rng.random() < 0.35:
            for _ in range(rng.randint(5, 14)):
                bx, by = cx + rng.gauss(0, 40 * sc), cy - rng.uniform(4, 40) * sc
                r = rng.uniform(2.6, 4.4) * sc
                bells.append(br.blob(bx, by, r * 1.1, r, rng.randint(0, 9999), 0.1, 10))
    cv.fill(tufts, col(30, 54, 40))
    cv.fill(tufts_lit, col(70, 104, 62))
    cv.fill(bells, col(116, 112, 214), 0.9)
    # 앞 풀밭 띠: 위에서 아래로 어두워진다(#2f4a35 → #18261c). 땡땡이 얼룩 대신 화면마다 두세 개, 빛 방향(오른쪽 위)으로 기운 흐린 빛 조각.
    cv.fill([[(-20, 880), (w + 20, 880), (w + 20, H + 10), (-20, H + 10)]],
            lambda xx, yy, a: (mix(col(47, 74, 53), col(24, 38, 28), smooth(880, H, yy)[..., None]), smooth(860, 960, yy) * 0.55))
    x = rng.uniform(200, 700)
    while x < w:
        y = rng.uniform(900, 1020)
        ang = math.radians(rng.uniform(15, 25))
        rx, ry = rng.uniform(120, 220), rng.uniform(10, 18)
        pts = [(x + math.cos(t) * rx * math.cos(ang) + math.sin(t) * ry * math.sin(ang),
                y - math.cos(t) * rx * math.sin(ang) + math.sin(t) * ry * math.cos(ang)) for t in np.linspace(0, math.tau, 40)]
        cv.fill([pts], col(232, 217, 160), rng.uniform(0.1, 0.15), blur=14)
        x += rng.uniform(650, 950)
    dap = []  # 흙길 위에만 작은 얼룩 햇빛
    for _ in range(int(w / 90)):
        x, y = rng.uniform(0, w), rng.uniform(806, 860)
        dap.append(br.blob(x, y, rng.uniform(14, 40), rng.uniform(3, 6), rng.randint(0, 9999), 0.25, 24))
    cv.fill(dap, LIGHT, 0.14, blur=4)
    flw = []  # 앞 풀밭 군데군데 작은 보랏빛 꽃
    for _ in range(int(w / 60)):
        fx_, fy_ = rng.uniform(0, w), rng.uniform(900, 1060)
        r = rng.uniform(2.4, 4.0) * (0.8 + (fy_ - 900) / 300)
        flw.append(br.blob(fx_, fy_, r, r * 0.8, rng.randint(0, 9999), 0.1, 10))
    cv.fill(flw, col(132, 110, 190), 0.75)
    for _, es in forks:
        for e in es:
            pool(cv, e - 60, 830, 120, 22, 0.45, int(e))
    x = 600.0
    while x < w:  # 길에 띄엄띄엄 내려앉은 빛
        if not any(abs(x - e) < 300 for _, es in forks for e in es):
            pool(cv, x, 828 + rng.uniform(-10, 10), rng.uniform(60, 140), rng.uniform(10, 18), 0.22, int(x))
        x += rng.uniform(500, 1100)
    pool(cv, x43 - 40, 832, 520, 50, 0.65, 66)
    details_ground(cv)
    layers["ground"] = cv.layer(0.0, 7)

    # 하윤 뒤 물건: 굵은 나무, 갈림길(이끼 바위·덤불 벽·입구), 빈터, 숲 끝 안개.
    w = pa.layer_width(width, "props")
    cv = br.Canvas(w, "props")
    rng = br.rng_for("forest", "props")
    busy = [(fx - 300, es[-1] + 400) for fx, es in forks] + [(x43 - 700, x43 + 700)]
    big = [600.0, 1340.0]  # 4-1 숲 입구: 굵은 줄기 둘이 문처럼 선다
    x = 2300.0
    while x < w - 200:
        big.append(x)
        x += rng.uniform(700, 1300)
    for x in big:
        if any(a < x < b for a, b in busy):
            continue
        tw = rng.uniform(100, 140) if x < 2000 else rng.uniform(80, 120)
        trunk(cv, rng, x, 800, tw, -30, "props", col(36, 52, 48), rim=1.15, moss=0.7)
        # 뿌리에 낮게 깔린 안개(줄기가 땅에서 벽처럼 솟지 않게)
        cv.fill([br.blob(x + tw * 0.2, 792, tw * 1.6, 26, int(x), 0.25)], col(200, 214, 190), 0.3, blur=18)
    # 빛 방향은 오른쪽 위 수관 틈 하나로 고정: 화면(1920)마다 빛줄기 한두 가닥이 오른쪽 위에서 왼쪽 아래로.
    x = 1150.0
    while x < w:
        if not any(a - 200 < x < b + 200 for a, b in busy):
            shaft(cv, x, rng.uniform(40, 70), rng.uniform(180, 260), -rng.uniform(220, 300), 806, rng.uniform(0.15, 0.22), 24)
            pool(cv, x - 260, 830, rng.uniform(90, 150), 16, 0.3, int(x) + 5)
        x += rng.uniform(850, 1200)
    for fx, es in forks:
        thicket_wall(cv, es[0] - 210, es[-1] + 250, es, int(fx))
        moss_rock(cv, fx - 60, int(fx) + 1)
        for k, e in enumerate(es):  # 수관 틈에서 입구로 사선 빛줄기(위는 좁고 아래는 넓다), 세기는 입구마다 조금씩 다르다
            st = (0.3, 0.24, 0.34)[k % 3]
            shaft(cv, e + 230, 28, 170, -230, 806, st, 16)
            pool(cv, e - 10, 826, 110, 18, st + 0.12, int(e) + 9)
        motes(cv, br.rng_for("motes", fx), es[0] - 200, es[-1] + 200, 300, 790, 46)
    # 4-3 빈터: 둘레에 풀과 흰 꽃. 열린 하늘에서 큰 빛이 비스듬히.
    flowers = []
    for _ in range(220):
        fx, fy = rng.gauss(x43, 340), rng.uniform(790, 820)
        r = rng.uniform(2.2, 4.2)
        flowers.append(br.blob(fx, fy, r, r * 0.8, rng.randint(0, 9999), 0.1, 10))
    tall = []
    for _ in range(300):
        gx = rng.gauss(x43, 420)
        h = rng.uniform(14, 40)
        tall.append(br.tapered([(gx, 812), (gx + rng.uniform(-10, 10), 812 - h)], 3.5, 0.6))
    cv.fill(tall, col(86, 118, 66))
    cv.fill(flowers, col(250, 244, 214))
    shaft(cv, x43 + 70, 420, 700, -90, 806, 0.3, 50)     # 둥글게 열린 수관에서 거의 곧게 내리는 넓은 빛기둥(이 장면의 시선)
    shaft(cv, x43 + 300, 160, 360, -220, 806, 0.22, 22)
    cv.fill([br.blob(x43, 560, 520, 420, 67, 0.15)], LIGHT_HOT, 0.12, blur=120)
    motes(cv, br.rng_for("motes", "clearing"), x43 - 700, x43 + 700, 200, 790, 80)
    # 4-4 숲 끝: 밝은 안개가 땅에서 피어오른다(다음은 강가).
    x44 = mk("4-4", 8546)
    mist = [br.blob(rng.uniform(x44 - 600, w), rng.uniform(700, 800), rng.uniform(200, 420), rng.uniform(40, 90),
                    rng.randint(0, 9999), 0.2) for _ in range(18)]
    cv.fill(mist, col(226, 222, 196), 0.35, blur=26)
    # 숲 끝: 밖에서 따뜻한 빛이 든다(청록 회색으로만 물 빠지지 않게)
    cv.fill([br.blob(x44 + 500, 560, 900, 360, 68, 0.2)], LIGHT, 0.16, blur=160)
    for k, sx in enumerate((x44 - 300, x44 + 380)):
        shaft(cv, sx, 50, 220, -260, 806, 0.2 - 0.04 * k, 24)
    pool(cv, x44 - 40, 832, 260, 28, 0.32, 69)
    details_props(cv)
    layers["props"] = cv.layer(0.0, 8)

    # 앞: 초점이 나간 고사리와 늘어진 가지. 가장자리에만 듬성듬성(하윤을 가리지 않게).
    w = pa.layer_width(width, "front")
    cv = br.Canvas(w, "front")
    rng = br.rng_for("forest", "front")
    # 위에서 늘어진 가는 덩굴 실루엣(어두운 초록, 반투명). 맨 아래 흐린 검은 덤불은 두지 않는다.
    polys: list = []
    x = rng.uniform(400, 900)
    while x < w:
        for k in range(rng.randint(1, 2)):
            sx = x + k * rng.uniform(40, 80)
            end = rng.uniform(140, 260)
            path = [(sx + 14 * math.sin(i * 0.5) + (i / 10) * rng.uniform(-6, 6), -20 + (end + 20) * i / 10) for i in range(11)]
            polys.append(br.tapered(path, 2.2, 1.0))
            for i in range(3, 11, 2):
                px, py = path[i]
                polys.append(br.leaf(px, py, rng.uniform(10, 16), math.radians(rng.choice([25, 155]) + rng.uniform(-25, 25))))
        x += rng.uniform(1500, 2600)
    cv.fill(polys, col(44, 64, 48), 0.5)
    bokeh(cv, rng, int(w / 220), 40, 560)
    layers["front"] = cv.layer(2.0, 9)
    return layers


# ---------------------------------------------------------------- 작은 소품(#163)
# 걷기만 하는 구간(4-1 입구 뒤, 빈터 뒤 4-4 가는 길)에 볼거리: 버섯 무리, 그루터기, 이끼 낀 쓰러진 통나무와
# 선반버섯, 풀줄기 사이 거미줄(이슬은 Fx_WebDew가 반짝인다), 길 위 빗물 웅덩이(물결은 Fx_PuddleRings).
# 갈림길·빈터(게임 부품이 모인 2871~6966)는 비운다. 장소 씬 Fx_* 와 자리를 맞춘다.

MUSHROOMS = [1720.0, 2380.0, 2620.0, 7120.0, 7760.0, 8240.0]
STUMP_X = 1960.0
LOG_X = 7420.0
WEB = (2470.0, 690.0)      # 거미줄 가운데(장소 씬 Fx_WebDew)
PUDDLE = (7900.0, 846.0)   # 길 위 웅덩이 가운데(장소 씬 Fx_PuddleRings)


def mushrooms(cv: br.Canvas, rng, x: float, base: float, n: int, cap, stem=col(226, 214, 190), s: float = 1.0):
    """버섯 무리: 키·기울기가 다른 갓 n개. 갓 위가 빛을 받고 아래 주름은 어둡다."""
    stems, caps, gills, spots = [], [], [], []
    for k in range(n):
        bx = x + rng.uniform(-26, 26) * s
        h = rng.uniform(10, 30) * s
        lean = rng.uniform(-5, 5) * s
        r = rng.uniform(7, 14) * s * (0.6 + h / 30 / s * 0.6)
        stems.append(br.tapered([(bx, base), (bx + lean * 0.5, base - h * 0.5), (bx + lean, base - h)], r * 0.45, r * 0.32))
        cx_, cy_ = bx + lean, base - h
        caps.append(br.blob(cx_, cy_ - r * 0.35, r, r * 0.6, rng.randint(0, 9999), 0.06, 28, flat_bottom=cy_ + 1))
        gills.append(br.blob(cx_, cy_ + 1, r * 0.9, r * 0.16, rng.randint(0, 9999), 0.05, 20))
        for _ in range(3):
            spots.append(br.blob(cx_ + rng.uniform(-r * 0.6, r * 0.6), cy_ - r * rng.uniform(0.3, 0.7), r * 0.12, r * 0.1, rng.randint(0, 999), 0.1, 10))
    cv.fill(stems, lambda xx, yy, a: mix(stem * 0.7, stem, smooth(x + 30, x - 30, xx)[..., None]))
    cv.fill(gills, stem * 0.55)
    cv.fill(caps, lambda xx, yy, a: mix(cap * 0.6, mix(cap, LIGHT, 0.35), smooth(base, base - 40 * s, yy)[..., None]))
    cv.fill(spots, col(250, 240, 220), 0.85)


def details_props(cv: br.Canvas):
    rng = br.rng_for("forest", "details")
    for k, x in enumerate(MUSHROOMS):
        cap = (col(200, 84, 56), col(214, 150, 70), col(176, 120, 90))[k % 3]
        mushrooms(cv, rng, x, 800, rng.randint(3, 6), cap, s=1.5)
    # 그루터기: 위가 잘려 나이테가 보이고, 이끼가 옆을 타고 오른다
    sx = STUMP_X
    stump = [(sx - 46, 802), (sx - 40, 740), (sx - 30, 730), (sx + 30, 726), (sx + 42, 736), (sx + 48, 802)]

    def bark(xx, yy, a):
        g = br.noise2(xx, yy, 5, 30, 91, 3)
        c = col(58, 46, 36) * (0.8 + 0.4 * g)[..., None]
        return mix(c, col(150, 120, 80), (smooth(sx - 10, sx - 46, xx) * 0.35)[..., None])
    cv.fill([stump], bark)
    top = br.blob(sx - 4, 732, 38, 8, 92, 0.04, 40)
    cv.fill([top], lambda xx, yy, a: mix(col(150, 118, 78), col(196, 164, 112), smooth(sx + 30, sx - 30, xx)[..., None]))
    rings = []
    for r in (8, 16, 24, 32):
        pts = [(sx - 4 + math.cos(t) * r, 732 + math.sin(t) * r * 0.21) for t in np.linspace(0, math.tau, 40)]
        rings.append(br.tapered(pts, 1.2, 1.2))
    cv.fill(rings, col(120, 90, 60), 0.6)
    moss_ = [br.blob(sx + 30, 786, 22, 18, 93, 0.35, flat_bottom=802), br.blob(sx - 36, 794, 16, 10, 94, 0.35, flat_bottom=802),
             br.blob(sx - 10, 738, 26, 6, 95, 0.3)]
    cv.fill(moss_, lambda xx, yy, a: mix(col(44, 74, 46), col(96, 128, 64), smooth(802, 770, yy)[..., None] * 0.8), blur=1.5)
    mushrooms(cv, rng, sx + 44, 790, 3, col(230, 200, 150), s=0.6)
    # 쓰러진 통나무: 이끼 덮인 등, 잘린 끝의 나이테, 선반버섯, 고사리
    lx = LOG_X
    # 길 뒤 풀숲에 누워 있다(아래 끝이 길 위쪽 가장자리 780 안쪽이라 하윤이 그 앞을 지난다)
    ly = 760.0
    log = br.tapered([(lx - 220, ly + 4), (lx, ly), (lx + 210, ly + 3)], 40, 34)

    def logc(xx, yy, a):
        g = br.noise2(xx, yy, 40, 6, 95, 3)
        c = col(56, 46, 36) * (0.75 + 0.4 * g)[..., None]
        moss = smooth(0.42, 0.62, br.noise2(xx, yy, 26, 12, 96, 3)) * smooth(ly + 6, ly - 16, yy)
        c = mix(c, mix(col(58, 92, 54), col(118, 148, 72), smooth(ly - 4, ly - 18, yy)[..., None]), moss[..., None])
        return c * (1 - 0.35 * smooth(ly, ly + 22, yy))[..., None]
    cv.fill([br.blob(lx, ly + 20, 240, 8, 90, 0.1)], col(14, 24, 20), 0.45, blur=6)   # 땅에 닿은 그늘
    cv.fill([log], logc)
    end = br.blob(lx + 212, ly + 2, 11, 19, 97, 0.05, 32)
    cv.fill([end], col(150, 118, 82))
    cv.fill([br.tapered([(lx + 212 + math.cos(t) * r * 0.5, ly + 2 + math.sin(t) * r) for t in np.linspace(0, math.tau, 30)], 1.2, 1.2)
             for r in (6, 11, 16)], col(110, 84, 58), 0.6)
    grass_ = [br.tapered([(gx, ly + 22), (gx + rng.uniform(-6, 6), ly + 22 - rng.uniform(10, 28))], 3, 0.6)
              for gx in np.linspace(lx - 230, lx + 220, 46)]
    cv.fill(grass_, col(44, 76, 52))
    shelves = []
    for k in range(4):
        fx_ = lx - 150 + k * 42 + rng.uniform(-8, 8)
        fy = ly - 6 + rng.uniform(-4, 6)
        shelves.append(br.blob(fx_, fy, 16, 6, 98 + k, 0.08, 20, flat_bottom=fy + 2))
    cv.fill(shelves, lambda xx, yy, a: mix(col(150, 106, 64), col(206, 170, 116), smooth(ly + 6, ly - 12, yy)[..., None]))
    fr: list = []
    fern(fr, rng, lx - 250, 800, 70, lean=-0.2, fronds=(3, 5))
    fern(fr, rng, lx + 260, 800, 60, lean=0.2, fronds=(3, 4))
    cv.fill(fr, col(54, 92, 60))
    # 풀줄기 둘 사이 거미줄(바퀴살 + 나선). 역광에 실이 빛난다.
    wx, wy = WEB
    stalks = [br.tapered([(wx - 70, 806), (wx - 66, 700), (wx - 58, 620)], 3, 1), br.tapered([(wx + 64, 806), (wx + 70, 720), (wx + 60, 640)], 3, 1)]
    cv.fill(stalks, col(60, 96, 62))
    cv.fill([br.leaf(wx - 58, 620, 20, math.radians(-120), 0.3), br.leaf(wx + 60, 640, 18, math.radians(-60), 0.3)], col(70, 110, 64))
    threads = []
    for k in range(9):
        a = k / 9 * math.tau + 0.2
        threads.append(br.tapered([(wx, wy), (wx + math.cos(a) * 64, wy + math.sin(a) * 56)], 1.0, 0.8))
    spiral = [(wx + math.cos(t) * (6 + t * 4.2), wy + math.sin(t) * (5 + t * 3.6)) for t in np.linspace(0, 13, 220)]
    threads.append(br.tapered(spiral, 0.9, 0.9))
    cv.fill(threads, col(236, 240, 226), 0.55)
    cv.fill([br.blob(wx, wy, 70, 60, 99, 0.05)], LIGHT_HOT, 0.06, blur=20)


def details_ground(cv: br.Canvas):
    # 길 위 빗물 웅덩이: 위(나뭇잎 사이 하늘)를 비춰 밝고 차갑다, 가장자리 젖은 흙이 진하다
    px, py = PUDDLE
    cv.fill([br.blob(px, py + 3, 170, 28, 101, 0.2)], col(62, 48, 32), 0.85, blur=4)     # 젖은 진흙 가장자리
    cv.fill([br.blob(px, py + 2, 146, 22, 105, 0.18)], col(38, 30, 22), 0.8, blur=3)
    water = br.blob(px, py, 128, 17, 102, 0.14, 60)

    def wc(xx, yy, a):
        n = br.noise2(xx, yy, 30, 4, 103, 2)
        # 물은 위의 안개 하늘을 비춘다: 가운데가 밝은 안개빛, 먼 쪽 가장자리엔 수관이 비친 어두운 테,
        # 가까운 쪽은 진흙 그늘. 줄기가 비친 어두운 세로 띠 몇 줄.
        sky = mix(col(170, 176, 150), col(120, 138, 118), smooth(py - 8, py + 10, yy)[..., None])
        c = mix(col(44, 60, 50), sky, smooth(py - 17, py - 4, yy)[..., None])
        c = mix(c, col(48, 52, 40), smooth(py + 6, py + 16, yy)[..., None])
        trunks = smooth(0.6, 0.68, br.noise2(xx, yy * 0 + 1, 26, 1, 104, 1)) * smooth(py - 14, py + 6, yy)
        c = mix(c, col(40, 52, 44), (trunks * 0.7)[..., None])
        return c * (0.94 + 0.1 * n)[..., None]
    cv.fill([water], wc)
    cv.fill([br.tapered([(px - 70, py - 3), (px + 30, py - 5)], 2.0, 1)], LIGHT_HOT, 0.35)
    leaves = [br.leaf(px + d, py - 2 + abs(d) * 0.02, 9, math.radians(a), 0.45) for d, a in ((-60, 20), (30, 160), (88, 70))]
    cv.fill([[(x, py + (y - py) * 0.4) for x, y in lf] for lf in leaves], col(170, 120, 60), 0.9)
