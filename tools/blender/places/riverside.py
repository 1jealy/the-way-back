"""강가(5-1~5-4). 해가 막 진 푸른 황혼. 빛은 하늘이 아니라 물에서 올라온다 — 왼쪽 낮게 남은 노을과 오른쪽 위 초승달이 물에 길을 놓는다.

자리(장소 씬·게임 부품과 같게): 얕은 물가 (2040 ± 380, 물 위 선 816), 징검다리 물길 3510~4470, 돌 3570 + 140k(일곱),
물수제비 물 (6680~7300, 930)은 비워 둔다. 이끼 바위 1250·5420, 매어 둔 배 4980, 등불 장대 고리 (7012, 604).
물레방앗간(가운데 층): 굴뚝 꼭대기 (3431, 412), 창 3330·3366·3450 (y 585), 문 앞 등불 (3421, 570).
"""
import math

from mathutils import Euler, Vector

import ferry
import kit as k
from kit import R, ball, beam, box, disc, leaf, prism, quad, ring, tube, tuft

W = 7696
WZ = -.07                   # 물 높이
STONES = [35.7 + 1.4 * i for i in range(7)]
CH = (35.1, 44.7)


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
    m('turf', (74, 96, 86), (112, 130, 104), 1.8, bump=.5, line=.15)
    m('grass', (92, 122, 92), (144, 160, 112), 1.2, line=.12)
    m('grass2', (66, 96, 88), (96, 124, 100), 1.5, line=.12)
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
    m('willow', (82, 116, 104), (124, 148, 120), 2, line=.1)
    m('willow2', (118, 142, 122), (164, 176, 142), 2, line=.1)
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
    k.water('water', (34, 50, 102), (52, 72, 126), bump=.2, rough=.09)


# ---------------------------------------------------------------- 땅
def dip(x):
    """1 = 길이 물 위, 0 = 얕은 물가(5-2)."""
    return k.smooth(3.3, 4.5, abs(x - 20.4))


def channel(x):
    """1 = 징검다리 물길 안."""
    return k.smooth(CH[0] - .75, CH[0] + .1, x) * k.smooth(CH[1] + .75, CH[1] - .1, x)


def bump(x, y):
    return .02 * math.sin(x * 2.1 + y * 1.7) + .018 * math.sin(x * 4.7 - y * 3.1) + .014 * math.sin(x * 9.3 + y * 6.1)


def zf(x, y):
    e = .28 * math.sin(x * .9) + .16 * math.sin(x * 2.3 + 1)
    front = k.smooth(-1.35 + e, -3.0 + e, y) * .62
    back = k.smooth(.62 + e * .3, 1.7 + e * .3, y) * .6
    return bump(x, y) - front - back - (1 - dip(x)) * .12 - channel(x) * .75


def pebble(x, y, s, m=None):
    z = zf(x, y)
    if z + s * .5 > WZ:
        ball(m or R.choice(('peb1', 'peb1', 'peb2', 'peb3', 'peb4')), (x, y, z + s * .12), (s * R.uniform(1.1, 1.5), s * R.uniform(.8, 1.05), s * R.uniform(.42, .62)), 8 if s > .07 else 6, Euler((0, 0, R.uniform(0, 3))))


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


