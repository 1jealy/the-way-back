"""금빛 들판(2-1~2-6). 늦은 오후, 해는 오른쪽 낮은 곳 — 모든 것이 역광이고 그림자는 왼쪽 앞으로 길다.

땅(#167): PATH가 씬의 terrain과 같은 선 — 풍차 언덕(x 2350~3250)에 올랐다가 미끄러져 내려온다. 큰 풍차 날개 축 (3010, 178)은 씬이 돌린다.
자리(장소 씬과 같게): 이정표 고리 (1362, 612), 허수아비 목도리 (4416, 562), 지도 덤불 5000·5900·6800, 정류장 가운데 9309(벤치 윗면 y 696),
시간표 판 9174, 우유통 9660. 구릉 층: 풍차 축 (3945, 439), 농가 굴뚝 (2164, 513)·(4279, 536).
길 둘레의 키 큰 들풀은 게임(GrassField)이 그린다 — 여기는 바탕 풀과 물건만.
"""
import math

from mathutils import Euler, Vector

import kit as k
import station as st
from kit import R, ball, box, disc, leaf, prism, quad, ring, tube, tuft

W = 11536
OAKB = [(0, 0, .74, .21), (-.29, .05, .64, .19), (.31, -.04, .65, .19), (-.14, -.08, .84, .17), (.16, .06, .86, .16), (-.5, 0, .53, .15), (.52, .02, .54, .15),
        (0, -.14, .6, .17), (-.4, -.06, .74, .13), (.43, -.02, .75, .13), (.24, -.1, .5, .11)]      # 언덕 위 넓게 퍼진 참나무
POLES = (6.5, 20.0, 40.6, 64.2, 79.0)
STOP = 93.09
SUNX = 118.0
PATH = [(-1, 810), (14.0, 810), (15.5, 790), (22.0, 600), (23.5, 565), (25.0, 560), (32.4, 560), (33.2, 580), (39.0, 796), (39.9, 810), (130, 810)]
MILL = (30.1, 3.1)                                              # 큰 풍차


def setup():
    st.materials()
    st.mats_field()
    m = k.mat
    m('soil', (164, 112, 72), (208, 154, 100), 2.2, bump=.5, line=.1)
    m('land', (150, 122, 58), (206, 168, 86), 1.3, bump=.6, line=.06, patch=((116, 124, 62), .7, .52))
    m('gold', (194, 148, 62), (240, 198, 104), 1.2, line=.12, thin=.45)
    m('gold2', (152, 130, 62), (200, 172, 88), 1.4, line=.12, thin=.4)
    m('green1', (88, 122, 60), (142, 164, 82), 1.4, line=.12, thin=.4)
    m('ear', (222, 176, 96), (248, 214, 138), 2, line=.12, thin=.5)
    m('straw', (190, 144, 74), (236, 192, 112), 9, (1, 1, 1), bump=.9, line=.35)
    m('strawd', (150, 106, 56), (192, 144, 80), 9, bump=.8, line=.3)
    m('poppy', (206, 52, 40), (240, 96, 66), 2, line=.25, thin=.5)
    m('corn', (84, 100, 190), (130, 140, 224), 2, line=.25, thin=.4)
    m('oleaf', (104, 120, 52), (164, 162, 72), 2, line=.16, thin=.5)
    m('oleaf3', (128, 134, 56), (186, 176, 82), 2, line=.16, thin=.5)
    m('oleaf2', (190, 150, 64), (232, 190, 96), 2, line=.16, thin=.55)
    m('grey', (112, 88, 76), (160, 128, 104), 3, (5, 5, .5), bump=.4, line=.7)
    m('tile', (150, 66, 48), (204, 104, 72), 5, bump=.2, line=.4, vary=.24, patch=((128, 108, 70), .9, .66))
    m('cloth', (74, 86, 116), (108, 118, 146), 3, bump=.3, line=.6, patch=((132, 84, 66), 2.6, .66))
    m('sack', (196, 158, 112), (228, 194, 146), 5, bump=.3, line=.6)
    m('shade2', (56, 38, 40), (74, 52, 50), 3, line=.3)
    m('ink', (52, 42, 44), (66, 54, 54), 3, line=0)
    m('redink', (158, 62, 52), (176, 76, 62), 3, line=0)
    m('sail', (190, 160, 130), (226, 196, 160), 3, line=.4)


# ---------------------------------------------------------------- 땅과 풀
def blades(x, y):
    """그 자리 풀 색: 초록이 도는 데와 금빛인 데가 얼룩으로 번갈아 온다."""
    g = math.sin(x * .31 + 1.2 * math.sin(y * .5)) + .7 * math.sin(x * .83 + y * .9 + 2)
    return ('green1', 'green1', 'gold2', 'gold') if g > .75 else ('gold', 'gold2', 'green1') if g > .1 else ('gold', 'gold', 'gold2')


def hz(x):
    """길의 높이."""
    for (a, p), (b, q) in zip(PATH, PATH[1:]):
        if x <= b:
            t = (x - a) / (b - a)
            return (810 - p - (q - p) * t) / 100 / k.CS
    return 0.0


def low(x, v):
    """평지의 화면 y v를 그 자리 언덕 높이에 맞춘다."""
    return v - 100 * k.CS * hz(x)


def zf(x, y):
    return hz(x) * k.smooth(-10.5, -.9, y) * (1 - .12 * k.smooth(1.5, 3.6, y)) + .02 * math.sin(x * 2.1 + y) + .16 * k.smooth(.8, 3.0, y) * (1 + .5 * math.sin(x * .7)) + k.smooth(-.9, -2.4, y) * (.1 + .08 * math.sin(x * .8) + .05 * math.sin(y * 2 + x))


def poppy(x, y, z, h, m='poppy', s=.07):
    ln = R.uniform(-.25, .1) * h
    c = Vector((x + ln, y, z + h))
    tube('green1', [(x, y, z), (x + ln * .4, y, z + h * .6), tuple(c)], .008, 4)
    n = 5 if m == 'poppy' else 8
    for i in range(n):
        a = 6.283 * i / n + R.uniform(-.2, .2)
        d, w = Vector((math.cos(a), math.sin(a) * .7 - .25, .5)), Vector((-math.sin(a), math.cos(a), 0))
        k.buf(m).add([tuple(c), tuple(c + (d * .7 + w * .55) * s), tuple(c + d * 1.1 * s), tuple(c + (d * .7 - w * .55) * s)], [(0, 1, 2, 3)])
    ball('ink' if m == 'poppy' else m, tuple(c + Vector((0, -.01, .02))), s * .22, 6)


def flowers(x, y, n, sp, m, h=(.25, .5), z=zf):
    for _ in range(n):
        px, py = x + R.gauss(0, sp), y + R.gauss(0, sp * .5)
        poppy(px, py, z(px, py), R.uniform(*h), m, R.uniform(.05, .08) if m == 'poppy' else .045)


def wheat(x, y, z, h):
    """이삭 달린 들풀."""
    ln = -R.uniform(.05, .3) * h
    tube('gold', [(x, y, z), (x + ln * .3, y, z + h * .6), (x + ln, y, z + h)], [.008, .007, .005], 3)
    tube('ear', [(x + ln * .9, y, z + h * .94), (x + ln * 1.15, y, z + h * 1.06), (x + ln * 1.6, y, z + h * 1.2)], [.012, .024, .006], 5)


