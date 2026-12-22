"""나루터(7-1~7-7). 시간을 알 수 없는 곳. 강 건너 오른쪽 낮은 곳에서 흰 금빛이 온다. 그늘은 옅은 하늘색이다.

자리(장소 씬과 같게): 데크 x 960부터 오른쪽, 매달린 표지판 (670, 612), 나룻배 가운데 1480(할아버지 1380이 앞에 선다),
뱃머리 등불 (1776, 664), 데크 등불 x 1380·1800·…·3480 (y 690). FerryCall의 높이 표시가 뜨는 하늘(y 500~700)은 비워 둔다.
"""
import math

from mathutils import Euler, Vector

import kit as k
from kit import R, ball, beam, blade, box, leaf, prism, quad, ring, tube, tuft

W = 3856
WZ = -.8            # 물 높이
DX = 9.6            # 데크 왼쪽 끝
FR, BK = -1.05, 1.15
LAMPS = (13.8, 18.0, 22.2, 26.4, 30.6, 34.8)


def setup():
    m = k.mat
    m('board', (138, 104, 80), (192, 152, 116), 2.4, (5, .5, 5), bump=.4, line=.55, vary=.2, patch=((150, 146, 132), 1.4, .62))
    m('post', (108, 78, 62), (158, 118, 90), 3, (5, 5, .5), bump=.45, line=.7)
    m('moss', (92, 116, 84), (132, 150, 104), 4, bump=.6, line=.2)
    m('hull', (126, 78, 54), (176, 116, 78), 2.4, (.4, 5, 5), bump=.25, line=.7, vary=.14)
    m('hulld', (92, 58, 46), (130, 86, 64), 2.4, (.4, 5, 5), bump=.25, line=.6)
    m('rim', (170, 118, 78), (214, 162, 110), 3, (.4, 5, 5), bump=.2, line=.7)
    m('rope', (178, 150, 110), (220, 194, 150), 14, (1, 1, 1), bump=.6, line=.5)
    m('iron', (58, 50, 54), (92, 78, 76), 6, rough=.5, metal=.3)
    m('lit', (150, 110, 60), (190, 140, 80), .5, emit=((255, 226, 160), 1.6), line=.2)
    m('wicker', (170, 126, 78), (222, 180, 122), 14, bump=.5, line=.5)
    m('cloth', (226, 214, 200), (250, 242, 230), 3, bump=.2, line=.4)
    m('turf', (104, 134, 92), (148, 166, 108), 1.8, bump=.5, line=.2)
    m('earth', (150, 128, 104), (188, 162, 128), 2.4, bump=.6, line=.25, patch=((118, 132, 92), 1.5, .6))
    m('path', (196, 174, 146), (230, 210, 178), 2.2, bump=.4, line=.1, patch=((172, 152, 126), 1.4, .62))
    m('rock', (146, 146, 154), (196, 192, 190), 3, bump=.5, line=.55, patch=((138, 150, 118), 1.8, .62))
    m('grass', (128, 158, 96), (196, 208, 128), 1.2, line=.12)
    m('grass2', (92, 130, 92), (134, 164, 108), 1.5, line=.12)
    m('stem', (92, 134, 84), (132, 168, 102), 2, line=.2)
    m('lleaf', (84, 126, 86), (138, 170, 108), 2, line=.25)
    m('petal', (242, 240, 236), (255, 253, 246), 2, rough=.6, line=.42, vary=.03, emit=((255, 246, 232), .10))
    m('heart', (206, 218, 150), (232, 236, 180), 4, line=.1)
    m('stamen', (214, 126, 52), (240, 164, 76), 4, line=.1)
    m('reed', (150, 150, 100), (206, 194, 134), 2, line=.15)
    m('head', (130, 92, 66), (170, 124, 86), 3, line=.3)
    m('bark', (108, 90, 78), (156, 134, 112), 4, (3, 3, .6), bump=.6, line=.6, patch=((128, 142, 104), 1.6, .62))
    m('willow', (112, 150, 92), (164, 190, 112), 2, line=.1)
    m('willow2', (176, 200, 124), (220, 230, 160), 2, line=.1)
    m('leaf', (112, 146, 108), (156, 178, 126), 2, line=.12)
    m('leaf2', (140, 166, 120), (186, 198, 146), 2, line=.12)
    k.water('water', (74, 106, 134), (96, 130, 156), bump=.16, rough=.1)


