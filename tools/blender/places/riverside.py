"""강가(5-1~5-4). 해가 막 진 푸른 황혼. 빛은 하늘이 아니라 물에서 올라온다 — 왼쪽 낮게 남은 노을과 오른쪽 위 초승달.

구조(#167): 버드나무 높은 둑 → 풀 비탈(미끄럼) → 얕은 물가 → 돌 부두와 큰 물레방아 → 승강대 → 방앗간 데크 → 물길 미끄럼틀 → 조약돌 물가 → 철교 쪽 둑.
자리(장소 씬과 같게): 길 높이 PATH = Place.terrain. 얕은 물가 (2450 ± 380, 물 위 선 816), 물레 축 (3360, 548), 밧줄 3655, 승강대 3945 ± 105,
하늘이 디딤 (3755, 690)·(3840, 575), 데크 4060~4930 (y 470), 물길 4950~5650, 물수제비 물 (6680~7300, 930)은 비워 둔다. 등불 장대 고리 (7012, 604).
"""
import math

from mathutils import Euler, Vector

import ferry
import kit as k
from kit import R, ball, beam, box, disc, leaf, prism, quad, ring, tube, tuft

W = 7696
WZ = -.07                   # 물 높이
AXLE = (33.6, 548)            # 물레 축: x, 화면 y
Z = lambda sy: (810 - sy) / 100 / k.CS
PATH = [(-1, Z(604)), (4.2, Z(590)), (8.6, Z(606)), (12.6, Z(592)), (17.8, Z(800)), (18.6, 0), (71.6, 0), (74.3, Z(700)), (76.8, Z(650)), (78, Z(650))]


def setup():
    m = k.mat
    m('sand', (92, 92, 116), (128, 124, 142), 2.2, bump=.5, line=.12, patch=((80, 86, 108), 1.3, .55))
    m('peb1', (104, 108, 134), (140, 142, 164), 3, rough=.4, line=.5, vary=.3)
    m('peb2', (146, 142, 158), (186, 178, 186), 3, rough=.4, line=.5, vary=.26)
    m('peb3', (120, 102, 112), (158, 134, 134), 3, rough=.4, line=.5, vary=.26)
    m('peb4', (76, 86, 114), (104, 114, 140), 3, rough=.35, line=.5, vary=.26)
    m('rock', (98, 102, 126), (150, 148, 166), 3, bump=.6, line=.6, patch=((86, 116, 84), 1.3, .5))
    m('step', (170, 164, 172), (214, 204, 204), 3, bump=.6, line=.8, patch=((112, 140, 98), 1.7, .6))
    m('stepd', (66, 70, 98), (96, 98, 122), 3, bump=.6, line=.5)
    m('moss', (78, 108, 74), (120, 146, 88), 4, bump=.6, line=.2)
    m('turf', (98, 128, 92), (146, 164, 108), 1.8, bump=.5, line=.15)
    m('grass', (116, 150, 98), (178, 188, 120), 1.2, line=.12)
    m('grass2', (84, 120, 96), (124, 152, 108), 1.5, line=.12)
    m('reed', (112, 122, 96), (172, 164, 122), 2, line=.2)
    m('reed2', (74, 98, 88), (112, 132, 104), 2, line=.2)
    m('head', (110, 72, 60), (150, 100, 76), 3, line=.4)
    m('stem', (70, 104, 82), (100, 134, 96), 2, line=.2)
    m('pad', (70, 114, 92), (112, 152, 108), 2, rough=.35, line=.4, vary=.2)
    m('petal', (238, 226, 236), (255, 246, 250), 2, rough=.6, line=.4, vary=.03, emit=((255, 236, 246), .10))
    m('heart', (240, 200, 110), (252, 224, 140), 4, line=.1)
    m('iris', (120, 104, 190), (160, 142, 220), 3, line=.35)
    m('bark', (82, 72, 82), (122, 106, 108), 4, (3, 3, .6), bump=.6, line=.5)
    m('leaf', (72, 102, 100), (108, 132, 116), 2, line=.12)
    m('leaf2', (96, 118, 112), (138, 148, 130), 2, line=.12)
    m('willow', (98, 138, 108), (150, 174, 122), 2, line=.1)
    m('willow2', (142, 168, 124), (196, 202, 146), 2, line=.1)
    m('wood', (104, 78, 72), (148, 112, 94), 3, (4, .6, 4), bump=.4, line=.6)
    m('woodv', (104, 78, 72), (148, 112, 94), 3, (4, 4, .6), bump=.4, line=.6)
    m('hull', (120, 78, 64), (166, 112, 86), 2.4, (.4, 5, 5), bump=.25, line=.7, vary=.14)
    m('hulld', (84, 58, 56), (122, 84, 72), 2.4, (.4, 5, 5), bump=.25, line=.6)
    m('rim', (166, 120, 92), (208, 160, 120), 3, (.4, 5, 5), bump=.2, line=.7)
    m('rope', (176, 152, 126), (214, 190, 158), 14, bump=.6, line=.5)
    m('iron', (52, 50, 66), (84, 80, 96), 6, rough=.5, metal=.3)
    m('tin', (98, 116, 144), (140, 156, 180), 4, rough=.4, metal=.2, line=.6)
    m('cork', (206, 134, 88), (232, 168, 114), 4, line=.5)
    m('net', (150, 146, 168), (184, 178, 194), 2, line=.1)
    m('red', (206, 80, 66), (232, 110, 86), 2, line=.4)
    m('frog', (80, 108, 90), (112, 138, 100), 5, line=.6)
    m('eye', (250, 230, 150), (255, 240, 180), 2, line=.3)
    m('wall', (150, 136, 148), (192, 172, 174), 4, bump=.5, line=.5, patch=((126, 118, 138), 2.4, .56))
    m('stone', (116, 110, 130), (158, 146, 156), 4, bump=.5, line=.5, vary=.2)
    m('roof', (94, 76, 100), (134, 104, 122), 5, (3, 1, 1), bump=.4, line=.5, vary=.16)
    m('dark', (54, 44, 62), (78, 62, 80), 3, line=.3)
    m('lit', (255, 200, 120), (255, 226, 160), 2, emit=((255, 196, 110), 2.4), line=.15)
    m('field', (104, 112, 128), (138, 142, 146), 1.4, line=.1, patch=((122, 116, 142), .6, .55))
    m('trail', (172, 146, 126), (214, 186, 152), 2.4, bump=.5, line=.12, patch=((92, 98, 92), 1.6, .56))
    m('flag', (124, 122, 140), (168, 160, 168), 3, bump=.5, line=.7, vary=.16, patch=((98, 122, 92), 1.6, .62))
    m('plank', (132, 100, 84), (180, 138, 108), 3, (4, .5, 4), bump=.4, line=.7, vary=.2)
    m('door', (52, 100, 104), (76, 128, 124), 3, (4, 4, .6), bump=.3, line=.6, vary=.12)
    m('sack', (176, 156, 134), (212, 192, 164), 9, bump=.5, line=.6)
    m('gold', (222, 170, 84), (246, 206, 118), 3, line=.3)
    m('fall', (150, 170, 220), (214, 226, 250), 5, (3, .5, .5), rough=.25, line=.1, vary=0, emit=((180, 200, 245), .12))
    m('chutew', (120, 146, 206), (196, 212, 246), 4, (.5, 6, .5), rough=.2, line=.1, vary=0, emit=((170, 192, 240), .10))
    m('race', (22, 30, 60), (32, 44, 82), 2, rough=.8, line=0, vary=0)
    k.water('water', (34, 50, 102), (52, 72, 126), bump=.2, rough=.09)


def reeds(x, y, z, s=1.0, n=26, sp=.4, top=9.0, heads=True):
    """갈대·부들 한 무리. top = 넘지 않을 높이(z)."""
    for _ in range(n):
        px, py = x + R.gauss(0, sp * s), y + R.gauss(0, sp * .4 * s)
        h = min(R.uniform(.85, 1.75) * s, top - z)
        if h < .15:
            continue
        ln = R.uniform(-.24, .07) * h
        m = R.choice(('reed', 'reed2', 'reed2'))
        tube(m, [(px, py, z - .05), (px + ln * .25, py, z + h * .5), (px + ln, py, z + h)], [.016 * s ** .5, .012 * s ** .5, .006], 4)
        if heads and R.random() < .4 and h > .5:
            tube('head', [(px + ln * .96, py, z + h * .95), (px + ln * 1.04, py, z + h * .95 + .24 * s)], .034 * s ** .5, 7)
            tube(m, [(px + ln * 1.04, py, z + h * .95 + .22 * s), (px + ln * 1.07, py, z + h * .95 + .36 * s)], .006, 4)
        for _ in range(3):
            q, a = R.choice((-1, 1, -1)), h * R.uniform(.55, 1.0)
            w, o = .02 * s ** .5, q * h * R.uniform(.12, .34)
            k.buf(m).add([(px - w, py, z), (px + w, py, z), (px + o * .45 + w * .8, py - .03, z + a * .7), (px + o * .45 - w * .8, py - .03, z + a * .7), (px + o, py - .06, z + a * R.uniform(.8, 1.05))], [(0, 1, 2, 3), (3, 2, 4)])


def pad(x, y, r):
    a0 = R.uniform(0, 6.3)
    vs = [(x, y, WZ + .012)] + [(x + r * math.cos(a0 + .25 + 5.78 * i / 15), y + r * math.sin(a0 + .25 + 5.78 * i / 15), WZ + .014 + .012 * (i % 2)) for i in range(16)]
    k.buf('pad').add(vs, [(0, i, i + 1) for i in range(1, 16)])


def nymph(x, y, s):
    c = Vector((x, y, WZ + .03))
    for n, ln, up in ((9, 1.0, .35), (8, .82, .8), (6, .6, 1.3)):
        for i in range(n):
            a = 6.283 * i / n + n
            ferry.petal('petal', c, Vector((math.cos(a), math.sin(a), 0)), Vector((0, 0, up)), s * ln, s * .2, .35)
    ball('heart', (x, y, WZ + .03 + s * .28), s * .16, 7)


def pads(x, y, n, sp=1.0, flowers=2):
    for i in range(n):
        q = (x + R.gauss(0, .5 * sp), y + R.gauss(0, .42 * sp))
        pad(q[0], q[1], R.uniform(.1, .2) * (1 + .3 * sp))
        if i < flowers:
            nymph(q[0] + .04, q[1] - .05, R.uniform(.12, .16))


