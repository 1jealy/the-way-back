"""빛이 많은 숲(4-1~4-4). 해가 낮게 걸린 큰 숲. 빛은 오른쪽 위 뒤에서 비스듬히 내리고, 그늘은 청록이다.

자리(장소 씬·게임 부품과 같게): 이끼 바위 3111·4640, 덤불 벽의 굴 입구 (3500·3800·4100)과 (5000·5300·5600) — 어느 쪽이 맞는지 그림은 알려 주지 않는다.
막는 덤불(prop_thicket)은 x 4300·5800에 하윤 앞으로 따로 그린다(JOBS 'thicket'). 빈터 6120~6266, 거미줄 (2470, 690), 웅덩이 (9100, 832).
땅(#167): PATH가 씬의 terrain과 같은 선 — 뿌리 언덕(0~10.8)에서 이끼 비탈을 미끄러져 내려오고, 빈터 뒤 뿌리 계단으로 올라 돌다리(77.5)로 개울을 건넌 뒤 다시 미끄러져 내려온다.
"""
import math

from mathutils import Euler, Vector

import kit as k
from kit import R, ball, leaf, quad, ring, tube, tuft

W = 9616
FORKS = ((31.11, (35.0, 38.0, 41.0)), (46.4, (50.0, 53.0, 56.0)))
CLEAR = 62.0
TRUNKS = ((5.6, 1.6, .8), (13.6, 1.8, .74), (24.0, 1.9, .56), (71.9, 1.8, .74), (83.6, 1.7, .6), (89.6, 1.8, .66), (94.9, 1.6, .5))
PATH = [(-1, 628), (4.0, 628), (9.5, 610), (10.8, 612), (11.6, 634), (17.2, 796), (18.2, 810), (68.6, 810), (69.4, 796), (74.0, 624), (75.4, 606), (77.5, 598), (80.2, 606), (81.0, 626), (87.0, 796), (88.0, 810), (120, 810)]
BROOK = 77.5                                                   # 돌다리 밑으로 흐르는 개울
SHAFTS = (900, 2050, 2800, 3500, 3800, 4100, 5000, 5300, 5600, 6050, 6330, 7300, 7760, 8250, 8950)      # 빛줄기가 땅에 닿는 x(굴 앞은 길까지만)


def setup():
    m = k.mat
    m('soil', (112, 88, 62), (154, 122, 84), 2.0, bump=.5, line=.1, patch=((92, 104, 58), 1.1, .56))
    m('mossg', (48, 84, 66), (84, 116, 74), 1.6, bump=.6, line=.08, patch=((38, 68, 62), .8, .5, .2))
    m('bark', (66, 60, 62), (112, 96, 86), 3.4, (4, 4, .5), bump=.8, line=.5, patch=((76, 106, 72), 1.1, .6, .2))
    m('barkm', (72, 66, 52), (116, 100, 74), 3.4, (4, 4, .5), bump=.8, line=.45, patch=((76, 114, 66), 1.0, .44, .22))
    m('barkd', (62, 60, 58), (96, 88, 80), 3.0, (4, 4, .5), bump=.6, line=.4)
    m('moss', (94, 130, 56), (148, 172, 80), 5, bump=.8, line=.12)
    m('path', (150, 132, 108), (184, 164, 132), 2.2, bump=.5, line=.5, vary=.12, patch=((112, 128, 76), 1.4, .6))
    m('rock', (88, 100, 106), (132, 138, 134), 2.6, bump=.6, line=.5, patch=((86, 122, 68), 1.5, .44, .16))
    m('leaf', (56, 110, 70), (100, 148, 78), 2, line=.14, thin=.5)
    m('leaf2', (118, 156, 80), (184, 200, 106), 2, line=.14, thin=.55)
    m('leafd', (28, 66, 62), (50, 92, 72), 2, line=.12, thin=.35)
    m('ivy', (62, 112, 60), (108, 150, 72), 2, line=.3, thin=.4)
    m('hedge', (18, 44, 44), (32, 64, 54), 2, line=.1)
    m('hleaf', (34, 80, 62), (64, 114, 70), 2, line=.26, thin=.35)
    m('hleaf2', (104, 148, 72), (158, 190, 92), 2, line=.26, thin=.45)
    m('fern', (52, 112, 70), (98, 148, 78), 2, line=.16, thin=.5)
    m('fern2', (112, 150, 64), (172, 192, 92), 2, line=.16, thin=.5)
    m('grass', (78, 120, 68), (142, 166, 86), 1.4, line=.1, thin=.4)
    m('grass2', (42, 84, 66), (72, 112, 72), 1.4, line=.1, thin=.35)
    m('needle', (52, 92, 72), (82, 122, 84), 2, line=.12)
    m('litter1', (186, 112, 54), (218, 152, 78), 2, line=.16)
    m('litter2', (150, 88, 48), (184, 118, 66), 2, line=.16)
    m('cut', (196, 154, 102), (226, 188, 134), 8, line=.4)
    m('ringd', (150, 108, 68), (172, 128, 84), 8, line=.1)
    m('capr', (190, 58, 40), (222, 92, 58), 2, rough=.4, line=.6)
    m('capo', (214, 142, 70), (238, 178, 104), 2, rough=.45, line=.6)
    m('dot', (246, 236, 216), (255, 248, 232), 2, line=.3)
    m('stalk', (232, 216, 184), (248, 236, 210), 3, line=.5)
    m('bell', (112, 122, 214), (150, 156, 236), 2, line=.3, thin=.3)
    m('daisy', (246, 242, 226), (255, 253, 242), 2, line=.3, emit=((255, 248, 226), .08))
    m('yolk', (244, 196, 74), (252, 216, 108), 2, line=.2)
    m('silk', (236, 240, 232), (252, 252, 244), 2, line=0, emit=((255, 250, 226), .5))
    m('glow', (214, 200, 136), (240, 222, 160), 1.6, line=0, emit=((236, 214, 148), .55))
    k.water('pool', (52, 74, 66), (76, 100, 86), bump=.08, rough=.08)


# ---------------------------------------------------------------- 식물
def hz(x):
    """길의 높이."""
    for (a, p), (b, q) in zip(PATH, PATH[1:]):
        if x <= b:
            return (810 - p - (q - p) * (x - a) / (b - a)) / 100 / k.CS
    return 0.0


def low(x, v):
    """평지의 화면 y v를 그 자리 땅 높이에 맞춘다."""
    return v - 100 * k.CS * hz(x)


def brook(x, y):
    """개울 골: 1 = 바닥. 앞으로 올수록 넓고 구불거린다."""
    c = BROOK + .5 * math.sin(y * .55 + .4) * k.smooth(-1.4, -4, y)
    w = 1.0 + .06 * max(0, -y - 1.5)
    return math.exp(-(abs(x - c) / w) ** 4)


