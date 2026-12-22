"""산 아래 할아버지 집(1-1~1-6). 늦가을 오후, 장례가 끝난 빈집. 해는 창 너머 왼쪽 위에서 들어와 바닥에 길게 눕는다.

자리(장소 씬·게임 부품과 같게): 영정 둘 (1245·1435, y 280~480)은 비워 둔 굴뚝 벽, 촛불 (1190·1490, 526),
앨범 탁자 2220, 갓등 2260(y 384), 책상 서랍 3220, 가족사진 3430, 시계추 축 (3830, 514), 빨랫줄 (4784, 232)~(4982, 166),
사과나무 밑동 5070(사과가 5130, 410에서 떨어진다). 이웃집 굴뚝(가운데 층) (3867, 452).
마당(#167)은 꽃 계단밭: 사과나무 마당 → 돌계단 → 호박밭 단(5650~5950, y 690) → 돌계단 → 언덕 위 단(6200~, y 585)의 나무 대문 6330. PATH = 씬의 terrain.
창은 진짜 구멍이라 뒤 층이 비친다.
"""
import math

from mathutils import Euler, Vector

import kit as k
from kit import R, ball, beam, box, disc, leaf, prism, quad, ring, tube, tuft

W = 6736
PATH = [(-1, 810), (53.4, 810), (56.5, 690), (59.5, 690), (62.0, 585), (90, 585)]
GATE = 63.3
WY = 2.1                    # 뒷벽 앞면
END = 47.2                  # 집 끝(그다음 마당)
ROOMS = {'living': (-.2, 25.8, 150), 'dining': (25.8, 29.8, 176), 'study': (29.8, 39.4, 226), 'entry': (39.4, END, 176)}
WINDOWS = ((1.10, 5.60, 280, 650), (17.0, 19.4, 300, 640), (26.6, 28.8, 320, 580), (35.6, 37.2, 330, 540))
DOOR = (45.5, 47.0, 240)
Z = lambda sy, y=WY: k.z_at(sy, y)


def hz(x):
    """마당 길의 높이(집 안은 0)."""
    for (a, p), (b, q) in zip(PATH, PATH[1:]):
        if x <= b:
            return (810 - p - (q - p) * (x - a) / (b - a)) / 100 / k.CS
    return (810 - PATH[-1][1]) / 100 / k.CS


def setup():
    m = k.mat
    wood = lambda n, a, b, **q: m(n, a, b, 2.2, (.35, 5, 5), **{**dict(bump=.25, line=.6, vary=.14), **q})
    woodv = lambda n, a, b, **q: m(n, a, b, 2.2, (5, 5, .35), **{**dict(bump=.25, line=.6, vary=.1), **q})
    wood('floor', (142, 88, 56), (186, 122, 78), rough=.42, line=.42, vary=.16)
    m('parquet', (124, 76, 48), (164, 106, 66), 2.6, (3, 3, 3), bump=.2, rough=.4, line=.42, vary=.2)
    m('tile', (170, 92, 66), (204, 126, 90), 2.4, bump=.3, rough=.55, line=.5, vary=.16)
    m('flag', (136, 128, 126), (174, 164, 154), 1.8, bump=.5, rough=.7, line=.55, vary=.14, patch=((110, 112, 100), 1.6, .66))
    m('grout', (74, 58, 52), (92, 74, 64), 4, line=0)
    m('paper', (146, 160, 128), (160, 172, 138), 1.4, line=.3, vary=0)
    m('motif', (186, 194, 158), (198, 206, 170), 2, line=0, vary=.02)
    m('stripe', (206, 160, 94), (216, 172, 106), 1.4, line=.3, vary=0)
    m('stripe2', (186, 138, 78), (196, 148, 86), 1.4, line=0, vary=0)
    m('plaster', (206, 194, 174), (226, 214, 194), 1.2, bump=.35, line=.4, vary=.02, patch=((186, 170, 148), .8, .64))
    m('chimney', (196, 180, 156), (216, 202, 178), 1.4, bump=.5, line=.5, vary=.02, patch=((178, 160, 136), .9, .68))
    woodv('wains', (104, 122, 98), (122, 140, 112), bump=.1, vary=.06, line=.5)
    woodv('oakv', (98, 66, 46), (132, 92, 62))
    wood('oak', (98, 66, 46), (132, 92, 62))
    wood('dark', (64, 42, 36), (88, 58, 46), vary=.12)
    woodv('darkv', (70, 46, 38), (96, 64, 50), vary=.12)
    wood('walnut', (118, 72, 48), (154, 98, 64), rough=.45)
    woodv('walnutv', (118, 72, 48), (154, 98, 64), rough=.45)
    wood('honey', (176, 122, 72), (206, 152, 96), rough=.5)
    m('white', (232, 224, 208), (246, 240, 226), 2, bump=.08, line=.5, vary=.03)
    m('curtain', (168, 62, 54), (196, 84, 66), 2.4, (2, 2, .5), bump=.2, line=.45, vary=.03)
    m('curtain2', (82, 112, 84), (106, 136, 98), 2.4, (2, 2, .5), bump=.2, line=.45, vary=.03)
    m('lace', (240, 234, 222), (252, 248, 238), 3, bump=.2, line=.35, vary=.02)
    m('redch', (156, 52, 48), (188, 76, 62), 3, bump=.3, line=.5, vary=.04)
    m('bluech', (78, 108, 134), (104, 134, 156), 3, bump=.3, line=.5, vary=.04)
    m('cushion', (212, 170, 96), (230, 194, 122), 3, bump=.3, line=.5, vary=.05)
    m('throw', (214, 200, 174), (236, 226, 204), 6, bump=.5, line=.4, vary=.05)
    m('stone', (128, 118, 110), (174, 160, 142), 2.6, bump=.55, line=.6, vary=.2)
    m('mortar', (84, 74, 68), (104, 92, 84), 5, bump=.4, line=.1)
    m('soot', (26, 20, 20), (44, 34, 32), 4, line=.2, vary=.1)
    m('log', (92, 62, 46), (128, 88, 62), 5, (.6, 4, 4), bump=.6, line=.5)
    m('cut', (206, 164, 110), (228, 190, 136), 9, line=.5, vary=.08)
    m('ember', (240, 110, 40), (255, 180, 80), 6, emit=((255, 120, 40), 2.6), line=.1)
    m('flame', (255, 210, 120), (255, 236, 170), 1, emit=((255, 206, 120), 4), line=.1)
    m('wax', (240, 230, 208), (250, 242, 224), 2, line=.5)
    m('brass', (176, 132, 66), (222, 180, 104), 4, rough=.35, metal=.5, line=.5)
    m('gilt', (156, 112, 58), (204, 158, 92), 5, rough=.45, metal=.2, bump=.2, line=.6)
    m('iron', (44, 38, 42), (74, 64, 66), 5, rough=.5, metal=.4, line=.5)
    m('black', (40, 37, 48), (66, 61, 76), 3, (3, 3, .6), bump=.25, rough=.6, line=.9, vary=.1)
    m('leather', (34, 29, 35), (58, 51, 58), 4, rough=.25, line=.7)
    m('glassy', (150, 172, 186), (196, 212, 218), .8, rough=.15, line=.3)
    m('shade', (222, 170, 100), (240, 196, 128), 2, emit=((255, 196, 110), .9), line=.5)
    m('green', (44, 92, 76), (66, 118, 94), 2.2, (5, 5, .5), bump=.2, line=.6, vary=.04)
    m('lampg', (70, 118, 88), (100, 150, 112), 2, rough=.35, line=.5)
    for n, c in (('b1', (150, 58, 50)), ('b2', (62, 96, 122)), ('b3', (176, 142, 78)), ('b4', (84, 118, 82)), ('b5', (120, 78, 112)), ('b6', (206, 186, 146))):
        m(n, c, tuple(min(255, int(v * 1.2)) for v in c), 3, bump=.1, line=.55, vary=.12)
    m('page', (232, 222, 200), (246, 238, 220), 14, (.3, .3, 6), line=.3)
    m('sepia', (206, 180, 140), (226, 204, 166), 1.2, line=.1, vary=0)
    m('sepiad', (112, 84, 62), (136, 104, 78), 2, line=.1, vary=.04)
    m('sky', (188, 200, 204), (226, 214, 184), 1, line=0)
    m('hillp', (140, 148, 110), (168, 170, 122), 2, line=0)
    m('rug', (150, 46, 50), (176, 62, 60), 5, bump=.4, line=.4, vary=.03)
    m('rug2', (52, 92, 84), (70, 112, 98), 5, bump=.4, line=.4, vary=.03)
    m('rugl', (214, 178, 124), (232, 200, 150), 6, bump=.3, line=.25, vary=.05)
    m('rugd', (92, 34, 44), (112, 44, 50), 6, bump=.3, line=.25, vary=.05)
    m('rugd2', (30, 60, 62), (42, 76, 74), 6, bump=.3, line=.25, vary=.05)
    m('pot', (178, 98, 66), (212, 132, 92), 3, bump=.2, line=.5)
    m('gleaf', (74, 112, 62), (118, 150, 80), 3, line=.3)
    m('flower', (206, 48, 48), (238, 84, 70), 3, line=.3)
    m('yellow', (236, 180, 66), (250, 208, 104), 3, line=.3)
    m('petal', (244, 242, 236), (255, 253, 246), 2, line=.4, vary=.03, emit=((255, 246, 232), .06))
    m('wicker', (170, 122, 72), (218, 172, 112), 14, bump=.5, line=.5)
    m('yarn1', (184, 74, 84), (208, 104, 108), 18, (1, 4, 1), bump=.7, line=.4)
    m('yarn2', (108, 144, 176), (142, 174, 200), 18, (1, 4, 1), bump=.7, line=.4)
    m('china', (112, 156, 180), (150, 188, 206), 2, rough=.3, line=.5)
    m('paint', (230, 222, 204), (244, 238, 222), 1.5, bump=.3, line=.5, patch=((206, 190, 164), 1.0, .62))
    m('slate', (104, 98, 108), (146, 136, 140), 3, bump=.4, line=.6, vary=.22)
    # 마당과 바깥
    m('dirt', (176, 142, 96), (206, 172, 120), 1.6, bump=.5, line=.15, patch=((150, 146, 84), 1.1, .56))
    m('pumpkin', (214, 104, 38), (240, 146, 62), 2, bump=.2, rough=.45, line=.6, vary=.12)
    m('aster', (142, 104, 178), (178, 142, 208), 3, line=.25)
    m('straw', (196, 152, 84), (228, 188, 118), 9, (.4, 4, 4), bump=.6, line=.6)
    m('grass', (148, 156, 78), (208, 196, 112), 1.4, line=.12)
    m('grass2', (112, 128, 68), (156, 156, 84), 1.5, line=.12)
    m('step', (160, 156, 152), (198, 190, 180), 3, bump=.5, line=.55)
    m('bark', (106, 80, 64), (150, 118, 92), 4, (3, 3, .6), bump=.6, line=.6)
    m('leaf', (136, 140, 66), (184, 176, 86), 2, line=.16)
    m('leaf2', (196, 178, 84), (226, 196, 96), 2, line=.16)
    m('apple', (178, 36, 34), (222, 74, 50), 1.6, rough=.3, line=.55, vary=.12)
    m('fall1', (206, 92, 46), (230, 128, 62), 2, line=.14)
    m('fall2', (226, 166, 70), (242, 196, 100), 2, line=.14)
    m('fall3', (178, 62, 48), (206, 88, 60), 2, line=.14)
    m('hedge', (96, 116, 62), (138, 146, 76), 2, line=.14)
    m('field', (178, 160, 88), (206, 188, 108), 1.0, bump=.3, line=.1, patch=((138, 150, 80), .45, .5))
    m('roof', (178, 78, 60), (212, 112, 82), 4, (3, 1, 1), bump=.4, line=.5, vary=.12)
    m('wallh', (236, 220, 192), (248, 236, 212), 2, bump=.2, line=.4)
    m('pane', (104, 100, 116), (142, 140, 150), 2, line=.3)