# ---------------------------------------------------------------- 백합
def petal(m, c, ax, up, ln, wd, curl):
    """꽃잎 하나: 밑에서 벌어져 끝이 뒤로 말린다. ax = 뻗는 방향, up = 꽃 축."""
    side = ax.cross(up).normalized()
    rows = []
    for t, w in ((0, .25), (.3, .8), (.6, 1.0), (.85, .6), (1.0, .06)):
        p = c + ax * ln * (t * (1 - .12 * curl * t)) + up * ln * (.62 * t - .75 * curl * t ** 2.6)
        rows.append((p - side * wd * w, p - up * wd * .22 * w, p + side * wd * w))
    vs = [tuple(v) for r in rows for v in r]
    k.buf(m).add(vs, [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(4) for j in range(2)])


def flower(c, up, s):
    up = up.normalized()
    a = up.cross(Vector((.3, .2, 1))).normalized()
    b = up.cross(a)
    ph = R.uniform(0, 6.3)
    open_ = R.uniform(.75, 1.15)
    for i in range(6):
        t = ph + math.pi / 3 * i
        ax = (a * math.cos(t) + b * math.sin(t))
        petal('petal', c + ax * s * .04, ax * open_, up * (1.0 if i % 2 else 1.06), s, s * (.27 if i % 2 else .22), R.uniform(.8, 1.1))
    ball('heart', tuple(c + up * s * .08), s * .13, 6)
    for i in range(5):
        t = ph + 1.26 * i
        q = c + (a * math.cos(t) + b * math.sin(t)) * s * .2 + up * s * .72
        tube('heart', [tuple(c), tuple(q)], s * .018, 3)
        ball('stamen', tuple(q), (s * .06, s * .035, s * .05), 5)


def lily(x, y, z, h, s, n=2):
    lean = R.uniform(-.14, .14) * h
    top = Vector((x + lean, y, z + h))
    pts = [(x, y, z - .05), (x + lean * .3, y, z + h * .5), tuple(top)]
    tube('stem', pts, [.022, .017, .011], 5)
    for i in range(int(7 + h * 6)):                       # 가늘고 긴 잎
        t = .08 + .78 * R.random()
        p = Vector(pts[0]).lerp(top, t)
        a = R.uniform(0, 6.3)
        d = Vector((math.cos(a), math.sin(a) * .8, 0))
        ln = h * R.uniform(.2, .34) * (1.2 - t * .6)
        w = Vector((-d.y, d.x, 0)) * .024
        q1, q2 = p + d * ln * .5 + Vector((0, 0, ln * .36)), p + d * ln + Vector((0, 0, ln * R.uniform(-.05, .3)))
        k.buf('lleaf').add([tuple(p - w * .4), tuple(p + w * .4), tuple(q1 + w), tuple(q1 - w), tuple(q2)], [(0, 1, 2, 3), (3, 2, 4)])
    for i in range(n):
        a = R.uniform(-2.6, -.5) if R.random() < .8 else R.uniform(0, 3)
        up = Vector((math.cos(a), math.sin(a) * 1.1, R.uniform(.25, .8)))
        c = top + Vector((math.cos(a) * s * .6, math.sin(a) * s * .35, -.02 + s * .5 * i * R.uniform(.4, 1)))
        tube('stem', [tuple(top - Vector((0, 0, .04))), tuple((top + c) / 2 + Vector((0, 0, .03))), tuple(c)], .01, 4)
        flower(c, up, s)
    if R.random() < .5:                                    # 봉오리
        c = top + Vector((R.uniform(-.08, .08), -.02, s * .7))
        tube('stem', [tuple(top), tuple(c)], .009, 4)
        ball('heart' if R.random() < .4 else 'petal', tuple(c + Vector((0, 0, s * .25))), (s * .1, s * .1, s * .36), 7, Euler((R.uniform(-.3, .3), R.uniform(-.4, .4), 0)))


# ---------------------------------------------------------------- 꽃밭
def zf(x, y):
    shore = k.smooth(10.6, 8.3, x + .35 * math.sin(y * 1.3) - .28 * min(0, y + .5) * .9)
    front = k.smooth(-.5, -4.6, y) * .56
    back = .12 * k.smooth(.8, 2.4, y) * (1 + .6 * math.sin(x * 1.1))
    return -1.7 + (1.7 + .03 * k.wave(x, (1, 1.3, 0), (.6, 3.1, 1)) * (1 - math.exp(-abs(y))) + back - front) * shore