def zf(x, y):
    back = .22 * k.smooth(.75, 2.6, y) * (1 + .5 * math.sin(x * .9))
    front = k.smooth(-1.6, -3.0, y) * (.12 + .1 * k.wave(x, (1, .8, 0), (.6, 1.7, 2)) + .06 * math.sin(y * 2.1 + x))
    dip = .1 * math.exp(-((x - 91) / 1.25) ** 4 - ((y + .95) / .36) ** 4)      # 웅덩이 자리
    h = hz(x) * k.smooth(-10.5, -1.5, y)
    gully = brook(x, y) * (1 - .8 * k.smooth(.7, 1.9, y)) * (hz(x) * .55 * k.smooth(-7.5, -2.0, y) + .5)
    return .02 * math.sin(x * 2.3 + y) + back + front - dip + h - gully


def frond(p, a, ln, lift, m, w=.14):
    """고사리 잎 하나: 활처럼 휘고 양옆에 작은 잎이 달린다."""
    d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0))
    at = lambda t: p + d * ln * t + Vector((0, 0, lift * ln * (1.55 * t - 1.35 * t * t)))
    n = 13
    b = k.buf(m)
    for i in range(1, n + 1):
        t = i / (n + .6)
        q, q2 = at(t), at(t + .05)
        g = w * ln * 2.2 * (math.sin(math.pi * min(1, t * .8 + .22)) ** .9)
        for z in (-1, 1):
            tip = q + s * z * g + d * g * .45 - Vector((0, 0, g * .3))
            mid = (q + q2) / 2 + (tip - q) * .55 + Vector((0, 0, g * .06))
            b.add([tuple(q), tuple(mid - d * ln * .018), tuple(tip), tuple(mid + d * ln * .03), tuple(q2)], [(0, 1, 2, 3, 4)])
    tube(m, [tuple(at(t)) for t in (0, .3, .6, .95)], [.012, .009, .006, .003], 4)


def fern(s=1.0, m=('fern', 'fern', 'fern2')):
    n = R.randint(8, 11)
    for i in range(n):
        frond(Vector((0, 0, -.02)), 6.283 * i / n + R.uniform(-.25, .25), s * R.uniform(.6, 1.0), R.uniform(.55, 1.0), R.choice(m))


def shroom(x, y, z, s, m='capr'):
    ln = R.uniform(-.12, .12) * s
    tube('stalk', [(x, y, z - .03), (x + ln * .5, y, z + .5 * s), (x + ln, y, z + .9 * s)], [.13 * s, .09 * s, .08 * s], 9)
    vs, n = [], 16
    prof = ((.02, 1.32), (.3, 1.26), (.46, 1.08), (.5, .92), (.44, .86), (.1, .9))
    for r, h in prof:
        vs += [(x + ln + r * s * math.cos(6.283 * i / n), y + r * s * math.sin(6.283 * i / n), z + h * s) for i in range(n)]
    k.buf(m).add(vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)])
    k.buf('stalk').add(vs[3 * n:], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)])
    if m == 'capr':
        for _ in range(9):
            a, q = R.uniform(3.3, 6.1), R.uniform(.12, .42)
            h = 1.31 - .75 * max(0, q - .1) ** 1.5 * 1.5
            ball('dot', (x + ln + q * s * math.cos(a), y + q * s * math.sin(a) - .01, z + h * s), (.045 * s, .045 * s, .02 * s), 6)


def mushrooms(x, y, n, s, m):
    for i in range(n):
        px, py = x + R.gauss(0, .2), y + R.uniform(-.12, .12)
        shroom(px, py, zf(px, py), s * R.uniform(.5, 1.15), m)


def bell(x, y, z, h):
    """블루벨: 휜 줄기에 종 꽃이 조롱조롱."""
    ln = R.uniform(-.3, .3) * h
    at = lambda t: Vector((x + ln * t * t, y, z + h * (t - .18 * t ** 4)))
    tube('grass2', [tuple(at(t)) for t in (0, .35, .7, 1)], .008, 4)
    for i in range(6):
        q = at(.5 + .1 * i) + Vector((R.uniform(-.05, .05), R.uniform(-.05, .02), -.03))
        tube('bell', [tuple(q), tuple(q - Vector((0, 0, .04))), tuple(q - Vector((0, 0, .075)))], [.012, .022, .032], 6)
    for _ in range(4):
        k.blade((x, y, z), h * R.uniform(.5, .8), R.uniform(-.2, .2), 'grass2', .014)


def daisy(x, y, z, h, s):
    c = Vector((x + R.uniform(-.05, .05), y, z + h))
    tube('grass', [(x, y, z), tuple(c)], .008, 4)
    up = Vector((R.uniform(-.3, .3), -.75, 1)).normalized()
    a = up.cross(Vector((1, .1, 0))).normalized(); b = up.cross(a)
    for i in range(10):
        t = .628 * i
        d = a * math.cos(t) + b * math.sin(t); w = a * -math.sin(t) + b * math.cos(t)
        k.buf('daisy').add([tuple(c), tuple(c + d * s * .6 + w * s * .2), tuple(c + d * s), tuple(c + d * s * .6 - w * s * .2)], [(0, 1, 2, 3)])
    ball('yolk', tuple(c + up * s * .08), s * .27, 7)


def bole(x, y, z, r, h, m='bark', mm='barkm', seed=0, roots=6, lean=0.0, n=30, step=.22):
    """굵은 줄기: 골이 진 껍질, 아래로 벌어지는 뿌리목, 땅으로 뻗는 뿌리."""
    a0, a1, a2 = seed * 1.7, seed * 2.9, seed * .7
    rows = int(h / step)
    vs = []
    for j in range(rows + 1):
        t = j * step
        w = r * (1 - .32 * t / h) * (1 + .55 * math.exp(-t / (r * .9)))
        cx = x + lean * (t / h) ** 1.4 * h * .1 + .05 * r * math.sin(t * .9 + a0)
        for i in range(n):
            a = 6.283 * i / n
            q = 1 + .055 * math.sin(6 * a + a0 + .3 * math.sin(t * .8)) + .035 * math.sin(11 * a + a1 + t * .5) + .3 * math.exp(-t / (r * .75)) * max(0, math.cos(roots * a / 1 + a2)) ** 2
            vs.append((cx + w * q * math.cos(a), y + w * q * math.sin(a), z - .1 + t))
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rows) for i in range(n)]
    cut = int(min(1.0 + r * 1.2, h) / step) * n
    k.buf(mm).add(vs[:cut + n], f[:cut]); k.buf(m).add(vs[cut:], [tuple(v - cut for v in q) for q in f[cut:]])
    if roots:
        for i in range(roots):
            a = (6.283 * i - a2) / roots
            if math.sin(a) > .75:
                continue
            ln = r * R.uniform(1.4, 2.6)
            p = [(x + math.cos(a) * r * 1.15, y + math.sin(a) * r * 1.15, z + r * .3)]
            for u in (.35, .7, 1):
                b = a + R.uniform(-.25, .25)
                px, py = x + math.cos(b) * (r * 1.2 + ln * u), y + math.sin(b) * (r * 1.2 + ln * u) * .7
                p.append((px, py, zf(px, py) + r * (.12 - .22 * u)))
            tube(mm, p, [r * .3, r * .2, r * .12, r * .04], 8)
    return lambda t: x + lean * (t / h) ** 1.4 * h * .1