def pole(x, y, h=5.9, r=.1, base=None):
    """전봇대. 전선이 걸리는 두 점을 돌려준다."""
    b = zf(x, y) if base is None else base
    s = h / 5.9
    tube('grey', [(x, y, b - .2), (x + .01, y, b + h * .5), (x, y, b + h)], [r, r * .88, r * .72], 12)
    out = []
    for z, w in ((h - .42 * s, .86 * s), (h - .95 * s, .62 * s)):
        box('grey', x - w, x + w, y - r - .06 * s, y - r * .6, b + z - .055 * s, b + z + .055 * s, .01, .005)
        for q in (-1, -.45, .45, 1):
            tube('white', [(x + q * w * .92, y - r, b + z + .05 * s), (x + q * w * .92, y - r, b + z + .1 * s), (x + q * w * .92, y - r, b + z + .2 * s)], [.02 * s, .045 * s, .03 * s], 8)
        for q in (-1, 1):
            out.append((x + q * w * .92, y - r, b + z + .19 * s))
            tube('iron', [(x + q * w * .6, y - r, b + z), (x, y - r, b + z - .34 * s)], .014 * s, 4)
    return out


def wire(p, q, sag, r=.011):
    p, q = Vector(p), Vector(q)
    tube('iron', [tuple(p.lerp(q, t) - Vector((0, 0, sag * 4 * t * (1 - t)))) for t in [i / 22 for i in range(23)]], r, 4)


def fence(x0, x1, y, z=zf, gap=()):
    """낡은 나무 울타리."""
    x, prev = x0, None
    while x < x1:
        if any(a < x < b for a, b in gap):
            prev = None
            x += 1.3
            continue
        g = z(x, y)
        h = R.uniform(.88, 1.04)
        ln = R.uniform(-.08, .08)
        box('grey', x - .055, x + .055, y - .05, y + .05, g - .1, g + h, .015, .01, ((x, y, g), Euler((0, ln, 0))))
        if prev:
            for t in (.42, .78):
                k.beam('grey', (prev[0] - .08, y - .07, prev[1] + t + R.uniform(-.04, .04)), (x + .08, y - .07, g + t + R.uniform(-.04, .04)), .085, .035, .008, .006)
        prev = (x, g)
        x += R.uniform(1.15, 1.45)


def bale(x, y, z, r=.62, w=.95, rot=.5):
    """둥근 짚단: 옆면에 소용돌이."""
    d = Vector((math.cos(rot), math.sin(rot), 0)); e = Vector((-d.y, d.x, 0)); up = Vector((0, 0, 1))
    c = Vector((x, y, z + r * .97))
    n = 40
    at = lambda t, a, q: tuple(c + d * t + (e * math.cos(a) + up * math.sin(a)) * q)
    vs = []
    for t in (-w / 2, -w / 2 + .05, 0, w / 2 - .05, w / 2):
        q = r * (.95 if abs(t) > w / 2 - .01 else 1)
        vs += [at(t, 6.283 * i / n, q * (1 + .012 * math.sin(i * 5 + t * 9))) for i in range(n)]
    k.buf('straw').add(vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(4 * n, 5 * n))])
    for s in (-1, 1):
        tube('strawd', [at(s * (w / 2 + .006), .35 * i, r * .93 * (1 - i / 62)) for i in range(60)], .016, 4)
    for t in (-.22, 0, .22):
        tube('strawd', [at(t * w * 1.4, 6.283 * i / 30, r * 1.012) for i in range(31)], .012, 4)
    for _ in range(90):
        a = R.uniform(0, 6.3)
        p = Vector(at(R.uniform(-w / 2, w / 2), a, r))
        o = (e * math.cos(a) + up * math.sin(a)) * .1 + Vector((R.uniform(-.1, .1), R.uniform(-.1, .1), R.uniform(-.05, .05)))
        k.buf('straw').add([tuple(p), tuple(p + d * .014), tuple(p + o)], [(0, 1, 2)])


def haystack(x, y, z, s=1.0):
    prof = [(0, .95), (.25, 1.02), (.7, .98), (1.15, .78), (1.55, .45), (1.8, .16), (1.95, .02)]
    n = 26
    vs = [(x + r * s * (1 + .04 * math.sin(i * 3 + h * 5)) * math.cos(6.283 * i / n), y + r * s * math.sin(6.283 * i / n), z + h * s - .05) for h, r in prof for i in range(n)]
    k.buf('straw').add(vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)])
    tube('grey', [(x, y, z + 1.6 * s), (x + .02, y, z + 2.3 * s)], .03 * s, 6)
    for _ in range(int(420 * s)):
        i = R.uniform(0, len(prof) - 1.01); j = int(i); t = i - j
        h = prof[j][0] + (prof[j + 1][0] - prof[j][0]) * t; r = prof[j][1] + (prof[j + 1][1] - prof[j][1]) * t
        a = R.uniform(math.pi, 2 * math.pi)
        p = Vector((x + r * s * math.cos(a) * 1.02, y + r * s * math.sin(a) * 1.02, z + h * s))
        o = Vector((math.cos(a) * .06 + R.uniform(-.05, .05), math.sin(a) * .06, -R.uniform(.1, .22))) * s
        k.buf(R.choice(('straw', 'strawd', 'straw'))).add([tuple(p), tuple(p + Vector((.02 * s, 0, 0))), tuple(p + o)], [(0, 1, 2)])