def iris(x, y, z, h):
    for _ in range(6):
        a = R.uniform(-.35, .35)
        k.buf('stem').add([(x - .018, y, z), (x + .018, y, z), (x + a * h * .5 + .014, y - .02, z + h * .6), (x + a * h * .5 - .014, y - .02, z + h * .6), (x + a * h, y - .05, z + h * R.uniform(.75, 1.0))], [(0, 1, 2, 3), (3, 2, 4)])
    for _ in range(R.choice((1, 2, 2, 3))):
        c = Vector((x + R.uniform(-.1, .1), y - .03, z + h * R.uniform(.9, 1.15)))
        tube('stem', [(x, y, z), tuple(c)], .008, 4)
        for i in range(6):
            a = 1.047 * i
            ferry.petal('iris', c, Vector((math.cos(a), math.sin(a), 0)), Vector((0, -.2, 1.2 if i % 2 else .3)), .1, .035, .6)
        ball('heart', tuple(c + Vector((0, -.02, .03))), .016, 5)


def skiff(x, y, s):
    """나루터 배와 같은 모양의 작은 배(복선)."""
    n, rows = 30, 5

    def at(t, u):
        a, b, z = ferry.hull_at(t, u)
        return x - (a - 14.8) * s, b * s, z * s
    for side in (-1, 1):
        for j in range(rows):
            vs = []
            for i in range(n + 1):
                for u, o in ((j / rows, .03), ((j + 1.08) / rows, 0)):
                    a, b, z = at(i / n, min(u, 1))
                    vs.append((a, y + side * (b + o), z))
            f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]
            k.buf('hull' if side < 0 else 'hulld').add(vs, f)
            k.buf('hulld').add([(a, y + (b - y) * .93, c) for a, b, c in vs], f)
        tube('rim', [(lambda q: (q[0], y + side * (q[1] + .012), q[2] + .01))(at(i / n, 1)) for i in range(n + 1)], .034, 7)
        for i in range(3, n - 1, 4):
            tube('rim', [(lambda q: (q[0], y + side * q[1] * .88, q[2]))(at(i / n, u)) for u in (.2, .5, 1)], .018, 5)
    for t in (.27, .52, .76):
        a, b, z = at(t, .84)
        box('rim', a - .12, a + .12, y - b, y + b, z - .03, z + .005, .01)
    a, b, z = at(1, 1)
    tube('rim', [(a + .16, y, -.2), (a, y, z), (a - .02, y, z + .14)], [.036, .04, .03], 7)
    a, b, z = at(0, 1)
    tube('rim', [(a - .1, y, -.2), (a, y, z), (a + .01, y, z + .06)], .034, 7)
    return at(1, 1)


def frog(x, y, z):
    ball('frog', (x, y, z + .06), (.13, .1, .075), 12, Euler((0, -.3, 0))); ball('frog', (x + .1, y - .02, z + .13), (.075, .08, .055), 12)
    for s in (-1, 1):
        ball('frog', (x + .11, y + s * .045, z + .18), .026, 8); ball('eye', (x + .122, y + s * .045 - .012, z + .185), .018, 7)
        ball('frog', (x - .07, y + s * .09, z + .03), (.075, .035, .045), 9); tube('frog', [(x + .08, y + s * .07, z + .06), (x + .12, y + s * .09, z)], .018, 5)


# ---------------------------------------------------------------- 땅
def path_z(x):
    """길 높이(장소 씬 Place.terrain과 같은 선). 방앗간 데크 구간은 물가 높이로 둔다(데크는 따로 짓는다)."""
    for (a, p), (b, q) in zip(PATH, PATH[1:]):
        if a <= x <= b:
            return p + (q - p) * (x - a) / (b - a)
    return PATH[0][1] if x < PATH[0][0] else PATH[-1][1]


def dip(x):
    """1 = 길이 물 위, 0 = 얕은 물가(5-2)."""
    return k.smooth(3.6, 4.9, abs(x - 24.5))


def built(x):
    """1 = 돌 부두·방앗간·물길 아래(자연 땅은 물속)."""
    return k.smooth(31.0, 31.4, x) * k.smooth(56.6, 55.6, x)


def bump(x, y):
    return .02 * math.sin(x * 2.1 + y * 1.7) + .018 * math.sin(x * 4.7 - y * 3.1) + .014 * math.sin(x * 9.3 + y * 6.1)


def zf(x, y):
    h = path_z(x)
    e = .28 * math.sin(x * .9) + .16 * math.sin(x * 2.3 + 1)
    hi = k.smooth(.05, .5, h)
    low = -k.smooth(-1.35 + e, -3.0 + e, y) * .62 - k.smooth(.62 + e * .3, 1.7 + e * .3, y) * .6 - (1 - dip(x)) * .12
    # 높은 둑: 앞은 턱 하나를 두고 물까지 흘러내리고, 뒤는 풀밭이 이어지다 떨어진다
    t = k.smooth(-.95 + e * .5, -4.3 + e * 1.2, y)
    ledge = .16 * math.sin(6.283 * min(1, t * 1.5)) * (1 if t < .67 else 0)
    front = (h + .62) * t - ledge
    back = (h + .6) * k.smooth(1.0 + 2.6 * k.smooth(0, .9, h) + e, 1.6 + 4 * k.smooth(0, .9, h) + e, y) - .1 * k.smooth(.8, 2.6, y) + .12 * math.sin(x * 1.1 + y) * k.smooth(1, 2.4, y)
    return h + bump(x, y) + (low * (1 - hi) + (-front - back) * hi) - built(x) * 1.2


def pebble(x, y, s, m=None):
    z = zf(x, y)
    if z + s * .5 > WZ:
        ball(m or R.choice(('peb1', 'peb1', 'peb2', 'peb3', 'peb4')), (x, y, z + s * .12), (s * R.uniform(1.1, 1.5), s * R.uniform(.8, 1.05), s * R.uniform(.42, .62)), 8 if s > .07 else 6, Euler((0, 0, R.uniform(0, 3))))


def grassy(x):
    """1 = 풀 둑, 0 = 조약돌 물가."""
    return max(k.smooth(18.6, 17.4, x), k.smooth(71.4, 72.4, x))


def land():
    xs = [-1 + .13 * i for i in range(610)]
    ys = [-5.0 + .13 * i for i in range(84)]
    n = len(xs)
    vs = [(x, y, zf(x, y)) for y in ys for x in xs]
    trail, turf, sand = [], [], []
    for j in range(len(ys) - 1):
        for i in range(n - 1):
            x, y = xs[i] + .065, ys[j] + .065
            if y > 1.8 and (path_z(x) < .05 or zf(x, y) < WZ - .2):
                continue
            f = (j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i)
            if R.random() < grassy(x):
                w = .4 + .1 * math.sin(x * 1.7) + R.uniform(-.09, .09)
                (trail if abs(y + .08) < w else turf).append(f)
            else:
                sand.append(f)
    for m, fs in (('trail', trail), ('turf', turf), ('sand', sand)):
        k.buf(m).add(vs, fs)
    for _ in range(6200):
        x, y = R.uniform(17.4, 72.4), R.uniform(-2.5, 1.1)
        if built(x) > .2 or R.random() < grassy(x) or (math.sin(x * 1.3 + y * 2) + .7 * math.sin(x * .7 - y) < -.75 and R.random() < .8):
            continue
        q = R.random()
        pebble(x, y, R.uniform(.028, .065) if q < .66 else R.uniform(.065, .12) if q < .93 else R.uniform(.12, .19))
    for _ in range(300):                                     # 물가에 반쯤 잠긴 돌
        x = R.uniform(17.6, 72)
        if built(x) > .1:
            continue
        y = R.choice((R.uniform(-2.7, -1.5), R.uniform(-2.7, -1.5), R.uniform(.8, 1.4)))
        k.rock(R.choice(('peb1', 'peb2', 'peb4')), (x, y, max(zf(x, y), WZ - .05)), R.uniform(.06, .19), .55, 9)
    for _ in range(190):                                    # 5-2 얕은 물에 잠긴 돌
        x, y, s = R.gauss(24.5, 2.8), R.uniform(-1.9, .9), R.uniform(.04, .13)
        k.rock(R.choice(('peb1', 'peb2', 'peb3')), (x, y, WZ - s * .1), s, .4, 9)
    for _ in range(700):                                     # 조약돌 길 가장자리 풀
        x, y = R.uniform(18, 72), R.choice((R.uniform(.62, 1.15), R.uniform(.62, 1.15), R.uniform(-2.3, -1.5)))
        if built(x) < .1 and WZ - .04 < zf(x, y) and math.sin(x * .8) + .6 * math.sin(x * 2.1) > -.35:
            tuft(x, y, zf(x, y) - .02, R.randint(4, 8), R.uniform(.12, .32), .1, ('grass', 'grass2', 'grass2'), .014)
    meadow(-.6, 19.0, 6200)
    meadow(70.6, 77.4, 2200)


def meadow(x0, x1, n):
    """둑의 풀과 들꽃. 길 위에는 짧은 풀만."""
    for _ in range(n):
        x, y = R.uniform(x0, x1), R.uniform(-4.4, 3.4)
        if R.random() > grassy(x) or path_z(x) < .06:
            continue
        z = zf(x, y)
        if z < WZ:
            continue
        on = abs(y + .08) < .46
        if on and R.random() < .8:
            continue
        tuft(x, y, z - .02, R.randint(4, 8), R.uniform(.05, .1) if on else R.uniform(.13, .34), .1, ('grass', 'grass', 'grass2'), .015)
        if not on and R.random() < .13 and math.sin(x * 1.3 + y * 1.1) > -.1:
            flower(x, y, z, R.uniform(.16, .34))
    for _ in range(int(n / 150)):                            # 비탈에 박힌 바위
        x, y = R.uniform(x0, x1), R.uniform(-4.0, -1.3)
        if grassy(x) > .8 and zf(x, y) > WZ:
            k.rock('rock', (x, y, zf(x, y)), R.uniform(.1, .34), .7, 14)


def flower(x, y, z, h):
    m = R.choice(('petal', 'petal', 'iris', 'gold'))
    for _ in range(R.randint(1, 3)):
        px = x + R.gauss(0, .07)
        q = h * R.uniform(.7, 1.1)
        tube('stem', [(px, y, z), (px + R.uniform(-.03, .03), y, z + q)], .007, 4)
        for i in range(5):
            a = 1.257 * i
            leaf(m, (px + math.cos(a) * .028, y + math.sin(a) * .02 - .01, z + q), .026, (math.cos(a) * .4, -.9, .7))


def lantern(x, y, z, e=12):
    box('lit', x - .06, x + .06, y - .06, y + .06, z - .1, z + .1, .01)
    for a in (-.075, .06):
        for b in (-.075, .06):
            box('iron', x + a, x + a + .015, y + b, y + b + .015, z - .12, z + .12, 0)
    box('iron', x - .09, x + .09, y - .09, y + .09, z + .11, z + .15, .008); box('iron', x - .085, x + .085, y - .085, y + .085, z - .15, z - .11, .008)
    ring('iron', (x, y, z + .2), .05, .01, 'y', 14, 4)
    k.lamp((x, y - .3, z), e, (1, .7, .38), .1)