# ---------------------------------------------------------------- 천·종이·책
def cloth(m, x0, x1, zt, zb, y, folds=7, amp=.06, flare=0.0, tie=None, pull=0.0):
    """주름진 천. tie = (높이, 조이는 비율), pull = 아래가 옆으로 끌리는 양."""
    nx, nz = folds * 6, 14
    vs = []
    cx = (x0 + x1) / 2
    for j in range(nz + 1):
        t = j / nz
        z = zt + (zb - zt) * t
        q = 1 + flare * t
        if tie:
            q *= 1 - tie[1] * math.exp(-((z - tie[0]) / .5) ** 2)
        for i in range(nx + 1):
            s = i / nx
            x = cx + (x0 + (x1 - x0) * s - cx) * q + pull * t * t
            vs.append((x, y - amp * (.6 + .5 * t) * math.sin(s * folds * 6.283 + .4 * math.sin(t * 3 + s * 9)), z))
    n = nx + 1
    k.buf(m).add(vs, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(nz) for i in range(nx)])


def books(x0, x1, y, z, h, lean=True):
    x = x0
    while x < x1 - .03:
        w = R.uniform(.045, .1)
        hh = h * R.uniform(.7, .97)
        a = R.uniform(.08, .2) if lean and R.random() < .05 else 0
        box(R.choice(('b1', 'b2', 'b3', 'b4', 'b5', 'b6', 'b1', 'b3')), x, min(x + w, x1) - .006, y - R.uniform(.24, .3), y, z, z + hh, .008, 0, ((x, y, z), Euler((0, a, 0))))
        x += w + a * hh * .8
        if R.random() < .05:
            x += R.uniform(.05, .16)


def pile(x, y, z, n, w=.7):
    for _ in range(n):
        h, ww, a = R.uniform(.07, .13), w * R.uniform(.75, 1.05), R.uniform(-.2, .2)
        rot = ((x, y, z), Euler((0, 0, a)))
        box(R.choice(('b1', 'b2', 'b3', 'b4', 'b5')), x - ww / 2, x + ww / 2, y - .24, y + .24, z, z + h, .012, 0, rot)
        box('page', x - ww / 2 + .02, x + ww / 2 + .004, y - .25, y + .2, z + .015, z + h - .015, 0, 0, rot)
        z += h
    return z


def frame(x0, x1, s0, s1, m='gilt', y=WY, w=.09):
    """벽에 걸린 액자 틀. 안쪽 그림은 따로."""
    a, b = Z(s1, y), Z(s0, y)
    for p in ((x0, x1, b - w, b), (x0, x1, a, a + w), (x0, x0 + w, a, b), (x1 - w, x1, a, b)):
        box(m, p[0], p[1], y - .09, y, p[2], p[3], .022)
    return a + w, b - w


# ---------------------------------------------------------------- 벽·바닥·천장
def shell():
    top = 9.6
    holes = {r: [(a, b, Z(s1), Z(s0), .02) for a, b, s0, s1 in WINDOWS if x0 < a < x1] for r, (x0, x1, _) in ROOMS.items()}
    holes['entry'].append((DOOR[0], DOOR[1], 0, Z(DOOR[2]), .02))
    for r, m in (('living', 'paper'), ('dining', 'plaster'), ('study', 'stripe'), ('entry', 'plaster')):
        x0, x1, _ = ROOMS[r]
        k.wall_holes(m, x0, x1, -.05, top, WY, WY + .3, holes[r], .5)
    box('plaster', -14, -.2, WY, WY + .3, 0, top, 0, hidden=True)
    box('plaster', -.6, -.2, -12, WY, 0, top, 0, hidden=True)
    # 무늬 벽지: 작은 꽃 마름모
    x0, x1, _ = ROOMS['living']
    for j in range(13):
        for i in range(62):
            x, z = x0 + .25 + .43 * i + (.215 if j % 2 else 0), 1.95 + .37 * j
            if any(a - .12 < x < b + .12 and Z(s1) - .1 < z < Z(s0) + .1 for a, b, s0, s1 in WINDOWS) or 11.3 < x < 15.5:
                continue
            for a in (0, 1.571, 3.1416, 4.712):
                r = .085 if a in (0, 3.1416) else .06
                c, s = math.sin(a), math.cos(a)
                quad('motif', [(x, WY - .004, z), (x + c * r * .5 + s * .022, WY - .004, z + s * r * .5 - c * .022), (x + c * r, WY - .004, z + s * r), (x + c * r * .5 - s * .022, WY - .004, z + s * r * .5 + c * .022)])
    x0, x1, _ = ROOMS['study']
    x = x0 + .1
    while x < x1:                                            # 줄무늬 벽지
        for a, b, s0, s1 in WINDOWS:
            if a - .3 < x < b:
                box('stripe2', x, x + .17, WY - .005, WY, 0, Z(s1), 0); box('stripe2', x, x + .17, WY - .005, WY, Z(s0), top, 0)
                break
        else:
            box('stripe2', x, x + .17, WY - .005, WY, 0, top, 0)
        x += .42
    # 판벽
    rail = Z(610)
    x = -.2
    while x < 25.8:
        if not (11.4 < x < 15.3):
            zt = min([rail] + [Z(s1) - .05 for a, b, s0, s1 in WINDOWS if a - .2 < x < b + .02])
            box('wains', x + .004, x + .216, WY - .05, WY, 0, zt, .014)
        x += .22
    for a, b in ((-.2, 1.05), (5.65, 11.5), (15.3, 16.95), (19.45, 25.8)):
        box('wains', a, b, WY - .1, WY, rail - .06, rail + .04, .02)
    box('wains', -.2, 11.5, WY - .09, WY, 0, .24, .02); box('wains', 15.3, 25.8, WY - .09, WY, 0, .24, .02)
    rail = Z(580)
    x = 29.8
    while x < 39.4:                                          # 서재: 도드라진 사각 판
        box('darkv', x + .02, x + .9, WY - .04, WY, .28, rail - .12, .02)
        box('oakv', x + .16, x + .76, WY - .075, WY, .44, rail - .3, .03)
        x += .92
    box('oak', 29.8, 39.4, WY - .11, WY, rail - .1, rail + .03, .02)
    box('oak', 29.8, 39.4, WY - .1, WY, 0, .26, .02)
    # 회벽의 나무 뼈대
    for x0, x1, s, xs in ((25.8, 29.8, 176, (26.2, 28.95, 29.4)), (39.4, END, 176, (39.75, 41.35, 43.9, 45.2))):
        zt = Z(s)
        for x in xs:
            box('oakv', x, x + .22, WY - .07, WY, 0, zt, .025, .008)
        for a, b in ((x0, 26.55), (28.85, x1)) if x0 < 30 else ((x0, 45.3),):
            box('oak', a, b, WY - .06, WY, Z(490), Z(470), .02, .006)
        box('oak', x0, x1 if x0 < 30 else 45.4, WY - .1, WY, 0, .24, .02)
    beam('oak', (39.97, WY - .03, Z(465)), (41.3, WY - .03, Z(190)), .2, .07, .02)
    beam('oak', (41.6, WY - .03, Z(190)), (43.0, WY - .03, Z(465)), .2, .07, .02)
    # 천장: 굵은 도리와 그 위 어두운 널, 서까래
    for r, (x0, x1, s) in ROOMS.items():
        z = Z(s, WY - .4)
        x = x0
        while x < x1:
            w = R.uniform(.5, .8)
            box('dark', x, min(x + w, x1) - .015, WY - .12, WY, z, top, .012)
            x += w
        box('dark', x0, x1, WY - .4, WY, z - .12, z + .16, .03, .01)
        box('oak', x0, x1, WY - .2, WY, z - .2, z - .1, .02)
        x = x0 + .6
        while x < x1 - .3:
            if r == 'living' and 11.1 < x < 15.5:            # 굴뚝 자리
                x += 1.3
                continue
            box('darkv', x, x + .34, WY - .75, WY, z + .16, top, .03, .015)
            x += 1.3 if r != 'study' else 1.05
    for x in (25.8, 29.8, 39.4):                             # 방 사이 기둥
        box('oakv', x - .3, x + .3, 1.35, WY + .1, 0, top, .04, .01)
        box('oakv', x - .36, x + .36, 1.29, WY, 0, .3, .03)
        for s in (-1, 1):
            c = max(r[2] for r in ROOMS.values() if abs((r[1] if s < 0 else r[0]) - x) < .01)
            beam('oak', (x + s * .22, 1.75, Z(c + 118, 1.75)), (x + s * .82, 1.75, Z(c - 6, 1.75)), .17, .2, .025)
    box('oakv', -.3, .16, 1.3, WY, 0, top, .04)


def floors():
    front = -11.8
    # 거실: 긴 널
    quad('grout', [(-1, front, -.02), (END, front, -.02), (END, WY + .4, -.02), (-1, WY + .4, -.02)])
    y = front
    while y < WY:
        w = .44
        x = -1 - R.random() * 3
        while x < 25.8:
            n = R.uniform(2.2, 4.6)
            if x + n > -.6:
                u = R.uniform(-.006, .006)
                box('floor', max(x, -.6) + .008, min(x + n, 25.8) - .008, y + .008, min(y + w, WY) - .008, -.05, u, .008)
            x += n
        y += w
    # 식당: 테라코타
    y, j = front, 0
    while y < WY:
        x = 25.8 - (.3 if j % 2 else 0)
        while x < 29.8:
            box('tile', max(x, 25.8) + .016, min(x + .6, 29.8) - .016, y + .016, min(y + .6, WY) - .016, -.05, R.uniform(-.008, .006), .02)
            x += .6
        y += .6; j += 1
    # 서재: 헤링본 쪽매
    herringbone(29.8, 39.4, front, WY)
    parquet_edge(29.8, 39.4, front, WY)
    # 현관: 판돌
    y, j = front, 0
    while y < WY:
        h = R.uniform(.5, .8)
        x = 39.4 - R.random() * .5
        while x < END:
            w = R.uniform(.6, 1.2)
            a, b = max(x, 39.4), min(x + w, END)
            if b - a > .06:
                box('flag', a + .02, b - .02, y + .02, min(y + h, WY + .3) - .02, -.05, R.uniform(-.01, .01), .03, .004)
            x += w
        y += h; j += 1
    for x, a, b in ((25.8, 'dark', 1), (29.8, 'dark', 1), (39.4, 'dark', 1)):
        box('dark', x - .12, x + .12, front, WY, -.05, .014, .01)