def ground():
    w = W / 100
    k.land('land', w, -13.4, 3.6, zf, .2)
    k.land('land', 27, 3.4, 7.5, lambda x, y: zf(x, 3.4) - .1 * (y - 3.4), .3, 2.0, 15)
    n = int(w / .15) + 8
    xs = [-.6 + .15 * i for i in range(n)]
    vs = []
    for t in (0, .1, .3, .5, .7, .9, 1):
        for x in xs:
            y = (-.8 + .1 * math.sin(x * 1.3) + .06 * math.sin(x * 3.7)) * (1 - t) + (.55 + .08 * math.sin(x * 1.1 + 2)) * t
            rut = .035 * (math.exp(-((t - .3) / .1) ** 2) + math.exp(-((t - .75) / .1) ** 2))
            vs.append((x, y, zf(x, y) + (.03 if .05 < t < .95 else -.02) - rut))
    k.buf('soil').add(vs, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(6) for i in range(n - 1)])
    stopz = lambda x: STOP - 3.0 < x < STOP + 3.2
    for _ in range(int(w * 40)):                               # 길 뒤 풀
        x, y = R.uniform(-.5, w), R.uniform(.6, 3.2)
        if stopz(x) and y < 2.3:
            continue
        tuft(x, y, zf(x, y) - .02, R.randint(4, 8), R.uniform(.16, .5), .1, blades(x, y), .014)
    for _ in range(int(w * 9)):
        x, y = R.uniform(-.5, w), R.uniform(1.0, 3.2)
        if not (stopz(x) and y < 2.3):
            for _ in range(5):
                px = x + R.gauss(0, .12)
                wheat(px, y, zf(px, y), R.uniform(.5, 1.05))
    for _ in range(int(w * 110)):                              # 길 앞 풀: 발을 가리지 않는 높이
        x, y = R.uniform(-.6, w), R.uniform(-11.4, -.85)
        room = (k.screen_y(y, zf(x, y)) - low(x, 836)) / 97
        if room > .06:
            tuft(x, y, zf(x, y) - .02, R.randint(4, 8), min(R.uniform(.14, .5), room), .12, blades(x, y), .015)
    for _ in range(int(w * 2.4)):                              # 들꽃 무리
        x, y = R.uniform(0, w), R.choice((R.uniform(.7, 1.7), R.uniform(-10.5, -1.9), R.uniform(-10.5, -1.9)))
        if stopz(x) and y > 0:
            continue
        room = (k.screen_y(y, zf(x, y)) - low(x, 842)) / 97 if y < 0 else .6
        if room > .2:
            flowers(x, y, R.randint(6, 20), R.uniform(.25, .7), R.choice(('poppy', 'poppy', 'corn', 'white')), (min(.18, room * .5), min(.5, room)))
    for _ in range(int(w * 8)):
        x, y, s = R.uniform(-.4, w), R.gauss(-.1, .42), R.uniform(.015, .055)
        ball('stone', (x, y, zf(x, y) + .03), (s * 1.4, s, s * .7), 6)
    for _ in range(int(w / 3)):
        x, y = R.uniform(0, w), R.choice((R.uniform(.75, 1.6), R.uniform(-9, -2.2)))
        if not stopz(x):
            k.rock('stone', (x, y, zf(x, y)), R.uniform(.12, .34) if y > 0 else R.uniform(.1, .2), .65)
    fence(3.2, 11.6, 1.75); fence(16.4, 26.2, 1.6); fence(33.4, 41.5, 2.0); fence(70.5, 77.6, 1.8); fence(98.5, 112, 1.9)
    prev = None
    for x in POLES:                                            # 전봇대 줄
        tops = pole(x, .92)
        if prev:
            for a, b in zip(prev, tops):
                wire(a, b, .55)
        else:
            for a in tops:
                wire((a[0] - 14, a[1], a[2] + .1), a, .55)
        prev = tops
    for i, x in enumerate((84.6, 97.6, 104.2, 108.2, 111.0, 113.0)):   # 2-6: 오른쪽 뒤로 꺾여 철길 둑으로
        s = .72 ** (i + 1)
        tops = pole(x, 2.9, 5.9 * s, .1 * s, k.z_at(800 - 78 * (1 - s), 2.9))
        for a, b in zip(prev, tops):
            wire(a, b, .4 * s, max(.004, .011 * s))
        prev = tops
    signpost(13.0)
    mill()
    scarecrow(43.3)
    for x in (50, 59, 68):                                     # 지도가 걸리는 덤불
        for _ in range(70):
            px = x + R.gauss(0, .3)
            wheat(px, R.uniform(.5, .95), 0, R.uniform(.7, 1.5))
        tuft(x, .7, 0, 90, 1.1, .3, ('gold', 'gold', 'gold2'), .016)
    bale(43.0, 3.0, zf(43.0, 3), .72, 1.05, .9)
    for x, y, q in ((24.2, 2.1, .5), (25.5, 2.5, 1.0)):
        bale(x, y, zf(x, y), .6, .95, q)
    cart(76.2)
    bus_stop(STOP)
    st.churn(96.45, .95, .8); st.churn(97.0, 1.05, .8)
    churn_stand(96.7)


def mill():
    """언덕 위 오래된 큰 풍차. 날개(prop_mill_sails)는 게임이 돌린다. 축 = (3010, 178)."""
    x, y = MILL
    g = zf(x, y) - .06
    ax = k.z_at(178, y - 1.35)                                  # 날개 축
    top = ax + .1
    n = 40
    ra = lambda z: 1.42 - .5 * (z - g) / (top - g)
    tube('stone', [(x, y, g - .4), (x, y, g + .02)], [1.62, 1.58], n)
    tube('cream', [(x, y, g + .9 + (top - g - .9) * i / 9) for i in range(10)], [ra(g + .9 + (top - g - .9) * i / 9) for i in range(10)], n)
    z, row = g, 0
    while z < g + .92:                                          # 아래는 돌
        rr, a = ra(z) + .02, math.pi + row * .2
        while a < 2 * math.pi:
            w = R.uniform(.26, .5) / rr
            m = a + w / 2
            cx, cy = x + rr * math.cos(m), y + rr * math.sin(m)
            hw = w * rr / 2 - .012
            box('stone', cx - hw, cx + hw, cy - .06, cy + .1, z + .01, z + .22, .025, .008, ((cx, cy, z), Euler((0, 0, m + math.pi / 2))))
            a += w
        z += .23; row += 1
    for _ in range(26):                                         # 회벽이 떨어져 벽돌이 드러난 자리
        a, z = R.uniform(3.4, 6.0), R.uniform(g + 1.0, top - .3)
        if R.random() < .5:
            a = R.choice((3.8, 5.6)) + R.gauss(0, .12); z = R.choice((g + 1.5, g + 2.6)) + R.gauss(0, .14)
        rr = ra(z) - .012
        cx, cy = x + rr * math.cos(a), y + rr * math.sin(a)
        box('brick', cx - .11, cx + .11, cy - .03, cy + .05, z, z + .085, .008, .004, ((cx, cy, z), Euler((0, 0, a + math.pi / 2))))
    # 띠 난간(발코니)
    bz = g + 1.72
    rr = ra(bz) + .52
    for i in range(30):
        a = math.pi + math.pi * i / 29
        c, d = math.cos(a), math.sin(a)
        k.beam('plank', (x + c * (ra(bz) - .05), y + d * (ra(bz) - .05), bz), (x + c * rr, y + d * rr, bz), .2, .05, .006)
        if i % 2 == 0:
            tube('wood', [(x + c * (rr - .05), y + d * (rr - .05), bz), (x + c * (rr - .05), y + d * (rr - .05), bz + .46)], .025, 6)
        if i % 5 == 2:
            k.beam('wood', (x + c * ra(bz - .6), y + d * ra(bz - .6), bz - .6), (x + c * (rr - .1), y + d * (rr - .1), bz - .04), .07, .07, .006)
    for zz in (.25, .46):
        ring('wood', (x, y, bz + zz), rr - .05, .024, 'z', 44, 6, math.pi, 2 * math.pi)
    # 문·창
    f = y - ra(g + .5) - .1
    prism('teal', [(x - .34, g + .04), (x + .34, g + .04), (x + .34, g + 1.05), (x + .2, g + 1.24), (x - .2, g + 1.24), (x - .34, g + 1.05)], f - .05, f + .3, .01)
    for q in (-.17, 0, .17):
        box('shade2', x + q - .006, x + q + .006, f - .055, f - .045, g + .06, g + 1.16, 0)
    for a, b, c, d in ((x - .46, x - .33, g, g + 1.14), (x + .33, x + .46, g, g + 1.14), (x - .5, x + .5, g + 1.2, g + 1.34)):
        box('wood', a, b, f - .1, f + .1, c, d, .015, .006)
    ball('iron', (x + .22, f - .08, g + .6), .035, 8)
    box('stone', x - .6, x + .6, f - .55, f + .05, g - .15, g + .05, .03, .01)
    for wz, wx in ((g + 2.5, -.42), (g + 2.5, .42), (g + 1.4, .82)):
        r0 = ra(wz)
        wy = y - math.sqrt(max(.01, r0 * r0 - wx * wx)) - .03
        px = x + wx
        box('glass_lit', px - .13, px + .13, wy - .02, wy + .2, wz, wz + .4, .004)
        for a, b, c, d in ((px - .19, px - .12, wz - .04, wz + .44), (px + .12, px + .19, wz - .04, wz + .44), (px - .2, px + .2, wz + .4, wz + .48), (px - .22, px + .22, wz - .1, wz - .03)):
            box('wood', a, b, wy - .07, wy + .2, c, d, .01, .004)
        box('wood', px - .012, px + .012, wy - .04, wy, wz, wz + .4, 0); box('wood', px - .13, px + .13, wy - .04, wy, wz + .19, wz + .212, 0)
    # 모자 지붕: 널을 겹쳐 덮은 둥근 뚜껑
    prof = [(1.06, -.06), (1.08, .04), (.98, .3), (.76, .58), (.44, .8), (.12, .92), (.03, .98)]
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        tube('tile', [(x, y, top + z0), (x, y, top + z1)], [r0, r1], n)
        ring('tile', (x, y, top + z0), r0, .025, 'z', n, 5)
    ball('iron', (x, y, top + 1.02), .07, 10)
    tube('wood', [(x, y - .6, ax), (x, y - 1.32, ax)], .1, 12)
    box('wood', x - .22, x + .22, y - 1.12, y - .8, ax - .2, ax + .2, .02)
    # 밀 자루, 맷돌, 살림
    for q, yy in ((-1.35, .0), (-1.75, .15), (-1.52, -.15)):
        ball('sack', (x + q, f + yy - .1, g + .22), (.2, .17, .27), 14); ball('sack', (x + q, f + yy - .1, g + .5), (.07, .07, .07), 8)
    disc('stone', (x + 1.5, f - .1, g + .42), .44, .16, 30, .02); disc('shade2', (x + 1.5, f - .115, g + .42), .08, .02, 14)
    flowers(x - .75, f - .25, 12, .16, 'poppy'); flowers(x + .85, f - .3, 12, .2, 'white')