def land():
    xs = [-1 + .13 * i for i in range(610)]
    ys = [-3.4 + .13 * i for i in range(43)]
    n = len(xs)
    k.buf('sand').add([(x, y, zf(x, y)) for y in ys for x in xs], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(ys) - 1) for i in range(n - 1)])
    for _ in range(7600):
        x, y = R.uniform(-.4, 77.2), R.uniform(-2.5, 1.1)
        if math.sin(x * 1.3 + y * 2) + .7 * math.sin(x * .7 - y) < -.75 and R.random() < .8:      # 모래 빈자리
            continue
        q = R.random()
        pebble(x, y, R.uniform(.028, .065) if q < .66 else R.uniform(.065, .12) if q < .93 else R.uniform(.12, .19))
    for _ in range(420):                                     # 물가에 반쯤 잠긴 돌
        x = R.uniform(-.4, 77)
        if CH[0] - .4 < x < CH[1] + .4:
            continue
        y = R.choice((R.uniform(-2.7, -1.5), R.uniform(-2.7, -1.5), R.uniform(.8, 1.4)))
        s = R.uniform(.06, .19)
        k.rock(R.choice(('peb1', 'peb2', 'peb4')), (x, y, max(zf(x, y), WZ - .05)), s, .55, 9)
    for _ in range(150):                                    # 5-2 얕은 물에 잠긴 돌
        x, y, s = R.gauss(20.4, 2.4), R.uniform(-1.9, .9), R.uniform(.04, .13)
        k.rock(R.choice(('peb1', 'peb2', 'peb3')), (x, y, WZ - s * .1), s, .4, 9)
    for _ in range(1100):                                    # 길 뒤 풀
        x, y = R.uniform(-.4, 77.2), R.uniform(.62, 1.15)
        if zf(x, y) > WZ - .03 and math.sin(x * .8) + .6 * math.sin(x * 2.1) > -.35:
            tuft(x, y, zf(x, y) - .02, R.randint(4, 8), R.uniform(.12, .34), .1, ('grass', 'grass2', 'grass2'), .014)
    for _ in range(420):                                     # 길 앞 물가 풀
        x, y = R.uniform(-.4, 77.2), R.uniform(-2.3, -1.5)
        if WZ - .05 < zf(x, y) < .0 and math.sin(x * .9 + 2) > .1:
            tuft(x, y, zf(x, y) - .02, R.randint(4, 7), R.uniform(.1, .26), .1, ('grass', 'grass2', 'reed'), .014)


def ground():
    land()
    quad('water', [(-1, -12, WZ), (78, -12, WZ), (78, 2.3, WZ), (-1, 2.3, WZ)])
    # 징검다리: 돌마다 폭·높이·기울기가 다르다. 윗면은 발 높이(z 0)
    for i, x in enumerate(STONES):
        s = (.62, .5, .66, .56, .7, .52, .6)[i]
        rot = Euler((R.uniform(-.03, .03), R.uniform(-.04, .04), R.uniform(0, 3)))
        slab(x, .05, s, .8, rot)
        for _ in range(3):
            a = R.uniform(0, 6.3)
            k.rock('rock', (x + math.cos(a) * s * 1.1, math.sin(a) * s * .9, WZ - .04), R.uniform(.07, .15), .6, 8)
        for _ in range(26):
            a, r = R.uniform(0, 6.3), s * R.uniform(.6, .95)
            ball('moss', (x + math.cos(a) * r, .05 + math.sin(a) * r * .8, -.03 - .05 * (r / s)), (R.uniform(.03, .06), .05, .02), 6)
    # 갈대 무리(하윤 뒤)
    for x, s, n in ((1.0, .8, 34), (4.2, 1.0, 40), (9.6, .62, 20), (14.9, .5, 14), (26.6, .7, 26), (31.4, .95, 38), (46.6, .85, 34), (54.8, .5, 14), (57.6, .8, 32), (66.2, .62, 20), (68.6, .9, 32), (76.0, .8, 30)):
        reeds(x, 1.45, WZ - .05, s, n, .42)
    for x in (2.6, 10.6, 11.0, 15.6, 27.4, 27.8, 32.4, 47.6, 48.0, 56.4, 58.8, 59.2, 65.2, 70.8, 71.2, 75.0):
        iris(x + R.uniform(-.1, .1), R.uniform(.72, .95), zf(x, .8) - .02, R.uniform(.38, .62))
    # 물 위: 수련 잎과 앞 갈대(하윤을 가리지 않게 낮게). 5-2 거울 물과 5-4 물수제비 물은 비운다.
    for x, y, n, f in ((3.0, -4.6, 13, 3), (8.2, -6.4, 15, 3), (12.4, -4.2, 9, 1), (28.4, -4.4, 11, 2), (32.6, -6.8, 14, 3), (37.6, -7.4, 8, 1), (46.8, -5.2, 13, 3), (51.4, -7.6, 11, 1), (56.2, -4.6, 12, 3), (61.4, -6.6, 11, 2), (75.2, -5.4, 12, 3)):
        pads(x, y, n, 1.25, f)
    for x, y, n in ((-.2, -5.2, 24), (6.2, -8.0, 26), (13.4, -7.6, 16), (30.2, -8.6, 26), (35.0, -5.6, 12), (45.4, -8.4, 22), (54.0, -8.8, 24), (59.6, -8.4, 18), (76.6, -7.8, 26)):
        reeds(x, y, WZ - .05, R.uniform(.55, 1.15), n, R.uniform(.35, .7), k.z_at(846, y))
        for _ in range(4):
            k.rock('rock', (x + R.gauss(0, .5), y + R.gauss(0, .2), WZ - .05), R.uniform(.08, .26), .6)
    things()


