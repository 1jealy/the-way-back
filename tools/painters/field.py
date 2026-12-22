"""2. 금빛 들판 (#157에서 예전 배치 없이 새로 그림 — docs/design.md "배경 화풍 기준", 붓 _brush.py).

느낄 것: 늦은 오후, 끝없이 넓은 금빛 들. 해는 앞(오른쪽) 낮은 곳에 있어 모든 것이 역광이다 —
들풀 끝·나무 머리·전봇대 오른쪽 가장자리가 금빛으로 빛나고, 그늘 쪽은 따뜻한 보랏빛.
명암 세 단: 해 둘레 하늘과 지평선 안개가 가장 밝고, 언덕·밭이 중간, 전봇대·정류장 그늘·맨 앞 풀이 어둡다.
초점은 하나 — 오른쪽 낮은 해와 그 빛에 녹아드는 지평선. 걸을수록 해가 화면 가운데로 다가온다.
장면마다 시선:
- 2-1 들판: 멀리까지 이어진 전봇대 줄(가까운 큰 기둥 + 언덕을 따라 작아지는 기둥).
- 2-2 바람이 지나가는 길: 언덕 위 커다란 참나무 한 그루(지도를 펼치는 자리 뒤).
- 2-3 날아간 지도: 넓게 트인 하늘(연이 오를 자리)과 먼 풍차.
- 2-5 정류장: 붉은 기와 지붕 작은 정류장, 3시 17분에 멈춘 시계, 시간표 판(Look_2-5_Timetable x 9174).
- 2-6 전봇대 끝: 전봇대 줄이 오른쪽 뒤로 꺾여 철길 둑으로 간다.

게임 자리와 맞춘 것(바꾸면 장소 씬도 같이):
- 지도가 걸리는 덤불 placeholder_art.FIELD_SNAGS(5000·5900·6800), 땅 위.
- 정류장 가운데 = 마커 2-5(Sit_2-5 벤치, 앉는 판 윗면 y 696), 시간표 판 가운데 x 9174.
- 땅(하윤 발 y 810)은 흙길. 길 위·아래 들풀은 게임 풀숲(GrassField)이 덮으니 땅 층은 그 풀과 같은 금빛 계열로 바탕만 깐다.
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
GY = 792.0                       # 흙길 윗가장자리(하윤 발 810은 길 위)

LIGHT = col(255, 218, 150)       # 늦은 오후 해빛
LIGHT_HOT = col(255, 244, 214)
HAZE = col(248, 214, 166)        # 지평선 금빛 공기(먼 층이 녹는 색)
SHADE = col(110, 84, 110)        # 역광 그늘의 보랏빛
SUN = (1900.0, 405.0)            # 하늘 층에서 해 자리(키 큰 풀숲 위로 보이게 조금 높게)

FOG = {"horizon": 0.66, "far": 0.54, "hills": 0.34, "mid": 0.12, "near": 0.0}   # 먼 층은 밝은 안개, 가까운 층은 그대로


FX_ANCHORS: dict = {}   # 움직이는 부품 자리(층 좌표). 그릴 때 찍어 준다 — 장소 씬 Fx_* 노드와 맞춘다.


def _sails_sprite() -> None:
    """풍차 날개(#158): 장소 씬이 돌리는 따로 된 그림 sprite_field_sails.png(가운데가 축).
    역광이라 날개는 어두운 실루엣, 오른쪽 가장자리에 빛 테. 살 사이 천은 반투명."""
    S = 240
    cv = br.Canvas(S, "sails")
    c0 = (S / 2, S / 2)
    frames, cloth = [], []
    for k in range(4):
        a = math.radians(28 + k * 90)
        ca, sa = math.cos(a), math.sin(a)
        nx, ny = -sa, ca
        p = lambda d, o: (c0[0] + ca * d + nx * o, c0[1] + sa * d + ny * o)   # noqa: E731
        frames.append(br.tapered([p(6, 0), p(112, 0)], 5, 3))
        frames.append(br.tapered([p(26, 0), p(26, 20)], 2.5, 2.5))
        frames.append(br.tapered([p(110, 0), p(110, 20)], 2.5, 2.5))
        frames.append(br.tapered([p(26, 20), p(110, 20)], 2.5, 2.5))
        for d in (47, 68, 89):
            frames.append(br.tapered([p(d, 0), p(d, 20)], 1.5, 1.5))
        cloth.append([p(26, 2), p(110, 2), p(110, 19), p(26, 19)])
    body = fogged(col(110, 92, 90), "hills")
    cv.fill(cloth, fogged(col(176, 150, 136), "hills"), 0.55)
    cv.fill([[(x + 1.5, y - 1) for x, y in q] for q in frames], fogged(LIGHT_HOT, "hills"), 0.8)
    cv.fill(frames, body)
    cv.fill([br.blob(*c0, 7, 7, 5, 0.05, 16)], fogged(col(80, 66, 66), "hills"))
    img = cv.image(grain=0).crop((0, 0, S, S))
    out = pa.OUT_DIR / "field"
    out.mkdir(parents=True, exist_ok=True)
    img.save(out / "sprite_field_sails.png", optimize=True)


def fogged(c, layer: str, yy=None):
    f = FOG[layer]
    if yy is not None:   # 아래(땅에 가까운 공기)일수록 더 뿌옇다
        f = np.clip(f + smooth(420, 760, yy) * 0.25 * (1 - f), 0, 1)[..., None]
    return mix(c, HAZE, f)


def crest(band):
    """edge_band 다각형의 위 가장자리(x 배열, y 배열)."""
    pts = band[:-2]
    return np.array([p[0] for p in pts]), np.array([p[1] for p in pts])


def sun_x_in(layer: str, w: float) -> float:
    """층마다 해가 있는 쪽의 x(역광 테를 해 가까이서 더 밝게). 하늘 층 해 자리를 비율로 옮긴다."""
    return SUN[0] / pa.layer_width(11520, "sky") * w


def hill_fill(top, bottom, layer, xs, ys, seed, rim=0.7, rim_w=16.0, tex=0.12, sunx=None, w=1.0):
    """언덕 몸: 위에서 아래로 top → bottom, 능선에 금빛 테(역광), 결. 해에 가까운 능선일수록 테가 넓고 밝다."""
    def f(xx, yy, a):
        ry = np.interp(xx, xs, ys)
        d = yy - ry
        c = mix(top, bottom, smooth(0, 260, d)[..., None])
        n = br.noise2(xx, yy, 90, 22, seed, 3)
        c = c * (1 + tex * (n - 0.5) * 2)[..., None]
        near_sun = 1.0 if sunx is None else 0.55 + 0.45 * np.exp(-((xx - sunx) / (w * 0.35)) ** 2)
        c = mix(c, LIGHT_HOT, (smooth(rim_w, 0, d) * rim * near_sun)[..., None])
        return fogged(c, layer, yy)
    return f


def lit_shape(cv: br.Canvas, polys, body, layer, rim_col=None, dx=3.0, dy=-3.0, rim=0.9, yy_fog=False):
    """역광 실루엣: 해 쪽(오른쪽 위)으로 조금 민 금빛 모양을 먼저 깔고 몸을 덮어 가장자리에 빛 테를 남긴다."""
    rc = rim_col if rim_col is not None else LIGHT_HOT
    cv.fill([[(x + dx, y + dy) for x, y in p] for p in polys], fogged(mix(body, rc, rim), layer))
    cv.fill(polys, body if callable(body) else fogged(body, layer))


def crowns(cv: br.Canvas, rng, layer, pts, rmin, rmax, colors, rim=0.85, flat=0.0, branches=0):
    """나무 머리(역광, #158에서 다시 그림): 잎 덩이 여럿이 돔을 이루고, 덩이마다 위 가장자리가 잔 잎으로
    오돌토돌하다. 덩이마다 해 쪽(오른쪽 위)에 빛 받은 머리, 아래는 보랏빛 그늘. 덩이 사이로 가지가 보인다.
    빛 테(역광)를 먼저 다 깔고 몸을 덮는다 — 덩이 사이 안쪽 경계에는 테가 안 남는다."""
    items = []
    for x, y in pts:
        r = rng.uniform(rmin, rmax)
        base = colors[rng.randrange(len(colors))]
        clusters = []
        n = rng.randint(5, 8)
        for i in range(n):
            u = (i + 0.5) / n * 2 - 1 + rng.uniform(-0.15, 0.15)
            cx = x + u * r * 0.85
            cy = y - r * (0.7 + 0.5 * (1 - u * u)) * (1 - flat * 0.4) + rng.uniform(-0.12, 0.12) * r
            clusters.append((cx, cy, r * rng.uniform(0.36, 0.52)))
        clusters.append((x + rng.uniform(-0.15, 0.15) * r, y - r * (1.25 - flat * 0.4), r * rng.uniform(0.38, 0.5)))
        polys, caps = [], []
        for cx, cy, rc in clusters:
            polys.append(br.blob(cx, cy, rc * 1.12, rc * 0.92, rng.randint(0, 9999), 0.12, 44))
            for _ in range(6 if rc > 8 else 3):   # 잔 잎(위 가장자리)
                a = rng.uniform(-math.pi * 0.95, -math.pi * 0.05)
                polys.append(br.blob(cx + math.cos(a) * rc * 1.02, cy + math.sin(a) * rc * 0.86,
                                     rc * 0.26, rc * 0.21, rng.randint(0, 9999), 0.2, 16))
            caps.append(br.blob(cx + rc * 0.22, cy - rc * 0.3, rc * 0.66, rc * 0.48, rng.randint(0, 9999), 0.2, 28))
        picks = sorted(clusters[:n], key=lambda q: abs(q[0] - x))[-branches:] if branches else []
        limbs = [br.tapered([(x, y - r * 0.3), (cx, cy + rc * 0.35)], max(1.5, r * 0.07), max(0.8, r * 0.03))
                 for cx, cy, rc in picks]   # 덩이 사이로 살짝 보이는 굵은 가지(바깥 덩이로)
        items.append((x, y, r, base, polys, caps, limbs, rng.randint(0, 9999)))
    for x, y, r, base, polys, caps, branches, bs in items:
        k = max(1.5, r * 0.06)
        cv.fill([[(px + k, py - k * 0.8) for px, py in p] for p in polys], fogged(mix(base, LIGHT_HOT, rim), layer))
    for x, y, r, base, polys, caps, branches, bs in items:
        cv.fill(branches, fogged(mix(base, SHADE, 0.75) * 0.7, layer))
    for x, y, r, base, polys, caps, branches, bs in items:
        cy = y - r

        def f(xx, yy, a, base=base, cy=cy, r=r, bs=bs):
            n = br.noise2(xx, yy, 5 + r * 0.12, 5 + r * 0.12, bs, 3)
            c = base * (0.88 + 0.2 * n)[..., None]
            c = mix(c, mix(c, SHADE, 0.55), smooth(cy - r * 0.5, cy + r * 0.9, yy)[..., None] * 0.75)
            return fogged(c, layer)
        cv.fill(polys, f)
        lit = mix(base, LIGHT, 0.6)

        def g(xx, yy, a, lit=lit, bs=bs, r=r):
            n = br.noise2(xx, yy, 4 + r * 0.1, 4 + r * 0.1, bs + 3, 3)
            return fogged(lit * (0.94 + 0.12 * n)[..., None], layer), smooth(0.22, 0.5, n)
        cv.fill(caps, g, 0.8, blur=max(0.6, r * 0.03))


def tree_crown(cv: br.Canvas, cx, cy, rx, ry, seed, layer, lit, mid, dark, holes=0.5, rim=0.9, droop=0.25):
    """나무 머리 한 덩어리(#163 평가 1회차 — 공 쌓은 솜뭉치 대신): 잎 무리를 하나의 실루엣으로 합쳐 한 번에 칠한다.
    외곽은 잎 무리 끝이 톱니처럼 들쭉날쭉하고, 명암은 해 쪽(오른쪽 위) 밝음·가운데·왼쪽 아래 그늘 세 단.
    안쪽 군데군데 하늘이 비치는 틈(holes), 역광 금빛 테는 해 쪽 가장자리에만."""
    rng = br.rng_for("field", "crown", seed)
    polys = [br.blob(cx, cy + ry * 0.05, rx * 0.86, ry * 0.8, seed, 0.18, 64)]
    n = int(14 + rx / 9)
    for i in range(n):   # 둘레의 잎 무리(아래쪽은 처진다)
        a = math.pi + (i + rng.uniform(-0.3, 0.3)) / n * math.pi * 2
        s = math.sin(a)
        r = rng.uniform(0.12, 0.34) * rx
        px = cx + math.cos(a) * rx * rng.uniform(0.7, 1.0)
        py = cy + s * ry * rng.uniform(0.7, 0.92) + (droop * ry if s > 0.3 else 0)
        polys.append(br.blob(px, py, r, r * rng.uniform(0.6, 0.85), rng.randint(0, 9999), 0.3, 28))
        for _ in range(3):   # 잔 잎 끝(톱니)
            b = a + rng.uniform(-0.35, 0.35)
            q = r * rng.uniform(0.25, 0.42)
            polys.append(br.blob(px + math.cos(b) * r * 0.95, py + math.sin(b) * r * 0.75, q, q * 0.7, rng.randint(0, 9999), 0.5, 12))
    hs = seed + 77

    def hole_am(xx, yy):
        n_ = br.noise2(xx, yy, rx * 0.12, ry * 0.16, hs, 3)
        inner = smooth(1.05, 0.6, np.hypot((xx - cx) / rx, (yy - cy) / ry))   # 가장자리 안쪽에만
        return 1 - smooth(0.66, 0.72, n_) * inner * holes

    k = max(1.5, rx * 0.014)

    def rimf(xx, yy, a):
        side = smooth(cx - rx * 0.3, cx + rx * 0.7, xx) * smooth(cy + ry * 0.6, cy - ry * 0.4, yy)
        c = fogged(mix(mid, LIGHT_HOT, rim * 0.8), layer)
        return c, side * hole_am(xx - k, yy + k * 0.8)
    cv.fill([[(px + k, py - k * 0.8) for px, py in p] for p in polys], rimf)

    def body(xx, yy, a):
        n1 = br.noise2(xx, yy, rx * 0.4, ry * 0.35, seed + 5, 3)   # 잎 무리 덩이(크게)
        n2 = br.noise2(xx, yy, 7, 6, seed + 6, 2)                     # 잎 결
        t = 0.55 * (xx - cx) / rx - 0.8 * (yy - cy) / ry + (n1 - 0.5) * 0.7 + 0.1
        c = mix(dark, mid, smooth(-0.85, -0.15, t)[..., None])
        c = mix(c, lit, smooth(0.15, 0.65, t)[..., None])
        c = c * (0.92 + 0.14 * n2)[..., None]
        return fogged(c, layer), hole_am(xx, yy)
    cv.fill(polys, body)
    return polys


def pole(cv: br.Canvas, x, base, h, w, layer, body, arm=True):
    """전봇대: 가늘어지는 기둥, 오른쪽(해 쪽)에 빛 테, 가로대와 애자."""
    top = base - h
    shaft = br.tapered([(x, base), (x + w * 0.1, top)], w, w * 0.72)
    lit_shape(cv, [shaft], body, layer, dx=max(1.0, w * 0.18), dy=0, rim=0.75)
    if arm:
        aw = h * 0.085
        bar = br.tapered([(x - aw, top + h * 0.07), (x + aw, top + h * 0.065)], max(2, w * 0.45), max(2, w * 0.4))
        lit_shape(cv, [bar], body, layer, dx=0, dy=-max(1, w * 0.12), rim=0.6)
        ins = [br.blob(x + s * aw * 0.8, top + h * 0.055, max(1.5, w * 0.2), max(2, w * 0.28), int(x) + s, 0.05, 14) for s in (-1, 1)]
        cv.fill(ins, fogged(col(214, 220, 214), layer))
        return [(x - aw * 0.8, top + h * 0.05), (x + aw * 0.8, top + h * 0.05)]
    return [(x, top + h * 0.04), (x, top + h * 0.04)]


def wires(cv: br.Canvas, tops, sag, width, color, alpha=0.85):
    for side in (0, 1):
        for (a, b) in zip(tops, tops[1:]):
            (xa, ya), (xb, yb) = a[side], b[side]
            pts = [(xa + (xb - xa) * t, ya + (yb - ya) * t + sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, 24)]
            cv.fill([br.tapered(pts, width, width)], color, alpha)


def grass_tuft(cv: br.Canvas, rng, x, base, scale, dark, lit, n=14, lean=-0.25):
    """들풀 한 포기: 끝이 해빛에 빛나는 가는 잎이 부채꼴로 벌어진다."""
    blades, tips = [], []
    for _ in range(n):
        bx = x + rng.gauss(0, 18 * scale)
        h = rng.uniform(70, 170) * scale
        ang = math.radians(-90 + rng.gauss(lean * 50, 18))
        bend = rng.uniform(-0.3, 0.1)
        pts = []
        for t in np.linspace(0, 1, 8):
            a = ang + bend * t
            pts.append((bx + math.cos(a) * h * t + lean * 30 * scale * t * t, base + math.sin(a) * h * t))
        blades.append(br.tapered(pts, rng.uniform(4, 7) * scale, 0.6))
        tips.append(br.tapered(pts[5:], rng.uniform(2.5, 4) * scale, 0.5))
    cv.fill(blades, dark)
    cv.fill(tips, lit, 0.85)


# ---------------------------------------------------------------- 길가 소품(#163)
# 들풀(게임 풀숲)이 허리까지 덮으니, 보이려면 풀 위로 올라와야 한다. 매달린 것(간판·목도리)은 장소 씬 Swing이 흔든다.
SIGN_X = 2150.0          # 갈림길 이정표(2-1 다음, 하윤 머리 뒤에 겹치지 않게 #163 평가 1회차에서 옮김)
SCARECROW_X = 4330.0     # 허수아비(2-3 날아간 지도 앞 빈 들판 — 2-2 하윤 바로 뒤에서 #163 평가 1회차에 옮김)
CHURN_X = 9660.0         # 우유통 받침대(정류장 오른쪽)
WOOD = col(92, 66, 52)


def signpost(cv: br.Canvas, x: float) -> None:
    """나무 이정표: 기울어진 기둥, 방향 판 둘(화살 끝), 팔에 매달린 깡통 판(Swing — 여기는 고리만)."""
    base = GY + 6
    post = br.tapered([(x, base), (x + 4, base - 300)], 13, 10)
    boards = [
        [(x - 92, base - 286), (x + 70, base - 290), (x + 92, base - 274), (x + 70, base - 258), (x - 92, base - 256)],
        [(x + 86, base - 238), (x - 74, base - 236), (x - 96, base - 220), (x - 74, base - 204), (x + 86, base - 208)],
    ]
    arm = br.tapered([(x + 2, base - 192), (x + 70, base - 190)], 6, 5)
    lit_shape(cv, [post, arm], WOOD, "near", dx=2.5, dy=-1, rim=0.75)
    lit_shape(cv, boards, col(132, 96, 66), "near", dx=2, dy=-2, rim=0.7)
    grains = []
    for k, b in enumerate(boards):
        y0 = b[0][1] + 10
        for dy in (0, 9, 17):
            grains.append(br.tapered([(b[0][0] + 10, y0 + dy), (b[2][0] - 18, y0 + dy + 1)], 1.2, 1.0))
    cv.fill(grains, col(86, 60, 44), 0.6)
    cv.fill([br.blob(x + 62, base - 186, 3.2, 3.2, 41, 0.05, 12)], col(60, 46, 40))   # 고리
    grass_tuft(cv, br.rng_for("field", "signtuft"), x, base + 2, 0.7, col(150, 104, 48), col(252, 220, 140), 12)


def scarecrow(cv: br.Canvas, x: float) -> None:
    """허수아비: 십자 막대, 짚 머리에 낡은 모자, 헐렁한 외투(팔 끝에서 짚이 삐져나온다). 목도리는 Swing."""
    base = GY + 8
    body_c = col(128, 104, 80)   # 들판 그늘색(검은 덩어리로 튀지 않게), 해 쪽 금빛 테
    pole_ = br.tapered([(x, base), (x - 2, base - 330)], 10, 8)
    arm = br.tapered([(x - 98, base - 236), (x + 98, base - 240)], 7, 6)
    lit_shape(cv, [pole_, arm], WOOD, "near", dx=2, dy=-1, rim=0.7)
    coat = [(x - 46, base - 250), (x + 44, base - 252), (x + 96, base - 246), (x + 96, base - 226), (x + 40, base - 222),
            (x + 48, base - 120), (x + 20, base - 128), (x, base - 116), (x - 22, base - 128), (x - 50, base - 118),
            (x - 40, base - 222), (x - 96, base - 226), (x - 96, base - 244)]
    lit_shape(cv, [coat], body_c, "near", dx=3, dy=-2, rim=0.8)
    patches = [br.blob(x - 18, base - 170, 12, 10, 42, 0.2, 14), br.blob(x + 26, base - 200, 9, 8, 43, 0.2, 14)]
    cv.fill(patches, col(150, 92, 64), 0.85)
    straw = []
    rng = br.rng_for("field", "straw")
    for sx, sy in ((x - 98, base - 236), (x + 98, base - 240), (x, base - 120)):
        for _ in range(7):
            a = rng.uniform(0, math.tau)
            ln = rng.uniform(8, 18)
            straw.append(br.tapered([(sx, sy), (sx + math.cos(a) * ln, sy + abs(math.sin(a)) * ln * 0.8)], 2, 0.6))
    cv.fill(straw, col(236, 196, 112))
    head = br.blob(x, base - 278, 26, 28, 44, 0.12, 40)
    lit_shape(cv, [head], col(196, 150, 84), "near", dx=3, dy=-2, rim=0.9)
    hat = [br.blob(x, base - 300, 46, 8, 45, 0.1, 30), br.blob(x + 2, base - 318, 24, 20, 46, 0.12, 30, flat_bottom=base - 302)]
    lit_shape(cv, hat, col(100, 80, 66), "near", dx=3, dy=-2, rim=0.8)
    grass_tuft(cv, br.rng_for("field", "crowtuft"), x, base + 2, 0.8, col(150, 104, 48), col(252, 220, 140), 14)


def churn_stand(cv: br.Canvas, x: float) -> None:
    """우유통 받침대: 길가 나무 단(트럭이 실어 가던 자리) 위에 우유통 셋, 하나는 뚜껑이 열려 있다."""
    base = GY + 6
    top = base - 112
    legs = [br.tapered([(x + dx, base), (x + dx, top)], 9, 8) for dx in (-74, 74)]
    deck = [[(x - 92, top - 8), (x + 92, top - 8), (x + 92, top + 8), (x - 92, top + 8)]]
    lit_shape(cv, legs + deck, WOOD, "near", dx=2, dy=-2, rim=0.75)
    churns = []
    specs = ((-56, 22, 80, col(150, 146, 150)), (-8, 18, 66, col(128, 136, 150)), (42, 20, 74, col(158, 144, 132)))
    for k, (dx, cw, hgt, _c) in enumerate(specs):   # 셋이 키·폭·빛깔이 다르다(하나는 낮고 푸르스름, 하나는 녹이 슨)
        cx = x + dx
        tilt = (-2, 1, 3)[k]
        churns.append([(cx - cw, top - 8), (cx + cw, top - 8), (cx + cw + tilt * 0.3, top - 8 - hgt * 0.55),
                       (cx + cw * 0.55 + tilt, top - 8 - hgt * 0.8), (cx + cw * 0.55 + tilt, top - 8 - hgt),
                       (cx - cw * 0.55 + tilt, top - 8 - hgt), (cx - cw * 0.55 + tilt, top - 8 - hgt * 0.8),
                       (cx - cw + tilt * 0.3, top - 8 - hgt * 0.55)])
    for poly, (_, _, _, c) in zip(churns, specs):
        lit_shape(cv, [poly], c, "near", dx=3, dy=-1, rim=0.9)
    cv.fill([br.tapered([(x + dx - cw - 1, top - 8 - hgt * 0.5), (x + dx + cw + 1, top - 8 - hgt * 0.5)], 4, 4)
             for dx, cw, hgt, _ in specs[:2]], col(104, 98, 108))
    cv.fill([br.blob(x + 48, top - 36, 9, 14, 48, 0.4, 16)], col(150, 96, 70), 0.7)   # 녹 자국
    cv.fill([br.blob(x + 80, top - 13, 11, 5, 47, 0.1, 16)], col(170, 164, 170))   # 단 끝에 내려놓은 뚜껑(가운데 통이 열렸다)


def swing_sprites() -> None:
    """장소 씬 Swing이 흔드는 그림(맨 위 가운데가 매단 점): 이정표의 깡통 판, 허수아비 목도리."""
    out = pa.OUT_DIR / "field"
    out.mkdir(parents=True, exist_ok=True)
    # 깡통 판: 사슬 둘 + 녹슨 판, 해 쪽(오른쪽) 가장자리가 빛난다
    W, Hh = 80, 76
    cv = br.Canvas(W, "sign")
    chains = [br.tapered([(W / 2, 2), (W / 2 - 22, 26)], 2, 2), br.tapered([(W / 2, 2), (W / 2 + 22, 26)], 2, 2)]
    cv.fill(chains, col(70, 58, 56))
    plate = [(W / 2 - 30, 24), (W / 2 + 30, 25), (W / 2 + 29, 66), (W / 2 - 31, 64)]
    cv.fill([[(px + 2, py - 1) for px, py in plate]], LIGHT_HOT)

    def tin(xx, yy, a):
        n = br.noise2(xx, yy, 8, 6, 51, 3)
        c = mix(col(120, 112, 112), col(160, 96, 66), smooth(0.45, 0.8, n)[..., None])   # 녹
        return mix(c, LIGHT, (smooth(W / 2, W / 2 + 30, xx) * 0.35)[..., None])
    cv.fill([plate], tin)
    cv.fill([br.tapered([(W / 2 - 18, 38), (W / 2 + 16, 38)], 3, 3), br.tapered([(W / 2 - 14, 50), (W / 2 + 10, 50)], 3, 3)],
            col(70, 50, 46), 0.7)   # 지워진 글자 자국
    cv.image(grain=0).crop((0, 0, W, Hh)).save(out / "sprite_field_sign.png", optimize=True)
    # 목도리: 팔 끝에 묶여 늘어진 붉은 천 두 가닥(끝이 해어졌다)
    W, Hh = 40, 110
    cv = br.Canvas(W, "scarf")
    tails = [br.tapered([(W / 2, 4), (W / 2 - 3, 40), (W / 2 - 8, 74), (W / 2 - 12, 100)], 14, 9),
             br.tapered([(W / 2 + 2, 4), (W / 2 + 6, 36), (W / 2 + 4, 64), (W / 2 + 8, 86)], 12, 8)]
    cv.fill([[(px + 2, py) for px, py in t] for t in tails], mix(col(200, 70, 50), LIGHT_HOT, 0.6))

    def red(xx, yy, a):
        n = br.noise2(xx, yy, 6, 10, 52, 2)
        c = mix(col(150, 44, 40), col(196, 70, 52), n[..., None])
        return mix(c, col(110, 36, 40), smooth(20, 100, yy)[..., None] * 0.4)
    cv.fill(tails, red)
    cv.fill([br.blob(W / 2 + 1, 6, 8, 6, 53, 0.1, 16)], col(120, 36, 34))   # 매듭
    cv.image(grain=0).crop((0, 0, W, Hh)).save(out / "sprite_field_scarf.png", optimize=True)


def paint(width: float, markers: dict[str, float]) -> dict[str, pa.Layer]:
    mk = markers.get
    layers: dict[str, pa.Layer] = {}
    lx = pa.layer_x

    # ================= 하늘: 위는 맑은 파랑, 지평선으로 내려오며 복숭아빛·금빛. 해는 오른쪽 낮게.
    w = pa.layer_width(width, "sky")
    cv = br.Canvas(w, "sky")
    sx, sy = SUN
    cv.gradient_rect(-10, -10, w + 10, H + 10, [
        (0.0, col(80, 128, 192)), (0.22, col(124, 168, 214)), (0.38, col(184, 202, 218)),
        (0.5, col(242, 220, 188)), (0.62, col(252, 210, 154)), (1.0, col(246, 196, 140)),
    ])
    cv.fill([br.blob(sx, sy, 1500, 700, 1, 0.02)], col(255, 214, 160), 0.45, blur=200)   # 해 둘레 큰 빛
    cv.fill([br.blob(sx, sy, 520, 300, 2, 0.02)], col(255, 232, 190), 0.55, blur=110)
    rng = br.rng_for("field", "sky")
    rays = []
    for k in range(11):   # 옅은 빛살(구름 사이로)
        a = math.radians(150 + k * 22 + rng.uniform(-6, 6))
        a2 = a + math.radians(rng.uniform(2.5, 5))
        ln = rng.uniform(900, 1500)
        rays.append([(sx, sy), (sx + math.cos(a) * ln, sy + math.sin(a) * ln), (sx + math.cos(a2) * ln, sy + math.sin(a2) * ln)])
    cv.fill(rays, col(255, 240, 210), 0.12, blur=26)

    # 해: 원판이 아니라 작게 타는 밝은 점 + 크게 번지는 빛(#163 평가 1회차)
    cv.fill([br.blob(sx, sy, 210, 190, 4, 0.02)], col(255, 240, 206), 0.55, blur=70)
    cv.fill([br.blob(sx, sy, 70, 66, 5, 0.02)], col(255, 248, 228), 0.75, blur=26)
    cv.fill([br.blob(sx, sy, 20, 20, 3, 0.01, 48)], col(255, 253, 244), 1.0, blur=7)
    layers["sky"] = cv.layer(0, 21)

    # ================= 흐르는 구름(#158): 하늘 그림에서 빼고 띠로 따로 낸다(Fx_Clouds·Fx_Wisps가 민다).
    # 납작한 바닥의 노을 구름 — 위는 하늘빛 그늘, 바닥은 노을빛, 오른쪽(해 쪽) 가장자리가 금빛. 띠 양 끝이 이어진다.
    cv = br.Canvas(3600, "fx_clouds")
    # 납작한 붓 구름(#163, _brush.cloud): 들판 하늘에서 뽑은 색, 대비를 낮춰 하늘에 녹게. 윗면은 하늘빛 흰색,
    # 아랫면은 노을 복숭아빛, 해 쪽(오른쪽) 가장자리만 금빛. 높을수록 옅고 길게, 지평선 가까울수록 작고 납작하게.
    for k, (cx, cy, cw, ch, al) in enumerate([
            (300, 190, 560, 90, 0.8), (1000, 120, 700, 104, 0.78), (1560, 300, 420, 58, 0.72),
            (2350, 170, 620, 92, 0.78), (2780, 330, 360, 48, 0.66), (680, 380, 360, 44, 0.62),
            (1300, 430, 300, 32, 0.55), (2080, 420, 320, 36, 0.58), (3200, 140, 600, 86, 0.76),
            (3420, 392, 300, 40, 0.6)]):
        t = (cy - 120) / 320   # 0 = 높이, 1 = 지평선 가까이
        top = mix(col(244, 238, 240), col(252, 230, 206), t)
        bottom = mix(col(214, 196, 212), col(240, 196, 164), t)
        br.cloud(cv, cx, cy, cw, ch, 300 + k, top, bottom, rim=LIGHT_HOT, sun_dx=1.0, alpha=al, flat=0.26, tails=2)
    layers["fx_clouds"] = cv.layer(0, 31)
    cv = br.Canvas(3600, "fx_wisps")
    crng = br.rng_for("field", "wisps")
    wisps = []
    for _ in range(12):   # 높은 새털구름(줄무늬로 보이지 않게 드물게): 가늘고 긴 결(더 느리게 흐른다)
        cx_, cy_ = crng.uniform(0, cv.w), crng.uniform(40, 260)
        ln = crng.uniform(180, 520)
        wisps.append(br.tapered([(cx_, cy_), (cx_ + ln * 0.5, cy_ - crng.uniform(2, 10)), (cx_ + ln, cy_ + crng.uniform(-4, 6))],
                                crng.uniform(3, 8), 0.5))
    cv.fill(br.wrapped(wisps, cv.w), col(255, 246, 236), 0.28, blur=6)
    layers["fx_wisps"] = cv.layer(0, 32)

    # ================= 지평선: 아주 먼 산맥. 해 쪽은 빛에 녹아 거의 안 보인다.
    w = pa.layer_width(width, "horizon")
    cv = br.Canvas(w, "horizon")
    sxh = sun_x_in("horizon", w)
    band = br.edge_band(-20, w + 20, 470, 60, 31, 520, 8, down=False)
    xs, ys = crest(band)
    ys = ys - 40 * np.sin(xs / w * math.pi * 2.3 + 1.0)
    band = list(zip(xs.tolist(), ys.tolist())) + band[-2:]

    def mtn(xx, yy, a):
        ry = np.interp(xx, xs, ys)
        d = yy - ry
        c = mix(col(132, 140, 192), col(176, 160, 186), smooth(0, 180, d)[..., None])
        c = c * (0.94 + 0.12 * br.noise2(xx, yy, 80, 30, 32, 3))[..., None]
        c = mix(c, LIGHT_HOT, (smooth(10, 0, d) * 0.6)[..., None])
        c = fogged(c, "horizon", yy)
        return mix(c, HAZE, (0.55 * np.exp(-((xx - sxh) / 700) ** 2))[..., None])   # 해 앞은 빛에 녹는다
    cv.fill([band], mtn)
    cv.fill([br.edge_band(-20, w + 20, 540, 16, 33, 400, 10, down=False, far=700)], HAZE, 0.6, blur=30)
    layers["horizon"] = cv.layer(1.8, 22)

    # ================= 먼 언덕: 언덕 위 마을과 첨탑, 포플러 줄, 산자락 숲. 금빛 안개에 반쯤 잠긴다.
    w = pa.layer_width(width, "far")
    cv = br.Canvas(w, "far")
    rng = br.rng_for("field", "far")
    sxf = sun_x_in("far", w)
    band = br.edge_band(-20, w + 20, 520, 34, 41, 420, 8, down=False)
    xs, ys = crest(band)
    cv.fill([band], hill_fill(col(122, 104, 138), col(170, 136, 132), "far", xs, ys, 42, 0.6, 10, sunx=sxf, w=w))
    gy = lambda x: float(np.interp(x, xs, ys))   # noqa: E731
    # 산자락 숲: 어두운 덩어리 띠
    woods = []
    for _ in range(int(w / 600)):
        fx = rng.uniform(0, w)
        for _ in range(rng.randint(10, 20)):
            tx = fx + rng.uniform(-180, 180)
            woods.append(br.blob(tx, gy(tx) + rng.uniform(16, 50), rng.uniform(10, 18), rng.uniform(8, 14), rng.randint(0, 9999), 0.3, 24))
    cv.fill(woods, fogged(col(110, 104, 120), "far"))
    # 언덕 위 마을: 벽은 해 쪽이 밝고 지붕은 붉다, 가운데 첨탑
    vfog = lambda c: mix(c, HAZE, 0.28)   # noqa: E731  마을은 덜 흐리게(먼 언덕의 작은 초점)
    for vi, vx in enumerate((lx(1500, "far"), lx(6400, "far"))):
        walls, roofs, lit, wins = [], [], [], []
        base = gy(vx)
        nh = rng.randint(8, 11) if vi == 0 else rng.randint(4, 6)   # 둘째 마을은 작은 마을(첨탑 대신 네모 종탑)
        for k in range(nh):
            hx = vx + (k - nh / 2) * rng.uniform(24, 38) + (0 if vi == 0 else rng.uniform(-10, 10))
            hb = gy(hx) + 6
            hw, hh = rng.uniform(13, 20), rng.uniform(18, 30)
            walls.append([(hx - hw, hb), (hx - hw, hb - hh), (hx + hw, hb - hh), (hx + hw, hb)])
            lit.append([(hx + hw * 0.25, hb), (hx + hw * 0.25, hb - hh), (hx + hw, hb - hh), (hx + hw, hb)])
            roofs.append([(hx - hw - 3, hb - hh), (hx - hw * 0.2, hb - hh - hw * 1.0), (hx + hw * 0.2, hb - hh - hw * 1.0), (hx + hw + 3, hb - hh)])
            for wx in (hx - hw * 0.5, hx + hw * 0.45):
                if rng.random() < 0.6:
                    wins.append(br.blob(wx, hb - hh * 0.55, 2.2, 3.0, rng.randint(0, 999), 0.05, 10))
        if vi == 0:
            spire = [(vx - 10, base - 10), (vx - 10, base - 70), (vx, base - 128), (vx + 10, base - 70), (vx + 10, base - 10)]
            spire_lit = [(vx + 2, base - 10), (vx + 2, base - 70), (vx, base - 128), (vx + 10, base - 70), (vx + 10, base - 10)]
        else:
            tx_ = vx + 40
            spire = [(tx_ - 12, base - 6), (tx_ - 12, base - 66), (tx_ - 15, base - 70), (tx_, base - 84), (tx_ + 15, base - 70),
                     (tx_ + 12, base - 66), (tx_ + 12, base - 6)]
            spire_lit = [(tx_ + 3, base - 6), (tx_ + 3, base - 66), (tx_ + 15, base - 70), (tx_ + 12, base - 66), (tx_ + 12, base - 6)]
        cv.fill(walls + [spire], vfog(col(170, 140, 146)))
        cv.fill(lit + [spire_lit], vfog(col(240, 206, 168)))
        cv.fill(roofs, vfog(col(180, 98, 86)))
        cv.fill(wins, col(255, 214, 140), 0.9)
    pops = []
    x = 100.0
    while x < w:   # 포플러 줄(길을 따라 선 키 큰 나무)
        if rng.random() < 0.55:
            for k in range(rng.randint(3, 8)):
                px = x + k * rng.uniform(26, 34)
                h = rng.uniform(34, 82)
                b = gy(px) + 6
                wr = rng.uniform(0.11, 0.24) if rng.random() < 0.8 else rng.uniform(0.3, 0.42)   # 가끔 둥근 나무가 섞인다
                pops.append(br.blob(px, b - h * 0.5, h * wr, h * 0.5, rng.randint(0, 9999), rng.uniform(0.1, 0.25), 32))
        x += rng.uniform(260, 620)
    lit_shape(cv, pops, col(128, 122, 120), "far", dx=1.5, dy=-1, rim=0.7)
    cv.fill([br.edge_band(-20, w + 20, 590, 18, 43, 300, 10, down=False, far=720)], HAZE, 0.55, blur=26)
    layers["far"] = cv.layer(1.0, 23)

    # ================= 구릉: 조각보 밭(그루터기 금빛·갈아엎은 갈색·늦은 풀빛), 산울타리, 풍차, 철길 둑(2-6)
    w = pa.layer_width(width, "hills")
    cv = br.Canvas(w, "hills")
    rng = br.rng_for("field", "hills")
    sxh = sun_x_in("hills", w)
    band = br.edge_band(-20, w + 20, 560, 30, 51, 520, 8, down=False)
    xs, ys = crest(band)
    gy = lambda x: float(np.interp(x, xs, ys))   # noqa: E731
    cv.fill([band], hill_fill(col(196, 158, 96), col(176, 132, 84), "hills", xs, ys, 52, 0.75, 12, sunx=sxh, w=w))
    tints = [col(214, 172, 92), col(168, 150, 82), col(176, 128, 86), col(222, 190, 112), col(190, 140, 80)]
    x = -40.0
    patches, hedges = [], []
    while x < w:   # 밭 조각: 비스듬한 경계, 갈아엎은 밭에는 고랑
        fw = rng.uniform(240, 520)
        sl = rng.uniform(-120, 120)
        c = tints[rng.randrange(len(tints))]
        y0, y1 = gy(x) + 12, gy(x + fw) + 12
        poly = [(x, y0), (x + fw, y1), (x + fw + sl, 760), (x + sl, 760)]
        seed = rng.randint(0, 9999)
        plough = c is tints[2]

        def pf(xx, yy, a, c=c, seed=seed, plough=plough, x=x, fw=fw):
            n = br.noise2(xx, yy, 60, 14, seed, 3)
            cc = c * (0.9 + 0.2 * n)[..., None]
            if plough:   # 고랑: 비스듬한 줄
                s = np.sin((xx - x) / fw * 40 + yy * 0.05)
                cc = cc * (0.9 + 0.1 * s)[..., None]
            cc = mix(cc, LIGHT, (smooth(0.62, 0.8, n) * 0.25)[..., None])
            return fogged(cc, "hills", yy)
        patches.append((poly, pf))
        hedges.append(br.tapered([(x, y0 - 2), (x + sl * 0.5, (y0 + 760) / 2), (x + sl, 760)], 6, 10))
        x += fw
    for poly, pf in patches:
        cv.fill([poly], pf)
    cv.fill(hedges, fogged(col(110, 96, 66), "hills"), 0.85)
    rng2 = br.rng_for("field", "hills_trees")
    pts = []
    x = 60.0
    while x < w:   # 밭 경계 나무 줄과 작은 숲
        run = rng2.uniform(200, 520)
        tx = x
        while tx < min(x + run, w):
            pts.append((tx, gy(tx) + 8))
            tx += rng2.uniform(20, 34)
        x += run + rng2.uniform(300, 800)
    crowns(cv, rng2, "hills", pts, 14, 26, [col(132, 116, 64), col(150, 112, 58), col(112, 104, 64)], 0.8)
    # 농가 둘(흰 벽·붉은 지붕)
    for fx in (lx(3600, "hills"), lx(8300, "hills")):
        b = gy(fx) + 22
        wall = [(fx - 30, b), (fx - 30, b - 26), (fx + 30, b - 26), (fx + 30, b)]
        roof = [(fx - 36, b - 26), (fx - 12, b - 48), (fx + 14, b - 48), (fx + 36, b - 26)]
        cv.fill([wall], fogged(col(214, 196, 178), "hills"))
        cv.fill([[(fx + 6, b), (fx + 6, b - 26), (fx + 30, b - 26), (fx + 30, b)]], fogged(col(250, 228, 196), "hills"))
        cv.fill([[(fx + 12, b - 40), (fx + 12, b - 58), (fx + 20, b - 58), (fx + 20, b - 34)]], fogged(col(150, 96, 80), "hills"))
        lit_shape(cv, [roof], col(170, 82, 64), "hills", dx=1.5, dy=-1.5, rim=0.6)
        FX_ANCHORS.setdefault("chimneys", []).append((round(fx + 16), round(b - 60)))
    # 풍차(2-3 하늘 쪽, 멀리)
    mx = lx(7600, "hills")   # 2-3 연이 오르는 하늘과 겹치지 않게 오른쪽으로(#163 평가 1회차)
    mb = gy(mx) + 10
    tower = [(mx - 26, mb), (mx - 16, mb - 134), (mx + 16, mb - 134), (mx + 26, mb)]
    lit_shape(cv, [tower], col(206, 186, 164), "hills", dx=3, dy=0, rim=0.5)
    cv.fill([[(mx - 21, mb - 134), (mx, mb - 158), (mx + 21, mb - 134)]], fogged(col(150, 84, 70), "hills"))
    cv.fill([br.blob(mx + 6, mb - 70, 4, 6, 57, 0.05, 12)], fogged(col(90, 70, 70), "hills"))   # 작은 창
    hub = (mx - 3, mb - 142)
    _sails_sprite()
    FX_ANCHORS["windmill_hub"] = hub
    # 양 떼(풀빛 조각 위)
    for _ in range(3):
        sx_ = rng.uniform(200, w - 600)
        sh = []
        for _ in range(rng.randint(4, 8)):
            px = sx_ + rng.uniform(-60, 60)
            sh.append(br.blob(px, gy(px) + rng.uniform(40, 70), 5, 3.4, rng.randint(0, 999), 0.15, 16))
        cv.fill(sh, fogged(col(246, 236, 216), "hills"))
    # 2-6: 철길 둑 — 낮은 풀 둑이 오른쪽으로 이어지고, 레일이 해빛에 반짝인다. 전봇대 줄이 둑을 따라 간다.
    rx = lx(10886, "hills") - 420
    exs = np.arange(rx - 260, w + 60, 8.0)
    rise = smooth(rx - 260, rx + 120, exs)
    eys = np.array([gy(x) for x in exs]) + 30 - 46 * rise + 3 * br.fbm1(exs, 54, 80, 3)
    emb = list(zip(exs.tolist(), eys.tolist())) + [(w + 60, 780), (rx - 260, 780)]

    def ef(xx, yy, a):
        ry = np.interp(xx, exs, eys)
        d = yy - ry
        n = br.noise2(xx, yy, 30, 8, 55, 3)
        c = mix(col(176, 150, 86), col(140, 116, 74), smooth(0, 40, d)[..., None]) * (0.9 + 0.2 * n)[..., None]
        c = mix(c, LIGHT_HOT, (smooth(5, 0, d) * 0.7)[..., None])
        return fogged(c, "hills", yy)
    cv.fill([emb], ef)
    rail = [(x, y - 3) for x, y in zip(exs.tolist(), eys.tolist()) if x > rx + 60]
    cv.fill([br.tapered(rail, 4, 4)], fogged(col(90, 74, 70), "hills"))
    cv.fill([br.tapered([(x, y - 1.5) for x, y in rail], 1.6, 1.6)], LIGHT_HOT, 0.95)
    etops = []
    for x in np.arange(rx + 120, w, 150.0):
        y = float(np.interp(x, exs, eys))
        etops.append(pole(cv, float(x), y + 2, 52, 2.6, "hills", col(110, 86, 74), arm=False))
    wires(cv, etops, 4, 0.9, fogged(col(100, 80, 72), "hills"), 0.6)
    cv.fill([br.edge_band(-20, w + 20, 640, 14, 53, 300, 10, down=False, far=760)], HAZE, 0.4, blur=22)
    layers["hills"] = cv.layer(0.5, 24)

    # ================= 가운데: 완만한 언덕, 2-2 큰 참나무, 둥근 건초, 작은 전봇대 줄(멀리까지)
    w = pa.layer_width(width, "mid")
    cv = br.Canvas(w, "mid")
    rng = br.rng_for("field", "mid")
    sxm = sun_x_in("mid", w)
    oak_x = lx(mk("2-2", 2803) + 220, "mid")
    band = br.edge_band(-20, w + 20, 610, 16, 61, 420, 8, down=False)
    xs, ys = crest(band)
    ys = ys - 70 * np.exp(-((xs - oak_x) / 520) ** 2)   # 2-2 언덕(참나무가 선 둔덕)
    band = list(zip(xs.tolist(), ys.tolist())) + band[-2:]
    gy = lambda x: float(np.interp(x, xs, ys))   # noqa: E731

    def midfill(xx, yy, a):
        ry = np.interp(xx, xs, ys)
        d = yy - ry
        c = mix(col(214, 168, 92), col(178, 128, 70), smooth(0, 160, d)[..., None])
        n = br.noise2(xx, yy, 70, 10, 62, 3)
        c = c * (0.9 + 0.2 * n)[..., None]
        stripe = 0.5 + 0.5 * np.sin(xx * 0.035 + yy * 0.32 + n * 3)   # 베어 낸 밭 결
        c = c * (0.95 + 0.07 * stripe)[..., None]
        c = mix(c, LIGHT_HOT, (smooth(12, 0, d) * 0.8)[..., None])
        c = mix(c, col(150, 132, 80), (smooth(660, 760, yy) * 0.45)[..., None])   # 아래(하윤 몸 뒤)는 올리브 그늘로
        return fogged(c, "mid", yy)
    cv.fill([band], midfill)
    # 멀리까지 이어진 작은 전봇대 줄(언덕 위)
    tops = []
    for x in np.arange(140, w, 240):
        b = gy(x) + 6
        tops.append(pole(cv, float(x), b, 70, 3.2, "mid", col(110, 84, 70)))
    wires(cv, tops, 6, 1.0, fogged(col(90, 70, 64), "mid"), 0.7)
    # 2-2 큰 참나무: 이 장소에서 가장 큰 나무(동그라미 1의 주인공). 줄기가 가늘어지며 휘고, 굵은 가지가 갈라져
    # 머리 속으로 들어간다. 머리는 하나의 불규칙한 실루엣(#163 평가 1회차) — 해 쪽 금빛 테, 세 단 명암, 하늘 틈.
    ob = gy(oak_x) + 10
    bark = col(78, 60, 56)
    shade_len = 560   # 그림자: 해 반대쪽(왼쪽)으로 길게
    cv.fill([[(oak_x - 34, ob + 4), (oak_x + 24, ob + 4), (oak_x - shade_len, ob + 30), (oak_x - shade_len - 120, ob + 26)]],
            col(96, 70, 62), 0.38, blur=7)
    limbs = [br.tapered([(oak_x - 26, ob + 6), (oak_x - 14, ob - 40), (oak_x - 2, ob - 90), (oak_x - 16, ob - 130)], 58, 26),
             br.tapered([(oak_x - 14, ob - 110), (oak_x - 60, ob - 140), (oak_x - 110, ob - 150), (oak_x - 170, ob - 178)], 24, 5),
             br.tapered([(oak_x - 8, ob - 116), (oak_x + 40, ob - 150), (oak_x + 96, ob - 160), (oak_x + 150, ob - 196)], 22, 5),
             br.tapered([(oak_x - 14, ob - 124), (oak_x - 22, ob - 180), (oak_x - 4, ob - 240)], 18, 5),
             br.tapered([(oak_x - 80, ob - 146), (oak_x - 100, ob - 190), (oak_x - 92, ob - 228)], 9, 3),
             br.tapered([(oak_x + 70, ob - 156), (oak_x + 66, ob - 200), (oak_x + 84, ob - 236)], 9, 3)]
    lit_shape(cv, limbs, bark, "mid", dx=3, dy=0, rim=0.7)
    mound = br.blob(oak_x - 24, ob + 8, 90, 16, 8, 0.25, 48, flat_bottom=ob + 30)
    cv.fill([mound], lambda xx, yy, a: fogged(mix(col(200, 156, 86), col(160, 116, 66), smooth(ob - 6, ob + 14, yy)[..., None]), "mid"))
    roots = [br.tapered([(oak_x - 40, ob - 10), (oak_x - 84, ob + 6)], 14, 3), br.tapered([(oak_x + 2, ob - 10), (oak_x + 34, ob + 4)], 12, 3)]
    cv.fill(roots, fogged(bark, "mid"))
    tree_crown(cv, oak_x - 6, ob - 196, 176, 70, 2201, "mid",
               lit=col(210, 184, 106), mid=col(146, 132, 76), dark=col(104, 98, 82), holes=1.0, droop=0.3)
    # 군데군데 작은 나무와 둥근 건초
    tpts = []
    x = 200.0
    while x < w:
        if abs(x - oak_x) > 500:
            tpts.append((x, gy(x) + 8))
        x += rng.uniform(700, 1400)
    for k, (tx, ty) in enumerate(tpts):   # 나무마다 키·폭·기울기가 다르다(도장 반복 피하기)
        h = rng.uniform(34, 66)
        lean = rng.uniform(-8, 8)
        cv.fill([br.tapered([(tx, ty), (tx + lean * 0.5, ty - h * 0.6), (tx + lean, ty - h)], rng.uniform(7, 11), 4)],
                fogged(col(84, 64, 56), "mid"))
        rx = rng.uniform(26, 50)
        tree_crown(cv, tx + lean, ty - h - rx * 0.35, rx, rx * rng.uniform(0.55, 0.85), 2300 + k, "mid",
                   lit=col(204, 178, 102), mid=col(142, 128, 74), dark=col(104, 98, 82), holes=0.6)
    bales = []
    x = rng.uniform(300, 700)
    while x < w:
        if abs(x - oak_x) > 300:
            for k in range(rng.randint(1, 3)):
                bx = x + k * rng.uniform(46, 70)
                bales.append((bx, gy(bx) + rng.uniform(18, 34), rng.uniform(13, 17)))
        x += rng.uniform(600, 1300)
    for bx, by, r in bales:
        cv.fill([br.blob(bx - 10, by + r * 0.8, r * 1.4, r * 0.25, int(bx), 0.1)], col(110, 80, 60), 0.4, blur=3)

        def bf(xx, yy, a, bx=bx, by=by, r=r):
            d = np.hypot(xx - bx, yy - by) / r
            c = mix(col(232, 186, 104), col(170, 124, 70), smooth(-0.6, 0.9, (bx - xx) / r + (yy - by) / r * 0.4)[..., None])
            c = c * (0.94 + 0.06 * np.sin(d * 14))[..., None]   # 둥글게 만 결
            return fogged(c, "mid")
        cv.fill([br.blob(bx, by, r, r * 0.95, int(bx) + 1, 0.06, 40)], bf)
        cv.fill([br.blob(bx + r * 0.55, by - r * 0.35, r * 0.35, r * 0.55, int(bx) + 2, 0.1, 20)], LIGHT_HOT, 0.4, blur=2)
    cv.fill([br.edge_band(-20, w + 20, 700, 10, 63, 300, 10, down=False, far=800)], HAZE, 0.3, blur=18)
    layers["mid"] = cv.layer(0.2, 25)

    # ================= 가까운 밭: 길 바로 뒤의 그루터기 밭, 낡은 나무 울타리, 들꽃(정류장 둘레에서 보인다)
    w = pa.layer_width(width, "near")
    cv = br.Canvas(w, "near")
    rng = br.rng_for("field", "near")
    band = br.edge_band(-20, w + 20, 690, 10, 71, 260, 6, down=False)
    xs, ys = crest(band)
    gy = lambda x: float(np.interp(x, xs, ys))   # noqa: E731

    def nf(xx, yy, a):
        ry = np.interp(xx, xs, ys)
        d = yy - ry
        n = br.noise2(xx, yy, 24, 6, 72, 3)
        # 하윤 바로 뒤 띠는 차가운 올리브 그늘로 한 단 어둡게(#163 평가 1회차 — 노란 배경에 하윤이 묻혔다)
        c = mix(col(176, 150, 86), col(118, 100, 60), smooth(0, 90, d)[..., None])
        c = c * (0.86 + 0.28 * n)[..., None]
        c = mix(c, LIGHT_HOT, (smooth(6, 0, d) * 0.7 + smooth(0.74, 0.88, n) * 0.15)[..., None])
        return fogged(c, "near")
    cv.fill([band], nf)
    stalks = []
    for _ in range(int(w / 3)):   # 그루터기·들풀 결
        x = rng.uniform(0, w)
        y0 = gy(x) + rng.uniform(4, 70)
        h = rng.uniform(10, 30)
        stalks.append(br.tapered([(x, y0), (x - rng.uniform(2, 8), y0 - h)], 2.2, 0.6))
    cv.fill(stalks[::2], col(104, 88, 52), 0.8)
    cv.fill(stalks[1::2], col(224, 200, 136), 0.55)
    posts, rails = [], []
    x = rng.uniform(200, 500)
    while x < w:   # 낡은 나무 울타리: 기울어진 말뚝, 처진 가로대
        run = rng.uniform(500, 1100)
        ps = []
        px = x
        while px < min(x + run, w):
            b = gy(px) + 26
            lean = rng.uniform(-4, 4)
            posts.append(br.tapered([(px, b), (px + lean, b - rng.uniform(46, 56))], 9, 7))
            ps.append((px + lean * 0.7, b))
            px += rng.uniform(80, 110)
        for dy in (40, 20):
            for (xa, ya), (xb, yb) in zip(ps, ps[1:]):
                if rng.random() < 0.9:
                    rails.append(br.tapered([(xa, ya - dy), ((xa + xb) / 2, (ya + yb) / 2 - dy + 3), (xb, yb - dy)], 4.5, 4.5))
        x += run + rng.uniform(500, 1500)
    lit_shape(cv, rails + posts, col(78, 62, 54), "near", dx=1.5, dy=-1.5, rim=0.7)
    flower_cols = [col(214, 70, 52), col(246, 240, 226), col(160, 130, 200), col(250, 214, 96)]
    x = 0.0
    while x < w:   # 들꽃 무리
        c = flower_cols[rng.randrange(len(flower_cols))]
        fl = []
        for _ in range(rng.randint(14, 34)):
            fx = x + rng.gauss(0, 50)
            fy = gy(fx) + rng.uniform(8, 60)
            r = rng.uniform(2, 3.6)
            fl.append(br.blob(fx, fy, r, r * 0.8, rng.randint(0, 9999), 0.2, 10))
        cv.fill(fl, c)
        x += rng.uniform(220, 620)
    layers["near"] = cv.layer(0, 26)

    # ================= 땅: 흙길(해빛에 밝은 두 바퀴 자국), 길 위·아래 풀밭(게임 풀숲 밑바탕)
    w = pa.layer_width(width, "ground")
    cv = br.Canvas(w, "ground")
    rng = br.rng_for("field", "ground")
    top = br.edge_band(-20, w + 20, 760, 6, 81, 200, 8, down=False)

    def verge(xx, yy, a):
        n = br.noise2(xx, yy, 20, 8, 82, 3)
        c = mix(col(222, 170, 86), col(160, 110, 50), smooth(760, 795, yy)[..., None])
        return c * (0.85 + 0.3 * n)[..., None]
    cv.fill([top], verge)
    path = [(x, GY + rng.uniform(-3, 3)) for x in np.arange(-20, w + 40, 40)] + \
           [(x, 874 + rng.uniform(-5, 5)) for x in np.arange(w + 40, -60, -40)]

    def pathf(xx, yy, a):
        n = br.noise2(xx, yy, 40, 10, 83, 4)
        c = mix(col(226, 188, 136), col(186, 146, 104), smooth(GY, 874, yy)[..., None])
        c = c * (0.9 + 0.2 * n)[..., None]
        for ry in (822.0, 850.0):   # 바퀴 자국: 파인 골(그늘) 위로 빛
            c = c * (1 - 0.16 * np.exp(-((yy - ry) / 4.5) ** 2))[..., None]
            c = mix(c, LIGHT_HOT, (0.25 * np.exp(-((yy - ry + 6) / 2.5) ** 2))[..., None])
        c = mix(c, col(150, 110, 70), (smooth(GY + 10, GY, yy) * 0.5)[..., None])   # 풀 그늘이 길에 걸친다
        return c
    cv.fill([path], pathf)
    pebbles = []
    for _ in range(int(w / 30)):
        px, py = rng.uniform(0, w), rng.uniform(GY + 8, 870)
        r = rng.uniform(1.5, 3.5)
        pebbles.append(br.blob(px, py, r * 1.3, r, rng.randint(0, 9999), 0.2, 12))
    cv.fill(pebbles[::2], col(160, 124, 92))
    cv.fill(pebbles[1::2], col(246, 222, 184))
    lower = [(x, 872 + rng.uniform(-6, 6)) for x in np.arange(-20, w + 40, 40)] + [(w + 40, H + 20), (-20, H + 20)]

    def lowf(xx, yy, a):
        n = br.noise2(xx, yy, 30, 12, 84, 3)
        c = mix(col(186, 130, 56), col(110, 70, 34), smooth(872, H, yy)[..., None])
        return c * (0.85 + 0.3 * n)[..., None]
    cv.fill([lower], lowf)
    blades_d, blades_l = [], []
    for _ in range(int(w / 2.5)):   # 길 앞 풀: 아래로 갈수록 크고 어둡고, 끝이 빛난다
        x = rng.uniform(0, w)
        y0 = rng.uniform(880, 1090)
        t = (y0 - 880) / 210
        h = 16 + t * 50 + rng.uniform(0, 16)
        lean = rng.uniform(-14, -3) * (1 + t)
        b = br.tapered([(x, y0), (x + lean * 0.5, y0 - h * 0.6), (x + lean, y0 - h)], 2 + t * 2.5, 0.5)
        (blades_l if rng.random() < 0.3 else blades_d).append(b)
    cv.fill(blades_d, col(140, 92, 42), 0.9)
    cv.fill(blades_l, col(250, 214, 132), 0.85)
    layers["ground"] = cv.layer(0, 27)

    # ================= 하윤 뒤 물건: 전봇대 줄(2-1, 그림자는 해 반대 왼쪽으로), 정류장(2-5), 지도가 걸리는 덤불
    w = pa.layer_width(width, "props")
    cv = br.Canvas(w, "props")
    stop_x = mk("2-5", width * 0.8)
    # 기둥 자리는 손으로: 2-2(지도 펼치는 자리)·2-3 연·이정표 바로 뒤를 피한다(#163 평가 1회차)
    pole_xs = [x for x in (650, 1800, 4000, 6420, 7900) if abs(x - stop_x) > 520]
    shadows = []
    for x in pole_xs:
        shadows.append([(x - 9, GY + 2), (x + 9, GY + 2), (x - 430, GY + 38), (x - 470, GY + 38)])
    cv.fill(shadows, col(96, 60, 40), 0.35, blur=4)
    tops = [pole(cv, float(x), GY + 4, 570, 17, "near", col(70, 54, 50)) for x in pole_xs]
    wires(cv, tops, 52, 2.2, col(60, 48, 48), 0.85)
    # 전봇대 끝(2-6): 마지막 기둥 뒤로 줄이 오른쪽 뒤로 꺾인다(작아지며 철길 둑 쪽으로)
    if pole_xs:
        lx0, ly0 = tops[-1][1]
        tail = [(lx0, ly0)]
        for k, x in enumerate(np.linspace(pole_xs[-1] + 500, width - 60, 4)):
            s = 0.62 ** (k + 1)
            b = GY - 90 * (1 - s)
            t = pole(cv, float(x), b, 570 * s, max(4, 17 * s), "near", mix(col(70, 54, 50), HAZE, 0.25 * (k + 1)))
            tail.append(t[1])
        for (xa, ya), (xb, yb) in zip(tail, tail[1:]):
            pts = [(xa + (xb - xa) * t, ya + (yb - ya) * t + 30 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 24)]
            cv.fill([br.tapered(pts, 2, 1.4)], col(60, 48, 48), 0.75)
    bus_stop(cv, stop_x, GY + 4, mk)
    signpost(cv, SIGN_X)
    scarecrow(cv, SCARECROW_X)
    churn_stand(cv, CHURN_X)
    swing_sprites()
    snag = br.rng_for("field", "snags")
    for x in pa.FIELD_SNAGS:   # 지도가 걸리는 덤불(게임 풀숲 사이로 보인다)
        grass_tuft(cv, snag, x, 806, 0.95, col(150, 104, 48), col(252, 220, 140), 20)
    layers["props"] = cv.layer(0, 28)

    # ================= 앞: 초점이 나간 가까운 들풀 덤불(하윤을 가리지 않게 듬성듬성)
    w = pa.layer_width(width, "front")
    cv = br.Canvas(w, "front")
    rng = br.rng_for("field", "front")
    x = rng.uniform(300, 700)
    while x < w:   # 낮게, 듬성듬성 — 화면 아래 가장자리에서만 비친다
        grass_tuft(cv, rng, x, H + 70, rng.uniform(1.1, 1.6), col(104, 76, 46), col(190, 138, 70), rng.randint(10, 16), lean=-0.4)
        x += rng.uniform(1700, 3000)
    layers["front"] = cv.layer(5.0, 29)
    print("  움직이는 부품 자리(층 좌표):", FX_ANCHORS)
    return layers


def bus_stop(cv: br.Canvas, cx: float, base: float, mk) -> None:
    """시골 버스 정류장(2-5): 붉은 기와 지붕의 작은 나무 정자. 뒷벽은 흰 회벽, 시간표 판, 벤치, 3시 17분에 멈춘 시계.
    해는 오른쪽 뒤라 정자 앞면은 그늘, 오른쪽 가장자리와 지붕 능선에 빛 테. 그림자는 왼쪽 앞으로 길게."""
    L, R = cx - 270, cx + 270
    wood, wood_dark = col(110, 78, 58), col(70, 50, 44)
    cv.fill([[(L - 10, base), (R + 10, base), (R - 560, base + 46), (L - 600, base + 46)]], col(90, 56, 36), 0.35, blur=6)
    # 뒷벽: 회벽, 아래는 나무 판
    def plaster(xx, yy, a):
        n = br.noise2(xx, yy, 26, 26, 91, 4)
        c = mix(col(164, 140, 122), col(186, 162, 138), n[..., None])   # 따뜻한 회갈색(하윤 옷과 떨어지게)
        c = c * (0.82 + 0.2 * smooth(L, R, xx))[..., None]           # 해 쪽(오른쪽)이 밝다
        return c * (1 - 0.42 * smooth(base - 200, base - 300, yy))[..., None]   # 처마 밑 그늘
    cv.fill([[(L + 20, base - 4), (R - 20, base - 4), (R - 20, base - 300), (L + 20, base - 300)]], plaster)
    cv.fill([[(L + 20, base - 300), (R - 20, base - 300), (R - 20, base - 250), (L + 20, base - 250)]], col(70, 52, 60), 0.55, blur=14)  # 처마 그늘
    cv.fill([[(R - 150, base - 240), (R - 30, base - 250), (R - 30, base - 100), (R - 110, base - 100)]], col(255, 214, 150), 0.28, blur=14)  # 들어온 햇빛
    planks = []
    for k in range(9):
        x0 = L + 20 + k * (R - L - 40) / 9
        planks.append([(x0 + 1, base - 4), (x0 + (R - L - 40) / 9 - 1, base - 4), (x0 + (R - L - 40) / 9 - 1, base - 110), (x0 + 1, base - 110)])
    cv.fill(planks, lambda xx, yy, a: wood * (0.85 + 0.25 * br.noise2(xx, yy, 6, 60, 92, 3))[..., None] * (0.9 + 0.15 * smooth(L, R, xx))[..., None])
    # 기둥 넷(앞 둘은 굵게)
    posts = [br.tapered([(px, base), (px, base - 330)], 18, 16) for px in (L + 18, R - 18)]
    lit_shape(cv, posts, wood_dark, "near", dx=2.5, dy=0, rim=0.7)
    # 시간표 판(Look_2-5_Timetable)
    tx = mk("2-5_timetable", 9174.0)
    tb = [(tx - 64, base - 262), (tx + 64, base - 262), (tx + 64, base - 132), (tx - 64, base - 132)]
    cv.fill([[(x + 6, y + 6) for x, y in tb]], col(60, 40, 40), 0.3, blur=5)
    cv.fill([tb], lambda xx, yy, a: mix(col(110, 80, 58), col(140, 104, 72), smooth(tx - 64, tx + 64, xx)[..., None]))
    cv.fill([[(tx - 56, base - 254), (tx + 56, base - 254), (tx + 56, base - 140), (tx - 56, base - 140)]],
            lambda xx, yy, a: mix(col(232, 222, 198), col(246, 238, 220), smooth(tx - 56, tx + 56, xx)[..., None]))
    lines = []
    for i in range(7):
        y = base - 240 + i * 14
        lines.append(br.tapered([(tx - 46, y), (tx + 40 - (i % 3) * 16, y)], 2, 2))
    cv.fill(lines, col(110, 100, 92), 0.8)
    cv.fill([br.tapered([(tx - 44, base - 148), (tx + 20, base - 150)], 2.4, 2)], col(150, 70, 60), 0.9)   # 할아버지 글씨 줄
    # 벤치(앉는 판 윗면 y = base - 96)
    seat = [(cx - 170, base - 96), (cx + 170, base - 96), (cx + 168, base - 82), (cx - 168, base - 82)]
    back = [(cx - 170, base - 150), (cx + 170, base - 150), (cx + 170, base - 136), (cx - 170, base - 136)]
    legs = [br.tapered([(bx, base), (bx, base - 84)], 10, 10) for bx in (cx - 150, cx + 150)]
    cv.fill([[(x - 30, y + 90) for x, y in seat]], col(70, 44, 34), 0.3, blur=6)
    lit_shape(cv, legs + [seat, back], wood, "near", dx=1.5, dy=-2, rim=0.6)
    # 지붕: 붉은 기와(줄마다 밝은 윗단), 능선에 빛 테
    roof = [(L - 60, base - 318), (R + 60, base - 318), (R + 26, base - 400), (cx, base - 452), (L - 26, base - 400)]
    cv.fill([[(x + 4, y - 4) for x, y in roof]], LIGHT_HOT, 0.9, blur=1)

    def tiles(xx, yy, a):
        row = (yy - (base - 452)) / 16.0
        f = row - np.floor(row)
        n = br.noise2(xx, yy, 14, 14, 93, 3)
        c = mix(col(176, 80, 58), col(140, 62, 50), n[..., None])
        c = c * (0.78 + 0.3 * smooth(0.0, 0.25, f) * smooth(1.0, 0.6, f))[..., None]
        c = c * (0.85 + 0.3 * smooth(L, R, xx))[..., None]
        return c
    cv.fill([roof], tiles)
    cv.fill([[(L - 60, base - 318), (R + 60, base - 318), (R + 58, base - 308), (L - 58, base - 308)]], wood_dark)   # 처마 판
    # 시계: 처마 밑 오른쪽에 걸린 둥근 시계, 3시 17분에 멈췄다
    ccx, ccy, r = R - 74, base - 250, 30
    cv.fill([br.tapered([(ccx, base - 308), (ccx, ccy - r)], 3, 3)], wood_dark)
    cv.fill([br.blob(ccx + 4, ccy + 4, r + 5, r + 5, 94, 0.0, 64)], col(60, 40, 40), 0.35, blur=4)
    cv.fill([br.blob(ccx, ccy, r + 5, r + 5, 95, 0.0, 64)], col(70, 60, 56))
    cv.fill([br.blob(ccx, ccy, r, r, 96, 0.0, 64)], lambda xx, yy, a: mix(col(230, 220, 196), col(250, 244, 226), smooth(ccx - r, ccx + r, xx)[..., None]))
    ticks = []
    for k in range(12):
        a = math.radians(k * 30)
        ticks.append(br.tapered([(ccx + math.sin(a) * r * 0.78, ccy - math.cos(a) * r * 0.78),
                                 (ccx + math.sin(a) * r * 0.9, ccy - math.cos(a) * r * 0.9)], 2, 2))
    cv.fill(ticks, col(90, 80, 76))
    for ang, ln, wd in (((3 + 17 / 60) * 30, 15, 4.0), (17 * 6, 24, 2.6)):
        a = math.radians(ang)
        cv.fill([br.tapered([(ccx, ccy), (ccx + math.sin(a) * ln, ccy - math.cos(a) * ln)], wd, wd * 0.6)], col(46, 40, 40))
    # 정류장 표지(오른쪽, 둥근 판 위 버스 그림)
    sxp = R + 90
    lit_shape(cv, [br.tapered([(sxp, base), (sxp, base - 250)], 7, 6)], col(80, 76, 80), "near", dx=1.5, dy=0, rim=0.6)
    cv.fill([br.blob(sxp, base - 270, 34, 34, 97, 0.0, 64)], col(60, 92, 120))
    cv.fill([br.blob(sxp, base - 270, 28, 28, 98, 0.0, 64)], col(236, 226, 200))
    cv.fill([[(sxp - 16, base - 262), (sxp - 16, base - 280), (sxp + 14, base - 280), (sxp + 18, base - 270), (sxp + 18, base - 262)]], col(60, 92, 120))
    cv.fill([br.blob(sxp - 9, base - 260, 4, 4, 99, 0, 12), br.blob(sxp + 10, base - 260, 4, 4, 100, 0, 12)], col(40, 40, 44))
    # 정자 둘레 들꽃 화분 하나(따뜻한 작은 점)
    cv.fill([br.blob(L + 10, base - 12, 26, 12, 101, 0.2)], col(120, 80, 60))
    cv.fill([br.blob(L + 4 + k * 9, base - 30 - (k % 2) * 8, 5, 5, 102 + k, 0.2, 12) for k in range(4)], col(220, 80, 60))