def ground():
    land()
    quad('water', [(-1, -12, WZ), (78, -12, WZ), (78, 2.3, WZ), (-1, 2.3, WZ)])
    left_bank()
    quay()
    mill()
    deck()
    chute()
    # 갈대 무리(하윤 뒤)
    for x, s, n in ((19.6, .6, 18), (29.6, .85, 30), (57.4, .7, 24), (60.0, .5, 12), (64.8, .8, 26), (71.2, .9, 32)):
        reeds(x, 1.45, WZ - .05, s, n, .42)
    for x in (18.9, 28.9, 30.2, 58.0, 59.4, 65.6, 70.6):
        iris(x + R.uniform(-.1, .1), R.uniform(.72, .95), max(zf(x, .8), WZ) - .02, R.uniform(.38, .62))
    # 물 위: 수련 잎과 앞 갈대(하윤을 가리지 않게 낮게). 5-2 거울 물과 5-4 물수제비 물은 비운다.
    for x, y, n, f in ((2.4, -8.4, 13, 3), (7.4, -9.4, 12, 2), (13.0, -8.2, 13, 2), (18.4, -6.4, 11, 2), (31.0, -7.0, 14, 3), (37.8, -8.4, 10, 2), (44.0, -8.8, 14, 3), (52.4, -7.6, 13, 2), (58.4, -4.8, 12, 3), (74.6, -8.0, 12, 3)):
        pads(x, y, n, 1.25, f)
    for x, y, n in ((-.2, -6.4, 26), (5.0, -6.0, 22), (10.4, -6.6, 26), (16.2, -6.0, 24), (20.0, -8.6, 14), (30.4, -8.8, 24), (41.2, -9.0, 14), (49.6, -8.6, 24), (56.4, -8.8, 24), (61.6, -8.4, 16), (76.4, -6.6, 28)):
        reeds(x, y, WZ - .05, R.uniform(.6, 1.15), n, R.uniform(.35, .7), k.z_at(860, y))
        for _ in range(4):
            k.rock('rock', (x + R.gauss(0, .5), y + R.gauss(0, .2), WZ - .05), R.uniform(.08, .26), .6)
    beach()
    right_bank()


# ---------------------------------------------------------------- 5-1 버드나무 둑
def willow_big(x, y, h, seed, lean):
    t = k.willow_mesh(f'wb{seed}', h, seed=seed, strands=int(74 * h), lean=lean, width=.42)
    k.place_tree(t, x, y, zf(x, y) - .1, 1.0, 0)
    for _ in range(9):                                       # 땅 위로 드러난 뿌리
        a, r = R.uniform(0, 6.3), h * R.uniform(.1, .2)
        q = (x + math.cos(a) * r, y + math.sin(a) * r * .5)
        tube('bark', [(x, y, zf(x, y) + .32), (x + math.cos(a) * r * .4, y + math.sin(a) * r * .2, zf(x, y) + .1), (q[0], q[1], zf(*q) - .05)], [h * .024, h * .017, .02], 7)


def left_bank():
    willow_big(2.0, 1.7, 7.2, 21, .08)
    willow_big(9.4, 1.9, 6.6, 22, -.1)
    willow_big(16.6, 2.6, 5.4, 23, .16)
    oak = k.tree_mesh('lo', 3.6, k.OAK, 900, .1, seed=31)
    k.place_tree(oak, 5.9, 3.1, zf(5.9, 3.1) - .1, 1.0, 0)
    k.place_tree(oak, 12.9, 3.2, zf(12.9, 3.2) - .1, .86, 2.0)
    bush = k.tree_mesh('lb', 1.0, k.BUSH, 260, .07, trunk=.03, seed=32)
    for x, y, s in ((.2, 2.4, 1.1), (4.0, 2.7, .9), (7.4, 2.8, 1.2), (11.4, 2.6, .9), (14.7, 2.4, .8)):
        k.place_tree(bush, x, y, zf(x, y) - .12, s)
    # 비탈의 돌 틈에서 흘러내리는 가는 물줄기(반짝임은 씬의 Fx_Trickle)
    for i in range(26):
        t = i / 25
        y = -1.0 - 3.3 * t
        x = 6.6 + .24 * math.sin(t * 5) + .3 * t
        for s in (-1, 1):
            if R.random() < .75:
                q = x + s * R.uniform(.16, .28)
                k.rock(R.choice(('rock', 'peb4', 'rock')), (q, y, zf(q, y)), R.uniform(.07, .17), .6, 9)
    for i in range(90):
        t = i / 90
        y = -1.0 - 3.3 * t
        x = 6.6 + .24 * math.sin(t * 5) + .3 * t + .03 * math.sin(t * 40)
        w = .055 + .05 * t
        y2 = y - .045
        quad('fall', [(x - w, y, zf(x, y) + .035), (x + w, y, zf(x, y) + .035), (x + w + .01, y2, zf(x, y2) + .035), (x - w + .01, y2, zf(x, y2) + .035)])
    # 이끼 낀 이정표와 낮은 울타리
    y = .82
    x = 3.95
    z = zf(x, y)
    tube('woodv', [(x, y, z - .1), (x + .03, y, z + 1.45)], [.07, .055], 9)
    for q, s, d in ((z + 1.22, 1, .8), (z + .95, 1, .62)):
        prism('wood', [(x - .16, q - .1), (x + d, q - .1), (x + d + .16, q), (x + d, q + .1), (x - .16, q + .1)], y - .1, y - .05, .008)
    beam('woodv', (x - .02, y - .02, z + 1.42), (x + .5, y - .02, z + 1.42), .05, .05)
    lantern(x + .42, y - .02, z + 1.18, 22)
    for a, b in ((10.6, 14.2),):
        y = 1.0
        px = a
        while px < b:
            z = zf(px, y)
            tube('woodv', [(px, y, z - .1), (px + R.uniform(-.03, .03), y, z + R.uniform(.62, .72))], [.055, .045], 8)
            if px + .9 < b + .1:
                for h in (.28, .55):
                    tube('wood', [(px, y - .03, z + h + R.uniform(-.02, .02)), (px + .9, y - .03, zf(px + .9, y) + h + R.uniform(-.02, .02))], .032, 6)
            px += .9
    # 낚싯대를 걸쳐 둔 자리(강을 내려다본다)
    x, y = 14.9, .8
    z = zf(x, y)
    box('wood', x - .5, x + .5, y, y + .3, z + .34, z + .41, .015)
    for q in (-.4, .4):
        box('woodv', x + q - .05, x + q + .05, y + .04, y + .26, z - .05, z + .34, .01)
    tube('tin', [(x + .78, y + .1, z), (x + .78, y + .1, z + .3)], [.12, .16], 18); ring('tin', (x + .78, y + .1, z + .3), .16, .013, 'z', 18, 5)


# ---------------------------------------------------------------- 5-3 부두와 물레방앗간
def wall_face(x0, x1, z0, z1, y, out=.07, wr=(.34, .66), hr=.24, m='stone'):
    box(m, x0, x1, y, y + .5, z0, z1, 0)
    k.stones(x0, x1, z0, z1, y, out, m, wr, hr)


def quay():
    """물가 돌 부두(x 31~40.8). 윗면이 길(z 0). 앞은 돌벽이 물로 떨어진다."""
    x0, x1 = 31.0, 40.75
    y0, y1 = -.95, 1.0
    box('stone', x0, x1, y0 + .06, y1, -1.6, -.06, 0)
    y = y0
    while y < y1 - .05:                                      # 바닥 판석
        d = R.uniform(.3, .42)
        x = x0 - R.random() * .4
        while x < x1:
            w = R.uniform(.42, .85)
            a, b = max(x, x0), min(x + w, x1)
            if b - a > .1:
                box('flag', a + .014, b - .014, y + .012, min(y + d, y1) - .012, -.12, R.uniform(-.018, .004), .022, .01)
            x += w
        y += d
    k.stones(x0, x1, -1.5, -.14, y0 + .02, .08, 'stone', (.36, .72), .26)
    x = x0
    while x < x1 - .05:                                      # 가장자리 갓돌
        w = min(R.uniform(.7, 1.05), x1 - x)
        box('step', x + .012, x + w - .012, y0 - .12, y0 + .2, -.14, .022, .03, .008)
        x += w
    for i in range(4):                                       # 물가에서 부두로 오르는 납작한 돌
        box('step', 30.1 + .27 * i, 30.44 + .27 * i, -.72, .74, -.4, -.05 + .012 * i, .03, .015)
    for x in (32.2, 39.3):                                   # 배 매는 쇠고리와 이끼
        ring('iron', (x, y0 - .16, -.42), .1, .018, 'y', 18, 5)
    for _ in range(150):
        x = R.uniform(x0, x1)
        ball('moss', (x, y0 - .1, R.choice((-.15, R.uniform(-.9, -.2)))), (R.uniform(.04, .13), .04, R.uniform(.02, .05)), 6)
    for _ in range(36):
        x = R.uniform(x0, x1)
        for _ in range(3):
            tuft(x + R.gauss(0, .08), R.choice((y0 - .1, .86)), -.03, 4, R.uniform(.08, .2), .05, ('grass', 'grass2'), .012)
    # 물레방아 물길: 부두 뒤 어두운 물
    quad('race', [(x0, 1.0, -.04), (40.7, 1.0, -.04), (40.7, 3.1, -.04), (x0, 3.1, -.04)])
    box('step', x0, 38.4, .92, 1.08, -.4, .05, .03, .01)
    # 배 매는 말뚝, 감긴 밧줄, 밀가루 자루, 통
    for x in (31.5,):
        tube('woodv', [(x, .3, -.1), (x, .3, .62)], [.1, .085], 12); tube('iron', [(x, .3, .6), (x, .3, .65)], .095, 12)
        for i in range(4):
            ring('rope', (x, .3, .28 + .05 * i), .115, .024, 'z', 16, 5)
    ferry.coil(32.1, .55, .62)
    barrel(35.35, .72, 0, .3); barrel(35.95, .8, 0, .26)
    # 하늘이가 뛰어오르는 궤짝 더미(위 z 1.2)와 승강대 기둥의 디딤판(z 2.4)
    y = .62
    crate(37.05, 38.15, y - .42, y + .46, 0, .74); crate(37.22, 38.04, y - .32, y + .36, .74, 1.235)
    sack(36.7, .62, 0, .9); sack(36.86, .5, .02, .7)
    lantern(35.72, 1.35, 2.35, 26); beam('hull', (35.6, 1.35, 2.62), (36.05, 1.35, 2.62), .06, .06)
    # 하늘이가 무는 밧줄: 물길 문에서 내려온다
    x, y = 36.55, .55
    tube('rope', [(x + .16, 1.6, 5.35), (x + .05, .9, 4.0), (x, y, 2.4), (x + .03, y, .62)], .024, 6)
    ring('rope', (x + .03, y, .5), .11, .026, 'y', 18, 6); ball('rope', (x + .03, y, .64), .05, 8)