def shelf(x, y, z, s):
    for i in range(3):
        ball('capo', (x + R.uniform(-.05, .05), y, z + .16 * i * s), (.17 * s, .14 * s, .03 * s), 12)
        ball('stalk', (x, y, z + .16 * i * s - .02), (.15 * s, .12 * s, .022 * s), 10)


def branch(p, q, r, n=60, leaves=('leaf', 'leaf2', 'leafd'), s=.13):
    """잎 달린 가지."""
    p, q = Vector(p), Vector(q)
    mid = p.lerp(q, .5) + Vector((0, 0, .25))
    at = lambda t: p * (1 - t) ** 2 + mid * 2 * t * (1 - t) + q * t * t
    tube('barkd', [tuple(at(i / 6)) for i in range(7)], [r * (1 - .13 * i) for i in range(7)], 7)
    for _ in range(n):
        t = R.uniform(.25, 1.05)
        c = at(t) + Vector((R.gauss(0, .3), R.gauss(0, .25), R.gauss(-.12, .2)))
        leaf(R.choice(leaves), c, s * R.uniform(.7, 1.3), (0, -.5, 1))


def canopy(x0, x1, y0, y1, zlow, n, s=.14, mats=('leaf', 'leaf', 'leaf2', 'leafd'), open_=lambda x: 0.0, thick=1.6):
    """머리 위 잎 덮개: 아래 끝이 물결처럼 오르내리고 끝에 잎이 성기다. open_(x) = 하늘이 열린 정도."""
    for _ in range(n):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1)
        o = open_(x)
        if R.random() < o:
            continue
        low = zlow + .45 * math.sin(x * .7 + y) + .3 * math.sin(x * 1.9 + 1) + .16 * math.sin(x * 4.3) + o * 2.5
        z = low + thick * R.random() ** 1.6 - (.35 if R.random() < .05 else 0)
        leaf(R.choice(mats), (x, y, z), s * R.uniform(.7, 1.35), (0, -.6, .8))


def shade_leaves(x0, x1, holes):
    """카메라에 안 보이는 높은 잎: 땅에 얼룩진 햇살을 만든다. holes = 해가 그대로 닿는 땅의 x."""
    d = Vector(SUN).normalized()
    for _ in range(int((x1 - x0) * 34)):
        gx, gy = R.uniform(x0, x1), R.uniform(-11, 3)                 # 이 잎의 그림자가 떨어지는 땅
        if any(abs(gx - c) < w * (1 + .12 * math.sin(gy * 3 + c)) and gy > -2.6 for c, w in holes) and R.random() < .93:
            continue
        t = R.uniform(10, 12) / -d.z
        p = Vector((gx, gy, 0)) - d * t
        s = R.uniform(.25, .6)
        a = R.uniform(0, 6.3)
        quad('hedge', [tuple(p + Vector((math.cos(a + 1.571 * i) * s, math.sin(a + 1.571 * i) * s * 1.3, 0))) for i in range(4)], hidden=True)


