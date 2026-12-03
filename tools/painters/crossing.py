"""7-6 강 위 구간 (#157에서 새로 그림 — docs/design.md "배경 화풍 기준", 붓 _brush.py).

느낄 것: 시간을 알 수 없는 하얀 빛 속을 배가 저절로 흘러간다. 무섭지 않고 고요하다. 끝(오른쪽)에 빛이 있다.
배가 흘러가는 동안(카메라 x 약 1080 → 6480) 오른쪽 지평선의 빛이 천천히 화면 안으로 들어온다.
명암 세 단: 하늘·강 건너는 흰 금빛(가장 밝다), 강물은 옅은 은회색(중간 — 배 그림자와 물에 비친 셋이 읽히게),
배 바로 아래 물과 맨 앞 물안개 속 수련은 조금 더 짙다.
시선 한 곳: 강 건너 안개(y 196~650) — boat_ride.gd가 지나온 장소 다섯의 mid 그림을 바래게 비춘다(아래 끝 y 650).
그래서 그 자리는 밝고 조용하게 비워 두고, 강 건너 둑은 y 650 아래로 아주 낮게만 그린다.

게임과 맞춘 것: 배는 y 810 물 위를 지나간다. 물에 비친 셋·배는 코드가 그린다(배 아래 물이 너무 밝으면 안 보인다).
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

LIGHT = col(255, 236, 196)       # 끝의 빛(옅은 금빛)
LIGHT_HOT = col(255, 250, 236)
HAZE = col(246, 242, 232)        # 흰 안개
WATER_FAR = col(222, 222, 222)
WATER_NEAR = col(150, 162, 178)  # 배 아래 물(은회색 푸름)
SUN_WORLD = 6400.0
# 물 위에 떠 가는 작은 등불(세계 x, 물 위 y, 크기). 배(1100 → 약 6500)가 지나가며 하나씩 만난다. Fx_FloatLight*가 깜빡인다.
FLOAT_LIGHTS = [(2350.0, 842.0, 1.3), (3980.0, 838.0, 1.1), (5520.0, 846.0, 1.4), (7050.0, 840.0, 1.2)]               # 빛이 화면 가운데 오른쪽에 들어오는 때의 카메라 x


def lx(world_x: float, layer: str) -> float:
    return pa.layer_x(world_x, layer)


def gauss(x, c, w):
    return np.exp(-((x - c) / w) ** 2)


def water_f(top: float, sun_x: float, seed: int, far=WATER_FAR, near=WATER_NEAR, path_w: float = 420, glint: float = 1.0):
    """물: 먼 쪽은 하늘처럼 희고 가까울수록 은회색. 빛 쪽(오른쪽)으로 금빛 길이 놓이고 가로 물결 결에 부서진다."""

    def f(xx, yy, a):
        t = smooth(top, H, yy)
        c = mix(far, near, (t ** 0.8)[..., None])
        c = c * (0.95 + 0.08 * br.noise2(xx, yy, 300, 3 + t * 8, seed, 3))[..., None]
        warm = smooth(sun_x - 3000, sun_x, xx) * 0.25 + gauss(xx, sun_x, path_w * (0.6 + t)) * 0.5
        c = mix(c, LIGHT, (warm * (1 - 0.4 * t))[..., None])
        sp = smooth(0.6, 0.8, br.noise2(xx, yy, 80 + t * 120, 2 + t * 4, seed + 5, 2))
        c = mix(c, LIGHT_HOT, (sp * (0.25 + gauss(xx, sun_x, path_w * (0.7 + t)) * 0.7) * glint)[..., None])
        return c

    return f


def mist(cv: br.Canvas, rng, x0, x1, y, h, n, color, alpha, blur=20):
    for _ in range(n):
        cx = rng.uniform(x0, x1)
        cv.fill([br.blob(cx, y + rng.uniform(-h * 0.3, h * 0.3), rng.uniform(220, 560), h * rng.uniform(0.18, 0.35),
                         rng.randint(0, 9999), 0.35)], color, alpha * rng.uniform(0.5, 1.0), blur=blur)


def lily_pad(cv: br.Canvas, rng, x: float, y: float, r: float, pad, rim, flower: bool, blur: float = 0.0):
    """수련 잎: 한쪽이 갈라진 납작한 원(흔들린 외곽), 가끔 흰 꽃 한 송이(뾰족한 꽃잎)."""
    seed = rng.randint(0, 9999)
    pts = br.blob(x, y, r, r * 0.3, seed, 0.06, 40)
    notch = rng.uniform(0, math.tau)
    keep = [p for i, p in enumerate(pts) if abs(((i / len(pts)) * math.tau - notch + math.pi) % math.tau - math.pi) > 0.22]
    keep.insert(0, (x, y))

    def f(xx, yy, a):
        v = (yy - y) / (r * 0.3)
        return mix(pad, rim, smooth(-0.2, -1.0, v)[..., None] * 0.7)

    cv.fill([keep], f, blur=blur)
    if flower:
        fx, fy = x + rng.uniform(-r * 0.3, r * 0.2), y - r * 0.12
        s = r * 0.42
        petals = [br.leaf(fx, fy, s * rng.uniform(0.8, 1.0), ang, 0.38) for ang in np.linspace(-2.9, -0.25, 7)]
        cv.fill(petals, lambda X, Y, a: mix(col(232, 226, 220), col(255, 254, 250), smooth(fy, fy - s, Y)[..., None]), blur=blur)
        cv.fill([br.blob(fx, fy - s * 0.12, s * 0.16, s * 0.12, 3, 0.1)], col(246, 214, 120), blur=blur)


def paint(width: float, markers: dict[str, float]) -> dict[str, pa.Layer]:
    layers: dict[str, pa.Layer] = {}

    # ------------------------------------------------ 하늘: 위는 흰 회색, 지평선으로 갈수록 옅은 금빛. 오른쪽 낮은 빛.
    w = pa.layer_width(width, "sky")
    cv = br.Canvas(w, "sky")
    rng = br.rng_for("crossing", "sky")
    sx, sy = lx(SUN_WORLD, "sky") + 520, 600
    stops = [(0.0, col(190, 198, 214)), (0.3, col(218, 220, 226)), (0.52, col(238, 234, 226)), (0.6, col(250, 238, 214)), (1.0, col(240, 232, 216))]

    def sky_f(xx, yy, a):
        t = yy / H
        out = np.zeros(xx.shape + (3,), np.float32)
        for ch in range(3):
            out[:, :, ch] = np.interp(t, [s[0] for s in stops], [s[1][ch] for s in stops])
        d2 = (xx - sx) ** 2 + ((yy - sy) * 1.6) ** 2
        out = mix(out, col(255, 218, 160), (np.exp(-d2 / 1300 ** 2) * 0.5)[..., None])
        out = mix(out, col(255, 236, 196), (np.exp(-d2 / 520 ** 2) * 0.8)[..., None])
        out = mix(out, col(255, 255, 250), (np.exp(-d2 / 150 ** 2))[..., None])
        return out

    cv.fill([[(-10, -10), (w + 10, -10), (w + 10, H + 10), (-10, H + 10)]], sky_f)
    rays = []  # 빛에서 퍼지는 아주 옅은 빛살
    for k in range(11):
        a0 = math.radians(160 + k * 19 + rng.uniform(-5, 5))
        a1 = a0 + math.radians(rng.uniform(3, 7))
        ln = rng.uniform(1400, 2400)
        rays.append([(sx, sy), (sx + math.cos(a0) * ln, sy + math.sin(a0) * ln), (sx + math.cos(a1) * ln, sy + math.sin(a1) * ln)])
    cv.fill(rays, LIGHT_HOT, 0.16, blur=26)
    layers["sky"] = cv.layer(0.0, 1)

    # ------------------------------------------------ 지평선: 빛 속으로 사라지는 아주 먼 강 건너(낮고 옅게, 비친 장소 아래)
    w = pa.layer_width(width, "horizon")
    cv = br.Canvas(w, "horizon")
    rng = br.rng_for("crossing", "horizon")
    xs = np.arange(-20, w + 30, 8)
    ys = 640 + 6 * br.fbm1(xs, 11, 400, 3)
    hsx = lx(SUN_WORLD, "horizon") + 520

    def bank_f(xx, yy, a):
        c = mix(col(196, 198, 196), HAZE, 0.55)
        return mix(c, LIGHT_HOT, (gauss(xx, hsx, 900) * 0.8)[..., None])

    trees = []
    x = rng.uniform(20, 200)
    while x < w:
        y0 = float(np.interp(x, xs, ys))
        if rng.random() < 0.6:
            for _ in range(rng.randint(2, 4)):
                trees.append(br.blob(x + rng.uniform(-14, 14), y0 - rng.uniform(8, 16), rng.uniform(9, 18), rng.uniform(7, 13),
                                     rng.randint(0, 9999), 0.3, 28))
        else:
            hh = rng.uniform(30, 56)
            trees.append(br.blob(x, y0 - hh * 0.5, hh * 0.12, hh * 0.5, rng.randint(0, 9999), 0.15, 28, flat_bottom=y0 + 2))
        x += rng.uniform(50, 260)
    cv.fill([list(zip(xs.tolist(), ys.tolist())) + [(w + 30, H + 20), (-20, H + 20)]] + trees, bank_f)
    mist(cv, rng, 0, w, 640, 60, int(w / 160), HAZE, 0.8, blur=24)
    layers["horizon"] = cv.layer(2.6, 2)

    # ------------------------------------------------ 먼 물: 강 건너 아래 물안개 띠(가장 밝은 물)
    w = pa.layer_width(width, "far")
    cv = br.Canvas(w, "far")
    rng = br.rng_for("crossing", "far")
    fsx = lx(SUN_WORLD, "far") + 520
    cv.fill([[(-20, 650), (w + 20, 650), (w + 20, H + 20), (-20, H + 20)]], water_f(650, fsx, 21, far=col(238, 236, 230), near=col(206, 210, 214)))
    mist(cv, rng, 0, w, 662, 50, int(w / 140), HAZE, 0.75, blur=20)
    layers["far"] = cv.layer(1.6, 3)

    # ------------------------------------------------ 가운데 물: 빛 길과 물에 비친 구름, 낮게 흐르는 물안개
    w = pa.layer_width(width, "mid")
    cv = br.Canvas(w, "mid")
    rng = br.rng_for("crossing", "mid")
    msx = lx(SUN_WORLD, "mid") + 520
    cv.fill([[(-20, 690), (w + 20, 690), (w + 20, H + 20), (-20, H + 20)]],
            lambda X, Y, a: (water_f(690, msx, 31, far=col(236, 234, 228), near=col(178, 186, 198), path_w=520)(X, Y, a), smooth(690, 712, Y)))
    refl = []
    for _ in range(int(w / 420)):  # 물에 비친 구름: 가로로 길고 흐린 밝은 얼룩
        cx, cy = rng.uniform(0, w), rng.uniform(730, 820)
        refl.append(br.blob(cx, cy, rng.uniform(160, 380), rng.uniform(6, 14), rng.randint(0, 9999), 0.4, 48))
    cv.fill(refl, col(255, 252, 244), 0.45, blur=10)
    mist(cv, rng, 0, w, 712, 60, int(w / 170), HAZE, 0.55, blur=22)
    layers["mid"] = cv.layer(0.8, 4)

    # ------------------------------------------------ 가까운 물: 수련 잎 무리(드문드문, 배 길을 막지 않게 물 위에 떠 있다)
    w = pa.layer_width(width, "near")
    cv = br.Canvas(w, "near")
    rng = br.rng_for("crossing", "near")
    x = rng.uniform(200, 600)
    while x < w:
        for _ in range(rng.randint(2, 5)):
            lily_pad(cv, rng, x + rng.gauss(0, 80), rng.uniform(770, 800), rng.uniform(18, 34),
                     col(132, 160, 128), col(196, 214, 170), rng.random() < 0.35)
        x += rng.uniform(380, 900)
    layers["near"] = cv.layer(0.5, 5)

    # ------------------------------------------------ 배 아래 물: 조금 더 짙은 은회색(물에 비친 셋이 읽히게), 빛 길 반짝임, 흘러가는 흰 꽃잎
    w = pa.layer_width(width, "ground")
    cv = br.Canvas(w, "ground")
    rng = br.rng_for("crossing", "ground")
    gsx = SUN_WORLD + 520
    cv.fill([[(-20, 804), (w + 20, 804), (w + 20, H + 20), (-20, H + 20)]],
            lambda X, Y, a: (water_f(804, gsx, 41, far=col(212, 212, 210), near=col(128, 146, 172), path_w=700, glint=0.8)(X, Y, a), smooth(804, 840, Y)))
    swell = []  # 느린 너울: 가로로 긴 옅은 그늘 띠(물에 깊이를 준다)
    for _ in range(int(w / 140)):
        x0, y0 = rng.uniform(0, w), rng.uniform(860, H)
        ln = rng.uniform(200, 600) * (0.6 + (y0 - 860) / 220)
        swell.append(br.tapered([(x0, y0), (x0 + ln * 0.5, y0 + 2), (x0 + ln, y0)], 4 + (y0 - 860) / 30, 1))
    cv.fill(swell, col(108, 126, 154), 0.18, blur=2)
    petals = []
    for _ in range(int(w / 90)):
        px, py = rng.uniform(0, w), rng.uniform(850, H - 10)
        petals.append(br.leaf(px, py, rng.uniform(6, 12), rng.uniform(-0.4, 0.4), 0.4))
    cv.fill(petals, col(255, 252, 244), 0.85)
    lines = []
    for _ in range(int(w / 6)):  # 가로 물결 결
        x0, y0 = rng.uniform(0, w), rng.uniform(840, H)
        ln = rng.uniform(30, 160) * (0.5 + (y0 - 840) / 240)
        lines.append(br.tapered([(x0, y0), (x0 + ln * 0.5, y0 + rng.uniform(-1, 1)), (x0 + ln, y0)], 1.2 + (y0 - 840) / 100, 0.4))
    cv.fill(lines, col(240, 240, 244), 0.4)
    layers["ground"] = cv.layer(0.0, 6)

    # ------------------------------------------------ 물 위에 떠 가는 작은 등불(#163): 흰 꽃 모양 종이 등에 작은 불. 드문드문, 배와 떨어져.
    w = pa.layer_width(width, "props")
    cv = br.Canvas(w, "props")
    rng = br.rng_for("crossing", "props")
    for x, y, s in FLOAT_LIGHTS:
        cv.fill([br.blob(x, y + 26, 70 * s, 10 * s, int(x), 0.1)], LIGHT, 0.35, blur=10)        # 물에 비친 불빛
        cv.fill([br.tapered([(x, y + 6), (x + 2, y + 50)], 10 * s, 2)], LIGHT, 0.4, blur=4)
        cv.fill([br.blob(x, y - 10, 30 * s, 24 * s, int(x) + 1, 0.1)], LIGHT_HOT, 0.22, blur=14)  # 불빛 둘레
        petals = []
        for k in range(6):
            a = math.radians(-90 + (k - 2.5) * 30)
            petals.append(br.leaf(x + math.cos(a) * 4 * s, y + 2, 16 * s, a, 0.42))
        cv.fill([br.blob(x, y + 4, 22 * s, 5 * s, int(x) + 2, 0.1)], col(150, 168, 150), 0.9)       # 받침 잎
        cv.fill(petals, lambda X, Y, a, y=y: mix(col(214, 196, 176), col(252, 244, 230), smooth(y + 4, y - 14, Y)[..., None]))
        cv.fill([br.tapered([(x - 16 * s, y + 3), (x + 16 * s, y + 3)], 2, 2)], col(170, 150, 128), 0.6)
        cv.fill([br.leaf(x, y - 2, 9 * s, math.radians(-90), 0.45)], col(255, 214, 140))           # 불꽃
    layers["props"] = cv.layer(0.0, 7)

    # ------------------------------------------------ 앞: 물안개 속 흐린 큰 수련 잎과 흰 꽃(드문드문)
    w = pa.layer_width(width, "front")
    cv = br.Canvas(w, "front")
    rng = br.rng_for("crossing", "front")
    x = rng.uniform(700, 1400)
    while x < w:
        lily_pad(cv, rng, x, rng.uniform(1030, 1060), rng.uniform(70, 110), col(110, 140, 112), col(170, 196, 150),
                 rng.random() < 0.5, blur=3)
        x += rng.uniform(1600, 2800)
    mist(cv, rng, 0, w, H - 20, 140, int(w / 260), col(255, 255, 252), 0.55, blur=30)
    layers["front"] = cv.layer(0.0, 8)

    # ------------------------------------------------ 흐르는 띠(#158): 높은 구름(Fx_Clouds)과 물안개(Fx_Mist).
    # 구름 색은 이 하늘에서 뽑는다 — 위는 흰 회색, 아랫면은 끝의 빛을 받아 옅은 금빛. 지나온 장소가 비치는 자리(y 196~650)는
    # 비워 두려고 구름은 높이(y 200 위) 얇게만.
    cw = 4000
    cv = br.Canvas(cw, "fx_clouds")
    rng = br.rng_for("crossing", "clouds")

    def sky_at(y):
        t = y / H
        return np.array([np.interp(t, [q[0] for q in stops], [q[1][ch] for q in stops]) for ch in range(3)], np.float32)
    x = 200.0
    while x < cw - 200:
        cy = rng.uniform(110, 190)
        sc = sky_at(cy)
        br.cloud(cv, x, cy, rng.uniform(420, 760), rng.uniform(22, 36), rng.randint(0, 9999),
                 top=mix(sc, col(252, 252, 250), 0.55), bottom=mix(sc, col(255, 238, 210), 0.45),
                 rim=mix(sc, LIGHT_HOT, 0.7), sun_dx=1.0, alpha=0.6, soft=8.0, tails=3)
        x += rng.uniform(700, 1200)
    layers["fx_clouds"] = cv.layer(0.0, 11)

    mw = 3000
    cv = br.Canvas(mw, "fx_mist")
    rng = br.rng_for("crossing", "mist")
    blobs = []
    x = 0.0
    while x < mw:
        ww = rng.uniform(300, 700)
        blobs.append(br.blob(x + ww / 2, 718 + rng.uniform(-10, 10), ww * 0.6, rng.uniform(10, 20), rng.randint(0, 9999), 0.25))
        x += ww * rng.uniform(0.8, 1.5)
    cv.fill(br.wrapped(blobs, mw), HAZE, 0.55, blur=14)
    layers["fx_mist"] = cv.layer(0.0, 12)
    return layers