def crate(x0, x1, y0, y1, z0, z1):
    box('hulld', x0 + .03, x1 - .03, y0 + .03, y1 - .03, z0, z1 - .02, 0)
    n = max(2, round((z1 - z0) / .19))
    for i in range(n):
        a = z0 + (z1 - z0) * i / n
        box('wood', x0, x1, y0 - .01, y0 + .03, a + .006, a + (z1 - z0) / n - .006, .008, .004)
    m = max(2, round((y1 - y0) / .2))
    for i in range(m):
        a = y0 + (y1 - y0) * i / m
        box('wood', x0 - .01, x1 + .01, a + .006, a + (y1 - y0) / m - .006, z1 - .035, z1, .008, .004)
    for x in (x0, x1 - .09):
        box('hull', x, x + .09, y0 - .045, y0, z0, z1 - .02, .008)


def barrel(x, y, z, r):
    h = r * 2.5
    q = lambda t: r * (.84 + .2 * math.sin(math.pi * t))
    for i in range(14):
        a = 6.283 * i / 14
        for j in range(8):
            t0, t1 = j / 8, (j + 1) / 8
            vs = [(x + q(t) * math.cos(b), y + q(t) * math.sin(b), z + h * t) for t, b in ((t0, a + .02), (t0, a + .43), (t1, a + .43), (t1, a + .02))]
            k.buf('hull').add(vs, [(0, 1, 2, 3)])
    disc('wood', (x, y, z + h * .97), q(1) * .97, .02)
    for t in (.12, .34, .66, .88):
        ring('iron', (x, y, z + h * t), q(t) + .008, .016, 'z', 26, 5)


def sack(x, y, z, s):
    ball('sack', (x, y, z + .24 * s), (.24 * s, .18 * s, .27 * s), 14); ball('sack', (x + .01, y, z + .5 * s), (.09 * s, .08 * s, .09 * s), 10)
    tube('rope', [(x - .06 * s, y - .06 * s, z + .455 * s), (x + .06 * s, y - .06 * s, z + .455 * s)], .014, 5)


BY = 3.05                                                    # 물레 뒤 돌집 앞면
MY = 1.55                                                    # 방앗간 본채 앞면(데크 뒤)
DZ = 3.504                                                   # 데크 높이(화면 470)


def lit_window(x, z, y, w, h, glow=1.0):
    """불 켜진 창: 깊은 창틀, 네 칸, 아치 돌, 꽃 상자."""
    box('lit', x - w / 2, x + w / 2, y + .02, y + .05, z - h / 2, z + h / 2, 0)
    for a, b, c, d in ((x - .015, x + .015, z - h / 2, z + h / 2), (x - w / 2, x + w / 2, z - .015, z + .015), (x - w / 2 - .06, x - w / 2 + .01, z - h / 2 - .05, z + h / 2 + .05), (x + w / 2 - .01, x + w / 2 + .06, z - h / 2 - .05, z + h / 2 + .05), (x - w / 2 - .06, x + w / 2 + .06, z + h / 2, z + h / 2 + .07)):
        box('woodv', a, b, y - .05, y + .03, c, d, .008)
    box('step', x - w / 2 - .13, x + w / 2 + .13, y - .14, y + .02, z - h / 2 - .11, z - h / 2 - .03, .015)
    n = 5
    for i in range(n):
        a = math.pi * (i + .5) / n
        cx, cz = x + math.cos(a) * (w / 2 + .1), z + h / 2 + .07 + math.sin(a) * .16
        ball('stone', (cx, y - .02, cz), (.1, .06, .09), 7)
    k.lamp((x, y - .5, z), 9 * glow, (1, .7, .38), .1)


def flower_box(x, y, z, w):
    box('hull', x - w / 2, x + w / 2, y - .24, y - .04, z, z + .15, .01)
    for _ in range(int(w * 46)):
        p = (x + R.uniform(-w / 2, w / 2), y - .15 + R.uniform(-.1, .06), z + .15 + R.uniform(0, .17))
        leaf(R.choice(('leaf2', 'grass', 'red', 'red', 'petal')), p, R.uniform(.03, .055), (0, -1, .4))


def roof(x0, x1, y0, y1, z0, z1, m='roof', step=.2):
    """앞으로 내려온 널지붕 한 면(처마 z0·y0 → 용마루 z1·y1)."""
    n = int(math.hypot(y1 - y0, z1 - z0) / step)
    k.buf('dark').add([(x0 + .02, y0 + .03, z0 - .02), (x1 - .02, y0 + .03, z0 - .02), (x1 - .02, y1 + .03, z1 - .02), (x0 + .02, y1 + .03, z1 - .02)], [(0, 1, 2, 3)])
    for i in range(n):
        t0, t1 = i / n, min(1, (i + 1.3) / n)
        p = lambda t: (y0 + (y1 - y0) * t, z0 + (z1 - z0) * t)
        a, b = p(t0), p(t1)
        x = x0 - R.random() * .1
        while x < x1:
            w = R.uniform(.15, .26)
            u, v = max(x, x0) + .006, min(x + w, x1) - .006
            if v > u:
                o = R.uniform(.03, .06)
                k.buf(m).add([(u, a[0] - o, a[1] + o * .3), (v, a[0] - o, a[1] + o * .3), (v, b[0], b[1] + .012), (u, b[0], b[1] + .012), (u, a[0], a[1] - .03), (v, a[0], a[1] - .03)], [(0, 1, 2, 3), (4, 5, 1, 0)])
            x += w
    for _ in range(int((x1 - x0) * 14)):
        t = R.random() ** 2
        ball('moss', (R.uniform(x0, x1), y0 + (y1 - y0) * t - .03, z0 + (z1 - z0) * t + .03), (R.uniform(.04, .1), .05, .025), 6)


