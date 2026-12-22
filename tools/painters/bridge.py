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
    while x < end:  # 두께가 고르면 줄 친 띠로 보인다 — 덩어리마다 두께·높이를 크게 흔들고 가끔 끊는다
        w = rng.uniform(260, 1100)
        if rng.random() < 0.18:
            x += w * 0.6
            continue
        thick = h * rng.choice([rng.uniform(0.2, 0.45), rng.uniform(0.5, 0.9), rng.uniform(0.9, 1.4)])
        shapes.append(br.blob(x + w / 2, y + rng.uniform(-h * 0.5, h * 0.4), w * 0.6, thick, rng.randint(0, 9999), 0.3))
        x += w * rng.uniform(0.45, 0.95)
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
        (0.0, col(10, 12, 34)), (0.3, col(26, 28, 66)), (0.46, col(64, 54, 104)),
        (0.58, col(140, 100, 140)), (0.66, col(220, 152, 146)), (0.72, col(196, 146, 160)), (1.0, col(96, 84, 128)),
    ])
    # 하늘에서 가장 밝은 것은 오른쪽 지평선의 노을 끝이다(달보다 크고 따뜻하게). 왼쪽은 차게 가라앉힌다.
    # 남색 위에 노을빛을 바로 얹으면 갈색으로 탁해진다 — 보라 → 장밋빛 → 살구빛 순서로 좁혀 간다.
    cv.fill([br.blob(gx, 700, 1500, 420, 3, 0.1)], col(112, 72, 150), 0.6, blur=200)
    cv.fill([br.blob(gx, 716, 1200, 230, 9, 0.1)], col(214, 116, 150), 0.62, blur=130)
    cv.fill([br.blob(gx, 716, 900, 130, 10, 0.1)], GLOW, 0.6, blur=90)
    cv.fill([br.blob(gx, 704, 520, 120, 4, 0.1)], GLOW_HOT, 0.65, blur=90)
    cv.fill([br.blob(w * 0.12, 600, 1400, 360, 2, 0.1)], col(20, 22, 54), 0.35, blur=220)
    # 별: 위로 갈수록 많다. 달은 왼쪽 위, 작고 차게.
    stars = []
    for _ in range(170):
        x, y = rng.uniform(0, w), 10 + 440 * rng.random() ** 1.8
        r = rng.uniform(0.7, 1.7)
        stars.append(br.blob(x, y, r, r, rng.randint(0, 999), 0.05, 10))
    cv.fill(stars, col(230, 232, 252), 0.8)
    # 달: 지름 30px 안쪽의 가는 초승달, 얇은 구름 한 줄이 걸친다. 달무리는 작게(시선은 노을 쪽).
    mx, my = w * 0.16, 200
    cv.fill([br.blob(mx, my, 60, 60, 5, 0.05)], col(150, 156, 210), 0.12, blur=30)
    disc = np.array(br.blob(mx, my, 13, 13, 6, 0.0, 60))
    cut = np.array(br.blob(mx - 6, my - 3, 12, 12, 7, 0.0, 60))
    cv.fill([disc.tolist()], col(238, 236, 248), 1.0, blur=0.8)
    sky_here = cv.p[int(my), int(mx - 40), :3].copy()  # 초승달을 깎는 그늘 = 그 자리 하늘색
    cv.fill([cut.tolist()], sky_here, blur=0.8)
    cv.fill([br.blob(mx + 10, my + 6, 70, 2.5, 8, 0.4, 40)], col(40, 40, 80), 0.6, blur=2)
    layers["sky"] = cv.layer(0.0, 1)

    # ---------------------------------------------------------------- 흐르는 밤 구름 띠(#158)
    # 길게 누운 얇은 구름: 몸은 하늘의 밤빛(위 하늘보다 조금 밝게), 아랫단만 노을에 물든다. 하늘에 녹게 대비를 작게.
    # 장소 씬 Layers/Sky/Fx_Clouds가 왼쪽으로 민다(양 끝이 이어진다).
    cw_ = 4096
    cv = br.Canvas(cw_, "fx_clouds")
    rng = br.rng_for("bridge", "clouds")
    for k in range(9):
        cx, cy = (k + rng.uniform(0.1, 0.9)) * cw_ / 9, rng.uniform(330, 560)
        cwid, ch = rng.uniform(500, 1100), rng.uniform(14, 34)
        warm = rng.uniform(0.2, 0.75) * smooth(320, 560, cy)
        polys = [br.blob(cx, cy, cwid / 2, ch / 2, k + 10, 0.35, 90)]
        polys.append(br.blob(cx + rng.uniform(-0.3, 0.3) * cwid, cy - ch * 0.4, cwid * rng.uniform(0.2, 0.32), ch * 0.4, k + 40, 0.3, 60))

        def cf(xx, yy, a, cy=cy, ch=ch, warm=warm, k=k):
            v = smooth(cy - ch * 0.4, cy + ch * 0.6, yy)[..., None]
            top_c = mix(col(60, 52, 98), col(104, 80, 128), smooth(300, 560, yy)[..., None])
            c = mix(top_c, mix(col(150, 112, 158), GLOW, warm), v * (0.35 + 0.45 * warm))
            n = br.noise2(xx, yy, 80, 10, 200 + k, 2)
            return c * (0.95 + 0.08 * n)[..., None], (0.72 + 0.25 * n) * smooth(-0.2, 0.5, 1 - np.abs(v[..., 0] - 0.5) * 2)
        cv.fill(br.wrapped(polys, cw_), cf, blur=3)
        wisp = br.blob(cx + cwid * rng.uniform(0.4, 0.8), cy - rng.uniform(20, 70), cwid * 0.35, 2.5, k + 70, 0.4, 60)
        cv.fill(br.wrapped([wisp], cw_), mix(col(110, 86, 136), GLOW, warm * 0.6), 0.4, blur=2)
    layers["fx_clouds"] = cv.layer(0.0, 11)

    # ---------------------------------------------------------------- 흐르는 안개 띠(#158): 강 위에 낮게 깔려 천천히 흐른다.
    # 장소 씬 Layers/Near/Fx_Mist(물 위, y 오프셋으로 자리 잡음). 끊긴 끝 아래 빛나는 안개가 이것으로 움직인다.
    cv = br.Canvas(cw_, "fx_mist")
    rng = br.rng_for("bridge", "mistfx")
    for _ in range(30):
        mx_ = rng.uniform(0, cw_)
        cv.fill(br.wrapped([br.blob(mx_, rng.uniform(50, 90), rng.uniform(200, 520), rng.uniform(14, 34), rng.randint(0, 9999), 0.35, 60)], cw_),
                mix(MIST, MIST_WARM, rng.uniform(0.2, 0.7)), rng.uniform(0.16, 0.3), blur=16)
    layers["fx_mist"] = cv.layer(0.0, 12)

    # ---------------------------------------------------------------- 지평선: 노을빛 안개에 녹은 먼 산맥
    w = pa.layer_width(width, "horizon")
    cv = br.Canvas(w, "horizon")
    hgx = lx(5200, "horizon") + 200
    cv.fill([br.edge_band(-20, w + 20, 600, 60, 11, 420, 10, down=False)],
            lambda xx, yy, a: mix(mix(col(92, 66, 142), col(168, 106, 160), smooth(1500, 0, np.abs(xx - hgx))[..., None]),
                                  col(206, 146, 184), smooth(590, 720, yy)[..., None] * 0.7))
    mist_band(cv, 670, 80, 0.45, 1, col(214, 152, 184))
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
    while x < w:  # 능선 숲: 전나무 무리 사이에 미루나무 기둥과 둥근 활엽수가 섞인다(#158 — 톱니 한 줄이 단조로웠다)
        r_ = rng.random()
        if r_ < 0.55:
            for _ in range(rng.randint(1, 5)):  # 전나무는 무리로: 큰 것 하나에 작은 것들이 기댄다
                fh = rng.choice([rng.uniform(28, 50), rng.uniform(50, 80), rng.uniform(80, 120)])
                fir(cv, rng, x + rng.uniform(-10, 10), 652 + rng.uniform(-10, 14), fh,
                    fogged(mix(col(40, 36, 74), col(52, 44, 82), rng.random()), "far"))
                x += rng.uniform(8, 26)
            x += rng.uniform(30, 160)
        elif r_ < 0.7:
            ph = rng.uniform(70, 120)
            cv.fill([br.blob(x, 652 - ph * 0.5, ph * 0.1, ph * 0.5, rng.randint(0, 9999), 0.15, 40, flat_bottom=652)],
                    fogged(col(38, 34, 72), "far"))
            x += rng.uniform(16, 30)
        elif r_ < 0.82:
            rr = rng.uniform(22, 40)
            cv.fill([br.blob(x, 652 - rr * 0.8, rr * 1.2, rr * 0.8, rng.randint(0, 9999), 0.25, 48, flat_bottom=654)],
                    fogged(col(42, 38, 76), "far"))
            x += rng.uniform(40, 80)
        else:
            x += rng.uniform(150, 420)
    for vx in (lx(1500, "far"), lx(5600, "far")):
        houses = []
        for k in range(7):
            hx = vx + k * 34 + rng.uniform(-6, 6)
            hh = rng.uniform(20, 34)
            houses.append([(hx, 648), (hx, 648 - hh), (hx + 13, 648 - hh - 14), (hx + 26, 648 - hh), (hx + 26, 648)])
        sp = vx + 7 * 34 + 10  # 마을 끝 첨탑
        houses.append([(sp, 648), (sp, 600), (sp + 9, 560), (sp + 18, 600), (sp + 18, 648)])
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
    while x < w:  # 둑 나무: 둥근 것·늘어진 버들·미루나무를 무리 지어(#158)
        kind = rng.choices(["round", "poplar", "hedge"], [0.5, 0.2, 0.3])[0]
        r = rng.uniform(26, 66)
        if kind == "round":  # 막대사탕이 되지 않게: 덩어리 여럿이 비뚤게 붙고 줄기는 아래에서만 살짝 보인다
            lean_x = rng.uniform(-0.3, 0.3) * r
            for _ in range(rng.randint(3, 6)):
                u = rng.random()
                trees.append(br.blob(x + rng.uniform(-0.8, 0.8) * r + lean_x * u, 700 - r * (0.35 + 0.75 * u),
                                     r * rng.uniform(0.3, 0.75), r * rng.uniform(0.25, 0.6), rng.randint(0, 9999), 0.4, 48))
            trees.append(br.tapered([(x, 704), (x + lean_x * 0.3, 700 - r * 0.4)], 6, 3))
        elif kind == "hedge":  # 둑을 따라 낮게 이어진 덤불
            hw = rng.uniform(80, 220)
            trees.append(br.blob(x, 702 - r * 0.25, hw * 0.5, r * rng.uniform(0.2, 0.4), rng.randint(0, 9999), 0.35, 60, flat_bottom=704))
        elif kind == "willow":
            trees.append(br.blob(x, 700 - r * 0.95, r * 0.9, r * 0.45, rng.randint(0, 9999), 0.25, 48))
            for k in range(int(r * 0.7)):  # 늘어진 가지
                sx = x + rng.uniform(-0.95, 0.95) * r
                trees.append(br.tapered([(sx, 700 - r * 0.9), (sx + rng.uniform(-3, 3), 700 - rng.uniform(4, r * 0.4))], 2.4, 0.6))
            trees.append(br.tapered([(x, 704), (x, 700 - r * 0.7)], 6, 4))
        else:
            ph = rng.uniform(110, 170)
            trees.append(br.blob(x, 702 - ph * 0.5, ph * 0.11, ph * 0.48, rng.randint(0, 9999), 0.15, 40, flat_bottom=702))
        x += rng.uniform(60, 140) if rng.random() < 0.5 else rng.uniform(200, 420)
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
        depth = smooth(712, 930, yy)[..., None]  # 앞 물은 진한 남색: 다리·둑보다 밝으면 안 된다
        c = mix(col(146, 118, 156), col(26, 26, 56), depth ** 0.8)
        streak = br.noise2(xx, yy, 260, 3, 51, 3)
        near_glow = smooth(900, 0, np.abs(xx - mgx))[..., None] * (1 - depth)
        c = mix(c, GLOW, near_glow * 0.55)
        return c * (0.9 + 0.25 * streak)[..., None]
    cv.fill([[(-20, 712), (w + 20, 712), (w + 20, H + 10), (-20, H + 10)]], water)
    glints = []
    for _ in range(int(w / 16)):  # 물결 끝의 빛: 노을 아래 먼 물에만 모인다(앞 물은 몇 줄만)
        x = rng.gauss(mgx, 500) if rng.random() < 0.7 else rng.uniform(0, w)
        y = 716 + 120 * rng.random() ** 1.8
        ln = rng.uniform(10, 60) * (1 - (y - 716) / 200)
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
    for _ in range(int(w / 30)):
        x, y = rng.uniform(0, w), rng.uniform(800, H)
        ln = rng.uniform(16, 70)
        ripples.append(br.tapered([(x - ln, y), (x, y + 1.5), (x + ln, y)], 2.0, 0.8))
    cv.fill(ripples, lambda xx, yy, a: (mix(col(74, 70, 120), GLOW, smooth(900, 0, np.abs(xx - ngx))[..., None] * 0.5), 0.45))
    mist_band(cv, 890, 90, 0.22, 5)
    mist_band(cv, 1050, 120, 0.14, 6, col(80, 72, 118))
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
            lit = smooth(px + 10, px + 70, xx) * (1 - smooth(915, 1040, yy))  # 밝은 면은 위에서만, 아래로 옅어진다
            c = mix(col(52, 46, 72), col(104, 86, 116), lit[..., None] * 0.6)
            c = c * (0.82 + 0.28 * n)[..., None] * (0.9 + 0.1 * course)[..., None]
            return toward_fog(mix(c, MIST, smooth(930, 1080, yy)[..., None] * 0.55), xx)
        cv.fill([pier, cap], pf)
    # 끊긴 틈 아래: 빛나는 안개(6-2의 시선). 디딤돌은 코드가 이 위에 그린다.
    cv.fill([br.blob(break_x + 260, 1000, 520, 150, 12, 0.25)], mix(MIST_WARM, GLOW_HOT, 0.3), 0.55, blur=60)
    cv.fill([br.blob(break_x + 220, 990, 260, 70, 13, 0.3)], GLOW_HOT, 0.35, blur=40)
    mist_band(cv, 1010, 90, 0.2, 7, x0=-200, x1=break_x + 600)
    # 거더(#158 — 납작하던 X자 격자에 두께를 준다): 뒤쪽 거더(어둡고 안개에 묻힌 두 번째 격자) → 앞 거더의
    # 위·아래 플랜지(윗면이 노을을 받는다) → X자 사재와 수직재 → 이음판(마디마다 네모 판)과 리벳 줄 → 녹물 줄기.
    gbot = 900.0
    back = [member([(-20, 846), (break_x - 70, 846)], 6), member([(-20, gbot - 2), (break_x - 120, gbot - 2)], 6)]
    x = 30.0
    while x < break_x - 150:
        back.append(member([(x, 848), (x + 60, gbot - 4)], 4))
        back.append(member([(x + 60, 848), (x, gbot - 4)], 4))
        x += 60
    cv.fill(back, lambda xx, yy, a: toward_fog(mix(col(40, 30, 46), MIST, 0.35), xx))
    lattice = []
    x = 0.0
    while x < break_x - 120:
        lattice.append(member([(x, 846), (x + 60, gbot - 6)], 6))
        lattice.append(member([(x + 60, 846), (x, gbot - 6)], 6))
        lattice.append(member([(x, 844), (x, gbot - 4)], 7))
        x += 60
    lattice.append(member([(break_x - 110, gbot), (break_x - 70, 944)], 6, 3))  # 휘어 내려간 거더 끝

    def girder_col(xx, yy, a):
        n = br.noise2(xx, yy, 30, 8, 61, 2)
        c = col(50, 32, 40) * (0.85 + 0.3 * n)[..., None]
        c = mix(c, col(120, 66, 48), (smooth(0.62, 0.78, br.noise2(xx, yy, 5, 30, 62, 2)) * 0.4)[..., None])  # 녹
        return toward_fog(c, xx)
    cv.fill(lattice, girder_col)
    flanges = [member([(-20, 840), (break_x - 50, 840)], 11), member([(-20, gbot), (break_x - 110, gbot)], 11)]
    cv.fill(flanges, girder_col)
    flange_lit = [member([(-20, 835.5), (break_x - 50, 835.5)], 2.5), member([(-20, gbot - 4.5), (break_x - 110, gbot - 4.5)], 2.5)]
    cv.fill(flange_lit, lambda xx, yy, a: (toward_fog(mix(RUST_LIT, GLOW, 0.3), xx), 0.75))
    cv.fill([br.edge_band(-20, break_x - 110, gbot + 6, 1.5, 63, 80, 8, down=False, far=gbot + 22)],
            col(20, 16, 30), 0.45, blur=4)  # 거더 아래 그늘
    plates, rivets_g = [], []
    x = 0.0
    while x < break_x - 120:
        for py in (840, gbot):
            plates.append([(x - 13, py - 9), (x + 13, py - 9), (x + 13, py + 9), (x - 13, py + 9)])
            for dx in (-7, 0, 7):
                rivets_g.append(br.blob(x + dx, py, 1.8, 1.8, int(x + dx + py) % 991, 0.05, 8))
        x += 60
    cv.fill(plates, lambda xx, yy, a: toward_fog(col(62, 40, 46), xx))
    for k, xx0 in enumerate(np.arange(-20, break_x - 110, 9)):
        rivets_g.append(br.blob(xx0, 840, 1.4, 1.4, k, 0.05, 8))
    cv.fill(rivets_g, col(140, 92, 72), 0.8)
    drips_g = []
    for _ in range(int(break_x / 50)):
        dx = rng.uniform(0, break_x - 160)
        drips_g.append(br.tapered([(dx, 846), (dx + rng.uniform(-1, 1), 846 + rng.uniform(12, 50))], rng.uniform(2, 3.5), 0.4))
    cv.fill(drips_g, col(150, 80, 48), 0.45)
    # 철판 바닥: 녹물 결, 판 이음, 위 가장자리는 노을을 받는다
    deck = br.edge_band(-20, break_x - 140, 792, 0.6, 71, 60, 6, down=False, far=840)
    # 찢긴 끝: 판 끝이 아래로 꺾여 매달린다(허공에 뜬 조각이 아니라 판과 이어진 채로)
    jag = [(break_x - 140, 840), (break_x - 140, 792), (break_x - 96, 794), (break_x - 78, 790), (break_x - 52, 800),
           (break_x - 34, 798), (break_x - 18, 822), (break_x - 6, 846), (break_x - 22, 852), (break_x - 40, 838),
           (break_x - 58, 848), (break_x - 80, 842), (break_x - 104, 856), (break_x - 140, 852)]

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
    # 철판 앞 가장자리(두께): 어두운 띠 + 리벳 줄, 판마다 녹물이 흘러내린 얼룩
    lip = [member([(-20, 832), (break_x - 150, 832)], 8)]
    cv.fill(lip, lambda xx, yy, a: toward_fog(col(56, 34, 38), xx))
    lip_r = [br.blob(x, 832, 1.6, 1.6, int(x) % 997, 0.05, 8) for x in np.arange(10, break_x - 160, 24)]
    cv.fill(lip_r, col(150, 96, 70), 0.8)
    stains = [br.blob(x + rng.uniform(-30, 30), 818, rng.uniform(10, 26), rng.uniform(6, 12), rng.randint(0, 999), 0.3, 24)
              for x in np.arange(80, break_x - 200, 120) if rng.random() < 0.6]
    cv.fill(stains, col(140, 74, 44), 0.35, blur=2)
    rails = []
    for ry in (796, 814):
        rails.append(member([(-20, ry), (break_x - 60, ry + 2)], 4))
    # 늘어진 레일: 쇠는 엿가락처럼 휘지 않는다 — 이음매에서 꺾인 곧은 마디 둘, 끝은 비스듬히 잘렸다
    for pts in ([(break_x - 60, 798), (break_x - 10, 806), (break_x + 22, 868), (break_x + 34, 934)],
                [(break_x - 60, 816), (break_x - 26, 826), (break_x - 6, 892), (break_x - 14, 950)]):
        for a_, b_ in zip(pts[:-1], pts[1:]):
            rails.append(member([a_, b_], 4))
    cv.fill(rails, lambda xx, yy, a: toward_fog(mix(col(110, 92, 96), GLOW, smooth(799, 794, yy)[..., None] * 0.6), xx))
    # 강둑: 비탈과 그 위 길. 가장 어두운 단(하윤 바로 뒤).
    # 비탈 윤곽(#163 — 자로 그은 직선이었다): 흙이 무너진 턱과 튀어나온 바위로 흔들린다
    srng = br.rng_for("bridge", "slope")
    bank = []
    for t in np.linspace(0, 1, 18):
        bx_ = bank_foot + 40 + t * (bank_top - bank_foot - 40)
        by_ = 990 - t * 198 + (srng.uniform(-14, 10) if 0 < t < 1 else 0)
        bank.append((bx_ + srng.uniform(-8, 8) * (0 < t < 1), by_))
    xs = np.arange(bank_top, w + 30, 10)
    ys = 792 + 3 * br.fbm1(xs, 81, 120, 3)
    bank += list(zip(xs.tolist(), ys.tolist()))
    wxs = np.arange(w + 30, bank_top + 100, -12)
    wys = 952 + 14 * br.fbm1(wxs, 83, 260, 3)   # 물가: 그 아래는 강물(가운데 층 물이 비친다)
    bank += list(zip(wxs.tolist(), wys.tolist())) + [(bank_top - 60, 968), (bank_foot + 120, 996)]

    def shore_y(x):
        return float(np.interp(x, wxs[::-1], wys[::-1]))
    def bank_col(xx, yy, a):
        # 흙 둑(#163 — 평평한 어두운 덩어리였다): 윗길은 밟혀 밝고, 그 아래로 흙 켜(가로 결)와 뿌리 그늘,
        # 물에 가까울수록 젖어 어둡다. 등불 쪽은 따뜻하게 물든다.
        n = br.noise2(xx, yy, 50, 16, 82, 3)
        grain = br.noise2(xx, yy, 140, 3.5, 84, 2)            # 흙 켜: 가로로 긴 결
        clod = br.noise2(xx, yy, 14, 10, 85, 2)               # 흙덩이
        c = mix(col(40, 36, 58), col(66, 56, 80), n[..., None])
        c = mix(c, col(76, 64, 80), (smooth(0.62, 0.84, grain) * 0.3)[..., None])  # 켜는 옅게 — 평행 띠로 보이지 않게
        c = mix(c, col(26, 24, 42), (smooth(0.62, 0.8, clod) * smooth(830, 870, yy) * 0.5)[..., None])
        path = smooth(796, 802, yy) * smooth(846, 836, yy)
        worn = br.noise2(xx, yy, 60, 6, 86, 2)
        c = mix(c, mix(col(104, 92, 108), col(130, 116, 124), worn[..., None]), path[..., None] * 0.75)
        rut = path * smooth(0.55, 0.7, br.noise2(xx, yy, 90, 2.2, 87, 2)) * 0.35   # 밟힌 자국
        c = mix(c, col(58, 50, 70), rut[..., None])
        rim = smooth(800, 792, yy)[..., None]
        c = mix(c, mix(col(160, 132, 150), GLOW, 0.35), rim * 0.7)
        lampk = (np.exp(-((xx - echo_x - 40) / 360) ** 2) * smooth(880, 800, yy))[..., None]
        c = mix(c, mix(c, LAMP, 0.6), lampk * 0.45)
        c = mix(c, col(20, 22, 40), smooth(870, 948, yy)[..., None] * 0.55)
        return c
    cv.fill([bank], bank_col)
    # 물가 진흙: 물에 닿는 띠가 젖어 하늘(노을빛 안개)을 비춘다. 물선을 따라 위로 갈수록 옅어진다.
    mxs = np.arange(bank_top + 40, w + 30, 8)
    mtop = [shore_y(x) - 22 - 6 * br.fbm1(np.array([x]), 89, 80, 2)[0] for x in mxs]
    mud = list(zip(mxs.tolist(), mtop)) + [(x, shore_y(x) + 2) for x in mxs[::-1]]

    def mud_f(xx, yy, a):
        sy = np.interp(xx, wxs[::-1], wys[::-1])
        t = smooth(sy - 24, sy, yy)
        c = mix(col(40, 38, 64), mix(col(150, 130, 162), GLOW, 0.25), (t ** 2 * 0.6)[..., None])
        return c, (0.25 + 0.65 * t) * smooth(bank_top + 40, bank_top + 160, xx)
    cv.fill([mud], mud_f, blur=2.5)
    # 둑 흙 속 잔돌과 뿌리, 길 위 잔돌(위쪽이 노을을 받는다)
    pebs, peb_lit, roots = [], [], []
    for _ in range(int((w - bank_top) / 9)):
        px = rng.uniform(bank_top, w)
        top_y = 806
        py = rng.uniform(top_y, shore_y(px) - 18)
        r = rng.uniform(2.5, 7) * (0.7 + (py - 800) / 220)
        pebs.append(br.blob(px, py, r * 1.3, r * 0.75, rng.randint(0, 9999), 0.2, 14))
        if py < 846 or rng.random() < 0.3:
            peb_lit.append(br.blob(px - r * 0.2, py - r * 0.4, r * 0.8, r * 0.25, rng.randint(0, 9999), 0.1, 10))
    for _ in range(int((w - bank_top) / 140)):
        rx0 = rng.uniform(bank_top + 100, w)
        ry0 = rng.uniform(850, 900)
        pts = [(rx0 + 14 * t + rng.uniform(-3, 3), ry0 + 40 * t) for t in np.linspace(0, 1, 6)]
        roots.append(br.tapered(pts, 3.2, 0.6))
    cv.fill(pebs, lambda xx, yy, a: mix(col(70, 64, 88), col(46, 42, 64), smooth(810, 900, yy)[..., None]))
    cv.fill(peb_lit, mix(col(170, 150, 170), GLOW, 0.3), 0.6)
    cv.fill(roots, col(30, 26, 40), 0.7)
    # 길 위 웅덩이 하나: 등불을 비춘다
    pdx = echo_x + 520
    cv.fill([br.blob(pdx, 822, 90, 9, 88, 0.25, 48)], col(60, 56, 92), 0.9, blur=1)
    cv.fill([br.blob(pdx - 10, 821, 60, 4, 89, 0.3, 32)], mix(LAMP, GLOW, 0.4), 0.45, blur=2)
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
    for _ in range(11):  # 크기·모양이 다른 모난 돌, 몇은 무리 지어
        t = rng.random() ** 0.8
        sx = bank_foot + 90 + t * 240
        sy = 976 - t * 176 + rng.uniform(-14, 14)
        r = rng.choice([rng.uniform(5, 9), rng.uniform(10, 16), rng.uniform(18, 28)])
        stones.append(br.blob(sx, sy, r * rng.uniform(0.9, 1.5), r * rng.uniform(0.45, 0.8), rng.randint(0, 9999), 0.45, 9))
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
    # 길가 들꽃(밤이라 하얗고 작게) — 무리 지어
    flowers = []
    for _ in range(int((w - bank_top) / 260)):
        fx0 = rng.uniform(bank_top + 80, w)
        for _ in range(rng.randint(4, 9)):
            fxp, fyp = fx0 + rng.gauss(0, 22), rng.uniform(780, 800)
            flowers.append(br.tapered([(fxp, fyp + 14), (fxp + rng.uniform(-3, 2), fyp)], 1.4, 0.6))
            flowers.append(br.blob(fxp, fyp, 2.4, 2.0, rng.randint(0, 9999), 0.1, 10))
    cv.fill(flowers, col(222, 214, 232), 0.85)
    # 철판 이음매에 난 풀(사람이 안 다닌 지 오래)
    deck_grass = []
    for sx in np.arange(60, break_x - 200, 120):
        if rng.random() < 0.55:
            for _ in range(rng.randint(3, 7)):
                bx = sx + rng.uniform(-6, 6)
                hh = rng.uniform(8, 22)
                deck_grass.append(br.tapered([(bx, 798), (bx + rng.uniform(-8, 2), 798 - hh)], 2.2, 0.4))
    cv.fill(deck_grass, lambda xx, yy, a: toward_fog(mix(col(52, 58, 60), mix(col(150, 140, 130), GLOW, 0.3), smooth(796, 780, yy)[..., None] * 0.8), xx))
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
    bay = 0
    while x < end - 120:  # 칸마다 조금씩 다르다: 사재 굵기, 하나는 휘어 꺾인 사재, 하나는 덧댄 판
        truss.append(member([(x, 290), (x, 796)], 24))
        nx = min(x + 320, end - 60)
        dw = 15 + (bay * 37 % 5) - 2
        if bay == 4:  # 휘어 꺾인 사재 하나
            mx_, my_ = (x + nx) / 2 + 14, 545
            truss.append(member([(x + 8, 306), (mx_, my_)], dw))
            truss.append(member([(mx_, my_), (nx - 8, 784)], dw))
        else:
            truss.append(member([(x + 8, 306), (nx - 8, 784)], dw))
        if bay % 3 == 1:  # 덧댄 보강판
            truss.append([(x - 18, 640), (x + 18, 640), (x + 18, 700), (x - 18, 700)])
        bay += 1
        for jy in (300, 560, 790):
            joints.append(br.blob(x, jy, 22, 18, int(x + jy) % 991, 0.12, 24))
        x += 320
    # 끊긴 끝(#163 — 엿가락처럼 휘어 보였다): 곧은 마디가 이음판에서 꺾이고, 끝은 찢겨 들쭉날쭉하다. 굵기는 본 부재와 같다.
    for pts, wd in (([(end - 40, 360), (end - 26, 452), (end - 4, 520), (end - 8, 600)], 20),   # 늘어진 사재
                    ([(end - 100, 300), (end - 76, 262), (end - 44, 246)], 26),                   # 꺾여 솟은 윗현
                    ([(x - 160, 560), (end - 40, 572), (end - 22, 650)], 9)):                     # 처진 가로재
        for a_, b_ in zip(pts[:-1], pts[1:]):
            truss.append(member([a_, b_], wd))
        ex, ey = pts[-1]
        tear = [(ex - wd * 0.6, ey - 4), (ex - wd * 0.2, ey + wd * 0.5), (ex + wd * 0.1, ey + 2), (ex + wd * 0.4, ey + wd * 0.6), (ex + wd * 0.6, ey - 3)]
        truss.append(tear)

    def truss_col(xx, yy, a):
        n = br.noise2(xx, yy, 40, 30, 91, 3)
        c = mix(col(34, 24, 34), col(66, 40, 42), n[..., None])
        rust = smooth(0.6, 0.78, br.noise2(xx, yy, 70, 60, 93, 2))  # 칸마다 다른 녹 얼룩
        c = mix(c, col(112, 58, 40), rust[..., None] * 0.45)
        c = c * (0.72 + 0.28 * smooth(0, 1800, xx))[..., None]       # 앞(왼쪽) 칸일수록 어둡다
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
    # 기둥을 높여 등 머리가 하윤 모자(약 y 490) 위로 한참 올라가게, 번짐은 작게(#163)
    LH = 420
    for lxp, s in ((echo_x, 1.0), (echo_x + 2100, 0.9)):
        top = 798 - LH * s
        pole = [br.tapered([(lxp, 798), (lxp, top)], 8 * s, 5 * s),
                br.tapered([(lxp, top + 10 * s), (lxp + 18 * s, top - 18 * s), (lxp + 46 * s, top - 14 * s)], 5 * s, 4 * s),
                [(lxp + 34 * s, top - 16 * s), (lxp + 58 * s, top - 16 * s), (lxp + 54 * s, top + 4 * s), (lxp + 38 * s, top + 4 * s)]]
        cv.fill(pole, col(30, 24, 36))
        cv.fill([br.blob(lxp, 800, 26 * s, 8 * s, int(lxp) + 5, 0.3, 24)], col(20, 18, 30), 0.5, blur=6)  # 밑동이 흙에 묻힌다
        lamp_glow(cv, lxp + 46 * s, top + 10 * s, 130 * s, 0.8, int(lxp))
        cv.fill([br.blob(lxp + 46 * s, top + 8 * s, 7 * s, 6 * s, int(lxp) + 3, 0.05, 16)], col(255, 236, 190), 1.0)
        cv.fill([[(lxp + 38 * s, top + 8 * s), (lxp + 54 * s, top + 8 * s), (lxp + 150 * s, 800), (lxp - 60 * s, 800)]], LAMP, 0.06, blur=24)
    # 철교 위 녹슨 신호기(#163): 철판 가에 선 가는 기둥, 사다리, 꺼진 둥근 신호등 둘. 안개 쪽이라 반쯤 녹는다.
    sgx = 1460.0
    sig = [br.tapered([(sgx, 798), (sgx, 520)], 9, 7),
           [(sgx - 26, 520), (sgx + 26, 520), (sgx + 26, 600), (sgx - 26, 600)],          # 신호판
           br.tapered([(sgx - 30, 518), (sgx + 30, 518)], 4, 4)]
    ladder = [br.tapered([(sgx + 12, 798), (sgx + 12, 610)], 2.4, 2.4), br.tapered([(sgx + 26, 798), (sgx + 26, 610)], 2.4, 2.4)]
    for ly in np.arange(620, 796, 18):
        ladder.append(br.tapered([(sgx + 12, ly), (sgx + 26, ly)], 2, 2))
    cv.fill(sig + ladder, lambda xx, yy, a: toward_fog(mix(col(40, 28, 34), col(84, 50, 44), br.noise2(xx, yy, 8, 20, 95, 2)[..., None]), xx))
    for k, (lyy, lc) in enumerate(((542, col(120, 40, 36)), (578, col(70, 76, 54)))):
        cv.fill([br.blob(sgx, lyy, 11, 11, 96 + k, 0.04, 24)], lc)
        cv.fill([br.blob(sgx - 3, lyy - 4, 4, 3, 98 + k, 0.1, 12)], mix(lc, GLOW_HOT, 0.6), 0.6)
    cv.fill([member([(sgx + 9, 520), (sgx + 9, 796)], 2.5)], lambda xx, yy, a: (toward_fog(mix(RUST_LIT, GLOW, 0.35), xx), 0.7))
    # 철판 위에 버려진 낡은 등(꺼짐, 옆으로 쓰러짐)
    llx = 2380.0
    cv.fill([[(llx - 16, 796), (llx + 16, 796), (llx + 13, 774), (llx - 13, 774)],
             br.tapered([(llx - 10, 774), (llx, 764), (llx + 10, 774)], 3, 3)], col(46, 34, 38))
    cv.fill([[(llx - 9, 792), (llx + 9, 792), (llx + 8, 778), (llx - 8, 778)]], col(110, 96, 110), 0.7)  # 흐린 유리
    cv.fill([member([(llx + 14, 794), (llx + 14, 776)], 2)], mix(RUST_LIT, GLOW, 0.4), 0.7)
    # 강둑 끊긴 철망: 기울어진 말뚝과 늘어진 철사(바람에 흔들릴 것 같은)
    fence_posts, wires = [], []
    fx0 = echo_x + 700
    posts = [(fx0 + i * 210, rng.uniform(-9, 7)) for i in range(5)]
    for i, (px, tilt) in enumerate(posts):
        if i == 3:
            tilt = -24  # 하나는 크게 기울었다
        top = (px + math.sin(math.radians(tilt)) * 120, 800 - math.cos(math.radians(tilt)) * 120)
        fence_posts.append(br.tapered([(px, 804), top], 8, 6))
        posts[i] = (px, tilt, top)
    for k, dy in enumerate((0.25, 0.6)):
        for i in range(len(posts) - 1):
            if i == 2 and k == 0:
                continue  # 끊긴 칸
            (ax, _, at), (bx2, _, bt) = posts[i], posts[i + 1]
            pa_ = (ax + (at[0] - ax) * (1 - dy), 804 + (at[1] - 804) * (1 - dy))
            pb_ = (bx2 + (bt[0] - bx2) * (1 - dy), 804 + (bt[1] - 804) * (1 - dy))
            mids = [(pa_[0] + (pb_[0] - pa_[0]) * t, pa_[1] + (pb_[1] - pa_[1]) * t + math.sin(t * math.pi) * 14) for t in np.linspace(0, 1, 12)]
            wires.append(br.tapered(mids, 1.4, 1.4))
    (ax, _, at) = posts[2]
    wires.append(br.tapered([(at[0], at[1] + 18), (at[0] + 50, at[1] + 70), (at[0] + 70, 800)], 1.4, 1.2))  # 끊겨 늘어진 철사
    cv.fill(fence_posts, col(36, 30, 42))
    cv.fill(wires, mix(col(90, 80, 96), GLOW, 0.2), 0.8)
    # 안개 속 표지판 기둥(판은 장소 씬 Fx_Sign이 매달아 흔든다)
    spx = echo_x + 2380
    cv.fill([br.tapered([(spx, 804), (spx + 2, 600)], 9, 7), br.tapered([(spx - 4, 606), (spx + 70, 606)], 5, 5)], col(34, 28, 40))
    # 강둑 갈대: 이삭이 노을에 빛난다
    reeds, heads = [], []
    x = bank_top + 160
    while x < w:
        if abs(x - echo_x) < 140:
            x += 160
            continue
        kind = rng.choice(["tall", "low", "sparse"])  # 무더기마다 키·넓이·밀도가 다르다
        n_, hmin, hmax, spread = {"tall": (10, 150, 240, 16), "low": (12, 50, 110, 34), "sparse": (5, 90, 200, 40)}[kind]
        for _ in range(rng.randint(n_ // 2, n_)):
            bx = x + rng.gauss(0, spread)
            hh = rng.uniform(hmin, hmax)
            lean = rng.uniform(-36, 8)
            path = [(bx, 800), (bx + lean * 0.3, 800 - hh * 0.6), (bx + lean, 800 - hh)]
            reeds.append(br.tapered(path, 3.2, 1.0))
            if rng.random() < 0.6:
                hx, hy = path[-1]
                heads.append(br.blob(hx, hy + 10, 4, 14, rng.randint(0, 9999), 0.15, 16))
        x += rng.uniform(240, 1100)
    cv.fill(reeds, col(28, 28, 44))
    cv.fill(heads, mix(col(120, 96, 110), GLOW, 0.35))
    layers["props"] = cv.layer(0.0, 8)

    # ---------------------------------------------------------------- 앞: 흐린 트러스 사재(철교 위), 갈대(강둑), 땅 안개
    w = pa.layer_width(width, "front")
    cv = br.Canvas(w, "front")
    rng = br.rng_for("bridge", "front")
    # 예전 앞 층의 굵은 세로 트러스 기둥은 걷었다(#158 — 하윤 위를 가로질러 거슬렸다). 앞 층은 강둑 갈대와 땅 안개뿐이라
    # 장소 씬 Fx_Sway(LayerSway)로 흔들 수 있다.
    reeds = []
    x = lx(bank_top, "front") + 500
    while x < w:
        for _ in range(rng.randint(5, 9)):
            bx = x + rng.gauss(0, 24)
            hh = rng.uniform(70, 150)  # 화면 아래 가장자리에만 고개를 내민다 — 강둑 앞면·하윤 발밑·등불 물그림자를 가로지르지 않게
            lean = rng.uniform(-50, 10)
            reeds.append(br.tapered([(bx, H + 30), (bx + lean * 0.4, H + 30 - hh * 0.6), (bx + lean, H + 30 - hh)], 6, 1.5))
            if rng.random() < 0.4:
                reeds.append(br.blob(bx + lean, H + 50 - hh, 7, 22, rng.randint(0, 9999), 0.15, 16))
        x += rng.uniform(1100, 2000)
    cv.fill(reeds, col(16, 16, 28), 0.92, blur=5)
    mist_band(cv, H - 30, 120, 0.14, 9, col(70, 64, 110))
    layers["front"] = cv.layer(0.0, 9)
    return layers