def slab(x, y, s, d, rot):
    """디딤돌: 물 위로 나온 납작한 돌. 옆은 젖어 어둡고 윗면은 말라 밝다."""
    n = 18
    rad = [1 + .07 * math.sin(2 * a + x) + .05 * math.sin(5 * a + 2 * x) for a in [6.283 * i / n for i in range(n)]]
    m = rot.to_matrix()

    def rim(q, z):
        return [tuple(m @ Vector((s * q * rad[i] * math.cos(6.283 * i / n), s * d * q * rad[i] * math.sin(6.283 * i / n), z)) + Vector((x, y, 0))) for i in range(n)]
    rows = rim(1.06, -.4) + rim(1.05, -.06) + rim(1.0, -.01)
    k.buf('stepd').add(rows, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)])
    top = rim(1.0, -.01) + rim(.9, .03) + rim(.45, .045)
    k.buf('step').add(top + [tuple(m @ Vector((0, 0, .045)) + Vector((x, y, 0)))], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)])


def things():
    # 이끼 바위 둘
    for x, s in ((12.5, .92), (54.2, .98)):
        k.rock('rock', (x, 1.35, .1), s, .62, 26)
        k.rock('rock', (x + s * .98, 1.2, .0), s * .4, .7, 14)
        k.rock('rock', (x - s * .95, 1.05, -.02), s * .3, .7, 12)
        reeds(x + s * 1.2, 1.7, WZ - .05, .62, 16, .3)
    frog(54.36, 1.15, .56)
    # 낚싯대와 양동이
    y = .72
    tube('woodv', [(6.4, y, -.05), (5.7, y + .1, 1.08), (4.7, y + .2, 2.32)], [.03, .02, .008], 7)
    tube('net', [(4.7, y + .2, 2.32), (4.74, y + .4, 1.4), (4.82, y + .6, .4), (4.84, y + .7, WZ)], .005, 3)
    ball('red', (4.84, y + .7, WZ + .03), .04, 9)
    for q in (-.07, .07):
        tube('woodv', [(6.13 + q, y, -.05), (6.13 - q * .4, y, .5)], .018, 5)
    x = 7.05
    tube('tin', [(x, y, 0), (x, y, .33)], [.14, .185], 20); ring('tin', (x, y, .33), .185, .014, 'z', 20, 5); ring('iron', (x, y, .2), .168, .012, 'z', 20, 4)
    tube('iron', [(x + .185 * math.cos(t), y, .33 + .2 * math.sin(t)) for t in [math.pi * i / 10 for i in range(11)]], .009, 4)
    quad('water', [(x - .12, y - .12, .3), (x + .12, y - .12, .3), (x + .12, y + .12, .3), (x - .12, y + .12, .3)])
    # 조약돌 탑
    z, y = 0, .6
    for i, (r, h) in enumerate(((.25, .13), (.2, .11), (.155, .1), (.105, .085), (.06, .06))):
        ball(('peb1', 'peb2', 'peb3', 'peb2', 'peb1')[i], (14.2 + .02 * (-1) ** i, y, z + h * .8), (r, r * .85, h * .86), 14)
        z += h * 1.5
    # 말뚝과 감긴 밧줄
    x, y = 29.6, .72
    tube('woodv', [(x, y, -.3), (x + .02, y, .78)], [.085, .07], 10); tube('iron', [(x + .02, y, .76), (x + .02, y, .8)], .075, 10)
    for i in range(4):
        ring('rope', (x + .01, y, .44 + .045 * i), .092, .022, 'z', 16, 5)
    ferry.coil(30.15, .7, .62)
    # 매어 둔 작은 배: 뱃머리는 왼쪽(강 쪽), 말뚝에 매여 있다
    a = skiff(49.8, 1.55, .47)
    x, y = 51.48, 1.1
    tube('woodv', [(x, y, -.4), (x, y, 1.05)], [.075, .06], 10); tube('moss', [(x, y, WZ - .05), (x, y, WZ + .1)], .09, 10)
    for i in range(3):
        ring('rope', (x, y, .62 + .04 * i), .072, .02, 'z', 14, 5)
    p, q = Vector((51.1, 1.55, .2)), Vector((x - .05, y, .64))
    tube('rope', [tuple(p.lerp(q, t) - Vector((0, 0, .16 * math.sin(math.pi * t)))) for t in [i / 9 for i in range(10)]], .014, 5)
    ferry.oar((49.0, 1.3, .16), (50.4, 1.2, .3))
    # 떠내려온 통나무
    tube('bark', [(60.1, .95, .02), (61.0, .85, .09), (62.1, .98, .12)], [.1, .13, .08], 10)
    tube('bark', [(61.2, .86, .12), (61.45, .8, .5), (61.7, .82, .66)], [.05, .035, .015], 6)
    # 말려 둔 그물
    y = .95
    x0, x1 = 71.8, 74.4
    for x, h in ((x0, 1.62), (x1, 1.55)):
        tube('woodv', [(x, y, -.1), (x + R.uniform(-.05, .05), y, h)], [.055, .042], 8)
    top = lambda t: 1.5 - .62 * math.sin(math.pi * t)
    n = 22
    for r in range(7):
        tube('net', [(x0 + (x1 - x0) * i / n, y - .02, top(i / n) - .1 * r * (1 + .5 * math.sin(math.pi * i / n))) for i in range(n + 1)], .006 if r else .016, 3)
    for i in range(1, n * 2):
        t = i / (n * 2)
        s = 1 if i % 2 else -1
        tube('net', [(x0 + (x1 - x0) * min(1, max(0, t + s * .011 * (r % 2))), y - .02, top(t) - .1 * r * (1 + .5 * math.sin(math.pi * t))) for r in range(7)], .005, 3)
    for i in range(7):
        t = .08 + .14 * i
        ball('cork', (x0 + (x1 - x0) * t, y - .03, top(t) + .01), (.055, .035, .035), 9)
    # 등불 장대(등은 씬의 Fx_Lantern이 매달아 흔든다)
    y = 1.0
    z = k.z_at(604, y)
    tube('woodv', [(69.6, y, -.2), (69.56, y, 1.2), (69.62, y, z - .08), (69.78, y, z + .06), (70.12, y, z + .02)], [.06, .05, .04, .032, .024], 8)
    for i in range(3):
        ring('rope', (69.57, y, 1.1 + .04 * i), .055, .014, 'z', 12, 4)
    k.lamp((70.12, y - .3, k.z_at(640, y - .3)), 14, (1, .72, .4), .1)