def garden():
    k.land('turf', 11.0, -9.6, 3.0, zf, .16, 1.6, -.6)
    xs = [-.5 + .15 * i for i in range(76)]
    vs, n = [], len(xs)
    for j, t in enumerate((0, .12, .3, .5, .7, .88, 1)):
        for x in xs:
            y = (-.52 + .07 * math.sin(x * 1.9) + .04 * math.sin(x * 5.1)) * (1 - t) + (.55 + .08 * math.sin(x * 1.4 + 2)) * t
            vs.append((x, y, zf(x, y) + (.02 if 0 < j < 6 else -.02)))
    k.buf('path').add(vs, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(6) for i in range(n - 1)])
    for _ in range(190):
        x, y, s = R.uniform(-.4, 9.5), R.gauss(0, .42), R.uniform(.012, .05)
        ball('rock', (x, y, zf(x, y) + .02), (s * 1.4, s, s * .7), 6)
    for _ in range(4600):
        x, y = R.uniform(-.5, 9.9), R.choice([R.uniform(.55, 2.9), R.uniform(-2.2, -.55), R.uniform(-9.3, -.6), R.uniform(-9.3, -.6)])
        if zf(x, y) > WZ:
            tuft(x, y, zf(x, y) - .02, R.randint(4, 8), R.uniform(.12, .32), .1, ('grass', 'grass2', 'grass2'), .014)
    for _ in range(1500):                                   # 물가 풀
        y = R.uniform(-9.4, -1.5)
        x = R.uniform(7.2, 10.4)
        if WZ - .04 < zf(x, y) < -.25:
            tuft(x, y, zf(x, y) - .02, R.randint(4, 8), R.uniform(.14, .4), .1, ('grass', 'grass2', 'reed'), .014)
    # 앞 꽃밭: 아래로 갈수록 가깝고 크다
    pts = []
    for _ in range(4000):
        if len(pts) > 300:
            break
        x, y = R.uniform(-.4, 9.4), -1.35 - 7.6 * R.random()
        room = (k.screen_y(y, zf(x, y)) - 822) / 97        # 꽃이 하윤 발과 길을 가리지 않는 높이
        if zf(x, y) < WZ + .1 or room < .36 or any((x - a) ** 2 + ((y - b) * .8) ** 2 < .36 ** 2 for a, b in pts):
            continue
        # 무리: 물결 모양으로 빈 곳을 남긴다
        if math.sin(x * 1.3 + y * 1.7) + .6 * math.sin(x * 2.9 - y) < -.55:
            continue
        pts.append((x, y))
        s = R.uniform(.17, .22) + .05 * min(1, -y / 8)
        lily(x, y, zf(x, y), min(R.uniform(.55, 1.05), room - s * .7), s, R.choice([1, 1, 2, 2]))
    for _ in range(105):                                    # 뒤 꽃밭
        x, y = R.uniform(-.4, 9.2), R.uniform(1.0, 2.8)
        if abs(x - 1.7) < .6 and y > 1.2:
            continue
        lily(x, y, zf(x, y), R.uniform(.55, 1.05), R.uniform(.14, .19), R.choice([1, 1, 2]))
    for _ in range(70):                                     # 물가 갈대
        x, y = R.uniform(8.6, 10.2), R.choice([R.uniform(-3.8, -1.4), R.uniform(1.6, 2.9)])
        h, z = R.uniform(.5, 1.25), max(zf(x, y), WZ - .05)
        ln = -R.uniform(.02, .16) * h
        tube('reed', [(x, y, z), (x + ln * .3, y, z + h * .55), (x + ln, y, z + h)], [.013, .01, .005], 4)
        if R.random() < .35:
            tube('head', [(x + ln, y, z + h * .98), (x + ln * 1.1, y, z + h + .18)], .028, 6)
        for _ in range(2):
            s = R.choice([-1, 1])
            k.buf('reed').add([(x - .012, y, z + h * .1), (x + .012, y, z + h * .1), (x + s * h * .22, y - .04, z + h * R.uniform(.55, .85))], [(0, 1, 2)])
    for _ in range(26):
        x, y = R.uniform(8.4, 10.2), R.uniform(-4.2, 2.6)
        k.rock('rock', (x, y, max(zf(x, y), WZ - .1)), R.uniform(.07, .26), .6)
    k.place_tree(k.willow_mesh('w', 6.9, seed=6, strands=430, lean=.05, width=.42), 1.5, 1.75, 0, 1.0, 0)
    # 표지판 기둥(판은 씬의 Fx_Sign이 매달아 흔든다)
    y = 1.0
    z = k.z_at(600, y)
    tube('post', [(6.4, y, -.1), (6.4, y, z + .16)], [.075, .06], 9)
    ball('post', (6.4, y, z + .2), (.09, .09, .06), 8)
    beam('post', (6.34, y, z), (7.1, y, z), .07, .07, .01)
    beam('post', (6.42, y, z - .38), (6.74, y, z - .02), .05, .05, .008)
    for q in (6.45, 6.95):
        tube('iron', [(q, y, z - .02), (q, y, z - .14)], .01, 4)


