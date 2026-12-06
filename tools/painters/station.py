"""3. 버려진 간이역 (#157에서 새로 그림 — docs/design.md "배경 화풍 기준").

느낄 것: 기차가 오지 않는 작은 역에 혼자 앉은 아이. 쓸쓸하지만 노을이 따뜻하다.
해는 낮게, 철길 저편(3-4 자리) 지평선에 걸려 있다. 그래서 3-4 앞에서는 빛이 오른쪽에서, 지나고 나면 왼쪽에서 온다.
명암 세 단: 하늘과 먼 들은 밝은 분홍·금빛 안개, 철길 너머 급수탑·나무는 중간 자줏빛, 플랫폼과 역사는 어둡고 따뜻하다
(해 쪽 가장자리만 금빛). 그래서 밝은 옷의 하윤과 흰 하늘이가 도드라진다.
장면마다 시선 한 곳:
- 3-1 역명판: 담쟁이가 감은 법랑 판(글자 자리는 비운다 — 역 이름은 아직 정하지 않았다).
- 3-2 역사: 차양 그늘 속 잠긴 문(사슬), 벤치 밑 틈에 반짝이는 열쇠(2414).
- 3-3·3-4 트인 플랫폼: 높은 것을 두지 않는다. 지는 해와 해를 비추는 레일, 길게 누운 그림자 — 이 장소의 시선.
- 긴 플랫폼(3-6 앞): 등, 짐수레, 우유통, 멈춘 역 시계. 철길 너머에 급수탑·신호소·버려진 화차.
- 3-6 대합실(문 7855부터): 판벽, 창으로 드는 노을 빛줄기, 긴 의자, 매표창, 난로.

게임 자리와 맞춘 것(바꾸면 장소 씬 부품도 같이): 역명판 3-1, 벤치 밑 열쇠 2414(Look_3-2_Bench, 부탁 목표),
앉는 벤치 3325(Sit_3-3), 하늘이 만남 3800(물러나는 길 3800~4400을 비워 둔다), 대합실 문 7855(Look_3-6_Door, Gate_3-6 7880).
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

LIGHT = col(255, 196, 124)      # 노을빛
LIGHT_HOT = col(255, 236, 194)
HAZE = col(246, 176, 134)       # 지평선 안개(복숭아빛)
HAZE_HI = col(176, 128, 172)    # 위쪽 공기(라벤더)
PLUM = col(64, 38, 62)          # 그늘
DEEP = col(38, 22, 36)

FOG = {"horizon": 0.8, "far": 0.62, "hills": 0.46, "mid": 0.3, "near": 0.14, "ground": 0.0, "props": 0.0, "front": 0.0}

PLATFORM_Y = 778.0    # 플랫폼 가장자리 돌 윗면
SURFACE_Y = 796.0     # 플랫폼 바닥이 시작하는 곳(하윤 발 810)
X_SUN = 3800.0        # 해가 걸린 곳(3-4)


def lx(world_x: float, layer: str) -> float:
    return pa.layer_x(world_x, layer)


def to_world(layer_x, layer: str):
    return (np.asarray(layer_x, np.float32) - 960) / pa.SCROLL[layer] + 960


def sun_side(xx, layer: str):
    """해가 어느 쪽인가(+1 오른쪽, -1 왼쪽). 층 좌표를 세계 좌표로 돌려 3-4 자리와 비교한다."""
    return np.tanh((X_SUN - to_world(xx, layer)) / 500)


def sun_near(xx, layer: str, reach: float = 1600):
    """해 가까이(0~1): 3-4 자리에 가까울수록 안개와 빛이 짙다."""
    return np.exp(-((to_world(xx, layer) - X_SUN) / reach) ** 2)


def fogged(c, layer: str, xx, yy):
    """층의 안개에 묻는다. 지평선 근처·해 근처일수록 복숭아빛, 위로 갈수록 라벤더."""
    f = FOG[layer]
    if f <= 0:
        return c
    near = sun_near(xx, layer)
    f = np.clip(f + (0.16 * near + 0.1 * smooth(520, 700, yy)) * (1 - f), 0, 1)[..., None]
    haze = mix(HAZE_HI, HAZE, smooth(380, 640, yy)[..., None])
    haze = mix(haze, LIGHT_HOT, (near * smooth(420, 680, yy) * 0.5)[..., None])
    return mix(c, haze, f)


def _shift(a: np.ndarray, dx: int, dy: int) -> np.ndarray:
    """a[y+dy, x+dx]를 읽는다(밖은 0)."""
    out = np.zeros_like(a)
    h, w = a.shape
    ys0, ys1 = max(0, -dy), min(h, h - dy)
    xs0, xs1 = max(0, -dx), min(w, w - dx)
    if ys1 > ys0 and xs1 > xs0:
        out[ys0:ys1, xs0:xs1] = a[ys0 + dy:ys1 + dy, xs0 + dx:xs1 + dx]
    return out


def rim_light(a, xx, layer: str, r: int = 3):
    """해 쪽 가장자리(0~1): 해 쪽 위로 r만큼 나가면 모양 밖인 자리."""
    up = max(1, int(r * 0.7))
    right = a * (1 - _shift(a, r, -up))
    left = a * (1 - _shift(a, -r, -up))
    top = a * (1 - _shift(a, 0, -r))
    s = (sun_side(xx, layer) + 1) / 2
    return np.clip(right * s + left * (1 - s) + top * 0.6, 0, 1)


def solid(base, layer: str, seed: int = 0, rim: float = 0.9, r: int = 3, grain=(26, 18), shade_from=None, shade_to=None,
          lit=None, contrast: float = 0.32):
    """덩어리 하나의 색: 결, 아래 그늘, 해 쪽 금빛 테, 층 안개."""
    lit = LIGHT if lit is None else lit

    def f(xx, yy, a):
        n = br.noise2(xx, yy, grain[0], grain[1], seed, 3)
        c = base * (1 - contrast / 2 + contrast * n)[..., None]
        if shade_from is not None:
            c = mix(c, c * 0.6, smooth(shade_from, shade_to, yy)[..., None])
        if rim:
            e = rim_light(a, xx, layer, r) * (0.55 + 0.45 * sun_near(xx, layer, 2600))
            c = mix(c, lit, (e * rim)[..., None])
        return fogged(c, layer, xx, yy)
    return f


def wob(pts, amp: float, seed: int, step: float = 10.0):
    """반듯한 다각형의 변을 잘게 나눠 살짝 흔든다(자로 그은 선처럼 안 보이게)."""
    base, normals = [], []
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        ln = math.hypot(x1 - x0, y1 - y0)
        m = max(1, int(ln / step))
        nx, ny = -(y1 - y0) / (ln or 1), (x1 - x0) / (ln or 1)
        for j in range(m):
            t = j / m
            base.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
            normals.append((nx, ny))
    d = amp * br.fbm1(np.arange(len(base)) * 7.0, abs(int(seed)) % 100000, 40, 2)
    return [(x + nx * dd, y + ny * dd) for (x, y), (nx, ny), dd in zip(base, normals, d.tolist())]


def box(x0, y0, x1, y1, seed: int = 0, amp: float = 1.2):
    return wob([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], amp, seed)


def arch_poly(x0, x1, y_top, y_bot, seed: int = 0, amp: float = 1.0):
    """위가 둥근 창·문."""
    r = (x1 - x0) / 2
    cx = x0 + r
    pts = [(x0, y_bot)]
    for k in range(17):
        a = math.pi - math.pi * k / 16
        pts.append((cx + math.cos(a) * r, y_top + r - math.sin(a) * r))
    pts.append((x1, y_bot))
    return wob(pts, amp, seed, 8)


def rect_shadow(cv: br.Canvas, x0: float, x1: float, h: float, base: float = SURFACE_Y, alpha: float = 0.5):
    """낮은 해에 길게 누운 그림자(해 반대쪽으로)."""
    s = float(np.tanh((X_SUN - (x0 + x1) / 2) / 500))
    ln = h * 1.7 * (1 if abs(s) > 0.2 else 0.4)
    d = -ln if s > 0 else ln
    poly = [(x0, base), (x1, base), (x1 + d, base + h * 0.16 + 8), (x0 + d, base + h * 0.16 + 8)]

    def f(xx, yy, a):
        t = np.clip(np.abs(xx - (x0 + x1) / 2) / max(abs(d), 1), 0, 1)
        return np.broadcast_to(col(52, 28, 56), xx.shape + (3,)), 1 - 0.7 * t
    cv.fill([poly], f, alpha, blur=5)


# ---------------------------------------------------------------- 나무·먼 것


def tree(cv: br.Canvas, rng, x: float, base: float, size: float, layer: str, body, kind: str = "oak"):
    """나무 실루엣: 줄기 + 크기가 제각각인 잎 덩어리(가장자리가 흔들리고 군데군데 틈). 해 쪽 테가 금빛, 덩어리 아래는 그늘."""
    big = layer in ("mid", "near")
    h = size
    trunk_polys, crowns = [], []
    if kind == "poplar":
        trunk_polys.append(br.tapered([(x, base), (x, base - h * 0.3)], h * 0.03, h * 0.02))
        for k in range(9 if big else 4):
            t = k / (8 if big else 3)
            cy = base - h * (0.22 + 0.72 * t)
            r = h * 0.13 * (1 - 0.55 * t) * rng.uniform(0.8, 1.15)
            crowns.append((x + rng.uniform(-0.03, 0.03) * h, cy, r * 1.05, r * 1.6))
    else:
        lean = rng.uniform(-0.08, 0.08) * h
        trunk_polys.append(br.tapered([(x, base), (x + lean * 0.5, base - h * 0.25), (x + lean, base - h * 0.45)], h * 0.08, h * 0.045))
        if big:
            for d in (-1, 1):
                trunk_polys.append(br.tapered([(x + lean * 0.5, base - h * 0.4), (x + d * h * 0.22, base - h * 0.62)], h * 0.035, h * 0.015))
        for _ in range(rng.randint(10, 16) if big else rng.randint(5, 8)):
            ang = rng.uniform(0, math.tau)
            dist = rng.uniform(0.05, 0.3) * h
            bx = x + lean + math.cos(ang) * dist * 1.2
            by = base - h * 0.62 + math.sin(ang) * dist * (0.6 if math.sin(ang) > 0 else 1.0)
            r = h * rng.uniform(0.13, 0.22)
            crowns.append((bx, by, r * 1.15, r))
    seed = rng.randint(0, 9999)
    shapes = [br.blob(cx, cy, rx, ry, rng.randint(0, 9999), 0.32, 48) for cx, cy, rx, ry in crowns]
    top = min(cy - ry for _, cy, _, ry in crowns)

    def f(xx, yy, a):
        n = br.noise2(xx, yy, size * 0.09 + 4, size * 0.07 + 4, seed, 3)
        c = body * (0.72 + 0.5 * n)[..., None]
        c = mix(c, c * 0.55, smooth(top + (base - top) * 0.35, base - h * 0.3, yy)[..., None])  # 덩어리 아래 그늘
        e = rim_light(a, xx, layer, 4 if big else 2)
        speck = smooth(0.55, 0.75, n) * smooth(0.5, 1, (sun_side(xx, layer) * (xx - x) / (h * 0.4) + 1) / 2)
        c = mix(c, LIGHT, (np.clip(e * 0.95 + speck * 0.35 * smooth(base - h * 0.3, top, yy), 0, 1))[..., None])
        return fogged(c, layer, xx, yy)
    cv.fill(trunk_polys, solid(body * 0.8, layer, seed + 1, rim=0.6, r=2))
    cv.fill(shapes, f)


def village(cv: br.Canvas, rng, x: float, ground, layer: str, body, n: int = 8):
    """언덕 위 마을: 지붕 뾰족한 집들과 교회 첨탑. 창 몇 개가 노을을 비춘다."""
    polys, glints = [], []
    xx = x
    for i in range(n):
        w = rng.uniform(26, 46)
        h = rng.uniform(20, 34)
        g = ground(xx + w / 2) + 4
        polys.append(box(xx, g - h, xx + w, g, rng.randint(0, 999), 0.6))
        polys.append([(xx - 4, g - h), (xx + w / 2, g - h - w * 0.55), (xx + w + 4, g - h)])
        if rng.random() < 0.5:
            glints.append(box(xx + w * 0.3, g - h * 0.7, xx + w * 0.42, g - h * 0.45, 1, 0.2))
        if i == n // 2:  # 교회 탑
            tx = xx + w + 6
            tg = ground(tx) + 4
            polys.append(box(tx, tg - 90, tx + 20, tg, 3, 0.5))
            polys.append([(tx - 3, tg - 90), (tx + 10, tg - 150), (tx + 23, tg - 90)])
            xx += 30
        xx += w + rng.uniform(2, 14)
    cv.fill(polys, solid(body, layer, 7, rim=0.9, r=2))
    cv.fill(glints, fogged(LIGHT_HOT, layer, np.array([x]), np.array([600.0]))[0], 0.8)


def viaduct(cv: br.Canvas, x0: float, x1: float, top: float, base: float, layer: str, body):
    """먼 돌다리: 아치 여럿. 아치 밑으로 하늘이 비친다(구멍을 낸 한 덩어리)."""
    span = 92.0
    pts = [(x0, top), (x1, top), (x1, base)]
    x = x1 - 14
    while x - span > x0 + 14:
        a0, a1 = x - span + 14, x
        r = (a1 - a0) / 2
        cx = a0 + r
        pts.append((a1, base))
        for k in range(13):
            ang = math.pi * k / 12
            pts.append((cx + math.cos(ang) * r, top + 26 + r - math.sin(ang) * r))
        pts.append((a0, base))
        x -= span
    pts.append((x0, base))
    # 아치 밑은 하늘이 아니라 그 너머 안개 낀 들(구멍으로 밝은 하늘이 보이면 지평선에 크림색 반원이 찍혀 보였다)
    cv.fill([box(x0 + 6, top + 20, x1 - 6, base, 13, 0.4)], solid(body * 0.9, layer, 13, rim=0.0, r=2))
    cv.fill([pts], solid(body, layer, 11, rim=0.9, r=2, grain=(14, 10)))
    cv.fill([box(x0 - 6, top - 6, x1 + 6, top + 4, 2, 0.5)], solid(body * 1.08, layer, 12, rim=1.0, r=2))


def stratus(cv: br.Canvas, rng, sx: float, sy: float, n: int, y0: float, y1: float, heat_const=None, wrap=False):
    """길게 누운 노을 구름: 윗면은 라벤더 그늘, 해 쪽 아랫면이 불타듯 물든다.
    heat_const가 있으면 해와의 거리 대신 그 값을 쓴다(흐르는 띠, #158). wrap이면 띠 양 끝이 이어진다."""
    for _ in range(n):
        cx = rng.uniform(0, cv.w) if wrap else rng.uniform(-200, cv.w + 200)
        cy = rng.uniform(y0, y1)
        rx = rng.uniform(220, 640) * (0.6 + 0.6 * (cy - y0) / (y1 - y0 + 1))
        ry = rng.uniform(16, 42)
        polys = [br.blob(cx, cy, rx, ry, rng.randint(0, 9999), 0.35, 96)]
        for _ in range(rng.randint(2, 5)):  # 위로 부푼 혹
            bx = cx + rng.uniform(-0.6, 0.6) * rx
            polys.append(br.blob(bx, cy - ry * 0.5, rx * rng.uniform(0.15, 0.32), ry * rng.uniform(0.7, 1.3), rng.randint(0, 9999), 0.3, 48))
        seed = rng.randint(0, 9999)

        def f(xx, yy, a, cy=cy, ry=ry, seed=seed):
            if heat_const is None:
                d = np.hypot((xx - sx) / 1.6, yy - sy)
                heat = np.exp(-d / 900)
            else:   # 띠: 아래(지평선 쪽) 구름일수록 노을에 더 물든다
                heat = heat_const * (0.55 + 0.45 * smooth(y0, y1, yy))
            v = np.clip((yy - (cy - ry * 1.6)) / (ry * 2.6), 0, 1)
            n = br.noise2(xx, yy, 60, 14, seed, 3)
            c = mix(col(150, 98, 150), col(198, 118, 140), heat[..., None])
            c = c * (0.9 + 0.2 * n)[..., None]
            under = smooth(0.35, 1.0, v) * (0.35 + 0.65 * heat)
            c = mix(c, mix(col(255, 150, 110), LIGHT_HOT, heat[..., None] * 0.6), under[..., None])
            edge = np.clip(a * (1 - _shift(a, 0, 4)), 0, 1) * (0.4 + 0.6 * heat)
            return mix(c, LIGHT_HOT, (edge * 0.8)[..., None]), 0.6 + 0.4 * smooth(0, 0.4, v)
        cv.fill(br.wrapped(polys, cv.w) if wrap else polys, f, 0.92, blur=2.5)


def birds(cv: br.Canvas, rng, x: float, y: float, n: int, color, alpha: float = 0.8):
    polys = []
    for _ in range(n):
        bx, by = x + rng.uniform(-90, 90), y + rng.uniform(-30, 30)
        s = rng.uniform(5, 9)
        lift = rng.uniform(-2, 3)
        polys.append(br.tapered([(bx - s, by - lift), (bx - s * 0.4, by - s * 0.3), (bx, by)], 1.8, 0.8))
        polys.append(br.tapered([(bx, by), (bx + s * 0.4, by - s * 0.3), (bx + s, by - lift)], 1.8, 0.8))
    cv.fill(polys, color, alpha)


# ---------------------------------------------------------------- 철길 너머 큰 것(가운데 층)


def water_tower(cv: br.Canvas, x: float, base: float, layer: str, body):
    polys = []
    for d in (-1, 1):
        polys.append(br.tapered([(x + d * 46, base), (x + d * 34, base - 170)], 9, 7))
    for k in range(3):
        y = base - 30 - k * 46
        polys.append(br.tapered([(x - 44, y), (x + 40, y - 40)], 3, 3))
        polys.append(br.tapered([(x + 44, y), (x - 40, y - 40)], 3, 3))
    tank = wob([(x - 66, base - 250), (x + 66, base - 250), (x + 62, base - 166), (x - 62, base - 166)], 1.2, 5)
    roof = wob([(x - 76, base - 248), (x + 76, base - 248), (x + 8, base - 300), (x - 8, base - 300)], 1.0, 6)
    spout = br.tapered([(x + 62, base - 226), (x + 112, base - 204), (x + 118, base - 150)], 8, 5)
    polys += [tank, roof, spout]
    cv.fill(polys, solid(body, layer, 21, rim=1.0, r=3))
    bands = [box(x - 64, base - 236 + k * 26, x + 64, base - 232 + k * 26, 30 + k, 0.4) for k in range(3)]
    cv.fill(bands, fogged(body * 0.7, layer, np.array([x]), np.array([600.0]))[0], 0.8)


def signal_box(cv: br.Canvas, x: float, base: float, layer: str, body, glow):
    """신호소: 아래는 벽돌, 위는 사방이 창인 나무 칸. 해를 비추는 유리."""
    lower = box(x - 70, base - 110, x + 70, base, 41)
    upper = box(x - 82, base - 200, x + 82, base - 110, 42)
    roof = wob([(x - 100, base - 196), (x + 100, base - 196), (x + 20, base - 244), (x - 20, base - 244)], 1.0, 43)
    stair = [box(x + 80 + k * 11, base - 20 * k - 20, x + 94 + k * 11, base - 20 * k, 44 + k, 0.4) for k in range(5)]
    cv.fill([lower, upper, roof] + stair, solid(body, layer, 45, rim=1.0, r=3))
    wins = [box(x - 72 + k * 37, base - 188, x - 72 + k * 37 + 29, base - 126, 50 + k, 0.5) for k in range(4)]

    def g(xx, yy, a):
        t = smooth(base - 190, base - 126, yy)
        return fogged(mix(LIGHT_HOT, glow, t[..., None]), layer, xx, yy)
    cv.fill(wins, g)


def wagon(cv: br.Canvas, x: float, base: float, layer: str, body, dark):
    """버려진 나무 화차: 널빤지 결, 바퀴 넷, 녹슨 테."""
    hull = box(x - 170, base - 140, x + 170, base - 40, 61)

    def planks(xx, yy, a):
        n = br.noise2(xx, yy, 6, 60, 62, 3)
        line = smooth(0.0, 0.12, np.abs(((xx - x + 170) % 34) / 34 - 0.5))
        c = body * (0.78 + 0.3 * n)[..., None] * (0.75 + 0.25 * line)[..., None]
        e = rim_light(a, xx, layer, 3)
        c = mix(c, LIGHT, (e * 0.8)[..., None])
        return fogged(c, layer, xx, yy)
    cv.fill([hull], planks)
    braces = [br.tapered([(x - 160, base - 132), (x - 30, base - 48)], 6, 6), br.tapered([(x + 30, base - 132), (x + 160, base - 48)], 6, 6)]
    wheels = [br.blob(wx, base - 22, 23, 23, 70 + i, 0.03, 40) for i, wx in enumerate((x - 120, x - 66, x + 66, x + 120))]
    frame = [box(x - 182, base - 46, x + 182, base - 34, 75)]
    cv.fill(braces + wheels + frame, solid(dark, layer, 76, rim=0.6, r=2))


# ---------------------------------------------------------------- 플랫폼 물건(하윤 뒤)

IRON = col(46, 30, 36)
WOOD = col(118, 72, 50)


def iron(layer="props", rim=0.75):
    return solid(IRON, layer, 301, rim=rim, r=3, grain=(10, 30))


def bench(cv: br.Canvas, x: float, w: float = 250, seed: int = 0):
    """쇠 다리 나무 벤치: 등받이 널 셋, 앉는 널, 굽은 주물 다리."""
    base = SURFACE_Y + 2
    rect_shadow(cv, x - w / 2, x + w / 2, 150)
    slats = [box(x - w / 2, base - 156 + k * 19, x + w / 2, base - 145 + k * 19, seed + k, 0.8) for k in range(3)]
    slats.append(box(x - w / 2 - 6, base - 96, x + w / 2 + 6, base - 83, seed + 5, 0.8))

    def wood(xx, yy, a):
        n = br.noise2(xx, yy, 40, 3, seed + 9, 3)
        c = mix(col(92, 54, 40), col(150, 94, 60), n[..., None])
        top = a * (1 - _shift(a, 0, -2))
        c = mix(c, LIGHT, (top * 0.75 + rim_light(a, xx, "props", 3) * 0.4)[..., None] * (0.5 + 0.5 * sun_near(xx, "props", 2200))[..., None])
        return c
    legs = []
    for bx in (x - w / 2 + 22, x + w / 2 - 22):
        legs.append(br.tapered([(bx - 14, base), (bx - 6, base - 50), (bx, base - 88), (bx + 6, base - 128), (bx + 2, base - 162)], 11, 7))
        legs.append(br.tapered([(bx + 16, base), (bx + 8, base - 40), (bx, base - 88)], 9, 7))
        legs.append(br.tapered([(bx - 20, base - 88), (bx + 20, base - 88)], 7, 7))
    cv.fill(legs, iron())
    cv.fill(slats, wood)


def lamp_post(cv: br.Canvas, x: float, seed: int = 0):
    """플랫폼 등: 가는 쇠 기둥, 덩굴 받침, 꺼진 등(유리가 노을을 비춘다)."""
    base = SURFACE_Y
    rect_shadow(cv, x - 6, x + 6, 380, alpha=0.35)
    polys = [br.tapered([(x, base), (x, 430)], 12, 8), box(x - 15, base - 30, x + 15, base, seed, 0.6),
             br.tapered([(x, 476), (x - 22, 462), (x - 28, 446), (x - 20, 440)], 4, 2),
             br.tapered([(x, 476), (x + 22, 462), (x + 28, 446), (x + 20, 440)], 4, 2),
             wob([(x - 30, 402), (x + 30, 402), (x + 4, 380), (x - 4, 380)], 0.6, seed + 1),
             br.blob(x, 374, 5, 5, seed + 2, 0.05, 16)]
    cv.fill(polys, iron())
    glass = wob([(x - 22, 438), (x + 22, 438), (x + 17, 402), (x - 17, 402)], 0.5, seed + 3)

    def g(xx, yy, a):
        s = sun_side(xx, "props")
        u = (xx - x) / 22 * s
        c = mix(col(110, 76, 80), LIGHT_HOT, smooth(-0.2, 0.9, u)[..., None] * 0.85)
        return c
    cv.fill([glass], g)
    cv.fill([br.tapered([(x - 18, 438), (x + 18, 402)], 2, 2), br.tapered([(x, 438), (x, 402)], 2, 2)], col(46, 30, 36))


def name_sign(cv: br.Canvas, x: float):
    """3-1 역명판: 쇠기둥 둘, 크림 테 법랑 판(가운데 글자 자리는 비운다), 녹물, 담쟁이."""
    base = SURFACE_Y
    for px in (x - 140, x + 140):
        rect_shadow(cv, px - 7, px + 7, 300, alpha=0.35)
    posts = [br.tapered([(px, base), (px, 520)], 15, 12) for px in (x - 140, x + 140)]
    posts += [br.blob(px, 516, 11, 11, int(px), 0.05, 20) for px in (x - 140, x + 140)]
    cv.fill(posts, iron())
    frame = box(x - 196, 432, x + 196, 548, 81, 1.0)
    cv.fill([frame], iron(rim=0.9))
    plate = box(x - 182, 444, x + 182, 536, 82, 0.8)

    def enamel(xx, yy, a):
        n = br.noise2(xx, yy, 30, 12, 83, 3)
        inner = smooth(10, 16, np.minimum(np.minimum(xx - (x - 182), (x + 182) - xx), np.minimum(yy - 444, 536 - yy)))
        c = mix(col(226, 206, 178), mix(col(46, 66, 104), col(62, 86, 128), n[..., None]), inner[..., None])
        chip = smooth(0.74, 0.8, br.noise2(xx, yy, 9, 7, 84, 3))  # 이 빠진 법랑
        c = mix(c, col(70, 44, 40), (chip * 0.9)[..., None])
        rust = np.exp(-((xx - (x + 74)) / 16) ** 2) * smooth(470, 540, yy) * (0.4 + 0.6 * n)
        c = mix(c, col(150, 82, 52), (rust * 0.7)[..., None])
        sheen = smooth(0.6, 1.0, (xx - x) / 182) * 0.25  # 해 쪽(오른쪽)이 노을을 비춘다
        return mix(c, LIGHT, sheen[..., None])
    cv.fill([plate], enamel)
    ivy(cv, x - 140, base, 330, 91)


def ivy(cv: br.Canvas, x: float, base: float, h: float, seed: int):
    rng = br.rng_for("ivy", seed)
    stem = [(x + 10 * math.sin(k * 0.8), base - h * k / 14) for k in range(15)]
    dark, lit = [br.tapered(stem, 3, 1.2)], []
    for k in range(1, 15):
        px, py = stem[k]
        for _ in range(3):
            lf = br.leaf(px + rng.uniform(-14, 14), py + rng.uniform(-8, 8), rng.uniform(10, 17) * (1 - k / 22),
                         math.radians(rng.uniform(0, 360)), 0.55)
            (lit if rng.random() < 0.35 else dark).append(lf)
    cv.fill(dark, col(46, 62, 40))
    cv.fill(lit, col(150, 150, 70))


def station_house(cv: br.Canvas, x: float, rng):
    """3-2 역사: 돌 밑단, 회벽, 슬레이트 박공지붕(종 탑), 녹색 덧문 닫힌 아치 창, 사슬 감긴 문, 플랫폼 차양."""
    bx0, bx1 = x - 640, x + 440
    eave, top = 330.0, 150.0
    rect_shadow(cv, bx0, bx1, 120, alpha=0.3)
    wall = box(bx0, eave, bx1, SURFACE_Y, 101, 1.0)

    def plaster(xx, yy, a):
        n = br.noise2(xx, yy, 60, 40, 102, 4)
        stain = br.noise2(xx, yy, 14, 120, 103, 2)  # 빗물 자국(세로)
        c = mix(col(200, 156, 128), col(226, 186, 150), n[..., None])
        c = c * (0.92 + 0.12 * stain)[..., None]
        # 회반죽이 떨어져 벽돌이 드러난 곳(가장자리에 회반죽 턱 그늘)
        pn = br.noise2(xx, yy, 90, 46, 190, 3)
        bare = smooth(0.68, 0.72, pn) * (yy < 636)
        lip = np.clip(smooth(0.64, 0.68, pn) - bare, 0, 1)
        row = np.floor((yy - eave) / 15)
        bu = ((xx + (row % 2) * 17) % 34) / 34
        bv = ((yy - eave) % 15) / 15
        mortar = 1 - np.minimum(smooth(0.0, 0.09, bu) * smooth(1.0, 0.91, bu), smooth(0.0, 0.14, bv))
        tone = (np.sin(np.floor((xx + (row % 2) * 17) / 34) * 12.9 + row * 7.7) * 43758.5) % 1.0
        brick = mix(col(150, 74, 60), col(178, 98, 74), tone[..., None]) * (0.9 + 0.15 * n)[..., None]
        brick = mix(brick, col(196, 170, 150), mortar[..., None] * 0.8)
        c = mix(c * (1 - 0.18 * lip)[..., None], brick, bare[..., None])
        damp = smooth(540, 636, yy) * (0.5 + 0.5 * br.noise2(xx, yy, 40, 20, 191, 3))   # 올라온 습기
        c = c * (1 - 0.2 * damp)[..., None]
        plinth = smooth(640, 648, yy)
        stone = mix(col(126, 92, 84), col(160, 122, 106), br.noise2(xx, yy, 22, 14, 104, 3)[..., None])
        c = mix(c, stone, plinth[..., None])
        c = mix(c, c * 0.55, smooth(430, 470, yy)[..., None] * 0.9)  # 차양 밑 그늘(문·벤치 자리가 어둡다)
        quoin = np.minimum(np.abs(xx - bx0), np.abs(xx - bx1)) < 26
        c = np.where(quoin[..., None] & (yy[..., None] < 640), c * 0.86, c)
        s = sun_side(xx, "props")
        warm = smooth(eave + 10, 420, yy) * (1 - smooth(430, 470, yy))
        return mix(c, LIGHT, (warm * (0.25 + 0.15 * s))[..., None])
    cv.fill([wall], plaster)
    joints = []  # 밑단 돌 줄눈
    for yy in (680, 720, 760):
        joints.append(br.tapered([(bx0, yy), (bx1, yy + rng.uniform(-2, 2))], 2.5, 2.5))
    cv.fill(joints, col(70, 46, 50), 0.6)
    # 지붕: 슬레이트, 처마 그늘, 해 쪽 끝 금빛
    roof = wob([(bx0 - 50, eave + 6), (bx1 + 50, eave + 6), (bx1 - 70, top), (bx0 + 70, top)], 1.4, 105)

    def slate(xx, yy, a):
        n = br.noise2(xx, yy, 18, 8, 106, 3)
        row = smooth(0.0, 0.25, ((yy - top) % 15) / 15)
        c = mix(col(62, 52, 72), col(92, 78, 98), n[..., None]) * (0.8 + 0.2 * row)[..., None]
        moss = smooth(0.72, 0.8, br.noise2(xx, yy, 26, 14, 107, 3)) * smooth(top, eave, yy) * 0.7
        c = mix(c, col(96, 104, 62), (moss * 0.6)[..., None])
        e = rim_light(a, xx, "props", 4)
        return mix(c, LIGHT, (e * 0.9 + smooth(top + 40, top, yy) * 0.25)[..., None])
    cv.fill([roof], slate)
    cv.fill([box(bx0 - 54, eave, bx1 + 54, eave + 14, 108, 0.6)], solid(col(70, 44, 44), "props", 109, rim=0.4))
    # 굴뚝, 지붕 가운데 작은 종 탑
    cx = bx0 + 190
    cv.fill([box(cx, 92, cx + 54, 200, 110), box(cx - 6, 84, cx + 60, 96, 111, 0.6)], solid(col(130, 70, 56), "props", 112, rim=1.0, r=4))
    tx = (bx0 + bx1) / 2 + 40
    tower = [box(tx - 34, 86, tx + 34, 170, 113), wob([(tx - 46, 90), (tx + 46, 90), (tx, 40)], 0.8, 114)]
    cv.fill(tower, solid(col(186, 140, 116), "props", 115, rim=1.0, r=3))
    cv.fill([arch_poly(tx - 18, tx + 18, 104, 160, 116)], col(40, 24, 34))
    cv.fill([br.blob(tx, 128, 11, 13, 117, 0.05, 24)], solid(col(170, 120, 60), "props", 118, rim=1.0, r=2))
    # 아치 창: 덧문이 닫혀 있다(하나는 경첩이 빠져 비스듬히)
    for k, wx in enumerate((x - 500, x - 300, x + 230)):
        frame = arch_poly(wx - 8, wx + 138, 372, 606, 120 + k)
        cv.fill([[(px - 8, py + 7) for px, py in frame]], col(60, 30, 44), 0.35, blur=4)   # 창틀이 벽에 지는 그늘
        cv.fill([frame], solid(col(150, 110, 96), "props", 121, rim=0.8))
        glass = arch_poly(wx + 6, wx + 124, 386, 594, 122 + k)

        def g(xx, yy, a, wx=wx):
            c = mix(col(255, 186, 120), col(120, 64, 74), smooth(386, 600, yy)[..., None])
            return mix(c, c * 0.5, smooth(430, 470, yy)[..., None] * 0.7)
        cv.fill([glass], g)
        sh = []
        for d in (0, 1):
            sx0 = wx + 6 + d * 59
            if k == 1 and d == 1:  # 비스듬히 늘어진 덧문
                sh.append(wob([(sx0 + 6, 440), (sx0 + 66, 452), (sx0 + 56, 606), (sx0 - 4, 594)], 0.8, 130))
            else:
                sh.append(box(sx0, 440, sx0 + 59, 594, 131 + d + k * 2, 0.8))

        def shutter(xx, yy, a):
            n = br.noise2(xx, yy, 4, 50, 132, 3)
            slat = 0.82 + 0.18 * smooth(0.0, 0.3, ((yy - 440) % 12) / 12)
            c = mix(col(56, 90, 80), col(92, 132, 110), n[..., None]) * slat[..., None]
            peel = smooth(0.72, 0.78, br.noise2(xx, yy, 10, 16, 133, 3))
            c = mix(c, col(150, 120, 100), peel[..., None] * 0.8)
            return mix(c, c * 0.6, smooth(430, 470, yy)[..., None] * 0.5)
        cv.fill(sh, shutter)
        # 창턱의 웃자란 제라늄
        fl = []
        for _ in range(16):
            fl.append(br.blob(wx + 65 + rng.uniform(-70, 70), 612 + rng.uniform(-24, 2), rng.uniform(6, 11), rng.uniform(5, 9), rng.randint(0, 9999), 0.3, 20))
        cv.fill([box(wx - 14, 606, wx + 144, 626, 134, 0.6)], solid(col(120, 70, 52), "props", 135, rim=0.6))
        cv.fill(fl[:10], col(64, 84, 54))
        cv.fill(fl[10:], col(214, 76, 70))
        cv.fill([br.tapered([(wx + 6, 388), (wx + 6, 594)], 7, 7), box(wx + 6, 386, wx + 124, 394, 136 + k, 0.4)],
                col(40, 22, 34), 0.35, blur=2)   # 창 안쪽 깊이(위·왼쪽 그늘)
    ivy(cv, bx0 + 34, SURFACE_Y - 10, 440, 301)   # 담쟁이가 모서리를 타고 오른다
    ivy(cv, bx1 - 30, SURFACE_Y - 10, 300, 302)
    # 잠긴 문(3-2): 두 짝 널문, 빛바랜 청록, 사슬과 자물쇠. 위에 빈 간판.
    d0, d1 = x - 90, x + 90
    cv.fill([arch_poly(d0 - 14, d1 + 14, 520, SURFACE_Y, 140)], solid(col(120, 86, 78), "props", 141, rim=0.5))

    def door(xx, yy, a):
        n = br.noise2(xx, yy, 5, 70, 142, 3)
        board = 0.8 + 0.2 * smooth(0.0, 0.15, np.abs(((xx - d0) % 30) / 30 - 0.5))
        c = mix(col(52, 84, 88), col(78, 118, 116), n[..., None]) * board[..., None]
        peel = smooth(0.7, 0.76, br.noise2(xx, yy, 12, 20, 143, 3))
        c = mix(c, col(120, 84, 64), (peel * 0.8)[..., None])
        return c * 0.62
    cv.fill([arch_poly(d0, d1, 534, SURFACE_Y, 144)], door)
    cv.fill([br.tapered([(x, 540), (x, SURFACE_Y)], 4, 4)], col(28, 20, 26))
    chain = []
    for k in range(9):
        t = k / 8
        cxk, cyk = x - 46 + 92 * t, 640 + 26 * math.sin(t * math.pi)
        chain.append(br.blob(cxk, cyk, 7, 4.5, 150 + k, 0.05, 16))
    cv.fill(chain, solid(col(150, 120, 90), "props", 151, rim=1.0, r=2))
    cv.fill([box(x - 12, 656, x + 12, 684, 152, 0.4)], solid(col(176, 138, 70), "props", 153, rim=1.0, r=2))
    cv.fill([box(x - 110, 476, x + 110, 508, 154, 0.6)], solid(col(96, 62, 52), "props", 155, rim=0.6))
    # 차양: 처마 높이에서 앞으로 나온 지붕, 톱니 모양 나무 끝장식, 주물 기둥과 받침
    c0, c1 = bx0 - 40, bx1 + 260
    canopy = box(c0, 420, c1, 440, 160, 0.8)
    val = [(c0, 440)]
    xk = c0
    while xk < c1:
        val += [(xk + 9, 462), (xk + 18, 440)]
        xk += 18
    val += [(c1, 440)]
    cv.fill([canopy, val], solid(col(96, 58, 50), "props", 161, rim=0.9, r=3))
    cv.fill([br.tapered([(c0, 421), (c1, 421)], 3, 3)], LIGHT, 0.7)
    cols = []
    for px in np.arange(c0 + 70, c1, 390):
        if abs(px - (x + 300)) < 150 or abs(px - x) < 120:
            px += 160
        rect_shadow(cv, px - 6, px + 6, 340, alpha=0.3)
        cols.append(br.tapered([(px, SURFACE_Y), (px, 440)], 12, 10))
        cols.append(br.tapered([(px - 60, 444), (px - 26, 470), (px, 500)], 5, 4))
        cols.append(br.tapered([(px + 60, 444), (px + 26, 470), (px, 500)], 5, 4))
        cols.append(box(px - 14, SURFACE_Y - 22, px + 14, SURFACE_Y, int(px), 0.5))
    cv.fill(cols, iron())


def luggage_cart(cv: br.Canvas, x: float):
    base = SURFACE_Y
    rect_shadow(cv, x - 130, x + 130, 140)
    cv.fill([br.blob(wx, base - 26, 26, 26, int(wx), 0.03, 40) for wx in (x - 92, x + 92)]
            + [box(x - 130, base - 74, x + 130, base - 58, 201), br.tapered([(x + 126, base - 66), (x + 206, base - 150)], 7, 5)],
            solid(col(70, 44, 40), "props", 202, rim=0.8))
    for bx, by, bw, bh, c, s in ((-110, 0, 120, 60, col(126, 74, 52), 203), (16, 0, 96, 50, col(70, 88, 96), 204),
                                 (-80, -60, 88, 42, col(160, 116, 74), 205)):
        y1 = base - 74 + by
        cv.fill([box(x + bx, y1 - bh, x + bx + bw, y1, s, 0.8)], solid(c, "props", s, rim=0.9, r=3))
        cv.fill([box(x + bx + 6, y1 - bh + 10, x + bx + bw - 6, y1 - bh + 15, s + 50, 0.4)], col(60, 36, 34), 0.7)


def milk_churns(cv: br.Canvas, x: float):
    base = SURFACE_Y
    polys = []
    for k, dx in enumerate((-50, 0, 46)):
        mx = x + dx
        rect_shadow(cv, mx - 20, mx + 20, 80, alpha=0.4)
        polys.append(wob([(mx - 22, base), (mx + 22, base), (mx + 22, base - 44), (mx + 12, base - 66), (mx + 12, base - 80),
                          (mx - 12, base - 80), (mx - 12, base - 66), (mx - 22, base - 44)], 0.6, 210 + k))
    cv.fill(polys, solid(col(150, 140, 140), "props", 214, rim=1.0, r=3, grain=(6, 40)))
    cv.fill([box(x + dx - 23, base - 40, x + dx + 23, base - 34, 215 + i, 0.3) for i, dx in enumerate((-50, 0, 46))], col(90, 78, 82))


def platform_clock(cv: br.Canvas, x: float):
    """멈춘 역 시계(양면 시계를 쇠 받침에 건 것)."""
    rect_shadow(cv, x - 6, x + 6, 420, alpha=0.35)
    cv.fill([br.tapered([(x, SURFACE_Y), (x, 420)], 12, 9), box(x - 16, SURFACE_Y - 26, x + 16, SURFACE_Y, 220, 0.5),
             br.tapered([(x, 420), (x + 30, 396), (x + 56, 392)], 6, 5),
             br.blob(x + 56, 340, 50, 50, 221, 0.02, 64)], iron(rim=0.95))

    def face(xx, yy, a):
        n = br.noise2(xx, yy, 20, 20, 222, 2)
        c = mix(col(220, 200, 176), col(244, 228, 204), n[..., None])
        s = sun_side(xx, "props")
        return mix(c, LIGHT, (smooth(-0.6, 1.0, (xx - x - 56) / 42 * s) * 0.4)[..., None])
    cv.fill([br.blob(x + 56, 340, 41, 41, 223, 0.01, 64)], face)
    ticks = []
    for k in range(12):
        a = k / 12 * math.tau
        ticks.append(br.tapered([(x + 56 + math.sin(a) * 33, 340 - math.cos(a) * 33), (x + 56 + math.sin(a) * 38, 340 - math.cos(a) * 38)], 2.4, 2.4))
    ticks.append(br.tapered([(x + 56, 340), (x + 56 + 20, 340 - 11)], 4, 3))
    ticks.append(br.tapered([(x + 56, 340), (x + 56 - 6, 340 - 30)], 3, 2))
    cv.fill(ticks, col(40, 30, 34))


def weeds(cv: br.Canvas, rng, x0: float, x1: float, n: int, y0: float, y1: float, lit_share: float = 0.3, scale=1.0):
    dark, lit, flowers = [], [], []
    for _ in range(n):
        cx, cy = rng.uniform(x0, x1), rng.uniform(y0, y1)
        sc = scale * (0.7 + (cy - y0) / max(y1 - y0, 1) * 0.6)
        for _ in range(rng.randint(5, 12)):
            gx = cx + rng.gauss(0, 8 * sc)
            h = rng.uniform(10, 34) * sc
            lean = (gx - cx) * 0.6 + rng.uniform(-6, 6)
            blade = br.tapered([(gx, cy), (gx + lean * 0.3, cy - h * 0.5), (gx + lean, cy - h)], 3.2 * sc, 0.5)
            (lit if rng.random() < lit_share else dark).append(blade)
        if rng.random() < 0.3:
            for _ in range(rng.randint(2, 5)):
                r = rng.uniform(2.2, 3.6) * sc
                flowers.append(br.blob(cx + rng.gauss(0, 10), cy - rng.uniform(8, 26) * sc, r, r, rng.randint(0, 9999), 0.1, 10))
    cv.fill(dark, col(92, 80, 54))
    cv.fill(lit, col(196, 156, 92))
    cv.fill(flowers, col(244, 224, 180), 0.9)


def waiting_room(cv: br.Canvas, x0: float, w: float, rng):
    """3-6 대합실: 바깥 끝 벽(문 x0) → 안. 판벽, 노을 드는 아치 창, 빛줄기, 긴 의자, 매표창, 난로, 등."""
    # 바깥: 큰 대합실 건물의 끝벽(화면 위까지 솟은 벽돌 벽). 돌 띠, 높은 아치 창, 문 위 빈 간판, 처마 끝 그림자.
    ex0 = x0 - 440
    rect_shadow(cv, ex0, x0, 260, alpha=0.35)
    outer = box(ex0, -20, x0 + 20, SURFACE_Y, 301, 0.8)

    def brick(xx, yy, a):
        n = br.noise2(xx, yy, 16, 8, 302, 3)
        big = br.noise2(xx, yy, 90, 140, 308, 3)
        row = (yy + 20) // 16
        joint_y = smooth(0.0, 0.16, ((yy + 20) % 16) / 16)
        joint_x = smooth(0.0, 0.07, (((xx - ex0) + (row % 2) * 22) % 44) / 44)
        c = mix(col(104, 50, 48), col(146, 74, 60), n[..., None]) * (0.62 + 0.38 * np.minimum(joint_y, joint_x))[..., None]
        c = c * (0.85 + 0.25 * big)[..., None]
        band = np.exp(-((yy - 200) / 12) ** 2) + np.exp(-((yy - 640) / 10) ** 2)  # 돌 띠
        c = mix(c, col(176, 140, 120), np.clip(band, 0, 1)[..., None])
        c = mix(c, PLUM * 0.9, smooth(160, -20, yy)[..., None] * 0.5)      # 위쪽은 처마 그늘
        c = mix(c, c * 0.62, smooth(560, SURFACE_Y, yy)[..., None] * 0.5)
        lit = smooth(ex0 + 40, ex0, xx) * 0.6 + rim_light(a, xx, "props", 4) * 0.6
        return mix(c, LIGHT, lit[..., None] * (0.4 + 0.6 * smooth(-0.2, -1, sun_side(xx, "props")))[..., None])
    cv.fill([outer], brick)
    cv.fill([box(ex0 - 16, 186, x0 + 30, 210, 303, 0.6), box(ex0 - 10, 628, x0 + 24, 648, 309, 0.5)],
            solid(col(170, 132, 112), "props", 304, rim=1.0, r=3))
    cv.fill([arch_poly(ex0 + 110, ex0 + 290, 262, 590, 306)], solid(col(150, 116, 100), "props", 307, rim=0.9))
    win = arch_poly(ex0 + 124, ex0 + 276, 276, 578, 305)
    cv.fill([win], lambda xx, yy, a: mix(col(255, 204, 150), col(150, 76, 80), smooth(276, 578, yy)[..., None]))
    cv.fill([br.tapered([(ex0 + 200, 276), (ex0 + 200, 578)], 5, 5), br.tapered([(ex0 + 124, 430), (ex0 + 276, 430)], 5, 5),
             br.tapered([(ex0 + 162, 300), (ex0 + 162, 578)], 2.5, 2.5), br.tapered([(ex0 + 238, 300), (ex0 + 238, 578)], 2.5, 2.5)], IRON)
    cv.fill([box(x0 - 150, 500, x0 - 10, 540, 310, 0.6)], solid(col(84, 56, 50), "props", 311, rim=0.7))
    ivy(cv, ex0 + 30, SURFACE_Y, 420, 312)
    # 안: 판벽(아래 징두리판), 천장 들보
    inner = box(x0, -20, w + 20, SURFACE_Y, 310, 0.5)

    def wall(xx, yy, a):
        n = br.noise2(xx, yy, 6, 80, 311, 3)
        board = 0.84 + 0.16 * smooth(0.0, 0.1, np.abs(((xx - x0) % 46) / 46 - 0.5))
        c = mix(col(120, 74, 66), col(150, 98, 82), n[..., None]) * board[..., None]
        wains = smooth(574, 580, yy)
        c = mix(c, mix(col(84, 48, 42), col(110, 66, 50), n[..., None]), wains[..., None])
        c = mix(c, col(52, 30, 34), (smooth(200, 60, yy) * 0.8)[..., None])  # 천장 쪽 어둠
        c = mix(c, c * 0.55, smooth(x0 + 260, x0, xx)[..., None] * 0.6)    # 문 쪽 벽 그늘
        c = mix(c, c * 0.7, smooth(600, SURFACE_Y, yy)[..., None])         # 바닥 가까운 판벽은 한 단 어둡게
        return c
    cv.fill([inner], wall)
    beams = [box(x0, 0, w + 20, 46, 312, 0.6), box(x0, 46, w + 20, 58, 313, 0.4)]
    for bx in np.arange(x0 + 120, w, 300):
        beams.append(box(bx - 12, 0, bx + 12, 70, int(bx), 0.4))
    cv.fill(beams, solid(col(60, 34, 36), "props", 314, rim=0.2))
    cv.fill([box(x0, 570, w + 20, 580, 315, 0.4)], solid(col(70, 42, 40), "props", 316, rim=0.3))
    # 아치 창과 노을 빛줄기
    shafts, wins_x = [], []
    for wx in np.arange(x0 + 300, w - 160, 470):
        if abs(wx - (x0 + 760)) < 160:  # 매표창 자리 피하기
            continue
        wins_x.append(wx)
    for k, wx in enumerate(wins_x):
        cv.fill([arch_poly(wx - 12, wx + 212, 200, 534, 320 + k)], solid(col(70, 40, 40), "props", 321, rim=0.4))
        glass = arch_poly(wx, wx + 200, 212, 522, 330 + k)

        def g(xx, yy, a, wx=wx):
            c = mix(col(255, 222, 168), col(250, 150, 104), smooth(212, 522, yy)[..., None])
            hill = smooth(440, 470, yy + 20 * np.sin((xx - wx) / 40))  # 창밖 먼 언덕
            return mix(c, col(190, 108, 110), hill[..., None] * 0.6)
        cv.fill([glass], g)
        cv.fill([br.tapered([(wx + 100, 212), (wx + 100, 522)], 6, 6), br.tapered([(wx, 370), (wx + 200, 370)], 6, 6),
                 br.tapered([(wx + 50, 230), (wx + 50, 522)], 3, 3), br.tapered([(wx + 150, 230), (wx + 150, 522)], 3, 3)], col(60, 34, 36))
        shafts.append([(wx, 260), (wx + 200, 260), (wx + 560, SURFACE_Y + 160), (wx + 300, SURFACE_Y + 160)])
    # 매표창
    tw = x0 + 680
    cv.fill([box(tw, 300, tw + 190, 540, 340), box(tw - 16, 520, tw + 206, 540, 341, 0.6)], solid(col(84, 50, 44), "props", 342, rim=0.4))
    cv.fill([arch_poly(tw + 16, tw + 174, 320, 516, 343)], col(34, 22, 28))
    cv.fill([br.tapered([(tw + 20 + k * 22, 330), (tw + 20 + k * 22, 516)], 2.5, 2.5) for k in range(8)], col(160, 126, 86), 0.9)
    # 시계(멈춤)와 빈 시간표 판
    cx = tw + 95
    cv.fill([br.blob(cx, 240, 36, 36, 350, 0.02, 48)], solid(col(60, 36, 36), "props", 351, rim=0.6))
    cv.fill([br.blob(cx, 240, 28, 28, 352, 0.02, 48)], col(232, 214, 188))
    cv.fill([br.tapered([(cx, 240), (cx + 15, 232)], 3, 2), br.tapered([(cx, 240), (cx - 3, 218)], 2.4, 1.6)], col(40, 28, 30))
    # 난로와 연통
    st = w - 420
    rect_shadow(cv, st - 50, st + 50, 120, alpha=0.4)
    cv.fill([br.blob(st, SURFACE_Y - 140, 160, 120, 364, 0.05)], LIGHT, 0.12, blur=50)   # 난로 둘레 따뜻한 기운
    cv.fill([br.tapered([(st - 34, SURFACE_Y), (st - 30, SURFACE_Y - 22)], 7, 6), br.tapered([(st + 34, SURFACE_Y), (st + 30, SURFACE_Y - 22)], 7, 6),
             wob([(st - 44, SURFACE_Y - 20), (st + 44, SURFACE_Y - 20), (st + 48, 690), (st + 40, 650), (st - 40, 650), (st - 48, 690)], 0.8, 360),
             box(st - 54, 638, st + 54, 652, 361, 0.5), wob([(st - 30, 638), (st + 30, 638), (st + 18, 616), (st - 18, 616)], 0.6, 365),
             br.tapered([(st, 620), (st, 150), (st + 6, 110), (st + 40, 80), (st + 40, -20)], 16, 15)],
            solid(col(48, 34, 38), "props", 362, rim=0.8, r=3, contrast=0.4))
    cv.fill([box(st - 50, 706, st + 50, 712, 366, 0.3), box(st - 52, 668, st + 52, 674, 367, 0.3)], col(84, 58, 50), 0.8)   # 쇠 띠
    cv.fill([box(st - 18, 722, st + 18, 752, 363, 0.4)], col(34, 22, 26))
    cv.fill([box(st - 13, 727, st + 13, 748, 368, 0.4)], lambda xx, yy, a: mix(col(255, 186, 96), col(180, 64, 40), smooth(727, 748, yy)[..., None]))
    cv.fill([br.blob(st, 740, 40, 26, 369, 0.1)], col(255, 150, 80), 0.25, blur=14)
    # 긴 의자(창 아래)
    for k, bxk in enumerate(np.arange(x0 + 320, w - 520, 330)):
        if abs(bxk - (tw + 95)) < 200:
            continue
        rect_shadow(cv, bxk - 120, bxk + 120, 110, alpha=0.3)
        cv.fill([box(bxk - 112, 612, bxk - 100, SURFACE_Y, 390 + k, 0.4), box(bxk + 100, 612, bxk + 112, SURFACE_Y, 395 + k, 0.4),
                 box(bxk - 108, 740, bxk + 108, 748, 396 + k, 0.4)], solid(col(70, 42, 36), "props", 399 + k, rim=0.6, r=2))
        planks = [box(bxk - 126, 692 + j * 11, bxk + 126, 701 + j * 11, 370 + k * 5 + j, 0.5) for j in range(2)]   # 앉는 판 두 장
        planks += [box(bxk - 124, 606 + j * 22, bxk + 124, 622 + j * 22, 380 + k * 5 + j, 0.5) for j in range(3)]  # 등판 세 장(틈)
        cv.fill(planks, solid(WOOD, "props", 400 + k, rim=0.9, r=2, grain=(40, 3), contrast=0.4))
    # 매달린 등(꺼짐)
    lamps = []
    for lxp in np.arange(x0 + 520, w - 100, 620):
        lamps += [br.tapered([(lxp, 58), (lxp, 300)], 2.4, 2.4), wob([(lxp - 30, 330), (lxp + 30, 330), (lxp + 12, 300), (lxp - 12, 300)], 0.5, int(lxp))]
    cv.fill(lamps, col(56, 36, 36))
    # 빛줄기(창 → 바닥), 공기 중 먼지
    for poly in shafts:
        def f(xx, yy, a):
            return np.broadcast_to(LIGHT, xx.shape + (3,)), 0.35 + 0.65 * smooth(SURFACE_Y + 160, 300, yy)
        cv.fill([poly], f, 0.3, blur=24)
    motes(cv, rng, x0 + 200, w, 240, 760, 90, 0.7)
    # 문틀(문은 안으로 열려 벽에 붙은 얇은 판)
    cv.fill([box(x0 - 20, 280, x0 + 24, SURFACE_Y, 410, 0.6), box(x0 - 30, 268, x0 + 34, 288, 411, 0.6)],
            solid(col(84, 52, 46), "props", 412, rim=0.9, r=3))
    cv.fill([box(x0 + 24, 296, x0 + 40, SURFACE_Y, 413, 0.6)], solid(col(44, 52, 54), "props", 414, rim=0.2))


def motes(cv: br.Canvas, rng, x0, x1, y0, y1, n, alpha=0.9):
    glow, core = [], []
    for _ in range(n):
        px, py, r = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(1.4, 3.2)
        glow.append(br.blob(px, py, r * 4, r * 4, rng.randint(0, 9999), 0.05, 16))
        core.append(br.blob(px, py, r, r, rng.randint(0, 9999), 0.05, 12))
    cv.fill(glow, LIGHT, 0.2 * alpha, blur=5)
    cv.fill(core, LIGHT_HOT, alpha)


# ---------------------------------------------------------------- 층


# ---------------------------------------------------------------- 플랫폼 소품(#163)
MAILBOX_X = 1300.0      # 역사 왼쪽 벽 앞 빨간 우체통
SUITCASE_X = 5180.0     # 누가 두고 간 가방 더미(3-6 하늘이가 냄새 맡는 자리 앞)
BIKE_X = 5640.0         # 등 기둥(5600)에 기대 둔 자전거
CAT_X = 5990.0          # 짐수레 오른쪽 끝 파란 상자에 앉은 고양이(꼬리는 Swing). 3-5에서 하윤 머리 뒤를 비킨다
POTS_X = 7700.0         # 대합실 문 앞 제라늄 화분
SIGN_HANG = (2700.0, 462.0)   # 차양 끝에 매달린 작은 나무 판(Swing)


def mailbox(cv: br.Canvas, x: float):
    """둥근 지붕의 빨간 우체통(투입구, 법랑 판, 아래 받침)."""
    base = SURFACE_Y
    rect_shadow(cv, x - 26, x + 26, 150, alpha=0.4)
    body = wob([(x - 26, base), (x + 26, base), (x + 26, base - 120), (x + 18, base - 140), (x, base - 146), (x - 18, base - 140),
                (x - 26, base - 120)], 0.6, 601)
    cv.fill([body], solid(col(156, 46, 40), "props", 602, rim=1.0, r=3, grain=(8, 30)))
    cv.fill([box(x - 30, base - 14, x + 30, base, 603, 0.4), box(x - 28, base - 126, x + 28, base - 118, 604, 0.4)],
            solid(col(70, 30, 32), "props", 605, rim=0.7))
    cv.fill([box(x - 14, base - 104, x + 14, base - 98, 606, 0.3)], col(36, 18, 20))   # 투입구
    cv.fill([box(x - 12, base - 84, x + 12, base - 64, 607, 0.3)], col(214, 190, 150), 0.85)   # 수거 시간 판


def suitcases(cv: br.Canvas, x: float):
    """낡은 가죽 가방 둘과 모자 상자: 끈, 쇠 모서리, 누군가 두고 간 것."""
    base = SURFACE_Y
    rect_shadow(cv, x - 80, x + 70, 110, alpha=0.45)
    items = [((-80, 0, 110, 62), col(118, 70, 46), 611), ((-64, -62, 84, 44), col(70, 86, 86), 612)]
    for (bx, by, bw, bh), c, sd in items:
        y1 = base + by
        cv.fill([box(x + bx, y1 - bh, x + bx + bw, y1, sd, 0.8)], solid(c, "props", sd, rim=0.9, r=3))
        cv.fill([box(x + bx + bw * 0.3, y1 - bh, x + bx + bw * 0.3 + 6, y1, sd + 10, 0.3),
                 box(x + bx + bw * 0.7, y1 - bh, x + bx + bw * 0.7 + 6, y1, sd + 11, 0.3)], col(52, 34, 30), 0.8)   # 끈
        cv.fill([br.tapered([(x + bx + bw * 0.4, y1 - bh), (x + bx + bw * 0.5, y1 - bh - 10), (x + bx + bw * 0.6, y1 - bh)], 4, 4)],
                col(52, 34, 30))   # 손잡이
    hat = br.blob(x + 52, base - 22, 26, 22, 613, 0.05, 40, flat_bottom=base)
    cv.fill([hat], solid(col(176, 150, 120), "props", 614, rim=0.9, r=3))
    cv.fill([br.tapered([(x + 26, base - 30), (x + 78, base - 30)], 4, 4)], col(140, 60, 56), 0.9)   # 리본


def bicycle(cv: br.Canvas, x: float):
    """등 기둥에 기대 둔 낡은 자전거(바퀴 테·살, 앞 바구니). 기둥 쪽으로 조금 기울었다."""
    base = SURFACE_Y
    rect_shadow(cv, x - 90, x + 90, 90, alpha=0.35)
    r = 44
    wheels = [(x - 66, base - r), (x + 66, base - r)]
    rings, spokes = [], []
    for cx, cy in wheels:
        outer = br.blob(cx, cy, r, r, int(cx), 0.0, 64)
        inner = br.blob(cx, cy, r - 6, r - 6, int(cx) + 1, 0.0, 64)
        rings.append(outer + inner[::-1][:1] + inner[::-1] + outer[:1])
        for k in range(8):
            a = k / 8 * math.pi
            spokes.append(br.tapered([(cx - math.cos(a) * (r - 6), cy - math.sin(a) * (r - 6)), (cx + math.cos(a) * (r - 6), cy + math.sin(a) * (r - 6))], 1.2, 1.2))
    cv.fill(spokes, col(70, 52, 54), 0.7)
    cv.fill(rings, iron())
    frame = [br.tapered([(x - 66, base - r), (x - 10, base - r - 2), (x + 66, base - r)], 6, 6),
             br.tapered([(x - 10, base - r - 2), (x - 26, base - r - 58), (x + 40, base - r - 54), (x + 66, base - r)], 6, 6),
             br.tapered([(x + 40, base - r - 54), (x + 50, base - r - 78), (x + 72, base - r - 82)], 5, 4),
             br.tapered([(x - 26, base - r - 58), (x - 30, base - r - 70)], 5, 5)]
    cv.fill(frame, solid(col(60, 84, 80), "props", 621, rim=0.9, r=2))
    cv.fill([box(x - 44, base - r - 78, x - 16, base - r - 70, 622, 0.4)], col(46, 30, 30))   # 안장
    basket = wob([(x + 52, base - r - 76), (x + 96, base - r - 76), (x + 92, base - r - 46), (x + 56, base - r - 46)], 0.8, 623)
    cv.fill([basket], solid(col(150, 110, 66), "props", 624, rim=0.9, r=2, grain=(4, 4)))


def cat_on_crate(cv: br.Canvas, x: float, top: float):
    """짐수레 위 상자에 앉은 고양이 실루엣: 해를 보고 있다(역광이라 어둡고 가장자리만 금빛). 꼬리는 따로(Swing)."""
    body = br.blob(x, top - 26, 22, 28, 631, 0.06, 40, flat_bottom=top)
    head = br.blob(x + 12, top - 58, 14, 13, 632, 0.04, 30)
    ears = [[(x + 2, top - 64), (x + 6, top - 80), (x + 12, top - 66)], [(x + 14, top - 66), (x + 22, top - 79), (x + 24, top - 62)]]
    cv.fill([[(px + 2, py - 1) for px, py in q] for q in [body, head] + ears], LIGHT_HOT, 0.9)
    cv.fill([body, head] + ears, col(40, 26, 32))


def geranium_pots(cv: br.Canvas, x: float):
    """대합실 문 앞 테라코타 화분 둘: 시들었다 다시 핀 붉은 제라늄."""
    base = SURFACE_Y
    rng = br.rng_for("pots", x)
    for k, dx in enumerate((0, 74)):
        px = x + dx
        hgt = 46 if k == 0 else 38
        rect_shadow(cv, px - 26, px + 26, 60, alpha=0.4)
        cv.fill([wob([(px - 26, base - hgt), (px + 26, base - hgt), (px + 18, base), (px - 18, base)], 0.5, 641 + k)],
                solid(col(168, 92, 60), "props", 643 + k, rim=0.9, r=2))
        leaves, flowers = [], []
        for _ in range(16):
            lx_, ly_ = px + rng.gauss(0, 16), base - hgt - rng.uniform(4, 30)
            leaves.append(br.blob(lx_, ly_, rng.uniform(6, 9), rng.uniform(5, 7), rng.randint(0, 9999), 0.2, 14))
        for _ in range(5):
            fx_, fy_ = px + rng.gauss(0, 12), base - hgt - rng.uniform(24, 44)
            flowers.append(br.blob(fx_, fy_, rng.uniform(5, 7), rng.uniform(4, 6), rng.randint(0, 9999), 0.3, 14))
        cv.fill(leaves, col(70, 90, 54))
        cv.fill(flowers, col(206, 60, 56))
        cv.fill([[(a + 1.5, b - 1.5) for a, b in f] for f in flowers[:3]], LIGHT_HOT, 0.5)


def swing_sprites():
    """장소 씬 Swing이 흔드는 그림(맨 위 가운데가 매단 점): 차양 끝 나무 판, 고양이 꼬리(밑동이 위)."""
    out = pa.OUT_DIR / "station"
    out.mkdir(parents=True, exist_ok=True)
    W, Hh = 90, 70
    cv = br.Canvas(W, "hang")
    cv.fill([br.tapered([(W / 2 - 26, 2), (W / 2 - 26, 22)], 2, 2), br.tapered([(W / 2 + 26, 2), (W / 2 + 26, 22)], 2, 2)], col(50, 36, 34))
    board = [(W / 2 - 38, 20), (W / 2 + 38, 21), (W / 2 + 37, 58), (W / 2 - 39, 57)]
    cv.fill([[(a + 2, b - 1) for a, b in board]], LIGHT_HOT, 0.8)

    def wood(xx, yy, a):
        n = br.noise2(xx, yy, 30, 3, 651, 3)
        c = mix(col(96, 60, 44), col(140, 92, 62), n[..., None])
        return mix(c, LIGHT, (smooth(W / 2, W / 2 + 38, xx) * 0.3)[..., None])
    cv.fill([board], wood)
    cv.fill([br.tapered([(W / 2 - 24, 34), (W / 2 + 22, 34)], 3, 3), br.tapered([(W / 2 - 18, 44), (W / 2 + 14, 44)], 3, 3)],
            col(232, 214, 180), 0.75)   # 바랜 글씨 자국("대합실 →")
    cv.fill([br.tapered([(W / 2 + 18, 44), (W / 2 + 26, 39), (W / 2 + 18, 34)], 2.5, 2.5)], col(232, 214, 180), 0.75)
    cv.image(grain=0).crop((0, 0, W, Hh)).save(out / "sprite_station_hang.png", optimize=True)
    # 고양이 꼬리: 밑동(맨 위 가운데)에서 아래로 늘어졌다 끝이 말려 올라간다
    W, Hh = 50, 70
    cv = br.Canvas(W, "tail")
    tail = br.tapered([(W / 2, 3), (W / 2 + 2, 24), (W / 2 + 10, 44), (W / 2 + 18, 56), (W / 2 + 22, 50), (W / 2 + 20, 42)], 8, 5)
    cv.fill([[(a + 1.5, b - 1) for a, b in tail]], LIGHT_HOT, 0.85)
    cv.fill([tail], col(40, 26, 32))
    cv.image(grain=0).crop((0, 0, W, Hh)).save(out / "sprite_station_tail.png", optimize=True)


def paint(width: float, markers: dict[str, float]) -> dict[str, pa.Layer]:
    mk = markers.get
    layers: dict[str, pa.Layer] = {}
    x31, x32, x33 = mk("3-1", 776), mk("3-2", 2118), mk("3-3", 3325)
    x36 = mk("3-6", 8555)
    door_x = x36 - 700  # 대합실 문(7855)
    key_x = 2414.0      # 벤치 밑 열쇠(Look_3-2_Bench, 부탁 목표 4000 - 1586)

    # ---------------- 하늘: 위는 보랏빛, 지평선은 주황·금빛. 해가 3-4 자리 지평선에 걸린다.
    w = pa.layer_width(width, "sky")
    cv = br.Canvas(w, "sky")
    sx, sy = lx(X_SUN + 180, "sky"), 628.0   # 아래 1/3쯤은 지평선 산맥(632~)에 가린다
    cv.gradient_rect(-10, -10, w + 10, H + 10, [
        (0.0, col(54, 48, 102)), (0.22, col(104, 74, 134)), (0.42, col(184, 104, 140)), (0.54, col(232, 134, 120)),
        (0.62, col(252, 172, 112)), (0.68, col(255, 206, 144)), (1.0, col(240, 160, 110)),
    ])
    rng = br.rng_for("station", "sky")
    cv.fill([br.blob(sx, sy, 1700, 600, 1, 0.05)], col(255, 170, 110), 0.55, blur=220)
    cv.fill([br.blob(sx, sy, 640, 300, 2, 0.05)], LIGHT, 0.6, blur=130)
    rays = []
    for k in range(9):
        a = math.radians(200 + k * 17 + rng.uniform(-5, 5))
        a2 = a + math.radians(rng.uniform(2.5, 5))
        ln = rng.uniform(800, 1400)
        rays.append([(sx, sy), (sx + math.cos(a) * ln, sy + math.sin(a) * ln), (sx + math.cos(a2) * ln, sy + math.sin(a2) * ln)])

    def ray(xx, yy, a):
        d = np.hypot(xx - sx, yy - sy)
        return np.broadcast_to(LIGHT_HOT, xx.shape + (3,)), smooth(1300, 100, d)
    cv.fill(rays, ray, 0.08, blur=24)
    cv.fill([br.blob(sx, sy, 170, 130, 3, 0.05)], LIGHT_HOT, 0.55, blur=50)
    # 해: 작게(반지름 35), 외곽선 없이 가운데가 하얗고 가장자리는 금빛으로 번진다
    cv.fill([br.blob(sx, sy, 40, 40, 4, 0.01, 80)], col(255, 232, 186), 0.75, blur=8)

    def disc(xx, yy, a):
        d = np.hypot(xx - sx, yy - sy) / 35.0
        return mix(col(255, 250, 236), col(255, 214, 150), smooth(0.2, 1.0, d)[..., None]), np.clip(1.15 - d, 0, 1)
    cv.fill([br.blob(sx, sy, 35, 35, 5, 0.01, 80)], disc, 1.0, blur=2.5)
    layers["sky"] = cv.layer(0.0, 1)

    # ---------------- 흐르는 노을 구름(#158): 하늘 그림에서 빼고 띠로 낸다(Fx_Clouds가 민다). 해 앞을 지날 때도
    # 너무 튀지 않게 열기는 고르게 두고, 아래(지평선 쪽) 구름일수록 노을에 물든다.
    cv = br.Canvas(3600, "fx_clouds")
    stratus(cv, br.rng_for("station", "clouds"), 0, 0, 13, 150, 560, heat_const=0.55, wrap=True)
    layers["fx_clouds"] = cv.layer(0.0, 11)

    # ---------------- 지평선: 먼 산맥. 해 쪽은 거의 빛에 녹는다.
    w = pa.layer_width(width, "horizon")
    cv = br.Canvas(w, "horizon")
    cv.fill([br.edge_band(-20, w + 20, 632, 44, 11, 420, 10, down=False)], solid(col(110, 74, 120), "horizon", 12, rim=0.6, r=2))
    cv.fill([br.edge_band(-20, w + 20, 668, 20, 13, 300, 10, down=False)], solid(col(120, 74, 112), "horizon", 14, rim=0.5, r=2))
    layers["horizon"] = cv.layer(2.0, 2)

    # ---------------- 먼 언덕: 돌다리, 마을과 첨탑, 미루나무 줄
    w = pa.layer_width(width, "far")
    cv = br.Canvas(w, "far")
    rng = br.rng_for("station", "far")
    band = br.edge_band(-20, w + 20, 684, 16, 21, 360, 8, down=False)
    xs = np.array([p[0] for p in band[:-2]])
    ys = np.array([p[1] for p in band[:-2]])

    def ground_far(x):
        return float(np.interp(x, xs, ys))
    body = col(116, 66, 100)
    vx = lx(6200, "far")
    viaduct(cv, vx - 380, vx + 380, 596, ground_far(vx) + 8, "far", body * 0.95)
    cv.fill([band], solid(body, "far", 22, rim=0.7, r=2))
    village(cv, rng, lx(1300, "far"), ground_far, "far", body, 9)
    village(cv, rng, lx(8200, "far"), ground_far, "far", body, 6)
    x = 0.0
    while x < w:
        if abs(x - lx(X_SUN, "far")) > 160:
            for k in range(rng.randint(2, 6)):
                px = x + k * rng.uniform(16, 26)
                tree(cv, rng, px, ground_far(px) + 4, rng.uniform(34, 52), "far", body * 1.02, "oak")   # 미루나무 줄은 해 앞에서 서 있는 사람처럼 보여 둥근 덤불로
        x += rng.uniform(300, 800)
    layers["far"] = cv.layer(1.2, 3)

    # ---------------- 구릉: 조각보 밭, 산울타리 나무 줄, 철길 따라 선 전신주
    w = pa.layer_width(width, "hills")
    cv = br.Canvas(w, "hills")
    rng = br.rng_for("station", "hills")
    band = br.edge_band(-20, w + 20, 700, 12, 31, 300, 8, down=False)
    xs = np.array([p[0] for p in band[:-2]])
    ys = np.array([p[1] for p in band[:-2]])

    def ground_h(x):
        return float(np.interp(x, xs, ys))

    def fields(xx, yy, a):
        idx = np.floor((xx + 140 * br.fbm1(yy * 0 + xx, 32, 900, 2)) / 340)
        tone = (np.sin(idx * 12.9898) * 43758.5453) % 1.0
        c = mix(col(150, 84, 96), col(178, 110, 96), tone[..., None])
        c = mix(c, col(132, 92, 104), (tone > 0.7)[..., None] * 0.6)
        e = rim_light(a, xx, "hills", 2)
        return fogged(mix(c, LIGHT, (e * 0.8)[..., None]), "hills", xx, yy)
    cv.fill([band], fields)
    x = 40.0
    while x < w:  # 산울타리 나무 줄
        run = rng.uniform(260, 620)
        tx = x
        while tx < min(x + run, w):
            if abs(tx - lx(X_SUN, "hills")) > 140:
                tree(cv, rng, tx, ground_h(tx) + 6, rng.uniform(28, 44), "hills", col(104, 56, 84))
            tx += rng.uniform(18, 30)
        x += run + rng.uniform(260, 700)
    poles, tops = [], []
    for px in np.arange(100, w, 250):
        g = ground_h(px) + 4
        poles.append(br.tapered([(px, g), (px, g - 74)], 3.4, 2.4))
        poles.append(br.tapered([(px - 9, g - 66), (px + 9, g - 66)], 2, 2))
        tops.append((px, g - 66))
    wires = []
    for (xa, ya), (xb, yb) in zip(tops, tops[1:]):
        path = [(xa + (xb - xa) * t, ya + (yb - ya) * t + 8 * math.sin(t * math.pi)) for t in np.linspace(0, 1, 12)]
        wires.append(br.tapered(path, 1.2, 1.2))
    cv.fill(poles, fogged(col(90, 50, 72), "hills", np.array([0.0]), np.array([600.0]))[0])
    cv.fill(wires, fogged(col(90, 50, 72), "hills", np.array([0.0]), np.array([600.0]))[0], 0.7)
    layers["hills"] = cv.layer(0.6, 4)

    # ---------------- 가운데: 철길 너머 둑, 큰 나무, 급수탑·신호소·화차(3-4 앞은 비운다)
    w = pa.layer_width(width, "mid")
    cv = br.Canvas(w, "mid")
    rng = br.rng_for("station", "mid")
    band = br.edge_band(-20, w + 20, 712, 8, 41, 260, 8, down=False)
    xs = np.array([p[0] for p in band[:-2]])
    ys = np.array([p[1] for p in band[:-2]])

    def ground_m(x):
        return float(np.interp(x, xs, ys))
    body = col(86, 46, 66)
    cv.fill([band], solid(body, "mid", 42, rim=0.8, r=3))
    focal = lx(X_SUN, "mid")
    for wxp, kind, s in ((300, "oak", 200), (1500, "poplar", 300), (1750, "oak", 230), (5000, "oak", 250), (6420, "poplar", 300),
                         (7600, "oak", 220), (8900, "oak", 260), (9400, "poplar", 300)):
        px = lx(wxp, "mid")
        if abs(px - focal) > 420 and px < w:
            tree(cv, rng, px, ground_m(px) + 4, s, "mid", col(66, 34, 54), kind)
    water_tower(cv, lx(5350, "mid"), ground_m(lx(5350, "mid")) + 4, "mid", mix(col(70, 38, 54), HAZE, 0.22))
    signal_box(cv, lx(6700, "mid"), ground_m(lx(6700, "mid")) + 4, "mid", mix(col(74, 40, 54), HAZE, 0.18), col(255, 150, 96))
    wagon(cv, lx(2300, "mid"), ground_m(lx(2300, "mid")) + 6, "mid", col(140, 64, 52), col(60, 32, 44))
    layers["mid"] = cv.layer(0.4, 5)

    # ---------------- 가까운 곳: 철길 뒤 웃자란 풀, 억새, 들꽃, 끊긴 울타리
    w = pa.layer_width(width, "near")
    cv = br.Canvas(w, "near")
    rng = br.rng_for("station", "near")
    cv.fill([br.edge_band(-20, w + 20, 700, 6, 51, 200, 8, down=False)], solid(col(92, 52, 54), "near", 52, rim=0.6))
    fence = []
    x = rng.uniform(100, 400)
    while x < w:
        run = rng.uniform(300, 800)
        posts = list(np.arange(x, x + run, 66))
        for px in posts:
            tilt = rng.uniform(-7, 7)
            fence.append(br.tapered([(px, 704), (px + tilt, 652)], 7, 5))
        if len(posts) > 2:
            half = posts[: len(posts) // 2 + 1]
            fence.append(br.tapered([(px, 668 + 3 * math.sin(px)) for px in half], 3.4, 3.4))
        x += run + rng.uniform(500, 1400)
    cv.fill(fence, solid(col(72, 40, 44), "near", 53, rim=0.9, r=2))
    blades_d, blades_l = [], []
    for _ in range(int(w / 3)):
        gx = rng.uniform(0, w)
        gy = rng.uniform(690, 706)
        h = rng.uniform(10, 46)
        lean = rng.uniform(-14, 2)
        b = br.tapered([(gx, gy), (gx + lean * 0.3, gy - h * 0.5), (gx + lean, gy - h)], 3, 0.5)
        (blades_l if rng.random() < 0.35 else blades_d).append(b)
    cv.fill(blades_d, solid(col(100, 66, 58), "near", 54, rim=0.0))
    cv.fill(blades_l, solid(col(226, 168, 112), "near", 55, rim=0.0))
    plumes = []
    for _ in range(int(w / 48)):  # 억새 이삭: 끝이 바람 쪽(왼쪽)으로 휘어 늘어진 가는 깃(덩어리를 얹으면 사람 머리처럼 보였다)
        gx, gy = rng.uniform(0, w), rng.uniform(694, 704)
        h = rng.uniform(44, 76)
        lean = rng.uniform(-24, -6)
        tx, ty = gx + lean, gy - h
        plumes.append(br.tapered([(gx, gy), (gx + lean * 0.5, gy - h * 0.6), (tx, ty)], 1.8, 1))
        for k in range(3):
            d = rng.uniform(10, 18)
            plumes.append(br.tapered([(tx, ty + k * 4), (tx - d * 0.6, ty + k * 4 - 2), (tx - d, ty + k * 4 + d * 0.35)], 2.2, 0.4))
    cv.fill(plumes, solid(col(214, 168, 136), "near", 56, rim=0.6, r=2), 0.5)
    flowers = []
    x = 0.0
    while x < w:
        for _ in range(rng.randint(10, 26)):
            r = rng.uniform(2, 3.4)
            flowers.append(br.blob(x + rng.gauss(0, 40), rng.uniform(672, 700), r, r, rng.randint(0, 9999), 0.1, 10))
        x += rng.uniform(200, 600)
    cv.fill(flowers, fogged(col(250, 220, 170), "near", np.array([0.0]), np.array([690.0]))[0], 0.9)
    layers["near"] = cv.layer(0.0, 6)

    # ---------------- 땅: 철길(자갈·침목·노을을 비추는 레일), 돌 플랫폼, 대합실 마루
    w = pa.layer_width(width, "ground")
    cv = br.Canvas(w, "ground")
    rng = br.rng_for("station", "ground")

    def ballast(xx, yy, a):
        n = br.noise2(xx, yy, 5, 4, 61, 3)
        c = mix(col(70, 46, 52), col(130, 92, 90), n[..., None])
        c = mix(c, col(96, 90, 56), (smooth(0.7, 0.8, br.noise2(xx, yy, 40, 10, 62, 3)) * 0.7)[..., None])  # 자갈 틈 풀
        glow = sun_near(xx, "ground", 900) * smooth(690, 740, yy)
        return mix(c, LIGHT, (glow * 0.2)[..., None]) * (0.8 + 0.2 * smooth(690, 776, yy))[..., None]
    cv.fill([br.edge_band(-20, w + 20, 692, 3, 60, 120, 8, down=False)], ballast)
    sleepers = []
    for sxp in np.arange(0, w, 54):
        sxp += rng.uniform(-3, 3)
        sleepers.append(wob([(sxp - 2, 720), (sxp + 20, 720), (sxp + 26, 766), (sxp - 6, 766)], 0.6, int(sxp)))
    cv.fill(sleepers, solid(col(64, 40, 38), "ground", 63, rim=0.0, grain=(4, 20)))

    def rail(y, hgt):
        def f(xx, yy, a):
            top = smooth(y + hgt * 0.5, y - hgt * 0.4, yy)
            glint = 0.35 + 0.65 * sun_near(xx, "ground", 1300)
            c = mix(col(86, 46, 40), col(120, 70, 56), br.noise2(xx, yy, 20, 3, 64, 2)[..., None])
            return mix(c, LIGHT_HOT, (top * glint)[..., None])
        return f
    for y, hgt in ((714, 7), (748, 9)):
        cv.fill([box(-20, y - hgt / 2, w + 20, y + hgt / 2, int(y), 0.3)], rail(y, hgt))
        cv.fill([box(-20, y + hgt / 2, w + 20, y + hgt / 2 + 4, int(y) + 1, 0.3)], col(50, 30, 34))
    weeds(cv, rng, 0, w, int(w / 30), 712, 770, 0.35, 0.8)
    # 플랫폼 가장자리 돌: 윗면이 노을에 밝다
    edge = box(-20, PLATFORM_Y, w + 20, SURFACE_Y, 65, 0.6)

    def coping(xx, yy, a):
        n = br.noise2(xx, yy, 30, 6, 66, 3)
        joint = smooth(0.0, 0.03, np.abs(((xx + 40) % 120) / 120 - 0.5) * 2)
        c = mix(col(150, 116, 108), col(196, 156, 134), n[..., None]) * (0.7 + 0.3 * joint)[..., None]
        top = smooth(PLATFORM_Y + 7, PLATFORM_Y, yy) * (0.4 + 0.6 * sun_near(xx, "ground", 2200))
        return mix(c, LIGHT_HOT, (top * 0.8)[..., None])
    cv.fill([edge], coping)
    cv.fill([box(-20, SURFACE_Y - 3, w + 20, SURFACE_Y + 2, 67, 0.3)], col(70, 44, 50), 0.6)
    # 플랫폼 바닥: 큰 돌판(아래로 갈수록 판이 커 보인다), 이끼 낀 줄눈, 노을이 비스듬히 깔린 빛
    rows = [SURFACE_Y, 828, 872, 932, 1008, H + 10]

    def flags(xx, yy, a):
        n = br.noise2(xx, yy, 70, 18, 68, 4)
        c = mix(col(124, 96, 86), col(166, 130, 108), n[..., None])
        ri = np.searchsorted(np.array(rows[1:]), yy)
        off = (ri % 2) * 90 + ri * 37
        pitch = 150 + ri * 40
        xw = xx + off + 0.34 * pitch * np.sin(xx / (pitch * 1.3) + ri * 2.1)   # 판 폭이 들쭉날쭉하게(격자 단조로움 깨기)
        u = (xw % pitch) / pitch
        v = (yy - np.array(rows)[np.clip(ri, 0, len(rows) - 1)]) / np.diff(rows)[np.clip(ri, 0, len(rows) - 2)]
        flag_tone = (np.sin(np.floor(xw / pitch) * 7.1 + ri * 3.3) * 43758.5) % 1.0
        c = c * (0.86 + 0.22 * flag_tone)[..., None]
        joint = np.minimum(smooth(0.0, 0.025, u) * smooth(1.0, 0.975, u), smooth(0.0, 0.08, v))
        mossy = smooth(0.55, 0.75, br.noise2(xx, yy, 90, 30, 72, 3))
        c = mix(mix(col(70, 64, 48), col(96, 100, 58), mossy[..., None]), c, (0.35 + 0.65 * joint)[..., None])
        c = mix(c, col(110, 108, 64), (mossy * smooth(0.6, 0.85, br.noise2(xx, yy, 16, 10, 73, 3)) * 0.5)[..., None])
        warm = sun_near(xx, "ground", 2000) * smooth(H, SURFACE_Y, yy)  # 3-4 쪽이 노을에 물든다
        streak = smooth(0.55, 0.8, br.noise2(xx * 0.25 + yy * 1.2, yy, 260, 26, 74, 2))  # 낮게 깔린 빛 줄
        c = mix(c, LIGHT, (warm * 0.3 + streak * (0.12 + 0.2 * warm) * smooth(H, SURFACE_Y, yy))[..., None])
        line = smooth(SURFACE_Y + 6, SURFACE_Y + 10, yy) * smooth(SURFACE_Y + 24, SURFACE_Y + 20, yy)   # 닳은 노란 선
        wear = smooth(0.35, 0.6, br.noise2(xx, yy, 18, 4, 77, 3))
        c = mix(c, col(206, 170, 96), (line * wear * 0.45)[..., None])
        pool = np.exp(-((to_world(xx, "ground") - X_SUN) / 700) ** 2) * smooth(SURFACE_Y, SURFACE_Y + 160, yy) * smooth(H, 900, yy)
        c = mix(c, LIGHT_HOT, (pool * 0.5)[..., None])   # 해 앞(3-4) 바닥에 고인 빛
        c = mix(c, c * 0.5, smooth(860, H, yy)[..., None])   # 앞쪽은 한 단 어둡게
        return c
    cv.fill([box(-20, SURFACE_Y, door_x + 30, H + 10, 69, 0.0)], flags)
    lrng = br.rng_for("station", "leaves")
    leaves_d, leaves_l = [], []
    for _ in range(int(door_x / 60)):   # 흩어진 낙엽(벤치·꽃상자 둘레에 몰린다). 바닥에 누워 납작하게 보인다
        lxp = lrng.uniform(0, door_x - 40)
        if lrng.random() < 0.6:
            lxp = lrng.choice((key_x, x33, 1120.0, 4420.0, 7060.0)) + lrng.gauss(0, 90)
        ly = lrng.uniform(SURFACE_Y + 14, H - 40)
        sz = lrng.uniform(14, 22) * (0.8 + 0.4 * (ly - SURFACE_Y) / (H - SURFACE_Y))
        lf = br.leaf(lxp, ly, sz, math.radians(lrng.choice((lrng.uniform(-30, 30), lrng.uniform(150, 210)))), 0.42)
        lf = [(px, ly + (py - ly) * 0.55) for px, py in lf]
        (leaves_l if lrng.random() < 0.45 else leaves_d).append(lf)
    cv.fill([[(px + 2, py + 3) for px, py in q] for q in leaves_d + leaves_l], col(60, 36, 50), 0.3, blur=1.5)
    cv.fill(leaves_d, col(124, 74, 60), 0.8)
    cv.fill(leaves_l, col(196, 126, 72), 0.8)

    def boards(xx, yy, a):
        n = br.noise2(xx, yy, 60, 5, 70, 3)
        rowh = 26 + (yy - SURFACE_Y) * 0.1
        line = smooth(0.0, 0.12, ((yy - SURFACE_Y) % rowh) / rowh)
        c = mix(col(98, 58, 44), col(132, 82, 56), n[..., None]) * (0.75 + 0.25 * line)[..., None]
        c = c * (0.86 + 0.14 * smooth(SURFACE_Y + 40, SURFACE_Y, yy))[..., None]
        return mix(c, c * 0.48, smooth(850, H, yy)[..., None])
    cv.fill([box(door_x + 30, SURFACE_Y, w + 20, H + 10, 71, 0.0)], boards)
    for wxp in np.arange(door_x + 300, w - 160, 470):  # 창으로 든 빛이 마루에 사다리꼴로 눕는다(대합실 빛줄기 끝과 맞춘다)
        if abs(wxp - (door_x + 760)) < 160:
            continue
        cv.fill([[(wxp + 250, SURFACE_Y + 6), (wxp + 470, SURFACE_Y + 6), (wxp + 610, SURFACE_Y + 190), (wxp + 330, SURFACE_Y + 190)]],
                LIGHT, 0.26, blur=16)
    # 문지방: 바깥 돌바닥과 안 마루 사이의 나무 턱
    def sill(xx, yy, a):
        n = br.noise2(xx, yy, 4, 30, 79, 3)
        c = mix(col(86, 54, 42), col(124, 82, 58), n[..., None])
        c = mix(c, LIGHT, (smooth(door_x + 26, door_x + 18, xx) * 0.35)[..., None])
        return mix(c, c * 0.5, smooth(850, H, yy)[..., None])
    cv.fill([box(door_x + 14, SURFACE_Y - 2, door_x + 48, H + 10, 78, 0.3)], sill)
    cv.fill([box(door_x + 48, SURFACE_Y, door_x + 58, H + 10, 80, 0.3)], col(40, 24, 26), 0.5, blur=3)
    weeds(cv, rng, 0, door_x - 40, int(door_x / 90), SURFACE_Y + 10, H - 30, 0.25, 1.3)
    puddles = [br.blob(px, rng.uniform(930, 1040), rng.uniform(120, 220), rng.uniform(8, 14), int(px), 0.2)
               for px in (1100.0, 3600.0, 4300.0, 6100.0)]

    def puddle(xx, yy, a):
        c = mix(col(150, 96, 140), col(250, 170, 120), smooth(-1, 1, (yy - 960) / 40)[..., None])
        return mix(c, LIGHT_HOT, sun_near(xx, "ground", 1200)[..., None] * 0.7)
    cv.fill(puddles, puddle, 0.5, blur=2)
    layers["ground"] = cv.layer(0.0, 7)

    # ---------------- 하윤 뒤 물건
    w = pa.layer_width(width, "props")
    cv = br.Canvas(w, "props")
    rng = br.rng_for("station", "props")
    name_sign(cv, x31)
    station_house(cv, x32, rng)
    bench(cv, key_x, seed=500)
    # 벤치 밑 틈의 열쇠(3-2): 그늘 속에서 작게 반짝인다
    cv.fill([br.blob(key_x - 10, SURFACE_Y - 8, 14, 5, 510, 0.1)], col(255, 220, 130), 0.5, blur=5)
    cv.fill([br.blob(key_x - 14, SURFACE_Y - 8, 5, 3.5, 511, 0.05, 16), br.tapered([(key_x - 10, SURFACE_Y - 8), (key_x + 4, SURFACE_Y - 7)], 2.4, 2.4)],
            col(255, 226, 140))
    bench(cv, x33, seed=520)
    for lxp in (2950, 4750, 5600, 6400, 7300):
        lamp_post(cv, lxp, int(lxp))
    luggage_cart(cv, 5900)
    milk_churns(cv, 6230)
    platform_clock(cv, 6900)
    # 플랫폼에 놓인 빈 꽃상자(웃자란 꽃)
    for fx in (1120.0, 4420.0, 7060.0):
        cv.fill([box(fx - 60, SURFACE_Y - 34, fx + 60, SURFACE_Y, int(fx), 0.6)], solid(col(110, 66, 50), "props", int(fx) + 1, rim=0.8))
        weeds(cv, br.rng_for("box", fx), fx - 50, fx + 50, 8, SURFACE_Y - 30, SURFACE_Y - 24, 0.4, 1.4)
    mailbox(cv, MAILBOX_X)
    suitcases(cv, SUITCASE_X)
    bicycle(cv, BIKE_X)
    cat_on_crate(cv, CAT_X, SURFACE_Y - 124)
    swing_sprites()
    waiting_room(cv, door_x, w, rng)
    geranium_pots(cv, POTS_X)   # 대합실 벽 앞에(벽보다 나중에 그린다)
    layers["props"] = cv.layer(0.0, 8)

    # ---------------- 앞: 화면 아래 웃자란 풀(초점이 나가 흐리다, 듬성듬성)
    w = pa.layer_width(width, "front")
    cv = br.Canvas(w, "front")
    rng = br.rng_for("station", "front")
    tufts, tufts_l = [], []
    x = rng.uniform(100, 500)
    while x < w:   # 덤불마다 크기·기울기·성김을 달리한다(같은 덤불이 되풀이돼 보이지 않게)
        kind = rng.random()
        n = rng.randint(4, 9) if kind < 0.35 else rng.randint(10, 22)
        spread = rng.uniform(14, 46)
        tall = rng.uniform(0.6, 1.25)
        drift = rng.uniform(-0.9, 0.4)
        for _ in range(n):
            gx = x + rng.gauss(0, spread)
            h = rng.uniform(70, 200) * tall
            lean = (gx - x) * 0.7 + drift * h * 0.4 + rng.uniform(-14, 10)
            bend = rng.uniform(-0.2, 0.35)
            b = br.tapered([(gx, H + 30), (gx + lean * (0.25 + bend), H + 30 - h * 0.55), (gx + lean, H + 30 - h)],
                           rng.uniform(6, 10), 1)
            (tufts_l if rng.random() < 0.2 else tufts).append(b)
        if kind > 0.75:   # 가끔 씨앗 달린 줄기 하나
            gx, h = x + rng.uniform(-20, 20), rng.uniform(170, 250)
            tufts.append(br.tapered([(gx, H + 30), (gx - 10, H + 30 - h * 0.6), (gx - 26, H + 30 - h)], 4, 1.5))
            tufts.append(br.blob(gx - 28, H + 30 - h - 10, 6, 14, rng.randint(0, 9999), 0.3, 20))
        x += rng.uniform(700, 2200)
    cv.fill(tufts, col(40, 22, 30))
    cv.fill(tufts_l, col(62, 36, 40))
    layers["front"] = cv.layer(4.0, 9)
    return layers