# ---------------------------------------------------------------- 덤불 벽
def hedge(es, seed):
    x0, x1 = es[0] - 2.1, es[-1] + 2.4
    hw = (.68, .62, .72)                                      # 입구마다 조금씩 다른 크기
    ht = (2.55, 2.4, 2.62)
    y0, y1 = .55, 1.9

    def top(x):
        e = k.smooth(x0 - .1, x0 + .9, x) * k.smooth(x1 + .1, x1 - .9, x)
        return (3.95 + .28 * math.sin(x * 1.3 + seed) + .16 * math.sin(x * 3.1)) * (.35 + .65 * math.sqrt(e))
    holes = [(c - w, c + w, -.1, h, .72) for c, w, h in zip(es, hw, ht)]
    n = 26
    for i in range(n):                                        # 속: 윗선을 따라 높이가 다른 기둥
        a, b = x0 + .25 + (x1 - x0 - .5) * i / n, x0 + .25 + (x1 - x0 - .5) * (i + 1) / n
        k.wall_holes('hedge', a, b, -.1, top((a + b) / 2) - .22, y0 + .2, y1, [(max(a, q[0]), min(b, q[1]), q[2], q[3] - .72 + .72 * math.sqrt(max(0, 1 - (((a + b) / 2 - (q[0] + q[1]) / 2) / ((q[1] - q[0]) / 2)) ** 2)), 0) for q in holes if q[0] < b and q[1] > a], .5)

    def inside(x, z, pad=0.0):
        for c, w, h in zip(es, hw, ht):
            u = (x - c) / (w + pad)
            if abs(u) < 1 and z < h - .72 + (.72 + pad) * math.sqrt(1 - u * u):
                return True
        return False
    for _ in range(int((x1 - x0) * 900)):                      # 앞면 잎
        x = R.uniform(x0, x1)
        z = top(x) * R.random() ** .92
        if inside(x, z):
            continue
        y = y0 + .16 * math.sin(x * 2.2 + z * 1.3 + seed) + .1 * math.sin(z * 3.7 + x) + R.uniform(-.1, .1) + .5 * max(0, z / top(x) - .72)
        hi = R.random() < .10 + .32 * k.smooth(.55, 1, z / top(x)) + (.35 if inside(x, z, .2) else 0)
        leaf('hleaf2' if hi else 'hleaf' if R.random() < .75 else 'leafd', (x, y, z), R.uniform(.07, .13), (0, -1, .5))
    for _ in range(int((x1 - x0) * 420)):                      # 윗면 잎
        x = R.uniform(x0, x1)
        leaf(R.choice(('hleaf', 'hleaf2', 'hleaf2')), (x, R.uniform(y0 + .1, y1 + .2), top(x) + R.gauss(-.05, .12)), R.uniform(.07, .13), (0, -.3, 1))
    for c, w, h in zip(es, hw, ht):
        for _ in range(1100):                                  # 굴 안쪽 벽
            t = R.uniform(-.25, math.pi + .25)
            y = R.uniform(y0, 3.9)
            q = w + R.uniform(-.02, .16)
            z = h - .72 + (.72 + R.uniform(-.02, .14)) * math.sin(t) if 0 < t < math.pi else R.uniform(0, h - .72)
            x = c + q * (math.cos(t) if 0 < t < math.pi else (1 if t < 0 else -1))
            if R.random() < .45:
                z = R.uniform(0, h - .72); x = c + q * R.choice((-1, 1))
            leaf('hedge' if y > 1.2 else R.choice(('leafd', 'hleaf')), (x, y, z), R.uniform(.08, .15), (c - x, -.4, h * .5 - z))
        quad('hedge', [(c - w * 1.3, 4.6, -.1), (c + w * 1.3, 4.6, -.1), (c + w * 1.3, 4.6, 3), (c - w * 1.3, 4.6, 3)])
        k.buf('glow').add([(c + w * .5 * math.cos(.2618 * i), 4.5, .62 + .62 * math.sin(.2618 * i)) for i in range(24)], [tuple(range(24))])   # 굴 저편의 빛
        for _ in range(150):                                   # 가장자리를 가리는 잎
            a = R.uniform(0, 6.283); q = R.gauss(1.0, .16)
            leaf(R.choice(('leafd', 'hleaf', 'leaf2')), (c + w * .5 * q * math.cos(a), 4.3, .62 + .62 * q * math.sin(a)), R.uniform(.06, .12), (0, -1, .3))
        for i in range(1500):                                  # 안으로 갈수록 좁아지는 잎 굴
            y = R.uniform(1.4, 4.4); t = k.smooth(1.4, 4.6, y)
            a = R.uniform(-.1, math.pi + .1); q = w * (1.02 - .55 * t) + R.uniform(-.03, .2)
            zc = (h - .72) * (1 - .3 * t); z = zc + (.72 - .3 * t + R.uniform(-.02, .15)) * math.sin(a) if R.random() < .5 else R.uniform(-.1, zc)
            x = c + q * (math.cos(a) if z > zc else R.choice((-1, 1)))
            leaf(R.choice(('leafd', 'hleaf', 'hedge')), (x, y, z), R.uniform(.08, .15), (c - x, -.6, .3))
        quad('mossg', [(c - 1, y0 - .1, .03), (c + 1, y0 - .1, .03), (c + 1, 4, .03), (c - 1, 4, .03)])
        for _ in range(9):                                     # 입구에 늘어진 덩굴
            x = c + R.uniform(-w, w) * .95
            zt = h - .72 + .72 * math.sqrt(max(0, 1 - ((x - c) / w) ** 2)) + .1
            ln = R.uniform(.15, .6)
            tube('barkd', [(x, y0 - .02, zt), (x + .03, y0 - .05, zt - ln)], .008, 4)
            for i in range(int(ln * 16)):
                leaf(R.choice(('hleaf2', 'hleaf')), (x + R.gauss(0, .035), y0 - .06, zt - ln * R.random()), R.uniform(.05, .08), (0, -1, .3))
        for _ in range(26):
            x = c + R.choice((-1, 1)) * R.uniform(w + .05, w + .5)
            tuft(x, y0 - .15, .0, 6, R.uniform(.2, .45), .08, ('grass', 'grass2', 'grass2'), .014)
    for _ in range(36):                                        # 작은 흰 꽃(고르게)
        x = R.uniform(x0 + .4, x1 - .4); z = R.uniform(.5, top(x) * .9)
        if not inside(x, z, .1):
            daisy(x, y0 - .18, z - .02, .02, .05)
    for _ in range(int((x1 - x0) * 9)):
        x = R.uniform(x0, x1)
        if not inside(x, .2, .15):
            tuft(x, y0 - .1, .0, 7, R.uniform(.2, .5), .1, ('grass', 'grass2', 'grass2'), .014)


def thicket():
    """막는 덤불 한 그루(Gate의 prop_thicket): 폭 200, 높이 560."""
    prof = lambda z: .82 * math.sqrt(max(0, 1 - max(0, (z - 2.4) / 2.9) ** 2)) * (.9 + .1 * math.sin(z * 2.2)) * (.86 + .14 * k.smooth(0, .7, z))
    for i in range(20):
        z = 5.1 * i / 20
        q = prof(z + .13) - .16
        if q > .05:
            ball('hedge', (1.0, .5, z + .1), (q, .3, .3), 12)
    for _ in range(4200):
        z = 5.35 * R.random()
        q = prof(z)
        x = 1.0 + q * R.uniform(-1, 1)
        y = .3 - .3 * math.sqrt(max(0, 1 - ((x - 1) / max(q, .01)) ** 2)) + R.uniform(-.08, .08)
        hi = R.random() < .12 + .3 * k.smooth(3, 5.2, z)
        leaf('hleaf2' if hi else 'hleaf' if R.random() < .75 else 'leafd', (x, y, z), R.uniform(.07, .13), (x - 1, -1, .5))
    for _ in range(14):
        tuft(1 + R.uniform(-.75, .75), .0, .0, 7, R.uniform(.2, .45), .08, ('grass', 'grass2', 'grass2'), .014)


def boulder(x, y):
    """이끼 바위(4-2 갈림길): 넓게 앉은 덩어리에 이끼와 작은 고사리."""
    vs, n, h = [], 44, 22
    a = R.uniform(0, 6)
    for i in range(h + 1):
        t = math.pi * i / h
        for j in range(n):
            u = 6.283 * j / n
            v = Vector((math.sin(t) * math.cos(u), math.sin(t) * math.sin(u), math.cos(t)))
            r = 1 + .1 * math.sin(v.x * 2.6 + a) + .07 * math.sin(v.y * 4 + v.z * 3 + a) + .035 * math.sin(v.x * 9 + v.z * 7)
            v = Vector([math.copysign(abs(e) ** .82, e) for e in v]) * r
            vs.append((x + v.x * 1.42, y + v.y * .72, .34 + v.z * (1.06 + .14 * math.sin(v.x * 1.7 + a))))
    k.buf('rock').add(vs, [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(h) for j in range(n)])
    for _ in range(1500):                                      # 등에 덮인 이끼(짧은 잎)
        p = Vector(vs[R.randrange(n * 2, n * 11)])
        q = p + Vector((R.gauss(0, .06), R.gauss(0, .04), R.uniform(-.01, .04)))
        if math.sin(q.x * 2.3 + a) + (q.z - .8) * 2.2 > .1:
            leaf('moss', tuple(q), R.uniform(.03, .06), (q.x - x, q.y - y, 1.2))
    for d, s in ((1.62, .46), (-1.7, .4), (2.15, .24)):
        k.rock('rock', (x + d, y - .3, .06), s, .7, 16)
    for d, z in ((-.35, 1.36), (.5, 1.3)):
        for i in range(5):
            frond(Vector((x + d, y - .1, z)), 1.25 * i + .4, .42, .8, 'fern')


