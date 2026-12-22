"""낡은 철교(6-1~6-3). 해는 막 졌고 오른쪽 지평선에만 노을 끝이 남았다 — 철골의 오른쪽 모서리와 물, 안개가 그 빛을 받는다.

자리(장소 씬과 같게): 끊긴 끝 x 3700(Gate 3660), 디딤돌은 BridgeWhistle이 그린다(3725~4145, y 962~1040),
강둑 비탈 3990~4240 → 땅, 등불 머리 (4646, 388)·(6741, 429), 매달린 표지판 (7030, 608), 울타리 5300~6140.
철교 아래 강은 4단위 아래(near·mid 층), 강둑 앞 강은 1.5단위 아래(ground 층).
"""
import math

from mathutils import Euler, Vector

import kit as k
from kit import R, ball, beam, blade, box, disc, leaf, prism, quad, ring, rivets, stones, tube, tuft

W = 7696
BAY = 3.2           # 트러스 한 칸
TY = 2.85           # 트러스 면
TOP = 5.08          # 윗현 높이
FR = -1.2           # 바닥 앞 끝
CUT = 36.4          # 멀쩡한 바닥이 끝나는 곳
FOG = (184, 160, 200)
WARM = (232, 180, 184)


def setup():
    m = k.mat
    m('iron', (60, 52, 66), (98, 78, 84), 5, rough=.5, metal=.2, bump=.25, line=.7, patch=((142, 82, 60), 1.9, .63))
    m('irond', (44, 38, 54), (72, 58, 68), 5, rough=.7, line=.6, patch=((110, 68, 56), 2.0, .64))
    m('plate', (92, 78, 88), (140, 116, 118), 2.2, bump=.35, rough=.55, line=.6, vary=.16, patch=((158, 96, 68), 1.3, .6))
    m('rivet', (96, 80, 90), (140, 112, 110), 8, rough=.4, line=.1)
    m('rail', (128, 84, 76), (176, 120, 100), 8, rough=.35, metal=.7, line=.6)
    m('sleeper', (70, 50, 50), (110, 80, 68), 4, (6, .6, 6), bump=.45, line=.7)
    m('stone', (104, 92, 112), (150, 134, 144), 4, bump=.5, line=.7, patch=((88, 100, 84), 1.6, .62))
    m('rock', (84, 76, 98), (134, 120, 132), 3, bump=.6, line=.6, patch=((84, 98, 78), 1.8, .6))
    m('turf', (58, 70, 66), (92, 98, 76), 1.8, bump=.5, line=.25, patch=((112, 96, 82), 1.1, .6))
    m('path', (124, 104, 104), (164, 138, 126), 2.2, bump=.45, line=.12, patch=((96, 84, 86), 1.4, .6))
    m('grass', (78, 92, 74), (138, 140, 92), 1.2, line=.12)
    m('grass2', (50, 68, 68), (84, 104, 84), 1.5, line=.12)
    m('reed', (92, 88, 82), (156, 136, 104), 2, line=.15)
    m('head', (120, 78, 64), (164, 108, 78), 3, line=.3)
    m('white', (214, 204, 226), (246, 236, 244), 4, line=.1)
    m('bark', (62, 48, 56), (100, 78, 74), 4, (3, 3, .6), bump=.5, line=.6)
    m('willow', (62, 88, 82), (108, 130, 98), 2, line=.1)
    m('willow2', (112, 124, 92), (168, 160, 116), 2, line=.1)
    m('earth', (58, 50, 62), (96, 80, 82), 2.4, (1, 1, 2.6), bump=.7, line=.3, patch=((66, 80, 70), 1.5, .56))
    m('needle', (42, 58, 66), (70, 88, 82), 2, line=.2)
    m('leaf', (62, 74, 78), (104, 110, 92), 2, line=.15)
    m('leaf2', (92, 92, 86), (140, 126, 100), 2, line=.15)
    m('wood', (86, 64, 62), (134, 104, 90), 3, (6, 6, .5), bump=.4)
    m('post', (40, 32, 42), (64, 50, 56), 6, rough=.5, metal=.3)
    m('dark', (22, 18, 30), (34, 28, 42), 3)
    m('lensr', (96, 30, 34), (130, 44, 42), 3, rough=.15)
    m('lensg', (46, 66, 56), (70, 92, 70), 3, rough=.15)
    m('glass', (120, 112, 128), (160, 150, 160), 2, rough=.15)
    m('lit', (120, 80, 40), (160, 110, 60), .5, emit=((255, 206, 128), 1.5), line=.2)
    m('wall', (150, 128, 130), (190, 164, 154), 2, line=.4)
    m('roof', (86, 62, 76), (120, 86, 92), 3, line=.4)
    m('field', (92, 92, 96), (134, 124, 112), .5, (1, 1.6, 1), line=0)
    k.water('water', (26, 26, 54), (40, 36, 68))


# ---------------------------------------------------------------- 철교
def laced(x, y, z0, z1, s=1.0, detail=True, m='iron'):
    """마주 보는 형강 둘을 지그재그 띠로 엮은 기둥."""
    for q in (-1, 1):
        box(m, x + q * .17 * s - .045 * s, x + q * .17 * s + .045 * s, y - .17 * s, y + .17 * s, z0, z1, .016 * s)
        box(m, x + q * .12 * s - .05 * s, x + q * .12 * s + .05 * s, y - .185 * s, y - .16 * s, z0, z1, 0)
    step, z, side = .42 * s, z0 + .2 * s, 1
    while z < z1 - .25 * s:
        beam(m, (x - side * .16 * s, y - .19 * s, z), (x + side * .16 * s, y - .19 * s, z + step), .055 * s, .02 * s, 0)
        if detail:
            for q in (-1, 1):
                ball('rivet', (x + q * .15 * s, y - .205 * s, z + (0 if q == -side else step)), .024, 6)
        z += step
        side = -side