def sails():
    """풍차 날개(prop_mill_sails, 가운데 (2.6, 0, 0)). 살창에 바랜 돛천."""
    c, ln = 2.6, 2.35
    from mathutils import Matrix, Vector as V
    for q in range(4):
        a = q * math.pi / 2 + .5
        u, v = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a)))
        P = lambda s, t, y=0.0: tuple(V((c, y, 0)) + u * s + v * t)
        tube('wood', [P(0, 0), P(ln, 0)], [.075, .04], 8)
        tube('wood', [P(.62, .5, .03), P(ln - .03, .42, .03)], .022, 6)
        tube('wood', [P(.62, .25, .03), P(ln - .03, .21, .03)], .014, 6)
        for i in range(10):
            s = .62 + (ln - .67) * i / 9
            tube('wood', [P(s, -.07, .02), P(s, .5 - .08 * i / 9, .02)], .018, 6)
        n, m = 12, 4                                            # 돛천: 살짝 부풀고 끝이 해졌다
        vs, fs = [], []
        for i in range(n + 1):
            for j in range(m + 1):
                s = .66 + (ln - .78) * i / n
                t = .03 + (.44 - .07 * i / n) * j / m
                vs.append(P(s, t, .06 + .05 * math.sin(math.pi * j / m) * math.sin(math.pi * i / n)))
        for i in range(n):
            for j in range(m):
                if not (q == 1 and i in (7, 8) and j > 1) and not (q == 3 and i == 3 and j == 3):
                    fs.append((i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1))
        k.buf('sail').add(vs, fs)
    disc('wood', (c, -.14, 0), .2, .2, 24, .01); disc('iron', (c, -.18, 0), .09, .05, 16)


def sails_cam(a, b):
    import bpy
    k.camera(0, 5.2)
    o = bpy.context.scene.camera
    o.rotation_euler = (math.pi / 2, 0, 0)
    o.location = (2.6, -60, 0)


def signpost(x, y=.95):
    b = zf(x, y)
    tube('grey', [(x, y, b - .1), (x + .02, y, b + 2.75)], [.075, .06], 10)
    ball('grey', (x + .02, y, b + 2.78), .085, 10)
    for z, s, ln, rt in ((2.38, 1, .95, .03), (2.0, -1, .85, -.04), (1.66, 1, .7, .05)):
        a, c = x - s * .14, x + s * ln
        p = [(a, z + .12), (c, z + .12), (c + s * .15, z), (c, z - .12), (a, z - .12)]
        ca, sa = math.cos(rt), math.sin(rt)
        p = [(x + (px - x) * ca - (pz - z) * sa, b + z + (px - x) * sa + (pz - z) * ca) for px, pz in p]
        prism('plank', p if s > 0 else p[::-1], y - .12, y - .07, .008)
        for q in (.3, .5, .66):
            tube('ink', [(x + s * q * ln - .05, y - .125, b + z + .03 + q * ln * s * sa), (x + s * q * ln + .07, y - .125, b + z + .03 + q * ln * s * sa)], .012, 4)
    hk = k.z_at(612, y - .1)                                   # 깡통 판이 매달리는 팔(Fx_SignSwing)
    tube('iron', [(x, y - .06, hk + .12), (x + .62, y - .1, hk + .06), (x + .62, y - .1, hk - .02)], .018, 6)
    for d in (-.3, .28):
        k.rock('stone', (x + d, y - .05, b), .2, .6)
    flowers(x + .4, .8, 8, .3, 'poppy'); tuft(x, y - .15, b, 40, .4, .3, ('gold', 'green1', 'gold2'), .014)