def frog(x, y, z):
    ball('frog', (x, y, z + .06), (.13, .1, .075), 12, Euler((0, -.3, 0))); ball('frog', (x + .1, y - .02, z + .13), (.075, .08, .055), 12)
    for s in (-1, 1):
        ball('frog', (x + .11, y + s * .045, z + .18), .026, 8); ball('eye', (x + .122, y + s * .045 - .012, z + .185), .018, 7)
        ball('frog', (x - .07, y + s * .09, z + .03), (.075, .035, .045), 9); tube('frog', [(x + .08, y + s * .07, z + .06), (x + .12, y + s * .09, z)], .018, 5)


# ---------------------------------------------------------------- 강과 건너편
def near():
    quad('water', [(-1, -9, WZ), (67, -9, WZ), (67, 5.0, WZ), (-1, 5.0, WZ)])
    keep = (18.24, 33.84, 53.0)
    x = 1.0
    while x < 65:
        if all(abs(x - c) > 3.4 for c in keep):
            y = R.uniform(2.0, 3.6)
            reeds(x, y, WZ - .05, R.uniform(.5, .78), R.randint(14, 26), .5)
            for _ in range(R.randint(2, 5)):
                k.rock('rock', (x + R.gauss(0, .8), y - R.uniform(.1, .6), WZ - .03), R.uniform(.08, .3), .6)
            pads(x + R.uniform(.8, 1.8), R.uniform(1.6, 3.2), R.randint(5, 9), 1.0, R.randint(0, 2))
        x += R.uniform(2.6, 5.2)
    for x in (18.0, 34.6, 52.0):
        pads(x + R.uniform(-1, 1), 3.4, 5, 1.0, 1)