def herringbone(x0, x1, y0, y1, L=1.2, w=.3):
    """V자 쪽매. 조각을 45도로 놓고 방 안에 가운데가 드는 것만 둔다."""
    c = math.sqrt(.5)
    n = int((x1 - x0 + y1 - y0) / w) + 8
    for i in range(-n, n):
        for j in range(-n // 3, n // 3 + 1):
            # 직각 격자(u, v)에서 헤링본: 가로 조각과 세로 조각이 한 칸씩 어긋난다
            for vert in (0, 1):
                u = i * w + (L if vert else 0)
                v = i * w + j * 2 * L + (0 if not vert else -(L - w))
                a0, a1, b0, b1 = (u, u + L, v, v + w) if not vert else (u, u + w, v, v + L)
                m0, m1 = (a0 + a1) / 2, (b0 + b1) / 2
                x, y = x0 + (m0 - m1) * c, y0 + (m0 + m1) * c
                if not (x0 + .3 < x < x1 - .3 and y0 - .5 < y < y1 - .2):
                    continue
                hl, hw = (L / 2, w / 2)
                a = math.pi / 4 if not vert else 3 * math.pi / 4
                box('parquet', x - hl + .007, x + hl - .007, y - hw + .007, y + hw - .007, -.06, R.uniform(-.005, .005), .007, 0, ((x, y, 0), Euler((0, 0, a))))


def parquet_edge(x0, x1, y0, y1, w=.42):
    """쪽매 둘레의 테 널."""
    for a, b in ((x0, x0 + w), (x1 - w, x1)):
        y = y0
        while y < y1:
            n = R.uniform(1.6, 2.8)
            for i in range(2):
                box('walnut', a + w / 2 * i + .006, a + w / 2 * (i + 1) - .006, y + .006, min(y + n, y1) - .006, -.05, .008, .008)
            y += n
    box('walnut', x0, x1, y1 - .4, y1, -.05, .009, .01)


def rug(x0, x1, y0, y1, a, b, c):
    """a 바탕, b 밝은 무늬, c 짙은 테."""
    z = .03
    box(a, x0, x1, y0, y1, 0, z, .012)
    box(c, x0 + .14, x1 - .14, y0 + .12, y1 - .12, z, z + .004, 0)
    box(b, x0 + .2, x1 - .2, y0 + .17, y1 - .17, z, z + .006, 0)
    box(a, x0 + .26, x1 - .26, y0 + .22, y1 - .22, z, z + .009, 0)
    box(c, x0 + .5, x1 - .5, y0 + .44, y1 - .44, z, z + .011, 0)
    box(a, x0 + .56, x1 - .56, y0 + .5, y1 - .5, z, z + .014, 0)
    h = z + .02
    dia = lambda m, x, y, rx, ry, q: quad(m, [(x - rx, y, q), (x, y - ry, q), (x + rx, y, q), (x, y + ry, q)])
    n = max(2, round((x1 - x0 - 1.4) / 1.5))
    for i in range(n):
        x, y = x0 + .7 + (x1 - x0 - 1.4) * (i + .5) / n, (y0 + y1) / 2
        ry = (y1 - y0) / 2 - .62
        for r, m in ((1, b), (.86, c), (.62, b), (.5, a), (.24, b)):
            h += .0015
            dia(m, x, y, .72 * r, ry * r, h)
        for sx in (-1, 1):
            for sy in (-1, 1):
                dia(b, x + sx * .56, y + sy * ry * .8, .12, .2, h)
    m = int((x1 - x0) / .24)
    for i in range(m):
        x = x0 + .3 + (x1 - x0 - .6) * i / (m - 1)
        for y in (y0 + .33, y1 - .33):
            dia(b, x, y, .07, .08, z + .02)
    for i in range(int((y1 - y0) / .06)):
        y = y0 + .03 + .06 * i
        for x, s in ((x0, -1), (x1, 1)):
            box('rugl', min(x, x + s * .16), max(x, x + s * .16), y, y + .025, 0, .015, 0, .012)


def window(i, m=None, cafe=False):
    x0, x1, s0, s1 = WINDOWS[i]
    a, b = Z(s1), Z(s0)
    t = .1
    for p in ((x0 - t, x1 + t, b, b + t), (x0 - t, x0, a, b), (x1, x1 + t, a, b)):
        box('white', p[0], p[1], WY - .08, WY + .1, p[2], p[3], .018)
    box('white', x0 - .22, x1 + .22, WY - .36, WY + .3, a - .12, a, .025)
    box('white', x0 - .14, x1 + .14, WY - .06, WY, a - .26, a - .12, .02)
    n = 3 if x1 - x0 > 3 else 2
    for j in range(1, n):
        x = x0 + (x1 - x0) * j / n
        box('white', x - .035, x + .035, WY + .1, WY + .17, a, b, .012)
    for q in ((.62,) if n == 2 else (.36, .7)):
        z = a + (b - a) * q
        box('white', x0, x1, WY + .11, WY + .16, z - .028, z + .028, .01)
    for p in ((x0, x0 + .06), (x1 - .06, x1)):
        box('white', p[0], p[1], WY + .08, WY + .2, a, b, .01)
    box('white', x0, x1, WY + .08, WY + .2, a, a + .06, .01); box('white', x0, x1, WY + .08, WY + .2, b - .06, b, .01)
    if m:
        z = b + .34
        tube('iron', [(x0 - .5, WY - .22, z), (x1 + .5, WY - .22, z)], .032, 8)
        for x in (x0 - .52, x1 + .52):
            ball('brass', (x, WY - .22, z), .06, 10)
        zt = a + 1.2
        cloth(m, x0 - .46, x0 + .12, z - .04, a - .62, WY - .24, 5, .07, .15, (zt, .35), -.05)
        cloth(m, x1 - .12, x1 + .46, z - .04, a - .62, WY - .24, 5, .07, .15, (zt, .35), .05)
        for x in (x0 - .19, x1 + .19):
            box('brass', x - .2, x + .2, WY - .36, WY - .1, zt - .03, zt + .04, .015)
        for x in (x0 - .17, x1 + .17):
            for d in range(5):
                ring('brass', (x - .24 + .12 * d, WY - .22, z), .05, .01, 'x', 10, 4)
    if cafe:
        z = a + (b - a) * .56
        tube('brass', [(x0, WY - .02, z), (x1, WY - .02, z)], .018, 6)
        cloth('lace', x0 + .02, x0 + .5, z, a + .03, WY - .03, 5, .035)
        cloth('lace', x1 - .5, x1 - .02, z, a + .03, WY - .03, 5, .035)
        cloth('lace', x0, x1, b + .02, b - .34, WY - .04, 12, .03)


# ---------------------------------------------------------------- 거실
def armchair(x, w, m, y=1.2, cushion=None):
    """둥근 안락의자/소파. x = 가운데, w = 바깥 폭."""
    a, b = x - w / 2, x + w / 2
    for q in (a + .14, b - .14):
        for yy in (y - .42, y + .5):
            tube('walnut', [(q, yy, 0), (q, yy, .2)], [.035, .055], 8)
    box(m, a + .06, b - .06, y - .46, y + .6, .18, .5, .06)
    n = max(1, round((w - .6) / .95))
    for i in range(n):
        p, q = a + .27 + (w - .54) * i / n, a + .27 + (w - .54) * (i + 1) / n
        box(m, p + .01, q - .01, y - .58, y + .3, .5, .72, .09)
        box(m, p + .02, q - .02, y + .1, y + .46, .7, 1.6, .13, 0, ((p, y + .4, .7), Euler((-.12, 0, 0))))
        for j in range(2):
            for l in range(2):
                ball('dark', ((p + q) / 2 + (j - .5) * .36, y + .13 + .12 * l * .4, 1.1 + .28 * l), .025, 6)
    box(m, a + .08, b - .08, y + .3, y + .66, .3, 1.76, .15, 0, ((x, y + .5, .4), Euler((-.12, 0, 0))))
    for s, q in ((-1, a), (1, b)):
        lo, hi = (q, q + .28) if s < 0 else (q - .28, q)
        box(m, lo, hi, y - .5, y + .5, .2, .96, .06)
        tube(m, [(q - s * .13, y - .56, 1.0), (q - s * .13, y + .45, 1.02)], .175, 14)
        disc('walnut', (q - s * .13, y - .58, 1.0), .1, .03, 16)
    if cushion:
        box('cushion', cushion - .26, cushion + .26, y - .28, y - .08, .74, 1.22, .1, 0, ((cushion, y - .2, .74), Euler((-.25, .16, 0))))


def geranium(x, y, z, s=1.0, m='flower'):
    tube('pot', [(x, y, z), (x, y, z + .3 * s)], [.15 * s, .21 * s], 14)
    ring('pot', (x, y, z + .3 * s), .2 * s, .035 * s, 'z', 16, 6)
    for _ in range(int(46 * s)):
        a, r = R.uniform(0, 6.3), R.uniform(0, .27) * s
        leaf('gleaf', (x + r * math.cos(a), y + r * .8 * math.sin(a), z + (.36 + R.uniform(0, .26)) * s), .085 * s, (math.cos(a) * .6, -.6, .8))
    for _ in range(7):
        a, r = R.uniform(0, 6.3), R.uniform(.02, .24) * s
        c = (x + r * math.cos(a), y - .08 + r * .6 * math.sin(a), z + R.uniform(.62, .84) * s)
        tube('gleaf', [(x, y, z + .35 * s), c], .01, 4)
        for _ in range(9):
            leaf(m, tuple(Vector(c) + Vector((R.gauss(0, .035), R.gauss(0, .035), R.gauss(0, .03))) * s), .042 * s, (R.gauss(0, 1), -1, .8))


def fireplace():
    a, b, y = 11.5, 15.3, 1.55
    top = 9.6
    box('chimney', a, b, y + .1, WY + .1, Z(600, y), top, .07)
    # 막돌 앞면과 아치 화구
    fx0, fx1, fz = 12.4, 14.4, 1.35
    k.wall_holes('mortar', a, b, 0, Z(618, y), y + .02, WY, [(fx0, fx1, 0, fz, .35)], .1)
    rows, z = [], .0
    ztop = Z(622, y)
    while z < ztop - .05:
        h = min(R.uniform(.17, .28), ztop - z)
        x = a + .02
        while x < b - .02:
            w = min(R.uniform(.2, .46), b - .02 - x)
            if w < .1:
                break
            cx, cz = x + w / 2, z + h / 2
            hw = 1.0
            inside = fx0 - .06 < cx < fx1 + .06 and cz < fz + .02
            if not inside or cz > fz - .35 + .35 * math.sqrt(max(0, 1 - ((cx - 13.4) / hw) ** 2)) + .12:
                box('stone', x + .012, x + w - .012, y - R.uniform(.03, .09), y + .08, z + .012, z + h - .012, .045, .022)
            x += w
        z += h
    n = 11
    for i in range(n):                                       # 아치돌
        t0, t1 = math.pi * i / n, math.pi * (i + 1) / n
        q = lambda t, r: (13.4 + (1.0 + r) * math.cos(t), fz - .35 + (.35 + r) * math.sin(t))
        prism('stone', [q(t0 + .02, .02), q(t0 + .02, .25), q(t1 - .02, .25), q(t1 - .02, .02)][::-1], y - .1, y + .1, .02)
    box('soot', fx0 - .1, fx1 + .1, WY - .06, WY - .01, 0, 1.6, 0)
    box('soot', fx0 - .02, fx1 + .02, y, WY + .2, -.01, .015, 0)
    for x in (fx0 - .02, fx1):
        box('soot', x, x + .02, y, WY + .2, 0, 1.3, 0)
    for i, (x0, x1, yy, zz) in enumerate(((12.75, 14.05, 1.68, .16), (12.9, 14.15, 1.88, .17), (12.85, 13.95, 1.78, .34))):
        tube('log', [(x0, yy, zz), (x1, yy + .05, zz + .04 * (i - 1))], .085, 9)
    for _ in range(34):
        ball('ember', (R.gauss(13.4, .34), R.uniform(1.68, 2.0), R.uniform(.03, .12)), R.uniform(.02, .05), 6)
    for _ in range(40):
        ball('soot', (R.gauss(13.4, .45), R.uniform(1.62, 2.0), .02), R.uniform(.02, .06), 6)
    for x in (12.62, 14.2):                                  # 장작 받침
        tube('iron', [(x, 1.62, 0), (x, 1.62, .42)], .028, 7); ball('brass', (x, 1.62, .46), .05, 9)
    box('stone', a - .15, b + .15, .85, y + .1, 0, .07, .025)
    # 선반
    z = Z(596, y - .1)
    box('walnut', a - .22, b + .22, y - .34, WY, z - .12, z, .03)
    box('walnut', a - .1, b + .1, y - .2, WY, z - .24, z - .12, .02)
    for x in (a + .25, b - .25):
        prism('walnutv', [(x - .1, z - .62), (x + .1, z - .62), (x + .1, z - .24), (x - .1, z - .24)], y - .2, y, .02)
    yc = y - .12
    for x in (11.9, 14.9):                                   # 촛불(Fx_Candle)
        zc = Z(526, yc)
        tube('brass', [(x, yc, z), (x, yc, z + .03)], .12, 14); tube('brass', [(x, yc, z), (x, yc, z + .1)], .05, 10)
        tube('wax', [(x, yc, z + .08), (x, yc, zc - .1)], .05, 12)
        tube('iron', [(x, yc, zc - .1), (x, yc, zc - .05)], .008, 4)
        ball('flame', (x, yc, zc), (.035, .035, .085), 10)
        k.lamp((x, yc - .15, zc), 3.2, (1, .7, .36), .06)
    k.lamp((13.4, 1.45, .4), 20, (1, .46, .16), .25)
    # 부지깽이와 장작 바구니
    for i, x in enumerate((11.0, 11.12, 11.24)):
        tube('iron', [(x, 1.6, .1), (x + .02, 1.7, 1.3)], .016, 5); ring('brass', (x + .02, 1.7, 1.36), .05, .014, n=12, k=4)
    ring('iron', (11.12, 1.62, .06), .2, .02, 'z', 16, 5)
    bx, by = 15.95, 1.35
    for i in range(6):
        ring('wicker', (bx, by, .04 + .075 * i), .33 + .012 * i, .036, 'z', 22, 5)
    for i in range(9):
        a_ = R.uniform(-.25, .25)
        p = Vector((bx + R.uniform(-.2, .2), by + R.uniform(-.14, .14), .15))
        tube('log', [tuple(p), tuple(p + Vector((a_, R.uniform(-.1, .1), R.uniform(.5, .72))))], .062, 8)
        q = p + Vector((a_, 0, .72))


def radio(x=9.6, y=1.35):
    z = Z(650, y)
    tube('walnut', [(x, y, z - .07), (x, y, z)], .46, 24)
    tube('walnutv', [(x, y, .12), (x, y, .5), (x, y, .8), (x, y, z - .06)], [.05, .09, .05, .08], 10)
    for a in (.5, 2.6, 4.7):
        beam('walnut', (x, y, .16), (x + .4 * math.cos(a), y + .001, .04), .07, .09)
    cloth('lace', x - .3, x + .3, z + .005, z - .16, y - .47, 7, .02)
    pr = k.arch(x - .5, x + .5, z + .01, z + .74, .3)
    prism('walnut', pr, y - .26, y + .2, .04)
    prism('honey', k.arch(x - .43, x + .43, z + .07, z + .67, .26), y - .28, y - .2, .01)
    prism('cushion', k.arch(x - .36, x + .02, z + .16, z + .6, .18), y - .295, y - .2, .01)
    for i in range(7):
        box('walnut', x - .36 + .055 * i, x - .345 + .055 * i, y - .31, y - .28, z + .16, z + .56, 0)
    box('flame', x + .08, x + .38, y - .3, y - .2, z + .38, z + .52, .01)
    box('iron', x + .2, x + .21, y - .31, y - .28, z + .38, z + .52, 0)
    for q in (.14, .32):
        disc('brass', (x + q, y - .33, z + .24), .055, .05, 14, .01)
    tube('iron', [(x + .34, y, z + .6), (x + .62, y, z + 1.1)], .008, 4)
    k.lamp((x + .25, y - .55, z + .45), 1.0, (1, .72, .36), .05)


def basket(x, y):
    for i in range(7):
        ring('wicker', (x, y, .03 + .055 * i), .28 + .012 * i, .032, 'z', 22, 5)
    for c, m, r in (((x - .13, y - .05, .48), 'yarn1', .19), ((x + .14, y + .02, .46), 'yarn2', .17), ((x + .02, y - .16, .42), 'cushion', .13)):
        ball(m, c, r, 14)
        for j in range(7):
            ring(m, c, r * .97, .014, R.choice('xyz'), 18, 4, R.uniform(0, 3), R.uniform(4, 6.3))
    tube('honey', [(x + .02, y, .5), (x + .3, y - .02, 1.02)], [.014, .01], 5); tube('honey', [(x + .1, y, .5), (x + .44, y + .02, .94)], [.014, .01], 5)
    ball('b1', (x + .3, y - .02, 1.03), .024, 6); ball('b1', (x + .44, y + .02, .95), .024, 6)
    tube('yarn1', [(x - .25, y - .2, .3), (x - .42, y - .4, .02), (x - .7, y - .5, .015), (x - .85, y - .3, .015), (x - 1.05, y - .45, .015)], .012, 4)


def living():
    window(0, 'curtain'); window(1, 'curtain')
    geranium(4.9, WY - .14, Z(650), 1.0)
    pile(1.65, WY - .1, Z(650), 2, .5)
    basket(6.45, 1.15)
    armchair(7.75, 1.95, 'redch', 1.25)
    cloth('throw', 7.95, 8.5, 1.74, 1.02, 1.29, 4, .02)          # 등받이에 걸친 담요
    radio()
    fireplace()
    armchair(20.6, 2.9, 'bluech', 1.3, 19.75)
    # 달력
    x0, x1, z0, z1 = 19.9, 20.74, Z(452), Z(340)
    box('page', x0, x1, WY - .03, WY, z0, z1, .008); box('curtain', x0, x1, WY - .045, WY, z1 - .26, z1, .008)
    for r in range(4):
        for c in range(6):
            if (r, c) not in ((3, 4), (3, 5)):
                box('sepiad', x0 + .08 + .12 * c, x0 + .15 + .12 * c, WY - .034, WY - .02, z1 - .44 - .17 * r, z1 - .38 - .17 * r, 0)
    ring('flower', (x0 + .595, WY - .04, z1 - .75), .085, .012, n=16, k=4)
    ball('iron', ((x0 + x1) / 2, WY - .05, z1 + .03), .03, 8)
    # 갓등(2260): 천장에서 내려온다
    x, y = 22.6, .95
    z = Z(384, y)
    tube('iron', [(x, y, z + .5), (x, y, 9)], .012, 5)
    prism_ring('shade', x, y, z, z + .42, .46, .17)
    ball('flame', (x, y, z + .06), .09, 10)
    ball('brass', (x, y, z + .46), .06, 9)
    k.lamp((x, y, z - .1), 26, (1, .76, .44), .16)
    # 앨범 탁자(2220): 하윤이 앞에 선다
    y = .75
    z = Z(738, y)
    box('walnut', 21.0, 23.4, y - .42, y + .4, z - .1, z, .03)
    for x in (21.14, 23.26):
        for q in (y - .32, y + .3):
            tube('walnutv', [(x, q, 0), (x, q, z - .08)], [.035, .055], 8)
    box('honey', 21.1, 23.3, y - .34, y + .3, .22, .26, .01)
    pile(22.95, y, z, 2, .55)
    rot = ((22.05, y, z), Euler((0, 0, .06)))
    box('b1', 21.55, 22.55, y - .33, y + .3, z, z + .035, .01, 0, rot); box('page', 21.6, 22.5, y - .3, y + .27, z + .03, z + .12, .01, 0, rot)
    box('b1', 21.55, 22.55, y - .33, y + .3, z + .115, z + .15, .012, 0, rot); box('gilt', 21.8, 22.3, y - .14, y + .1, z + .15, z + .156, 0, 0, rot)
    # 풍경화
    a, b = frame(23.3, 24.75, 364, 464)
    box('sky', 23.39, 24.66, WY - .03, WY, a, b, 0)
    prism('hillp', [(23.39, a), (24.66, a), (24.66, a + .3), (24.3, a + .36), (23.9, a + .24), (23.39, a + .38)], WY - .036, WY)
    prism('sepiad', [(23.39, a), (24.66, a), (24.66, a + .12), (24.0, a + .18), (23.39, a + .1)], WY - .042, WY)
    tube('sepiad', [(24.25, WY - .045, a + .14), (24.25, WY - .045, a + .36)], .012, 4); ball('hillp', (24.25, WY - .045, a + .42), (.11, .01, .1), 10)
    rug(2.5, 10.4, -3.4, -.25, 'rug', 'rugl', 'rugd')
    # 벽 낮은 곳: 지팡이와 모자(할아버지 것)
    x = 16.55
    tube('walnut', [(x, WY - .3, 0), (x + .06, WY - .12, 1.55), (x + .02, WY - .12, 1.7), (x - .1, WY - .12, 1.72), (x - .14, WY - .12, 1.62)], .032, 7)
    # 옆 벽시계 대신 작은 선반: 등과 사진 엽서
    z = Z(470)
    box('walnut', 24.98, 25.42, WY - .26, WY, z, z + .04, .01)
    tube('pot', [(25.2, WY - .13, z + .04), (25.2, WY - .13, z + .2)], [.07, .1], 10)
    for _ in range(40):
        a_, r = R.uniform(0, 6.3), R.uniform(.02, .24)
        leaf('gleaf', (25.2 + r * math.cos(a_), WY - .16, z + .26 - r * 1.4 * R.random()), .06, (0, -1, .4))


def prism_ring(m, x, y, z0, z1, r0, r1, n=24):
    vs = [(x + r * math.cos(6.283 * i / n), y + r * math.sin(6.283 * i / n), z) for z, r in ((z0, r0), (z1, r1), (z1, r1 - .02), (z0, r0 - .02)) for i in range(n)]
    k.buf(m).add(vs, [(j * n + i, j * n + (i + 1) % n, ((j + 1) % 4) * n + (i + 1) % n, ((j + 1) % 4) * n + i) for j in range(4) for i in range(n)])


# ---------------------------------------------------------------- 식당
def chair(x, y, rz):
    p = (x, y, 0)
    q = Euler((0, 0, rz)).to_matrix()
    w = lambda v: tuple(q @ Vector(v) + Vector(p))
    for sx in (-1, 1):
        tube('walnutv', [w((sx * .27, -.25, 0)), w((sx * .25, -.23, .82))], .035, 8)
        tube('walnutv', [w((sx * .27, .27, 0)), w((sx * .25, .25, .84)), w((sx * .27, .36, 1.75))], .035, 8)
        tube('walnutv', [w((sx * .26, -.24, .35)), w((sx * .26, .26, .35))], .022, 6)
    tube('walnutv', [w((-.26, -.24, .42)), w((.26, -.24, .42))], .022, 6)
    box('honey', x - .32, x + .32, y - .3, y + .3, .8, .87, .03, 0, (p, Euler((0, 0, rz))))
    for zz in (1.15, 1.42, 1.68):
        box('walnut', x - .27, x + .27, y + .27 + (zz - .84) * .1, y + .31 + (zz - .84) * .1, zz - .05, zz + .06, .015, 0, (p, Euler((0, 0, rz))))


def lily(x, y, z, s):
    tube('gleaf', [(x, y, z), (x + .03, y, z + .4), (x + .05, y - .02, z + .8)], [.016, .013, .01], 5)
    for a, h in ((-.7, .3), (.6, .45), (-.3, .55)):
        p = Vector((x + .02, y, z + h))
        d = Vector((math.sin(a), -.2, .5)) * .34
        q = Vector((0, .0, 0)); w = Vector((.03, .02, 0))
        k.buf('gleaf').add([tuple(p), tuple(p + d * .5 + w), tuple(p + d), tuple(p + d * .5 - w)], [(0, 1, 2, 3)])
    c, up = Vector((x + .05, y - .03, z + .8)), Vector((.15, -.7, .7)).normalized()
    e1 = up.cross(Vector((.3, .2, 1))).normalized(); e2 = up.cross(e1)
    for i in range(6):
        t = 1.047 * i
        ax = e1 * math.cos(t) + e2 * math.sin(t)
        side = ax.cross(up)
        rows = []
        for u, wd in ((0, .2), (.3, .8), (.6, 1), (.85, .6), (1, .05)):
            pp = c + ax * s * u * (1 - .1 * u) + up * s * (.62 * u - .7 * u ** 2.6)
            rows.append((pp - side * wd * s * .25, pp - up * s * .05 * wd, pp + side * wd * s * .25))
        vs = [tuple(v) for r in rows for v in r]
        k.buf('petal').add(vs, [(3 * i_ + j, 3 * i_ + j + 1, 3 * i_ + j + 4, 3 * i_ + j + 3) for i_ in range(4) for j in range(2)])
    for i in range(5):
        t = 1.257 * i + .3
        q = c + (e1 * math.cos(t) + e2 * math.sin(t)) * s * .2 + up * s * .7
        tube('gleaf', [tuple(c), tuple(q)], .006, 3); ball('yellow', tuple(q), .02, 5)


def dining():
    window(2, None, True)
    x, y = 28.0, 1.0
    z = Z(674, y)
    chair(26.75, 1.15, -.9); chair(29.15, 1.15, .9)
    tube('honey', [(x, y, z - .06), (x, y, z)], .98, 36)
    tube('walnutv', [(x, y, .14), (x, y, .5), (x, y, .9), (x, y, z - .05)], [.09, .13, .07, .16], 14)
    for a in (.4, 1.97, 3.54, 5.11):
        tube('walnut', [(x, y, .26), (x + .3 * math.cos(a), y + .3 * math.sin(a), .16), (x + .52 * math.cos(a), y + .52 * math.sin(a), .03)], [.07, .055, .05], 8)
    n = 48                                                   # 식탁보
    vs = []
    for r, dz, f in ((.0, .012, 0), (1.0, .012, 0), (1.03, -.05, .3), (1.05, -.34, 1)):
        for i in range(n):
            a = 6.283 * i / n
            rr = r * (1 + .035 * f * math.sin(a * 12))
            vs.append((x + rr * math.cos(a), y + rr * math.sin(a), z + dz - .05 * f * math.sin(a * 4)))
    k.buf('lace').add(vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)])
    z += .015
    tube('petal', [(x, y - .1, z), (x, y - .1, z + .12), (x, y - .1, z + .3), (x, y - .1, z + .46), (x, y - .1, z + .52)], [.09, .13, .1, .055, .075], 16)
    lily(x, y - .1, z + .45, .27)
    x2 = 27.36
    tube('petal', [(x2, y - .3, z), (x2, y - .3, z + .02)], .2, 20); tube('china', [(x2, y - .3, z + .02), (x2, y - .3, z + .17)], [.08, .13], 16)
    ring('china', (x2 + .15, y - .3, z + .1), .05, .014, n=12, k=5); tube('log', [(x2, y - .3, z + .165), (x2, y - .3, z + .172)], .115, 16)
    x2 = 28.66
    ball('china', (x2, y - .12, z + .2), (.24, .24, .2), 18); tube('china', [(x2, y - .12, z), (x2, y - .12, z + .06)], .15, 14)
    tube('china', [(x2, y - .12, z + .37), (x2, y - .12, z + .41)], [.13, .06], 14); ball('china', (x2, y - .12, z + .45), .035, 8)
    tube('china', [(x2 - .2, y - .12, z + .18), (x2 - .34, y - .14, z + .28), (x2 - .4, y - .15, z + .4)], [.05, .035, .025], 8)
    ring('china', (x2 + .27, y - .12, z + .22), .1, .02, n=14, k=6)
    for i, m in enumerate(('china', 'pot')):                 # 고양이 그릇
        x2 = 29.2 + .42 * i
        tube(m, [(x2, .55, 0), (x2, .55, .11)], [.13, .18], 18); tube('dark', [(x2, .55, .1), (x2, .55, .114)], .15, 18)
    # 접시 선반
    za = Z(286)
    box('oak', 26.45, 28.9, WY - .24, WY, za - .05, za, .012)
    for i in range(6):
        x2 = 26.72 + .39 * i
        disc(('petal', 'china')[i % 2], (x2, WY - .13, za + .2), .18, .03, 24, .008)
        ring(('china', 'petal')[i % 2], (x2, WY - .135, za + .2), .13, .012, n=22, k=4)