def scarecrow(x, y=1.1):
    b = zf(x, y)
    arm = k.z_at(568, y - .06)
    tube('grey', [(x, y, b - .1), (x - .03, y, b + 2.3)], .045, 8)
    tube('grey', [(x - .95, y - .02, arm - .08), (x + .95, y - .02, arm + .05)], .035, 8)
    hd = (x - .03, y - .04, arm + .5)
    k.prism('cloth', [(x - .3, arm - .85), (x + .32, arm - .9), (x + .26, arm + .13), (x + .1, arm + .2), (x - .14, arm + .2), (x - .27, arm + .1)], y - .17, y + .15, .05)
    for s in (-1, 1):
        tube('cloth', [(x + s * .18, y - .02, arm + .06), (x + s * .5, y - .03, arm + s * .03), (x + s * .8, y - .03, arm + s * .04 - .02)], [.13, .11, .12], 10)
        for _ in range(26):
            p = Vector((x + s * .8, y - .03, arm + s * .04)) + Vector((0, R.uniform(-.08, .08), R.uniform(-.08, .08)))
            quad('straw', [tuple(p), tuple(p + Vector((0, .01, .02))), tuple(p + Vector((s * R.uniform(.1, .24), R.uniform(-.08, .08), R.uniform(-.2, .06))))])
    for q in (-.18, .02, .2):                                  # 단추와 기운 자리
        ball('ink', (x + .02, y - .2, arm - .35 + q), .024, 6)
    box('sack', x - .22, x - .04, y - .2, y - .17, arm - .72, arm - .54, .01, .01)
    ball('sack', hd, (.21, .19, .24), 18)
    for s in (-1, 1):
        ball('ink', (hd[0] + s * .075 + .02, hd[1] - .18, hd[2] + .03), (.024, .012, .028), 8)
    tube('ink', [(hd[0] - .07, hd[1] - .185, hd[2] - .08), (hd[0] + .02, hd[1] - .2, hd[2] - .105), (hd[0] + .11, hd[1] - .175, hd[2] - .07)], .008, 4)
    n = 26                                                     # 밀짚모자
    prof = [(.42, .1), (.4, .12), (.21, .15), (.19, .3), (.13, .36), (0.01, .37)]
    vs = [(hd[0] + r * math.cos(6.283 * i / n) + (h - .1) * -.15, hd[1] + r * .8 * math.sin(6.283 * i / n), hd[2] + h + .03 * math.sin(i * 1.4) * (r > .3)) for r, h in prof for i in range(n)]
    k.buf('straw').add(vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(5) for i in range(n)] + [tuple(range(n))[::-1]])
    ring('red', (hd[0] - .015, hd[1], hd[2] + .175), .205, .02, 'z', 24, 5)
    tube('straw', [(x - .2, y - .1, arm - .86), (x, y - .1, arm - .95), (x + .22, y - .1, arm - .88)], [.1, .13, .09], 9)
    # 어깨에 앉은 까마귀
    c = (x - .55, y - .03, arm + .16)
    ball('cat', c, (.13, .075, .085), 12, Euler((0, .35, 0)))
    ball('cat', (c[0] - .12, c[1], c[2] + .09), .06, 10)
    k.buf('ink').add([(c[0] - .17, c[1] - .02, c[2] + .11), (c[0] - .17, c[1] + .02, c[2] + .07), (c[0] - .25, c[1], c[2] + .08)], [(0, 1, 2)])
    quad('cat', [(c[0] + .08, c[1] - .03, c[2] - .02), (c[0] + .3, c[1] - .03, c[2] - .12), (c[0] + .28, c[1] + .03, c[2] - .16), (c[0] + .06, c[1] + .03, c[2] - .07)])


def cart(x, y=1.35):
    """건초 수레(2-4 길가)."""
    b = zf(x, y)
    for yy in (y - .55, y + .5):
        c = (x, yy, b + .52)
        ring('woodv', c, .48, .045, n=30, k=7); ring('iron', c, .525, .018, n=30, k=5)
        ball('woodv', c, (.1, .12, .1), 10)
        for i in range(10):
            a = .628 * i
            tube('woodv', [(c[0] + .08 * math.cos(a), yy, c[2] + .08 * math.sin(a)), (c[0] + .47 * math.cos(a), yy, c[2] + .47 * math.sin(a))], .022, 6)
    box('plank', x - 1.25, x + 1.05, y - .42, y + .4, b + .62, b + .72, .01, .005)
    for i in range(3):
        k.beam('plank', (x - 1.3, y - .46, b + .84 + .16 * i), (x + 1.1, y - .46, b + .86 + .17 * i), .1, .04, .01, .006)
    for q in (-1.2, -.45, .3, 1.0):
        k.beam('woodv', (x + q, y - .5, b + .6), (x + q * 1.08, y - .54, b + 1.35), .06, .05)
    for s in (-.3, .3):
        k.beam('woodv', (x - 2.75, y + s, b + .1), (x - 1.0, y + s, b + .66), .07, .07)
    ball('straw', (x - .1, y, b + 1.15), (1.12, .4, .48), 26)
    for _ in range(700):
        a, t = R.uniform(math.pi, 2 * math.pi), R.uniform(.1, 1.7)
        p = Vector((x - .1 + 1.14 * math.sin(t) * math.cos(a), y + .42 * math.sin(t) * math.sin(a), b + 1.15 + .5 * math.cos(t)))
        o = Vector((R.uniform(-.16, .16), -.05, R.uniform(-.2, .1)))
        k.buf(R.choice(('straw', 'gold', 'strawd'))).add([tuple(p), tuple(p + Vector((.018, 0, .01))), tuple(p + o)], [(0, 1, 2)])
    tube('woodv', [(x + .55, y - .35, b + 1.2), (x + 1.1, y - .5, b + 2.15)], .02, 6)      # 갈퀴
    for q in (-.07, 0, .07):
        tube('iron', [(x + 1.1 + q * .6, y - .5, b + 2.15), (x + 1.15 + q, y - .52, b + 2.4)], .008, 4)
    tuft(x, y - .75, b, 60, .4, .8, ('gold', 'green1', 'gold2'), .014)


def churn_stand(x, y=1.0):
    box('plank', x - .62, x + .62, y - .3, y + .34, -.02, .03, .01)
    flowers(x + .95, y, 7, .16, 'poppy')


