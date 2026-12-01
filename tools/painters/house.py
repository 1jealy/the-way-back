"""1. 산 아래 할아버지 집 (#155에서 새로 그림 — docs/design.md "배경 화풍 기준", 붓 _brush.py).

느낄 것: 장례가 끝난 빈집. 늦가을 오후 햇빛은 따뜻한데 아무도 없다. 따뜻함과 빈자리가 함께.
빛은 왼쪽(서쪽) 창에서 낮게 들어와 바닥에 길게 눕는다. 명암 세 단: 창·햇빛 자국·열린 현관 밖이 가장 밝고,
벽은 중간(꿀빛 회벽), 천장·구석·맨 앞 문틀은 어둡다.
장면마다 시선 한 곳:
- 1-1 방: 큰 창으로 쏟아지는 햇빛과 바닥의 창 모양 빛, 그 빛 속의 빈 안락의자.
- 1-2 빈집: 비워 둔 영정 자리 아래 촛불, 식탁 위 흰 백합 한 송이(햇빛이 닿는다). 현관 쪽 검은 구두 줄.
- 1-3 거실: 낮은 탁자 위 앨범을 비추는 스탠드 불빛.
- 1-4·1-5 서재: 책상(잠긴 서랍)과 그 위 벽의 가족사진 — 다락 계단 위에서 내려오는 빛.
- 현관: 열린 문 너머 환한 마당(다음 장면으로 끄는 빛).
- 1-6 마당: 오후 햇빛을 받은 사과나무.

창은 벽에 뚫린 구멍이라 뒤 층(하늘·산·단풍 숲)이 시차로 비친다 — 걸으면 창밖 풍경이 천천히 흐른다.
게임 부품 자리(바꾸면 장소 씬도 같이): 영정 1245·1435 y≈380 자리는 벽을 비운다(FuneralPortraits가 그린다),
앨범 탁자 1-3(2220), 책상 서랍 3220, 가족사진 액자 3430(y 360~480), 사과나무 밑동 5070(사과가 x 5130 y 410에서
떨어진다), 막는 벽 Gate_1-6 5300(대문을 그 자리에 그린다).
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
LIGHT = col(255, 224, 170)       # 늦가을 오후 햇빛
LIGHT_HOT = col(255, 240, 210)
HAZE = col(236, 214, 190)        # 바깥 먼 공기(옅은 금빛)
SHADE = col(96, 84, 112)         # 그늘에 섞는 보랏빛
YARD_X = 4750.0                  # 여기까지 집 안, 그다음 마당
CEIL = 150.0                     # 천장 아래 끝
RAIL = 560.0                     # 판벽 위 끝
FLOOR = 792.0                    # 벽이 바닥과 만나는 곳
WINDOWS = [(110.0, 300.0, 630.0, 620.0), (2380.0, 300.0, 2620.0, 560.0), (4040.0, 300.0, 4320.0, 600.0)]
SUN_DX = 0.55                    # 햇빛이 아래로 1 내려갈 때 오른쪽으로 가는 양(왼쪽 위에서 비친다)

FOG = {"horizon": 0.55, "far": 0.4, "hills": 0.24, "mid": 0.12, "near": 0.04}


def fogged(c, layer: str, yy=None):
    f = FOG[layer]
    if yy is not None:
        f = np.clip(f + smooth(520, 760, yy) * 0.2 * (1 - f), 0, 1)[..., None]
    return mix(c, HAZE, f)


def rrect(x0, y0, x1, y1, r=6.0):
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(5):
            a = math.radians(a0 + k * 22.5)
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts


def wood_fill(base, x0, x1, y0, y1, seed: int, grain: float = 0.18, ao: float = 0.35, hi: float = 0.25, vertical=False):
    """나무 물건 칠하기: 빛 쪽(왼쪽)이 밝고, 아래로 갈수록 어둡고(바닥에 가까운 그늘), 윗가장자리에 빛, 결."""
    def f(xx, yy, a):
        u = (xx - x0) / max(x1 - x0, 1)
        v = (yy - y0) / max(y1 - y0, 1)
        g = br.noise2(xx, yy, 8, 160, seed, 3) if vertical else br.noise2(xx, yy, 160, 6, seed, 3)
        c = base * (1 + grain * (g - 0.5) * 2)[..., None]
        c = c * (1.12 - 0.22 * u)[..., None]
        c = c * (1 - ao * smooth(0.55, 1.0, v))[..., None]
        c = mix(c, mix(base, LIGHT, 0.55), (hi * smooth(min(0.06, 8 / max(y1 - y0, 1)), 0.0, v))[..., None])
        return np.clip(c, 0, 1)
    return f


def flat_fill(base, x0, x1, y0, y1, ao=0.3, light=0.12, seed=0, tex=0.06):
    def f(xx, yy, a):
        u = (xx - x0) / max(x1 - x0, 1)
        v = (yy - y0) / max(y1 - y0, 1)
        n = br.noise2(xx, yy, 30, 30, seed, 3)
        c = base * (1 + tex * (n - 0.5) * 2)[..., None]
        c = c * (1 + light * (0.5 - u))[..., None]
        return c * (1 - ao * smooth(0.6, 1.0, v))[..., None]
    return f


def wall_shadow(cv: br.Canvas, polys, dx=26.0, dy=8.0, alpha=0.3, blur=16.0):
    """물건이 벽에 드리운 그림자(빛이 왼쪽 위에서 오니 오른쪽 아래로)."""
    cv.fill([[(x + dx, y + dy) for x, y in p] for p in polys], col(70, 46, 40), alpha, blur=blur)


def floor_shadow(cv: br.Canvas, x0, x1, alpha=0.4, depth=14.0):
    cv.fill([br.blob((x0 + x1) / 2 + 20, FLOOR + 4, (x1 - x0) / 2 + 30, depth, int(x0), 0.1)], col(50, 32, 26), alpha, blur=10)


# ---------------------------------------------------------------- 바깥 층


def autumn_crowns(cv: br.Canvas, rng, layer, xs_ys, rmin, rmax, colors, lit=0.5):
    """단풍 든 나무 무리: 둥근 덩어리 여럿을 겹친 머리, 왼쪽(해 쪽) 윗가장자리가 밝다."""
    for x, y in xs_ys:
        r = rng.uniform(rmin, rmax)
        base = colors[rng.randrange(len(colors))]
        polys = [br.blob(x + rng.uniform(-r * 0.5, r * 0.5), y - r * rng.uniform(0.5, 1.0), r * rng.uniform(0.5, 0.8),
                         r * rng.uniform(0.45, 0.7), rng.randint(0, 9999), 0.3, 48) for _ in range(rng.randint(3, 5))]
        bs = rng.randint(0, 9999)
        cy = y - r

        def f(xx, yy, a, base=base, cy=cy, r=r, x=x, bs=bs):
            n = br.noise2(xx, yy, 10 + r * 0.2, 10 + r * 0.2, bs, 3)
            c = base * (0.82 + 0.36 * n)[..., None]
            lit_side = smooth(0.4, -0.9, (xx - x) / r + (yy - cy) / r)
            c = mix(c, mix(base, LIGHT_HOT, 0.6), (lit_side * lit * smooth(0.45, 0.7, n))[..., None])
            c = mix(c, c * 0.6, smooth(cy, cy + r * 1.2, yy)[..., None] * 0.5)
            return fogged(c, layer)
        cv.fill(polys, f)


def paint(width: float, markers: dict[str, float]) -> dict[str, pa.Layer]:
    mk = markers.get
    layers: dict[str, pa.Layer] = {}
    lx = pa.layer_x

    # ---------------- 하늘: 늦가을 오후. 해는 왼쪽 낮게.
    w = pa.layer_width(width, "sky")
    cv = br.Canvas(w, "sky")
    cv.gradient_rect(-10, -10, w + 10, H + 10, [
        (0.0, col(98, 140, 196)), (0.32, col(156, 188, 216)), (0.55, col(230, 218, 196)), (0.7, col(250, 210, 158)), (1.0, col(240, 192, 146)),
    ])
    cv.fill([br.blob(w * 0.12, 560, 700, 420, 3, 0.05)], LIGHT_HOT, 0.45, blur=160)
    rng = br.rng_for("house", "sky")
    for _ in range(6):  # 옅은 구름: 아래가 해빛에 물든다
        cx, cy = rng.uniform(0, w), rng.uniform(140, 380)
        cw = rng.uniform(160, 320)
        parts = [br.blob(cx + rng.uniform(-cw * 0.6, cw * 0.6), cy + rng.uniform(-20, 20), cw * rng.uniform(0.3, 0.5),
                         cw * rng.uniform(0.14, 0.22), rng.randint(0, 9999), 0.25) for _ in range(5)]

        def cf(xx, yy, a, cy=cy):
            return mix(col(252, 248, 242), col(246, 200, 170), smooth(cy - 30, cy + 40, yy)[..., None])
        cv.fill(parts, cf, 0.85, blur=3)
    layers["sky"] = cv.layer(0, 11)

    # ---------------- 지평선: 집 뒤의 큰 산. 왼쪽(해 쪽) 능선이 빛난다.
    w = pa.layer_width(width, "horizon")
    cv = br.Canvas(w, "horizon")
    xs = np.arange(-20, w + 30, 8)
    ys = 400 + 200 * np.sin(xs / w * math.pi * 1.3 + 0.6) * 0.6 + 70 * br.fbm1(xs, 7, 500, 4)
    ridge = list(zip(xs.tolist(), ys.tolist())) + [(w + 30, H), (-20, H)]

    def mtn(xx, yy, a):
        ry = np.interp(xx, xs, ys)
        d = yy - ry
        c = mix(col(150, 136, 168), col(196, 168, 168), smooth(0, 300, d)[..., None])
        n = br.noise2(xx, yy, 60, 30, 8, 3)
        c = c * (0.92 + 0.16 * n)[..., None]
        rim = smooth(14, 0, d)
        c = mix(c, LIGHT_HOT, (rim * 0.5)[..., None])
        trees = smooth(0.55, 0.7, br.noise2(xx, yy, 14, 9, 9, 2)) * smooth(60, 160, d)  # 산허리 단풍 숲
        c = mix(c, col(206, 140, 116), (trees * 0.35)[..., None])
        return fogged(c, "horizon", yy)
    cv.fill([ridge], mtn)
    cv.fill([br.edge_band(-20, w + 20, 600, 20, 3, 300, 10, down=False, far=700)], HAZE, 0.5, blur=30)
    layers["horizon"] = cv.layer(1.6, 12)

    # ---------------- 먼 언덕: 단풍 든 숲, 작은 마을 지붕과 첨탑
    w = pa.layer_width(width, "far")
    cv = br.Canvas(w, "far")
    rng = br.rng_for("house", "far")
    hill = br.edge_band(-20, w + 20, 560, 40, 13, 400, 8, down=False)
    cv.fill([hill], lambda xx, yy, a: fogged(mix(col(186, 140, 104), col(160, 120, 96), smooth(560, 700, yy)[..., None]), "far"))
    hx = np.array([p[0] for p in hill[:-2]])
    hy = np.array([p[1] for p in hill[:-2]])
    pts = []
    x = 0.0
    while x < w:
        pts.append((x, float(np.interp(x, hx, hy)) + rng.uniform(4, 30)))
        x += rng.uniform(26, 60)
    autumn_crowns(cv, rng, "far", pts, 22, 40, [col(214, 140, 92), col(198, 108, 80), col(222, 176, 96), col(170, 128, 96)], 0.4)
    vx = w * 0.45  # 마을: 지붕 몇 채와 첨탑
    roofs = []
    for k in range(5):
        rx = vx + k * 46
        ry = float(np.interp(rx, hx, hy)) - 6
        roofs.append([(rx - 20, ry), (rx, ry - 26), (rx + 20, ry), (rx + 20, ry + 20), (rx - 20, ry + 20)])
    roofs.append([(vx + 112, ry - 8), (vx + 118, ry - 80), (vx + 124, ry - 8)])
    cv.fill(roofs, fogged(col(170, 120, 112), "far"))
    cv.fill([br.edge_band(-20, w + 20, 640, 14, 5, 300, 10, down=False, far=720)], HAZE, 0.45, blur=24)
    layers["far"] = cv.layer(1.0, 13)

    # ---------------- 구릉: 가까운 단풍 나무들(창밖으로 가장 잘 보인다)
    w = pa.layer_width(width, "hills")
    cv = br.Canvas(w, "hills")
    rng = br.rng_for("house", "hills")
    hill = br.edge_band(-20, w + 20, 620, 26, 17, 300, 8, down=False)
    cv.fill([hill], fogged(col(170, 128, 80), "hills"))
    hx = np.array([p[0] for p in hill[:-2]])
    hy = np.array([p[1] for p in hill[:-2]])
    trunks, pts = [], []
    x = 30.0
    while x < w:
        gy = float(np.interp(x, hx, hy)) + 10
        trunks.append(br.tapered([(x, gy), (x + 2, gy - 60)], 9, 5))
        pts.append((x, gy - 40))
        x += rng.uniform(70, 160)
    cv.fill(trunks, fogged(col(96, 66, 48), "hills"))
    autumn_crowns(cv, rng, "hills", pts, 44, 76, [col(226, 130, 60), col(206, 92, 54), col(236, 186, 84), col(176, 122, 64), col(200, 154, 72)], 0.6)
    layers["hills"] = cv.layer(0.5, 14)

    # ---------------- 가운데: 담 너머 이웃집 지붕과 큰 나무
    w = pa.layer_width(width, "mid")
    cv = br.Canvas(w, "mid")
    rng = br.rng_for("house", "mid")
    hill = br.edge_band(-20, w + 20, 670, 12, 19, 300, 8, down=False)
    cv.fill([hill], fogged(col(150, 116, 72), "mid"))
    for k in range(int(w / 1100)):
        fx = rng.uniform(300, w - 400)
        gy = 676
        wall = rrect(fx - 90, gy - 110, fx + 90, gy, 3)
        roof = [(fx - 112, gy - 104), (fx, gy - 190), (fx + 112, gy - 104)]
        cv.fill([wall], flat_fill(col(232, 214, 188), fx - 90, fx + 90, gy - 110, gy, 0.2, 0.2, k))
        cv.fill([roof], wood_fill(col(176, 80, 58), fx - 112, fx + 112, gy - 190, gy - 104, k + 3, 0.1, 0.2, 0.4))
        cv.fill([rrect(fx - 50, gy - 80, fx - 20, gy - 46, 2), rrect(fx + 20, gy - 80, fx + 50, gy - 46, 2)], col(250, 220, 150))
    x = 80.0
    pts, trunks = [], []
    while x < w:
        trunks.append(br.tapered([(x, 676), (x + 4, 560)], 16, 8))
        pts.append((x, 600))
        x += rng.uniform(300, 600)
    cv.fill(trunks, fogged(col(86, 58, 42), "mid"))
    autumn_crowns(cv, rng, "mid", pts, 70, 110, [col(210, 98, 50), col(230, 164, 66), col(160, 100, 54), col(190, 72, 48)], 0.7)
    layers["mid"] = cv.layer(0.2, 15)

    # ---------------- 가까운 곳: 마당 돌담 너머 산울타리(마당에서 담 위로 보인다)
    w = pa.layer_width(width, "near")
    cv = br.Canvas(w, "near")
    rng = br.rng_for("house", "near")
    band = br.edge_band(-20, w + 20, 590, 22, 23, 160, 6, down=False, bumps=26, bump_w=70)

    def hedge(xx, yy, a):
        n = br.noise2(xx, yy, 14, 12, 24, 3)
        c = mix(col(96, 96, 50), col(150, 136, 66), n[..., None])
        c = mix(c, col(236, 200, 120), (smooth(640, 590, yy) * smooth(0.6, 0.8, n) * 0.7)[..., None])
        return fogged(c, "near")
    cv.fill([band], hedge)
    dots = []
    for _ in range(int(w / 10)):
        x, y = rng.uniform(0, w), rng.uniform(600, 690)
        r = rng.uniform(2.5, 4.5)
        dots.append((br.blob(x, y, r, r, rng.randint(0, 9999), 0.1, 10), rng.random()))
    cv.fill([d for d, k in dots if k < 0.5], col(222, 112, 72))
    cv.fill([d for d, k in dots if k >= 0.5], col(246, 226, 170))
    layers["near"] = cv.layer(0, 16)

    # ---------------- 땅: 집 안 나무 바닥(러그 셋, 바닥에 누운 창 빛), 마당 흙과 낙엽
    w = pa.layer_width(width, "ground")
    cv = br.Canvas(w, "ground")
    rng = br.rng_for("house", "ground")
    # 널: 아래(앞)로 올수록 널이 넓어진다(원근)
    plank_y = [FLOOR]
    while plank_y[-1] < H:
        plank_y.append(plank_y[-1] + 14 + (plank_y[-1] - FLOOR) * 0.16)

    def floor(xx, yy, a):
        idx = np.searchsorted(plank_y, yy, side="right") - 1
        row_seed = (idx * 7919) % 97
        g = br.noise2(xx + row_seed * 311, yy, 220, 3 + idx * 0.6, 31, 3)
        base = mix(col(150, 98, 62), col(176, 120, 76), ((row_seed % 5) / 4.0)[..., None] * 0.6)
        c = base * (0.86 + 0.28 * g)[..., None]
        py = np.asarray(plank_y)
        top = py[np.clip(idx, 0, len(py) - 1)]
        c = c * (1 - 0.35 * smooth(2.2, 0, yy - top))[..., None]  # 널 사이 틈
        seam = (np.mod(xx + row_seed * 53, 260 + (idx % 3) * 70) < 2.2)
        c = c * np.where(seam, 0.7, 1.0)[..., None]
        c = c * (1 - 0.28 * smooth(FLOOR + 70, FLOOR, yy))[..., None]   # 벽 밑 그늘
        c = c * (1 - 0.3 * smooth(900, H, yy))[..., None]              # 앞으로 올수록 어둡게
        return c
    cv.fill([[(-20, FLOOR - 2), (YARD_X + 4, FLOOR - 2), (YARD_X + 4, H + 10), (-20, H + 10)]], floor)
    # 러그(1-1 붉은, 1-3 푸른, 서재 갈색)
    for rx0, rx1, base, accent in ((140, 760, col(150, 56, 48), col(226, 176, 110)),
                                   (1950, 2520, col(60, 84, 120), col(214, 196, 150)),
                                   (3020, 3620, col(118, 82, 56), col(214, 170, 110))):
        poly = [(rx0 + 30, 806), (rx1 - 30, 806), (rx1 + 40, 900), (rx0 - 40, 900)]

        def rug(xx, yy, a, rx0=rx0, rx1=rx1, base=base, accent=accent):
            v = (yy - 806) / 94
            edge = np.minimum(np.minimum(xx - (rx0 + 30 - 70 * v), (rx1 - 30 + 70 * v) - xx), np.minimum(yy - 806, 900 - yy))
            border = (edge > 6) & (edge < 13)
            n = br.noise2(xx, yy, 18, 6, int(rx0), 2)
            c = base * (0.86 + 0.25 * n)[..., None]
            dmd = np.abs(np.mod((xx + v * 70) / 46, 1) - 0.5) * 2 + np.abs(np.mod((yy - 806) / 31, 1) - 0.5) * 2
            pat = ((dmd > 0.78) & (dmd < 0.98) | (dmd < 0.18)) & (edge > 22)  # 마름모 무늬
            c = np.where((border | pat)[..., None], mix(c, accent, 0.55), c)
            return c * (1 - 0.25 * v)[..., None]
        cv.fill([poly], rug)
        fringe = [br.tapered([(x, 900), (x - 3, 910)], 2.5, 1) for x in np.arange(rx0 - 36, rx1 + 36, 9)]
        cv.fill(fringe, accent * 0.85)
    # 바닥에 누운 창 빛: 창 모양 그대로(살 넷) 오른쪽 아래로 길게
    for wx0, wy0, wx1, wy1 in WINDOWS:
        far_end = FLOOR + 40 + (wy1 - wy0) * 0.25
        span = (far_end - FLOOR) * 1.8 + (wy1 - wy0) * SUN_DX
        panes = []
        mx = (wx0 + wx1) / 2
        for (a0, a1) in ((wx0, mx - 5), (mx + 5, wx1)):
            for (b0, b1) in ((FLOOR + 10, FLOOR + 10 + (far_end - FLOOR) * 0.42), (FLOOR + 14 + (far_end - FLOOR) * 0.42, far_end + 30)):
                k0, k1 = (b0 - FLOOR) / (far_end - FLOOR), (b1 - FLOOR) / (far_end - FLOOR)
                panes.append([(a0 + span * k0 * 0.6 + 120, b0), (a1 + span * k0 * 0.6 + 120, b0),
                              (a1 + span * k1 * 0.6 + 120, b1), (a0 + span * k1 * 0.6 + 120, b1)])
        cv.fill(panes, LIGHT_HOT, 0.42, blur=5)
        cv.fill(panes, LIGHT, 0.2, blur=24)
    # 마당: 흙, 디딤돌, 풀, 낙엽, 사과나무 그늘
    def yard(xx, yy, a):
        n = br.noise2(xx, yy, 70, 18, 41, 4)
        c = mix(col(176, 146, 100), col(204, 172, 118), n[..., None])
        grass = smooth(0.5, 0.65, br.noise2(xx, yy, 40, 12, 42, 3)) * smooth(840, 900, yy)
        c = mix(c, col(150, 150, 76), (grass * 0.7)[..., None])
        return c * (1 - 0.3 * smooth(900, H, yy))[..., None]
    cv.fill([[(YARD_X, FLOOR - 4), (w + 20, FLOOR - 4), (w + 20, H + 10), (YARD_X, H + 10)]], yard)
    stones = [br.blob(x, 840 + rng.uniform(-6, 6), rng.uniform(34, 50), rng.uniform(10, 14), rng.randint(0, 9999), 0.15)
              for x in np.arange(YARD_X + 120, 5300, 120)]
    cv.fill(stones, lambda xx, yy, a: mix(col(150, 146, 140), col(206, 200, 190), smooth(850, 830, yy)[..., None]))
    cv.fill([br.blob(5160, 832, 360, 26, 51, 0.3)], col(90, 70, 60), 0.3, blur=18)  # 사과나무 그늘
    leaves = []
    for _ in range(int((w - YARD_X) / 3)):
        px, py = rng.uniform(YARD_X, w), rng.uniform(800, H)
        s = 6 + (py - 800) / 280 * 10
        lf = br.leaf(px, py, s, math.radians(rng.uniform(0, 360)), 0.5)
        leaves.append(([(x, py + (y - py) * 0.4) for x, y in lf], rng.random()))
    for k, c in enumerate((col(214, 108, 52), col(232, 176, 70), col(176, 74, 48))):
        cv.fill([lf for lf, r in leaves if int(r * 3) == k], c, 0.9)
    cv.fill([rrect(YARD_X - 70, 786, YARD_X + 110, 812, 4)], flat_fill(col(176, 166, 150), YARD_X - 70, YARD_X + 110, 786, 812, 0.3))  # 문간 돌계단
    layers["ground"] = cv.layer(0, 17)

    # ---------------- 하윤 뒤 물건: 벽·창·가구, 바깥벽·사과나무·돌담·대문
    w = pa.layer_width(width, "props")
    cv = br.Canvas(w, "props")
    rng = br.rng_for("house", "props")
    paint_interior(cv, rng, mk)
    paint_yard(cv, rng, mk, width, w)
    layers["props"] = cv.layer(0, 18)

    # ---------------- 앞: 가는 문틀(초점 나감), 마당의 사과나무 가지
    w = pa.layer_width(width, "front")
    cv = br.Canvas(w, "front")
    rng = br.rng_for("house", "front")
    for wx in (1720.0, 3920.0):  # 방과 방 사이 문틀(화면 가장자리를 잠깐 스친다)
        fx = lx(wx, "front")
        cv.fill([rrect(fx - 14, -20, fx + 14, H + 20, 4)], wood_fill(col(62, 40, 30), fx - 14, fx + 14, -20, H, 7, 0.1, 0.1, 0.1, True), 0.9)
    fx = lx(mk("1-6", 5190) + 160, "front")
    polys = []
    path = [(fx - 260 + k * 60, -10 + 22 * k + 4 * k * k) for k in range(10)]
    polys.append(br.tapered(path, 22, 6))
    for k in range(2, 10):
        px, py = path[k]
        for _ in range(4):
            polys.append(br.leaf(px + rng.uniform(-30, 30), py + rng.uniform(-10, 40), rng.uniform(26, 40), math.radians(rng.uniform(40, 140))))
    cv.fill(polys, col(54, 40, 30))
    apples = [br.blob(path[k][0] + 10, path[k][1] + 40, 16, 16, k, 0.05) for k in (4, 7)]
    cv.fill(apples, col(120, 30, 26))
    layers["front"] = cv.layer(4.0, 19)
    return layers


# ---------------------------------------------------------------- 집 안


def paint_interior(cv: br.Canvas, rng, mk):
    holes = WINDOWS

    def in_window(xx, yy):
        m = np.zeros_like(xx, dtype=bool)
        for x0, y0, x1, y1 in holes:
            m |= (xx >= x0) & (xx <= x1) & (yy >= y0) & (yy <= y1)
        return m

    # 벽(회벽 + 판벽): 창 자리는 뚫는다(알파 0)
    def wall(xx, yy, a):
        n = br.noise2(xx, yy, 40, 40, 61, 4)
        plaster = mix(col(226, 196, 150), col(240, 214, 170), n[..., None])
        flower = (np.mod(xx, 64) < 2) & (np.mod(yy + (np.floor(xx / 64) % 2) * 32, 64) < 2)  # 잔무늬
        plaster = np.where(flower[..., None], plaster * 0.9, plaster)
        stripe = (np.mod(xx, 64) < 26)
        plaster = np.where(stripe[..., None], plaster * 0.97, plaster)
        g = br.noise2(xx, yy, 6, 140, 62, 3)
        panel_w = 170
        pu = np.mod(xx, panel_w)
        wood = col(128, 82, 52) * (0.85 + 0.25 * g)[..., None]
        inset = (pu > 14) & (pu < panel_w - 14) & (yy > RAIL + 26) & (yy < FLOOR - 50)
        wood = np.where(inset[..., None], wood * 1.06, wood)
        edge_l = (pu > 14) & (pu < 18) & (yy > RAIL + 26) & (yy < FLOOR - 50)
        edge_r = (pu > panel_w - 18) & (pu < panel_w - 14) & (yy > RAIL + 26) & (yy < FLOOR - 50)
        wood = np.where(edge_l[..., None], mix(wood, LIGHT, 0.25), wood)
        wood = np.where(edge_r[..., None], wood * 0.7, wood)
        c = np.where((yy < RAIL)[..., None], plaster, wood)
        near = np.zeros_like(xx)
        for x0, y0, x1, y1 in holes:  # 창 가까이는 밝고 멀어질수록 어스름(빛이 창에서 온다)
            near = np.maximum(near, np.exp(-((xx - (x0 + x1) / 2 - 200) / (600 + (x1 - x0))) ** 2))
        c = c * (0.72 + 0.36 * near)[..., None]
        c = c * (1 - 0.32 * smooth(CEIL + 160, CEIL, yy))[..., None]   # 천장 밑 그늘
        c = c * (1 - 0.3 * smooth(FLOOR - 120, FLOOR, yy))[..., None]  # 바닥 쪽 그늘
        return c, np.where(in_window(xx, yy), 0.0, 1.0)
    cv.fill([[(-20, CEIL - 2), (YARD_X, CEIL - 2), (YARD_X, FLOOR + 2), (-20, FLOOR + 2)]], wall)
    cv.fill([[(-20, RAIL - 4), (YARD_X, RAIL - 4), (YARD_X, RAIL + 8), (-20, RAIL + 8)]],
            wood_fill(col(96, 60, 40), 0, YARD_X, RAIL - 4, RAIL + 8, 5, 0.1, 0.3, 0.5))      # 판벽 위 몰딩
    cv.fill([[(-20, FLOOR - 30), (YARD_X, FLOOR - 30), (YARD_X, FLOOR + 2), (-20, FLOOR + 2)]],
            wood_fill(col(78, 50, 34), 0, YARD_X, FLOOR - 30, FLOOR, 6, 0.1, 0.3, 0.4))       # 걸레받이
    # 천장과 들보
    cv.fill([[(-20, -20), (YARD_X, -20), (YARD_X, CEIL), (-20, CEIL)]],
            lambda xx, yy, a: col(92, 62, 44) * (0.8 + 0.3 * br.noise2(xx, yy, 200, 5, 63, 3))[..., None] * (0.75 + 0.35 * smooth(0, CEIL, yy))[..., None])
    beams = [rrect(x, -20, x + 34, CEIL + 16, 3) for x in range(-10, int(YARD_X), 300)]
    for b in beams:
        bx0 = b[0][0] - 34
        cv.fill([b], wood_fill(col(76, 50, 36), bx0, bx0 + 34, -20, CEIL + 16, 7, 0.12, 0.2, 0.2, True))
    cv.fill([[(-20, CEIL - 4), (YARD_X, CEIL - 4), (YARD_X, CEIL + 18), (-20, CEIL + 18)]],
            wood_fill(col(84, 56, 40), 0, YARD_X, CEIL - 4, CEIL + 18, 8, 0.1, 0.2, 0.3))
    # 창: 틀, 살, 창턱, 커튼, 그리고 벽에 번지는 빛
    for i, (x0, y0, x1, y1) in enumerate(holes):
        cv.fill([[(x0 - 30, y0 - 40), (x1 + 160, y0 - 40), (x1 + 260, y1 + 120), (x0 - 30, y1 + 60)]], LIGHT, 0.18, blur=50)
        t = 14
        frame = [[(x0 - t, y0 - t), (x1 + t, y0 - t), (x1 + t, y0), (x0 - t, y0)],
                 [(x0 - t, y0), (x0, y0), (x0, y1), (x0 - t, y1)],
                 [(x1, y0), (x1 + t, y0), (x1 + t, y1), (x1, y1)]]
        mx = (x0 + x1) / 2
        my = y0 + (y1 - y0) * 0.42
        mull = [[(mx - 4, y0), (mx + 4, y0), (mx + 4, y1), (mx - 4, y1)], [(x0, my - 4), (x1, my - 4), (x1, my + 4), (x0, my + 4)]]
        cv.fill(frame + mull, wood_fill(col(236, 226, 206), x0 - t, x1 + t, y0 - t, y1, 9 + i, 0.05, 0.2, 0.2))
        cv.fill([[(x0 + 10, y1 - 10), (x0 + 60, y0 + 10), (x0 + 90, y0 + 10), (x0 + 40, y1 - 10)]], col(255, 255, 255), 0.14, blur=3)  # 유리 반사
        sill = rrect(x0 - 26, y1, x1 + 26, y1 + 20, 4)
        wall_shadow(cv, [sill], 18, 10, 0.25, 8)
        cv.fill([sill], wood_fill(col(236, 226, 206), x0 - 26, x1 + 26, y1, y1 + 20, 10 + i, 0.05, 0.3, 0.6))
        ccol = [col(170, 58, 48), col(80, 112, 84), col(170, 58, 48)][i]
        cv.fill([rrect(x0 - 60, y0 - 62, x1 + 60, y0 - 52, 3)], col(70, 46, 34))       # 커튼봉
        for side in (-1, 1):
            cx0 = x0 - 54 if side < 0 else x1 + 8
            cx1 = x0 - 8 if side < 0 else x1 + 54
            drape = [(cx0, y0 - 56), (cx1, y0 - 56), (cx1 + side * 6, y1 + 40), (cx0 + side * 10, y1 + 60)]
            wall_shadow(cv, [drape], 16, 6, 0.3, 10)

            def cloth(xx, yy, a, cx0=cx0, ccol=ccol):
                fold = 0.5 + 0.5 * np.sin((xx - cx0) / 6.5)
                c = ccol * (0.72 + 0.4 * fold)[..., None]
                return mix(c, mix(ccol, LIGHT_HOT, 0.4), (smooth(cx0 + 40, cx0, xx) * 0.3)[..., None])
            cv.fill([drape], cloth)
    # 창으로 드는 빛줄기(바닥까지 비스듬히) — 빛줄기 속 먼지
    for x0, y0, x1, y1 in holes:
        poly = [(x0, y0), (x1, y0), (x1 + (FLOOR + 40 - y1) * SUN_DX + 200, FLOOR + 40), (x0 + (FLOOR + 40 - y1) * SUN_DX + 120, FLOOR + 40)]

        def beam(xx, yy, a, y0=y0):
            return np.broadcast_to(LIGHT_HOT, xx.shape + (3,)), 0.5 + 0.5 * smooth(FLOOR + 40, y0, yy)
        cv.fill([poly], beam, 0.13, blur=26)
        dust = [br.blob(rng.uniform(x0, x1 + 300), rng.uniform(y0, FLOOR), r, r, rng.randint(0, 9999), 0.05, 12)
                for r in [rng.uniform(1.2, 2.4) for _ in range(int((x1 - x0) / 8))]]
        cv.fill(dust, LIGHT_HOT, 0.75)
    # 매달린 등
    for lxp in (900.0, 2260.0, 3000.0, 4500.0):
        cv.fill([br.tapered([(lxp, CEIL), (lxp, CEIL + 70)], 3, 3)], col(60, 40, 30))
        shade = [(lxp - 34, CEIL + 104), (lxp - 14, CEIL + 70), (lxp + 14, CEIL + 70), (lxp + 34, CEIL + 104)]
        cv.fill([shade], wood_fill(col(214, 160, 96), lxp - 34, lxp + 34, CEIL + 70, CEIL + 104, 11, 0.04, 0.3, 0.4))
        if lxp == 2260.0:  # 켜진 등
            cv.fill([br.blob(lxp, CEIL + 108, 26, 8, 4, 0.05)], LIGHT_HOT)
            cv.fill([br.blob(lxp, CEIL + 120, 90, 50, 5, 0.05)], col(255, 214, 140), 0.35, blur=24)

    dark = col(70, 46, 34)
    wood = col(140, 92, 58)
    # ---- 1-1 방: 빈 안락의자(햇빛 속), 라디오 장, 책장
    ax = 300.0
    armchair(cv, ax, col(150, 66, 54), 1, wide=False)
    rx = mk("1-1", 570) + 220
    cab = rrect(rx - 130, 640, rx + 130, FLOOR, 4)
    floor_shadow(cv, rx - 130, rx + 130)
    wall_shadow(cv, [cab], 30, 10, 0.25, 16)
    cv.fill([cab], wood_fill(wood, rx - 130, rx + 130, 640, FLOOR, 12))
    cv.fill([rrect(rx - 116, 670, rx - 6, 776, 3), rrect(rx + 6, 670, rx + 116, 776, 3)], wood_fill(wood * 0.9, rx - 116, rx + 116, 670, 776, 13, 0.1, 0.2, 0.2))
    radio = rrect(rx - 90, 548, rx + 90, 640, 24)
    wall_shadow(cv, [radio], 24, 8, 0.28, 12)
    cv.fill([radio], wood_fill(col(124, 74, 44), rx - 90, rx + 90, 548, 640, 14, 0.15, 0.25, 0.4))
    cv.fill([rrect(rx - 74, 566, rx - 8, 626, 10)], lambda xx, yy, a: col(222, 200, 160) * (0.9 + 0.12 * np.sin(yy / 3))[..., None])
    cv.fill([rrect(rx + 8, 574, rx + 72, 596, 4)], col(250, 226, 170))
    cv.fill([br.blob(rx + 30, 610, 8, 8, 1, 0.02, 16), br.blob(rx + 58, 610, 8, 8, 2, 0.02, 16)], col(70, 46, 34))
    cv.fill([br.tapered([(rx + 60, 552), (rx + 104, 480)], 3, 1.5)], dark)
    cv.fill([br.blob(rx + 20, 586, 60, 30, 3, 0.1)], col(255, 214, 140), 0.25, blur=14)   # 라디오 다이얼 불빛
    bookshelf(cv, rng, 860, 1000, 330)
    # ---- 1-2 빈집: 영정 자리(비움) 아래 선반·촛불, 검은 구두 줄, 식탁과 흰 백합
    x = mk("1-2", 1340)
    shelf = rrect(1120, 516, 1560, 532, 3)
    wall_shadow(cv, [shelf], 10, 12, 0.3, 8)
    cv.fill([shelf], wood_fill(col(96, 62, 40), 1120, 1560, 516, 532, 15, 0.1, 0.3, 0.5))
    for cx in (1190, 1490):
        cv.fill([br.blob(cx, 430, 90, 110, cx, 0.05)], col(255, 200, 120), 0.22, blur=40)   # 촛불 번짐
        cv.fill([rrect(cx - 7, 466, cx + 7, 516, 3)], flat_fill(col(244, 236, 216), cx - 7, cx + 7, 466, 516, 0.2, 0.3))
        cv.fill([br.blob(cx, 452, 5, 11, cx + 1, 0.05, 20)], col(255, 214, 120))
        cv.fill([br.blob(cx, 454, 2.5, 6, cx + 2, 0.05, 16)], LIGHT_HOT)
    for i in range(6):  # 현관 쪽 검은 구두 줄
        sx = x - 270 + i * 64
        for dx in (0, 26):
            sh = [(sx + dx, FLOOR + 4), (sx + dx + 2, FLOOR - 12), (sx + dx + 14, FLOOR - 16), (sx + dx + 26, FLOOR - 6), (sx + dx + 30, FLOOR + 4)]
            cv.fill([sh], lambda xx, yy, a: mix(col(24, 20, 22), col(110, 100, 100), smooth(FLOOR - 8, FLOOR - 16, yy)[..., None] * 0.6))
    tx = x + 420
    floor_shadow(cv, tx - 150, tx + 150, 0.4)
    top = rrect(tx - 150, 676, tx + 150, 694, 3)
    legs = [rrect(lx_ - 8, 694, lx_ + 8, FLOOR, 2) for lx_ in (tx - 126, tx + 118)]
    wall_shadow(cv, [top] + legs, 30, 10, 0.25, 14)
    cv.fill(legs, wood_fill(dark, tx - 140, tx + 140, 694, FLOOR, 16, 0.1, 0.3, 0.0, True))
    cv.fill([top], wood_fill(wood, tx - 150, tx + 150, 676, 694, 17, 0.12, 0.2, 0.6))
    cloth = [(tx - 128, 676), (tx + 128, 676), (tx + 112, 708), (tx + 60, 702), (tx, 710), (tx - 60, 702), (tx - 112, 708)]
    cv.fill([cloth], lambda xx, yy, a: mix(col(244, 238, 226), col(200, 190, 186), smooth(680, 708, yy)[..., None] * 0.5))
    for cx, d in ((tx - 110, -1), (tx + 110, 1)):  # 의자
        chair = [rrect(cx - 30, 716, cx + 30, 730, 3), rrect(cx - 30 * d - 4, 600, cx - 30 * d + 4, FLOOR, 2),
                 rrect(cx + 30 * d - 4, 730, cx + 30 * d + 4, FLOOR, 2)]
        cv.fill(chair, wood_fill(dark, cx - 34, cx + 34, 600, FLOOR, 18, 0.1, 0.2, 0.2))
    vase = [(tx - 14, 676), (tx + 14, 676), (tx + 10, 640), (tx + 6, 630), (tx - 6, 630), (tx - 10, 640)]
    cv.fill([vase], lambda xx, yy, a: mix(col(200, 214, 220), col(250, 252, 252), smooth(tx + 4, tx - 10, xx)[..., None]))
    cv.fill([br.tapered([(tx, 632), (tx + 3, 600), (tx + 6, 562)], 3, 2), br.leaf(tx + 3, 600, 24, -0.4, 0.3)], col(100, 130, 70))
    lily(cv, tx + 6, 558)
    cv.fill([br.blob(tx + 6, 560, 60, 60, 4, 0.05)], LIGHT_HOT, 0.2, blur=20)
    # ---- 1-3 거실: 소파, 낮은 탁자와 앨범, 스탠드 불빛
    x = mk("1-3", 2220)
    armchair(cv, x - 180, col(88, 110, 122), 2, wide=True)
    lamp_x = x + 40   # 탁자 위 매단 등이 켜져 있다(앨범을 비춘다)
    cv.fill([br.blob(lamp_x, 520, 260, 260, 5, 0.05)], col(255, 206, 130), 0.22, blur=70)
    cv.fill([[(lamp_x - 60, 736), (lamp_x - 30, 360), (lamp_x + 30, 360), (lamp_x + 120, 736)]], col(255, 220, 150), 0.08, blur=30)
    floor_shadow(cv, x - 120, x + 120, 0.35)
    x = x + 20
    tbl = [rrect(x - 120, 738, x + 120, 752, 3)] + [rrect(lx_ - 5, 752, lx_ + 5, FLOOR, 2) for lx_ in (x - 106, x + 104)]
    cv.fill(tbl, wood_fill(wood, x - 120, x + 120, 738, FLOOR, 19, 0.12, 0.2, 0.5))
    cv.fill([rrect(x - 50, 722, x + 50, 738, 3)], wood_fill(col(140, 58, 50), x - 50, x + 50, 722, 738, 20, 0.05, 0.2, 0.5))   # 앨범
    cv.fill([rrect(x - 46, 722, x + 46, 726, 2)], col(236, 226, 204))
    cv.fill([br.blob(x, 730, 90, 30, 6, 0.1)], col(255, 214, 140), 0.22, blur=16)
    # ---- 1-4·1-5 서재: 다락 계단(위에서 빛), 책상(잠긴 서랍), 가족사진, 괘종시계
    stairs(cv, 2730)
    x = mk("1-4", 3320)
    floor_shadow(cv, x - 200, x + 200, 0.4)
    desk = [rrect(x - 196, 636, x + 196, 656, 3), rrect(x - 186, 656, x - 20, FLOOR, 3), rrect(x + 158, 656, x + 184, FLOOR, 3)]
    wall_shadow(cv, desk, 34, 10, 0.28, 16)
    cv.fill(desk, wood_fill(wood, x - 196, x + 196, 636, FLOOR, 21))
    cv.fill([rrect(x - 172, 672, x - 34, 722, 3), rrect(x - 172, 730, x - 34, 780, 3)], wood_fill(wood * 0.92, x - 172, x - 34, 672, 780, 22, 0.1, 0.2, 0.3))
    cv.fill([br.blob(x - 100, 696, 7, 7, 1, 0.02, 16)], col(214, 180, 96))   # 서랍 자물쇠(1-5)
    cv.fill([br.blob(x - 100, 698, 2.5, 4, 2, 0.02, 12)], col(60, 40, 30))
    books = [rrect(x - 130, 604, x - 52, 620, 2), rrect(x - 124, 620, x - 58, 636, 2)]
    cv.fill(books, wood_fill(col(150, 64, 50), x - 130, x - 52, 604, 636, 23, 0.05, 0.2, 0.5))
    cv.fill([br.tapered([(x + 110, 636), (x + 96, 570), (x + 126, 540)], 6, 4)], dark)
    cv.fill([[(x + 106, 530), (x + 158, 524), (x + 150, 552), (x + 122, 556)]], col(110, 132, 88))
    cv.fill([br.blob(x + 136, 600, 70, 50, 7, 0.1)], col(255, 214, 140), 0.18, blur=20)
    fx0, fx1, fy0, fy1 = x + 20, x + 200, 360, 480   # 가족사진 액자(1-4, 3430)
    wall_shadow(cv, [rrect(fx0, fy0, fx1, fy1, 3)], 14, 10, 0.32, 10)
    cv.fill([rrect(fx0, fy0, fx1, fy1, 3)], wood_fill(col(110, 76, 44), fx0, fx1, fy0, fy1, 24, 0.1, 0.2, 0.5))
    cv.fill([rrect(fx0 + 12, fy0 + 12, fx1 - 12, fy1 - 12, 2)], lambda xx, yy, a: mix(col(214, 196, 166), col(236, 222, 196), smooth(fy1, fy0, yy)[..., None]))
    for hx, hy, r in ((fx0 + 50, fy0 + 58, 13), (fx0 + 90, fy0 + 50, 16), (fx0 + 132, fy0 + 64, 10)):  # 사진 속 세 사람(흐릿)
        cv.fill([br.blob(hx, hy, r, r * 1.1, int(hx), 0.05), [(hx - r * 1.4, fy1 - 12), (hx - r * 1.1, hy + r * 1.4), (hx + r * 1.1, hy + r * 1.4), (hx + r * 1.4, fy1 - 12)]],
                col(150, 128, 104), 0.85, blur=1)
    clock(cv, 3740)
    # ---- 현관: 우산꽂이·모자걸이·외투, 열린 현관문 너머 마당 빛
    cv.fill([rrect(4440, 700, 4500, FLOOR, 6)], flat_fill(col(110, 120, 96), 4440, 4500, 700, FLOOR, 0.3, 0.3))
    cv.fill([br.tapered([(4456, 700), (4446, 600)], 5, 3)], dark)
    cv.fill([rrect(4574, 420, 4586, FLOOR, 3), rrect(4550, FLOOR - 8, 4610, FLOOR, 3)], dark)
    coat = [(4560, 450), (4600, 450), (4626, 640), (4610, 700), (4550, 700), (4536, 640)]
    wall_shadow(cv, [coat], 20, 8, 0.3, 12)
    cv.fill([coat], lambda xx, yy, a: mix(col(30, 28, 32), col(70, 66, 72), smooth(4590, 4540, xx)[..., None] * 0.5))  # 검은 외투(장례)
    cv.fill([br.blob(4580, 446, 26, 12, 9, 0.1)], col(36, 34, 38))
    # 열린 현관문: 문틀 안은 비워 마당(뒤 층)이 보인다. 바닥으로 바깥 빛이 쏟아진다.
    dx0, dx1 = YARD_X - 210, YARD_X - 30
    jamb = [rrect(dx0 - 24, 236, dx0, FLOOR, 2), rrect(dx1, 236, dx1 + 30, FLOOR, 2), rrect(dx0 - 24, 216, dx1 + 30, 240, 2)]
    cv.fill(jamb, wood_fill(col(96, 62, 40), dx0 - 24, dx1 + 30, 216, FLOOR, 25, 0.1, 0.2, 0.4))
    leaf_door = [(dx0 - 150, 270), (dx0 - 26, 244), (dx0 - 26, FLOOR), (dx0 - 150, FLOOR - 14)]
    cv.fill([leaf_door], wood_fill(col(128, 84, 52), dx0 - 150, dx0 - 26, 244, FLOOR, 26, 0.15, 0.25, 0.2, True))
    cv.fill([[(dx0 - 138, 300), (dx0 - 40, 282), (dx0 - 40, 420), (dx0 - 138, 434)]], col(214, 220, 214), 0.75)  # 문짝 유리
    # 문틀 안쪽을 뚫는다: 벽을 지워 마당이 보이게
    hole = [(dx0, 240), (dx1, 240), (dx1, FLOOR + 4), (dx0, FLOOR + 4)]
    m = cv.mask([hole])
    if m is not None:
        x0, y0, a = m
        reg = cv.p[y0:y0 + a.shape[0], x0:x0 + a.shape[1]]
        reg *= (1 - a)[..., None]
    cv.fill([[(dx0, 250), (dx1, 250), (dx1 + 320, FLOOR + 40), (dx0 + 40, FLOOR + 40)]], LIGHT_HOT, 0.22, blur=30)


def armchair(cv: br.Canvas, x, base, seed, wide=False):
    """천 씌운 의자·소파(정면에서 조금 비낀 모습): 둥근 등받이, 양 팔걸이, 방석, 짧은 다리. 빛은 왼쪽에서."""
    hw = 150 if wide else 104
    back = rrect(x - hw + 26, 560, x + hw - 26, 712, 46)
    arms = [rrect(x - hw, 640, x - hw + 52, 770, 24), rrect(x + hw - 52, 640, x + hw, 770, 24)]
    seat = rrect(x - hw + 44, 690, x + hw - 44, 740, 16)
    skirt = rrect(x - hw + 6, 730, x + hw - 6, 772, 8)
    legs = [rrect(x - hw + 14, 770, x - hw + 26, FLOOR, 2), rrect(x + hw - 26, 770, x + hw - 14, FLOOR, 2)]
    floor_shadow(cv, x - hw, x + hw, 0.45)
    wall_shadow(cv, [back] + arms, 36, 10, 0.25, 20)
    cv.fill(legs, col(60, 40, 30))

    def cloth(xx, yy, a, y0=560.0, y1=772.0):
        n = br.noise2(xx, yy, 12, 12, 70 + seed, 2)
        c = base * (0.86 + 0.2 * n)[..., None]
        c = mix(c, mix(base, LIGHT_HOT, 0.45), (smooth(x, x - hw, xx) * 0.45)[..., None])
        return c * (1 - 0.3 * smooth(y0 + (y1 - y0) * 0.5, y1, yy))[..., None]
    cv.fill([back], cloth)
    if wide:  # 방석 사이 주름
        cv.fill([rrect(x - 2, 580, x + 2, 700, 2)], base * 0.7, 0.6, blur=1.5)
    cv.fill([skirt], cloth)
    cv.fill([seat], lambda xx, yy, a: cloth(xx, yy, a) * 1.08)
    cv.fill(arms, lambda xx, yy, a: cloth(xx, yy, a) * 1.04)
    cv.fill([[(p[0], p[1]) for p in rrect(x - hw + 4, 644, x - hw + 48, 652, 4)]], LIGHT_HOT, 0.25, blur=2)   # 팔걸이 윗빛
    if not wide:
        cv.fill([rrect(x - 50, 600, x + 36, 668, 18)], col(232, 214, 176), 0.9)   # 등받이의 뜨개 덮개


def bookshelf(cv: br.Canvas, rng, x0, x1, top):
    shelf = rrect(x0, top, x1, FLOOR, 3)
    floor_shadow(cv, x0, x1)
    wall_shadow(cv, [shelf], 30, 10, 0.28, 16)
    cv.fill([shelf], wood_fill(col(110, 72, 46), x0, x1, top, FLOOR, 31, 0.12, 0.2, 0.3, True))
    rows = np.linspace(top + 14, FLOOR - 20, 6)
    for r0, r1 in zip(rows[:-1], rows[1:]):
        cv.fill([[(x0 + 10, r0), (x1 - 10, r0), (x1 - 10, r1 - 8), (x0 + 10, r1 - 8)]], col(50, 32, 24))
        bx = x0 + 12
        while bx < x1 - 16:
            bw = rng.uniform(8, 16)
            bh = (r1 - 8 - r0) * rng.uniform(0.7, 0.96)
            c = [col(150, 60, 48), col(70, 90, 110), col(160, 130, 80), col(80, 110, 76), col(200, 176, 130)][rng.randrange(5)]
            cv.fill([rrect(bx, r1 - 8 - bh, bx + bw, r1 - 8, 1.5)], wood_fill(c, bx, bx + bw, r1 - 8 - bh, r1 - 8, rng.randint(0, 999), 0.05, 0.1, 0.4))
            bx += bw + rng.uniform(0.5, 2)
        cv.fill([rrect(x0 + 6, r1 - 8, x1 - 6, r1, 1)], wood_fill(col(124, 82, 52), x0, x1, r1 - 8, r1, 32, 0.1, 0.2, 0.6))


def stairs(cv: br.Canvas, x0, steps: int = 11):
    """다락으로 오르는 나무 계단(오른쪽 위로). 다락 입구에서 빛이 내려온다."""
    sw, sh = 30, 56
    top = (x0 + steps * sw, FLOOR - steps * sh)
    cv.fill([[(top[0] - 10, top[1] - 150), (top[0] + 200, top[1] - 150), (top[0] + 200, top[1]), (x0 + 60, FLOOR), (x0, FLOOR)]],
            col(80, 54, 38), 0.35, blur=10)  # 계단 밑 그늘
    for k in range(steps):
        sx = x0 + k * sw
        sy = FLOOR - (k + 1) * sh
        cv.fill([[(sx, sy), (sx + sw + 2, sy), (sx + sw + 2, FLOOR), (sx, FLOOR)]], wood_fill(col(124, 82, 52), sx, sx + sw, sy, FLOOR, 40 + k, 0.1, 0.35, 0.0, True))
        cv.fill([rrect(sx - 2, sy - 2, sx + sw + 4, sy + 7, 2)], wood_fill(col(170, 118, 76), sx, sx + sw, sy, sy + 7, 50 + k, 0.05, 0.2, 0.7))
    stringer = [(x0 - 4, FLOOR), (top[0] + 4, top[1] + 4), (top[0] + 4, top[1] + 40), (x0 + 60, FLOOR)]
    cv.fill([stringer], wood_fill(col(100, 66, 44), x0, top[0], top[1], FLOOR, 61, 0.1, 0.1, 0.3))
    rail = br.tapered([(x0, FLOOR - 130), (top[0], top[1] - 130)], 10, 10)
    posts = [br.tapered([(x0 + k * sw + 10, FLOOR - (k + 1) * sh), (x0 + k * sw + 10, FLOOR - (k + 1) * sh - 126)], 5, 5) for k in range(0, steps, 2)]
    cv.fill(posts + [rail], col(80, 52, 36))
    cv.fill([rrect(top[0] - 14, top[1] - 170, top[0] + 210, top[1] + 8, 3)], wood_fill(col(110, 76, 50), top[0] - 14, top[0] + 210, top[1] - 170, top[1], 60, 0.1, 0.2, 0.3))
    cv.fill([rrect(top[0] - 4, top[1] - 160, top[0] + 200, top[1], 2)],
            lambda xx, yy, a: mix(col(196, 150, 100), col(70, 48, 34), smooth(top[1] - 160, top[1], yy)[..., None]))   # 다락 입구(위에서 희미한 빛)
    cv.fill([[(top[0], top[1] - 150), (top[0] + 190, top[1] - 150), (top[0] + 80, FLOOR + 30), (top[0] - 160, FLOOR + 30)]], LIGHT_HOT, 0.14, blur=30)


def clock(cv: br.Canvas, x):
    body = rrect(x - 40, 420, x + 40, FLOOR, 4)
    floor_shadow(cv, x - 40, x + 40)
    wall_shadow(cv, [body], 26, 10, 0.3, 14)
    cv.fill([body], wood_fill(col(110, 70, 44), x - 40, x + 40, 420, FLOOR, 70, 0.12, 0.25, 0.4, True))
    cv.fill([[(x - 46, 420), (x, 384), (x + 46, 420)]], wood_fill(col(96, 62, 40), x - 46, x + 46, 384, 420, 71, 0.1, 0.1, 0.5))
    cv.fill([br.blob(x, 462, 28, 28, 72, 0.01, 40)], col(240, 230, 204))
    cv.fill([br.tapered([(x, 462), (x + 2, 444)], 3, 1.5), br.tapered([(x, 462), (x + 14, 466)], 3, 1.5)], col(40, 30, 26))
    cv.fill([rrect(x - 22, 510, x + 22, 720, 3)], col(60, 38, 28))
    cv.fill([br.tapered([(x, 510), (x + 4, 660)], 2, 2), br.blob(x + 4, 668, 13, 13, 73, 0.01, 30)], col(214, 176, 96))


def lily(cv: br.Canvas, x, y):
    """흰 백합 한 송이: 뒤로 젖힌 꽃잎 여섯, 가운데 수술."""
    petals = []
    for k in range(6):
        a = math.radians(-90 + k * 60 + 15)
        petals.append(br.leaf(x, y, 30 if k % 2 else 26, a, 0.32))
    cv.fill(petals, lambda xx, yy, a: mix(col(250, 248, 240), col(226, 220, 206), smooth(x - 20, x + 20, xx)[..., None] * 0.6))
    cv.fill([br.tapered([(x, y), (x + 6 * math.cos(k), y - 14 + 3 * math.sin(k))], 1.5, 1) for k in range(4)], col(200, 150, 60))


# ---------------------------------------------------------------- 마당


def paint_yard(cv: br.Canvas, rng, mk, width, w):
    # 집 끝: 두꺼운 바깥벽 단면(회벽 + 나무 기둥)과 지붕 처마
    cv.fill([rrect(YARD_X - 16, -20, YARD_X + 56, FLOOR + 6, 2)], flat_fill(col(222, 202, 166), YARD_X - 16, YARD_X + 56, -20, FLOOR, 0.25, 0.3))
    cv.fill([rrect(YARD_X - 16, -20, YARD_X + 4, FLOOR + 6, 2)], wood_fill(col(96, 64, 44), YARD_X - 16, YARD_X + 4, -20, FLOOR, 79, 0.1, 0.1, 0.2, True))
    cv.fill([rrect(YARD_X + 50, -20, YARD_X + 64, FLOOR + 6, 2)], col(150, 130, 104))
    eave = [(YARD_X - 20, 40), (YARD_X + 380, 150), (YARD_X + 380, 186), (YARD_X - 20, 96)]

    def slate(xx, yy, a):  # 슬레이트 지붕 끝: 비늘처럼 겹친 줄, 윗면이 해빛을 받는다
        u = xx - YARD_X
        row = np.mod(u * 0.28 - (yy - 40), 18)
        c = col(96, 86, 100) * (0.8 + 0.3 * br.noise2(xx, yy, 20, 6, 80, 2))[..., None]
        c = np.where((row < 2.5)[..., None], c * 0.7, c)
        top = 40 + u * 110 / 400
        return mix(c, col(206, 184, 170), (smooth(top + 8, top, yy) * 0.6)[..., None])
    cv.fill([eave], slate)
    cv.fill([[(YARD_X - 20, 96), (YARD_X + 380, 186), (YARD_X + 380, 196), (YARD_X - 20, 106)]], col(60, 40, 34))   # 처마 밑판
    cv.fill([[(YARD_X + 60, 120), (YARD_X + 360, 190), (YARD_X + 360, 260), (YARD_X + 60, 200)]], col(60, 40, 40), 0.2, blur=20)  # 처마 그늘
    # 화분과 장작더미
    for px, c in ((YARD_X + 90, col(206, 80, 60)), (YARD_X + 150, col(240, 200, 90))):
        cv.fill([[(px - 22, FLOOR), (px + 22, FLOOR), (px + 28, 750), (px - 28, 750)]], flat_fill(col(176, 96, 64), px - 28, px + 28, 750, FLOOR, 0.3, 0.3))
        fl = [br.blob(px + rng.uniform(-26, 26), 740 - rng.uniform(0, 36), 9, 9, rng.randint(0, 999), 0.2, 16) for _ in range(9)]
        lv = [br.leaf(px + rng.uniform(-24, 24), 748 - rng.uniform(0, 30), 16, math.radians(rng.uniform(180, 360))) for _ in range(8)]
        cv.fill(lv, col(96, 120, 60))
        cv.fill(fl, c)
    logs = []
    for k in range(4):
        for j in range(5 - k):
            logs.append((YARD_X + 230 + j * 30 + k * 15, 778 - k * 26))
    cv.fill([br.blob(cx, cy, 15, 14, int(cx + cy), 0.08, 24) for cx, cy in logs], col(140, 96, 60))
    cv.fill([br.blob(cx - 2, cy, 9, 8, int(cx + cy) + 1, 0.15, 20) for cx, cy in logs], col(214, 172, 116))
    # 낮은 돌담(담쟁이가 붉게 물들었다)
    wall_y = 600.0
    x0 = YARD_X + 300
    stones = []
    y = wall_y + 6
    row = 0
    while y < FLOOR:
        x = x0 - (row % 2) * 20
        while x < w + 20:
            sw_, sh_ = rng.uniform(30, 52), rng.uniform(22, 30)
            stones.append((br.blob(x + sw_ / 2, y + sh_ / 2, sw_ / 2 - 1.5, sh_ / 2 - 1.5, rng.randint(0, 9999), 0.12, 24), rng.random()))
            x += sw_
        y += 26
        row += 1
    cv.fill([[(x0 - 10, wall_y), (w + 20, wall_y), (w + 20, FLOOR), (x0 - 10, FLOOR)]], col(96, 88, 80))

    def stone(xx, yy, a):
        n = br.noise2(xx, yy, 10, 10, 81, 3)
        c = mix(col(150, 140, 126), col(206, 196, 178), n[..., None])
        return c * (1 - 0.3 * smooth(wall_y, FLOOR, yy))[..., None]
    cv.fill([s for s, _ in stones], stone)
    cv.fill([rrect(x0 - 16, wall_y - 16, w + 20, wall_y + 6, 6)], flat_fill(col(196, 186, 168), x0, w, wall_y - 16, wall_y + 6, 0.3, 0.1))
    ivy = []
    for _ in range(90):
        sx = rng.gauss(x0 + 500, 260)
        sy = wall_y + abs(rng.gauss(0, 60))
        ivy.append((br.leaf(sx, sy, rng.uniform(12, 18), math.radians(rng.uniform(0, 360)), 0.6), rng.random()))
    cv.fill([l for l, r in ivy if r < 0.5], col(186, 60, 44))
    cv.fill([l for l, r in ivy if r >= 0.5], col(220, 110, 52))
    # 사과나무(밑동 5070): 사과가 x 5130 y 410에서 떨어진다
    tx = mk("1-6", 5190) - 120
    tr = col(98, 70, 50)
    limbs = [br.tapered([(tx - 10, FLOOR + 4), (tx - 4, 640), (tx + 6, 470)], 64, 30)]
    for ang, ln, wd in ((-58, 230, 22), (-118, 250, 22), (-30, 200, 14), (-150, 190, 14), (-86, 210, 18)):
        a = math.radians(ang)
        mx_ = tx + math.cos(a) * ln * 0.5 + 10
        my_ = 470 + math.sin(a) * ln * 0.5 - 10
        limbs.append(br.tapered([(tx + 6, 480), (mx_, my_), (tx + math.cos(a) * ln, 470 + math.sin(a) * ln)], wd, 4))

    def bark(xx, yy, a):
        g = br.noise2(xx, yy, 6, 50, 82, 3)
        c = tr * (0.8 + 0.35 * g)[..., None]
        return mix(c, mix(tr, LIGHT, 0.5), (smooth(tx, tx - 30, xx) * 0.5)[..., None])
    cv.fill(limbs, bark)
    for k in range(16):  # 잎 덩어리: 뒤(어둡게) → 앞(해 쪽이 밝게)
        cx_ = tx + rng.uniform(-230, 230)
        cy_ = 330 + rng.uniform(-110, 90) * (1 - abs(cx_ - tx) / 400)
        r = rng.uniform(70, 120)
        bs = rng.randint(0, 9999)
        blob = br.blob(cx_, cy_, r, r * 0.72, bs, 0.32, 64)
        depth = k / 15

        def cl(xx, yy, a, cx_=cx_, cy_=cy_, r=r, bs=bs, depth=depth):
            n = br.noise2(xx, yy, 14, 12, bs, 3)
            base = mix(col(120, 118, 50), col(176, 160, 66), depth)
            c = base * (0.92 + 0.14 * n)[..., None]
            c = mix(c, col(206, 134, 56), (smooth(0.62, 0.8, br.noise2(xx, yy, 30, 26, bs + 1, 2)) * 0.5)[..., None])
            lit = smooth(0.3, -0.8, (xx - cx_) / r + (yy - cy_) / r)
            c = mix(c, col(246, 222, 130), (lit * smooth(0.45, 0.65, n) * (0.4 + 0.5 * depth))[..., None])
            return c * (1 - 0.35 * smooth(cy_, cy_ + r * 0.7, yy))[..., None]
        cv.fill([blob], cl)
        dk, lt = [], []   # 잎 결: 덩어리 위에 낱잎(해 쪽 위는 밝은 잎, 아래는 그늘 잎)
        for _ in range(int(r * 0.9)):
            ang = rng.uniform(0, math.tau)
            rr = math.sqrt(rng.random()) * 0.95
            px, py = cx_ + math.cos(ang) * r * rr, cy_ + math.sin(ang) * r * 0.72 * rr
            lf = br.leaf(px, py, rng.uniform(10, 17), rng.uniform(0, math.tau), 0.5)
            ((lt if (px - cx_) / r + (py - cy_) / r < -0.3 else dk) if rng.random() < 0.8 else dk).append(lf)
        cv.fill(dk, mix(col(110, 108, 46), col(150, 138, 58), depth), 0.45)
        cv.fill(lt, mix(col(196, 182, 90), col(232, 212, 124), depth), 0.6)
    apples = []
    for _ in range(18):
        ang, r = rng.uniform(math.pi * 1.0, math.tau * 1.0), rng.uniform(60, 240)
        apples.append((tx + math.cos(ang) * r, 400 + math.sin(ang) * r * 0.55))
    apples.append((tx + 60, 410))
    cv.fill([br.blob(ax_, ay_, 12, 12, int(ax_), 0.05, 24) for ax_, ay_ in apples],
            lambda xx, yy, a: mix(col(150, 30, 28), col(214, 60, 44), smooth(0.4, 0.7, br.noise2(xx, yy, 8, 8, 85, 2))[..., None]))
    cv.fill([br.blob(ax_ - 4, ay_ - 4, 4, 3, int(ax_) + 1, 0.05, 12) for ax_, ay_ in apples], col(255, 170, 140), 0.9)
    # 나무 대문(막는 벽 Gate_1-6 5300): 문짝은 닫혀 있다가 지도를 얻으면 열린 것처럼 보이게 하지는 않는다(게임이 막는다)
    gx = 5300.0
    posts = [rrect(gx - 6, 440, gx + 18, FLOOR, 3), rrect(gx + 230, 440, gx + 254, FLOOR, 3)]
    caps = [[(gx - 10, 440), (gx + 6, 418), (gx + 22, 440)], [(gx + 226, 440), (gx + 242, 418), (gx + 258, 440)]]
    beam = [rrect(gx - 26, 452, gx + 274, 468, 3)]
    cv.fill(posts + caps + beam, wood_fill(col(88, 58, 38), gx - 26, gx + 274, 418, FLOOR, 90, 0.12, 0.25, 0.4, True))
    door = [(gx + 22, 500), (gx + 100, 520), (gx + 100, FLOOR), (gx + 22, FLOOR)]
    cv.fill([door], wood_fill(col(150, 108, 68), gx + 22, gx + 100, 500, FLOOR, 91, 0.2, 0.3, 0.3, True))
    cv.fill([br.tapered([(gx + 40 + k * 22, 506 + k * 6), (gx + 40 + k * 22, FLOOR)], 3, 3) for k in range(3)], col(110, 76, 46))