# ---------------------------------------------------------------- 서재
def study():
    # 책장
    x0, x1, zt = 30.12, 31.6, Z(258, 1.75)
    y = 1.72
    for a, b in ((x0, x0 + .08), (x1 - .08, x1)):
        box('walnutv', a, b, y, WY, 0, zt, .015)
    box('walnut', x0 - .06, x1 + .06, y - .06, WY, zt, zt + .12, .025)
    box('dark', x0, x1, WY - .05, WY, 0, zt, 0)
    n = 6
    for i in range(n):
        z = .12 + (zt - .12) * i / n
        box('walnut', x0 + .06, x1 - .06, y + .02, WY, z - .05, z, .01)
        if i == 3:
            books(x0 + .1, x0 + .72, WY - .03, z, (zt - .1) / n - .14)
            tube('iron', [(x0 + 1.02, y + .16, z), (x0 + 1.02, y + .16, z + .12)], [.12, .03], 10); ball('china', (x0 + 1.02, y + .16, z + .3), .17, 16); ring('brass', (x0 + 1.02, y + .16, z + .3), .2, .012, n=18, k=4)
        else:
            books(x0 + .1, x1 - .1, WY - .03, z, (zt - .1) / n - .14)
    pile(30.72, .85, 0, 6, .78); pile(31.42, .95, 0, 3, .62)
    window(3, 'curtain2')
    # 책상: 서랍 3220
    a, b, y0, y1 = 30.84 + .9, 34.76, .75, 1.75
    a = 31.92
    z = Z(638, y0)
    box('walnut', a - .1, b + .1, y0 - .06, y1, z - .1, z, .03)
    box('green', a + .1, b - .1, y0 + .06, y1 - .12, z, z + .008, 0)
    c = 33.06
    box('walnutv', a, c, y0 + .03, y1 - .04, .1, z - .1, .02)
    box('walnutv', b - .14, b, y0 + .03, y1 - .04, 0, z - .1, .02)
    box('walnut', c, b - .1, y1 - .14, y1 - .06, .7, z - .1, .01)
    box('walnut', c, b - .1, y0 + .05, y0 + .1, z - .3, z - .1, .01)
    for q in (a + .08, c - .12):
        tube('walnutv', [(q, y0 + .12, 0), (q, y0 + .12, .1)], .05, 8)
    dz = (z - .24) / 2
    for i in range(2):
        z0 = .16 + dz * i
        box('honey', a + .07, c - .07, y0 - .015, y0 + .05, z0, z0 + dz - .06, .022)
        box('walnut', a + .15, c - .15, y0 - .03, y0 + .05, z0 + .08, z0 + dz - .14, .018)
        if i:
            disc('brass', (32.42, y0 - .05, z0 + dz / 2 - .02), .085, .03, 18, .008)
            box('iron', 32.405, 32.435, y0 - .056, y0 - .04, z0 + dz / 2 - .07, z0 + dz / 2 + .01, 0); ball('iron', (32.42, y0 - .052, z0 + dz / 2 + .01), .024, 8)
        else:
            for q in (32.2, 32.64):
                ring('brass', (q, y0 - .05, z0 + dz / 2 - .04), .06, .014, n=14, k=5, a0=3.14, a1=6.283)
    pile(33.0, 1.3, z, 3, .72)
    ring('brass', (33.65, y0 + .28, z + .03), .12, .02, 'z', 20, 5); tube('glassy', [(33.65, y0 + .28, z + .02), (33.65, y0 + .28, z + .03)], .11, 18); tube('walnut', [(33.77, y0 + .25, z + .03), (34.02, y0 + .18, z + .03)], .024, 6)
    box('page', 33.2, 33.62, y0 + .1, y0 + .5, z + .01, z + .03, 0, 0, ((33.4, y0 + .3, z), Euler((0, 0, .2))))
    tube('china', [(32.2, 1.2, z), (32.2, 1.2, z + .14)], [.07, .08], 12)
    for i in range(4):
        tube(('b1', 'honey', 'iron', 'b2')[i], [(32.2, 1.2, z + .05), (32.12 + .055 * i, 1.2, z + .42)], .012, 5)
    # 책상 등
    x = 34.3
    tube('brass', [(x, 1.4, z), (x, 1.4, z + .05)], .16, 18)
    tube('brass', [(x, 1.4, z + .04), (x - .16, 1.4, z + .55), (x + .1, 1.38, z + .92)], .018, 7)
    lx, lz = x + .22, z + .84
    prism('lampg', [(lx - .3, lz - .08), (lx + .3, lz - .02), (lx + .14, lz + .16), (lx - .12, lz + .14)], 1.2, 1.52, .03)
    ball('flame', (lx, 1.33, lz - .06), (.12, .06, .04), 8)
    k.lamp((lx, 1.2, lz - .16), 9, (1, .78, .46), .1)
    chair(33.95, .55, 2.7)
    # 가족사진(3430)
    p0, p1 = frame(33.4, 35.2, 360, 482, w=.1)
    box('sepia', 33.5, 35.1, WY - .03, WY, p0, p1, 0)
    prism('sepiad', [(33.5, p0), (35.1, p0), (35.1, p0 + .2), (34.4, p0 + .26), (33.5, p0 + .18)], WY - .034, WY)
    g = lambda x, h, r, hat: (prism('sepiad', [(x - r, p0 + .14), (x + r, p0 + .14), (x + r * .7, p0 + .14 + h * .7), (x - r * .7, p0 + .14 + h * .7)], WY - .042, WY),
                              ball('sepiad', (x, WY - .04, p0 + .14 + h * .84), (r * .55, .01, r * .6), 12),
                              hat and box('sepiad', x - r * .95, x + r * .95, WY - .045, WY, p0 + .14 + h * .95, p0 + .14 + h, 0),
                              hat and box('sepiad', x - r * .5, x + r * .5, WY - .045, WY, p0 + .14 + h * .98, p0 + .14 + h * 1.12, 0))
    g(34.0, .62, .11, True); g(34.3, .36, .075, False)
    ball('sepiad', (34.6, WY - .04, p0 + .22), (.1, .01, .075), 12); ball('sepiad', (34.69, WY - .04, p0 + .32), (.05, .01, .05), 10)
    tube('sepiad', [(34.92, WY - .04, p0 + .16), (34.92, WY - .04, p0 + .5)], .015, 4); ball('sepiad', (34.92, WY - .04, p0 + .6), (.14, .01, .13), 12)
    # 지구본과 낮은 책 탁자(창 아래)
    x, y = 36.4, 1.45
    box('walnut', 35.75, 37.05, y - .35, y + .4, .95, 1.02, .02)
    for q in (35.85, 36.95):
        for yy in (y - .27, y + .3):
            tube('walnutv', [(q, yy, 0), (q, yy, .96)], .035, 7)
    box('walnut', 35.8, 37.0, y - .3, y + .34, .3, .34, .01)
    books(35.95, 36.85, y + .25, .34, .5)
    tube('walnut', [(x - .2, y, 1.02), (x - .2, y, 1.1)], [.16, .06], 14); ball('b2', (x - .2, y, 1.36), .23, 18); ring('brass', (x - .2, y, 1.36), .27, .014, n=22, k=5)
    for i in range(7):
        ball('hillp', (x - .2 + .17 * math.cos(i * 1.3), y - .17 - .03 * math.sin(i), 1.36 + .14 * math.sin(i * 2.1)), (.07, .05, .05), 6)
    pile(36.8, y, 1.02, 2, .4)
    clock(38.3)
    rug(30.5, 36.3, -3.2, -.3, 'rug2', 'rugl', 'rugd2')