def bus_stop(cx):
    L, r_ = cx - 2.7, cx + 2.7
    f, bk = .62, 2.05                                           # 앞 기둥·뒷벽의 y
    box('slab', L - .15, r_ + .15, f - .28, bk + .2, -.1, .07, .02)
    for i in range(7):
        a = L - .1 + i * .8
        box('slab', a + .01, a + .79, f - .36, f + .3, -.05, .075, .02, .008)
    top = 3.05
    box('cream', L + .2, r_ - .2, bk, bk + .16, 0, top, 0)
    for i in range(27):                                         # 아래쪽 널
        a = L + .2 + i * .1852
        box('wains', a + .006, a + .179, bk - .05, bk, .07, 1.12, .008, .003)
    box('wood', L + .18, r_ - .18, bk - .09, bk + .01, 1.1, 1.19, .01)
    for q in (L + .1, r_ - .1):                                 # 옆벽(반 높이 창)
        box('cream', q - .07, q + .07, f + .5, bk + .16, 0, 1.15, 0)
        box('wains', q - .09, q + .09, f + .46, bk, .07, 1.0, .01)
        for z in (1.15, 2.1, top - .1):
            box('wood', q - .06, q + .06, f + .2, bk + .1, z, z + .08, .01)
        for yy in (f + .5, bk):
            box('wood', q - .06, q + .06, yy - .05, yy + .05, 1.1, top, .01)
    for q in (L + .18, r_ - .18):                               # 앞 기둥과 버팀대
        box('wood', q - .1, q + .1, f - .1, f + .1, .05, top + .1, .015)
        box('stone', q - .16, q + .16, f - .16, f + .16, 0, .24, .03)
        k.beam('wood', *(((q, f, top - .62), (q + .6, f, top + .02)) if q < cx else ((q - .6, f, top + .02), (q, f, top - .62))), .09, .08, .01)
    box('wood', L - .1, r_ + .1, f - .08, f + .08, top, top + .16, .015)
    # 지붕: 기와 줄. 앞 처마가 낮고 용마루가 뒤에 있다
    y0, y1, z0, z1 = f - .55, (f + bk) / 2 + .1, top + .02, top + 1.02
    rows = 9
    for i in range(rows):
        t0, t1 = i / rows, (i + 1.25) / rows
        ya, yb = y0 + (y1 - y0) * t0, y0 + (y1 - y0) * min(1, t1)
        za, zb = z0 + (z1 - z0) * t0, z0 + (z1 - z0) * min(1, t1)
        ins = .55 * t0
        a = L - .55 + ins
        n = int((r_ + .55 - ins - a) / .2)
        step = (r_ + .55 - ins - a) / n
        for j in range(n):
            q = a + step * j
            u = R.uniform(-.012, .012)
            k.buf('tile').add([(q + .008, ya, za + .05 + u), (q + step * .5, ya, za + .085 + u), (q + step - .008, ya, za + .05 + u),
                               (q + .008, yb, zb + .02), (q + step * .5, yb, zb + .055), (q + step - .008, yb, zb + .02),
                               (q + .008, ya, za + .02 + u), (q + step * .5, ya, za + .045 + u), (q + step - .008, ya, za + .02 + u)],
                              [(0, 1, 4, 3), (1, 2, 5, 4), (6, 7, 1, 0), (7, 8, 2, 1)])
    quad('shade2', [(L - .5, y0 + .02, z0), (r_ + .5, y0 + .02, z0), (r_ + .05, y1, z1 - .02), (L - .05, y1, z1 - .02)])
    quad('tile', [(r_ + .05, y1, z1), (L - .05, y1, z1), (L - .5, bk + .6, z0), (r_ + .5, bk + .6, z0)])
    tube('tile', [(L - .08, y1, z1 + .03), (r_ + .08, y1, z1 + .03)], .075, 10)
    for i in range(16):
        q = L + .05 + i * .345
        tube('tile', [(q, y1, z1 + .03), (q + .05, y1, z1 + .03)], .088, 10)
    box('wood', L - .52, r_ + .52, y0 - .01, y0 + .05, z0 - .08, z0 + .03, .008)
    for i in range(14):
        q = L - .35 + i * .47
        box('wood', q - .035, q + .035, y0 + .03, bk, z0 - .1, z0 - .02, 0)
    # 벤치: 앉는 판 윗면 y 696
    by = 1.45
    sz = k.z_at(696, by - .22)
    for i in range(4):
        box('plank', cx - 1.7, cx + 1.7, by - .26 + .13 * i, by - .15 + .13 * i, sz - .06, sz, .012, .005)
    for i in range(2):
        box('plank', cx - 1.7, cx + 1.7, by + .26, by + .31, sz + .26 + .24 * i, sz + .44 + .24 * i, .012, .005)
    for s in (-1.45, 0, 1.45):
        for yy in (by - .18, by + .22):
            box('wood', cx + s - .05, cx + s + .05, yy - .05, yy + .05, .07, sz - .05, .01)
        box('wood', cx + s - .045, cx + s + .045, by + .3, by + .36, sz - .1, sz + .74, .01)
    # 시간표 판
    x, y = 91.74, bk - .06
    z = k.z_at(616, y)
    box('wood', x - .66, x + .66, y - .06, y, z - .68, z + .68, .015)
    box('enamel', x - .57, x + .57, y - .08, y - .05, z - .58, z + .58, .005)
    for i in range(7):
        q = z + .44 - .135 * i
        box('ink', x - .46, x - .18, y - .085, y - .08, q - .016, q + .016, 0)
        box('ink', x - .08, x + .44 - .1 * (i % 3), y - .085, y - .08, q - .013, q + .013, 0)
    box('ink', x - .13, x - .118, y - .085, y - .08, z - .42, z + .5, 0)
    tube('redink', [(x - .44 + .045 * i, y - .085, z - .5 + .02 * math.sin(i * 2.1)) for i in range(17)], .011, 4)      # 할아버지 글씨 줄
    # 멈춘 시계 3시 17분
    x, y = r_ - .95, bk - .08
    z = k.z_at(560, y)
    disc('iron', (x, y - .06, z), .36, .08, 36); disc('enamel', (x, y - .085, z), .31, .03, 36)
    ring('iron', (x, y - .08, z), .34, .03, n=36, k=6)
    for i in range(12):
        a = math.radians(30 * i)
        k.beam('ink', (x + math.sin(a) * .23, y - .095, z + math.cos(a) * .23), (x + math.sin(a) * .28, y - .095, z + math.cos(a) * .28), .02 if i % 3 else .032, .01, 0)
    for deg, ln, wd in ((98.5, .15, .042), (102, .25, .026)):
        a = math.radians(deg)
        k.beam('ink', (x, y - .1, z), (x + math.sin(a) * ln, y - .1, z + math.cos(a) * ln), wd, .01, 0)
    ball('ink', (x, y - .1, z), .025, 8)
    # 노선도 액자, 잊고 간 우산, 화분
    x, z = 92.95, k.z_at(590, bk - .06)
    box('wood', x - .42, x + .42, bk - .1, bk - .04, z - .34, z + .34, .01); box('enamel', x - .36, x + .36, bk - .115, bk - .09, z - .28, z + .28, 0)
    tube('red', [(x - .28, bk - .12, z - .12), (x - .1, bk - .12, z + .02), (x + .12, bk - .12, z - .04), (x + .29, bk - .12, z + .14)], .012, 4)
    for px, pz in ((-.28, -.12), (-.1, .02), (.12, -.04), (.29, .14)):
        ball('ink', (x + px, bk - .125, z + pz), .022, 8)
    ux, uy = cx + 1.95, 1.72
    tube('red', [(ux, uy, .1), (ux + .05, uy + .03, .22), (ux + .1, uy + .08, .82), (ux + .12, uy + .1, .98)], [.015, .065, .05, .012], 9)
    tube('wood', [(ux + .12, uy + .1, .98), (ux + .15, uy + .12, 1.2), (ux + .22, uy + .1, 1.25), (ux + .25, uy + .08, 1.18)], .018, 6)
    for q, m in ((L - .3, 'flower'), (r_ + .35, 'poppy')):
        tube('terracotta', [(q, .75, 0), (q, .75, .32), (q, .75, .38)], [.17, .23, .25], 16)
        tuft(q, .75, .34, 40, .34, .1, ('green1', 'grass2'), .014)
        for _ in range(26):
            leaf(m, (q + R.gauss(0, .13), .7 + R.gauss(0, .07), .5 + R.random() * .24), .05)
    # 정류장 표지
    x, y = r_ + .92, .72
    tube('iron', [(x, y, 0), (x, y, 2.9)], .035, 10); tube('stone', [(x, y, 0), (x, y, .1)], .2, 14)
    disc('blue', (x, y - .05, 2.82), .36, .05, 36); disc('enamel', (x, y - .07, 2.82), .3, .03, 36)
    box('blue', x - .19, x + .19, y - .09, y - .07, 2.73, 2.95, .02)
    for q in (-.105, .02):
        box('enamel', x + q - .045, x + q + .07, y - .1, y - .09, 2.84, 2.92, 0)
    for q in (-.1, .1):
        disc('ink', (x + q, y - .1, 2.72), .038, .02, 12)
    box('plank', x - .28, x + .28, y - .06, y - .03, 2.12, 2.34, .01)
    for i in range(3):
        box('ink', x - .2, x + .2 - .07 * i, y - .065, y - .06, 2.28 - .06 * i, 2.295 - .06 * i, 0)