def mill():
    # 물레 뒤의 낮은 돌집
    x0, x1 = 31.7, 38.5
    wall_face(x0, x1, -1.2, 4.35, BY)
    roof(x0 - .35, x1 + .2, BY - .55, BY + 1.7, 4.2, 6.3)
    beam('hull', (x0 - .3, BY - .5, 4.17), (x1 + .2, BY - .5, 4.17), .14, .1)
    for i in range(15):
        box('hulld', x0 - .2 + .47 * i, x0 - .1 + .47 * i, BY - .52, BY + .1, 4.08, 4.18, .01)
    lit_window(32.5, 1.5, BY - .13, .5, .72, .8); lit_window(37.4, 2.9, BY - .13, .5, .72, .8)
    k.ivy(31.8, BY - .1, 3.4, 260, .14)
    # 물레 축이 들어가는 벽 구멍과 받침(바퀴 그림은 씬의 Wheel_5-3이 돌린다)
    cx, cz = AXLE[0], k.z_at(AXLE[1], 1.9)
    disc('dark', (cx, BY - .07, cz), .42, .05)
    tube('iron', [(cx, 2.4, cz), (cx, BY, cz)], .13, 14)
    for s in (-1, 1):
        beam('hulld', (cx - s * 1.0 if s > 0 else cx, 2.55, -.6 if s > 0 else cz), (cx if s > 0 else cx + 1.0, 2.55, cz if s > 0 else -.6), .2, .2)
    # 물길 홈통: 방앗간에서 물레 위로
    z = 5.32
    for a, b in ((34.75, 41.0),):
        box('hulld', a, b, 1.45, 2.35, z - .06, z, .01)
        for y in (1.42, 2.33):
            box('wood', a - .1, b, y, y + .06, z - .1, z + .36, .012, .006)
        quad('fall', [(a, 1.48, z + .24), (b, 1.48, z + .24), (b, 2.33, z + .24), (a, 2.33, z + .24)])
        x = a + .4
        while x < b:
            box('hull', x, x + .1, 1.38, 2.42, z - .16, z + .4, .01)
            x += 1.3
    for x in (36.05, 38.35):                                 # 홈통 기둥
        tube('woodv', [(x, 1.9, -1), (x, 1.9, z - .1)], .1, 9)
        beam('hull', (x, 1.88, z - .75), (x + .6, 1.88, z - .12), .09, .09); beam('hull', (x - .6, 1.88, z - .12), (x, 1.88, z - .75), .09, .09)
    box('hull', 36.5, 36.62, 1.36, 2.44, z - .1, z + .85, .01); box('hulld', 36.52, 36.6, 1.45, 2.35, z + .1, z + .66, .01); beam('hull', (36.2, 1.4, z + .84), (36.95, 1.4, z + .84), .1, .12)
    # 승강대 골조: 두 기둥, 도르래 대, 하늘이 디딤판
    for x in (38.42, 40.62):
        for y in (.75, 1.35):
            box('hull', x - .085, x + .085, y - .085, y + .085, -.05, 6.9, .015, .006)
        for zz in (1.2, 3.4, 5.6):
            beam('hulld', (x, .75, zz), (x, .75, zz + .9), .06, .06)
    for zz in (2.32, 6.72):
        box('hull', 38.3, 40.75, .66, .84, zz - .09, zz + .09, .015)
    box('hull', 38.3, 40.75, 1.27, 1.43, 6.63, 6.81, .015)
    for a, b in ((38.45, 39.1), (40.6, 39.95)):
        beam('hull', (min(a, b), .75, 6.0 if a < b else 6.65), (max(a, b), .75, 6.65 if a < b else 6.0), .09, .08)
    for x in (38.55, 40.45):
        ring('hulld', (x, .95, 6.5), .17, .045, 'y', 22, 6); disc('iron', (x, .95, 6.5), .06, .12)
    box('hulld', 38.55, 40.5, 1.4, 1.5, -.05, 3.45, .01)
    for i in range(10):
        box('wood', 38.55 + .195 * i, 38.735 + .195 * i, 1.33, 1.4, -.04, 3.45, .008, .004)
    for i in range(6):                                       # 디딤판(z 2.4)
        box('wood', 37.82 + .17 * i, 37.98 + .17 * i, -.1, .9, 2.33, 2.395, .01, .004)
    for y in (0, .8):
        beam('hull', (37.95, y, 1.95), (38.4, y, 2.3), .08, .08)
    roof(38.05, 41.0, .1, 1.7, 6.95, 7.75, 'roof', .2)
    # 본채: 아래는 돌, 위는 회벽과 나무 골조
    x0, x1 = 40.75, 48.7
    wall_face(x0, 42.84, DZ - .1, DZ + .62, MY, .06); wall_face(44.21, x1, DZ - .1, DZ + .62, MY, .06)
    box('wall', x0, x1, MY + .02, MY + 2.6, DZ + .5, DZ + 3.1, 0)
    for x in (x0 + .06, 42.6, 44.5, 46.6, x1 - .1):
        box('hull', x - .08, x + .08, MY - .05, MY + .1, DZ + .55, DZ + 3.05, .012, .006)
    for a, b, zz in ((x0, 42.84, DZ + .62), (44.21, x1, DZ + .62), (x0, x1, DZ + 2.0), (x0, x1, DZ + 3.0)):
        box('hull', a, b, MY - .06, MY + .1, zz - .08, zz + .08, .012, .006)
    for a, b in ((40.9, 42.5), (46.7, 48.5)):
        beam('hull', (a, MY - .02, DZ + 2.08), (b, MY - .02, DZ + 2.92), .11, .08)
    # 문
    a, b = 43.0, 44.05
    box('dark', a, b, MY - .02, MY + .05, DZ, DZ + 1.92, 0)
    for i in range(6):
        box('door', a + .175 * i + .004, a + .175 * i + .171, MY - .06, MY, DZ + .02, DZ + 1.86, .008, .003)
    for zz in (.4, 1.4):
        box('iron', a, b - .12, MY - .085, MY - .05, DZ + zz, DZ + zz + .07, .006)
    for q in ((a - .13, a, DZ, DZ + 2.02), (b, b + .13, DZ, DZ + 2.02), (a - .16, b + .16, DZ + 1.9, DZ + 2.06)):
        box('hull', q[0], q[1], MY - .1, MY + .04, q[2], q[3], .012)
    ball('gold', (b - .15, MY - .1, DZ + .95), .035, 8)
    lit_window(41.7, DZ + 1.32, MY, .74, .86); flower_box(41.7, MY, DZ + .72, .95)
    lit_window(45.55, DZ + 1.32, MY, .92, .86); flower_box(45.55, MY, DZ + .72, 1.1)
    lit_window(47.65, DZ + 1.3, MY, .62, .8)
    for x in (41.7, 45.55):
        for s in (-1, 1):
            w = .43 if x < 42 else .52
            box('door', x + s * (w + .2) - .13, x + s * (w + .2) + .13, MY - .07, MY - .02, DZ + .86, DZ + 1.8, .01)
    roof(x0 - .45, x1 + .4, MY - .75, MY + 1.7, DZ + 2.86, DZ + 5.1, 'roof', .22)
    beam('hull', (x0 - .4, MY - .68, DZ + 2.82), (x1 + .4, MY - .68, DZ + 2.82), .15, .1)
    for i in range(17):
        box('hulld', x0 - .3 + .5 * i, x0 - .2 + .5 * i, MY - .7, MY, DZ + 2.76, DZ + 2.86, .01)
    k.ivy(48.4, MY - .1, 0, 10, .2)
    for c in (43.1, 46.0):                                   # 지붕창
        yy = MY + .1
        zc = DZ + 3.75
        box('wall', c - .42, c + .42, yy, yy + 1.4, zc - .5, zc + .42, .01)
        lit_window(c, zc - .02, yy, .44, .5, .5)
        for sd in (-1, 1):
            for i in range(5):
                t0, t1 = i / 5, (i + 1.2) / 5
                p = lambda t: (c + sd * .6 * (1 - min(1, t)), zc + .34 + .62 * min(1, t))
                a_, b_ = p(t0), p(t1)
                k.buf('roof').add([(a_[0], yy - .16, a_[1] + .03), (a_[0], yy + 1.6, a_[1] + .03), (b_[0], yy + 1.6, b_[1]), (b_[0], yy - .16, b_[1])], [(0, 1, 2, 3)])
            beam('hull', (min(c, c + sd * .6), yy - .14, zc + (.32 if sd < 0 else .94)), (max(c, c + sd * .6), yy - .14, zc + (.94 if sd < 0 else .32)), .08, .05)
    box('stone', 47.3, 47.95, MY + 1.0, MY + 1.6, DZ + 3.8, DZ + 5.4, .02)
    # 데크 아래 돌벽: 아치 둘에서 물이 흘러나온다
    y = -.42
    holes = [(42.0, 43.9, -.6, 1.55, .8), (46.0, 47.9, -.6, 1.55, .8)]
    k.wall_holes('stone', 40.75, 49.0, -1.4, 3.3, y, y + .6, holes)
    zz = -1.4
    while zz < 3.28:                                         # 벽 돌(구멍 자리는 비킨다)
        h = min(.27, 3.3 - zz)
        x = 40.75
        while x < 49.0:
            w = min(R.uniform(.34, .7), 49.0 - x)
            c = x + w / 2
            if not any(a - w / 2 - .05 < c < b + w / 2 + .05 and zz < top - max(0, r - math.sqrt(max(0, r * r - min(abs(c - (a + b) / 2), r) ** 2)) * 1.0) + .1 for a, b, _, top, r in holes):
                box('stone', x + .012, x + w - .012, y - .07 - R.uniform(0, .03), y + .05, zz + .012, zz + h - .012, .03, .012)
            x += w
        zz += h
    for a, b, _, top, r in holes:
        c, hw = (a + b) / 2, (b - a) / 2
        n = 11
        for i in range(n):
            t = math.pi * (i + .5) / n
            p = (c + math.cos(t) * (hw + .13), top - r + math.sin(t) * (r + .13))
            box('step', p[0] - .13, p[0] + .13, y - .14, y + .1, p[1] - .15, p[1] + .15, .03, .01, ((p[0], y, p[1]), Euler((0, math.pi / 2 - t, 0))))
        box('dark', a - .1, b + .1, y + 1.6, y + 1.7, -1, 1.7, 0)
        quad('fall', [(a + .12, y - .1, .3), (b - .12, y - .1, .3), (b - .12, y + 1.6, .34), (a + .12, y + 1.6, .34)])
        quad('fall', [(a + .12, y - .1, .3), (b - .12, y - .1, .3), (b - .02, y - .42, WZ), (a + .02, y - .42, WZ)])
        box('stone', a, b, y - .05, y + 1.6, -1, .24, .02)
        k.lamp((c, y + .9, .95), 6, (1, .66, .36), .1)
    for _ in range(300):
        x, zz = R.uniform(40.8, 49), R.choice((R.uniform(-.1, .5), R.uniform(0, 3.2)))
        if not any(a - .1 < x < b + .1 and zz < 1.7 for a, b, *_ in holes):
            ball('moss', (x, y - .1, zz), (R.uniform(.04, .15), .04, R.uniform(.03, .07)), 6)
    for x, h, n in ((41.1, 3.0, 300), (44.9, 3.2, 420), (48.6, 3.1, 380)):
        k.ivy(x, y - .06, h, n, .24)


def deck():
    """방앗간 앞 나무 데크(윗면 화면 470). x 40.6~49.3."""
    x0, x1 = 40.6, 49.35
    x = x0
    while x < x1 - .02:
        w = min(R.uniform(.17, .24), x1 - x)
        box('plank', x + .006, x + w - .006, -.62 - R.uniform(0, .05), MY, DZ - .09, DZ - R.uniform(0, .012), .012, .003)
        x += w
    box('hull', x0, x1, -.6, -.44, DZ - .3, DZ - .09, .015)
    x = x0 + .35
    while x < x1:
        beam('hull', (x, -.52, DZ - 1.0), (x + .5, -.52, DZ - .25), .11, .1); box('hulld', x + .4, x + .54, -.56, .2, DZ - .28, DZ - .1, .01)
        x += 1.72
    # 데크 위 살림: 자루, 통, 바구니, 등
    y = 1.12
    sack(42.62, y + .1, DZ, 1.05); sack(42.3, y - .02, DZ, .85)
    barrel(44.62, y + .1, DZ, .25)
    box('hull', 46.72, 47.0, y + .28, y + .36, DZ, DZ + 1.1, .01); tube('grass', [(46.98, y + .2, DZ + 1.5), (47.0, y + .16, DZ + .42)], .02, 6)
    for _ in range(40):                                      # 빗자루 술
        a = R.uniform(-.1, .1)
        tube('reed', [(47.0 + a * .3, y + .16, DZ + .46), (47.0 + a, y + .16 + R.uniform(-.05, .05), DZ + .02)], .008, 3)
    crate(47.9, 48.65, y - .2, y + .36, DZ, DZ + .5)
    for _ in range(26):
        ball(R.choice(('red', 'red', 'gold')), (R.uniform(47.98, 48.57), R.uniform(y - .12, y + .28), DZ + .5 + R.uniform(0, .05)), .06, 9)
    # 데크 처마 밑 등(그림은 씬의 Fx_DeckLantern이 흔든다)
    k.lamp((44.4, -.1, DZ + 2.2), 26, (1, .72, .4), .12)


def chute():
    """물길 미끄럼틀: 데크 끝(x 49.35)에서 조약돌 물가까지 흘러내리는 나무 홈통."""
    pts = [(49.3, DZ - .02), (49.55, DZ - .07), (55.9, .1), (56.7, -.04)]
    prof = lambda x: next(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for p, q in zip(pts, pts[1:]) if p[0] <= x <= q[0] + 1e-6)
    n = 34
    xs = [49.3 + 7.4 * i / n for i in range(n + 1)]
    for a, b in zip(xs, xs[1:]):
        za, zb = prof(a), prof(b)
        for y0, y1, h, m in ((-.62, .74, 0, 'hulld'),):
            k.buf(m).add([(a, y0, za - .06), (b, y0, zb - .06), (b, y1, zb - .06), (a, y1, za - .06), (a, y0, za - .16), (b, y0, zb - .16)], [(0, 1, 2, 3), (4, 5, 1, 0)])
        k.buf('chutew').add([(a, -.56, za + .015), (b, -.56, zb + .015), (b, .7, zb + .015), (a, .7, za + .015)], [(0, 1, 2, 3)])
    for y, h, top in ((.7, .34, 'wood'), (-.66, .1, 'wood')):   # 옆 널: 뒤는 높고 앞은 낮다(하윤이 가려지지 않게)
        for i in range(0, n, 4):
            a, b = xs[i], xs[min(n, i + 4)]
            za, zb = prof(a), prof(b)
            prism(top, [(a + .008, za - .2), (b - .008, zb - .2), (b - .008, zb + h), (a + .008, za + h)], y, y + .07, .01)
        tube('rim', [(x, y + .035, prof(x) + h + .012) for x in xs], .04, 7)
    x = 50.4
    while x < 55.4:                                          # 버팀 다리
        z = prof(x)
        for y in (-.5, .6):
            tube('woodv', [(x - .05, y, -1.0), (x, y, z - .15)], [.085, .075], 9)
        box('hull', x - .07, x + .07, -.62, .74, z - .3, z - .15, .012)
        if z > 1.1:
            beam('hull', (x, -.52, z * .28), (min(x + 1.15, 55.4), -.52, max(.1, prof(min(x + 1.15, 55.4)) - .3)), .08, .07)
        x += 1.2
    for _ in range(70):
        q = R.uniform(50, 56)
        ball('moss', (q, -.68, prof(q) - R.uniform(0, .18)), (R.uniform(.04, .12), .03, .03), 6)
    tube('woodv', [(49.55, .95, DZ - .3), (49.55, .95, DZ + 1.75)], .055, 8); beam('woodv', (49.55, .95, DZ + 1.7), (50.05, .95, DZ + 1.7), .05, .05); lantern(49.95, .95, DZ + 1.45, 20)
    # 물이 떨어져 고이는 자리의 큰 돌
    for q, y, s in ((56.3, .95, .3), (56.9, 1.1, .42), (55.7, 1.2, .34), (56.5, -1.1, .2), (57.3, -1.3, .24)):
        k.rock('rock', (q, y, WZ), s, .6, 14)