BANK = 7.35
TALL = [(.012 * (-1) ** i, 0, .2 + .07 * i, r) for i, r in enumerate((.06, .078, .088, .092, .09, .084, .075, .064, .052, .04, .028))]


def bank_z(x, y):
    return WZ - .12 + .26 * k.smooth(BANK - .35, BANK + .35, y + .16 * math.sin(x * 1.1)) + (.02 + .1 * k.wave(x, (1, .55, 0), (.7, 1.3, 2), (.4, 3.1, 1))) * k.smooth(BANK, BANK + 1.2, y)


def mid():
    """건너편 둑: 버드나무 무리와 물레방앗간. 물에 그대로 비친다."""
    quad('water', [(-1, -11, WZ), (55, -11, WZ), (55, BANK + .4, WZ), (-1, BANK + .4, WZ)])
    k.land('turf', 54, BANK - .6, BANK + 1.25, bank_z, .16)
    flip = [(-x, y, z, r) for x, y, z, r in k.OAK]
    wil = [k.willow_mesh('w', 2.5, seed=6, strands=230, lean=.06, width=.36), k.willow_mesh('w2', 2.1, ('willow', 'leaf'), 9, 190, -.1, .5)]
    oak = [k.tree_mesh('o', 2.1, k.OAK, 620, .075, seed=3), k.tree_mesh('o2', 1.8, flip, 560, .07, ('leaf2', 'leaf'), seed=5)]
    pop = k.tree_mesh('p', 3.0, TALL, 3000, .06, seed=5)
    bush = k.tree_mesh('b', .5, k.BUSH, 170, .05, trunk=.03, seed=7)
    x = .8
    while x < 54:
        if 30.4 < x < 37.6:
            x = 37.8
            continue
        lead = R.choice([wil[0], wil[1], oak[0], pop, wil[0]])
        k.place_tree(lead, x, BANK + R.uniform(.5, .9), .1, R.uniform(.72, 1.2), 0 if lead in wil else None)
        for _ in range(R.choice((0, 1, 2, 2))):
            q = x + R.choice((-1, 1)) * R.uniform(.7, 1.5)
            if not 30.8 < q < 37:
                k.place_tree(R.choice(oak + [wil[1], bush]), q, BANK + R.uniform(.9, 1.7), .1, R.uniform(.45, .75), 0)
        x += R.choice((R.uniform(1.8, 3.0), R.uniform(3.4, 6.4)))
    for _ in range(170):
        x = R.uniform(0, 54)
        if not 31.6 < x < 36.4:
            y = BANK + R.choice((R.uniform(.2, 1.2), R.uniform(.8, 1.25)))
            k.place_tree(bush, x, y, bank_z(x, y) - .06, R.uniform(.35, 1.25))
    for _ in range(1500):
        x, y = R.uniform(0, 54), BANK + R.uniform(-.3, .5)
        tuft(x, y, bank_z(x, y) - .03, 5, R.uniform(.08, .22), .07, ('grass', 'grass2', 'reed'), .011)
    for x in (3.4, 9.2, 13.6, 21.6, 26.2, 38.4, 41.0, 47.6, 51.6):
        reeds(x, BANK - .45, WZ - .05, .42, 22, .7)
    mill()