def chord(x0, x1, y, z, h, s=1.0, detail=True, m='iron'):
    box(m, x0, x1, y - .19 * s, y + .19 * s, z - h / 2, z + h / 2, .018 * s)
    for q in (-1, 1):
        box(m, x0, x1, y - .235 * s, y - .18 * s, z + q * h / 2 - .035 * s, z + q * h / 2 + .035 * s, .008 * s)
        if detail:
            rivets('rivet', (x0 + .06, y - .24, z + q * h / 2), (x1 - .06, y - .24, z + q * h / 2), .2, .017)


def gusset(x, y, z, w, h, s=1.0, detail=True, m='iron'):
    c = .12 * s
    prism(m, [(x - w, z - h + c), (x - w + c, z - h), (x + w - c, z - h), (x + w, z - h + c), (x + w, z + h - c), (x + w - c, z + h), (x - w + c, z + h), (x - w, z + h - c)], y - .26 * s, y - .2 * s, .008 * s)
    if detail:
        for i in range(-1, 2):
            for j in (-1, 1):
                ball('rivet', (x + i * w * .62, y - .27 * s, z + j * h * .66), .026, 6)
        for j in (-1, 0, 1):
            ball('rivet', (x - w * .3, y - .27 * s, z + j * h * .2), .026, 6)


def truss(x0, n, y, zb, s=1.0, detail=True, m='iron', top=TOP, first=0):
    """왼쪽 기둥 x0부터 n칸."""
    bay, zt = BAY * s, zb + top * s
    chord(x0 - .3 * s, x0 + n * bay, y, zt, .3 * s, s, detail, m)
    for i in range(n + 1):
        x = x0 + i * bay
        laced(x, y, zb - .1 * s, zt - .12 * s, s, detail, m)
        gusset(x, y, zt - .05 * s, .4 * s, .3 * s, s, detail, m)
        gusset(x, y, zb + .16 * s, .36 * s, .26 * s, s, detail, m)
        if i == n:
            break
        a, b = (x + .2 * s, y - .1 * s, zt - .22 * s), (x + bay - .2 * s, y - .1 * s, zb + .3 * s)
        if detail and i + first == 4:             # 휘어 꺾인 사재 하나
            c = ((a[0] + b[0]) / 2 + .16, a[1], (a[2] + b[2]) / 2 + .1)
            beam(m, a, c, .17, .1, .015); beam(m, c, b, .17, .1, .015)
        else:
            beam(m, a, b, .17 * s, .1 * s, .015 * s)
        beam(m, (x + .2 * s, y + .05 * s, zb + .3 * s), (x + bay - .2 * s, y + .05 * s, zt - .22 * s), .06 * s, .05 * s, .006 * s)
        cx, cz = x + bay / 2, (zt + zb) / 2 + .04 * s
        gusset(cx, y + .02 * s, cz, .16 * s, .16 * s, s, False, m)


def lattice(x0, x1, y, z0, z1, detail=True, m='iron', step=.8):
    """X자 격자 거더."""
    for z in (z0, z1):
        box(m, x0, x1, y - .13, y + .13, z - .04, z + .04, .012)
        if detail:
            rivets('rivet', (x0 + .05, y - .135, z), (x1 - .05, y - .135, z), .2, .016)
    x = x0
    while x < x1 - .1:
        q = min(x + step, x1)
        beam(m, (x, y - .02, z0), (q, y - .02, z1), .075, .03, 0)
        beam(m, (x, y + .02, z1), (q, y + .02, z0), .075, .03, 0)
        box(m, x - .05, x + .05, y - .09, y + .06, z0, z1, .01)
        if detail:
            for z in (z0 + .1, z1 - .1):
                box(m, x - .13, x + .13, y - .115, y - .085, z - .1, z + .1, .008)
                for i in (-1, 1):
                    ball('rivet', (x + i * .07, y - .12, z), .02, 6)
        x += step