# ---------------------------------------------------------------- 5-4 조약돌 물가와 철교 쪽 둑
def beach():
    k.rock('rock', (61.8, 1.5, .08), .8, .62, 24); k.rock('rock', (62.6, 1.3, .0), .34, .7, 14)
    frog(61.95, 1.25, .5)
    a = skiff(58.4, 1.55, .47)
    x, y = 60.08, 1.1
    tube('woodv', [(x, y, -.4), (x, y, 1.05)], [.075, .06], 10); tube('moss', [(x, y, WZ - .05), (x, y, WZ + .1)], .09, 10)
    for i in range(3):
        ring('rope', (x, y, .62 + .04 * i), .072, .02, 'z', 14, 5)
    p, q = Vector((59.7, 1.55, .2)), Vector((x - .05, y, .64))
    tube('rope', [tuple(p.lerp(q, t) - Vector((0, 0, .16 * math.sin(math.pi * t)))) for t in [i / 9 for i in range(10)]], .014, 5)
    ferry.oar((57.6, 1.3, .16), (59.0, 1.2, .3))
    # 조약돌 탑
    z, y = 0, .6
    for i, (r, h) in enumerate(((.25, .13), (.2, .11), (.155, .1), (.105, .085), (.06, .06))):
        ball(('peb1', 'peb2', 'peb3', 'peb2', 'peb1')[i], (66.6 + .02 * (-1) ** i, y, z + h * .8), (r, r * .85, h * .86), 14)
        z += h * 1.5
    # 등불 장대(등은 씬의 Fx_Lantern이 매달아 흔든다)
    y = 1.0
    z = k.z_at(604, y)
    tube('woodv', [(69.6, y, -.2), (69.56, y, 1.2), (69.62, y, z - .08), (69.78, y, z + .06), (70.12, y, z + .02)], [.06, .05, .04, .032, .024], 8)
    for i in range(3):
        ring('rope', (69.57, y, 1.1 + .04 * i), .055, .014, 'z', 12, 4)
    k.lamp((70.12, y - .3, k.z_at(640, y - .3)), 14, (1, .72, .4), .1)


def right_bank():
    """철교로 오르는 둑: 풀 비탈에 박은 돌계단, 난간 밧줄, 키 큰 나무."""
    x = 71.75
    while x < 74.2:
        z = path_z(x + .12)
        box('step', x, x + .34, -.62, .62, z - .3, z + .012, .03, .012)
        x += .25
    for i in range(7):
        x = 71.8 + .86 * i
        y = .86
        z = zf(x, y)
        tube('woodv', [(x, y, z - .1), (x, y, z + .8)], [.05, .042], 8)
        if i:
            px = x - .86
            pz = zf(px, y)
            tube('rope', [(px + .86 * t, y, pz + .72 + (z - pz) * t - .13 * math.sin(math.pi * t)) for t in [j / 7 for j in range(8)]], .02, 5)
    pop = k.tree_mesh('rp', 5.4, TALL, 3600, .08, seed=41)
    k.place_tree(pop, 75.3, 2.9, zf(75.3, 2.9) - .1, 1.0, 0); k.place_tree(pop, 76.6, 3.3, zf(76.6, 3.3) - .1, .82, 1)
    k.place_tree(pop, 74.0, 3.4, zf(74, 3.4) - .1, .7, 2)
    bush = k.tree_mesh('rb', 1.0, k.BUSH, 260, .07, trunk=.03, seed=42)
    for x, y, s in ((73.4, 2.0, .9), (76.0, 2.0, 1.1)):
        k.place_tree(bush, x, y, zf(x, y) - .12, s)


# ---------------------------------------------------------------- 움직이는 그림(물레바퀴는 정면에서 고르게 비춘다 — 돌아도 빛이 어색하지 않게)

def wheel():
    r = 2.45
    c = (3.0, 0, 0)
    for q in (-.42, .42):
        ring('wood', (c[0], q, 0), r, .15, 'y', 64, 7); ring('wood', (c[0], q, 0), r * .82, .08, 'y', 56, 6); ring('hull', (c[0], q, 0), r * .5, .06, 'y', 44, 6)
        for i in range(8):
            a = math.pi / 4 * i + .2
            beam('wood', (c[0] + min(0, math.cos(a) * r), q, 0 if math.cos(a) >= 0 else math.sin(a) * r), (c[0] + max(0, math.cos(a) * r), q, math.sin(a) * r if math.cos(a) >= 0 else 0), .21, .1, .015, .006)
    n = 24
    for i in range(n):
        a = 6.283 * i / n
        u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        p = [(c[0] + u[0] * s + v[0] * o, u[1] * s + v[1] * o) for s, o in ((r * .8, -.05), (r * 1.13, .14), (r * 1.13, .25), (r * .8, .05))]
        prism('hull', p, -.46, .46, .01)
        for _ in range(3):
            d = R.uniform(-.13, .13)
            q = a + d
            ball('moss', (c[0] + math.cos(q) * r * 1.02, -.56, math.sin(q) * r * 1.02), (R.uniform(.05, .1), .04, R.uniform(.04, .08)), 7)
        if i % 3 == 0:
            ball('iron', (c[0] + u[0] * r, -.54, u[1] * r), .045, 8)
    disc('hull', (c[0], -.5, 0), .42, .2); ring('iron', (c[0], -.56, 0), .4, .05, 'y', 36, 6); disc('iron', (c[0], -.66, 0), .16, .16)
    for i in range(8):
        a = math.pi / 4 * i + .2
        ball('iron', (c[0] + math.cos(a) * .29, -.62, math.sin(a) * .29), .035, 7)


def wheel_cam(a, b):
    import bpy
    k.camera(0, 6.0)
    o = bpy.context.scene.camera
    o.rotation_euler = (math.pi / 2, 0, 0)
    o.location = (3.0, -60, 0)


def lift():
    """승강대(prop_mill_lift): 윗면 앞쪽 가운데가 (1.5, 0, 0)."""
    for i in range(12):
        box('plank', .45 + .175 * i, .45 + .175 * i + .165, -.62, .62, -.08, -R.uniform(0, .01), .01, .003)
    for y in (-.58, .5):
        box('hull', .4, 2.6, y, y + .1, -.22, -.07, .012)
    for x in (.42, 2.5):
        box('hull', x, x + .1, -.6, .6, -.2, -.08, .01)
        tube('woodv', [(x + .05, .54, -.05), (x + .05, .54, .92)], .045, 8)
        ring('iron', (x + .05, -.02, .02), .05, .014, 'y', 14, 5)
    for z in (.42, .84):
        tube('rope', [(.47 + 2.08 * t, .54, z - .07 * math.sin(math.pi * t)) for t in [i / 10 for i in range(11)]], .022, 6)


# ---------------------------------------------------------------- 강과 건너편
def near():
    quad('water', [(-1, -9, WZ), (67, -9, WZ), (67, 5.0, WZ), (-1, 5.0, WZ)])
    keep = (21.5, 53.0)
    x = 1.0
    while x < 65:
        if all(abs(x - c) > 3.4 for c in keep):
            y = R.uniform(2.0, 3.6)
            reeds(x, y, WZ - .05, R.uniform(.5, .78), R.randint(14, 26), .5)
            for _ in range(R.randint(2, 5)):
                k.rock('rock', (x + R.gauss(0, .8), y - R.uniform(.1, .6), WZ - .03), R.uniform(.08, .3), .6)
            pads(x + R.uniform(.8, 1.8), R.uniform(1.6, 3.2), R.randint(5, 9), 1.0, R.randint(0, 2))
        x += R.uniform(2.6, 5.2)
    for x in (21.5, 34.6, 52.0):
        pads(x + R.uniform(-1, 1), 3.4, 5, 1.0, 1)


BANK = 7.35
TALL = [(.012 * (-1) ** i, 0, .2 + .07 * i, r) for i, r in enumerate((.06, .078, .088, .092, .09, .084, .075, .064, .052, .04, .028))]


def bank_z(x, y):
    return WZ - .12 + .26 * k.smooth(BANK - .35, BANK + .35, y + .16 * math.sin(x * 1.1)) + (.02 + .1 * k.wave(x, (1, .55, 0), (.7, 1.3, 2), (.4, 3.1, 1))) * k.smooth(BANK, BANK + 1.2, y)