def mill():
    y = BANK + .45
    g = k.z_at(650, y)
    x0, x1 = 32.98, 34.75
    d = 1.1
    hw = 1.16
    k.wall_holes('wall', x0, x1, WZ - .1, g + hw, y, y + .12, [], .2)
    box('wall', x0, x1, y + .02, y + d, WZ - .1, g + hw, .01)
    k.stones(x0, x1, WZ, g + .3, y - .02, .05, 'stone', (.14, .3), .1)
    for x in (x0, x1 - .1):
        for i in range(8):
            box('stone', x - .03, x + (.16 if i % 2 else .1), y - .05, y + .1, g + .3 + .11 * i, g + .4 + .11 * i, .01)
    box('woodv', x0 - .04, x1 + .04, y - .05, y + .03, g + hw - .1, g + hw, .01)
    # 가파른 지붕: 널이 겹친 앞면, 모임지붕 옆면, 지붕창
    e, top = g + hw - .06, g + hw + .92
    xa, xb, ra, rb = x0 - .2, x1 + .2, x0 + .52, x1 - .52
    n = 9
    for i in range(n):
        t0, t1 = i / n, (i + 1.25) / n
        L = lambda t: (xa + (ra - xa) * min(t, 1), xb + (rb - xb) * min(t, 1), y - .2 + (d / 2 + .2) * min(t, 1), e + (top - e) * min(t, 1))
        a, b = L(t0), L(t1)
        x = a[0]
        while x < a[1]:
            w = min(R.uniform(.09, .15), a[1] - x)
            q = lambda v: b[0] + (v - a[0]) / (a[1] - a[0]) * (b[1] - b[0])
            o = R.uniform(.015, .035)
            k.buf('roof').add([(x + .004, a[2] - o, a[3]), (x + w - .004, a[2] - o, a[3]), (q(x + w) - .004, b[2], b[3]), (q(x) + .004, b[2], b[3])], [(0, 1, 2, 3)])
            x += w
    for s, (p, q) in ((-1, (xa, ra)), (1, (xb, rb))):
        k.buf('roof').add([(p, y - .2, e), (p - s * .3, y + d + .2, e), (q, y + d / 2, top)], [(0, 1, 2)])
        tube('roof', [(p, y - .22, e), (q, y + d / 2 - .02, top + .02)], .035, 6)
    k.buf('roof').add([(xa + .3, y + d + .2, e), (xb - .3, y + d + .2, e), (rb, y + d / 2, top), (ra, y + d / 2, top)], [(0, 1, 2, 3)])
    tube('roof', [(ra, y + d / 2, top + .02), (rb, y + d / 2, top + .02)], .05, 7)
    c = 33.92                                                # 지붕창
    zc = k.z_at(500, y - .1)
    box('wall', c - .2, c + .2, y - .1, y + .6, zc - .2, zc + .2, .01)
    prism('roof', [(c - .3, zc + .17), (c + .3, zc + .17), (c, zc + .48)], y - .18, y + .7, .01)
    window(c, zc, y - .1, .2, .24)
    # 굴뚝: 꼭대기 (3431, 412)
    x, yy = 34.31, y + .3
    zt = k.z_at(418, yy)
    box('stone', x - .11, x + .11, yy - .1, yy + .12, e + .3, zt, .01); box('stone', x - .14, x + .14, yy - .13, yy + .15, zt - .08, zt, .012); tube('red', [(x, yy, zt), (x, yy, zt + .1)], [.06, .05], 9)
    zw = k.z_at(585, y)
    for q in (33.3, 33.66, 34.5):
        window(q, zw, y, .19, .27, True)
    a, b = 33.93, 34.16                                      # 문과 등불
    g = bank_z(34, y)
    box('woodv', a - .03, b + .03, y - .05, y + .02, g - .1, g + .6, .01); box('dark', a, b, y - .06, y, g, g + .56, .005)
    for i in range(3):
        box('hull', a + .005 + .077 * i, a + .072 + .077 * i, y - .07, y, g - .1, g + .54, .004)
    box('step', a - .12, b + .12, y - .3, y, g - .1, g + .03, .02)
    zl = k.z_at(570, y - .12)
    tube('iron', [(34.21, y, zl + .14), (34.21, y - .12, zl + .14), (34.21, y - .12, zl + .07)], .01, 4); box('lit', 34.175, 34.245, y - .155, y - .085, zl - .05, zl + .05, .005); box('iron', 34.165, 34.255, y - .165, y - .075, zl + .05, zl + .07, .004)
    k.lamp((34.21, y - .35, zl), 5, (1, .7, .38), .06)
    for q in (33.3, 33.66, 34.5):
        k.lamp((q, y - .25, zw), 2.2, (1, .7, .38), .06)
    # 물레바퀴: 가운데 (3254, 625), 반지름 67
    cx, cy, r = 32.55, y - .22, .69
    cz = k.z_at(622, cy)
    for q in (-.13, .13):
        ring('wood', (cx, cy + q, cz), r, .035, 'y', 40, 6); ring('wood', (cx, cy + q, cz), r * .72, .022, 'y', 32, 5)
        for i in range(8):
            a = math.pi / 4 * i + .2
            beam('wood', (cx, cy + q, cz), (cx + math.cos(a) * r, cy + q, cz + math.sin(a) * r), .055, .04, .006)
    for i in range(16):
        a = math.pi / 8 * i + .1
        p = [(cx + math.cos(a) * u, cz + math.sin(a) * u) for u in (r * .78, r * 1.13)]
        t = (-math.sin(a) * .02, math.cos(a) * .02)
        prism('hull', [(p[0][0] - t[0], p[0][1] - t[1]), (p[1][0] - t[0], p[1][1] - t[1]), (p[1][0] + t[0], p[1][1] + t[1]), (p[0][0] + t[0], p[0][1] + t[1])], cy - .17, cy + .17, .004)
    tube('iron', [(cx, cy - .24, cz), (cx, y + .1, cz)], .06, 10); ball('iron', (cx, cy - .24, cz), .075, 10)
    beam('woodv', (31.5, cy, cz + r + .16), (32.5, cy, cz + r + .12), .06, .3, .008)              # 물길 홈통
    for q in (31.55, 32.0):
        tube('woodv', [(q, cy, WZ - .1), (q, cy, cz + r + .12)], .035, 6)
    # 선창
    for i in range(12):
        box('wood', 34.95 + .12 * i, 35.06 + .12 * i, y - .75, y - .2, WZ + .13, WZ + .17, .006)
    for q in (35.0, 35.7, 36.3):
        for p in (-.72, -.24):
            tube('woodv', [(q, y + p, WZ - .3), (q, y + p, WZ + .32)], .035, 7)
    reeds(37.0, BANK - .3, WZ - .05, .45, 22, .3)
    reeds(31.0, BANK - .3, WZ - .05, .42, 18, .3)