def bridge():
    # 바닥 앞 거더와 뒤 거더, 가로보
    lattice(-.3, 35.9, FR + .12, -.98, -.13)
    lattice(-.3, 35.6, TY, -.98, -.13, False, 'irond')
    x = .0
    while x < 36.2:
        box('irond', x - .06, x + .06, FR + .1, TY, -.42, -.1, .01)
        x += 1.6
    for y in (-.25, .82, 1.65, 2.5):
        box('irond', -.3, 36.1, y - .05, y + .05, -.24, -.06, .008)
    # 철판 두 줄: 판마다 조금씩 어긋나고, 앞줄 하나는 빠졌다
    for y0, y1, gap in ((FR, -.27, (11,)), (-.24, .74, ())):
        x, i = -.3, 0
        while x < CUT:
            w = min(R.uniform(1.45, 1.75), CUT - x)
            if i not in gap:
                box('plate', x + .012, x + w - .012, y0, y1, -.06, R.uniform(-.004, .012), .012, .006, ((x, y0, 0), Euler((0, R.uniform(-.006, .006), 0))))
                for px in (x + .08, x + w - .08):
                    for t in (.12, .5, .88):
                        ball('rivet', (px, y0 + (y1 - y0) * t, .006), (.026, .026, .012), 6)
            x += w
            i += 1
    box('iron', -.3, CUT, FR - .04, FR + .02, -.12, .07, .01)          # 앞 턱
    # 철길: 침목 사이로 강이 보인다
    x = -.2
    while x < CUT + .1:
        box('sleeper', x, x + .3, .82, 2.56, -.06, .1 + R.uniform(-.012, .012), .02, .012, ((x, 1.6, 0), Euler((0, 0, R.uniform(-.03, .03)))))
        x += R.uniform(.66, .74)
    for y, e in ((.98, 36.6), (2.36, 36.2)):
        box('rail', -.3, e, y - .08, y + .08, .1, .135, .006)
        box('rail', -.3, e, y - .025, y + .025, .135, .24, 0)
        box('rail', -.3, e, y - .05, y + .05, .24, .3, .016)
    for _ in range(26):                          # 침목 틈의 풀
        tuft(R.uniform(.2, 34), R.choice([.86, 1.65, 2.5]) + R.uniform(-.1, .1), .08, R.randint(5, 11), R.uniform(.16, .4), .07, ('reed', 'grass', 'grass'))
    truss(0, 11, TY, 0)
    # 난간
    for z in (.62, 1.16):
        tube('iron', [(-.3, TY - .38, z), (12, TY - .38, z), (12.1, TY - .38, z), (35.4, TY - .38, z)], .03, 8)
    x = .8
    while x < 35.4:
        tube('iron', [(x, TY - .38, 0), (x, TY - .38, 1.18)], .032, 6)
        ball('iron', (x, TY - .38, 1.2), .05, 8)
        x += 1.6
    # 전선: 기둥마다 애자, 끊긴 끝에서 늘어진다
    for i in range(12):
        x = i * BAY
        beam('irond', (x - .02, TY - .3, 4.5), (x + .5, TY - .3, 4.62), .05, .05, .006)
        tube('white', [(x + .46, TY - .3, 4.6), (x + .46, TY - .3, 4.68), (x + .46, TY - .3, 4.8)], [.05, .06, .035], 8)
        if i < 11:
            tube('dark', [(x + .46 + BAY * t, TY - .3, 4.76 - .34 * math.sin(math.pi * t)) for t in [j / 12 for j in range(13)]], .012, 4)
    tube('dark', [(35.66, TY - .3, 4.76), (35.95, TY - .35, 3.9), (36.1, TY - .4, 2.6), (36.05, TY - .4, 1.5), (36.2, TY - .5, .9)], .012, 4)
    # 교각
    for px in (7.0, 20.2, 32.0):
        box('stone', px - .95, px + .95, -1.0, 2.9, -1.32, -1.04, .04, .01)
        box('irond', px - .35, px + .35, -.95, -.5, -1.04, -.98, .01)
        prism('stone', [(px - .72, -1.32), (px + .72, -1.32), (px + 1.05, -4.6), (px - 1.05, -4.6)][::-1], -.8, 2.6)
        z = -1.36
        while z > -4.4:
            half = .72 + .33 * (-1.32 - z) / 3.3
            stones(px - half, px + half, z - .34, z, -.8, .06, 'stone', (.4, .7), .34)
            z -= .34


def broken_end():
    """찢긴 끝: 판이 아래로 말리고, 레일이 휘어 늘어지고, 윗현이 꺾여 있다."""
    for y0, y1, n, dz, dx in ((FR, -.75, 6, .55, .7), (-.72, -.3, 5, .28, .45), (-.27, .2, 7, .8, .85), (.22, .72, 4, .34, .5)):
        a = [(CUT + dx * t, y0 + .02 * j, .0 - dz * t ** 1.8) for j, t in enumerate([i / n for i in range(n + 1)])]
        b = [(CUT + dx * t * R.uniform(.86, 1.1), y1, .0 - dz * t ** 1.7) for t in [i / n for i in range(n + 1)]]
        for i in range(n):
            quad('plate', [a[i], a[i + 1], b[i + 1], b[i]])
            quad('irond', [(p[0], p[1], p[2] - .04) for p in (b[i], b[i + 1], a[i + 1], a[i])])
        e0, e1 = a[-1], b[-1]                    # 찢긴 가장자리
        c = 5
        for i in range(c):
            p, q = [Vector(e0).lerp(Vector(e1), t) for t in (i / c, (i + 1) / c)]
            quad('plate', [tuple(p), tuple((p + q) / 2 + Vector((R.uniform(.05, .2), 0, -R.uniform(.05, .22)))), tuple(q)])
    tube('rail', [(36.5, .98, .22), (36.95, .98, .16), (37.3, .96, -.08), (37.56, .92, -.5), (37.66, .9, -1.15), (37.6, .86, -1.7)], [.06, .06, .058, .055, .05, .05], 6)
    tube('rail', [(36.1, 2.36, .22), (36.6, 2.36, .26), (37.05, 2.3, .42), (37.35, 2.22, .74)], .056, 6)
    for x, z, a in ((36.72, .02, .3), (37.22, -.26, .75), (37.5, -.86, 1.25)):   # 레일에 매달린 침목
        box('sleeper', x - .15, x + .15, .74, 2.0, z - .08, z + .08, .02, .015, ((x, .98, z), Euler((R.uniform(-.25, .1), a, .1))))
    beam('irond', (36.05, .82, -.15), (36.95, .82, -.5), .16, .08); beam('irond', (36.05, -.25, -.15), (36.7, -.25, -.62), .16, .08)
    beam('iron', (35.85, FR + .12, -.98), (36.3, FR + .12, -1.3), .08, .2); beam('iron', (36.3, FR + .12, -1.3), (36.42, FR + .1, -1.72), .08, .16)
    beam('iron', (35.85, FR + .12, -.13), (36.6, FR + .12, -.34), .08, .2)
    beam('iron', (35.9, FR + .1, -.2), (36.28, FR + .1, -.95), .07, .03)
    # 윗현과 사재
    chord(35.2, 36.2, TY, TOP, .3)
    beam('iron', (36.15, TY, TOP), (36.62, TY, TOP + .34), .28, .34, .02); beam('iron', (36.58, TY, TOP + .3), (36.98, TY - .1, TOP + .36), .22, .24, .02)
    for dz, l in ((.1, .3), (-.02, .42), (-.1, .18)):
        beam('irond', (36.9, TY - .1, TOP + .36 + dz), (36.9 + l, TY - .1, TOP + .4 + dz * 1.6), .035, .1, 0)
    beam('iron', (35.45, TY - .1, TOP - .25), (36.35, TY - .1, 3.75), .17, .1, .015); beam('iron', (36.33, TY - .1, 3.82), (36.42, TY - .12, 2.75), .16, .09, .015)
    beam('iron', (36.42, TY - .12, 2.8), (36.6, TY - .14, 2.3), .13, .07, .01)
    for z, q in ((.62, [(35.4, .62), (36.0, .56), (36.5, .2), (36.7, -.4)]), (1.16, [(35.4, 1.16), (36.1, 1.2), (36.7, 1.02), (37.1, .5)])):
        tube('iron', [(x, TY - .38, zz) for x, zz in q], .03, 8)
    tube('dark', [(36.3, TY - .1, TOP + .1), (36.42, TY - .2, 3.6), (36.75, TY - .3, 1.6), (36.8, TY - .4, -.2), (36.95, TY - .5, -1.2)], .016, 4)