# ---------------------------------------------------------------- 가까운 밭
def near():
    w = 96.16
    b = k.z_at(772)
    f = lambda x, y: b + .1 * k.wave(x, (1, .4, 0), (.5, 1.1, 1)) * .8 + .05 * y
    L = lambda wx: ((wx - 960) * .8 + 960) / 100
    k.land('land', w, 0, 3.4, f, .3)
    for _ in range(5200):
        x, y = R.uniform(-.3, w), R.uniform(0, 3.3)
        tuft(x, y, f(x, y) - .02, R.randint(4, 8), R.uniform(.12, .42), .1, blades(x, y), .014)
    for _ in range(1500):
        x, y = R.uniform(-.3, w), R.uniform(.2, 3.3)
        wheat(x, y, f(x, y), R.uniform(.4, .8))
    for _ in range(80):
        x, y = R.uniform(0, w), R.uniform(.1, 2.6)
        flowers(x, y, R.randint(4, 9), .3, R.choice(('poppy', 'poppy', 'corn', 'white')), (.2, .45), f)
    for wx, y, rt in ((1500, 1.6, .5), (3050, 1.9, 1.1), (3240, 2.4, .3), (5650, 2.0, .7), (6250, 1.6, .2), (7900, 2.1, .9), (8300, 1.5, .4), (10300, 1.8, .7), (10560, 2.4, 1.2)):
        bale(L(wx), y, f(L(wx), y), .55, .85, rt)
    for wx, s in ((900, .95), (4700, .8), (5000, 1.0), (7150, .9), (11050, .9)):
        haystack(L(wx), 2.3, f(L(wx), 2.3), s)
    for a, c in ((-1, 6.5), (17, 24.5), (50, 58), (74, 84)):
        fence(a, c, .7, f)
    bush = k.tree_mesh('b', .9, k.BUSH, 240, .09, ('oleaf', 'oleaf2'), trunk=.02, seed=7)
    for _ in range(40):
        x = R.uniform(0, w)
        k.place_tree(bush, x, 3.0, f(x, 3), R.uniform(.5, .9))


def mid():
    """언덕 위 참나무(2-2 지도 자리 뒤), 산울타리, 양, 갈아 놓은 밭."""
    w = 77
    b = k.z_at(724)
    L = lambda wx: ((wx - 960) * .6 + 960) / 100
    ox = L(3130)
    f = lambda x, y: b + .12 * k.wave(x, (1, .35, 0), (.5, .8, 1)) + .75 * math.exp(-((x - ox) / 5.2) ** 2) + .1 * y
    k.land('field', w, 0, 4.2, f, .3)
    for _ in range(4200):
        x, y = R.uniform(-.3, w), R.uniform(0, 4)
        tuft(x, y, f(x, y) - .02, R.randint(3, 6), R.uniform(.08, .24), .1, ('gold', 'gold2', 'green1'), .012)
    oak = k.tree_mesh('oak', 4.3, OAKB, 6400, .105, ('oleaf', 'oleaf3'), trunk=.17, seed=3)
    k.place_tree(oak, ox, 2.0, f(ox, 2) - .05, 1.0)
    tr = [k.tree_mesh('t1', 2.0, k.OAK, 900, .08, ('oleaf', 'oleaf2'), seed=5), k.tree_mesh('t2', 2.6, k.POPLAR, 1700, .07, ('oleaf', 'oleaf2'), seed=6)]
    bush = k.tree_mesh('b', .6, k.BUSH, 200, .07, ('oleaf', 'oleaf2'), trunk=.02, seed=7)
    for wx, i, s in ((300, 1, .9), (520, 1, 1.1), (1500, 0, .9), (4500, 0, 1.0), (6000, 1, 1.0), (6180, 1, .85), (6360, 1, 1.05), (7400, 0, 1.1), (8650, 1, .95), (8820, 1, 1.1), (10100, 0, 1.0), (11100, 1, 1.0)):
        k.place_tree(tr[i], L(wx), 3.0, f(L(wx), 3) - .04, s)
    x = -.5
    while x < w:                                               # 산울타리(군데군데 끊긴다)
        if math.sin(x * .32) > -.35 and abs(x - ox) > 2.4:
            k.place_tree(bush, x, 3.6 + .2 * math.sin(x), f(x, 3.6) - .04, R.uniform(.55, 1.0))
        x += R.uniform(.24, .5)
    for cx, n in ((L(2100), 6), (L(4900), 7), (L(8100), 6)):    # 양 떼
        for _ in range(n):
            sheep(cx + R.gauss(0, 1.3), R.uniform(.7, 2.6), f)
    for wx, s in ((1050, .8), (5450, .7), (5700, .85), (9650, .8)):
        haystack(L(wx), 2.2, f(L(wx), 2.2), s * .8)
    fence(L(3600), L(5400), 1.2, f); fence(L(6700), L(8000), 1.0, f)


def sheep(x, y, f):
    z, s = f(x, y), R.choice((-1, 1))
    for q in (-.1, .1):
        for yy in (-.05, .05):
            tube('ink', [(x + q, y + yy, z - .02), (x + q, y + yy, z + .16)], .016, 5)
    for _ in range(9):
        ball('white', (x + R.gauss(0, .075), y + R.gauss(0, .03), z + .24 + R.gauss(0, .025)), R.uniform(.075, .1), 8)
    low = R.random() < .6
    ball('ink', (x + s * .2, y - .03, z + (.13 if low else .32)), (.06, .035, .045), 8)


def farm(x, y, z, s, lit=True):
    box('cream', x - .52 * s, x + .52 * s, y, y + .5 * s, z - .3, z + .4 * s, 0)
    k.buf('tile').add([(x - .6 * s, y - .06, z + .38 * s), (x + .6 * s, y - .06, z + .38 * s), (x + .6 * s, y + .56 * s, z + .38 * s), (x - .6 * s, y + .56 * s, z + .38 * s), (x - .54 * s, y + .25 * s, z + .78 * s), (x + .54 * s, y + .25 * s, z + .78 * s)],
                      [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])
    for q in (-.32, .3):
        box('glass_lit' if lit else 'dark', x + (q - .06) * s, x + (q + .06) * s, y - .01, y, z + .14 * s, z + .28 * s, 0)
    box('wood', x - .07 * s, x + .07 * s, y - .012, y, z - .05, z + .26 * s, 0)