# ---------------------------------------------------------------- 땅
def busy(x, pad=0.0):
    return any(es[0] - 2.4 - pad < x < es[-1] + 2.6 + pad for _, es in FORKS) or abs(x - CLEAR - .2) < 3.6 + pad or abs(x - BROOK) < 1.5 + pad


def ground():
    w = W / 100
    k.land('mossg', w, -13.4, 4.2, zf, .2)
    xs = [-.6 + .15 * i for i in range(int(w / .15) + 8)]      # 흙길
    vs, n = [], len(xs)
    for t in (0, .06, .14, .22, .3, .38, .46, .6, .8, .94, 1):
        for x in xs:
            y = (-1.72 + .16 * math.sin(x * 1.3) + .08 * math.sin(x * 4.1)) * (1 - t) + (.62 + .1 * math.sin(x * 1.1 + 2)) * t
            vs.append((x, y, zf(x, y) + (.02 if .05 < t < .95 else -.03)))
    k.buf('soil').add(vs, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(10) for i in range(n - 1)])
    ferns = [k.mesh(f'f{i}', lambda: fern(1.0), 11 + i) for i in range(4)] + [k.mesh('fd', lambda: fern(1.0, ('fern', 'leafd', 'fern')), 21)]
    for i, (x, y, r) in enumerate(TRUNKS):
        at = bole(x, y, zf(x, y), r, 9.6, seed=i + 1, roots=5 + i % 3, lean=(-1) ** i * .5)
        zb = zf(x, y)
        if i % 2 == 0 and zb < .6:
            k.ivy(x + r * .2, y - r * 1.02, 4.6, 280, .19, 'ivy', 'barkd')
        else:
            shelf(at(1.8) - r * .86, y - r * .45, zb + 1.7, .9); shelf(at(2.7) + r * .7, y - r * .5, zb + 2.6, .7)
        for s in (-1, 1):
            branch((at(7) + s * r * .2, y - .2, 6.9 + .3 * s), (x + s * R.uniform(2.0, 3.2), y - .7, 7.4 + R.uniform(-.2, .6)), .1, 230, s=.1)
        for _ in range(5):
            q = x + R.choice((-1, 1)) * R.uniform(r * 1.5, r * 2.6)
            k.place_tree(R.choice(ferns), q, y - R.uniform(-.3, .5), zf(q, y), R.uniform(.45, .8))
    for f, es in FORKS:
        hedge(es, f)
        boulder(f, 1.35)
        for d in (-1.75, 1.8, -.9):
            k.place_tree(R.choice(ferns), f + d, .95, zf(f, .9), R.uniform(.45, .65))
    clearing()
    stone_bridge()
    root_steps()
    things(ferns)
    # 길 뒤 풀숲
    x = -.4
    while x < w:
        if not busy(x, .3):
            y = R.uniform(1.0, 2.9)
            k.place_tree(R.choice(ferns), x, y, zf(x, y) - .02, R.uniform(.5, 1.05))
            if R.random() < .16:
                k.rock('rock', (x + .4, y - .3, zf(x, y)), R.uniform(.16, .42), .7)
        x += R.uniform(.22, .6)
    for _ in range(int(w * 26)):
        x, y = R.uniform(-.4, w), R.uniform(.55, 1.6)
        if not busy(x) or abs(x - CLEAR) < 3.4:
            tuft(x, y, zf(x, y) - .02, R.randint(4, 8), R.uniform(.12, .36), .1, ('grass', 'grass2', 'grass2'), .014)
    # 길 앞: 고사리·블루벨·이끼 돌. 아래로 갈수록 가깝다. 하윤 발을 가리지 않는 높이(room)
    for _ in range(int(w * 6.6)):
        x, y = R.uniform(-.6, w), -1.6 - 9.4 * R.random()
        room = (k.screen_y(y, zf(x, y)) - low(x, 836)) / 97 if y < -1.95 else 0
        c = math.sin(x * .9 + y * .8) + .6 * math.sin(x * 2.2 - y)
        if room < .22 or brook(x, y) > .12:
            continue
        if c > .25:
            k.place_tree(R.choice(ferns), x, y, zf(x, y) - .02, min(R.uniform(.5, 1.05), room * 1.5))
        elif c < -.35:
            for _ in range(R.randint(3, 7)):
                px, py = x + R.gauss(0, .3), y + R.gauss(0, .25)
                bell(px, py, zf(px, py), min(R.uniform(.3, .55), room))
        elif R.random() < .12:
            k.rock('rock', (x, y, zf(x, y)), min(R.uniform(.12, .4), room), .6)
    for _ in range(int(w * 62)):
        x, y = R.uniform(-.6, w), R.uniform(-11.6, -1.6)
        if math.sin(x * 1.3 + y * 1.1) > -.5 and brook(x, y) < .2:
            tuft(x, y, zf(x, y) - .02, R.randint(4, 7), R.uniform(.08, .24), .12, ('grass', 'grass2', 'grass2'), .014)
    for _ in range(int(w * 30)):                               # 낙엽
        x, y = R.uniform(-.5, w), R.gauss(-.5, .6) if R.random() < .55 else R.uniform(-11, 1.4)
        leaf(R.choice(('litter1', 'litter2', 'leaf2')), (x, y, zf(x, y) + .035), R.uniform(.05, .09), (0, 0, 1))
    for _ in range(int(w * 5)):
        x, y, s = R.uniform(-.4, w), R.gauss(-.5, .6), R.uniform(.015, .05)
        ball('rock', (x, y, zf(x, y) + .02), (s * 1.4, s, s * .7), 6)
    for _ in range(int(w / 3.4)):                              # 길을 건너는 뿌리
        x, d = R.uniform(0, w), R.uniform(-1.2, 1.2)
        tube('barkm', [(x + d * t + .08 * math.sin(t * 9), .95 - 2.2 * t, zf(x + d * t, .95 - 2.2 * t) + .035 - .07 * t ** 3) for t in [i / 7 for i in range(8)]], [.075, .07, .065, .055, .045, .035, .025, .012], 7)
    # 머리 위 가까운 잎
    gap = lambda x: max(k.smooth(4.5, .5, x) * .8, math.exp(-((x - CLEAR) / 3.4) ** 4), .55 * k.smooth(86, 94, x))
    canopy(-.5, w + .5, -.4, 1.4, 7.55, int(w * 330), .095, ('leaf', 'leafd', 'leaf2', 'leafd'), gap, 1.5)
    for x in (2.6, 10.0, 17.5, 21.0, 27.4, 33.2, 43.8, 48.2, 58.4, 68.2, 76.0, 84.2, 91.0):      # 늘어진 덩굴
        for _ in range(3):
            px, ln = x + R.uniform(-.5, .5), R.uniform(.5, 1.7)
            z = 7.9
            tube('barkd', [(px, .4, z), (px + .05, .4, z - ln * .6), (px + .02, .4, z - ln)], .01, 4)
            for _ in range(int(ln * 12)):
                leaf(R.choice(('leaf', 'leaf2')), (px + R.gauss(0, .05), .38, z - ln * R.random()), R.uniform(.05, .09), (0, -1, .3))
    shade_leaves(-6, w + 14, [(s / 100, .62) for s in SHAFTS if not busy(s / 100)] + [(CLEAR, 2.6)])