def signal(x, y):
    """꺼진 신호기와 사다리."""
    tube('iron', [(x, y, 0), (x, y, .12), (x, y, .14), (x, y, 2.95)], [.16, .16, .065, .05], 10)
    box('irond', x - .27, x + .27, y - .16, y + .1, 2.05, 2.92, .04)
    for z, m in ((2.7, 'lensr'), (2.28, 'lensg')):
        disc(m, (x, y - .185, z), .125, .03, 20)
        ring('iron', (x, y - .18, z), .14, .02, n=20, k=5)
        ring('iron', (x, y - .3, z), .15, .018, n=14, k=5, a0=.1, a1=math.pi - .1)
        prism('irond', [(x - .15, z), (x - .11, z + .11), (x, z + .155), (x + .11, z + .11), (x + .15, z)][::-1], y - .34, y - .17)
    box('irond', x - .32, x + .32, y - .22, y + .14, 2.92, 2.98, .01)
    for q in (.13, .36):
        tube('iron', [(x + q, y - .06, 0), (x + q, y - .06, 2.1)], .018, 5)
    for i in range(10):
        tube('iron', [(x + .13, y - .06, .18 + .19 * i), (x + .36, y - .06, .18 + .19 * i)], .014, 5)


def lantern(x, y):
    """버려진 손등. 옆으로 쓰러졌다."""
    e = Euler((0, 1.35, .3))
    for a in (((-.13, .13), (0, .05)), ((-.13, .13), (.27, .33))):
        box('iron', x + a[0][0], x + a[0][1], y - .13, y + .13, a[1][0] + .1, a[1][1] + .1, .02, 0, ((x, y, .13), e))
    box('glass', x - .09, x + .09, y - .09, y + .09, .15, .37, .02, 0, ((x, y, .13), e))
    ring('iron', (x + .36, y - .02, .13), .09, .012, 'z', 14, 4)


# ---------------------------------------------------------------- 강둑
def zf(x, y):
    e = k.smooth(39.7, 42.5, x + .3 * math.sin(y * 2.1) + .15 * math.sin(x * 5))
    f = k.smooth(-1.75, -.8, y + .1 * math.sin(x * 1.7) + .06 * math.sin(x * 4.3))
    back = .1 * k.smooth(1.0, 2.2, y) * (1 + math.sin(x * .9))
    return -2.6 + (2.6 + .025 * k.wave(x, (1, 1.3, 0), (.6, 3.1, 1)) * (1 - math.exp(-abs(y))) + back) * e * f