def hills():
    """구릉: 조각보 밭, 풍차(축 3945, 439), 농가 둘, 철길 둑."""
    w = 62.6
    b = k.z_at(700)
    f = lambda x, y: b + .22 * k.wave(x, (1, .3, 1), (.6, .7, 0)) + .12 * y + .5 * math.exp(-((x - 39.45) / 3.5) ** 2) - .25
    k.land('field', w, 0, 5.0, f)
    tree = k.tree_mesh('t', .95, k.OAK, 240, .055, ('oleaf', 'oleaf2'), seed=11)
    pop = k.tree_mesh('pp', 1.3, k.POPLAR, 420, .05, ('oleaf', 'oleaf2'), seed=13)
    bush = k.tree_mesh('bh', .32, k.BUSH, 70, .05, ('oleaf', 'oleaf2'), trunk=.03, seed=12)
    st._fields(w, f, 0, 5.0, 39.45, tree, bush, 54)
    for x, y in ((3, 3.4), (3.4, 3.5), (3.8, 3.6), (28, 3.0), (28.45, 3.1), (28.9, 3.2), (51, 3.4), (51.4, 3.5)):
        k.place_tree(pop, x, y, f(x, y) - .03, R.uniform(.8, 1.15))
    # 풍차: 돌아가는 날개는 게임이 그린다
    x, y = 39.45, 3.0
    g, h = f(x, y) - .05, k.z_at(439, 2.55)
    n = 18
    tube('cream', [(x, y, g), (x, y, g + .02), (x, y, h - .1)], [.52, .5, .32], n)
    tube('stone', [(x, y, g - .1), (x, y, g + .16)], .55, n)
    ring('wood', (x, y, g + (h - g) * .42), .5, .02, 'z', 24, 5)
    for i in range(16):
        a = .3927 * i
        tube('wood', [(x + .5 * math.cos(a), y + .5 * math.sin(a), g + (h - g) * .42), (x + .5 * math.cos(a), y + .5 * math.sin(a), g + (h - g) * .42 + .14)], .008, 4)
    ring('wood', (x, y, g + (h - g) * .42 + .14), .5, .012, 'z', 24, 4)
    k.buf('tile').add([(x + .37 * math.cos(6.283 * i / n), y + .37 * math.sin(6.283 * i / n), h - .1) for i in range(n)] + [(x + .24 * math.cos(6.283 * i / n), y + .24 * math.sin(6.283 * i / n), h + .16) for i in range(n)] + [(x, y, h + .34)],
                      [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [(i + n, (i + 1) % n + n, 2 * n) for i in range(n)])
    tube('wood', [(x, y - .25, h), (x, 2.5, h)], .04, 8)
    box('wood', x - .1, x + .1, y - .54, y - .47, g, g + .34, .01)
    for q in (.62, 1.05):
        box('glass_lit', x - .06, x + .06, y - .5 + .16 * q, y - .42 + .16 * q, g + q, g + q + .14, 0)
    for cx, sy in ((21.64, 513), (42.79, 536)):                 # 농가: 굴뚝 꼭대기를 연기 자리에
        y = 3.6
        z = k.z_at(sy, y + .12) - .92
        hx = cx - .3
        farm(hx, y, z, 1.0)
        box('brick', cx - .055, cx + .055, y + .07, y + .18, z + .5, z + .92, 0)
        farm(hx - 1.0, y + .2, z - .03, .72, False)
        for d in (.62, .85, -1.6):
            k.place_tree(tree, hx + d, y + .35, z - .1, R.uniform(.5, .75))
        for d in (-.5, .1, .5, .9):
            k.place_tree(bush, hx + d, y - .25, f(hx, y) - .02, R.uniform(.5, .8))
    # 철길 둑(오른쪽으로 갈수록 높아져 간이역으로)
    for i in range(60):
        x = 46.5 + .28 * i
        t = k.smooth(46.5, 60, x)
        z = f(x, 2.0) + .05 + .32 * t
        k.buf('land').add([(x, 1.5, f(x, 1.5) - .1), (x + .29, 1.5, f(x + .29, 1.5) - .1), (x + .29, 1.95, z), (x, 1.95, z), (x + .29, 2.3, z), (x, 2.3, z)], [(0, 1, 2, 3), (3, 2, 4, 5)])
        box('sleeper', x + .05, x + .16, 1.95, 2.3, z, z + .02, 0)
    for y in (2.02, 2.2):
        tube('rail', [(46.5 + .5 * i, y, f(46.5 + .5 * i, 2.0) + .09 + .32 * k.smooth(46.5, 60, 46.5 + .5 * i)) for i in range(34)], .014, 5)


def far():
    """먼 밭과 마을, 첨탑."""
    b = k.z_at(662)
    f = lambda x, y: b + .16 * k.wave(x, (1, .28, 2), (.5, .6, 0)) + .05 * y
    k.land('field', 49, 0, 4.4, f)
    tree = k.tree_mesh('t', .55, k.OAK, 120, .045, ('oleaf', 'oleaf2'), seed=21)
    bush = k.tree_mesh('bh', .2, k.BUSH, 40, .035, ('oleaf', 'oleaf2'), trunk=.03, seed=22)
    st._fields(49, f, 0, 4.4, 60, tree, bush, 100)
    for cx in (12.6, 30.5):
        for _ in range(16):
            x, y = cx + R.gauss(0, 1.0), R.uniform(2.6, 4.2)
            st._house(x, y, f(x, y), .6, R.random() < .5)
        z = f(cx, 3.8)
        box('cream', cx - .11, cx + .11, 3.7, 3.92, z, z + .72, 0)
        k.buf('slate').add([(cx - .14, 3.68, z + .72), (cx + .14, 3.68, z + .72), (cx + .14, 3.94, z + .72), (cx - .14, 3.94, z + .72), (cx, 3.8, z + 1.3)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])


# ---------------------------------------------------------------- 빛과 작업 목록
def light(kind):
    if kind == 'gold':                                          # 해가 오른쪽 뒤 낮은 곳
        k.sun((-1, -.34, -.42), 9.3, (1, .71, .4), .02)
        k.sky((120, 112, 176), (255, 200, 140), .85)
        k.sun((.5, .9, -.5), .8, (1, .74, .66), 1.2)
    else:
        k.sun((-1, -.5, -.45), 7.4, (1, .72, .42), .03)
        k.sky((140, 122, 170), (255, 206, 150), .95)


P5 = [('gold', a, a + 1925) for a in range(0, W - 10, 1923)]
JOBS = {
    'sails': dict(width=520, build=sails, parts=[('gold', 0, 520)], sprite=('prop_mill_sails', 280, 800), camera=sails_cam),
    'ground': dict(width=W, build=ground, tiles=2, parts=[(n, a, min(b, W)) for n, a, b in P5]),
    'near': dict(width=9616, build=near, tiles=2, parts=[('row', 0, 3200), ('row', 3200, 6400), ('row', 6400, 9616)], lines=.7),
    'mid': dict(width=7696, build=mid, parts=[('row', 0, 2560), ('row', 2560, 5120), ('row', 5120, 7696)], lines=.65),
    'hills': dict(width=6256, build=hills, parts=[('row', 0, 3128), ('row', 3128, 6256)], lines=.5),
    'far': dict(width=4816, build=far, parts=[('row', 0, 2408), ('row', 2408, 4816)], lines=.35),
}
HAZE, HOT = (248, 212, 168), (255, 232, 186)


def finish(layer, img, P, s, mask):
    import numpy as np
    if layer == 'sails':
        return img
    x, y = P.grid(img, s)
    fog = {'ground': 0, 'near': .08, 'mid': .2, 'hills': .4, 'far': .58}[layer]
    if not fog:
        img = P.tint(img, (92, 52, 44), .36 * P.ramp(y, 930, 1090))
        return P.mist(img, (255, 214, 146), lambda x, y: .1 * np.exp(-((y - 770) / 70) ** 2), 2, (500, 80), .9, scale=s)
    base = {'near': 772, 'mid': 724, 'hills': 700, 'far': 662}[layer]
    img = P.tint(img, HAZE, np.full_like(x, fog))
    img = P.tint(img, HOT, fog * .7 * P.ramp(y, base - 200, base + 30))
    return P.tint(img, HAZE, .55 * P.ramp(y, base + 10, base + 110)) if layer != 'near' else img