def stone_bridge():
    """개울을 건너는 이끼 낀 작은 돌다리와 물길."""
    x0, x1 = BROOK - 1.75, BROOK + 1.75
    ya, yb = -1.35, .95
    zt = lambda x: hz(x) + .02
    rise = lambda x: hz(BROOK) - .42 - 1.15 * (1 - math.sqrt(max(0, 1 - ((x - BROOK) / 1.12) ** 2))) if abs(x - BROOK) < 1.12 else -9
    for yy in (ya, yb):                                        # 옆면: 홍예 구멍만 남기고 돌로 쌓는다
        if yy > 0:
            continue
        z = hz(BROOK) - 2.2
        while z < hz(BROOK) + .02:
            h = R.uniform(.17, .24)
            x = x0 + R.uniform(-.3, 0)
            while x < x1:
                w = R.uniform(.24, .46)
                cx = x + w / 2
                if z + h < zt(cx) + .06 and not (abs(cx - BROOK) < 1.2 and z < rise(cx) + .18):
                    k.box('rock', x + .012, x + w - .012, yy - .1 - R.uniform(0, .04), yy + .3, z + .01, z + h - .01, .035, .01)
                x += w
            z += h
        for i in range(13):                                    # 홍예돌
            t = math.pi * (i + .5) / 13
            cx, cz = BROOK + 1.2 * math.cos(t), hz(BROOK) - 1.57 + 1.24 * math.sin(t)
            k.box('rock', cx - .14, cx + .14, yy - .2, yy + .3, cz - .11, cz + .11, .03, .008, ((cx, yy, cz), Euler((0, -t + math.pi / 2, 0))))
    quad('hedge', [(x0, .4, hz(BROOK) - 2.4), (x1, .4, hz(BROOK) - 2.4), (x1, .4, hz(BROOK) - .35), (x0, .4, hz(BROOK) - .35)])
    x = x0 - .1                                                # 윗돌: 앞 가장자리에 낮은 턱
    while x < x1 + .1:
        w = R.uniform(.34, .56)
        k.box('rock', x + .012, x + w - .012, ya - .12, ya + .26, zt(x + w / 2) - .1, zt(x + w / 2) + R.uniform(.07, .13), .05, .015)
        x += w
    x = x0 - .15                                               # 다리 위: 닳은 판돌과 뒤 턱
    while x < x1 + .15:
        w = R.uniform(.38, .6)
        y = ya + .26
        while y < yb:
            d = R.uniform(.45, .8)
            z = zt(x + w / 2)
            box_ = (x + .01, x + w - .01, y + .01, min(y + d, yb) - .01)
            k.box('path', *box_, z - .22, z + R.uniform(-.01, .012), .03, .008)
            y += d
        k.box('rock', x + .012, x + w - .012, yb, yb + .32, zt(x + w / 2) - .5, zt(x + w / 2) + R.uniform(.24, .34), .06, .02)
        x += w
    for _ in range(300):
        x = R.uniform(x0, x1)
        leaf('moss', (x, yb + R.uniform(-.03, .3), zt(x) + .32 + R.uniform(-.08, .04)), R.uniform(.03, .06), (0, -.4, 1))
    for _ in range(420):                                       # 이끼
        x = R.uniform(x0, x1)
        leaf('moss', (x, ya - .13 + R.uniform(0, .3), zt(x) + .1 + R.uniform(-.06, .04)), R.uniform(.03, .06), (0, -.4, 1))
    for _ in range(260):
        x, z = R.uniform(x0, x1), hz(BROOK) - 2.0 * R.random() ** .7
        if not (abs(x - BROOK) < 1.2 and z < rise(x) + .1):
            leaf(R.choice(('ivy', 'moss', 'leaf')), (x, ya - .17, z), R.uniform(.04, .08), (0, -1, .5))
    # 물: 다리 밑에서 나와 돌턱을 내려와 화면 아래로
    n = 46
    rows = []
    for i in range(n + 1):
        y = .3 - 11.5 * i / n
        c = BROOK + .5 * math.sin(y * .55 + .4) * k.smooth(-1.4, -4, y)
        w = .62 + .05 * max(0, -y - 1.5)
        z = zf(c, y) + .1 + .035 * math.sin(y * 5)
        rows.append([(c - w, y, z), (c - w * .4, y, z + .02), (c + w * .4, y, z + .02), (c + w, y, z)])
    k.buf('pool').add([v for q in rows for v in q], [(i * 4 + j, i * 4 + j + 1, (i + 1) * 4 + j + 1, (i + 1) * 4 + j) for i in range(n) for j in range(3)][::1])
    for _ in range(120):
        y = R.uniform(-10.5, -1.7)
        c = BROOK + .5 * math.sin(y * .55 + .4) * k.smooth(-1.4, -4, y)
        w = .75 + .05 * max(0, -y - 1.5)
        x = c + R.choice((-1, 1, -1, 1, R.uniform(-.8, .8))) * w * R.uniform(.9, 1.25)
        k.rock('rock', (x, y, zf(x, y) + .04), R.uniform(.09, .3), .7, 12)


def root_steps():
    """뿌리가 계단이 된 오르막."""
    x = 69.2
    while x < 74.6:
        z = hz(x)
        d = R.uniform(-.2, .2)
        tube('barkm', [(x + d + .08 * math.sin(t * 7), 1.0 - 2.9 * t, zf(x, 1.0 - 2.9 * t) + .06 - .1 * abs(t - .4) ** 2) for t in [i / 8 for i in range(9)]], [.05, .08, .1, .11, .105, .1, .085, .06, .03], 9)
        x += R.uniform(.42, .56)
    for a in (2.0, 3.6, 5.2, 7.2, 9.4):                         # 들머리 언덕의 굵은 뿌리
        tube('barkm', [(a + .5 * t, 1.2 - 2.8 * t, zf(a + .5 * t, 1.2 - 2.8 * t) + .05) for t in [i / 7 for i in range(8)]], [.12, .11, .1, .085, .07, .05, .035, .015], 8)