def bank():
    k.land('turf', 77.5, -.98, 2.5, zf, .13, 1.5, 38.8)
    k.land('earth', 77.5, -1.95, -.9, zf, .09, .2, 38.8)
    # 길: 다져진 흙
    xs = [42.0 + .16 * i for i in range(224)]
    rows = []
    for t in (0, .12, .3, .5, .7, .88, 1):
        rows.append([(x, (-.5 + .06 * math.sin(x * 1.9) + .05 * math.sin(x * 5.1)) * (1 - t) + (.42 + .07 * math.sin(x * 1.4 + 2)) * t, 0) for x in xs])
    vs = [(x, y, zf(x, y) + (.018 if 0 < j < 6 else -.02)) for j, r in enumerate(rows) for x, y, _ in r]
    n = len(xs)
    k.buf('path').add(vs, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(6) for i in range(n - 1)])
    for _ in range(520):                         # 자갈
        x, y = R.uniform(42.2, 77), R.gauss(0, .4)
        s = R.uniform(.012, .045)
        ball('rock', (x, y, zf(x, y) + .02), (s * 1.4, s, s * .7), 6)
    for _ in range(3400):                        # 풀밭
        x, y = R.uniform(41, 77), R.choice([R.uniform(.5, 2.4), R.uniform(.45, 1.2), R.uniform(-1.0, -.5)])
        if y < 0 and R.random() < .4:
            continue
        tuft(x, y, zf(x, y) - .02, R.randint(4, 9), R.uniform(.1, .3) * (.7 if y < 0 else 1), .09, ('grass', 'grass2', 'grass2'), .014)
    for _ in range(330):                         # 둑 앞면에 늘어진 풀
        x = R.uniform(41.2, 77)
        y = -.86 - .1 * math.sin(x * 1.7)
        for _ in range(R.randint(4, 10)):
            a = R.uniform(-.12, .12)
            h = R.uniform(.12, .42)
            px = x + R.gauss(0, .12)
            k.buf(R.choice(['grass', 'grass2'])).add([(px - .016, y, zf(px, y) + .02), (px + .016, y, zf(px, y) + .02), (px + a, y - .16, zf(px, y) - h)], [(0, 1, 2)])
    # 바위: 비탈 왼쪽 끝에 많고, 둑 앞면과 물가에 드문드문
    for _ in range(60):
        x, y = R.uniform(39.5, 42.7), R.uniform(-1.6, 1.8)
        k.rock('rock', (x, y, max(zf(x, y), -1.9)), R.uniform(.12, .46))
    for _ in range(58):                          # 흙에 박힌 돌: 무더기로
        cx, cy = R.uniform(42.2, 77), R.uniform(-1.55, -1.1)
        for _ in range(R.randint(2, 7)):
            x, y = cx + R.gauss(0, .3), min(-1.0, cy + R.gauss(0, .12))
            k.rock('rock', (x, y + .05, zf(x, y) - .03), R.uniform(.05, .2), .75, 8)
    for _ in range(1500):                        # 앞면의 풀
        x, y = R.uniform(41.6, 77), R.uniform(-1.6, -.95)
        tuft(x, y, zf(x, y) - .02, R.randint(3, 8), R.uniform(.1, .26), .07, ('grass', 'grass2', 'grass2'), .013)
    for _ in range(12):                          # 드러난 뿌리
        x = R.uniform(48.5, 77) if R.random() < .6 else R.uniform(49.6, 53)
        pts, y = [], -.95
        for i in range(6):
            pts.append((x, y - .04, zf(x, y)))
            x += R.gauss(0, .1); y -= R.uniform(.05, .13)
        tube('bark', pts, [.03, .026, .02, .016, .012, .006], 5)
    x = 42.6
    while x < 77:
        for _ in range(R.randint(1, 5)):
            k.rock('rock', (x + R.gauss(0, .5), R.uniform(-1.75, -1.4), -1.52 + R.uniform(-.05, .06)), R.uniform(.08, .32), .6)
        x += R.uniform(1.0, 3.4)
    for x, y, s in ((48.4, 1.7, .36), (48.95, 1.55, .2), (64.2, 1.8, .32), (72.3, 1.7, .42), (72.9, 1.5, .22)):
        k.rock('rock', (x, y, zf(x, y) + .05), s)
    # 들꽃
    for _ in range(150):
        x, y = R.uniform(42.6, 77), R.uniform(.55, 2.0)
        h = R.uniform(.16, .34)
        blade((x, y, zf(x, y)), h, R.uniform(-.06, .02), 'grass2', .008)
        for _ in range(4):
            leaf('white', (x + R.gauss(0, .03), y - .02, zf(x, y) + h + R.gauss(0, .02)), .028)
    # 갈대: 뒤쪽 물가와 앞 물가
    def reeds(x, y, z, n, sp, h0, h1):
        for _ in range(n):
            px, py, h = x + R.gauss(0, sp), y + R.gauss(0, .12), R.uniform(h0, h1)
            ln = -R.uniform(.02, .16) * h
            tube('reed', [(px, py, z), (px + ln * .3, py, z + h * .55), (px + ln, py, z + h)], [.014, .011, .006], 4)
            if R.random() < .55:
                tube('head', [(px + ln * .96, py, z + h * .97), (px + ln * 1.0, py, z + h * .99), (px + ln * 1.12, py, z + h + .22)], [.02, .034, .024], 7)
                tube('reed', [(px + ln * 1.12, py, z + h + .2), (px + ln * 1.2, py, z + h + .36)], .005, 3)
            for _ in range(2):
                s = R.choice([-1, 1])
                k.buf('reed').add([(px - .012, py, z + h * .2), (px + .012, py, z + h * .2), (px + s * h * .2, py - .04, z + h * R.uniform(.6, .85))], [(0, 1, 2)])
    for x, n, sp in ((43.6, 9, .3), (44.5, 6, .2), (56.6, 12, .35), (57.4, 7, .25), (62.9, 14, .4), (64.6, 8, .3), (65.6, 12, .3), (71.4, 10, .4), (73.6, 16, .5), (75.8, 12, .4)):
        reeds(x, 2.25, zf(x, 2.2), n, sp, .8, 2.0)
    for x, n in ((45.2, 9), (50.4, 12), (54.8, 8), (59.2, 14), (63.6, 8), (68.6, 12), (74.4, 12)):
        reeds(x, -1.72, -1.6, n, .26, .35, .85)
    # 버드나무
    k.place_tree(k.willow_mesh('w1', 6.2, seed=4, strands=340), 51.6, 1.95, 0, 1.0, 0)
    k.place_tree(k.willow_mesh('w2', 5.2, seed=8, strands=280, lean=.1), 75.0, 2.05, 0, 1.0, 0)
    # 울타리
    posts = []
    for i in range(5):
        x, t = 53.0 + 2.1 * i, (R.uniform(-.1, .1) if i != 3 else .42)
        z = zf(x, 1.5)
        h = 1.3
        tube('wood', [(x, 1.5, z - .1), (x + math.sin(t) * h, 1.5, z + math.cos(t) * h)], [.07, .055], 7)
        posts.append((x, z, t, h))
    for u, broken in ((.92, 2), (.52, None)):
        for i in range(4):
            (ax, az, at, h), (bx, bz, bt, _) = posts[i], posts[i + 1]
            p, q = Vector((ax + math.sin(at) * h * u, 1.43, az + math.cos(at) * h * u)), Vector((bx + math.sin(bt) * h * u, 1.43, bz + math.cos(bt) * h * u))
            if i == broken:
                tube('post', [tuple(p), tuple(p + Vector((.4, 0, -.55))), tuple(p + Vector((.75, -.05, -1.1)))], .01, 4)
                continue
            tube('post', [tuple(p.lerp(q, t) - Vector((0, 0, .12 * math.sin(math.pi * t)))) for t in [j / 8 for j in range(9)]], .01, 4)
    # 등불 둘(머리 자리 = Fx_Lamp1·2)
    for x, sy, s in ((46.0, 388, 1.0), (67.0, 429, .9)):
        y = .95
        z = k.z_at(sy, y)
        hx = x + .46 * s - (.05 if s < 1 else 0)
        zg = zf(x, y)
        tube('post', [(x, y, zg - .1), (x, y, zg + .4), (x, y, zg + .44), (x, y, z + .3)], [.12, .1, .055, .04], 10)
        for q in (.6, 1.7, z - .1):
            tube('post', [(x, y, q), (x, y, q + .06)], .075, 10)
        tube('post', [(x, y, z + .25), (x + .04, y, z + .5), (x + .2, y, z + .62), (hx - .04, y, z + .58), (hx, y, z + .42)], .032, 7)
        ring('post', (x + .17, y, z + .3), .13, .014, n=16, k=4, a0=0, a1=5)
        prism('lit', [(hx - .1, z - .16), (hx + .1, z - .16), (hx + .15, z + .16), (hx - .15, z + .16)], y - .11, y + .11)
        for q in (-1, 1):
            tube('post', [(hx + q * .1, y - .12, z - .17), (hx + q * .15, y - .12, z + .17)], .013, 4)
        box('post', hx - .13, hx + .13, y - .14, y + .14, z - .2, z - .15, .008)
        k.buf('post').add([(hx - .21, y - .2, z + .16), (hx + .21, y - .2, z + .16), (hx + .21, y + .2, z + .16), (hx - .21, y + .2, z + .16), (hx, y, z + .38)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)])
        k.lamp((hx, y - .5, z - .35), 95, (1, .66, .32), .12)
    # 표지판 기둥(판은 씬의 Fx_Sign이 매달아 흔든다)
    y = 1.0
    z = k.z_at(606, y)
    tube('wood', [(69.8, y, -.1), (69.82, y, z + .22)], [.075, .06], 8)
    tube('post', [(69.78, y, z), (70.62, y, z)], .024, 6)
    tube('post', [(69.8, y, z - .42), (70.2, y, z)], .016, 5)
    ball('post', (69.82, y, z + .25), .07, 8)
    quad('water', [(39.2, -9, -1.5), (78, -9, -1.5), (78, -.6, -1.5), (39.2, -.6, -1.5)])


