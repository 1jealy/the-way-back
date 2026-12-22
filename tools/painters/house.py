"""1. 산 아래 할아버지 집 (#155에서 예전 배치 없이 새로 그림 — docs/design.md "배경 화풍 기준", 붓 _brush.py).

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
YARD_X = 4720.0                  # 여기까지 집 안, 그다음 마당
CEIL = 150.0                     # 천장 아래 끝
RAIL = 560.0                     # 판벽 위 끝
FLOOR = 792.0                    # 벽이 바닥과 만나는 곳
# 방 넷(#155에서 예전 배치를 버리고 장면표만 보고 새로 짰다). 방마다 천장 높이·벽·바닥이 다르다.
#   거실  벽난로(위에 영정 둘)·안락의자·라디오·소파와 앨범 탁자, 세이지빛 다마스크 벽지, 나무 바닥
#   식당  작은 둥근 식탁의 흰 백합, 흰 회벽에 드러난 나무 뼈대, 테라코타 타일
#   서재  낮은 천장, 짙은 판벽과 황토 줄무늬 벽지, 책장, 책상(서랍), 가족사진, 괘종시계
#   현관  돌바닥, 검은 외투와 검은 구두 줄, 열린 현관문
ROOMS = [
    {"name": "living", "x0": -20.0, "x1": 2580.0, "ceil": 150.0, "rail": 610.0},
    {"name": "dining", "x0": 2580.0, "x1": 2980.0, "ceil": 176.0, "rail": None},
    {"name": "study", "x0": 2980.0, "x1": 3940.0, "ceil": 226.0, "rail": 580.0},
    {"name": "entry", "x0": 3940.0, "x1": YARD_X, "ceil": 176.0, "rail": None},
]
WINDOWS = [(110.0, 280.0, 560.0, 650.0), (1700.0, 300.0, 1940.0, 640.0), (2660.0, 320.0, 2880.0, 580.0), (3560.0, 330.0, 3720.0, 540.0)]
CHIMNEY = (1150.0, 1530.0)       # 영정 1245·1435(y 280~480)가 걸리는 굴뚝 벽
SUN_DX = 0.55                    # 햇빛이 아래로 1 내려갈 때 오른쪽으로 가는 양(왼쪽 위에서 비친다)
# 마당에서 보이는 이웃집(가운데 층 x)과 굴뚝 꼭대기 — 장소 씬 Fx_Smoke 자리와 같아야 한다(#158).
NEIGHBOR_X = (5720.0 - 960.0) * 0.6 + 960.0
NEIGHBOR_SMOKE = (NEIGHBOR_X + 51.0, 676.0 - 224.0)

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
                         r * rng.uniform(0.45, 0.7), rng.randint(0, 9999), 0.42, 48) for _ in range(rng.randint(3, 5))]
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
        if layer in ("hills", "mid"):   # 낱잎 결(창 너머로 매끈한 덩어리로 보이지 않게)
            dk, lt = [], []
            for _ in range(int(r * 0.9)):
                ang = rng.uniform(0, math.tau)
                rr = math.sqrt(rng.random()) * 0.9
                px, py = x + math.cos(ang) * r * 0.8 * rr, cy - r * 0.2 + math.sin(ang) * r * 0.6 * rr
                (lt if (px - x) + (py - cy) < -r * 0.2 else dk).append(br.leaf(px, py, rng.uniform(6, 11), rng.uniform(0, math.tau), 0.55))
            cv.fill(dk, fogged(base * 0.66, layer), 0.6)
            cv.fill(lt, fogged(mix(base, LIGHT_HOT, 0.5), layer), 0.55)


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
    layers["sky"] = cv.layer(0, 11)

    # 흐르는 구름 띠(#158): Layers/Sky/Fx_Clouds(DriftLayer)가 민다. 창 너머와 마당 위로만 보인다.
    # 색은 이 하늘에서: 윗면은 하늘 빛을 머금은 흰빛, 아랫면은 낮은 해(왼쪽)에 물든 살구빛.
    cw = 3200
    cv = br.Canvas(cw, "clouds")
    rng = br.rng_for("house", "clouds")
    for k, (cx, cy, ww, hh) in enumerate([(300, 250, 520, 90), (1050, 330, 380, 70), (1700, 210, 640, 110),
                                          (2450, 300, 460, 80), (2950, 380, 300, 56)]):
        br.cloud(cv, cx, cy, ww, hh, 40 + k, col(250, 246, 238), col(236, 204, 184),
                 rim=col(255, 232, 190), sun_dx=-1.0, alpha=0.82)
    layers["fx_clouds"] = cv.layer(0, 21)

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
    # 마당에서 담 너머로 보이는 이웃집 한 채(#158) — 굴뚝에서 연기(Layers/Mid/Fx_Smoke, NEIGHBOR_SMOKE)
    fx, gy = NEIGHBOR_X, 676
    cv.fill([rrect(fx - 120, gy - 120, fx + 120, gy, 3)], flat_fill(col(236, 220, 194), fx - 120, fx + 120, gy - 120, gy, 0.25, 0.25, 77))
    cv.fill([rrect(fx + 38, gy - 222, fx + 64, gy - 150, 2)], wood_fill(col(150, 92, 70), fx + 38, fx + 64, gy - 222, gy - 150, 78, 0.1, 0.25, 0.3, True))
    cv.fill([[(fx - 146, gy - 112), (fx, gy - 216), (fx + 146, gy - 112)]],
            wood_fill(col(170, 76, 56), fx - 146, fx + 146, gy - 216, gy - 112, 79, 0.1, 0.25, 0.45))
    cv.fill([[(fx - 146, gy - 112), (fx, gy - 216), (fx - 8, gy - 206), (fx - 136, gy - 112)]], LIGHT_HOT, 0.25, blur=3)  # 해 쪽 지붕 끝
    cv.fill([rrect(fx - 70, gy - 90, fx - 34, gy - 50, 2), rrect(fx + 34, gy - 90, fx + 70, gy - 50, 2)], col(252, 214, 140))
    cv.fill([rrect(fx - 14, gy - 70, fx + 14, gy, 2)], col(110, 70, 50))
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
    # 널·타일 줄: 아래(앞)로 올수록 넓어진다(원근)
    plank_y = [FLOOR]
    while plank_y[-1] < H:
        plank_y.append(plank_y[-1] + 14 + (plank_y[-1] - FLOOR) * 0.16)
    py_arr = np.asarray(plank_y)

    def common(c, yy):
        c = c * (1 - 0.3 * smooth(FLOOR + 70, FLOOR, yy))[..., None]   # 벽 밑 그늘
        # 앞(화면 아래)으로 올수록 짙고 살짝 차갑게 — 하윤 발밑(810)보다 아래가 확실히 어둡다
        t = smooth(880, H, yy)[..., None]
        return mix(c, mix(c * 0.5, SHADE * 0.5, 0.22), t)

    def planks(base0, base1, seed):
        def f(xx, yy, a):
            idx = np.searchsorted(py_arr, yy, side="right") - 1
            row_seed = (idx * 7919) % 97
            g = br.noise2(xx + row_seed * 311, yy, 220, 3 + idx * 0.6, seed, 3)
            c = mix(base0, base1, ((row_seed % 5) / 4.0)[..., None] * 0.6) * (0.86 + 0.28 * g)[..., None]
            top = py_arr[np.clip(idx, 0, len(py_arr) - 1)]
            c = c * (1 - 0.35 * smooth(2.2, 0, yy - top))[..., None]
            seam = np.mod(xx + row_seed * 53, 260 + (idx % 3) * 70) < 2.2
            return common(c * np.where(seam, 0.7, 1.0)[..., None], yy)
        return f

    def tiles(c0, c1, seed, stone=False):
        def f(xx, yy, a):
            idx = np.searchsorted(py_arr, yy, side="right") - 1
            top = py_arr[np.clip(idx, 0, len(py_arr) - 1)]
            hgt = py_arr[np.clip(idx + 1, 0, len(py_arr) - 1)] - top
            tw = 34 + hgt * 1.4  # 앞쪽 타일이 넓다
            col_i = np.floor((xx + (idx % 2) * tw * 0.5) / tw)
            checker = ((col_i + idx) % 2 == 0)
            n = br.noise2(xx, yy, 30 if stone else 14, 8, seed, 3)
            c = np.where(checker[..., None], c0, c1) if not stone else mix(c0, c1, ((col_i * 37 + idx * 11) % 7 / 6.0)[..., None])
            c = c * (0.9 + 0.2 * n)[..., None]
            grout = (np.mod(xx + (idx % 2) * tw * 0.5, tw) < 2.0) | (yy - top < 1.6)
            return common(np.where(grout[..., None], c * 0.72, c) * 0.88, yy)
        return f

    # 마루는 거실·식당·서재를 한 장으로 잇는다(방마다 재질을 화면 아래까지 바꾸면 띠로 보였다).
    # 서재 쪽으로 갈수록 색만 천천히 짙어지고, 식당은 식탁 밑 타일 깔개, 현관은 따뜻한 회갈색 돌(경계는 번진다).
    wood_l = planks(col(150, 98, 62), col(176, 120, 76), 31)
    wood_s = planks(col(118, 76, 48), col(138, 90, 56), 31)
    stone_e = tiles(col(150, 128, 106), col(172, 150, 124), 34, stone=True)

    def house_floor(xx, yy, a):
        c = mix(wood_l(xx, yy, a), wood_s(xx, yy, a), smooth(2860, 3080, xx)[..., None])
        edge = 3940 + 22 * br.noise2(xx, yy, 30, 20, 36, 2)
        c = mix(c, stone_e(xx, yy, a), smooth(edge - 40, edge + 40, xx)[..., None])
        # 현관 돌: 문간(열린 문) 쪽만 밝고 앞으로 더 가라앉는다
        return c * (1 - 0.18 * smooth(4000, 4500, xx) * smooth(830, H, yy) * smooth(YARD_X + 10, YARD_X - 260, xx))[..., None]
    cv.fill([[(-20, FLOOR - 2), (YARD_X, FLOOR - 2), (YARD_X, H + 10), (-20, H + 10)]], house_floor)
    mat_f = tiles(col(164, 96, 66), col(184, 118, 82), 32)
    mat = [(2640, 800), (2920, 800), (2950, 872), (2610, 872)]

    def dining_mat(xx, yy, a):
        c = mat_f(xx, yy, a)
        return c, smooth(800, 806, yy) * smooth(872, 864, yy)
    cv.fill([mat], dining_mat)
    cv.fill([[(2610, 872), (2950, 872), (2952, 876), (2608, 876)]], col(70, 44, 32), 0.5, blur=2)
    for r in ROOMS[1:]:  # 문턱: 벽 밑에 짧은 나무 띠 하나(바닥 재질은 이어진다)
        x = r["x0"]
        cv.fill([[(x - 34, FLOOR - 2), (x + 34, FLOOR - 2), (x + 40, FLOOR + 16), (x - 40, FLOOR + 16)]],
                wood_fill(col(92, 60, 40), x - 40, x + 40, FLOOR - 2, FLOOR + 16, 35, 0.1, 0.3, 0.5))
        cv.fill([[(x - 40, FLOOR + 16), (x + 40, FLOOR + 16), (x + 44, FLOOR + 24), (x - 44, FLOOR + 24)]], col(40, 26, 20), 0.35, blur=4)
    # 러그: 벽난로 앞(하윤이 깨어나는 자리), 서재 책상 밑
    for rx0, rx1, base, accent in ((260, 1020, col(150, 56, 48), col(226, 176, 110)),
                                   (3060, 3560, col(70, 84, 72), col(206, 180, 120))):
        poly = [(rx0 + 30, 806), (rx1 - 30, 806), (rx1 + 40, 900), (rx0 - 40, 900)]

        def rug(xx, yy, a, rx0=rx0, rx1=rx1, base=base, accent=accent):
            v = (yy - 806) / 94
            edge = np.minimum(np.minimum(xx - (rx0 + 30 - 70 * v), (rx1 - 30 + 70 * v) - xx), np.minimum(yy - 806, 900 - yy))
            border = (edge > 6) & (edge < 13)
            n = br.noise2(xx, yy, 18, 6, int(rx0), 2)
            c = base * (0.86 + 0.25 * n)[..., None]
            dmd = np.abs(np.mod((xx + v * 70) / 46, 1) - 0.5) * 2 + np.abs(np.mod((yy - 806) / 31, 1) - 0.5) * 2
            pat = ((dmd > 0.78) & (dmd < 0.98) | (dmd < 0.18)) & (edge > 22)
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
        fade = (lambda cc: (lambda xx, yy, a: (np.broadcast_to(cc, xx.shape + (3,)), smooth(1000, 880, yy))))
        cv.fill(panes, fade(LIGHT_HOT), 0.42, blur=5)
        cv.fill(panes, fade(LIGHT), 0.2, blur=24)
    # 마당: 흙, 디딤돌, 풀, 낙엽, 사과나무 그늘
    def yard(xx, yy, a):
        n = br.noise2(xx, yy, 70, 18, 41, 4)
        c = mix(col(176, 146, 100), col(204, 172, 118), n[..., None])
        grass = smooth(0.5, 0.65, br.noise2(xx, yy, 40, 12, 42, 3)) * smooth(840, 900, yy)
        c = mix(c, col(150, 150, 76), (grass * 0.7)[..., None])
        t = smooth(880, H, yy)[..., None]
        return mix(c, mix(c * 0.52, SHADE * 0.5, 0.2), t)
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
    paint_details(cv, br.rng_for("house", "details"), mk)
    _sprites()
    layers["props"] = cv.layer(0, 18)

    # ---------------- 앞: 가는 문틀(초점 나감), 마당의 사과나무 가지
    w = pa.layer_width(width, "front")
    cv = br.Canvas(w, "front")
    rng = br.rng_for("house", "front")
    # 방 사이 앞 문틀은 걷었다(#158) — 화면을 위에서 아래로 가르는 어두운 막대로만 보였다.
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


def _in_any(xx, yy, rects):
    m = np.zeros_like(xx, dtype=bool)
    for x0, y0, x1, y1 in rects:
        m |= (xx >= x0) & (xx <= x1) & (yy >= y0) & (yy <= y1)
    return m


def _light_near(xx):
    """창에서 가까울수록 1: 벽이 창 옆은 밝고 멀어질수록 어스름하다."""
    near = np.zeros_like(xx)
    for x0, y0, x1, y1 in WINDOWS:
        near = np.maximum(near, np.exp(-((xx - (x0 + x1) / 2 - 180) / (520 + (x1 - x0))) ** 2))
    return near


def room_wall(r):
    """방마다 다른 벽: 거실 다마스크 벽지 + 칠한 판벽, 식당·현관 흰 회벽, 서재 황토 줄무늬 + 짙은 판벽."""
    name, ceil, rail = r["name"], r["ceil"], r["rail"]

    def f(xx, yy, a):
        n = br.noise2(xx, yy, 40, 40, 61, 4)
        if name == "living":
            base = mix(col(150, 160, 128), col(164, 172, 138), n[..., None])
            cx_ = np.mod(xx, 56) - 28
            cy_ = np.mod(yy + 28 * (np.floor(xx / 56) % 2), 56) - 28
            mot = (np.abs(cx_) / 10 + np.abs(cy_) / 16) < 1.0                       # 작은 마름모 꽃무늬(옅게)
            upper = np.where(mot[..., None], base * 1.05, base)
            g = br.noise2(xx, yy, 6, 140, 62, 3)
            pu = np.mod(xx, 190)
            lower = col(104, 116, 92) * (0.92 + 0.12 * g)[..., None]
            inset = (pu > 16) & (pu < 174) & (yy > rail + 30) & (yy < FLOOR - 52)
            lower = np.where(inset[..., None], lower * 1.07, lower)
            lower = np.where(((pu > 16) & (pu < 20) & inset)[..., None], mix(lower, LIGHT, 0.25), lower)
            c = np.where((yy < rail)[..., None], upper, lower)
        elif name == "study":
            base = mix(col(188, 140, 80), col(204, 156, 92), n[..., None])
            stripe = np.mod(xx, 46) < 14
            upper = np.where(stripe[..., None], base * 0.9, base)
            g = br.noise2(xx, yy, 6, 140, 63, 3)
            pu = np.mod(xx, 150)
            lower = col(84, 64, 46) * (0.88 + 0.2 * g)[..., None]
            inset = (pu > 12) & (pu < 138) & (yy > rail + 24) & (yy < FLOOR - 46)
            lower = np.where(inset[..., None], lower * 1.1, lower)
            c = np.where((yy < rail)[..., None], upper, lower)
        else:  # 따뜻한 회색 회벽(뼈대는 따로 그린다) — 하윤보다 밝으면 안 된다
            c = mix(col(196, 182, 160), col(208, 194, 172), n[..., None])
        c = c * (0.7 + 0.38 * _light_near(xx))[..., None]
        corner = smooth(r["x0"] + 200, r["x0"], xx) + smooth(r["x1"] - 200, r["x1"], xx)
        c = c * (1 - 0.2 * np.clip(corner, 0, 1))[..., None]                 # 방 구석 그늘
        c = mix(c, c * 0.85 + SHADE * 0.1, smooth(ceil + 260, ceil, yy)[..., None] * 0.5)
        c = c * (1 - 0.34 * smooth(ceil + 170, ceil, yy))[..., None]
        c = c * (1 - 0.3 * smooth(FLOOR - 130, FLOOR, yy))[..., None]
        return c, np.where(_in_any(xx, yy, WINDOWS), 0.0, 1.0)
    return f


def window(cv: br.Canvas, rng, x0, y0, x1, y1, curtain, lace=False, arch=False):
    """창: 틀·살·창턱·커튼, 바닥까지 비스듬한 빛줄기와 먼지."""
    cv.fill([[(x0 - 30, y0 - 40), (x1 + 160, y0 - 40), (x1 + 260, y1 + 120), (x0 - 30, y1 + 60)]], LIGHT, 0.16, blur=50)
    # 창빛 자국: 창을 지난 햇빛이 오른쪽 아래 벽에 비스듬히 눕는다
    ww, wh = (x1 - x0), (y1 - y0)
    patch = [(x1 + 40, y0 + wh * 0.35), (x1 + 40 + ww * 0.7, y0 + wh * 0.55), (x1 + 40 + ww * 0.8, y1 + wh * 0.45), (x1 + 40 + ww * 0.1, y1 + wh * 0.25)]
    cv.fill([patch], col(243, 217, 164), 0.22, blur=40)
    t = 14
    frame = [[(x0 - t, y0 - t), (x1 + t, y0 - t), (x1 + t, y0), (x0 - t, y0)],
             [(x0 - t, y0), (x0, y0), (x0, y1), (x0 - t, y1)], [(x1, y0), (x1 + t, y0), (x1 + t, y1), (x1, y1)]]
    mx = (x0 + x1) / 2
    cols = [x0 + (x1 - x0) * k / 3 for k in (1, 2)] if x1 - x0 > 300 else [mx]
    mull = [[(c - 4, y0), (c + 4, y0), (c + 4, y1), (c - 4, y1)] for c in cols]
    my = y0 + (y1 - y0) * 0.36
    mull.append([(x0, my - 4), (x1, my - 4), (x1, my + 4), (x0, my + 4)])
    cv.fill(frame + mull, wood_fill(col(236, 228, 210), x0 - t, x1 + t, y0 - t, y1, int(x0), 0.05, 0.2, 0.2))
    cv.fill([[(x0 + 12, y1 - 12), (x0 + 70, y0 + 12), (x0 + 96, y0 + 12), (x0 + 38, y1 - 12)]], col(255, 255, 255), 0.13, blur=3)
    sill = rrect(x0 - 26, y1, x1 + 26, y1 + 20, 4)
    wall_shadow(cv, [sill], 18, 10, 0.25, 8)
    cv.fill([sill], wood_fill(col(236, 228, 210), x0 - 26, x1 + 26, y1, y1 + 20, int(x0) + 1, 0.05, 0.3, 0.6))
    if lace:  # 아래 절반 레이스 가리개
        lp = [(x0, my + 8), (x1, my + 8), (x1, y1), (x0, y1)]
        cv.fill([lp], lambda xx, yy, a: (np.broadcast_to(col(252, 248, 238), xx.shape + (3,)),
                                         0.45 + 0.25 * ((np.sin(xx / 4) * np.sin(yy / 4)) > 0.2)), 1.0)
    if curtain is not None:
        cv.fill([rrect(x0 - 60, y0 - 62, x1 + 60, y0 - 52, 3)], col(70, 46, 34))
        for side in (-1, 1):
            cx0 = x0 - 54 if side < 0 else x1 + 8
            cx1 = x0 - 8 if side < 0 else x1 + 54
            drape = [(cx0, y0 - 56), (cx1, y0 - 56), (cx1 + side * 6, y1 + 40), (cx0 + side * 10, y1 + 60)]
            wall_shadow(cv, [drape], 16, 6, 0.3, 10)

            def cloth(xx, yy, a, cx0=cx0):
                fold = 0.5 + 0.5 * np.sin((xx - cx0) / 6.5)
                c = curtain * (0.72 + 0.4 * fold)[..., None]
                return mix(c, mix(curtain, LIGHT_HOT, 0.4), (smooth(cx0 + 40, cx0, xx) * 0.3)[..., None])
            cv.fill([drape], cloth)
    poly = [(x0, y0), (x1, y0), (x1 + (FLOOR + 40 - y1) * SUN_DX + 200, FLOOR + 40), (x0 + (FLOOR + 40 - y1) * SUN_DX + 120, FLOOR + 40)]

    def beam(xx, yy, a, y0=y0):   # 위에서 진하고 바닥에 닿기 전에 사그라든다
        return np.broadcast_to(LIGHT_HOT, xx.shape + (3,)), smooth(FLOOR + 20, FLOOR - 220, yy) * (0.55 + 0.45 * smooth(FLOOR, y0, yy))
    cv.fill([poly], beam, 0.13, blur=26)
    dust = [br.blob(rng.uniform(x0, x1 + 300), rng.uniform(y0, FLOOR), r, r, rng.randint(0, 9999), 0.05, 12)
            for r in [rng.uniform(1.2, 2.4) for _ in range(int((x1 - x0) / 8))]]
    cv.fill(dust, LIGHT_HOT, 0.75)


def timber(cv: br.Canvas, x0, x1, ceil, seed):
    """흰 회벽에 드러난 나무 뼈대: 기둥, 가운데 띠, 가새."""
    beams = []
    for x in np.arange(x0 + 20, x1, 180):
        beams.append(rrect(x, ceil, x + 22, FLOOR, 2))
    beams.append(rrect(x0, 470, x1, 490, 2))
    for x in np.arange(x0 + 42, x1 - 160, 360):
        beams.append(br.tapered([(x, 470), (x + 150, ceil + 10)], 16, 16))
    wall_shadow(cv, beams, 6, 6, 0.25, 6)
    cv.fill(beams, wood_fill(col(96, 66, 46), x0, x1, ceil, FLOOR, seed, 0.15, 0.1, 0.2, True))


def ceiling(cv: br.Canvas, r, seed):
    x0, x1, c = r["x0"], r["x1"], r["ceil"]
    cv.fill([[(x0, -20), (x1, -20), (x1, c), (x0, c)]],
            lambda xx, yy, a: col(80, 56, 42) * (0.8 + 0.3 * br.noise2(xx, yy, 200, 5, seed, 3))[..., None] * (0.7 + 0.4 * smooth(0, c, yy))[..., None])
    if r["name"] == "living":  # 드러난 들보
        for x in np.arange(x0 + 60, x1, 260):
            cv.fill([rrect(x, -20, x + 36, c + 18, 3)], wood_fill(col(70, 46, 34), x, x + 36, -20, c + 18, seed + int(x), 0.12, 0.2, 0.2, True))
    elif r["name"] == "study":  # 낮은 격자 천장
        for x in np.arange(x0 + 40, x1, 120):
            cv.fill([rrect(x, c - 40, x + 14, c, 2)], col(60, 42, 32))
    cv.fill([[(x0, c - 4), (x1, c - 4), (x1, c + 16), (x0, c + 16)]], wood_fill(col(84, 56, 40), x0, x1, c - 4, c + 16, seed + 1, 0.1, 0.2, 0.3))


def partition(cv: br.Canvas, x, seed):
    """방 사이 벽 단면: 두꺼운 기둥과 문 위 인방(사람 키보다 위)."""
    cv.fill([rrect(x - 30, -20, x + 30, FLOOR + 4, 3)], wood_fill(col(88, 60, 42), x - 30, x + 30, -20, FLOOR, seed, 0.12, 0.15, 0.2, True))
    cv.fill([rrect(x - 30, -20, x - 22, FLOOR + 4, 2)], mix(col(88, 60, 42), LIGHT, 0.25))


def paint_interior(cv: br.Canvas, rng, mk):
    for i, r in enumerate(ROOMS):
        cv.fill([[(r["x0"], r["ceil"] - 2), (r["x1"], r["ceil"] - 2), (r["x1"], FLOOR + 2), (r["x0"], FLOOR + 2)]], room_wall(r))
        ceiling(cv, r, 100 + i)
        if r["rail"] is not None:
            cv.fill([[(r["x0"], r["rail"] - 4), (r["x1"], r["rail"] - 4), (r["x1"], r["rail"] + 8), (r["x0"], r["rail"] + 8)]],
                    wood_fill(col(96, 62, 42), r["x0"], r["x1"], r["rail"] - 4, r["rail"] + 8, 110 + i, 0.1, 0.3, 0.5))
        else:
            timber(cv, r["x0"], r["x1"], r["ceil"], 120 + i)
        cv.fill([[(r["x0"], FLOOR - 28), (r["x1"], FLOOR - 28), (r["x1"], FLOOR + 2), (r["x0"], FLOOR + 2)]],
                wood_fill(col(76, 50, 34), r["x0"], r["x1"], FLOOR - 28, FLOOR, 130 + i, 0.1, 0.3, 0.4))

    dark = col(64, 42, 32)
    wood = col(140, 92, 58)
    # ======== 거실 ========
    window(cv, rng, *WINDOWS[0], curtain=col(160, 70, 54))
    window(cv, rng, *WINDOWS[1], curtain=col(160, 70, 54))
    # 1-1 안락의자와 라디오: 창빛 속, 벽난로를 향해
    armchair(cv, 760, col(150, 66, 54), 1, wide=False)
    rx = 960.0
    tbl = [rrect(rx - 46, 650, rx + 46, 664, 3), rrect(rx - 6, 664, rx + 6, FLOOR - 14, 2), rrect(rx - 34, FLOOR - 14, rx + 34, FLOOR, 4)]
    floor_shadow(cv, rx - 40, rx + 40, 0.35)
    cv.fill(tbl, wood_fill(wood, rx - 46, rx + 46, 650, FLOOR, 140, 0.1, 0.2, 0.5))
    radio = rrect(rx - 52, 574, rx + 52, 650, 20)
    wall_shadow(cv, [radio], 20, 8, 0.28, 12)
    cv.fill([radio], wood_fill(col(124, 74, 44), rx - 52, rx + 52, 574, 650, 141, 0.15, 0.25, 0.4))
    cv.fill([rrect(rx - 42, 588, rx - 2, 636, 8)], lambda xx, yy, a: col(222, 200, 160) * (0.9 + 0.12 * np.sin(yy / 3))[..., None])
    cv.fill([rrect(rx + 6, 592, rx + 44, 608, 3)], col(250, 226, 170))
    cv.fill([br.blob(rx + 16, 624, 6, 6, 1, 0.02, 16), br.blob(rx + 36, 624, 6, 6, 2, 0.02, 16)], dark)
    cv.fill([br.tapered([(rx + 34, 576), (rx + 70, 510)], 3, 1.5)], dark)
    cv.fill([br.blob(rx + 20, 600, 50, 26, 3, 0.1)], col(255, 214, 140), 0.25, blur=12)
    # 벽난로(불은 꺼져 있다) — 굴뚝 벽 위에 영정 둘(FuneralPortraits가 그린다), 선반에 촛불 둘
    c0, c1 = CHIMNEY
    breast = [[(c0, 150), (c1, 150), (c1, FLOOR), (c0, FLOOR)]]
    wall_shadow(cv, breast, 26, 0, 0.36, 26)

    def plaster(xx, yy, a):
        n = br.noise2(xx, yy, 30, 30, 150, 4)
        m = br.noise2(xx, yy, 120, 160, 156, 3)   # 손으로 바른 회벽의 얼룩
        c = mix(col(186, 170, 146), col(204, 190, 166), n[..., None]) * (0.92 + 0.12 * m)[..., None]
        c = c * (0.84 + 0.2 * smooth(c1, c0, xx))[..., None]
        c = c * (1 - 0.16 * smooth(c0 + 40, c0, xx) - 0.24 * smooth(c1 - 60, c1, xx))[..., None]   # 모서리가 둥글게 꺾인다
        c = mix(c, col(220, 150, 90), (smooth(560, FLOOR, yy) * smooth(260, 0, np.abs(xx - (c0 + c1) / 2)) * 0.18)[..., None])  # 잉걸불 반사
        return c * (1 - 0.34 * smooth(330, 150, yy))[..., None]
    cv.fill(breast, plaster, blur=2.5)
    # 벽난로 돌: 크기·모양·색이 제각각인 막돌, 줄눈은 짙고, 돌 윗면에 빛, 불 쪽 돌은 주황빛을 받는다
    cv.fill([[(c0 + 16, 616), (c1 - 16, 616), (c1 - 16, FLOOR), (c0 + 16, FLOOR)]], col(74, 64, 58))
    fire_x = (c0 + c1) / 2
    yy_ = 620.0
    while yy_ < FLOOR - 6:
        rh = rng.uniform(16, 34)
        xx_ = c0 + 18 - rng.uniform(0, 20)
        while xx_ < c1 - 22:
            sw_ = rng.uniform(22, 70)
            sh_ = rh * rng.uniform(0.75, 1.0)
            cx_, cy_ = xx_ + sw_ / 2, yy_ + rh / 2 + rng.uniform(-2, 2)
            poly = br.blob(cx_, cy_, sw_ / 2 - 2.5, sh_ / 2 - 2, rng.randint(0, 9999), rng.uniform(0.18, 0.34), 20)
            poly = [(min(max(px, c0 + 18), c1 - 18), min(max(py, 618), FLOOR)) for px, py in poly]
            tone = rng.uniform(0.86, 1.1)
            hue = [col(150, 138, 122), col(162, 144, 120), col(140, 132, 124), col(170, 152, 128)][rng.randrange(4)] * tone

            def stone_f(xx, yy, a, cx_=cx_, cy_=cy_, sh_=sh_, hue=hue, sd=rng.randint(0, 999)):
                n = br.noise2(xx, yy, 6, 6, sd, 2)
                c = hue * (0.88 + 0.22 * n)[..., None]
                c = mix(c, mix(hue, LIGHT, 0.45), (smooth(cy_ - sh_ * 0.15, cy_ - sh_ * 0.5, yy) * 0.55)[..., None])   # 윗면 빛
                c = c * (1 - 0.25 * smooth(cy_ + sh_ * 0.1, cy_ + sh_ * 0.5, yy))[..., None]                    # 아랫면 그늘
                glow = smooth(200, 60, np.hypot(xx - fire_x, (yy - (FLOOR - 30)) * 1.4))
                return mix(c, col(236, 140, 70), (glow * 0.4)[..., None])
            cv.fill([poly], stone_f)
            xx_ += sw_ + rng.uniform(1, 4)
        yy_ += rh + rng.uniform(1, 3)
    opening = [(c0 + 80, FLOOR), (c0 + 80, 700), (c0 + 110, 670), (c1 - 110, 670), (c1 - 80, 700), (c1 - 80, FLOOR)]
    cv.fill([opening], lambda xx, yy, a: mix(col(40, 30, 28), col(14, 10, 10), smooth(700, FLOOR, yy)[..., None]))
    cv.fill([br.blob((c0 + c1) / 2, FLOOR - 8, 90, 10, 152, 0.3)], col(96, 70, 58))   # 재
    # 사그라드는 잉걸불(#158): 장작 밑에서만 붉게. 깜빡임은 Fx_Embers(Twinkles glow)가 얹는다.
    fx_ = (c0 + c1) / 2
    cv.fill([br.blob(fx_, FLOOR - 40, 120, 40, 154, 0.2)], col(200, 90, 40), 0.28, blur=26)
    embers = [br.blob(fx_ + d, FLOOR - 10 + abs(d) * 0.03, 10 + (i % 3) * 4, 5, 155 + i, 0.2, 16)
              for i, d in enumerate((-70, -44, -18, 6, 30, 54, 76))]
    cv.fill(embers, lambda xx, yy, a: mix(col(255, 170, 70), col(170, 50, 24), smooth(FLOOR - 16, FLOOR - 4, yy)[..., None]))
    logs = [br.tapered([((c0 + c1) / 2 - 70, FLOOR - 14), ((c0 + c1) / 2 + 60, FLOOR - 24)], 18, 16),
            br.tapered([((c0 + c1) / 2 - 50, FLOOR - 26), ((c0 + c1) / 2 + 70, FLOOR - 12)], 16, 14)]
    cv.fill(logs, lambda xx, yy, a: mix(col(70, 48, 38), col(150, 60, 30), smooth(FLOOR - 26, FLOOR - 10, yy)[..., None]))
    mantel = rrect(c0 - 20, 596, c1 + 20, 618, 4)
    wall_shadow(cv, [mantel], 14, 12, 0.35, 8)
    cv.fill([mantel], wood_fill(col(110, 72, 46), c0 - 20, c1 + 20, 596, 618, 153, 0.12, 0.3, 0.6))
    for cx in (1190.0, 1490.0):
        cv.fill([br.blob(cx, 520, 90, 110, int(cx), 0.05)], col(255, 200, 120), 0.22, blur=40)
        cv.fill([rrect(cx - 8, 590, cx + 8, 596, 2)], col(180, 150, 80))
        cv.fill([rrect(cx - 6, 540, cx + 6, 590, 3)], flat_fill(col(244, 236, 216), cx - 6, cx + 6, 540, 590, 0.2, 0.3))
        cv.fill([br.blob(cx, 528, 5, 11, int(cx) + 1, 0.05, 20)], col(255, 214, 120))
        cv.fill([br.blob(cx, 530, 2.5, 6, int(cx) + 2, 0.05, 16)], LIGHT_HOT)
    # 1-3 소파와 앨범 탁자(위에 켜진 등)
    armchair(cv, 2050, col(88, 110, 122), 2, wide=True)
    x = mk("1-3", 2220) + 40
    lamp_x = x
    cv.fill([br.tapered([(lamp_x, 150), (lamp_x, 340)], 3, 3)], dark)
    cv.fill([[(lamp_x - 46, 384), (lamp_x - 20, 340), (lamp_x + 20, 340), (lamp_x + 46, 384)]],
            wood_fill(col(214, 160, 96), lamp_x - 46, lamp_x + 46, 340, 384, 160, 0.04, 0.3, 0.4))
    cv.fill([br.blob(lamp_x, 388, 30, 8, 4, 0.05)], LIGHT_HOT)
    cv.fill([br.blob(lamp_x, 520, 260, 240, 5, 0.05)], col(255, 206, 130), 0.2, blur=70)
    cv.fill([[(lamp_x - 40, 390), (lamp_x + 40, 390), (lamp_x + 160, 740), (lamp_x - 160, 740)]], col(255, 220, 150), 0.1, blur=26)
    floor_shadow(cv, x - 120, x + 120, 0.35)
    tbl = [rrect(x - 120, 738, x + 120, 752, 3)] + [rrect(lx_ - 5, 752, lx_ + 5, FLOOR, 2) for lx_ in (x - 106, x + 104)]
    cv.fill(tbl, wood_fill(wood, x - 120, x + 120, 738, FLOOR, 161, 0.12, 0.2, 0.5))
    ax0 = mk("1-3", 2220)
    cv.fill([rrect(ax0 - 50, 722, ax0 + 50, 738, 3)], wood_fill(col(140, 58, 50), ax0 - 50, ax0 + 50, 722, 738, 162, 0.05, 0.2, 0.5))   # 앨범
    cv.fill([rrect(ax0 - 46, 722, ax0 + 46, 726, 2)], col(236, 226, 204))
    cv.fill([br.blob(ax0, 730, 90, 30, 6, 0.1)], col(255, 214, 140), 0.22, blur=16)
    # 벽의 작은 그림 둘(거실 빈 벽)
    for fx0, fy0, fx1, fy1 in ((2330.0, 360.0, 2470.0, 460.0),):
        wall_shadow(cv, [rrect(fx0, fy0, fx1, fy1, 3)], 12, 8, 0.3, 8)
        cv.fill([rrect(fx0, fy0, fx1, fy1, 3)], wood_fill(col(160, 120, 60), fx0, fx1, fy0, fy1, 163, 0.1, 0.2, 0.5))
        ix0, iy0, ix1, iy1 = fx0 + 10, fy0 + 10, fx1 - 10, fy1 - 10
        cv.fill([rrect(ix0, iy0, ix1, iy1, 2)], lambda xx, yy, a: mix(col(196, 196, 186), col(232, 206, 160), smooth(iy0, iy0 + 50, yy)[..., None]))
        # 오래된 풍경화: 먼 산(흐리게) → 구릉 → 밭, 작은 나무 하나. 색이 바래 벽과 어울린다.
        xs_ = np.linspace(ix0, ix1, 24)
        far_ = [(x_, iy0 + 40 + 7 * math.sin((x_ - ix0) / 18)) for x_ in xs_] + [(ix1, iy1), (ix0, iy1)]
        mid_ = [(x_, iy0 + 56 + 6 * math.sin((x_ - ix0) / 26 + 2)) for x_ in xs_] + [(ix1, iy1), (ix0, iy1)]
        cv.fill([far_], col(150, 154, 160), 0.85, blur=2)
        cv.fill([mid_], lambda xx, yy, a: mix(col(150, 146, 98), col(118, 112, 76), smooth(iy0 + 56, iy1, yy)[..., None]), 0.95, blur=1)
        cv.fill([[(ix0, iy0 + 70), (ix1, iy0 + 64), (ix1, iy1), (ix0, iy1)]], col(176, 150, 96), 0.5, blur=1)
        cv.fill([br.tapered([(ix0 + 82, iy0 + 64), (ix0 + 83, iy0 + 46)], 2, 1.5)], col(80, 64, 50))
        cv.fill([br.blob(ix0 + 82, iy0 + 42, 9, 8, 164, 0.3, 24)], col(110, 106, 66))
        cv.fill([rrect(ix0, iy0, ix1, iy1, 2)], col(220, 200, 160), 0.12)   # 바랜 니스
    partition(cv, ROOMS[1]["x0"], 170)
    # ======== 식당: 작은 둥근 식탁 위 흰 백합 한 송이(창빛이 닿는다) ========
    window(cv, rng, *WINDOWS[2], curtain=None, lace=True)
    tx = 2800.0
    floor_shadow(cv, tx - 110, tx + 110, 0.4)
    top = rrect(tx - 110, 672, tx + 110, 690, 6)
    pedestal = [rrect(tx - 12, 690, tx + 12, FLOOR - 18, 4), rrect(tx - 60, FLOOR - 18, tx + 60, FLOOR, 6)]
    wall_shadow(cv, [top] + pedestal, 26, 10, 0.25, 14)
    cv.fill(pedestal, wood_fill(col(110, 72, 46), tx - 60, tx + 60, 690, FLOOR, 171, 0.1, 0.25, 0.2, True))
    cv.fill([top], wood_fill(wood, tx - 110, tx + 110, 672, 690, 172, 0.12, 0.2, 0.6))
    cloth = [(tx - 96, 672), (tx + 96, 672), (tx + 80, 712), (tx + 40, 704), (tx, 714), (tx - 40, 704), (tx - 80, 712)]
    cv.fill([cloth], lambda xx, yy, a: mix(col(246, 240, 228), col(204, 194, 188), smooth(676, 712, yy)[..., None] * 0.5))
    for cx, d in ((tx - 150, -1), (tx + 150, 1)):   # 빈 의자 둘
        ch = [rrect(cx - 30, 716, cx + 30, 730, 3), rrect(cx - 30 * d - 4, 596, cx - 30 * d + 4, FLOOR, 2),
              rrect(cx + 30 * d - 4, 730, cx + 30 * d + 4, FLOOR, 2), rrect(cx - 30 * d - 4, 620, cx - 30 * d + 4 + 0, 640, 2)]
        cv.fill(ch, wood_fill(dark, cx - 34, cx + 34, 596, FLOOR, 173, 0.1, 0.2, 0.2))
    vase = [(tx - 14, 672), (tx + 14, 672), (tx + 10, 636), (tx + 6, 626), (tx - 6, 626), (tx - 10, 636)]
    cv.fill([vase], lambda xx, yy, a: mix(col(200, 214, 220), col(250, 252, 252), smooth(tx + 4, tx - 10, xx)[..., None]))
    cv.fill([br.tapered([(tx, 628), (tx + 3, 596), (tx + 6, 560)], 3, 2), br.leaf(tx + 3, 598, 24, -0.4, 0.3)], col(100, 130, 70))
    lily(cv, tx + 6, 556)
    cv.fill([br.blob(tx + 6, 560, 70, 70, 4, 0.05)], LIGHT_HOT, 0.22, blur=22)
    partition(cv, ROOMS[2]["x0"], 175)
    # ======== 서재: 책장, 책상(잠긴 서랍 3220), 가족사진(3430), 작은 창, 괘종시계 ========
    bookshelf(cv, rng, 3010, 3150, 260)
    window(cv, rng, *WINDOWS[3], curtain=col(84, 104, 76))
    x = mk("1-4", 3320) - 40   # 책상 가운데. 서랍이 3220 위에 온다
    floor_shadow(cv, x - 200, x + 200, 0.4)
    desk = [rrect(x - 196, 636, x + 196, 656, 3), rrect(x - 186, 656, x + 16, FLOOR, 3), rrect(x + 160, 656, x + 186, FLOOR, 3)]
    wall_shadow(cv, desk, 34, 10, 0.28, 16)
    cv.fill(desk, wood_fill(col(124, 80, 50), x - 196, x + 196, 636, FLOOR, 180))
    dx = 3220.0   # Look_1-5_Drawer 자리
    cv.fill([rrect(dx - 70, 672, dx + 70, 722, 3), rrect(dx - 70, 730, dx + 70, 780, 3)], wood_fill(col(114, 74, 46), dx - 70, dx + 70, 672, 780, 181, 0.1, 0.2, 0.3))
    cv.fill([br.blob(dx, 696, 7, 7, 1, 0.02, 16)], col(214, 180, 96))   # 서랍 자물쇠(1-5)
    cv.fill([br.blob(dx, 698, 2.5, 4, 2, 0.02, 12)], dark)
    books = [rrect(x - 40, 604, x + 40, 620, 2), rrect(x - 34, 620, x + 34, 636, 2)]
    cv.fill(books, wood_fill(col(150, 64, 50), x - 40, x + 40, 604, 636, 182, 0.05, 0.2, 0.5))
    cv.fill([br.tapered([(x + 130, 636), (x + 116, 570), (x + 146, 540)], 6, 4)], dark)    # 책상 등
    cv.fill([[(x + 126, 530), (x + 178, 524), (x + 170, 552), (x + 142, 556)]], col(110, 132, 88))
    cv.fill([br.blob(x + 156, 600, 80, 56, 7, 0.1)], col(255, 214, 140), 0.2, blur=22)
    fc = 3430.0
    fx0, fx1, fy0, fy1 = fc - 90, fc + 90, 360.0, 480.0   # 가족사진 액자(1-4, 3430)
    wall_shadow(cv, [rrect(fx0, fy0, fx1, fy1, 3)], 14, 10, 0.32, 10)
    cv.fill([rrect(fx0, fy0, fx1, fy1, 3)], wood_fill(col(150, 110, 56), fx0, fx1, fy0, fy1, 183, 0.1, 0.2, 0.6))
    px0, py0, px1, py1 = fx0 + 12, fy0 + 12, fx1 - 12, fy1 - 12
    cv.fill([rrect(px0, py0, px1, py1, 2)], lambda xx, yy, a: mix(col(222, 204, 170), col(196, 172, 136), smooth(py0, py1, yy)[..., None]))
    sep, sep_d = col(150, 120, 88), col(96, 72, 52)
    hz = py0 + 58
    cv.fill([[(px0, hz), (px0 + 40, hz - 8), (px0 + 90, hz - 3), (px1, hz - 10), (px1, py1), (px0, py1)]], col(176, 150, 112), 0.9, blur=1.5)  # 먼 언덕
    cv.fill([br.tapered([(px1 - 22, hz + 4), (px1 - 21, hz - 22)], 3, 2)], sep_d, 0.8)
    cv.fill([br.blob(px1 - 21, hz - 30, 15, 13, 184, 0.3, 32)], sep, 0.8, blur=1)                       # 나무
    g = px0 + 44   # 할아버지: 모자 쓴 큰 사람
    cv.fill([[(g - 15, py1), (g - 13, py0 + 50), (g - 8, py0 + 40), (g + 8, py0 + 40), (g + 13, py0 + 50), (g + 15, py1)],
             br.blob(g, py0 + 32, 7, 8, 185, 0.05, 20), rrect(g - 12, py0 + 22, g + 12, py0 + 25, 1), rrect(g - 7, py0 + 15, g + 7, py0 + 24, 2)], sep_d, 0.9, blur=0.8)
    k_ = px0 + 76  # 아이: 할아버지 손을 잡은 작은 사람
    cv.fill([[(k_ - 9, py1), (k_ - 8, py0 + 72), (k_ - 5, py0 + 66), (k_ + 5, py0 + 66), (k_ + 8, py0 + 72), (k_ + 9, py1)],
             br.blob(k_, py0 + 60, 6, 6.5, 186, 0.05, 20), br.tapered([(g + 11, py0 + 66), (k_ - 6, py0 + 72)], 2.5, 2)], sep, 0.95, blur=0.8)
    d_ = px0 + 112  # 개: 앉은 모습, 귀를 세웠다
    cv.fill([br.blob(d_, py1 - 12, 13, 10, 187, 0.1, 24), br.blob(d_ + 9, py1 - 26, 6, 6, 188, 0.1, 20),
             [(d_ + 5, py1 - 30), (d_ + 7, py1 - 38), (d_ + 10, py1 - 31)], [(d_ + 10, py1 - 31), (d_ + 14, py1 - 38), (d_ + 15, py1 - 29)]], sep, 0.9, blur=0.8)
    cv.fill([rrect(px0, py0, px1, py1, 2)], col(255, 240, 210), 0.1)   # 유리 반사
    clock(cv, 3830)
    partition(cv, ROOMS[3]["x0"], 185)
    # ======== 현관: 거울, 검은 외투들, 검은 구두 줄, 우산꽂이, 열린 현관문 ========
    mx0 = 4010.0
    wall_shadow(cv, [rrect(mx0, 330, mx0 + 110, 500, 50)], 14, 8, 0.3, 10)
    cv.fill([rrect(mx0, 330, mx0 + 110, 500, 50)], wood_fill(col(150, 110, 56), mx0, mx0 + 110, 330, 500, 190, 0.1, 0.2, 0.6))
    cv.fill([rrect(mx0 + 10, 340, mx0 + 100, 490, 44)], lambda xx, yy, a: mix(col(200, 210, 214), col(150, 160, 170), smooth(340, 490, yy)[..., None]))
    cv.fill([[(mx0 + 20, 480), (mx0 + 70, 350), (mx0 + 86, 350), (mx0 + 36, 480)]], col(255, 255, 255), 0.25, blur=3)
    rail = rrect(4150, 420, 4420, 434, 3)
    cv.fill([rail], wood_fill(wood, 4150, 4420, 420, 434, 191, 0.1, 0.2, 0.5))
    for k, cxp in enumerate((4190.0, 4280.0, 4370.0)):   # 검은 외투(장례)
        hem = 690 + k * 10
        coat = [(cxp - 8, 438), (cxp + 8, 438), (cxp + 34, 452), (cxp + 40, 470), (cxp + 36, 560), (cxp + 40, hem - 30), (cxp + 32, hem),
                (cxp - 32, hem), (cxp - 40, hem - 30), (cxp - 36, 560), (cxp - 40, 470), (cxp - 34, 452)]
        sleeves = [br.tapered([(cxp - 38, 462), (cxp - 44, 540), (cxp - 40, 622)], 15, 11),
                   br.tapered([(cxp + 38, 462), (cxp + 44, 540), (cxp + 40, 622)], 15, 11)]
        wall_shadow(cv, [coat] + sleeves, 18, 8, 0.3, 12)

        def wool(xx, yy, a, cxp=cxp, k=k):
            c = mix(col(28, 26, 30), col(74, 70, 78), smooth(cxp + 20, cxp - 40, xx)[..., None] * 0.5)
            return c * (0.94 + 0.1 * br.noise2(xx, yy, 6, 30, 193 + k, 2))[..., None]
        cv.fill([coat], wool)
        cv.fill(sleeves, lambda xx, yy, a, cxp=cxp: mix(col(22, 20, 24), col(62, 58, 66), smooth(cxp + 10, cxp - 50, xx)[..., None] * 0.5))
        cv.fill([rrect(cxp - 48, 612, cxp - 32, 624, 3), rrect(cxp + 32, 612, cxp + 48, 624, 3)], col(18, 16, 20))   # 소맷부리
        cv.fill([[(cxp - 2, 440), (cxp - 20, 452), (cxp - 6, 540)], [(cxp + 2, 440), (cxp + 20, 452), (cxp + 8, 540)]], col(78, 74, 82), 0.7)  # 깃
        cv.fill([[(cxp - 32, 452), (cxp - 8, 440), (cxp - 8, 444), (cxp - 30, 458)]], col(110, 104, 112), 0.5, blur=1.5)  # 어깨선 빛
        cv.fill([br.tapered([(cxp + 10, 560), (cxp + 18, 680)], 2, 2), br.tapered([(cxp - 20, 600), (cxp - 26, 690)], 2, 2)], col(14, 12, 16), 0.7)  # 주름
        cv.fill([br.blob(cxp + 8, 600 + j * 30, 3, 3, k * 9 + j, 0.05, 10) for j in range(3)], col(90, 86, 90))  # 단추
        cv.fill([br.blob(cxp, 434, 8, 8, k, 0.05, 16)], col(150, 120, 70))
    for i in range(7):  # 검은 구두 줄
        sx = 4130 + i * 52
        for d_ in (0, 22):
            sh = [(sx + d_, FLOOR + 4), (sx + d_ + 2, FLOOR - 12), (sx + d_ + 12, FLOOR - 16), (sx + d_ + 22, FLOOR - 6), (sx + d_ + 26, FLOOR + 4)]
            cv.fill([sh], lambda xx, yy, a: mix(col(24, 20, 22), col(110, 100, 100), smooth(FLOOR - 8, FLOOR - 16, yy)[..., None] * 0.6))
    cv.fill([rrect(4470, 700, 4520, FLOOR, 6)], flat_fill(col(110, 120, 96), 4470, 4520, 700, FLOOR, 0.3, 0.3))
    cv.fill([br.tapered([(4482, 700), (4472, 600)], 5, 3), br.tapered([(4506, 700), (4512, 620)], 4, 3)], dark)
    # 열린 현관문: 문틀 안은 뚫어 마당(뒤 층)이 보인다. 바깥 빛이 바닥으로 쏟아진다.
    dx0, dx1 = YARD_X - 170, YARD_X - 20
    jamb = [rrect(dx0 - 24, 236, dx0, FLOOR, 2), rrect(dx1, 236, dx1 + 24, FLOOR, 2), rrect(dx0 - 24, 216, dx1 + 24, 240, 2)]
    cv.fill(jamb, wood_fill(col(96, 62, 40), dx0 - 24, dx1 + 24, 216, FLOOR, 192, 0.1, 0.2, 0.4))
    leaf_door = [(dx0 - 140, 270), (dx0 - 26, 244), (dx0 - 26, FLOOR), (dx0 - 140, FLOOR - 14)]
    cv.fill([leaf_door], wood_fill(col(46, 84, 70), dx0 - 140, dx0 - 26, 244, FLOOR, 193, 0.12, 0.25, 0.2, True))   # 초록 칠한 문
    cv.fill([[(dx0 - 128, 300), (dx0 - 40, 284), (dx0 - 40, 420), (dx0 - 128, 432)]], col(214, 220, 214), 0.75)
    cv.fill([br.blob(dx0 - 50, 560, 7, 7, 5, 0.02, 16)], col(214, 180, 96))
    hole = [(dx0, 240), (dx1, 240), (dx1, FLOOR + 4), (dx0, FLOOR + 4)]
    m = cv.mask([hole])
    if m is not None:
        x0_, y0_, a_ = m
        cv.p[y0_:y0_ + a_.shape[0], x0_:x0_ + a_.shape[1]] *= (1 - a_)[..., None]
    cv.fill([[(dx0, 250), (dx1, 250), (dx1 + 320, FLOOR + 40), (dx0 + 40, FLOOR + 40)]], LIGHT_HOT, 0.2, blur=30)
    # 첫 방 왼쪽 끝 벽 단면
    cv.fill([rrect(-40, -20, 24, FLOOR + 4, 2)], wood_fill(col(88, 60, 42), -40, 24, -20, FLOOR, 199, 0.1, 0.1, 0.2, True))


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
    if not wide:  # 등받이: 오래 기대 앉아 꺼진 자리와 단추 줄
        cv.fill([br.blob(x - 6, 636, 46, 40, seed + 7, 0.25)], base * 0.78, 0.45, blur=10)
        cv.fill([br.tapered([(x - 46, 590), (x - 30, 632), (x - 34, 690)], 3, 2)], mix(base, LIGHT_HOT, 0.5), 0.45, blur=2)
        cv.fill([br.blob(x - 40 + k * 26, 600 + (k % 2) * 4, 3, 3, seed + k, 0.05, 10) for k in range(4)], base * 0.55, 0.8)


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


def clock(cv: br.Canvas, x):
    body = rrect(x - 40, 420, x + 40, FLOOR, 4)
    floor_shadow(cv, x - 40, x + 40)
    wall_shadow(cv, [body], 26, 10, 0.3, 14)
    cv.fill([body], wood_fill(col(110, 70, 44), x - 40, x + 40, 420, FLOOR, 70, 0.12, 0.25, 0.4, True))
    cv.fill([[(x - 46, 420), (x, 384), (x + 46, 420)]], wood_fill(col(96, 62, 40), x - 46, x + 46, 384, 420, 71, 0.1, 0.1, 0.5))
    cv.fill([br.blob(x, 462, 28, 28, 72, 0.01, 40)], col(240, 230, 204))
    cv.fill([br.tapered([(x, 462), (x + 2, 444)], 3, 1.5), br.tapered([(x, 462), (x + 14, 466)], 3, 1.5)], col(40, 30, 26))
    cv.fill([rrect(x - 22, 510, x + 22, 720, 3)], col(60, 38, 28))
    # 추는 따로 된 그림(sprite_house_pendulum.png)이라 장소 씬 Fx_Pendulum(Swing)이 흔든다(#163).
    cv.fill([br.blob(x, 516, 4, 4, 74, 0.01, 12)], col(160, 130, 70))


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
    while y < FLOOR:   # 막돌: 줄 높이도 돌 크기·모양도 제각각, 가끔 큰 돌이 두 줄을 차지한다
        rh = rng.uniform(18, 36)
        x = x0 - rng.uniform(0, 30)
        while x < w + 20:
            sw_ = rng.uniform(24, 70) * (1.5 if rng.random() < 0.12 else 1.0)
            sh_ = rh * rng.uniform(0.7, 1.0)
            cy_ = y + rh / 2 + rng.uniform(-3, 3)
            stones.append((br.blob(x + sw_ / 2, cy_, sw_ / 2 - 2, sh_ / 2 - 1.5, rng.randint(0, 9999), rng.uniform(0.16, 0.32), 24), rng.randrange(4), cy_, sh_))
            x += sw_ + rng.uniform(1, 4)
        y += rh + rng.uniform(1, 3)
        row += 1
    cv.fill([[(x0 - 10, wall_y), (w + 20, wall_y), (w + 20, FLOOR), (x0 - 10, FLOOR)]], col(80, 72, 66))
    tones = [col(160, 148, 130), col(182, 170, 150), col(146, 140, 132), col(176, 156, 128)]
    for ti, tone in enumerate(tones):
        def stone(xx, yy, a, tone=tone, ti=ti):
            n = br.noise2(xx, yy, 9, 9, 81 + ti, 3)
            c = tone * (0.84 + 0.3 * n)[..., None]
            moss = smooth(0.62, 0.78, br.noise2(xx, yy, 26, 14, 88, 2)) * smooth(wall_y + 40, FLOOR, yy)
            c = mix(c, col(110, 116, 70), (moss * 0.45)[..., None])
            return c * (1 - 0.32 * smooth(wall_y, FLOOR, yy))[..., None]
        cv.fill([s_ for s_, t_, _, _ in stones if t_ == ti], stone)
    tops = [[(px, py) for px, py in s_ if py < cy_ - sh_ * 0.2] for s_, _, cy_, sh_ in stones]
    cv.fill([t_ for t_ in tops if len(t_) >= 3], LIGHT, 0.18, blur=3)   # 돌 윗면 빛
    cv.fill([rrect(x0 - 16, wall_y - 16, w + 20, wall_y + 6, 6)], flat_fill(col(196, 186, 168), x0, w, wall_y - 16, wall_y + 6, 0.3, 0.1))
    ivy = []
    for _ in range(45):   # 담쟁이는 담 아랫도리에서 올라온다
        sx = rng.gauss(x0 + 500, 260)
        sy = min(FLOOR - 6, FLOOR - 20 - abs(rng.gauss(0, 60)))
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
    # 잎 덩어리 넷: 낱잎 무리가 겹친 들쭉날쭉한 덩어리. 왼쪽 위(해 쪽)는 밝은 황록, 오른쪽 아래는 짙은 올리브.
    masses = [(tx - 150, 360, 150, 110), (tx + 40, 280, 170, 120), (tx + 190, 380, 130, 100), (tx - 20, 420, 160, 80)]
    for mi, (mx, my, mrx, mry) in enumerate(masses):
        parts = []
        for _ in range(26):
            ang = rng.uniform(0, math.tau)
            rr = math.sqrt(rng.random())
            px, py = mx + math.cos(ang) * mrx * rr * 0.8, my + math.sin(ang) * mry * rr * 0.8
            parts.append(br.blob(px, py, rng.uniform(26, 50), rng.uniform(22, 40), rng.randint(0, 9999), 0.45, 36))
        bs = 300 + mi

        def cl(xx, yy, a, mx=mx, my=my, mrx=mrx, mry=mry, bs=bs):
            n = br.noise2(xx, yy, 12, 10, bs, 3)
            u = (xx - mx) / mrx + (yy - my) / mry
            c = mix(col(196, 186, 92), col(92, 96, 44), smooth(-1.0, 0.9, u)[..., None])
            c = c * (0.86 + 0.26 * n)[..., None]
            c = mix(c, col(210, 136, 60), (smooth(0.64, 0.82, br.noise2(xx, yy, 30, 26, bs + 1, 2)) * 0.45)[..., None])
            return c
        cv.fill(parts, cl)
        dk, lt = [], []
        for _ in range(int(mrx * 1.6)):
            ang = rng.uniform(0, math.tau)
            rr = math.sqrt(rng.random()) * 1.05
            px, py = mx + math.cos(ang) * mrx * rr, my + math.sin(ang) * mry * rr
            lf = br.leaf(px, py, rng.uniform(10, 18), rng.uniform(0, math.tau), 0.5)
            ((px - mx) / mrx + (py - my) / mry < -0.2 and rng.random() < 0.85 and lt.append(lf)) or dk.append(lf)
        cv.fill(dk, col(84, 88, 40), 0.55)
        cv.fill(lt, col(232, 214, 124), 0.6)
    # 잎 사이로 하늘이 비치는 구멍(뒤 층이 보인다)과 그 구멍을 지나는 가는 가지
    holes = []
    for _ in range(14):
        hx, hy = tx + rng.uniform(-220, 260), rng.uniform(250, 440)
        holes.append(br.blob(hx, hy, rng.uniform(8, 20), rng.uniform(6, 14), rng.randint(0, 9999), 0.4, 20))
    m = cv.mask(holes, blur=1.5)
    if m is not None:
        x0_, y0_, a_ = m
        cv.p[y0_:y0_ + a_.shape[0], x0_:x0_ + a_.shape[1]] *= (1 - a_)[..., None]
    twigs = [br.tapered([(tx + 6, 470), (tx + math.cos(t_) * 150, 400 + math.sin(t_) * 120)], 7, 2) for t_ in (-2.6, -1.9, -1.2, -0.5)]
    cv.fill(twigs, bark)
    # 사과: 크기가 섞이고, 몇은 잎에 반쯤 가렸고, 해 쪽에 작은 빛 점
    apples = [(tx + 60, 410, 13)]
    for _ in range(16):
        ang, r = rng.uniform(math.pi * 0.95, math.tau * 1.05), rng.uniform(60, 240)
        apples.append((tx + math.cos(ang) * r, 400 + math.sin(ang) * r * 0.55, rng.uniform(8, 15)))
    cv.fill([br.blob(ax_, ay_, ar, ar * 0.95, int(ax_), 0.08, 24) for ax_, ay_, ar in apples],
            lambda xx, yy, a: mix(col(140, 30, 28), col(214, 64, 44), smooth(0.35, 0.7, br.noise2(xx, yy, 8, 8, 85, 2))[..., None]))
    cv.fill([br.blob(ax_ - ar * 0.35, ay_ - ar * 0.35, ar * 0.18, ar * 0.14, int(ax_) + 1, 0.05, 10) for ax_, ay_, ar in apples], col(255, 190, 160), 0.85)
    cover = [br.leaf(ax_ + rng.uniform(-6, 6), ay_ - rng.uniform(2, 8), rng.uniform(12, 18), rng.uniform(0, math.tau), 0.5)
             for ax_, ay_, ar in apples[1:] if rng.random() < 0.45]
    cv.fill(cover, col(110, 112, 50), 0.9)
    # 나무 대문(막는 벽 Gate_1-6 5300): 문짝은 닫혀 있다가 지도를 얻으면 열린 것처럼 보이게 하지는 않는다(게임이 막는다)
    gx = 5300.0
    posts = [rrect(gx - 6, 440, gx + 18, FLOOR, 3), rrect(gx + 230, 440, gx + 254, FLOOR, 3)]
    caps = [[(gx - 10, 440), (gx + 6, 418), (gx + 22, 440)], [(gx + 226, 440), (gx + 242, 418), (gx + 258, 440)]]
    beam = [rrect(gx - 26, 452, gx + 274, 468, 3)]
    cv.fill(posts + caps + beam, wood_fill(col(88, 58, 38), gx - 26, gx + 274, 418, FLOOR, 90, 0.12, 0.25, 0.4, True))
    door = [(gx + 22, 500), (gx + 100, 520), (gx + 100, FLOOR), (gx + 22, FLOOR)]
    cv.fill([door], wood_fill(col(150, 108, 68), gx + 22, gx + 100, 500, FLOOR, 91, 0.2, 0.3, 0.3, True))
    cv.fill([br.tapered([(gx + 40 + k * 22, 506 + k * 6), (gx + 40 + k * 22, FLOOR)], 3, 3) for k in range(3)], col(110, 76, 46))


# ---------------------------------------------------------------- 작은 소품(#163)
# 하윤이 지나가는 자리마다 사람이 살던 흔적: 창턱 제라늄, 뜨개 바구니, 벽 달력, 식탁 찻잔, 고양이 그릇,
# 서재 바닥의 책 더미, 마당 물뿌리개·모이 그릇, 처마 밑 빨랫줄. 움직이는 것(빨래·시계 추·떨어지는 잎·나비)은
# 장소 씬 Fx_* 가 맡고, 여기서는 매다는 줄과 그 자리만 그린다.

LAUNDRY = [YARD_X + 104.0, YARD_X + 168.0, YARD_X + 222.0]   # 빨래 가운데 x(셔츠·행주·양말) — 장소 씬 Fx_Laundry* 와 같은 자리
LINE_A = (YARD_X + 64.0, 232.0)    # 바깥벽 고리
LINE_B = (YARD_X + 262.0, 166.0)   # 처마 밑판 고리
LINE_SAG = 14.0


def line_y(x: float) -> float:
    """빨랫줄 높이(처진 줄)."""
    t = (x - LINE_A[0]) / (LINE_B[0] - LINE_A[0])
    return LINE_A[1] + (LINE_B[1] - LINE_A[1]) * t + LINE_SAG * 4 * t * (1 - t)


def paint_details(cv: br.Canvas, rng, mk):
    dark = col(64, 42, 32)
    # --- 거실 큰 창턱: 빨간 제라늄 화분(햇빛 속)
    wx0, wy0, wx1, wy1 = WINDOWS[0]
    px = wx1 - 70
    pot = [(px - 22, wy1 - 2), (px + 22, wy1 - 2), (px + 27, wy1 - 34), (px - 27, wy1 - 34)]
    cv.fill([pot], lambda xx, yy, a: mix(col(150, 74, 50), col(214, 120, 80), smooth(px + 20, px - 24, xx)[..., None]))
    cv.fill([rrect(px - 30, wy1 - 40, px + 30, wy1 - 32, 2)], col(196, 104, 70))
    lv = [br.leaf(px + rng.uniform(-30, 30), wy1 - 42 - rng.uniform(0, 26), rng.uniform(14, 20),
                  math.radians(rng.uniform(190, 350)), 0.7) for _ in range(12)]
    cv.fill(lv, lambda xx, yy, a: mix(col(130, 160, 70), col(70, 104, 50), smooth(wy1 - 70, wy1 - 40, yy)[..., None]))
    fl = [br.blob(px + rng.uniform(-20, 20), wy1 - 66 - rng.uniform(0, 20), 7, 6, rng.randint(0, 999), 0.25, 14) for _ in range(7)]
    cv.fill(fl, col(214, 52, 46))
    cv.fill([br.blob(px - 6 + k * 6, wy1 - 72, 3, 3, k, 0.1, 10) for k in range(3)], col(255, 140, 110), 0.8)
    # --- 안락의자 옆 뜨개 바구니(털실 뭉치·바늘·풀린 실)
    bx = 640.0
    floor_shadow(cv, bx - 40, bx + 40, 0.35, 10)

    def weave(xx, yy, a):
        w = (np.sin(xx / 4.0 + np.floor(yy / 7.0) * 1.6) * 0.5 + 0.5)
        c = mix(col(150, 104, 56), col(204, 160, 96), w[..., None] * 0.6)
        return c * (0.75 + 0.3 * smooth(bx + 30, bx - 30, xx))[..., None]
    cv.fill([br.blob(bx - 14, FLOOR - 50, 18, 16, 3, 0.08, 24)], col(176, 70, 76))     # 털실 뭉치(장미색)
    cv.fill([br.blob(bx + 12, FLOOR - 48, 15, 14, 4, 0.08, 24)], col(110, 140, 170))   # 털실 뭉치(하늘색)
    cv.fill([br.tapered([(bx + 4, FLOOR - 52), (bx + 30, FLOOR - 98)], 3, 2), br.tapered([(bx + 12, FLOOR - 50), (bx + 44, FLOOR - 90)], 3, 2)],
            col(196, 168, 120))                                                     # 뜨개바늘
    cv.fill([[(bx - 40, FLOOR - 40), (bx + 40, FLOOR - 40), (bx + 32, FLOOR), (bx - 32, FLOOR)]], weave)
    cv.fill([rrect(bx - 42, FLOOR - 44, bx + 42, FLOOR - 38, 2)], col(130, 90, 50))
    cv.fill([br.tapered([(bx - 30, FLOOR - 30), (bx - 52, FLOOR - 6), (bx - 90, FLOOR - 2)], 2.2, 1.5)], col(176, 70, 76), 0.9)  # 풀린 실
    # --- 소파 위 벽: 한 장씩 뜯는 달력(어느 날짜에 동그라미)
    cx0, cy0 = 1990.0, 340.0
    wall_shadow(cv, [rrect(cx0, cy0, cx0 + 84, cy0 + 112, 2)], 10, 8, 0.3, 6)
    cv.fill([rrect(cx0, cy0, cx0 + 84, cy0 + 112, 2)], col(240, 234, 220))
    cv.fill([rrect(cx0, cy0, cx0 + 84, cy0 + 26, 2)], col(176, 60, 52))
    cv.fill([br.blob(cx0 + 42, cy0 - 2, 4, 4, 5, 0.05, 12)], dark)
    grid = []
    for r_ in range(4):
        for c_ in range(5):
            gx, gy = cx0 + 10 + c_ * 15, cy0 + 40 + r_ * 17
            grid.append(rrect(gx, gy, gx + 8, gy + 5, 1))
    cv.fill(grid, col(120, 110, 104), 0.7)
    ring = [(cx0 + 58 + math.cos(k / 17 * math.tau * 1.1) * 10, cy0 + 76 + math.sin(k / 17 * math.tau * 1.1) * 8) for k in range(18)]
    cv.fill([br.tapered(ring, 2, 1.5)], col(200, 40, 40), 0.85)
    # --- 식탁: 찻잔(김이 오른다)과 찻주전자(백합 옆)
    tx = 2800.0
    cxp = tx - 64.0
    cv.fill([br.blob(cxp, 673, 22, 4, 6, 0.05, 20)], col(236, 232, 224))          # 받침
    cv.fill([[(cxp - 12, 672), (cxp + 12, 672), (cxp + 14, 654), (cxp - 14, 654)]],
            lambda xx, yy, a: mix(col(214, 220, 226), col(252, 252, 250), smooth(cxp + 10, cxp - 12, xx)[..., None]))
    cv.fill([br.tapered([(cxp + 13, 658), (cxp + 22, 662), (cxp + 13, 668)], 3, 2)], col(220, 224, 228))
    cv.fill([br.blob(cxp, 655, 13, 3, 7, 0.03, 16)], col(150, 96, 60))           # 식은 차
    tp = tx + 66.0
    body = br.blob(tp, 650, 24, 20, 8, 0.04, 40, flat_bottom=672)
    cv.fill([br.tapered([(tp - 20, 654), (tp - 38, 638), (tp - 46, 630)], 6, 3)], col(120, 158, 176))
    cv.fill([br.tapered([(tp + 20, 640), (tp + 34, 648), (tp + 20, 662)], 4, 3)], col(100, 140, 160))
    cv.fill([body], lambda xx, yy, a: mix(col(110, 150, 170), col(196, 220, 230), smooth(tp + 18, tp - 22, xx)[..., None]))
    cv.fill([br.blob(tp, 630, 10, 4, 9, 0.05, 16), br.blob(tp, 624, 4, 4, 10, 0.05, 12)], col(90, 128, 150))
    # --- 식당 구석: 빈 고양이 그릇 둘
    gx = 2925.0
    for k, c in enumerate((col(70, 110, 150), col(200, 120, 70))):
        bxk = gx + k * 34
        cv.fill([br.blob(bxk, FLOOR - 2, 18, 5, 20 + k, 0.03, 20)], col(30, 20, 18), 0.35, blur=3)
        cv.fill([[(bxk - 16, FLOOR - 2), (bxk + 16, FLOOR - 2), (bxk + 12, FLOOR - 14), (bxk - 12, FLOOR - 14)]],
                lambda xx, yy, a, c=c, b=bxk: mix(c * 0.7, c, smooth(b + 12, b - 12, xx)[..., None]))
        cv.fill([br.blob(bxk, FLOOR - 14, 12, 3, 22 + k, 0.03, 16)], c * 0.45)
    # --- 서재: 책장 앞 바닥에 쌓인 책, 책상 위 돋보기
    sx = 3085.0
    cols_ = [col(140, 60, 50), col(60, 90, 110), col(160, 130, 70), col(80, 110, 70), col(120, 80, 110)]
    floor_shadow(cv, sx - 44, sx + 44, 0.35, 10)
    yb = FLOOR
    for k in range(5):
        h = rng.uniform(10, 16)
        wv = rng.uniform(64, 84)
        off = rng.uniform(-8, 8)
        x0_, x1_ = sx - wv / 2 + off, sx + wv / 2 + off
        cv.fill([rrect(x0_, yb - h, x1_, yb, 2)], wood_fill(cols_[k], x0_, x1_, yb - h, yb, 300 + k, 0.03, 0.3, 0.5))
        cv.fill([rrect(x1_ - 6, yb - h + 2, x1_ - 1, yb - 2, 1)], col(236, 226, 204), 0.8)   # 종이 단면
        yb -= h
    dx = mk("1-4", 3320) - 40 + 60
    cv.fill([br.tapered([(dx - 8, 634), (dx + 18, 624)], 3, 3)], col(60, 44, 34))
    cv.fill([br.blob(dx - 18, 628, 11, 8, 30, 0.02, 24)], col(214, 230, 236), 0.6)
    ring = [(dx - 18 + math.cos(k / 16 * math.tau) * 11, 628 + math.sin(k / 16 * math.tau) * 8) for k in range(17)]
    cv.fill([br.tapered(ring, 2, 2)], col(160, 126, 70))
    # --- 마당: 물뿌리개, 닭 모이 그릇과 흩어진 낟알
    wx = YARD_X + 196.0
    cv.fill([br.blob(wx, FLOOR + 2, 30, 5, 40, 0.05, 20)], col(60, 40, 30), 0.3, blur=4)
    cv.fill([br.tapered([(wx + 14, FLOOR - 16), (wx + 40, FLOOR - 42), (wx + 52, FLOOR - 50)], 7, 4)], col(120, 150, 138))
    cv.fill([br.blob(wx + 54, FLOOR - 52, 7, 4, 41, 0.05, 14)], col(140, 170, 156))
    cv.fill([[(wx - 20, FLOOR), (wx + 20, FLOOR), (wx + 18, FLOOR - 40), (wx - 18, FLOOR - 40)]],
            lambda xx, yy, a: mix(col(90, 120, 110), col(176, 200, 184), smooth(wx + 16, wx - 20, xx)[..., None]))
    cv.fill([br.tapered([(wx - 16, FLOOR - 38), (wx - 2, FLOOR - 64), (wx + 16, FLOOR - 38)], 3, 3)], col(80, 104, 96))
    fx_ = 5222.0
    cv.fill([br.blob(fx_, FLOOR + 3, 26, 5, 42, 0.05, 20)], col(60, 40, 30), 0.3, blur=4)
    cv.fill([[(fx_ - 24, FLOOR), (fx_ + 24, FLOOR), (fx_ + 20, FLOOR - 12), (fx_ - 20, FLOOR - 12)]], col(150, 144, 134))
    cv.fill([br.blob(fx_, FLOOR - 12, 20, 4, 43, 0.03, 18)], col(214, 180, 96))
    grains = [br.blob(fx_ + rng.gauss(0, 40), FLOOR + rng.uniform(2, 24), 2, 1.3, rng.randint(0, 999), 0.05, 8) for _ in range(26)]
    cv.fill(grains, col(232, 200, 120), 0.9)
    # --- 처마 밑 빨랫줄(빨래는 Fx_Laundry*가 매달려 흔들린다)
    pts = [(LINE_A[0] + (LINE_B[0] - LINE_A[0]) * k / 20, line_y(LINE_A[0] + (LINE_B[0] - LINE_A[0]) * k / 20)) for k in range(21)]
    cv.fill([br.tapered(pts, 2.2, 2.2)], col(230, 220, 200))
    cv.fill([br.blob(*LINE_A, 4, 4, 44, 0.05, 12), br.blob(*LINE_B, 4, 4, 45, 0.05, 12)], dark)


def _save_sprite(cv: br.Canvas, w: int, h: int, name: str) -> None:
    out = pa.OUT_DIR / "house"
    out.mkdir(parents=True, exist_ok=True)
    cv.image(grain=0).crop((0, 0, w, h)).save(out / f"sprite_house_{name}.png", optimize=True)


def _sprites() -> None:
    """흔들리는 것들(#163): 위 가운데가 매단 점. 장소 씬 Fx_* (Swing) 아래 Sprite2D(offset = (-폭/2, 0))."""
    # 괘종시계 추: 막대 + 놋쇠 원판(해 쪽 테)
    cv = br.Canvas(40, "pendulum")
    cv.fill([br.tapered([(20, 2), (20, 140)], 3, 3)], col(196, 160, 86))
    cv.fill([br.blob(20, 150, 14, 14, 1, 0.01, 32)], lambda xx, yy, a: mix(col(170, 130, 60), col(250, 214, 130), smooth(30, 10, xx)[..., None]))
    cv.fill([br.blob(16, 146, 4, 4, 2, 0.01, 12)], col(255, 240, 190), 0.8)
    _save_sprite(cv, 40, 170, "pendulum")
    # 빨래: 아이 셔츠(흰, 빨래집게 둘), 행주(파란 체크), 양말 한 켤레(빨강)
    peg = col(196, 156, 100)
    cv = br.Canvas(70, "shirt")
    shirt = [(16, 4), (54, 4), (68, 20), (58, 30), (52, 24), (52, 82), (18, 82), (18, 24), (12, 30), (2, 20)]
    cv.fill([shirt], lambda xx, yy, a: mix(col(206, 206, 200), col(250, 248, 240), smooth(60, 10, xx)[..., None]) * (1 - 0.15 * smooth(20, 82, yy))[..., None])
    cv.fill([[(28, 4), (35, 14), (42, 4)]], col(180, 180, 176))
    cv.fill([rrect(18, 0, 22, 12, 1), rrect(48, 0, 52, 12, 1)], peg)
    _save_sprite(cv, 70, 86, "shirt")
    cv = br.Canvas(56, "towel")

    def check(xx, yy, a):
        g = ((np.floor(xx / 9) + np.floor(yy / 9)) % 2)[..., None]
        c = mix(col(232, 236, 240), col(120, 150, 196), g * 0.8)
        return c * (0.85 + 0.2 * smooth(50, 6, xx))[..., None]
    cv.fill([[(2, 4), (54, 4), (52, 70), (4, 72)]], check)
    cv.fill([rrect(3, 62, 53, 70, 1)], col(200, 70, 60), 0.6)
    cv.fill([rrect(8, 0, 12, 12, 1), rrect(44, 0, 48, 12, 1)], peg)
    _save_sprite(cv, 56, 76, "towel")
    cv = br.Canvas(44, "socks")
    for ox in (2, 22):
        sock = [(ox, 4), (ox + 14, 4), (ox + 14, 34), (ox + 20, 40), (ox + 16, 50), (ox + 4, 46), (ox, 36)]
        cv.fill([sock], lambda xx, yy, a, ox=ox: mix(col(170, 50, 46), col(220, 80, 66), smooth(ox + 14, ox, xx)[..., None]))
        cv.fill([rrect(ox, 4, ox + 14, 10, 1)], col(240, 230, 214))
        cv.fill([rrect(ox + 5, 0, ox + 9, 12, 1)], peg)
    _save_sprite(cv, 44, 54, "socks")