def clearing():
    for _ in range(760):
        x, y = R.gauss(CLEAR, 2.0), R.choice((R.uniform(.55, 2.6), R.uniform(.55, 2.6), R.uniform(-3.6, -1.7)))
        if abs(x - CLEAR) < 4:
            daisy(x, y, zf(x, y), R.uniform(.12, .34) if y > 0 else R.uniform(.06, .16), R.uniform(.05, .075))
    for _ in range(420):
        x, y = R.gauss(CLEAR, 2.3), R.uniform(.7, 3.4)
        tuft(x, y, zf(x, y) - .02, R.randint(6, 10), R.uniform(.2, .55), .12, ('grass', 'grass', 'grass2'), .014)
    for d in (-3.3, 3.4, 4.0, -3.9):
        k.rock('rock', (CLEAR + d, 1.9, .1), R.uniform(.3, .6), .75, 14)


def things(ferns):
    # 그루터기
    x, y = 19.6, 1.05
    bole(x, y, 0, .42, .72, 'barkm', 'barkm', 5, 6, n=28, step=.12)
    tube('cut', [(x, y, .56), (x, y, .63)], [.47, .455], 28)
    for r in (.1, .2, .3, .39):
        ring('ringd', (x + .02, y, .632), r, .007, 'z', 30, 4)
    mushrooms(20.25, .85, 3, .22, 'capo')
    for mx, n, s, m in ((18.9, 5, .36, 'capr'), (23.4, 4, .3, 'capo'), (26.2, 5, .34, 'capr'), (71.2, 4, .32, 'capr'), (75.2, 4, .28, 'capo'), (85.4, 5, .34, 'capr'), (9.2, 4, .26, 'capo'), (91.4, 4, .3, 'capr')):
        mushrooms(mx, .82, n, s, m)
    # 쓰러진 통나무
    x, y = 21.8, 1.75
    pts = [(x - 2.4, y + .1, .32), (x - .8, y, .34), (x + .8, y - .05, .33), (x + 2.1, y - .12, .3)]
    tube('barkm', pts, [.3, .34, .33, .3], 16)
    d = (Vector(pts[3]) - Vector(pts[2])).normalized()
    tube('cut', [tuple(Vector(pts[3]) - d * .02), tuple(Vector(pts[3]) + d * .02)], .275, 22)
    for r in (.09, .17, .24):
        c = Vector(pts[3]) + d * .025
        e1 = d.cross(Vector((0, 0, 1))).normalized(); e2 = d.cross(e1)
        tube('ringd', [tuple(c + (e1 * math.cos(t) + e2 * math.sin(t)) * r) for t in [6.283 * i / 24 for i in range(25)]], .007, 4)
    tube('barkm', [(x - 1.2, y - .1, .5), (x - 1.4, y - .3, .95), (x - 1.7, y - .35, 1.2)], [.09, .06, .03], 7)
    shelf(x - .3, y - .3, .3, .8); shelf(x + .9, y - .32, .24, .7)
    for q in (-2.8, -1.8, .2, 1.5, 2.6):
        k.place_tree(R.choice(ferns), x + q, y + .5, zf(x, y), R.uniform(.5, .8))
    # 거미줄: 고사리 줄기 둘 사이
    cx, cy = 24.7, .8
    cz = k.z_at(690, cy)
    for s, h in ((-.7, 1.95), (.68, 1.75)):
        tube('fern', [(cx + s * 1.05, cy, 0), (cx + s, cy, h * .6), (cx + s * .9, cy, h)], [.02, .016, .008], 5)
        frond(Vector((cx + s * .9, cy, h)), 3.4 if s > 0 else -.3, .5, .2, 'fern2')
    for i in range(11):
        a = .571 * i + .2
        tube('silk', [(cx, cy, cz), (cx + math.cos(a) * .66, cy, cz + math.sin(a) * .58)], .0028, 3)
    tube('silk', [(cx + math.cos(t) * (.05 + t * .043), cy, cz + math.sin(t) * (.045 + t * .037)) for t in [i * .19 for i in range(72)]], .0026, 3)
    # 웅덩이
    c = (91.0, -.95)
    quad('pool', [(c[0] - 1.6, c[1] - .55, -.035), (c[0] + 1.6, c[1] - .55, -.035), (c[0] + 1.6, c[1] + .55, -.035), (c[0] - 1.6, c[1] + .55, -.035)])
    for _ in range(18):
        a = R.uniform(0, 6.3)
        px, py = c[0] + 1.3 * math.cos(a), c[1] + .38 * math.sin(a)
        ball('rock', (px, py, zf(px, py) + .03), (R.uniform(.03, .07), .04, .03), 7)
    for d, e in ((-.5, .1), (.3, -.12), (.75, .08)):
        leaf('litter1', (c[0] + d, c[1] + e, -.028), .08, (0, 0, 9))


# ---------------------------------------------------------------- 뒤 숲
def forest_row(w, base, y1, sizes, count, gap, leaves, s, low, fernn, firs=0, seed=0):
    """줄기 숲 한 겹. sizes = 굵기, count = 100px당 줄기 수, gap(x) = 비우는 정도."""
    b = k.z_at(base)
    f = lambda x, y: b + .1 * y + .08 * k.wave(x, (1, .7, seed), (.6, 1.6, 1))
    k.land('mossg', w, 0, y1, f, .3)
    x = R.uniform(-.3, .4)
    while x < w:
        if R.random() > gap(x):
            y, r = R.uniform(.5, y1 - .4), R.uniform(*sizes)
            at = bole(x, y, f(x, y) - .1, r, 10.8 - b, 'bark', 'barkm', R.uniform(0, 9), 0, R.uniform(-1.4, 1.4), 16, .5)
            for _ in range(R.randint(0, 3)):                    # 부러진 가지와 잎 가지
                t, d = R.uniform(3.4, 6.6), R.choice((-1, 1))
                p = (at(t), y - r * .3, f(x, y) + t)
                if leaves and R.random() < .6:
                    branch(p, (p[0] + d * R.uniform(.9, 1.9), y - .3, p[2] + R.uniform(.1, .8)), r * .3, 46, ('leaf', 'leaf2', 'leafd'), s * .9)
                else:
                    tube('barkd', [p, (p[0] + d * r * 2, y - r * .5, p[2] + r * .9)], [r * .26, r * .12], 6)
        x += R.uniform(.35, 1.75) / count
    bush = k.tree_mesh('b', 1.0, k.BUSH, 260, s, ('leafd', 'leaf'), trunk=.02, seed=7)
    fr = [k.mesh(f'r{i}', lambda: fern(1.0), 31 + i) for i in range(2)]
    for _ in range(fernn):
        x, y = R.uniform(-.3, w), R.uniform(0, y1)
        k.place_tree(R.choice(fr + [bush]) if R.random() < .8 else bush, x, y, f(x, y) - .05, R.uniform(.45, .95))
    if firs:
        fir = [k.fir_mesh('fir' + str(i), 3.0, seed=i + 2) for i in range(2)]
        for _ in range(firs):
            x = R.uniform(0, w)
            if gap(x) < .5:
                k.place_tree(R.choice(fir), x, R.uniform(.6, y1), b, R.uniform(.5, 1.15))
    if leaves:
        canopy(-.4, w + .4, .4, y1, low, leaves, s * 1.5, open_=gap, thick=2.2)
    return f