def ground():
    bridge()
    broken_end()
    signal(14.6, 2.3)
    lantern(23.8, .52)
    bank()


# ---------------------------------------------------------------- 강과 건너편
def near():
    """철교 아래 강: 바위, 갈대, 물에 처박힌 경간."""
    L = lambda wx: ((wx - 960) * .8 + 960) / 100
    quad('water', [(-1, 3, -4), (67, 3, -4), (67, 15.2, -4), (-1, 15.2, -4)])
    # 무너진 경간: 왼쪽이 물속, 오른쪽이 들려 있다
    x0, a = L(3880), -.2
    q = Euler((.12, a, 0)).to_matrix()
    keep = dict(k._buf); k._buf.clear()
    truss(0, 2, 0, 0, .8, False, 'iron', 4.6)
    lattice(-.2, 5.4, -.5, -.5, -.05, False, 'iron', .64)
    for i in range(7):
        box('sleeper', .3 + .62 * i, .55 + .62 * i, -1.6, 0, -.04, .08, .02, .02)
    parts = dict(k._buf); k._buf.clear(); k._buf.update(keep)
    for key, b in parts.items():
        k.buf(*key).add([tuple(q @ Vector(v) + Vector((x0, 9.6, -4.75))) for v in b.v], b.f)
    for cx, cy, n in ((3.5, 7, 5), (11, 9, 7), (18.5, 6.4, 6), (26.5, 8.4, 6), (L(3700), 7.6, 6), (L(4180), 8.2, 9), (45, 7, 5), (55, 8, 6), (62, 6.6, 5)):
        for _ in range(n):
            s = R.uniform(.1, .5)
            k.rock('rock', (cx + R.gauss(0, .9), cy + R.gauss(0, .5), -4 + s * .1), s, .6)
    for cx, cy, n in ((5.2, 10.5, 22), (14.8, 11, 30), (23.0, 10.6, 18), (30.8, 11, 24), (48, 10.6, 22), (58, 11, 28)):
        for _ in range(n):
            x, y, h = cx + R.gauss(0, .5), cy + R.gauss(0, .3), R.uniform(.5, 1.3)
            tube('reed', [(x, y, -4.05), (x - .05 * h, y, -4 + h * .6), (x - .16 * h, y, -4 + h)], [.014, .01, .005], 4)
            if R.random() < .4:
                tube('head', [(x - .15 * h, y, -4 + h * .96), (x - .18 * h, y, -3.8 + h)], .03, 6)