def mid():
    """건너편 둑: 버드나무와 물가 마을, 강어귀에 걸친 돌다리. 물에 그대로 비친다."""
    quad('water', [(-1, -11, WZ), (55, -11, WZ), (55, BANK + .4, WZ), (-1, BANK + .4, WZ)])
    k.land('turf', 54, BANK - .6, BANK + 1.25, lambda x, y: bank_z(x, y) - 1.2 * inlet(x), .16)
    flip = [(-x, y, z, r) for x, y, z, r in k.OAK]
    wil = [k.willow_mesh('w', 2.5, seed=6, strands=230, lean=.06, width=.36), k.willow_mesh('w2', 2.1, ('willow', 'leaf'), 9, 190, -.1, .5)]
    oak = [k.tree_mesh('o', 2.1, k.OAK, 620, .075, seed=3), k.tree_mesh('o2', 1.8, flip, 560, .07, ('leaf2', 'leaf'), seed=5)]
    pop = k.tree_mesh('p', 3.0, TALL, 3000, .06, seed=5)
    bush = k.tree_mesh('b', .5, k.BUSH, 170, .05, trunk=.03, seed=7)
    busy = lambda x: 13.2 < x < 25.6 or 41.4 < x < 47.6
    x = .8
    while x < 54:
        if not busy(x):
            lead = R.choice([wil[0], wil[1], oak[0], pop, wil[0]])
            k.place_tree(lead, x, BANK + R.uniform(.5, .9), .1, R.uniform(.72, 1.25), 0 if lead in wil else None)
            for _ in range(R.choice((0, 1, 2, 2))):
                q = x + R.choice((-1, 1)) * R.uniform(.7, 1.5)
                if not busy(q):
                    k.place_tree(R.choice(oak + [wil[1], bush]), q, BANK + R.uniform(.9, 1.7), .1, R.uniform(.45, .75), 0)
        x += R.choice((R.uniform(1.8, 3.0), R.uniform(3.4, 6.4)))
    for _ in range(170):
        x = R.uniform(0, 54)
        if inlet(x) < .1:
            y = BANK + R.choice((R.uniform(.2, 1.2), R.uniform(.8, 1.25)))
            k.place_tree(bush, x, y, bank_z(x, y) - .06, R.uniform(.35, 1.0 if busy(x) else 1.25))
    for _ in range(1500):
        x, y = R.uniform(0, 54), BANK + R.uniform(-.3, .5)
        if inlet(x) < .1:
            tuft(x, y, bank_z(x, y) - .03, 5, R.uniform(.08, .22), .07, ('grass', 'grass2', 'reed'), .011)
    for x in (3.4, 9.2, 13.0, 26.2, 31.0, 38.4, 41.0, 48.6, 51.6):
        reeds(x, BANK - .45, WZ - .05, .42, 22, .7)
    # 물가 마을: 둑을 따라 층층이 오르는 집들과 교회
    for f, x, y, s in ((gable, 13.6, .9, 1.35), (house, 14.6, .7, 1.4), (gable, 15.5, .75, 1.55), (gable, 16.45, .95, 1.3), (house, 17.15, .8, 1.05),
                       (gable, 21.95, .8, 1.35), (house, 22.85, .75, 1.4), (gable, 23.8, .7, 1.5), (house, 24.9, .95, 1.3), (gable, 14.2, 2.6, 1.3), (house, 15.9, 2.7, 1.35),
                       (gable, 17.0, 2.5, 1.2), (gable, 22.4, 2.6, 1.3), (house, 23.4, 2.9, 1.2), (gable, 42.1, .9, 1.35), (gable, 47.1, .85, 1.3), (house, 48.0, 1.1, 1.2)):
        f(x, BANK + y, bank_z(x, BANK + min(y, 1.2)) + max(0, y - 1.3) * .24, s, R.random() < .82)
    church(24.6, BANK + 2.8, .5)
    for x, s in ((12.9, .8), (17.8, .5), (21.2, .5), (25.7, .9)):
        k.place_tree(oak[0], x, BANK + 1.0, .1, s)
    for x in (15.9, 22.2):
        k.place_tree(pop, x, BANK + 2.2, .2, .8)
    bridge(17.6, 21.4, 4, 1.05); bridge(43.0, 46.4, 3, .92)


def inlet(x):
    """1 = 다리 밑 물길(둑이 끊긴다)."""
    return k.smooth(17.5, 17.9, x) * k.smooth(21.5, 21.1, x) + k.smooth(42.9, 43.3, x) * k.smooth(46.5, 46.1, x)


def bridge(x0, x1, n, h):
    """둥근 아치 돌다리. 가운데가 높고 난간 위에 등이 켜져 있다."""
    y0, y1 = BANK - .3, BANK + .35
    w = (x1 - x0) / n
    top = lambda x: h * (.72 + .28 * math.sin(math.pi * (x - x0) / (x1 - x0)))
    holes = [(x0 + w * i + .13, x0 + w * (i + 1) - .13) for i in range(n)]
    m = 90
    xs = [x0 + (x1 - x0) * i / m for i in range(m + 1)]

    def under(x):
        for a, b in holes:
            if a < x < b:
                c, r = (a + b) / 2, (b - a) / 2
                return WZ - .1 + (top(c) - .1) * math.sqrt(max(0, 1 - ((x - c) / r) ** 2))
        return WZ - .4
    for a, b in zip(xs, xs[1:]):
        prism('stone', [(a, under(a)), (b, under(b)), (b, top(b)), (a, top(a))], y0, y1)
        prism('step', [(a, top(a) + .1), (b, top(b) + .1), (b, top(b) + .16), (a, top(a) + .16)], y0 - .04, y0 + .06)
        prism('stone', [(a, top(a) - .02), (b, top(b) - .02), (b, top(b) + .12), (a, top(a) + .12)], y0 - .015, y0 + .04)
    for a, b in holes:                                       # 아치 돌
        c, r = (a + b) / 2, (b - a) / 2
        for i in range(13):
            t = math.pi * (i + .5) / 13
            p = (c + math.cos(t) * (r + .03), WZ - .1 + math.sin(t) * (top(c) - .07))
            ball('step', (p[0], y0 - .02, p[1]), (.055, .03, .05), 6)
    for i in range(n + 1):
        x = x0 + w * i
        prism('stone', [(x - .13, WZ - .4), (x + .13, WZ - .4), (x + .09, top(x) * .62), (x - .09, top(x) * .62)], y0 - .14, y0, .01)
    for t in (.1, .5, .9):
        x = x0 + (x1 - x0) * t
        tube('iron', [(x, y0, top(x) + .14), (x, y0, top(x) + .52)], .014, 5); box('lit', x - .035, x + .035, y0 - .035, y0 + .035, top(x) + .52, top(x) + .62, .004); box('iron', x - .05, x + .05, y0 - .05, y0 + .05, top(x) + .62, top(x) + .65, .004)
        k.lamp((x, y0 - .3, top(x) + .5), 2.0, (1, .7, .38), .05)


def gable(x, y, z, s, lit):
    """박공(세모 지붕)이 강을 보는 집."""
    w, d, h = .46 * s, .6 * s, .52 * s
    top = h + .46 * s
    prism('wall', [(x - w / 2, z - .3), (x + w / 2, z - .3), (x + w / 2, z + h), (x, z + top), (x - w / 2, z + h)], y, y + d, .004)
    for sd in (-1, 1):
        for i in range(6):
            t0, t1 = i / 6, (i + 1.2) / 6
            q = lambda t: (x + sd * (w * .62) * (1 - min(1, t)), z + h - .1 * s + (top - h + .13 * s) * min(1, t))
            a, b = q(t0), q(t1)
            k.buf('roof').add([(a[0], y - .08 * s, a[1] + .012), (a[0], y + d, a[1] + .012), (b[0], y + d, b[1]), (b[0], y - .08 * s, b[1]), (a[0], y - .08 * s, a[1] - .03 * s), (b[0], y - .08 * s, b[1] - .04 * s)], [(0, 1, 2, 3), (4, 0, 3, 5)])
    m = 'lit' if lit else 'dark'
    for q, zz in ((-.12, .16), (.12, .16), (0, .52)):
        box('woodv', x + q * s - .055 * s, x + q * s + .055 * s, y - .012, y, z + zz * s - .02 * s, z + zz * s + .17 * s, 0)
        box(m, x + q * s - .04 * s, x + q * s + .04 * s, y - .018, y, z + zz * s, z + zz * s + .14 * s, 0)
    box('woodv', x - w / 2, x + w / 2, y - .01, y, z + h - .06 * s, z + h - .035 * s, 0)
    box('stone', x + w * .2, x + w * .38, y + d * .5, y + d * .72, z + h, z + top + .12 * s, .004)


def house(x, y, z, s, lit):
    """강 건너 작은 집: 회벽, 가파른 지붕, 굴뚝, 불 켜진 창."""
    w, d, h = .62 * s, .42 * s, .4 * s
    box('wall', x - w / 2, x + w / 2, y, y + d, z - .3, z + h, .005)
    for q in (-.5, -.02, .46):
        box('woodv', x + w * q, x + w * q + .02 * s, y - .01, y, z - .1, z + h, 0)
    a, b = z + h - .03, z + h * 2.15
    n = 6
    for i in range(n):
        t0, t1 = i / n, (i + 1.2) / n
        p = lambda t: (y - .07 * s + (d / 2 + .07 * s) * min(1, t), a + (b - a) * min(1, t))
        u, v = p(t0), p(t1)
        k.buf('roof').add([(x - w * .58, u[0] - .012, u[1]), (x + w * .58, u[0] - .012, u[1]), (x + w * .56, v[0], v[1]), (x - w * .56, v[0], v[1])], [(0, 1, 2, 3)])
    k.buf('wall').add([(x + w / 2, y, a), (x + w / 2, y + d, a), (x + w / 2, y + d / 2, b - .02), (x - w / 2, y, a), (x - w / 2, y + d, a), (x - w / 2, y + d / 2, b - .02)], [(0, 1, 2), (3, 4, 5)])
    box('stone', x + w * .24, x + w * .36, y + d * .3, y + d * .5, b - .2 * s, b + .14 * s, .004)
    for q in (-.27, .22):
        box('lit' if lit else 'dark', x + w * q - .05 * s, x + w * q + .05 * s, y - .014, y, z + .14 * s, z + .28 * s, 0)
    box('door' if R.random() < .5 else 'hulld', x - .045 * s, x + .045 * s, y - .014, y, z - .1, z + .2 * s, 0)