def opening(sc, left=True):
    """이 층에서 하늘이 열린 정도: 빈터와 숲 입구·끝."""
    at = lambda x: ((x * 100 - 960) / sc + 960) / 100
    return lambda x: max(.9 * math.exp(-((at(x) - CLEAR) / (4.2 / sc ** .5)) ** 4), .75 * k.smooth(4 / sc, -4, at(x)), .5 * k.smooth(86, 97, at(x)))


def near():
    forest_row(81, 772, 2.6, (.17, .4), .42, opening(.8), 15000, .07, 6.9, 420, 0, 1)


def mid():
    forest_row(65.6, 744, 3.0, (.11, .28), .8, opening(.6), 11000, .065, 6.6, 360, 14, 2)


def hills():
    forest_row(54, 716, 3.0, (.08, .19), 1.25, opening(.45), 7000, .06, 6.5, 280, 46, 3)


def far():
    forest_row(42.5, 690, 3.0, (.07, .16), 2.3, opening(.3), 0, .1, 6.6, 160, 70, 4)


# ---------------------------------------------------------------- 빛과 작업 목록
SUN = (-.62, -.42, -.80)                                       # 오른쪽 위 뒤에서


def light(kind):
    k.sun(SUN, 11 if kind != 'row' else 7.5, (1, .74, .40), .02)
    k.sun((.3, 1, -.6), .5, (.55, .86, .9), 1.4)              # 앞에서 도는 청록 빛
    k.sky_up([(-1, (34, 66, 70)), (-.05, (76, 116, 112)), (.05, (226, 204, 160)), (.3, (138, 172, 164)), (1, (78, 128, 140))], .72)


JOBS = {
    'ground': dict(width=W, build=ground, tiles=2, mask=('pool',), parts=[('wood', 0, 1920), ('wood', 1920, 3840), ('wood', 3840, 5760), ('wood', 5760, 7680), ('wood', 7680, W)]),
    'near': dict(width=8080, build=near, parts=[('row', 0, 2700), ('row', 2700, 5400), ('row', 5400, 8080)], lines=.7),
    'mid': dict(width=6544, build=mid, parts=[('row', 0, 3272), ('row', 3272, 6544)], lines=.6),
    'hills': dict(width=5392, build=hills, parts=[('row', 0, 2696), ('row', 2696, 5392)], lines=.45),
    'far': dict(width=4240, build=far, parts=[('row', 0, 4240)], lines=.3),
    'thicket': dict(width=200, build=thicket, parts=[('wood', 0, 200)], sprite=('prop_thicket', 250, 810)),
}
TEAL, GOLD, LIGHT = (112, 164, 162), (238, 210, 146), (255, 230, 168)


def finish(layer, img, P, s, mask):
    import numpy as np
    x, y = P.grid(img, s)
    if layer == 'thicket':
        img = P.tint(img, (20, 40, 40), .3 * P.ramp(y, 640, 830))
        edge = 801 + 6 * np.sin(x * .19) + 4 * np.sin(x * .53 + 1)     # 밑동이 자로 자른 듯하지 않게
        return P.fade(img, 1 - P.ramp(y, edge - 5, edge + 5))
    sc = {'ground': 1.0, 'near': .8, 'mid': .6, 'hills': .45, 'far': .3}[layer]
    at = lambda wx: (wx - 960) * sc + 960
    fog = {'ground': 0, 'near': .12, 'mid': .3, 'hills': .5, 'far': .68}[layer]
    slope = -.62 / .80 * .98                                    # 빛줄기 기울기(화면): 오른쪽 위에서 왼쪽 아래로

    def shafts(xs, foot, w0, w1, top=-60):
        out = np.zeros_like(x)
        for i, c in enumerate(xs):
            t = np.clip((foot - y) / (foot - top), 0, 1)         # 0 = 땅, 1 = 위
            cx = c - (foot - y) * slope
            w = w1 + (w0 - w1) * t
            edge = np.exp(-np.abs((x - cx) / w) ** 3)
            out = np.maximum(out, edge * (.35 + .65 * t) * P.ramp(y, foot + 26, foot - 60) * (.72 + .28 * math.sin(i * 2.3)))
        return out
    if fog:
        img = P.tint(img, TEAL, np.full_like(x, fog))
        base = {'near': 772, 'mid': 744, 'hills': 716, 'far': 690}[layer]
        img = P.tint(img, GOLD, fog * .9 * P.ramp(y, base - 430, base - 20) + .06)
        g = np.exp(-((x - at(6200)) / (900 * sc + 300)) ** 2)
        img = P.tint(img, LIGHT, g * fog * .7)
        end = P.ramp(x, at(8200), at(9500))
        img = P.tint(img, (196, 212, 220), end * (.12 + fog * .4))
        ys = [at(q) for q in (1500, 2400, 3300, 4400, 5200, 6100, 6900, 7900, 8700)]
        img = P.mist(img, LIGHT, lambda *_: shafts(ys, base, 34, 120) * (.2 + .16 * fog), 5 + base, (160, 500), .3, scale=s)
        return P.mist(img, GOLD if layer != 'near' else (226, 218, 176), lambda x, y: np.exp(-((y - base + 26) / 34) ** 2) * (.3 + .3 * fog), base, (700, 60), .85, scale=s)
    img = P.tint(img, (150, 176, 160), mask * .25)
    for _, es in FORKS:                                         # 굴 저편에서 새는 빛
        for c, a in zip(es, (.62, .54, .66)):
            img = P.halo(img, c * 100, 650, 120, (244, 214, 146), a * .42, s)
    for c in SHAFTS:                                            # 빛줄기는 그 자리 땅까지
        if not 5900 < c < 6500:
            foot = 822 - 97 * hz(c / 100)
            img = P.mist(img, LIGHT, lambda *_, c=c, foot=foot: shafts([c], foot, 30, 105) * .3, 3, (120, 420), .3, scale=s)
    img = P.mist(img, LIGHT, lambda *_: shafts([6120], 826, 210, 330) * .34, 4, (220, 420), .3, scale=s)
    img = P.mist(img, (214, 224, 218), lambda x, y: P.ramp(x, 7900, 9300) * np.exp(-((y - 770) / 60) ** 2) * .42, 6, (600, 90), .9, scale=s)
    img = P.tint(img, (14, 34, 38), .5 * P.ramp(y, 900, 1090))
    return P.tint(img, (20, 44, 46), .34 * P.ramp(y, 150, -40))