def window(x, z, y, w, h, shutters=False):
    box('lit', x - w / 2, x + w / 2, y - .02, y + .02, z - h / 2, z + h / 2, 0)
    for p in ((x - w / 2 - .02, x + w / 2 + .02, z + h / 2, z + h / 2 + .03), (x - w / 2 - .03, x + w / 2 + .03, z - h / 2 - .035, z - h / 2), (x - .008, x + .008, z - h / 2, z + h / 2), (x - w / 2, x + w / 2, z - .008, z + .008)):
        box('woodv', p[0], p[1], y - .04, y, p[2], p[3], .003)
    if shutters:
        for s in (-1, 1):
            q = x + s * (w / 2 + .055)
            box('hulld', q - .04, q + .04, y - .035, y, z - h / 2, z + h / 2, .005)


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
    k.sun((1, -.55, -.22), 3.2, (1, .56, .42), .25)                        # 왼쪽 낮게 남은 노을(뒤에서)
    k.sun((-.55, -.6, -.62), 2.5, (.66, .78, 1), .08)                       # 오른쪽 위 초승달
    k.sun((.2, 1, -.8), .5, (.66, .7, 1), 1.4)                             # 앞에서 도는 푸른 빛
    k.sky_up([(-1, (34, 44, 88)), (-.05, (84, 84, 138)), (.05, (206, 164, 180)), (.22, (170, 160, 204)), (.42, (92, 100, 164)), (1, (44, 56, 118))], 1.0)