def clock(x):
    y = 1.62
    zp = Z(514, y)                                           # 추 축(Fx_Pendulum)
    zt = Z(330, y)
    box('walnutv', x - .42, x + .42, y - .02, WY, 0, .62, .03)
    box('walnut', x - .5, x + .5, y - .08, WY, 0, .16, .03); box('walnut', x - .46, x + .46, y - .06, WY, .58, .68, .02)
    for s in (-1, 1):
        box('walnutv', x + s * .33 - .05, x + s * .33 + .05, y, WY, .66, zp + .34, .015)
    box('soot', x - .34, x + .34, WY - .1, WY, .66, zp + .3, 0)
    box('walnut', x - .37, x + .37, y, WY, .66, .74, .01)
    box('walnut', x - .48, x + .48, y - .06, WY, zp + .28, zp + .38, .02)
    box('walnutv', x - .42, x + .42, y - .02, WY, zp + .38, zt - .1, .02)
    c = (zp + .38 + zt - .1) / 2
    disc('brass', (x, y - .05, c), .33, .05, 30, .01); disc('white', (x, y - .06, c), .28, .04, 30)
    for i in range(12):
        a = math.pi / 6 * i
        ball('iron', (x + .235 * math.sin(a), y - .062, c + .235 * math.cos(a)), .012 if i % 3 else .02, 5)
    beam('iron', (x, y - .07, c), (x - .1, y - .07, c + .13), .022, .008, 0); beam('iron', (x, y - .072, c), (x + .03, y - .072, c - .2), .016, .008, 0)
    box('walnut', x - .5, x + .5, y - .08, WY, zt - .12, zt, .02)
    prism('walnut', [(x - .5, zt), (x + .5, zt), (x + .1, zt + .3), (x - .1, zt + .3)], y - .06, WY, .02)
    ball('brass', (x, y, zt + .38), (.05, .05, .09), 10)
    for s in (-1, 1):
        ball('brass', (x + s * .42, y, zt + .06), .045, 8)