def mid():
    """먼 강물. 건너편 숲이 비친다(비치는 숲은 카메라에 안 보이는 물체)."""
    quad('water', [(-1, 4, -4), (55, 4, -4), (55, 20.1, -4), (-1, 20.1, -4)])
    fir = k.fir_mesh('f', 2.6, seed=2)
    oak = k.tree_mesh('o', 1.9, k.OAK, 260, .12, seed=3)
    x = -.5
    while x < 54:
        k.place_tree(R.choice([fir, oak, oak]), x, 20.6 + R.uniform(0, .8), -4, R.uniform(.5, 1.0), hidden=True)
        x += R.uniform(.5, 2.4)
    box('dark', -1, 55, 20.4, 21, -4, -3.75, 0, hidden=True)
    for cx, cy in ((6.0, 12), (15.5, 15), (24, 13), (37.0, 14.5), (47, 12.5)):   # 모래톱과 갈대
        for _ in range(9):
            s = R.uniform(.12, .4)
            k.rock('rock', (cx + R.gauss(0, .8), cy + R.gauss(0, .3), -4), s * 1.3, .35)
        for _ in range(26):
            x, h = cx + R.gauss(0, .7), R.uniform(.25, .6)
            tube('reed', [(x, cy + .2, -4.02), (x - .12 * h, cy + .2, -4 + h)], [.012, .004], 4)


def hills():
    """건너편 강둑: 숲과 오두막, 철교 저편에 남은 트러스."""
    b = k.z_at(700)
    f = lambda x, y: b + .07 * k.wave(x, (1, .6, 1), (.5, 1.3, 0)) + .05 * y
    k.land('turf', 46, 0, 3.0, f, .3)
    fir = [k.fir_mesh('f' + str(i), 1.9, seed=i + 2) for i in range(2)]
    oak = [k.tree_mesh('o', 1.5, k.OAK, 420, .075, seed=3), k.tree_mesh('o2', 1.4, [(-x, y, z, r) for x, y, z, r in k.OAK], 420, .075, ('leaf2', 'leaf'), seed=5)]
    wil = k.willow_mesh('w', 1.7, ('leaf', 'leaf2'), 6, 60)
    bush = k.tree_mesh('b', .5, k.BUSH, 130, .06, trunk=.03, seed=7)
    x = -.3
    while x < 45.5:
        if not 23.6 < x < 34.6 or R.random() < .35:
            t = R.choice(fir + fir + oak + [wil])
            y = R.uniform(1.4, 2.8)
            k.place_tree(t, x, y, f(x, y) - .03, R.uniform(.6, 1.15))
        x += R.choice([R.uniform(.25, .7), R.uniform(.3, .8), R.uniform(1.2, 3.4)])
    for _ in range(90):
        x, y = R.uniform(0, 45), R.uniform(.1, 2.6)
        k.place_tree(bush, x, y, f(x, y) - .03, R.uniform(.5, 1.1))
    for _ in range(900):
        x = R.uniform(0, 45.5)
        tuft(x, R.uniform(-.02, .3), f(x, 0) - .05, 5, R.uniform(.1, .24), .07, ('reed', 'grass2', 'grass'), .01)
    # 저편 철교: 왼쪽 끝이 끊겼다
    s = .42
    y, zb = .9, b + .42
    truss(25.0, 6, y, zb, s, False, 'iron', 4.4)
    box('irond', 24.7, 33.6, y - .5, y + .3, zb - .3, zb - .02, .01)
    beam('iron', (24.7, y, zb - .1), (24.1, y, zb - .45), .1, .4); beam('iron', (24.75, y, zb + 4.4 * s), (24.4, y, zb + 4.4 * s - .5), .09, .1)
    for px in (26.8, 31.0):
        prism('stone', [(px - .22, zb - .3), (px + .22, zb - .3), (px + .3, b - 1.4), (px - .3, b - 1.4)][::-1], y - .4, y + .3)
    # 불 켜진 오두막
    house(30.6, 1.6, f(30.6, 1.6), 1.5)
    house(8.6, 1.9, f(8.6, 1.9), 1.2)


def house(x, y, z, s, lit=True):
    w, d, h = .56 * s, .42 * s, .32 * s
    box('wall', x - w / 2, x + w / 2, y, y + d, z - .15, z + h, .004)
    k.buf('roof').add([(x - w * .6, y - .05, z + h - .02), (x + w * .6, y - .05, z + h - .02), (x + w * .6, y + d, z + h), (x - w * .6, y + d, z + h), (x - w * .55, y + d / 2, z + h * 2.0), (x + w * .55, y + d / 2, z + h * 2.0)],
                      [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])
    box('stone', x + w * .28, x + w * .4, y + d * .3, y + d * .5, z + h, z + h * 2.3, 0)
    for q in (-.26, .22):
        box('lit' if lit else 'dark', x + w * q - .045 * s, x + w * q + .045 * s, y - .012, y, z + .1 * s, z + .21 * s, 0)
    box('dark', x - .04 * s, x + .04 * s, y - .012, y, z - .02, z + .19 * s, 0)