# ---------------------------------------------------------------- 데크와 나룻배
def dock():
    x = DX
    while x < 38.8:
        w = R.uniform(.25, .34)
        up = R.uniform(-.012, .014)
        box('board', x + .01, x + w - .01, FR - R.uniform(0, .09), BK + R.uniform(0, .09), -.075 + up, up, .014, .006, ((x, 0, 0), Euler((R.uniform(-.006, .006), 0, R.uniform(-.012, .012)))))
        for y in (FR + .16, BK - .16):
            ball('iron', (x + w / 2, y, up + .003), (.017, .017, .008), 6)
        x += w
    for y in (FR + .1, BK - .1):
        box('post', DX - .05, 38.8, y - .06, y + .06, -.26, -.08, .012)
    x, i = DX + .45, 0
    prev = None
    while x < 38.8:
        for y in (FR + .06, BK - .06):
            t = R.uniform(-.05, .05)
            tube('post', [(x + t, y, -3), (x, y, -.02 if y < 0 else .02)], [.115, .1], 10)
            tube('moss', [(x + t * .4, y, WZ - .06), (x + t * .38, y, WZ + .1 + R.uniform(0, .08))], [.13, .118], 10)
        box('post', x - .07, x + .07, FR, BK, -.38, -.24, .012)
        if prev is not None:
            a, b = ((prev + .1, FR + .04, -.34), (x - .1, FR + .04, WZ + .12))
            if i % 2:
                a, b = (a[0], a[1], b[2]), (b[0], b[1], a[2])
            beam('post', a, b, .085, .05, .01)
        prev = x
        x += R.uniform(2.3, 2.6)
        i += 1
    # 굵은 말뚝과 밧줄
    for x, h in ((10.0, 1.02), (21.0, .62), (33.0, .62)):
        y = BK + .02
        tube('post', [(x, y, -2), (x, y, h)], [.13, .115], 11)
        tube('iron', [(x, y, h - .02), (x, y, h + .03)], .125, 11)
        for i in range(5):
            ring('rope', (x, y, h - .34 + .05 * i), .128, .026, 'z', 16, 5)
    a, b = Vector((10.12, BK, .72)), Vector((12.0, 2.25, .52))
    tube('rope', [tuple(a.lerp(b, t) - Vector((0, 0, .34 * math.sin(math.pi * t)))) for t in [i / 14 for i in range(15)]], .022, 6)
    # 등불 말뚝
    for i, x in enumerate(LAMPS):
        y = 1.0
        z = k.z_at(690, y)
        tube('post', [(x, y, -.1), (x, y, z - .2)], [.075, .062], 10)
        box('iron', x - .11, x + .11, y - .11, y + .11, z - .2, z - .16, .008)
        prism('lit', [(x - .07, z - .16), (x + .07, z - .16), (x + .095, z + .1), (x - .095, z + .1)], y - .08, y + .08)
        for q in (-1, 1):
            tube('iron', [(x + q * .075, y - .09, z - .17), (x + q * .1, y - .09, z + .11)], .011, 4)
        k.buf('iron').add([(x - .15, y - .15, z + .1), (x + .15, y - .15, z + .1), (x + .15, y + .15, z + .1), (x - .15, y + .15, z + .1), (x, y, z + .24)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)])
        ring('iron', (x, y, z + .28), .04, .01, n=12, k=4)
        k.lamp((x, y - .35, z - .1), 5, (1, .74, .4), .1)
    basket(19.6, .55)
    coil(24.1, .5)
    crate(25.0, .55, .42, .4, .4)
    crate(25.62, .75, .36, .34, .3)
    crate(25.1, .6, .3, .28, .26, .4)
    oar((27.0, .3, .02), (26.52, .98, 1.4))
    basket(31.6, .6, .8)
    coil(36.0, .55, .8)