# ---------------------------------------------------------------- 현관
def coat(x):
    zt, zb = Z(446), Z(702)
    y = WY - .22
    n, h = 40, 16
    vs = []
    for j in range(h + 1):
        t = j / h
        w = (.12 + .17 * k.smooth(0, .12, t)) * (1 + .3 * t)
        for i in range(n + 1):
            s = 2 * i / n - 1
            vs.append((x + s * w, y - .15 * math.sqrt(max(0, 1 - s * s)) - .028 * t * math.sin(s * 15 + t * 2 + x), zt + (zb - zt) * t + .03 * math.sin(s * 9 + x) * t - .1 * s * s * (1 - t) ** 6))
    m = n + 1
    k.buf('black').add(vs, [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(h) for i in range(n)])
    for s in (-1, 1):
        tube('black', [(x + s * .23, y - .1, zt - .08), (x + s * .33, y - .14, zt - .7), (x + s * .335, y - .2, zt - 1.55)], [.08, .085, .075], 12)
        k.buf('leather').add([(x, y - .18, zt - .02), (x + s * .13, y - .15, zt - .03), (x + s * .15, y - .19, zt - .4), (x + s * .03, y - .2, zt - .85)], [(0, 1, 2, 3)])
    for j in range(3):
        ball('iron', (x + .03, y - .2 - .01 * j, zt - .95 - .3 * j), .025, 8)
    tube('brass', [(x, WY - .06, zt + .16), (x, WY - .24, zt + .2), (x, WY - .28, zt + .12), (x, WY - .24, zt + .06)], .016, 6)


def shoe(x, y, rz, s=1.0):
    p, q = Vector((x, y, 0)), Euler((0, 0, rz))
    w = lambda *v: tuple(p + q.to_matrix() @ (Vector(v) * s))
    ball('leather', w(0, -.13, .08), (.085 * s, .16 * s, .07 * s), 12, q)
    ball('leather', w(0, .12, .1), (.08 * s, .13 * s, .1 * s), 12, q)
    ball('soot', w(0, .13, .165), (.055 * s, .09 * s, .045 * s), 10, q)
    box('iron', x - .085 * s, x + .085 * s, y - .28 * s, y + .24 * s, 0, .03, .01, 0, (tuple(p), q))


def entry():
    # 거울
    x0, x1, s0, s1 = 40.08, 41.22, 330, 500
    a, b = Z(s1), Z(s0)
    cx, cz, rx, rz = (x0 + x1) / 2, (a + b) / 2, (x1 - x0) / 2, (b - a) / 2
    ov = lambda q: [(cx + (rx - q) * math.cos(t), cz + (rz - q) * math.sin(t)) for t in [6.283 * i / 40 for i in range(40)]]
    prism('gilt', ov(0), WY - .1, WY, .03); prism('glassy', ov(.11), WY - .115, WY - .05)
    # 콘솔 위 편지와 열쇠 그릇
    z = Z(620, 1.7)
    box('walnut', 40.0, 41.32, 1.5, WY, z - .07, z, .02)
    for q in (40.1, 41.22):
        tube('walnutv', [(q, 1.6, 0), (q, 1.6, z - .05)], [.035, .05], 8)
    box('walnut', 40.05, 41.27, 1.56, 1.62, z - .24, z - .07, .01); ball('brass', (40.66, 1.53, z - .15), .03, 8)
    for i in range(3):
        box('page', 40.2, 40.52, 1.62, 1.86, z + .012 * i, z + .012 * i + .01, 0, 0, ((40.36, 1.74, z), Euler((0, 0, .3 * i - .2))))
    tube('china', [(40.95, 1.78, z), (40.95, 1.78, z + .11)], [.08, .17], 16)
    # 외투 걸이와 검은 외투 셋(장례), 그 아래 검은 구두
    z = Z(428)
    box('walnut', 41.5, 44.2, WY - .09, WY, z - .09, z + .09, .025)
    for x in (41.9, 42.8, 43.7):
        coat(x)
    for i, x in enumerate((41.75, 42.05, 42.62, 42.93, 43.5, 43.8)):
        shoe(x, 1.25 + .06 * (i % 3), R.uniform(-.12, .12))
    shoe(43.1, .85, .5, .72); shoe(43.38, .8, .2, .72)        # 작은 구두 한 켤레(아무도 신지 않는다)
    box('dark', 41.5, 44.05, 1.0, 1.75, 0, .025, .01)
    # 우산꽂이
    x, y = 44.25, 1.45
    tube('china', [(x, y, 0), (x, y, .75)], [.17, .19], 18); ring('china', (x, y, .75), .19, .02, 'z', 18, 5)
    for i, m in enumerate(('black', 'black', 'walnut')):
        q = Vector((x + .06 * (i - 1), y, .1)); e = q + Vector((.1 * (i - 1), .04, 1.25))
        tube(m, [tuple(q), tuple(q.lerp(e, .6)), tuple(e)], [.03, .06, .02], 8)
        ring('walnut', tuple(e + Vector((.05, 0, .02))), .05, .014, n=10, k=5, a0=0, a1=3.6)
    # 현관문: 안으로 열렸다
    a, b, s = DOOR
    zt = Z(s)
    for p in ((a - .22, a, 0, zt + .22), (b, b + .2, 0, zt + .22), (a, b, zt, zt + .22)):
        box('oakv', p[0], p[1], WY - .12, WY + .32, p[2], p[3], .025)
    rot = ((a - .02, WY - .14, 0), Euler((0, 0, math.radians(38))))
    L = 1.5
    box('green', a - L, a - .02, WY - .2, WY - .12, .02, zt - .04, .015, 0, rot)
    for z0, z1 in ((.25, 1.05), (1.25, 2.45)):
        box('green', a - L + .2, a - .22, WY - .235, WY - .15, z0, z1, .03, 0, rot)
    box('white', a - L + .2, a - .22, WY - .225, WY - .1, 2.75, zt - .45, .02, 0, rot); box('glassy', a - L + .27, a - .29, WY - .235, WY - .1, 2.82, zt - .52, 0, 0, rot)
    box('white', a - L / 2 - .02, a - L / 2 + .02, WY - .24, WY - .1, 2.82, zt - .52, 0, 0, rot); box('white', a - L + .27, a - .29, WY - .24, WY - .1, 3.6, 3.64, 0, 0, rot)
    ball('brass', tuple(Vector(rot[0]) + rot[1].to_matrix() @ Vector((-L + .13, -.12, 2.2))), .06, 10)
    box('cushion', a - .35, b - .1, .55, 1.55, 0, .035, .012); box('dark', a - .25, b - .2, .65, 1.45, .03, .04, 0)
    box('flag', a - .1, b + .1, WY - .1, WY + .5, -.02, .05, .02)


# ---------------------------------------------------------------- 마당
def pumpkin(x, y, z, r):
    n, h = 40, 12
    vs = []
    for j in range(h + 1):
        t = math.pi * j / h
        for i in range(n):
            a = 6.283 * i / n
            q = r * math.sin(t) * (1 - .1 * abs(math.cos(4.5 * a)) ** 6)
            vs.append((x + q * math.cos(a), y + q * math.sin(a), z + r * .72 * (1 - math.cos(t)) - .16 * r * math.exp(-((math.pi - t) / .3) ** 2)))
    k.buf('pumpkin').add(vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(h) for i in range(n)])
    tube('gleaf', [(x, y, z + 1.24 * r), (x + .05 * r, y, z + 1.5 * r), (x + .28 * r, y, z + 1.66 * r)], [.13 * r, .09 * r, .07 * r], 7)


def bloom(x, y, z, h, m, s=.1):
    """겹꽃 하나: 줄기, 잎, 둥근 꽃송이."""
    c = Vector((x + R.uniform(-.08, .08), y - .03, z + h))
    tube('gleaf', [(x, y, z), tuple(c)], .012, 4)
    for _ in range(4):
        leaf('gleaf', (x + R.gauss(0, .06), y, z + h * R.uniform(.15, .8)), .08, (R.gauss(0, .6), -.8, .6))
    for j, (q, w) in enumerate(((1.0, 10), (.66, 8), (.3, 5))):
        for i in range(w):
            a = 6.283 * i / w + j * .3
            leaf(m, tuple(c + Vector((math.cos(a) * s * q, -.02 - .02 * j, math.sin(a) * s * q))), s * .5, (math.cos(a) * .5, -1, math.sin(a) * .5))
    if m != 'yellow':
        ball('yellow', tuple(c + Vector((0, -.06, 0))), s * .2, 6)


