"""6. 낡은 철교 (#157에서 새로 그림 — docs/design.md "배경 화풍 기준", 붓 tools/painters/_brush.py).

느낄 것: 사람이 만든 마지막 것 위를 걷는다. 해는 막 졌고, 가는 쪽(오른쪽) 지평선에만 노을 끝이 남았다.
빛은 그 노을 하나(따뜻한 역광) — 녹슨 철골의 오른쪽 가장자리와 안개가 그 빛을 받는다. 그늘은 남보라.
명암 세 단: 먼 강 건너와 안개는 밝은 보랏빛 노을, 강물과 건너편 둑은 중간, 철판·트러스와 맨 앞은 어둡다.
장면마다 시선 한 곳:
- 6-1 철교 위: 트러스가 앞으로 이어지다 안개에 녹는다(끝이 안 보인다).
- 6-2 끊긴 끝: 찢긴 철판과 늘어진 레일 아래로 빛나는 안개. 그 안개 속에 디딤돌(코드가 그린다), 건너편 강둑에 등불 하나.
- 6-3 강둑 길: 안개가 짙어지고 갈대와 풀만 남는다. 철교는 뒤로(왼쪽) 사라진다.

게임과 맞춘 것(바꾸면 장소 씬 부품도 같이):
- 끊긴 끝 break_x = 6-2 + 260 (3700). Gate_6-2(3660)가 그 앞을 막는다. 하늘이는 dog_start_x 3600에서 기다린다.
- 디딤돌: BridgeWhistle이 x 3725~4145, y 962~1040에 안개(Fog)와 함께 그린다. 여기는 그 아래 강물과 빛 번짐만.
- 강둑: 비탈이 (break_x + 260, 화면 아래)에서 (break_x + 540, 792)로 오르고 그 오른쪽이 땅(792). 하늘이가 뛰어오르는
  BridgeWhistle.bank_x 4300 = Look_6-3_Slope.to_x가 강둑 위다. 메아리(bank_x + 300 = 4600) 자리에 등불.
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

GLOW = col(255, 190, 150)       # 노을 끝(따뜻한 역광)
GLOW_HOT = col(255, 228, 196)
LAMP = col(255, 206, 130)
MIST = col(176, 160, 204)       # 보랏빛 안개(먼 층이 녹는 색)
MIST_WARM = col(226, 180, 186)  # 노을 쪽 안개
SHADE = col(30, 26, 50)
RUST = col(92, 56, 50)
RUST_LIT = col(214, 132, 92)

FOG = {"horizon": 0.8, "far": 0.6, "hills": 0.42, "mid": 0.26, "near": 0.14, "ground": 0.0, "props": 0.0, "front": 0.0}
SKY_GLOW_X = 0.68               # 하늘 층에서 노을 끝 자리(폭 비율)


def lx(world_x: float, layer: str) -> float:
    return pa.layer_x(world_x, layer)


def fogged(c, layer: str, xx=None, glow_x: float | None = None):
    """층의 안개에 묻는다. glow_x를 주면 그쪽에 가까울수록 안개가 노을빛이다."""
    f = FOG[layer]
    haze = MIST
    if xx is not None and glow_x is not None:
        t = smooth(1400, 0, np.abs(xx - glow_x))[..., None]
        haze = mix(MIST, MIST_WARM, t * 0.8)
    return mix(c, haze, f)


def mist_band(cv: br.Canvas, y: float, h: float, alpha: float, seed: int, color=None, x0=-200.0, x1=None):
    rng = br.rng_for("mist", seed)
    shapes = []
    x = x0
    end = cv.w + 200 if x1 is None else x1
    while x < end:
        w = rng.uniform(300, 900)
        shapes.append(br.blob(x + w / 2, y + rng.uniform(-h * 0.3, h * 0.3), w * 0.6, h * rng.uniform(0.4, 0.8), rng.randint(0, 9999), 0.2))
        x += w * rng.uniform(0.5, 0.9)
    cv.fill(shapes, MIST if color is None else color, alpha, blur=h * 0.5)


def fir(cv: br.Canvas, rng, x: float, base: float, h: float, color):
    polys = []
    tiers = 7
    for k in range(tiers):
        t0 = k / tiers
        y = base - h * (0.12 + t0 * 0.88)
        hw = h * 0.2 * (1 - t0) + 3
        polys.append([(x - hw, y + h * 0.1), (x - hw * 0.3, y + h * 0.02), (x, y - h * 0.06), (x + hw * 0.3, y + h * 0.02),
                      (x + hw, y + h * 0.1), (x + hw * 0.6, y + h * 0.12), (x - hw * 0.6, y + h * 0.12)])
    polys.append([(x - 2, base - h * 0.14), (x + 2, base - h * 0.14), (x + 2, base), (x - 2, base)])
    cv.fill(polys, color)


def lamp_glow(cv: br.Canvas, x: float, y: float, r: float, strength: float, seed: int):
    cv.fill([br.blob(x, y, r, r * 0.8, seed, 0.12, 48)], LAMP, strength * 0.35, blur=r * 0.45)
    cv.fill([br.blob(x, y, r * 0.3, r * 0.26, seed + 1, 0.1, 32)], LAMP, strength * 0.6, blur=r * 0.12)


def member(path, w0, w1=None):
    """철골 부재 하나: 손으로 그은 듯 살짝 흔들린 곧은 띠."""
    (xa, ya), (xb, yb) = path
    n = max(2, int(math.hypot(xb - xa, yb - ya) / 40))
    seed = int(xa * 7 + ya * 13) % 9973
    wob = br.fbm1(np.arange(n + 1) * 37.0, seed, 90, 2) * 1.6
    pts = [(xa + (xb - xa) * k / n + wob[k], ya + (yb - ya) * k / n) for k in range(n + 1)]
    return br.tapered(pts, w0, w0 if w1 is None else w1)


def paint(width: float, markers: dict[str, float]) -> dict[str, pa.Layer]:
    mk = markers.get
    layers: dict[str, pa.Layer] = {}
    break_x = mk("6-2", 3440) + 260
    bank_foot = break_x + 260
    bank_top = break_x + 540
    echo_x = 4600.0

    # ---------------------------------------------------------------- 하늘: 위는 밤, 오른쪽 지평선에 노을 끝
    w = pa.layer_width(width, "sky")
    cv = br.Canvas(w, "sky")
    rng = br.rng_for("bridge", "sky")
    gx = w * SKY_GLOW_X
    cv.gradient_rect(-10, -10, w + 10, H + 10, [
        (0.0, col(16, 16, 40)), (0.28, col(38, 34, 76)), (0.46, col(80, 62, 112)),
        (0.58, col(150, 108, 146)), (0.66, col(214, 150, 150)), (0.72, col(196, 148, 164)), (1.0, col(110, 96, 140)),
    ])
    cv.fill([br.blob(gx, 700, 1100, 300, 3, 0.1)], GLOW, 0.5, blur=180)
    cv.fill([br.blob(gx, 700, 420, 110, 4, 0.1)], GLOW_HOT, 0.55, blur=80)
    # 길게 누운 밤 구름: 몸은 어둡고 아랫단이 노을에 물든다
    for k in range(8):
        cx, cy = rng.uniform(0, w), rng.uniform(320, 560)
        cw, ch = rng.uniform(500, 1100), rng.uniform(18, 40)
        poly = br.blob(cx, cy, cw / 2, ch / 2, k + 10, 0.35, 90)
        near = float(np.clip(1 - abs(cx - gx) / 1300, 0, 1))

        def cf(xx, yy, a, cy=cy, ch=ch, near=near):
            v = smooth(cy - ch * 0.4, cy + ch * 0.6, yy)[..., None]
            c = mix(col(56, 46, 90), mix(col(130, 110, 170), GLOW, near), v * (0.4 + 0.5 * near))
            return c, 0.85
        cv.fill([poly], cf, blur=2.5)
    # 별: 위로 갈수록 많다. 달은 왼쪽 위, 작고 차게.
    stars = []
    for _ in range(170):
        x, y = rng.uniform(0, w), 10 + 440 * rng.random() ** 1.8
        r = rng.uniform(0.7, 1.7)
        stars.append(br.blob(x, y, r, r, rng.randint(0, 999), 0.05, 10))
    cv.fill(stars, col(230, 232, 252), 0.8)
    mx, my = w * 0.16, 200
    cv.fill([br.blob(mx, my, 160, 160, 5, 0.05)], col(160, 164, 214), 0.25, blur=60)
    cv.fill([br.blob(mx, my, 30, 30, 6, 0.03, 60)], col(238, 238, 250), 1.0, blur=0.8)
    cv.fill([br.blob(mx - 8, my - 6, 10, 9, 7, 0.1)], col(214, 216, 236), 0.7, blur=1.5)
    layers["sky"] = cv.layer(0.0, 1)

    # ---------------------------------------------------------------- 지평선: 노을빛 안개에 녹은 먼 산맥
    w = pa.layer_width(width, "horizon")
    cv = br.Canvas(w, "horizon")
    hgx = lx(5200, "horizon") + 200
    cv.fill([br.edge_band(-20, w + 20, 600, 60, 11, 420, 10, down=False)],
            lambda xx, yy, a: fogged(col(70, 60, 116), "horizon", xx, hgx))
    mist_band(cv, 660, 90, 0.55, 1, mix(MIST, MIST_WARM, 0.5))
    layers["horizon"] = cv.layer(2.2, 2)

    # ---------------------------------------------------------------- 먼 강 건너: 전나무 능선, 불 켜진 마을 둘
    w = pa.layer_width(width, "far")
    cv = br.Canvas(w, "far")
    rng = br.rng_for("bridge", "far")
    fgx = lx(5200, "far")
    body = lambda xx, yy, a: fogged(col(44, 38, 78), "far", xx, fgx)  # noqa: E731
    band = br.edge_band(-20, w + 20, 640, 34, 21, 300, 10, down=False)
    cv.fill([band], body)
    x = 0.0
    while x < w:
        if rng.random() < 0.75:
            fir(cv, rng, x, 650 + rng.uniform(-14, 14), rng.uniform(40, 90), fogged(col(40, 36, 74), "far"))
            x += rng.uniform(14, 40)
        else:
            x += rng.uniform(150, 420)
    for vx in (lx(1500, "far"), lx(5600, "far")):
        houses = []
        for k in range(7):
            hx = vx + k * 34 + rng.uniform(-6, 6)
            hh = rng.uniform(20, 34)
            houses.append([(hx, 648), (hx, 648 - hh), (hx + 13, 648 - hh - 14), (hx + 26, 648 - hh), (hx + 26, 648)])
        cv.fill(houses, fogged(col(40, 36, 70), "far"))
        lamp_glow(cv, vx + 120, 630, 150, 0.6, int(vx))
        wins = [br.blob(vx + rng.uniform(6, 230), 632 - rng.uniform(0, 14), 2.6, 3, rng.randint(0, 99), 0.05, 10) for _ in range(8)]
        cv.fill(wins, LAMP, 0.95)
    mist_band(cv, 690, 70, 0.5, 2)
    layers["far"] = cv.layer(1.2, 3)

    # ---------------------------------------------------------------- 가까운 강 건너: 버드나무 둑, 끊긴 철교 저편
    w = pa.layer_width(width, "hills")
    cv = br.Canvas(w, "hills")
    rng = br.rng_for("bridge", "hills")
    hgx2 = lx(5200, "hills")
    cv.fill([br.edge_band(-20, w + 20, 700, 14, 31, 220, 8, down=False)],
            lambda xx, yy, a: fogged(col(34, 30, 60), "hills", xx, hgx2))
    trees = []
    x = rng.uniform(40, 200)
    while x < w:
        r = rng.uniform(30, 60)
        trees.append(br.blob(x, 700 - r * 0.7, r, r * 0.8, rng.randint(0, 9999), 0.3, 56))
        trees.append(br.tapered([(x, 704), (x + rng.uniform(-4, 4), 700 - r * 0.6)], 7, 4))
        x += rng.uniform(110, 360)
    cv.fill(trees, lambda xx, yy, a: fogged(col(34, 30, 62), "hills", xx, hgx2))
    # 다리 저편: 강 건너에서 이어지던 철교의 남은 반쪽. 안개에 거의 지워졌다.
    b0, b1 = lx(break_x + 700, "hills"), lx(break_x + 2600, "hills")
    far_truss = [member([(b0, 470), (b1, 470)], 6)]
    xx_ = b0
    while xx_ < b1:
        far_truss.append(member([(xx_, 470), (xx_, 700)], 5))
        far_truss.append(member([(xx_, 470), (min(xx_ + 150, b1), 700)], 4))
        xx_ += 150
    far_truss.append(member([(b0, 660), (b1, 660)], 8))
    cv.fill(far_truss, lambda xx, yy, a: (mix(fogged(col(50, 40, 70), "hills"), MIST, smooth(b0 + 300, b1, xx)[..., None] * 0.85), 0.9))
    cv.fill([br.blob(b0 + 40, 560, 160, 140, 8, 0.2)], MIST_WARM, 0.35, blur=40)  # 끊긴 저쪽 끝을 감싼 안개
    house_x = lx(echo_x + 900, "hills")
    cv.fill([[(house_x, 704), (house_x, 664), (house_x + 30, 640), (house_x + 60, 664), (house_x + 60, 704)]], fogged(col(30, 26, 52), "hills"))
    lamp_glow(cv, house_x + 30, 676, 90, 0.7, 9)
    cv.fill([br.blob(house_x + 30, 676, 4, 5, 10, 0.05, 10)], LAMP, 1.0)
    mist_band(cv, 712, 60, 0.45, 3, mix(MIST, MIST_WARM, 0.3))
    layers["hills"] = cv.layer(0.6, 4)

    # ---------------------------------------------------------------- 강: 노을빛이 비친 물, 물에 녹는 안개
    w = pa.layer_width(width, "mid")
    cv = br.Canvas(w, "mid")
    rng = br.rng_for("bridge", "mid")
    mgx = lx(5200, "mid")

    def water(xx, yy, a):
        depth = smooth(712, 1000, yy)[..., None]
        c = mix(col(150, 122, 160), col(42, 40, 76), depth)
        streak = br.noise2(xx, yy, 260, 3, 51, 3)
        near_glow = smooth(900, 0, np.abs(xx - mgx))[..., None] * (1 - depth)
        c = mix(c, GLOW, near_glow * 0.55)
        return c * (0.9 + 0.25 * streak)[..., None]
    cv.fill([[(-20, 712), (w + 20, 712), (w + 20, H + 10), (-20, H + 10)]], water)
    glints = []
    for _ in range(int(w / 6)):  # 물결 끝의 빛: 노을 아래에 모인다
        x = rng.gauss(mgx, 500) if rng.random() < 0.6 else rng.uniform(0, w)
        y = rng.uniform(716, 860)
        ln = rng.uniform(10, 60) * (1 - (y - 716) / 300)
        glints.append(br.tapered([(x - ln, y), (x + ln, y + rng.uniform(-0.6, 0.6))], 1.6, 0.6))
    cv.fill(glints, GLOW_HOT, 0.55)
    mist_band(cv, 726, 60, 0.55, 4, mix(MIST, MIST_WARM, 0.4))
    layers["mid"] = cv.layer(0.6, 5)

    # ---------------------------------------------------------------- 가까운 물: 어두운 물결, 떠도는 안개
    w = pa.layer_width(width, "near")
    cv = br.Canvas(w, "near")
    rng = br.rng_for("bridge", "near")
    ngx = lx(5200, "near")
    ripples = []
    for _ in range(int(w / 10)):
        x, y = rng.uniform(0, w), rng.uniform(800, H)
        ln = rng.uniform(16, 70)
        ripples.append(br.tapered([(x - ln, y), (x, y + 1.5), (x + ln, y)], 2.2, 0.8))
    cv.fill(ripples, lambda xx, yy, a: (mix(col(120, 110, 170), GLOW, smooth(900, 0, np.abs(xx - ngx))[..., None] * 0.5), 0.5))
    mist_band(cv, 900, 120, 0.4, 5)
    mist_band(cv, 1040, 140, 0.35, 6)
    layers["near"] = cv.layer(0.0, 6)

    # ---------------------------------------------------------------- 땅: 철판 바닥·거더·교각, 끊긴 끝, 강둑
    w = pa.layer_width(width, "ground")
    cv = br.Canvas(w, "ground")
    rng = br.rng_for("bridge", "ground")

    def toward_fog(c, xx):
        """끊긴 끝에 가까울수록 철교가 안개에 녹는다(6-1: 끝이 안 보인다)."""
        return mix(c, mix(MIST, MIST_WARM, 0.5), (smooth(break_x - 1500, break_x + 40, xx) * 0.42)[..., None])

    # 교각: 철판 아래 깊이 내려간 돌기둥. 멀리 아래라 안개에 묻힌다.
    for px in (700.0, 2020.0, 3200.0):
        pier = [(px - 58, 900), (px + 58, 900), (px + 64, 960), (px + 80, H + 20), (px - 80, H + 20), (px - 64, 960)]
        cap = [(px - 76, 900), (px + 76, 900), (px + 72, 922), (px - 72, 922)]

        def pf(xx, yy, a, px=px):
            n = br.noise2(xx, yy, 16, 9, int(px), 3)
            course = smooth(0.0, 0.12, np.abs(((yy - 900) / 30) % 1 - 0.5))
            c = mix(col(52, 46, 72), col(110, 90, 120), smooth(px + 10, px + 70, xx)[..., None] * 0.7)
            c = c * (0.82 + 0.28 * n)[..., None] * (0.9 + 0.1 * course)[..., None]
            return toward_fog(mix(c, MIST, smooth(930, 1080, yy)[..., None] * 0.55), xx)
        cv.fill([pier, cap], pf)
    # 끊긴 틈 아래: 빛나는 안개(6-2의 시선). 디딤돌은 코드가 이 위에 그린다.
    cv.fill([br.blob(break_x + 260, 1000, 520, 150, 12, 0.25)], mix(MIST_WARM, GLOW_HOT, 0.3), 0.55, blur=60)
    cv.fill([br.blob(break_x + 220, 990, 260, 70, 13, 0.3)], GLOW_HOT, 0.35, blur=40)
    mist_band(cv, 1010, 90, 0.35, 7, x0=-200, x1=break_x + 600)
    # 거더: X자 격자
    lattice = [member([(-20, 840), (break_x - 50, 840)], 8), member([(-20, 896), (break_x - 110, 896)], 8)]
    x = 0.0
    while x < break_x - 120:
        lattice.append(member([(x, 842), (x + 60, 894)], 5))
        lattice.append(member([(x + 60, 842), (x, 894)], 5))
        lattice.append(member([(x, 842), (x, 894)], 4))
        x += 60
    lattice.append(member([(break_x - 110, 896), (break_x - 70, 940)], 6, 3))  # 휘어 내려간 거더 끝
    cv.fill(lattice, lambda xx, yy, a: toward_fog(col(44, 30, 38) * (0.9 + 0.3 * br.noise2(xx, yy, 30, 8, 61, 2))[..., None], xx))
    # 철판 바닥: 녹물 결, 판 이음, 위 가장자리는 노을을 받는다
    deck = br.edge_band(-20, break_x - 140, 792, 0.6, 71, 60, 6, down=False, far=840)
    jag = [(break_x - 140, 840), (break_x - 120, 792), (break_x - 70, 796), (break_x - 40, 788), (break_x - 10, 804),
           (break_x + 18, 812), (break_x - 20, 826), (break_x - 60, 834), (break_x - 90, 860), (break_x - 140, 852)]

    def deck_col(xx, yy, a):
        n = br.noise2(xx, yy, 90, 10, 72, 3)
        streak = br.noise2(xx, yy, 6, 40, 73, 2)
        c = mix(RUST, col(124, 74, 56), n[..., None])
        c = mix(c, col(150, 84, 52), smooth(0.62, 0.8, streak)[..., None] * 0.5)
        top = smooth(800, 792, yy)[..., None]
        c = mix(c, mix(RUST_LIT, GLOW, 0.3), top * 0.8)
        c = c * (1 - smooth(812, 840, yy) * 0.35)[..., None]
        return toward_fog(c, xx)
    cv.fill([deck, jag], deck_col)
    seams = [member([(x, 798), (x + 1, 836)], 2) for x in np.arange(60, break_x - 160, 120)]
    cv.fill(seams, col(50, 32, 34), 0.7)
    rails = []
    for ry in (796, 814):
        rails.append(member([(-20, ry), (break_x - 60, ry + 2)], 4))
    rails.append(br.tapered([(break_x - 60, 798), (break_x + 10, 820), (break_x + 50, 870), (break_x + 62, 930)], 4, 3))  # 늘어진 레일
    rails.append(br.tapered([(break_x - 60, 816), (break_x - 10, 852), (break_x + 6, 900), (break_x - 6, 960)], 4, 3))
    cv.fill(rails, lambda xx, yy, a: toward_fog(mix(col(110, 92, 96), GLOW, smooth(799, 794, yy)[..., None] * 0.6), xx))
    # 강둑: 비탈과 그 위 길. 가장 어두운 단(하윤 바로 뒤).
    bank = [(bank_foot + 40, 990), (bank_foot + 90, 960), (bank_foot + 170, 890), (bank_top - 40, 812), (bank_top, 792)]
    xs = np.arange(bank_top, w + 30, 10)
    ys = 792 + 3 * br.fbm1(xs, 81, 120, 3)
    bank += list(zip(xs.tolist(), ys.tolist()))
    wxs = np.arange(w + 30, bank_top + 100, -12)
    wys = 952 + 14 * br.fbm1(wxs, 83, 260, 3)   # 물가: 그 아래는 강물(가운데 층 물이 비친다)
    bank += list(zip(wxs.tolist(), wys.tolist())) + [(bank_top - 60, 968), (bank_foot + 120, 996)]

    def shore_y(x):
        return float(np.interp(x, wxs[::-1], wys[::-1]))
    def bank_col(xx, yy, a):
        n = br.noise2(xx, yy, 50, 16, 82, 3)
        c = mix(col(34, 32, 54), col(52, 46, 70), n[..., None])
        path = smooth(798, 806, yy) * smooth(852, 842, yy)
        c = mix(c, col(84, 74, 92), path[..., None] * 0.7)
        rim = smooth(800, 792, yy)[..., None]
        c = mix(c, mix(col(150, 124, 150), GLOW, 0.3), rim * 0.6)
        c = mix(c, col(22, 22, 40), smooth(880, 950, yy)[..., None] * 0.5)
        return c
    cv.fill([bank], bank_col)
    # 물가 선과 등불이 물에 비친 빛
    edge = [br.tapered([(x, shore_y(x) - 2), (x + 60, shore_y(x + 60) - 2)], 3, 3) for x in np.arange(bank_top + 120, w, 60)]
    cv.fill(edge, mix(col(120, 110, 160), GLOW, 0.3), 0.45)
    for lxp in (echo_x + 46, echo_x + 2100 + 41):
        refl = []
        for k in range(14):
            y = shore_y(lxp) + 10 + k * 9
            hw = 30 + k * 4 + br.rng_for("refl", lxp, k).uniform(-10, 10)
            refl.append(br.tapered([(lxp - hw, y), (lxp + hw, y)], 3, 3))
        cv.fill(refl, LAMP, 0.35, blur=2)
    # 비탈의 돌과 풀(끝이 노을빛)
    stones, blades, tips = [], [], []
    for _ in range(18):
        t = rng.random()
        sx = bank_foot + 100 + t * 220
        sy = 970 - t * 170 + rng.uniform(-10, 10)
        r = rng.uniform(8, 18)
        stones.append(br.blob(sx, sy, r, r * 0.6, rng.randint(0, 9999), 0.2, 24))
    x = bank_foot + 80
    while x < w:
        base = rng.uniform(806, shore_y(x) + 6) if x > bank_top + 100 else rng.uniform(900 - (x - bank_foot) * 0.3, 975)
        sc = 0.6 + (base - 800) / 220
        for _ in range(rng.randint(5, 10)):
            bx = x + rng.gauss(0, 12)
            hh = rng.uniform(18, 54) * sc
            lean = rng.uniform(-18, 2)
            path = [(bx, base), (bx + lean * 0.3, base - hh * 0.6), (bx + lean, base - hh)]
            blades.append(br.tapered(path, 3.2 * sc, 0.5))
            if rng.random() < 0.35:
                tips.append(br.tapered(path[1:], 1.6 * sc, 0.4))
        x += rng.uniform(26, 80)
    for _ in range(int((w - bank_top) / 5)):  # 길 윗단을 따라 촘촘한 풀: 노을을 등진 실루엣
        bx = rng.uniform(bank_top, w)
        hh = rng.uniform(8, 26)
        path = [(bx, 798), (bx + rng.uniform(-8, 3), 798 - hh)]
        blades.append(br.tapered(path, 2.6, 0.4))
        if rng.random() < 0.3:
            tips.append(br.tapered(path, 1.4, 0.3))
    cv.fill(stones, col(62, 58, 80))
    cv.fill(blades, col(30, 34, 50))
    cv.fill(tips, mix(col(180, 160, 190), GLOW, 0.4), 0.7)
    # 메아리 자리 등불이 강둑 길에 떨어뜨린 빛
    cv.fill([br.blob(echo_x + 40, 812, 260, 26, 14, 0.25)], LAMP, 0.28, blur=18)
    mist_band(cv, 860, 70, 0.22, 8, x0=bank_top + 400, x1=w + 200)
    layers["ground"] = cv.layer(0.0, 7)

    # ---------------------------------------------------------------- 하윤 뒤: 트러스(안개에 녹는다), 강둑 등불, 갈대
    w = pa.layer_width(width, "props")
    cv = br.Canvas(w, "props")
    rng = br.rng_for("bridge", "props")
    end = break_x - 70
    truss = [member([(-20, 300), (end - 100, 300)], 28), member([(end - 100, 300), (end - 40, 360)], 22, 12),
             member([(-20, 560), (end - 140, 560)], 9)]
    joints = []
    x = 0.0
    while x < end - 120:
        truss.append(member([(x, 290), (x, 796)], 24))
        nx = min(x + 320, end - 60)
        truss.append(member([(x + 8, 306), (nx - 8, 784)], 15))
        for jy in (300, 560, 790):
            joints.append(br.blob(x, jy, 22, 18, int(x + jy) % 991, 0.12, 24))
        x += 320
    truss.append(br.tapered([(end - 40, 360), (end - 14, 470), (end + 4, 560), (end + 2, 640)], 12, 5))  # 늘어진 부재
    truss.append(br.tapered([(end - 100, 300), (end - 70, 252), (end - 36, 236)], 12, 5))  # 꺾여 솟은 끝
    truss.append(br.tapered([(x - 160, 560), (end - 30, 600), (end - 10, 690)], 8, 3))

    def truss_col(xx, yy, a):
        n = br.noise2(xx, yy, 40, 30, 91, 3)
        c = mix(col(34, 24, 34), col(66, 40, 42), n[..., None])
        return toward_fog(c, xx)
    cv.fill(truss + joints, truss_col)
    lit = []  # 노을을 받는 오른쪽 가장자리
    x = 0.0
    while x < end - 120:
        lit.append(member([(x + 9, 300), (x + 9, 790)], 4))
        nx = min(x + 320, end - 60)
        lit.append(member([(x + 14, 306), (nx - 2, 782)], 3))
        x += 320
    lit.append(member([(-20, 288), (end - 100, 288)], 5))
    cv.fill(lit, lambda xx, yy, a: (toward_fog(mix(RUST_LIT, GLOW, 0.35), xx), 0.8))
    rivets = []
    x = 0.0
    while x < end - 120:
        for ry in range(330, 780, 48):
            rivets.append(br.blob(x, ry, 2.6, 2.6, int(ry + x) % 997, 0.05, 10))
        x += 320
    cv.fill(rivets, col(30, 20, 26), 0.8)
    drips = []  # 녹물 줄기
    for _ in range(30):
        sx = rng.uniform(0, end - 140)
        drips.append(br.tapered([(sx, 306), (sx + rng.uniform(-2, 2), 306 + rng.uniform(30, 140))], rng.uniform(2.5, 4.5), 0.5))
    cv.fill(drips, col(150, 82, 50), 0.4)
    # 끊긴 끝 둘레 안개가 철골을 감싼다
    cv.fill([br.blob(end + 60, 560, 340, 300, 92, 0.25)], mix(MIST_WARM, MIST, 0.4), 0.35, blur=60)
    # 강둑 등불: 메아리가 들리는 자리. 가는 쇠기둥, 굽은 팔, 따뜻한 등.
    for lxp, s in ((echo_x, 1.0), (echo_x + 2100, 0.9)):
        pole = [br.tapered([(lxp, 798), (lxp, 798 - 300 * s)], 8 * s, 6 * s),
                br.tapered([(lxp, 500), (lxp + 18 * s, 798 - 318 * s), (lxp + 46 * s, 798 - 314 * s)], 5 * s, 4 * s),
                [(lxp + 34 * s, 798 - 316 * s), (lxp + 58 * s, 798 - 316 * s), (lxp + 54 * s, 798 - 296 * s), (lxp + 38 * s, 798 - 296 * s)]]
        cv.fill(pole, col(30, 24, 36))
        lamp_glow(cv, lxp + 46 * s, 798 - 290 * s, 220 * s, 0.9, int(lxp))
        cv.fill([br.blob(lxp + 46 * s, 798 - 292 * s, 7 * s, 6 * s, int(lxp) + 3, 0.05, 16)], col(255, 236, 190), 1.0)
        cv.fill([[(lxp + 38 * s, 798 - 292 * s), (lxp + 54 * s, 798 - 292 * s), (lxp + 140 * s, 800), (lxp - 50 * s, 800)]], LAMP, 0.08, blur=20)
    # 강둑 갈대: 이삭이 노을에 빛난다
    reeds, heads = [], []
    x = bank_top + 160
    while x < w:
        if abs(x - echo_x) < 140:
            x += 160
            continue
        for _ in range(rng.randint(7, 14)):
            bx = x + rng.gauss(0, 18)
            hh = rng.uniform(110, 220)
            lean = rng.uniform(-30, 6)
            path = [(bx, 800), (bx + lean * 0.3, 800 - hh * 0.6), (bx + lean, 800 - hh)]
            reeds.append(br.tapered(path, 3.2, 1.0))
            if rng.random() < 0.6:
                hx, hy = path[-1]
                heads.append(br.blob(hx, hy + 10, 4, 14, rng.randint(0, 9999), 0.15, 16))
        x += rng.uniform(320, 900)
    cv.fill(reeds, col(28, 28, 44))
    cv.fill(heads, mix(col(120, 96, 110), GLOW, 0.35))
    layers["props"] = cv.layer(0.0, 8)

    # ---------------------------------------------------------------- 앞: 흐린 트러스 사재(철교 위), 갈대(강둑), 땅 안개
    w = pa.layer_width(width, "front")
    cv = br.Canvas(w, "front")
    rng = br.rng_for("bridge", "front")
    fend = lx(break_x, "front") - 300
    polys = []
    x = 700.0
    while x < fend:
        polys.append(br.tapered([(x, -20), (x + 4, H + 20)], 46, 40))
        x += 1500
    cv.fill(polys, col(18, 12, 20), 0.9, blur=10)
    reeds = []
    x = lx(bank_top, "front") + 500
    while x < w:
        for _ in range(rng.randint(5, 9)):
            bx = x + rng.gauss(0, 24)
            hh = rng.uniform(220, 380)
            lean = rng.uniform(-50, 10)
            reeds.append(br.tapered([(bx, H + 30), (bx + lean * 0.4, H + 30 - hh * 0.6), (bx + lean, H + 30 - hh)], 6, 1.5))
            if rng.random() < 0.4:
                reeds.append(br.blob(bx + lean, H + 50 - hh, 7, 22, rng.randint(0, 9999), 0.15, 16))
        x += rng.uniform(1100, 2000)
    cv.fill(reeds, col(16, 16, 28), 0.92, blur=5)
    mist_band(cv, H - 30, 120, 0.28, 9)
    layers["front"] = cv.layer(0.0, 9)
    return layers