def basket(x, y, s=1.0):
    n = 18
    for i in range(7):
        t = i / 6
        ring('wicker', (x, y, .03 + .3 * s * t), (.2 + .07 * t) * s, .03 * s, 'z', n, 5)
    for i in range(n):
        a = 2 * math.pi * i / n
        tube('wicker', [(x + math.cos(a) * .19 * s, y + math.sin(a) * .19 * s, 0), (x + math.cos(a) * .285 * s, y + math.sin(a) * .285 * s, .34 * s)], .014 * s, 4)
    tube('wicker', [(x + .27 * s * math.cos(t), y, .32 * s + .34 * s * math.sin(t)) for t in [math.pi * i / 14 for i in range(15)]], .024 * s, 6)
    ball('cloth', (x, y, .33 * s), (.22 * s, .22 * s, .07 * s), 12)
    for i in range(3):
        flower(Vector((x - .1 * s + .1 * s * i, y - .08, .4 * s)), Vector((-.4 + .4 * i, -.8, .7)), .11 * s)


def coil(x, y, s=1.0):
    for j in range(4):
        for i in range(3):
            ring('rope', (x + R.uniform(-.01, .01), y, .035 + .055 * j), (.33 - .07 * i) * s, .032, 'z', 26, 6)
    tube('rope', [(x + .33 * s, y, .06), (x + .5 * s, y - .1, .03), (x + .62 * s, y + .02, .03), (x + .74 * s, y - .06, .03)], .03, 6)


def crate(x, y, w, d, h, z=0.0):
    box('hulld', x - w / 2 + .02, x + w / 2 - .02, y - d / 2 + .02, y + d / 2 - .02, z, z + h - .02, 0)
    n = max(3, int(h / .1))
    for i in range(n):
        a, b = z + h * i / n, z + h * (i + 1) / n
        box('board', x - w / 2, x + w / 2, y - d / 2 - .012, y - d / 2 + .02, a + .006, b - .006, .006, .003)
    for q in (-1, 1):
        box('post', x + q * (w / 2 - .035) - .035, x + q * (w / 2 - .035) + .035, y - d / 2 - .035, y - d / 2, z, z + h, .006)
    for i in range(4):
        box('board', x - w / 2, x + w / 2, y - d / 2 + d * i / 4 + .005, y - d / 2 + d * (i + 1) / 4 - .005, z + h - .02, z + h, .005)


def oar(p, q):
    p, q = Vector(p), Vector(q)
    d = (q - p).normalized()
    tube('rim', [tuple(p), tuple(q)], .026, 7)
    side = d.cross(Vector((0, 1, 0))).normalized()
    pr = [(0, .03), (.12, .085), (.36, .1), (.5, .07), (.55, 0)]
    pts = [q + d * a + side * b for a, b in pr] + [q + d * a - side * b for a, b in pr[::-1][1:]]
    n = len(pts)
    off = Vector((0, .014, 0))
    k.buf('rim').add([tuple(v - off) for v in pts] + [tuple(v + off) for v in pts], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)])


def hull_at(t, u):
    """배 겉면. t 0(왼쪽 고물)~1(오른쪽 이물), u 0(용골)~1(뱃전). → (x, 반폭, z)"""
    e = 2 * t - 1
    beamw = 1.02 * max(0, 1 - abs(e) ** 2.7) ** .72
    sheer = .30 + .16 * e * e + .42 * max(0, e) ** 3.2 + .14 * max(0, -e) ** 3
    keel = -1.18 + .30 * abs(e) ** 3 + .55 * max(0, e) ** 6
    rake = .22 * max(0, e) ** 4 * u - .1 * max(0, -e) ** 4 * u
    return 14.8 + e * 2.9 + rake, beamw * (u ** .55), keel + (sheer - keel) * u