def garden(zf):
    """돌계단 둘과 단마다의 꽃밭."""
    for x0, x1 in ((53.4, 56.5), (59.5, 62.0)):               # 돌계단: 디딤판 가운데가 길 높이
        n = round((x1 - x0) / .38)
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            z = hz((a + b) / 2)
            y = -1.25
            while y < .95:
                w = R.uniform(.5, .95)
                box('step', a - .06, b + .03, y + .012, min(y + w, 1.0) - .012, z - .26, z + .03 + R.uniform(-.006, .008), .035, .01)
                y += w
        for y in (1.12, -1.42):                               # 양옆 화단 돌
            x = x0 - .2
            while x < x1 + .2:
                k.rock('stone', (x, y, zf(x, y) + .06), R.uniform(.15, .24), .8, 12)
                x += R.uniform(.24, .34)
        for t in (.02, .5, .98):                              # 나무 난간
            x = x0 + (x1 - x0) * t
            tube('walnutv', [(x, 1.3, zf(x, 1.3) - .1), (x, 1.3, hz(x) + 1.2)], [.06, .05], 8); ball('walnut', (x, 1.3, hz(x) + 1.24), .075, 10)
        tube('honey', [(x0 + (x1 - x0) * t, 1.3, hz(x0 + (x1 - x0) * t) + 1.08) for t in (.02, .5, .98)], .045, 8)
        tube('walnut', [(x0 + (x1 - x0) * t, 1.3, hz(x0 + (x1 - x0) * t) + .62) for t in (.02, .5, .98)], .03, 7)
    # 뒤 꽃밭: 단마다 꽃 색이 다르다
    beds = ((53.6, 56.4, ('flower', 'fall1', 'yellow')), (57.0, 59.3, ('yellow', 'fall1')), (59.6, 62.4, ('aster', 'petal', 'aster')), (66.2, 68.0, ('aster', 'flower', 'yellow')))
    for a, b, ms in beds:
        for _ in range(int((b - a) * 30)):
            x, y = R.uniform(a, b), R.uniform(1.45, 2.0)
            bloom(x, y, zf(x, y), R.uniform(.5, 1.25) * (.7 + .5 * (y - 1.45)), R.choice(ms), R.uniform(.08, .13))
        for _ in range(int((b - a) * 70)):
            x, y = R.uniform(a, b), R.uniform(1.4, 2.05)
            leaf(R.choice(('gleaf', 'grass2')), (x, y, zf(x, y) + R.uniform(.05, .6)), R.uniform(.07, .12), (R.gauss(0, .5), -.8, .6))
    # 앞 비탈 꽃
    for _ in range(720):
        x = R.uniform(53.6, 67.5)
        y = -1.75 - 6.5 * R.random()
        if math.sin(x * 1.5 + y * .7) > -.1:
            bloom(x, y, zf(x, y), R.uniform(.16, .34), R.choice(('petal', 'aster', 'yellow', 'aster') if x > 60 else ('petal', 'yellow', 'fall1')), R.uniform(.05, .08))
    # 호박밭 단
    for x, y, r in ((56.95, .95, .26), (57.4, 1.15, .4), (57.98, .92, .3), (58.75, 1.2, .46), (59.2, .9, .22)):
        pumpkin(x, y, zf(x, y) - .02, r)
    x, y = 57.05, -2.1
    for _ in range(3):
        pumpkin(x, y, zf(x, y) - .03, R.uniform(.16, .24)); x += R.uniform(.7, 1.0)
    for _ in range(170):
        x, y = R.uniform(56.8, 59.4), R.uniform(.8, 1.4)
        leaf(R.choice(('gleaf', 'grass2')), (x, y, zf(x, y) + R.uniform(.03, .2)), R.uniform(.1, .18), (R.gauss(0, .4), -.5, 1))
    # 짚 벌통 둘(언덕 위 단, 대문 오른쪽)
    for x, s in ((66.95, 1.0), (67.65, .86)):
        z = zf(x, 1.25)
        box('walnut', x - .36 * s, x + .36 * s, 1.0, 1.55, z + .32, z + .4, .015)
        for q in (-.28, .28):
            tube('walnutv', [(x + q * s, 1.2, z), (x + q * s, 1.2, z + .34)], .035, 6)
        for i in range(9):
            t = i / 9
            ring('straw', (x, 1.28, z + (.45 + .085 * i) * s + .4 * (1 - s)), .3 * s * math.sqrt(max(.03, 1 - t ** 2.6)), .055 * s, 'z', 22, 6)
        ball('soot', (x, .98, z + .52), (.06, .02, .05), 8)


def yard():
    zf = lambda x, y: .02 * math.sin(x * 1.7 + y) + .03 * k.smooth(-1, -8, y) + hz(x) * k.smooth(-10.5, -1.4, y)
    xs = [END - .1 + .25 * i for i in range(86)]
    ys = [-11.8 + .3 * i for i in range(55)]
    n = len(xs)
    k.buf('dirt').add([(x, y, zf(x, y)) for y in ys for x in xs], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(ys) - 1) for i in range(n - 1)])
    # 집 바깥벽 끝과 처마
    box('oakv', END - .3, END - .05, 1.1, WY + .3, 0, 9.6, .03)
    box('paint', END - .06, END + .5, 1.18, WY + .3, .0, 9.6, .05)
    box('stone', END - .12, END + .58, 1.08, WY + .3, 0, .34, .04)
    p, q = (46.9, Z(70, 1.3)), (51.1, Z(168, 1.3))
    sl = (q[1] - p[1]) / (q[0] - p[0])
    prism('dark', [(p[0], p[1] - .26), (q[0], q[1] - .26), (q[0], q[1] - .1), (p[0], p[1] - .1)], .5, WY + 1.2, .02)
    for i in range(7):
        x = 47.7 + .55 * i
        z = p[1] + sl * (x - p[0]) - .3
        box('oak', x, x + .13, .56, WY + 1, z - .1, z + .06, .012)
    for i in range(20):                                       # 슬레이트 지붕: 아래(오른쪽)부터 겹친다
        x1 = q[0] + .06 - i * .215
        yy = .42 - R.random() * .2
        while yy < WY + 1.2:
            w = R.uniform(.24, .4)
            z1 = p[1] + sl * (x1 - p[0])
            x0 = x1 - .3
            z0 = p[1] + sl * (x0 - p[0])
            t = .02 + R.uniform(0, .012)
            k.buf('slate', .006).add([(x0, yy + .008, z0 - .06), (x1, yy + .008, z1 - .02), (x1, yy + w, z1 - .02), (x0, yy + w, z0 - .06), (x0, yy + .008, z0 - .02), (x1, yy + .008, z1 + t), (x1, yy + w, z1 + t), (x0, yy + w, z0 - .02)], k._CF)
            yy += w
    # 빨랫줄(Fx_Laundry)
    y = 1.0
    A, B = (47.84, 232.0), (49.82, 166.0)
    line = []
    for i in range(21):
        t = i / 20
        line.append((A[0] + (B[0] - A[0]) * t, y, Z(A[1] + (B[1] - A[1]) * t + 14 * 4 * t * (1 - t), y)))
    tube('wax', line, .012, 5)
    tube('iron', [(47.7, 1.3, line[0][2]), line[0]], .02, 5); tube('iron', [line[-1], (49.82, y, line[-1][2] + .3)], .02, 5)
    geranium(48.12, 1.25, 0, 1.35, 'flower'); geranium(48.78, 1.3, 0, 1.25, 'yellow')
    geranium(47.95, .85, 0, .8, 'flower')
    # 물뿌리개
    x, y = 49.18, .8
    tube('lampg', [(x, y, 0), (x, y, .42)], [.21, .19], 18); ring('lampg', (x, y, .42), .19, .016, 'z', 18, 5)
    tube('lampg', [(x + .17, y, .14), (x + .42, y, .42), (x + .55, y, .56)], [.045, .032, .03], 8); tube('lampg', [(x + .54, y, .54), (x + .6, y, .62)], [.05, .1], 12)
    ring('lampg', (x - .02, y, .5), .17, .018, n=16, k=5, a0=0, a1=3.14); ring('lampg', (x - .22, y, .26), .12, .016, n=14, k=5, a0=1.2, a1=5.1)
    # 장작더미
    for r in range(6):
        for c in range(6 - (r > 3)):
            q = (49.62 + .235 * c + .115 * (r % 2), .13 + .205 * r)
            tube('log', [(q[0], 1.25, q[1]), (q[0], 1.95, q[1])], .108, 9); tube('cut', [(q[0], 1.235, q[1]), (q[0], 1.26, q[1])], .09, 9)
            ring('honey', (q[0], 1.232, q[1]), .05, .006, n=10, k=3)
    # 돌담: 단마다 한 층씩 올라간다
    y, wt = 2.15, Z(600, 2.15)
    for x0, x1, base in ((50.3, 54.9, 0), (54.9, 57.4, hz(56.4) * .72), (57.4, 60.6, hz(58)), (60.6, 62.9, hz(61.4)), (62.9, 68.5, hz(64))):
        z, top = base - (.9 if base else 0), base + wt
        while z < top - .02:
            h = min(R.uniform(.16, .32), top - z)
            x = x0 - R.random() * .2
            while x < x1:
                w = R.uniform(.22, .6)
                box('stone', max(x, x0) + .012, min(x + w, x1 + .06) - .012, y - R.uniform(.02, .1), y + .1, z + .012, z + h - .012, .05, .024)
                x += w
            z += h
        box('mortar', x0, x1, y + .03, y + .5, base - 1, top, 0)
        x = x0 - .1
        while x < x1:
            w = R.uniform(.5, .85)
            box('step', x + .01, x + w - .01, y - .16, y + .6, top, top + .15, .04, .015)
            x += w
    for x, h in ((51.6, 1.5), (56.3, 2.4), (58.6, 2.9), (60.9, 3.0), (65.9, 3.6), (67.2, 3.3)):
        for i, m in enumerate(('fall3', 'fall1')):
            k.ivy(x + .15 * i, y - .1, h, 80, .24, m)
    garden(zf)
    # 언덕 위 나무 대문(6330)
    g = GATE
    yy = 1.75
    u = hz(g + 1)
    Zg = lambda v: Z(v, yy) + u
    for x in (g + .06, g + 2.42):
        box('oakv', x - .13, x + .13, yy - .13, yy + .13, u - .1, Zg(440), .025)
        k.buf('oakv').add([(x - .19, yy - .19, Zg(440)), (x + .19, yy - .19, Zg(440)), (x + .19, yy + .19, Zg(440)), (x - .19, yy + .19, Zg(440)), (x, yy, Zg(412))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)])
    box('oak', g - .3, g + 2.78, yy - .1, yy + .1, Zg(470), Zg(450), .02)
    for s, x in ((1, g + .2), (-1, g + 2.28)):
        beam('oak', (x, yy, Zg(540)), (x + s * .5, yy, Zg(468)), .1, .1, .015)
    for i in range(9):
        x = g + .24 + .23 * i
        h = 2.0 + .28 * math.sin(math.pi * (i + .5) / 9)
        box('honey', x, x + .2, yy - .03, yy + .03, u + .14, u + h, .015, .006)
    for z in (.5, 1.65):
        box('walnut', g + .2, g + 2.3, yy - .07, yy - .02, u + z, u + z + .16, .015)
    beam('walnut', (g + .34, yy - .085, u + .66), (g + 2.16, yy - .085, u + 1.64), .13, .03, .008)
    ring('iron', (g + 2.08, yy - .09, u + 1.3), .08, .016, n=16, k=5); box('iron', g + 1.95, g + 2.2, yy - .08, yy - .03, u + 1.36, u + 1.44, .008)
    k.ivy(g + 2.44, yy - .1, u + 3.0, 130, .15, 'fall3')
    for q, m in ((g - .5, 'flower'), (g + 2.95, 'yellow')):            # 대문 앞 화분과 등불
        geranium(q, 1.3, zf(q, 1.3), 1.3, m)
    x, z = g - .3, Zg(478)
    tube('iron', [(x, yy - .12, z), (x - .02, yy - .3, z + .02), (x - .02, yy - .34, z - .1)], .018, 6)
    box('iron', x - .12, x + .08, yy - .44, yy - .24, z - .16, z - .12, .01); box('flame', x - .08, x + .04, yy - .4, yy - .28, z - .4, z - .18, .02); box('iron', x - .12, x + .08, yy - .44, yy - .24, z - .46, z - .42, .01)
    k.lamp((x - .02, yy - .6, z - .3), 9, (1, .78, .46), .1)
    # 사과나무(밑동 5070)
    x, y = 50.7, 1.45
    lobes = [(0, 0, .74, .2), (-.27, .02, .66, .17), (.27, -.02, .64, .18), (-.14, -.06, .84, .15), (.13, .04, .87, .16), (-.4, 0, .54, .12), (.42, .02, .54, .13), (.05, -.14, .6, .15), (-.18, -.12, .54, .13)]
    tr = k.tree_mesh('apple', 5.9, lobes, 1150, .115, ('leaf', 'leaf2'), .1, seed=12)
    k.place_tree(tr, x, y, 0, 1, 0)
    for i in range(44):
        l = R.choice(lobes)
        d = Vector((R.gauss(0, 1), -abs(R.gauss(0, 1)) - .5, R.gauss(-.3, .8))).normalized()
        c = Vector((x + l[0] * 5.9, y + l[1] * 5.9, l[2] * 5.9)) + Vector((d.x * l[3] * 5.6, d.y * l[3] * 5.6, d.z * l[3] * 4.6))
        ball('apple', tuple(c), R.uniform(.085, .115), 18); tube('bark', [tuple(c + Vector((0, 0, .08))), tuple(c + Vector((.02, 0, .17)))], .01, 4)
    ball('apple', (51.3, .6, Z(410, .6)), .11, 12)
    for _ in range(9):
        q = (R.uniform(49.3, 53.4), R.uniform(-1.6, 1.2))
        ball('apple', (q[0], q[1], .09), .095, 12)
    for i, (px, py, r) in enumerate(((47.9, -.2, .42), (49.0, -.42, .38), (50.2, -.2, .44), (51.4, -.5, .4), (52.6, -.24, .42), (57.1, -.3, .42), (58.3, -.5, .4), (59.3, -.24, .42), (62.8, -.4, .42), (64.0, -.24, .44), (65.3, -.46, .4), (66.6, -.24, .42))):
        k.rock('step', (px, py, zf(px, py) - .02), r, .16, 16)            # 디딤돌
    tube('step', [(52.22, .9, 0), (52.22, .9, .13)], [.2, .27], 16); tube('cushion', [(52.22, .9, .12), (52.22, .9, .135)], .22, 16)
    for _ in range(60):
        ball('yellow', (52.22 + R.gauss(0, .4), .7 + R.gauss(0, .35), .02), .022, 5)
    for _ in range(6200):
        px, py = R.uniform(END + .6, 67.6), R.choice([R.uniform(.9, 2.0), R.uniform(-11.5, -.9), R.uniform(-11.5, -.9)])
        if math.sin(px * 1.1 + py) + .5 * math.sin(px * 2.3 - py * 1.4) > -.1:
            tuft(px, py, zf(px, py) - .02, R.randint(4, 9), R.uniform(.1, .3), .11, ('grass', 'grass', 'grass2'), .014)
    for _ in range(2300):
        px, py = R.uniform(END + .3, 67.6), R.uniform(-11.5, 1.9)
        leaf(R.choice(('fall1', 'fall2', 'fall3', 'leaf2')), (px, py, zf(px, py) + .035), R.uniform(.05, .09), (0, 0, 1))
    box('step', 45.2, END + .9, .6, WY, -.04, .035, .03, .01)