def far():
    """먼 강 건너: 전나무 능선, 불 켜진 마을 둘."""
    b = k.z_at(668)
    f = lambda x, y: b + .16 * k.wave(x, (1, .28, 2), (.5, .75, 0)) + .1 * y
    k.land('field', 37, 0, 4.0, f)
    fir = [k.fir_mesh('f' + str(i), 1.0, seed=i + 2, tiers=8, n=11) for i in range(2)]
    oak = k.tree_mesh('o', .55, k.OAK, 130, .045, seed=3)
    for _ in range(300):
        x, y = R.uniform(-.3, 37), R.uniform(.6, 3.9)
        if min(abs(x - 12.6), abs(x - 24.8)) < 1.5 and y < 3.4:
            continue
        k.place_tree(R.choice([fir[0], fir[1], oak]), x, y, f(x, y) - .03, R.uniform(.45, 1.0))
    for cx in (12.6, 24.8):
        for _ in range(17):
            x, y = cx + R.gauss(0, .75), R.uniform(.7, 3.0)
            house(x, y, f(x, y), R.uniform(.45, .62), R.random() < .75)
        z = f(cx, 2.8)
        box('wall', cx - .09, cx + .09, 2.7, 2.9, z, z + .6, 0)
        box('lit', cx - .03, cx + .03, 2.68, 2.7, z + .42, z + .52, 0)
        k.buf('roof').add([(cx - .12, 2.67, z + .6), (cx + .12, 2.67, z + .6), (cx + .12, 2.93, z + .6), (cx - .12, 2.93, z + .6), (cx, 2.8, z + 1.1)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])


# ---------------------------------------------------------------- 빛과 작업 목록
def light(kind):
    pink = (1, .5, .36)
    k.sun((-1, .34, -.17), 5.6 if kind == 'dusk' else 2.6, pink, .2)      # 노을 끝: 오른쪽 낮은 곳
    k.sun((-.35, -1, -.4), 1.6, (1, .56, .62), .5)                        # 뒤에서 드는 하늘빛
    k.sky_up([(-1, (30, 28, 56)), (-.05, (78, 68, 116)), (.05, (250, 176, 160)), (.22, (190, 134, 168)), (.42, (104, 92, 156)), (1, (52, 56, 110))], 1.0)


JOBS = {
    'ground': dict(width=W, build=ground, parts=[('dusk', 0, 2000), ('dusk', 2000, 4000), ('dusk', 4000, 5850), ('dusk', 5850, W)]),
    'near': dict(width=6544, build=near, mask=('water',), parts=[('dusk', 0, 3272), ('dusk', 3272, 6544)], lines=.7),
    'mid': dict(width=5392, build=mid, parts=[('dusk', 0, 5392)], lines=.5),
    'hills': dict(width=4528, build=hills, parts=[('soft', 0, 4528)], lines=.5),
    'far': dict(width=3664, build=far, parts=[('soft', 0, 3664)], lines=.35),
}


def finish(layer, img, P, s, mask):
    import numpy as np
    x, y = P.grid(img, s)
    warm = lambda cx, r: np.exp(-((x - cx) / r) ** 2)
    if layer == 'ground':
        on = P.ramp(x, 3990, 3940)                                          # 철교 쪽
        img = P.tint(img, FOG, (P.ramp(x, 1500, 3760) * .36) * on + (P.ramp(x, 4900, 4000) * .3 + P.ramp(x, 5600, 7700) * .16) * (1 - on))
        img = P.tint(img, FOG, P.ramp(y, 950, 1090) * .8 * on)              # 교각은 안개로 내려간다
        img = P.fade(img, 1 - (1 - P.ramp(x, 4080, 4560)) * P.ramp(y, 940, 1010) * (x > 3800))
        img = P.mist(img, (240, 196, 190), lambda x, y: np.exp(-(((x - 3980) / 420) ** 2 + ((y - 1000) / 110) ** 2)) * .5, 3, under=True, scale=s)
        for cx, cy, r in ((4646, 392, 250), (6741, 433, 225)):
            img = P.halo(img, cx, cy, r, (255, 190, 112), .62, s)
        return img
    if layer == 'near':
        glow = warm(3380, 700)
        img = P.fade(img, 1 - mask * (1 - P.ramp(y, 838, 960)))             # 먼 물(mid)로 녹아든다
        img = P.tint(img, (52, 44, 92), mask * P.ramp(y, 900, 1080) * (.62 - .3 * glow))
        wreck = P.ramp(x, 3180, 3260) * P.ramp(x, 3860, 3780)
        img = P.tint(img, (58, 48, 96), (1 - mask) * (1 - wreck) * .5)
        img = P.tint(img, FOG, (1 - mask) * (.1 + wreck * (.26 + .1 * P.ramp(y, 940, 1040))) + mask * .1)
        return P.mist(img, WARM, lambda x, y: np.exp(-((y - 912) / 40) ** 2) * (.22 + .4 * glow), 5, (700, 60), .9, scale=s)
    if layer == 'mid':
        glow = warm(3350, 800)
        img = P.tint(img, (70, 60, 112), P.ramp(y, 740, 1000) * .6)
        img = P.tint(img, FOG, .1 + .55 * P.ramp(y, 830, 716))
        img = P.tint(img, (255, 206, 178), glow * P.ramp(y, 960, 716) * .4)
        return P.mist(img, WARM, lambda x, y: np.exp(-((y - 712) / 26) ** 2) * (.45 + .3 * glow), 6, (900, 50), .8, scale=s)
    if layer == 'hills':
        img = P.tint(img, (128, 92, 160), np.full_like(x, .42))
        img = P.tint(img, (216, 160, 192), .12 + .46 * P.ramp(y, 590, 716) + .1 * warm(2700, 700))
        img = P.halo(img, 3060, 690, 90, (255, 190, 112), .5, s)
        return P.mist(img, WARM, lambda x, y: np.exp(-((y - 700) / 22) ** 2) * .5, 7, (600, 40), .9, scale=s)
    img = P.tint(img, (142, 98, 168), np.full_like(x, .62))
    img = P.tint(img, (218, 158, 188), .06 + .6 * P.ramp(y, 590, 700))
    for cx in (1260, 2480):
        img = P.halo(img, cx, 640, 130, (255, 190, 112), .34, s)
    return img