def boat(part=None):
    """나룻배. part = 'front'(앞 뱃전만)·'back'(그 나머지) — 강 위(7-6)에서 셋이 배 안에 앉게 두 장으로 나눈다."""
    cy = 2.35
    n, rows = 40, 7
    for side in (-1, 1):
        if part == 'front' and side > 0:
            continue
        shade = part == 'back' and side < 0                 # 앞 뱃전은 그림자만
        for j in range(rows):                               # 겹판: 줄마다 아랫단이 살짝 나온다
            vs = []
            for i in range(n + 1):
                for u, out in ((j / rows, .045), ((j + 1.08) / rows, 0)):
                    x, b, z = hull_at(i / n, min(u, 1))
                    vs.append((x, cy + side * (b + out), z))
            k.buf('hull' if side < 0 else 'hulld', 0.0, shade).add(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)])
            inn = [(x, cy + (y - cy) * .94, z) for x, y, z in vs]
            k.buf('hulld', 0.0, shade).add(inn, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)])
        liner = [(q[0], cy + side * q[1] * .9, q[2]) for i in range(n + 1) for q in (hull_at(i / n, u) for u in (.04, .25, .5, .75, .98))]
        k.buf('hulld', 0.0, shade).add(liner, [(5 * i + r, 5 * i + r + 5, 5 * i + r + 6, 5 * i + r + 1) for i in range(n) for r in range(4)])   # 안쪽 널: 겹판 틈으로 빛이 새지 않게
        if shade:
            continue
        rail = []
        for i in range(n + 1):
            x, b, z = hull_at(i / n, 1)
            rail.append((x, cy + side * (b + .02), z + .02))
        tube('rim', rail, .055, 8)
        for i in range(3, n - 1, 4):                        # 늑골
            tube('rim', [(lambda q: (q[0], cy + side * q[1] * .9, q[2]))(hull_at(i / n, u)) for u in (.15, .4, .7, 1)], .03, 5)
    if part == 'front':
        return
    x, b, z = hull_at(1, 1)
    tube('rim', [(x - .4, cy, -.55), (x - .17, cy, -.1), (x - .06, cy, .42), (x + .03, cy, z + .2), (x + .02, cy, z + .3)], [.06, .07, .068, .06, .05], 8)   # 이물 기둥
    x, b, z = hull_at(0, 1)
    tube('rim', [(x + .26, cy, -1.1), (x + .1, cy, -.6), (x, cy, -.1), (x - .02, cy, z + .12)], [.085, .075, .06, .055], 8)
    for t in (.24, .48, .72):                               # 앉는 자리
        x, b, z = hull_at(t, .84)
        box('rim', x - .2, x + .2, cy - b, cy + b, z - .04, z + .01, .012)
    x, b, z = hull_at(.3, .84)
    ball('cloth', (x + .02, cy - .3, z + .05), (.24, .3, .07), 12)
    a, q = Vector((13.9, cy - .25, .38)), Vector((16.5, cy - .72, .62))
    oar(tuple(a), tuple(q)); oar((13.6, cy + .3, .36), (16.2, cy + .5, .55))
    # 뱃머리 등불(Fx_LampBoat)
    lx, z = 17.76, k.z_at(664, cy - .1)
    x, b, zr = hull_at(.93, 1)
    tube('post', [(17.36, cy, -.1), (17.36, cy, zr), (17.38, cy, z + .32), (17.5, cy, z + .47), (17.68, cy, z + .47), (lx, cy, z + .36)], [.045, .042, .034, .03, .026, .02], 8)
    y = cy
    tube('iron', [(lx, y, z + .36), (lx, y, z + .22)], .01, 4)
    prism('lit', [(lx - .09, z - .14), (lx + .09, z - .14), (lx + .12, z + .12), (lx - .12, z + .12)], y - .1, y + .1)
    for q in (-1, 1):
        tube('iron', [(lx + q * .095, y - .11, z - .15), (lx + q * .125, y - .11, z + .13)], .012, 4)
    box('iron', lx - .12, lx + .12, y - .12, y + .12, z - .18, z - .14, .008)
    k.buf('iron').add([(lx - .18, y - .18, z + .12), (lx + .18, y - .18, z + .12), (lx + .18, y + .18, z + .12), (lx - .18, y + .18, z + .12), (lx, y, z + .28)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)])
    k.lamp((lx, y - .4, z - .15), 12, (1, .74, .4), .1)