def ground():
    shell()
    floors()
    living()
    dining()
    study()
    entry()
    yard()


# ---------------------------------------------------------------- 바깥
FALL = [('fall1', 'fall2'), ('fall2', 'leaf2'), ('fall3', 'fall1'), ('leaf', 'leaf2')]


def trees(h, leaves, ls, shape=k.OAK):
    return [k.tree_mesh(f't{i}', h, shape if i % 2 else [(-x, y, z, r) for x, y, z, r in shape], leaves, ls, m, seed=3 + i) for i, m in enumerate(FALL)]


def near():
    """담 너머 산울타리와 들꽃: 창 아래쪽과 마당 담 위로 보인다."""
    b = k.z_at(700)
    k.land('field', 58.6, 0, 5, lambda x, y: b + .06 * y, .5)
    hedge = [k.tree_mesh('h', 1.1, k.BUSH, 420, .07, ('hedge', 'grass2'), trunk=.02, seed=3), k.tree_mesh('h2', 1.1, k.BUSH, 420, .07, ('hedge', 'fall1'), trunk=.02, seed=4)]
    x = -.5
    while x < 58.6:
        k.place_tree(R.choice(hedge), x, R.uniform(.3, .8), b - .12, R.uniform(.72, 1.05))
        x += R.uniform(.5, .8)
    for _ in range(380):
        x = R.uniform(0, 58.6)
        ball(R.choice(('apple', 'yellow', 'petal')), (x, R.uniform(-.25, .1), b + R.uniform(.05, .8)), R.uniform(.03, .055), 7)


def house(x, y, z, s, roof='roof', chim=1):
    w, d, h = 2.4 * s, 1.7 * s, 1.1 * s
    box('wallh', x - w / 2, x + w / 2, y, y + d, z - .5, z + h, .01)
    prism(roof, [(x - w / 2 - .16 * s, z + h - .06 * s), (x + w / 2 + .16 * s, z + h - .06 * s), (x + w / 2 - .3 * s, z + h + 1.0 * s), (x - w / 2 + .3 * s, z + h + 1.0 * s)], y - .15 * s, y + d + .1, .01)
    for i in range(3):
        q = x - w / 2 + w * (i + .5) / 3
        box('pane', q - .16 * s, q + .16 * s, y - .02, y, z + .4 * s, z + .82 * s, .005); box('green', q - .3 * s, q - .18 * s, y - .03, y, z + .38 * s, z + .84 * s, .004); box('green', q + .18 * s, q + .3 * s, y - .03, y, z + .38 * s, z + .84 * s, .004)
    if chim:
        c = x + w * .2
        box('stone', c - .14 * s, c + .14 * s, y + d * .4, y + d * .4 + .3 * s, z + h, z + h + 1.5 * s, .01)
        return c


def mid():
    b = k.z_at(716)
    f = lambda x, y: b + .11 * y + .05 * k.wave(x, (1, .7, 0), (.6, 1.6, 1))
    k.land('field', 49, 0, 7, f, .4)
    tr = trees(2.6, 560, .085)
    # 이웃집: 굴뚝 꼭대기 (3867, 452)
    y, s = 3.0, 1.12
    hx = 38.67 - 2.4 * s * .2
    zb = k.z_at(456, y + 1.7 * s * .4) - (1.1 + 1.5) * s
    house(hx, y, zb, s)
    house(41.6, 4.6, f(41.6, 4.6) + .25, .85)
    x = .3
    while x < 49:
        y = R.uniform(1.4, 4.5)
        if not (36.4 < x < 40.6 and y < 4):
            k.place_tree(R.choice(tr), x, y, f(x, y) - .05, R.uniform(.55, .95))
        x += R.uniform(.9, 2.2)
    bush = k.tree_mesh('b', .7, k.BUSH, 240, .06, ('hedge', 'fall2'), trunk=.02, seed=9)
    for _ in range(68):
        x, y = R.uniform(0, 49), R.uniform(.3, 2.2)
        k.place_tree(bush, x, y, f(x, y) - .05, R.uniform(.5, 1))


def hills():
    b = k.z_at(690)
    f = lambda x, y: b + .16 * y + .16 * k.wave(x, (1, .4, 0), (.6, 1.1, 1))
    k.land('field', 41.8, 0, 6, f, .3)
    tr = trees(1.5, 380, .06)
    for _ in range(106):
        x, y = R.uniform(0, 41.8), R.uniform(.8, 5.6)
        k.place_tree(R.choice(tr), x, y, f(x, y) - .04, R.uniform(.5, 1.0))
    for _ in range(5):
        x, y = R.uniform(2, 40), R.uniform(2, 4.6)
        house(x, y, f(x, y), .34)


def far():
    b = k.z_at(640)
    f = lambda x, y: b + .14 * y + .22 * k.wave(x, (1, .35, 0), (.5, .8, 1))
    k.land('field', 34.6, 0, 6, f, .3)
    tr = trees(.7, 150, .04)
    for _ in range(470):
        x, y = R.uniform(0, 34.6), R.uniform(.5, 5.9)
        if math.sin(x * .8 + y) > -.4:
            k.place_tree(R.choice(tr), x, y, f(x, y) - .02, R.uniform(.5, 1.0))
    c = 13.9                                                  # 작은 마을과 첨탑
    for i in range(8):
        x, y = c + R.uniform(-1.4, 1.6), R.uniform(2.4, 3.6)
        house(x, y, f(x, y), .2, chim=0)
    x, y = c + .3, 3.0
    box('wallh', x - .1, x + .1, y, y + .2, f(x, y), f(x, y) + .75, 0)
    z = f(x, y) + .75
    k.buf('roof').add([(x - .13, y - .03, z), (x + .13, y - .03, z), (x + .13, y + .23, z), (x - .13, y + .23, z), (x, y + .1, z + .62)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])


# ---------------------------------------------------------------- 빛과 작업 목록
def light(kind):
    if kind == 'room':
        k.sun((.5, -1, -.62), 15, (1, .78, .5), .02)              # 창으로만 드는 오후 해
        k.sun((-.5, 1, -.7), 1.25, (1, .86, .74), 1.4)               # 앞에서 도는 은은한 빛
        k.sky((178, 156, 146), (140, 128, 142), .8)
    elif kind == 'yard':
        k.sun((.8, .55, -.72), 5.4, (1, .84, .62), .04)
        k.sky((206, 200, 206), (170, 184, 214), .75)
    else:
        k.sun((1, .4, -.5), 5.6, (1, .82, .58), .04)
        k.sky((232, 210, 190), (176, 186, 214), .75)


HAZE = (244, 220, 196)
JOBS = {
    'ground': dict(width=W, build=ground, parts=[('room', 0, 1600), ('room', 1600, 3200), ('room', 3200, 4730), ('yard', 4730, 5740), ('yard', 5740, W)]),
    'near': dict(width=5776, build=near, parts=[('out', 0, 2890), ('out', 2890, 5776)], lines=.6),
    'mid': dict(width=4816, build=mid, parts=[('out', 0, 2410), ('out', 2410, 4816)], haze=(HAZE, .14), lines=.7),
    'hills': dict(width=4096, build=hills, parts=[('out', 0, 4096)], haze=(HAZE, .3), lines=.5),
    'far': dict(width=3376, build=far, parts=[('out', 0, 3376)], haze=(HAZE, .5), lines=.35),
}


def finish(layer, img, P, s, mask):
    if layer != 'ground':
        return img
    import numpy as np
    x, y = P.grid(img, s)
    inside = x < END * 100
    for i, (a, b, s0, s1) in enumerate(WINDOWS):
        a, b = a * 100, b * 100
        rect = (x > a) & (x < b) & (y > s0) & (y < s1)
        d = (x - a) + (y - s0) * .55
        streak = np.exp(-((d % 260 - 90) / 34) ** 2) + .6 * np.exp(-((d % 260 - 160) / 14) ** 2)
        img = P.mist(img, (255, 246, 228), lambda *_: rect * (.10 + .15 * streak), 3, (200, 200), .3, True, s)
        w = b - a
        img = P.glow(img, [(a, s0 + 30), (b, s0 + 30), (b + 330, 960), (a + 250, 960)], (255, 206, 140), .15, 26, s)
        for j in range(2):
            q = a + w * (.1 + .5 * j)
            img = P.glow(img, [(q, s0 + 20), (q + w * .3, s0 + 20), (q + w * .3 + 330, 950), (q + 260, 950)], (255, 214, 150), .10, 12, s)
    a, b, s0 = DOOR[0] * 100, DOOR[1] * 100, DOOR[2]
    img = P.glow(img, [(a, s0), (b, s0), (b + 260, 960), (a + 200, 960)], (255, 216, 156), .18, 26, s)
    k_ = np.where(inside, 1, 0)
    img = P.tint(img, (40, 22, 30), k_ * (.62 * P.ramp(y, 270, -40)))
    img = P.tint(img, (44, 22, 30), k_ * .4 * P.ramp(y, 900, 1090))
    img = P.tint(img, (70, 40, 34), (1 - k_) * .3 * P.ramp(y, 900, 1090))
    img = P.halo(img, 2260, 392, 190, (255, 206, 130), .34, s)
    for cx in (1190, 1490):
        img = P.halo(img, cx, 526, 90, (255, 200, 120), .4, s)
    img = P.halo(img, 1340, 760, 190, (255, 130, 56), .3, s)
    return img