def church(x, y, z):
    box('wall', x - .26, x + .26, y, y + .5, z - .5, z + 1.5, .008)
    box('stone', x - .3, x + .3, y - .03, y + .53, z + 1.44, z + 1.54, .008)
    k.buf('roof').add([(x - .32, y - .05, z + 1.54), (x + .32, y - .05, z + 1.54), (x + .32, y + .55, z + 1.54), (x - .32, y + .55, z + 1.54), (x, y + .25, z + 2.7)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
    box('lit', x - .06, x + .06, y - .02, y, z + 1.0, z + 1.24, 0); disc('lit', (x, y - .015, z + .66), .09, .02)
    box('wall', x + .2, x + 1.2, y + .05, y + .5, z - .5, z + .6, .008)
    k.buf('roof').add([(x + .2, y - .02, z + .56), (x + 1.28, y - .02, z + .56), (x + 1.28, y + .27, z + 1.05), (x + .2, y + .27, z + 1.05)], [(0, 1, 2, 3)])
    for i in range(3):
        box('lit', x + .42 + .26 * i, x + .5 + .26 * i, y + .03, y + .05, z + .06, z + .34, 0)


def hills():
    """둑 뒤 들과 숲."""
    b = k.z_at(640)
    f = lambda x, y: b + .1 * k.wave(x, (1, .5, 1), (.6, 1.1, 0)) + .08 * y
    k.land('field', 46, 0, 3.4, f, .3)
    oak = [k.tree_mesh('o', 1.1, k.OAK, 420, .055, seed=3), k.tree_mesh('o2', 1.0, [(-x, y, z, r) for x, y, z, r in k.OAK], 420, .055, ('leaf2', 'leaf'), seed=5)]
    pop = k.tree_mesh('p', 1.5, k.POPLAR, 1400, .05, seed=5)
    x = .2
    while x < 46:
        if math.sin(x * .55 + 1) > -.25:
            y = R.uniform(.7, 3.0)
            k.place_tree(R.choice(oak * 3 + [pop]), x, y, f(x, y) - .03, R.uniform(.5, 1.05))
        x += R.uniform(.25, 1.1)
    for _ in range(90):
        x, y = R.uniform(0, 46), R.uniform(.05, 2.0)
        k.place_tree(oak[0], x, y, f(x, y) - .1, R.uniform(.18, .34))


def far():
    """먼 언덕, 미루나무 줄, 불 켜진 마을과 돌다리."""
    b = k.z_at(622)
    f = lambda x, y: b + .2 * k.wave(x, (1, .3, 2), (.5, .7, 0)) + .1 * y
    k.land('field', 37, 0, 4.0, f)
    oak = k.tree_mesh('o', .55, k.OAK, 130, .045, seed=3)
    pop = k.tree_mesh('p', .95, k.POPLAR, 700, .035, seed=5)
    for _ in range(240):
        x, y = R.uniform(-.3, 37), R.uniform(.5, 3.9)
        if min(abs(x - 11.4), abs(x - 27.0)) < 1.6 and y < 3.2:
            continue
        k.place_tree(oak, x, y, f(x, y) - .03, R.uniform(.45, 1.0))
    for c in (5.6, 15.4, 21.0, 32.6):
        for i in range(6):
            x = c + .22 * i
            k.place_tree(pop, x, 1.2, f(x, 1.2) - .03, R.uniform(.7, 1.0))
    for cx in (11.4, 27.0):
        for _ in range(16):
            x, y = cx + R.gauss(0, .8), R.uniform(.6, 2.8)
            cottage(x, y, f(x, y), R.uniform(.45, .62), R.random() < .75)
        z = f(cx, 2.6)
        box('wall', cx - .09, cx + .09, 2.5, 2.7, z, z + .62, 0); box('lit', cx - .03, cx + .03, 2.48, 2.5, z + .44, z + .54, 0)
        k.buf('roof').add([(cx - .12, 2.47, z + .62), (cx + .12, 2.47, z + .62), (cx + .12, 2.73, z + .62), (cx - .12, 2.73, z + .62), (cx, 2.6, z + 1.12)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])


def cottage(x, y, z, s, lit):
    w, d, h = .56 * s, .42 * s, .32 * s
    box('wall', x - w / 2, x + w / 2, y, y + d, z - .15, z + h, .004)
    k.buf('roof').add([(x - w * .6, y - .05, z + h - .02), (x + w * .6, y - .05, z + h - .02), (x + w * .6, y + d, z + h), (x - w * .6, y + d, z + h), (x - w * .55, y + d / 2, z + h * 2), (x + w * .55, y + d / 2, z + h * 2)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])
    box('stone', x + w * .28, x + w * .4, y + d * .3, y + d * .5, z + h, z + h * 2.3, 0)
    for q in (-.26, .22):
        box('lit' if lit else 'dark', x + w * q - .045 * s, x + w * q + .045 * s, y - .012, y, z + .1 * s, z + .21 * s, 0)


# ---------------------------------------------------------------- 빛과 작업 목록
def light(kind):
    if kind == 'flat':
        k.sun((-.2, 1, -.3), 1.6, (.92, .86, 1), .5)
        k.sky((150, 140, 178), (136, 144, 196), .75)
        return
    k.sun((1, -.55, -.22), 3.2, (1, .56, .42), .25)                        # 왼쪽 낮게 남은 노을(뒤에서)
    k.sun((-.55, -.6, -.62), 2.5, (.66, .78, 1), .08)                       # 오른쪽 위 초승달
    k.sun((.2, 1, -.8), .5, (.66, .7, 1), 1.4)                             # 앞에서 도는 푸른 빛
    k.sky_up([(-1, (34, 44, 88)), (-.05, (84, 84, 138)), (.05, (206, 164, 180)), (.22, (170, 160, 204)), (.42, (92, 100, 164)), (1, (44, 56, 118))], 1.0)


JOBS = {
    'wheel': dict(width=600, build=wheel, parts=[('flat', 0, 600)], sprite=('prop_mill_wheel', 240, 840), camera=wheel_cam),
    'lift': dict(width=300, build=lift, parts=[('dusk', 0, 300)], sprite=('prop_mill_lift', 660, 860)),
    'ground': dict(width=W, build=ground, mask=('water',), parts=[('dusk', 0, 1924), ('dusk', 1924, 3848), ('dusk', 3848, 5772), ('dusk', 5772, W)]),
    'near': dict(width=6544, build=near, mask=('water',), parts=[('dusk', 0, 3272), ('dusk', 3272, 6544)], lines=.7),
    'mid': dict(width=5392, build=mid, mask=('water',), parts=[('dusk', 0, 2696), ('dusk', 2696, 5392)], lines=.65),
    'hills': dict(width=4528, build=hills, parts=[('dusk', 0, 4528)], lines=.45),
    'far': dict(width=3664, build=far, parts=[('dusk', 0, 3664)], lines=.35),
}
HAZE, WARM, GLOW, MOON, DEEP = (176, 176, 214), (232, 196, 206), (255, 206, 172), (232, 240, 255), (30, 40, 92)


def finish(layer, img, P, s, mask):
    import numpy as np
    if layer in ('wheel', 'lift'):
        return img
    x, y = P.grid(img, s)
    sc = {'ground': 1.0, 'near': .8, 'mid': .6, 'hills': .45, 'far': .3}[layer]
    at = lambda wx: (wx - 960) * sc + 960
    sun, moon = at(2450), at(6950)
    g = lambda c, w: np.exp(-((x - c) / w) ** 2)
    # 물에 놓인 빛 길: 아래로 갈수록 넓어진다
    lane = lambda c, y0, w0, w1: np.exp(-((x - c) / (w0 + (w1 - w0) * P.ramp(y, y0, 1080))) ** 2) * P.ramp(y, y0 - 6, y0 + 10)
    if layer == 'ground':
        img = P.fade(img, 1 - mask * (1 - P.ramp(y, 758, 798)))
        img = P.tint(img, DEEP, mask * P.ramp(y, 850, 1080) * .5)
        a, b = lane(sun, 800, 430, 620), lane(moon, 850, 250, 420)
        img = P.tint(img, GLOW, mask * a * (.5 - .26 * P.ramp(y, 850, 1080)))
        img = P.tint(img, MOON, mask * b * .16)
        calm = np.clip(P._noise(*x.shape, 9, (900 * s, 90 * s)) * 2.6 - .9, 0, 1)      # 잔잔한 곳과 물결 이는 곳
        img = P.streaks(img, (186, 196, 238), lambda *_: mask * calm * .26, 31, (170, 6), s)
        img = P.streaks(img, (255, 232, 208), lambda *_: mask * a * .75, 32, (150, 6), s)
        img = P.streaks(img, (244, 248, 255), lambda *_: mask * b * .95, 33, (110, 5), s)
        # 물이 쏟아지는 자리의 흰 물살: 물레 밑, 아치 둘, 물길 끝
        run = sum(1.1 * np.exp(-((x - c) / w_) ** 2 - ((y - c2) / h_) ** 2) for c, c2, w_, h_ in ((4295, 846, 130, 22), (4695, 846, 130, 22), (5700, 830, 150, 26), (700, 930, 90, 16)))
        img = P.streaks(img, (226, 234, 255), lambda *_: mask * run * .9, 34, (90, 5), s)
        warm = sum(np.exp(-((x - c) / 90) ** 2) for c in (4170, 4400, 4555, 4765))                 # 창 불빛이 물에 비친 길
        img = P.streaks(img, (255, 200, 128), lambda *_: mask * warm * P.ramp(y, 850, 880) * P.ramp(y, 1060, 940) * .7, 35, (60, 5), s)
        img = P.tint(img, GLOW, (1 - mask) * .16 * g(sun, 700))
        for cx, cy, r in ((3250, 598, 110), (3740, 460, 110), (3572, 550, 130), (437, 466, 130), (4995, 305, 130), (4170, 325, 170), (4555, 325, 190), (4765, 325, 150), (4440, 250, 190)):
            img = P.halo(img, cx, cy, r, (255, 190, 112), .3, s)
        return P.halo(img, 7012, 640, 150, (255, 196, 120), .5, s)
    if layer == 'near':
        img = P.fade(img, 1 - mask * (1 - P.ramp(y, 700, 790)))
        img = P.tint(img, (74, 86, 150), mask * P.ramp(y, 760, 1000) * .4)
        a, b = lane(sun, 700, 300, 520), lane(moon, 700, 170, 330)
        img = P.tint(img, GLOW, mask * a * .4)
        img = P.streaks(img, (255, 232, 208), lambda *_: mask * a * .75, 41, (130, 5), s)
        img = P.streaks(img, (244, 248, 255), lambda *_: mask * b * .9, 42, (100, 4), s)
        img = P.tint(img, HAZE, (1 - mask) * .2)
        return P.mist(img, HAZE, lambda x, y: np.exp(-((y - 742) / 26) ** 2) * .2, 5, (700, 50), .9, scale=s)
    if layer == 'mid':
        img = P.tint(img, (92, 100, 164), mask * P.ramp(y, 690, 1000) * .4)
        img = P.tint(img, WARM, mask * .3 * P.ramp(y, 760, 650))
        a, b = lane(sun, 652, 150, 420), lane(moon, 652, 80, 260)
        img = P.tint(img, GLOW, mask * a * .5)
        img = P.streaks(img, (214, 216, 244), lambda *_: mask * .3 * np.clip(P._noise(*x.shape, 9, (700 * s, 60 * s)) * 2.6 - .9, 0, 1), 50, (120, 4), s)
        img = P.streaks(img, (255, 234, 212), lambda *_: mask * a * .85, 51, (110, 4), s)
        img = P.streaks(img, (244, 248, 255), lambda *_: mask * b * .95, 52, (80, 4), s)
        img = P.streaks(img, (255, 206, 138), lambda x, y: mask * (np.exp(-((x - 1520) / 200) ** 2) + np.exp(-((x - 2310) / 200) ** 2) + .8 * np.exp(-((x - 1950) / 130) ** 2) + .8 * np.exp(-((x - 4470) / 200) ** 2)) * P.ramp(y, 655, 668) * P.ramp(y, 800, 690) * .9, 53, (46, 5), s)
        img = P.tint(img, HAZE, (1 - mask) * (.2 + .2 * P.ramp(y, 560, 650)) * (1 - .45 * g(1950, 520) - .4 * g(4470, 260)))
        for cx in (1500, 2300, 4470):
            img = P.halo(img, cx, 600, 230, (255, 190, 116), .26, s)
        return P.mist(img, (200, 198, 226), lambda x, y: np.exp(-((y - 656) / 17) ** 2) * .5, 6, (900, 40), .85, scale=s)
    base = {'hills': 640, 'far': 622}[layer]
    img = P.tint(img, (140, 146, 196), np.full_like(x, .4 if layer == 'hills' else .58))
    img = P.tint(img, WARM, .08 + .5 * P.ramp(y, base - 90, base + 14) + .2 * g(sun, 700))
    if layer == 'hills':
        return P.mist(img, (206, 200, 224), lambda x, y: np.exp(-((y - base + 2) / 20) ** 2) * .55, 7, (600, 34), .85, scale=s)
    for cx in (1140, 2700):
        img = P.halo(img, cx, base - 14, 130, (255, 196, 124), .32, s)
    return img