def ground():
    garden()
    dock()
    boat()
    quad('water', [(-1, -12, WZ), (39, -12, WZ), (39, 5.5, WZ), (-1, 5.5, WZ)])
    for _ in range(46):                                     # 물에 뜬 꽃잎
        x, y = R.uniform(9, 24), R.uniform(-9, -1.8)
        s = R.uniform(.05, .09)
        petal('petal', Vector((x, y, WZ + .01)), Vector((math.cos(x * 9), math.sin(x * 9), 0)), Vector((0, 0, 1)), s * 1.8, s * .5, .2)


# ---------------------------------------------------------------- 강과 건너편
def near():
    quad('water', [(-1, -6, -.8), (36, -6, -.8), (36, 8.4, -.8), (-1, 8.4, -.8)])
    for cx, cy, n in ((2.0, 6.8, 34), (5.4, 7.4, 26), (12.6, 7.3, 20)):
        for _ in range(n):
            x, y, h = cx + R.gauss(0, .45), cy + R.gauss(0, .2), R.uniform(.35, .95)
            tube('reed', [(x, y, -.85), (x - .05 * h, y, -.8 + h * .6), (x - .15 * h, y, -.8 + h)], [.013, .01, .005], 4)
            if R.random() < .35:
                tube('head', [(x - .14 * h, y, -.8 + h * .96), (x - .17 * h, y, -.64 + h)], .026, 6)
        for _ in range(5):
            k.rock('rock', (cx + R.gauss(0, .6), cy - .3 + R.gauss(0, .15), -.8), R.uniform(.06, .2), .5)


def mid():
    quad('water', [(-1, -8, -.8), (32, -8, -.8), (32, 10.1, -.8), (-1, 10.1, -.8)])
    oak = k.tree_mesh('o', 1.0, k.OAK, 240, .07, seed=3)
    x = -.5
    while x < 32:
        if x < 15 or R.random() < .4:
            k.place_tree(oak, x, 10.6, -.8, R.uniform(.5, 1.0), hidden=True)
        x += R.uniform(.4, 1.4)


def hills():
    """건너편 둑: 버드나무와 둥근 나무. 해 쪽(오른쪽)은 비워 빛에 지운다."""
    b = k.z_at(664)
    f = lambda x, y: b + .05 * k.wave(x, (1, .6, 1), (.5, 1.3, 0)) + .05 * y
    k.land('turf', 28.5, 0, 2.4, f, .3)
    oak = [k.tree_mesh('o', 1.15, k.OAK, 460, .055, seed=3), k.tree_mesh('o2', 1.05, [(-x, y, z, r) for x, y, z, r in k.OAK], 460, .055, ('leaf2', 'leaf'), seed=5)]
    wil = k.willow_mesh('w', 1.5, ('leaf', 'leaf2'), 6, 90)
    pop = k.tree_mesh('p', 1.5, k.POPLAR, 1500, .05, seed=5)
    bush = k.tree_mesh('b', .4, k.BUSH, 130, .045, trunk=.03, seed=7)
    x = .2
    while x < 28:
        gap = abs(x - 20) < 4.5
        if not gap or R.random() < .25:
            y = R.uniform(1.0, 2.2)
            k.place_tree(R.choice(oak + oak + [wil, wil, pop]), x, y, f(x, y) - .03, R.uniform(.6, 1.1) * (.7 if gap else 1))
        x += R.choice([R.uniform(.3, .8), R.uniform(.3, .8), R.uniform(1.2, 2.8)])
    for _ in range(70):
        x, y = R.uniform(0, 28), R.uniform(.05, 1.8)
        k.place_tree(bush, x, y, f(x, y) - .03, R.uniform(.4, 1.0))
    for _ in range(700):
        x = R.uniform(0, 28.4)
        tuft(x, R.uniform(-.02, .25), f(x, 0) - .04, 5, R.uniform(.08, .2), .06, ('reed', 'grass2', 'grass'), .009)


def far():
    b = k.z_at(652)
    f = lambda x, y: b + .1 * k.wave(x, (1, .4, 2), (.5, .9, 0)) + .07 * y
    k.land('turf', 25.6, 0, 3.0, f)
    oak = k.tree_mesh('o', .5, k.OAK, 130, .04, seed=3)
    pop = k.tree_mesh('p', .62, k.POPLAR, 700, .03, seed=5)
    for _ in range(230):
        x, y = R.uniform(-.3, 25.6), R.uniform(.3, 2.9)
        if abs(x - 16.5) < 3 and R.random() < .75:
            continue
        k.place_tree(R.choice([oak, oak, pop]), x, y, f(x, y) - .03, R.uniform(.5, 1.05))