JOBS = {
    'ground': dict(width=W, build=ground, mask=('water',), parts=[('dusk', 0, 1924), ('dusk', 1924, 3848), ('dusk', 3848, 5772), ('dusk', 5772, W)]),
    'near': dict(width=6544, build=near, mask=('water',), parts=[('dusk', 0, 3272), ('dusk', 3272, 6544)], lines=.7),
    'mid': dict(width=5392, build=mid, mask=('water',), parts=[('dusk', 0, 2696), ('dusk', 2696, 5392)], lines=.65),
    'hills': dict(width=4528, build=hills, parts=[('dusk', 0, 4528)], lines=.45),
    'far': dict(width=3664, build=far, parts=[('dusk', 0, 3664)], lines=.35),
}
HAZE, WARM, GLOW, MOON, DEEP = (176, 176, 214), (232, 196, 206), (255, 206, 172), (232, 240, 255), (30, 40, 92)


def finish(layer, img, P, s, mask):
    import numpy as np
    x, y = P.grid(img, s)
    sc = {'ground': 1.0, 'near': .8, 'mid': .6, 'hills': .45, 'far': .3}[layer]
    at = lambda wx: (wx - 960) * sc + 960
    sun, moon = at(2000), at(6950)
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
        run = P.ramp(x, 3480, 3560) * P.ramp(x, 4520, 4430) * P.ramp(y, 772, 790) * P.ramp(y, 900, 850)
        for c in STONES:                                     # 돌에 부딪혀 하류(오른쪽)로 갈라지는 흰 물살
            c = c * 100
            run = np.maximum(run * .8, 1.3 * np.exp(-((x - c - 30) / 92) ** 2 - ((y - 822) / 15) ** 2))
        img = P.streaks(img, (226, 234, 255), lambda *_: mask * run * .8, 34, (90, 5), s)
        img = P.tint(img, GLOW, (1 - mask) * .16 * g(sun, 700))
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
        img = P.streaks(img, (255, 206, 138), lambda x, y: mask * np.exp(-((x - 3390) / 80) ** 2) * P.ramp(y, 655, 668) * P.ramp(y, 800, 690) * .9, 53, (46, 5), s)
        img = P.tint(img, HAZE, (1 - mask) * (.2 + .2 * P.ramp(y, 560, 650)) * (1 - .55 * g(3370, 190)))
        img = P.halo(img, 3390, 590, 230, (255, 190, 116), .3, s)
        return P.mist(img, (200, 198, 226), lambda x, y: np.exp(-((y - 656) / 17) ** 2) * .5, 6, (900, 40), .85, scale=s)
    base = {'hills': 640, 'far': 622}[layer]
    img = P.tint(img, (140, 146, 196), np.full_like(x, .4 if layer == 'hills' else .58))
    img = P.tint(img, WARM, .08 + .5 * P.ramp(y, base - 90, base + 14) + .2 * g(sun, 700))
    if layer == 'hills':
        return P.mist(img, (206, 200, 224), lambda x, y: np.exp(-((y - base + 2) / 20) ** 2) * .55, 7, (600, 34), .85, scale=s)
    for cx in (1140, 2700):
        img = P.halo(img, cx, base - 14, 130, (255, 196, 124), .32, s)
    return img