# ---------------------------------------------------------------- 빛과 작업 목록
def light(kind):
    gold = (1, .84, .6)
    k.sun((-1, .16, -.46), 6.6, gold, .1)                                # 오른쪽 낮은 강 건너
    k.sun((-.3, 1, -.7), .9, (.82, .9, 1), 1.2)                             # 앞에서 받는 부드러운 하늘빛
    k.sky_up([(-1, (150, 172, 186)), (-.05, (214, 220, 216)), (.05, (255, 238, 208)), (.22, (246, 232, 212)), (.42, (196, 214, 224)), (1, (150, 184, 212))], 1.0)


JOBS = {
    'ground': dict(width=W, build=ground, parts=[('day', 0, 1950), ('day', 1950, W)], mask=('water',)),
    'near': dict(width=3472, build=near, parts=[('day', 0, 3472)], lines=.6, mask=('water',)),
    'mid': dict(width=3088, build=mid, parts=[('day', 0, 3088)], lines=.5),
    'hills': dict(width=2800, build=hills, parts=[('day', 0, 2800)], lines=.45),
    'far': dict(width=2512, build=far, parts=[('day', 0, 2512)], lines=.3),
}
LIGHT = (255, 246, 226)


def finish(layer, img, P, s, mask):
    import numpy as np
    x, y = P.grid(img, s)
    sun = {'ground': 3300, 'near': 2832, 'mid': 2364, 'hills': 2013, 'far': 1662}[layer]
    g = np.exp(-((x - sun) / (820 if layer != 'far' else 600)) ** 2)
    path = lambda y0, y1, w0, w1: (lambda x, y: np.exp(-((x - sun) / (w0 + (w1 - w0) * P.ramp(y, y0, y1))) ** 2) * P.ramp(y, y0 - 4, y0 + 8))
    if layer == 'ground':
        img = P.fade(img, 1 - mask * (1 - P.ramp(y, 838, 930)))
        img = P.tint(img, LIGHT, mask * (.10 + .34 * g * P.ramp(y, 1080, 850)))
        img = P.streaks(img, (255, 240, 206), lambda x, y: mask * .8 * path(860, 1080, 380, 620)(x, y), 21, (150, 7), s)
        img = P.tint(img, (224, 232, 236), (1 - mask) * .06)
        for cx in LAMPS:
            img = P.halo(img, cx * 100, 690, 90, (255, 214, 140), .42, s)
        return P.halo(img, 1776, 664, 120, (255, 214, 140), .4, s)
    if layer == 'near':
        img = P.fade(img, 1 - mask * (1 - P.ramp(y, 700, 830)))
        img = P.tint(img, (120, 150, 176), mask * P.ramp(y, 780, 1080) * .3)
        img = P.tint(img, LIGHT, mask * .5 * g * P.ramp(y, 1080, 700) + (1 - mask) * (.3 + .3 * g))
        img = P.streaks(img, (255, 244, 216), lambda x, y: mask * .85 * path(720, 1080, 230, 460)(x, y), 22, (130, 5), s)
        return P.mist(img, LIGHT, lambda x, y: np.exp(-((y - 712) / 22) ** 2) * (.3 + .3 * g), 5, (700, 50), .9, scale=s)
    if layer == 'mid':
        img = P.tint(img, (150, 178, 198), P.ramp(y, 680, 1000) * .45)
        img = P.tint(img, LIGHT, .14 + .4 * P.ramp(y, 740, 648) + .5 * g * P.ramp(y, 1080, 650))
        img = P.streaks(img, (255, 248, 226), lambda x, y: .9 * path(652, 900, 90, 300)(x, y), 23, (110, 4), s)
        return P.mist(img, LIGHT, lambda x, y: np.exp(-((y - 648) / 16) ** 2) * (.5 + .4 * g), 6, (900, 40), .7, scale=s)
    base = {'hills': 664, 'far': 652}[layer]
    img = P.tint(img, (206, 220, 222), np.full_like(x, .34 if layer == 'hills' else .58))
    img = P.tint(img, LIGHT, .1 + .5 * P.ramp(y, base - 130, base + 6) + .55 * g)
    if layer == 'hills':
        img = P.mist(img, LIGHT, lambda x, y: np.exp(-((y - base) / 14) ** 2) * .6, 7, (600, 30), .8, scale=s)
    return img
