"""버려진 간이역(3-1~3-6). 노을. 해는 3-4(x 3800) 지평선에 걸린다 — 왼쪽 구간은 오른쪽에서, 3-4는 뒤에서, 오른쪽 구간은 왼쪽에서 빛이 든다.

물건 자리는 장소 씬(station.tscn)의 조사 대상·Fx 자리와 같다. 옮기면 씬도 같이 고친다.
글자 자리(역명판·간판·시간표)는 비워 둔다.

구조(#167): 풀에 묻힌 옛 선로(z -.9)와 버려진 객차 → 돌계단 → 승강장·역사 → 해 앞 빈 승강장(3-3·3-4) → 철 계단 → 증기기관차 위 육교 → 짐 미끄럼틀 → 뒤 승강장 → 대합실.
길 높이는 PATH = 장소 씬 Place.terrain과 같은 선이다.
"""
import math

from mathutils import Euler, Vector

import kit as k
from kit import R, ball, blade, box, disc, ivy, leaf, prism, quad, ring, stones, tube, tuft, wall_holes

W = 9616            # ground 폭(4808 두 장)
BACK = 2.62         # 역사 벽 = 승강장 뒤 끝
EDGE = -3.2         # 승강장 앞 끝(앞 철길 쪽)
DOOR = 78.55        # 대합실 문(3-6 직전)
SUN = (255, 236, 194)
LOW = -.9            # 옛 선로 바닥
P0, P1 = 7.9, 51.6   # 앞 승강장
P2 = 61.6            # 뒤 승강장 왼쪽 끝
BZ = 3.45            # 육교 바닥
PATH = [(-1, LOW), (6.1, LOW), (7.9, 0), (46.9, 0), (51.9, BZ), (60.3, BZ), (60.7, BZ - .12), (66.4, .02), (67.2, 0), (98, 0)]


def materials():
    m = k.mat
    m('plaster', (196, 150, 120), (236, 200, 160), 1.1, (1, 1, .5), bump=.25, line=.6, patch=((150, 112, 96), .9, .62))
    m('brick', (132, 62, 50), (184, 100, 74), 6, bump=.3, line=.5)
    m('stone', (112, 90, 92), (166, 140, 126), 4, bump=.5, line=.8, patch=((104, 108, 66), 1.6, .62))
    m('slab', (122, 98, 98), (176, 148, 130), 1.6, bump=.5, line=.5, patch=((116, 110, 74), .8, .63))
    m('coping', (160, 132, 118), (208, 178, 148), 2.0, bump=.4, line=.7)
    m('paint_line', (214, 172, 92), (232, 196, 120), 4, line=0, vary=.1)
    m('dirt', (66, 48, 48), (92, 72, 58), 5, bump=.5, line=.2)
    m('ballast', (74, 54, 60), (138, 106, 104), 9, bump=.8, line=.12, vary=.4)
    m('sleeper', (60, 40, 40), (98, 66, 54), 4, (.5, 5, 5), bump=.4, line=.6)
    m('rail', (120, 76, 62), (170, 112, 84), 8, rough=.35, metal=.75, line=.7)
    m('slate', (62, 56, 84), (98, 88, 116), 5, bump=.2, line=.4, patch=((92, 98, 68), .9, .64))
    m('wood', (92, 54, 40), (150, 96, 62), 3, (.4, 6, 6), bump=.3)
    m('woodv', (84, 50, 40), (136, 86, 60), 3, (6, 6, .4), bump=.3, line=.8)
    m('plank', (96, 58, 42), (150, 98, 64), 2.5, (.35, 5, 5), bump=.3, line=.5, vary=.28)
    m('teal', (44, 82, 90), (82, 130, 128), 3, (6, 6, .5), bump=.3, patch=((128, 96, 78), 2.4, .68))
    m('green', (50, 92, 82), (98, 146, 118), 4, (1, 1, 5), bump=.2)
    m('iron', (42, 30, 40), (78, 54, 54), 6, rough=.5, metal=.3)
    m('rust', (96, 56, 46), (144, 86, 60), 6, rough=.7)
    m('trim', (156, 118, 98), (204, 166, 134), 3, bump=.2)
    m('leaf', (66, 96, 60), (146, 160, 80), 2, line=.22)
    m('leaf2', (120, 116, 60), (214, 168, 84), 2, line=.22)
    m('grass', (134, 130, 72), (228, 190, 106), 1.2, line=.16)
    m('grass2', (84, 104, 64), (150, 150, 82), 1.5, line=.16)
    m('flower', (206, 60, 62), (240, 116, 96), 4, line=.15)
    m('white', (230, 212, 192), (252, 242, 220), 4, line=.15)
    m('dead', (176, 92, 48), (228, 150, 70), 3, line=.2)
    m('red', (156, 42, 42), (200, 70, 56), 3, rough=.45)
    m('blue', (52, 74, 118), (78, 106, 150), 2, rough=.35, patch=((96, 62, 52), 3.2, .7))
    m('enamel', (226, 208, 182), (246, 232, 208), 2, rough=.4, patch=((140, 90, 66), 3.0, .72))
    m('brass', (166, 118, 58), (218, 170, 92), 4, rough=.35, metal=.7)
    m('dark', (24, 17, 28), (38, 27, 38), 3)
    m('glass', (120, 70, 76), (220, 140, 104), .5, rough=.12, emit=((255, 176, 112), .4), line=.6)
    m('glass_lit', (90, 50, 30), (120, 70, 40), .5, rough=.6, emit=((255, 188, 104), 1.0), line=.4)
    m('ember', (255, 140, 60), (255, 190, 90), 6, emit=((255, 130, 50), 5.0), line=0)
    m('case1', (120, 66, 48), (164, 98, 66), 3, bump=.2)
    m('case2', (58, 98, 104), (96, 138, 138), 3, bump=.2)
    m('case3', (182, 138, 88), (220, 182, 126), 3, bump=.2)
    m('zinc', (150, 142, 158), (206, 196, 200), 3, rough=.4, metal=.5)
    m('terracotta', (176, 92, 62), (216, 130, 88), 4, bump=.2)
    m('cat', (20, 16, 24), (36, 30, 40), 5, rough=.6, line=.3)
    m('cream', (190, 160, 128), (226, 198, 160), 1.0, (1, 1, .4), bump=.2, line=.4, patch=((158, 126, 104), .7, .6))
    m('wains', (62, 92, 92), (100, 134, 124), 3, (6, 6, .4), bump=.3, line=.7, patch=((132, 104, 84), 2.0, .7))
    m('loco', (40, 72, 66), (72, 112, 94), 3, rough=.55, metal=.2, bump=.15, patch=((122, 70, 50), 2.6, .62))
    m('smokebox', (34, 28, 38), (66, 52, 58), 4, rough=.6, metal=.3, patch=((120, 68, 48), 3, .68))
    m('chute', (150, 96, 60), (214, 152, 92), 3, (.4, 6, 6), rough=.35, bump=.15, line=.4)
    m('bark', (62, 42, 40), (110, 76, 58), 4, (3, 3, .6), bump=.6, line=.5)


# ---------------------------------------------------------------- 승강장·철길
def platform(x0, x1):
    box('dirt', x0, x1, EDGE + .2, BACK, -.6, -.022, 0)
    box('dirt', x0, x1, EDGE + .03, EDGE + .3, -1.0, -.03, 0)      # 돌 틈으로 빛이 새지 않게
    # 돌판: 크기를 섞고, 틈에 풀
    y = EDGE + .52
    while y < BACK - .38:
        d = min(R.choice([.62, .8, 1.0]), BACK - .36 - y)
        x = x0 - R.random() * 2
        while x < x1:
            w = R.choice([1.1, 1.5, 1.9, 2.5, 3.1])
            if d > .2 and not DOOR - .3 < x < x1 and min(x + w, x1, DOOR) - max(x, x0) > .1:
                box('slab', max(x, x0) + .006, min(x + w, x1, DOOR) - .006, y + .008, y + d - .008, -.35, R.uniform(-.012, .014), .022, .008)
                if R.random() < .3 and x0 + .1 < x < x1 - .1 and not (23.2 < x < 25 and y < 1):
                    tuft(x, y + d * R.random(), -.03, R.randint(4, 12), R.uniform(.1, .3), .08)
            x += w
        y += d
    # 앞뒤 가장자리 마감돌
    for y0, y1, out in ((EDGE - .1, EDGE + .5, -1), (BACK - .36, BACK + .14, 1)):
        x = x0
        while x < x1 - .05:
            w = min(R.uniform(1.15, 1.7), x1 - x)
            box('coping', x + .008, x + w - .008, y0, y1, -.16, R.uniform(.015, .04), .03, .01)
            x += w
    # 닳은 노란 선
    x = x0
    while x < min(x1, DOOR):
        w = R.uniform(.2, 1.1)
        if R.random() < .72:
            quad('paint_line', [(x, EDGE + .6, .024), (x + w, EDGE + .6 + R.uniform(-.01, .01), .024), (x + w - .03, EDGE + .92, .024), (x + .02, EDGE + .92, .024)])
        x += w + R.uniform(.02, .3)
    # 앞면: 돌쌓기
    for z0, z1 in ((-.95, -.66), (-.66, -.4), (-.4, -.16)):
        x = x0
        while x < x1 - .05:
            w = min(R.uniform(.5, 1.2), x1 - x)
            box('stone', x + .012, x + w - .012, EDGE - R.uniform(0, .04), EDGE + .2, z0 + .01, z1 - .01, .03, .012)
            x += w
    for _ in range(int((x1 - x0) * 1.1)):       # 앞면 틈에서 늘어진 풀
        tx = R.uniform(x0, x1)
        for _ in range(R.randint(4, 12)):
            blade((tx + R.gauss(0, .1), EDGE - .06, -.18), -R.uniform(.12, .4), R.uniform(-.15, .1), R.choice(['grass2', 'grass']))
    for _ in range(int((x1 - x0) * 5)):          # 낙엽
        leaf('dead', (R.uniform(x0, x1 if x1 < DOOR else DOOR), R.uniform(EDGE + .4, BACK - .3), .035), R.uniform(.04, .07), (0, 0, 1))


def track(x0, x1, y, z, dense=1.0):
    """y = 두 레일 가운데."""
    box('ballast', x0, x1, y - 2.2, y + 2.2, z - .5, z - .1, 0)
    for _ in range(int((x1 - x0) * 70 * dense)):
        px, py, s = R.uniform(x0, x1), y + R.uniform(-2.1, 2.1), R.uniform(.03, .075)
        ball('ballast', (px, py, z - .1), (s * 1.3, s, s * .8), 6, Euler((0, 0, R.random() * 3)))
    x = x0 + .2
    while x < x1:
        box('sleeper', x, x + .3, y - 1.25, y + 1.25, z - .16, z - .015 + R.uniform(-.015, .015), .02, .012, ((x, y, z), Euler((0, 0, R.uniform(-.025, .025)))))
        x += R.uniform(.68, .76)
    for ry in (y - .74, y + .74):
        box('rail', x0, x1, ry - .085, ry + .085, z - .02, z + .02, .008)
        box('rail', x0, x1, ry - .025, ry + .025, z + .02, z + .13, 0)
        box('rail', x0, x1, ry - .055, ry + .055, z + .13, z + .19, .018)
    for _ in range(int((x1 - x0) * 1.7 * dense)):
        px, py = R.uniform(x0, x1), y + R.uniform(-1.9, 1.9)
        tuft(px, py, z - .1, R.randint(5, 16), R.uniform(.18, .46), .1)
        if R.random() < .3:
            for _ in range(R.randint(3, 8)):
                leaf('white', (px + R.gauss(0, .14), py - .05, z + R.uniform(.12, .34)), .035)


# ---------------------------------------------------------------- 역사(3-2)
def arch_stones(a, b, z1, rise, y, out=.13, n=11, o=.24):
    cx, hw = (a + b) / 2, (b - a) / 2
    for i in range(n):
        a0, a1 = math.pi * i / n + .02, math.pi * (i + 1) / n - .02
        pr = [(cx + hw * math.cos(a0), z1 - rise + rise * math.sin(a0)), (cx + (hw + o) * math.cos(a0), z1 - rise + (rise + o) * math.sin(a0)),
              (cx + (hw + o) * math.cos(a1), z1 - rise + (rise + o) * math.sin(a1)), (cx + hw * math.cos(a1), z1 - rise + rise * math.sin(a1))]
        key = i == n // 2
        prism('stone' if key else 'trim', pr[::-1], y - out - (.05 if key else 0), y + .05)


def slates(x0, x1, y, z, length, pitch, hip_l=0.0, hip_r=0.0):
    """처마 (y, z)에서 올라가는 슬레이트 지붕. hip = 위로 1 갈 때 안으로 드는 양."""
    cy, cz = math.cos(pitch), math.sin(pitch)
    lo, hi = (lambda l: x0 + l * hip_l), (lambda l: x1 - l * hip_r)
    P = lambda x, l, up: (x, y + l * cy - up * cz, z + l * cz + up * cy)
    quad('dark', [P(lo(0), 0, 0), P(hi(0), 0, 0), P(hi(length), length, 0), P(lo(length), length, 0)])
    l, row = 0.0, 0
    while l < length - .05:
        l1 = min(l + .36, length)
        x = lo(l) - (row % 2) * .17
        while x < hi(l) - .02:
            w = R.uniform(.28, .38)
            a, b, t = x + .008, x + w - .008, R.uniform(.05, .075)
            c = lambda v, q: min(max(v, lo(q)), hi(q))
            j = R.uniform(-.012, .012)
            p = [P(c(a, l), l + j, t), P(c(b, l), l + j, t), P(c(b, l1), l1, .02), P(c(a, l1), l1, .02)]
            q = [P(c(a, l), l + j, t - .035), P(c(b, l), l + j, t - .035)]
            if c(b, l) - c(a, l) > .03:
                k.buf('slate').add(p + q, [(0, 1, 2, 3), (4, 5, 1, 0)])
            x += w
        l += .3
        row += 1
    return P


def geraniums(a, b, y, z):
    box('rust', a, b, y - .14, y + .14, z - .12, z + .12, .02)
    n = b - a
    for _ in range(int(115 * n)):
        px, pz = R.uniform(a - .05, b + .05), z + .1 + abs(R.gauss(0, .16))
        leaf('leaf', (px, y + R.gauss(0, .1), pz if R.random() < .75 else z - R.random() * .45), R.uniform(.05, .09))
    for _ in range(int(24 * n)):
        px, pz = R.uniform(a, b), z + .2 + abs(R.gauss(0, .15))
        for _ in range(7):
            leaf('flower', (px + R.gauss(0, .045), y - .12 + R.gauss(0, .05), pz + R.gauss(0, .04)), .04)


def shutter(p, q, y, z0, z1, rt=None):
    for u, v in ((p, p + .08), (q - .08, q)):
        box('green', u, v, y - .06, y, z0, z1, .01, 0, rt)
    zc = z0
    while zc < z1 - .05:
        box('green', p + .07, q - .07, y - .045, y - .005, zc, zc + .105, .008, .003, rt or ((p, y - .02, zc), Euler((math.radians(16), 0, 0))))
        zc += .115


def station_house():
    x0, x1, ez, wy = 14.8, 25.6, 4.7, BACK
    prism('plaster', [(x0, 0), (x1, 0), (x1, ez), (x0, ez)], wy, wy + 3)
    for cx, cz, rx, rz in ((15.4, 3.4, .4, .45), (19.95, 3.3, .3, .6), (22.75, 2.3, .36, .75), (25.15, 2.4, .3, .55), (17.85, 2.1, .24, .5)):   # 벽돌 드러난 곳
        r, z = 0, cz - rz
        while z < cz + rz:
            x = cx - rx - .2 + (r % 2) * .17
            while x < cx + rx + .2:
                if ((x + .15 - cx) / rx) ** 2 + ((z - cz) / rz) ** 2 < R.uniform(.7, 1.15):
                    box('brick', x + .012, x + .318, wy - .055, wy + .05, z + .01, z + .135, .01, .008)
                x += .34
            z += .15
            r += 1
    ops = [(16.05, 17.55, 1.3, 3.45, .5), (18.15, 19.65, 1.3, 3.45, .5), (20.2, 22.2, 0, 3.5, .75), (23.3, 24.8, 1.3, 3.45, .5)]
    for a, b in ((x0 - .05, 20.05), (22.35, x1 + .05)):
        stones(a, b, 0, .95, wy, .14)
        box('trim', a - .03, b + .03, wy - .2, wy, .95, 1.04, .02)
    for sx, s in ((x0, 1), (x1, -1)):
        z, i = 1.05, 0
        while z < ez - .1:
            a, b = sorted((sx - .05 * s, sx + (.42 if i % 2 else .27) * s))
            box('trim', a, b, wy - .08, wy + .05, z + .01, z + .31, .03, .01)
            z += .33
            i += 1
    for i, (a, b, z0, z1, rise) in enumerate(ops):
        prism('dark', k.arch(a, b, z0, z1, rise), wy - .012, wy + .02)
        cx = (a + b) / 2
        arch_stones(a, b, z1, rise, wy)
        z = z0
        while z < z1 - rise - .05:
            for s, e in ((-1, a), (1, b)):
                p, q = sorted((e, e + s * .2))
                box('trim', p, q, wy - .12, wy + .05, z + .01, min(z + .36, z1 - rise), .02, .008)
            z += .36
        if i == 2:
            continue
        prism('glass', k.arch(a + .06, b - .06, z0 + .05, z1 - .06, rise - .03), wy - .03, wy - .02)
        box('woodv', cx - .03, cx + .03, wy - .06, wy - .03, z0, z1 - .05)
        box('wood', a, b, wy - .06, wy - .03, z1 - rise - .03, z1 - rise + .03)
        box('trim', a - .28, b + .28, wy - .34, wy, z0 - .16, z0, .02)
        for d, (p, q) in enumerate(((a + .02, cx - .01), (cx + .01, b - .02))):
            if i == 3 and d == 0:
                continue        # 하나는 떨어져 나가 노을 비친 유리가 보인다
            hang = ((p, wy - .1, z1 - rise - .04), Euler((0, math.radians(-7), math.radians(-16)))) if i == 1 and d == 1 else None
            shutter(p, q, wy - .08, z0 + .04, z1 - rise - .04, hang)
        geraniums(a + .05, b - .05, wy - .48, z0)
    # 사슬 감긴 문
    a, b, z0, z1, rise = ops[2]
    cx = (a + b) / 2
    x = a + .03
    while x < b - .1:
        t = min(abs((x + .12 - cx) / ((b - a) / 2)), .999)
        box('teal', x + .006, min(x + .235, b - .03) - .006, wy - .07, wy - .02, .04, z1 - rise + (rise - .04) * math.sqrt(1 - t * t), .012, .004)
        x += .24
    box('dark', cx - .012, cx + .012, wy - .075, wy, .0, z1 - .1)
    for zz in (.55, 2.35):
        box('teal', a + .08, cx - .05, wy - .11, wy - .06, zz, zz + .2, .015)
        box('teal', cx + .05, b - .08, wy - .11, wy - .06, zz, zz + .2, .015)
    for s in (-1, 1):
        tube('brass', [(cx + s * .16, wy - .1, 1.75), (cx + s * .16, wy - .2, 1.75), (cx + s * .16, wy - .2, 2.0), (cx + s * .16, wy - .1, 2.0)], .024)
    for i in range(15):
        t = i / 14
        p = Vector((cx - .4 + .8 * t, wy - .2, 1.88 - .26 * math.sin(t * math.pi)))
        tube('brass', [p + Vector((.045 * math.cos(q), (.02 if i % 2 else .035) * math.sin(q), .028 * math.sin(q))) for q in [2 * math.pi * w / 8 for w in range(9)]], .012, 5)
    box('brass', cx - .1, cx + .1, wy - .27, wy - .19, 1.38, 1.6, .02)
    box('stone', a - .25, b + .25, wy - .5, wy, 0, .07, .02)
    # 지붕(우진각), 용마루, 굴뚝, 종 탑
    sl, L, hip = math.radians(35), 2.5, .5
    P = slates(x0 - .75, x1 + .75, wy - .55, ez, L, sl, hip, hip)
    for s, e in ((x0 - .75, hip), (x1 + .75, -hip)):
        tube('slate', [P(s + e * L * i / 10, L * i / 10, .07) for i in range(11)], .075)
    x = x0 - .75 + hip * L
    while x < x1 + .75 - hip * L - .02:
        q = min(x + .44, x1 + .75 - hip * L)
        tube('slate', [P(x, L, .07), P(q, L, .07)], .085)
        x += .45
    prism('dark', [(x0, ez - .1), (x1, ez - .1), (x1, ez), (x0, ez)], wy, wy + 3)
    tube('rust', [(x0 - .78, wy - .62, ez - .04), (x1 + .78, wy - .62, ez - .08)], .07)
    tube('rust', [(x1 + .14, wy - .58, ez - .1), (x1 + .14, wy - .12, ez - .5), (x1 + .14, wy - .12, .2), (x1 + .27, wy - .3, .08)], .055)
    for i in range(12):
        for q in range(3):
            box('brick', 17.0 + .27 * q + .006, 17.27 + .27 * q - .006, wy + .75, wy + 1.35, ez + .7 + .14 * i + .006, ez + .7 + .14 * i + .134, .01, .008)
    box('stone', 16.9, 17.91, wy + .65, wy + 1.45, ez + 2.38, ez + 2.5, .02)
    tx, ty, tz = 21.2, wy + 1.55, ez + 1.25
    for s in (-1, 1):
        for q in (-1, 1):
            box('trim', tx + s * .34 - .06, tx + s * .34 + .06, ty + q * .3 - .06, ty + q * .3 + .06, tz, tz + .85, .01)
    box('trim', tx - .46, tx + .46, ty - .42, ty + .42, tz - .1, tz + .12, .02)
    k.buf('slate').add([(tx - .6, ty - .5, tz + .82), (tx + .6, ty - .5, tz + .82), (tx + .6, ty + .5, tz + .82), (tx - .6, ty + .5, tz + .82), (tx, ty, tz + 1.42)],
                       [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)])
    tube('brass', [(tx, ty, tz + .74), (tx, ty, tz + .66), (tx, ty, tz + .5), (tx, ty, tz + .34), (tx, ty, tz + .28)], [.03, .09, .14, .19, .24], 16)
    # 차양
    cz, cy, c0, c1 = 4.1, .72, x0 - .5, 28.2
    tilt = math.atan2(.4, wy - cy)
    x = c0
    while x < c1:
        box('wood', x + .006, x + .234, cy - .25, wy + .02, cz, cz + .05, .01, .004, ((x, cy, cz), Euler((tilt, 0, 0))))
        x += .24
    box('wood', c0, c1, cy - .08, cy + .08, cz - .2, cz, .02)
    x = c0
    while x < c1 - .1:
        prism('wood', [(x + .01, cz + .02), (x + .01, cz - .24), (x + .1, cz - .4), (x + .19, cz - .24), (x + .19, cz + .02)], cy - .3, cy - .26)
        x += .2
    box('trim', c0, c1, cy - .33, cy - .24, cz - .02, cz + .07, .01)
    for px in (15.2, 19.95, 22.75, 27.3):
        tube('iron', [(px, cy, 0), (px, cy, .5), (px, cy, .52), (px, cy, 3.4), (px, cy, cz - .15)], [.1, .1, .065, .055, .07], 12)
        tube('iron', [(px, cy, 2.86), (px, cy, 2.92)], .1, 12)
        box('stone', px - .2, px + .2, cy - .2, cy + .2, 0, .16, .03)
        for s in (-1, 1):
            tube('iron', [(px + s * .04, cy, 2.9)] + [(px + s * (.04 + .72 * math.sin(t)), cy, 2.9 + 1.02 * (1 - math.cos(t))) for t in [math.pi / 2 * i / 8 for i in range(1, 9)]], .03, 6)
            ring('iron', (px + s * .36, cy, 3.68), .13, .018, n=12, k=5)
    for lx in (18.0, 25.2):
        tube('iron', [(lx, 1.5, cz + .2), (lx, 1.5, 3.75)], .014)
        tube('green', [(lx, 1.5, 3.77), (lx, 1.5, 3.67), (lx, 1.5, 3.53)], [.06, .1, .3], 16)
    box('wood', a - .25, b + .25, wy - .16, wy - .05, 3.66, 3.92, .02, .01)
    ivy(15.1, wy, 4.4, 760, .25)
    ivy(25.4, wy, 3.3, 420, .17)
    for _ in range(26):
        tx = R.uniform(x0, x1)
        if not 20 < tx < 22.4:
            tuft(tx, wy - .35 - R.random() * .15, 0, R.randint(6, 18), R.uniform(.2, .55), .1)


# ---------------------------------------------------------------- 물건
def bench(x, y=.42):
    for s in (-1, 1):
        q = x + s * 1.02
        tube('iron', [(q, y - .3, 0), (q, y - .24, .5), (q, y - .3, .92)], .04)
        tube('iron', [(q, y + .3, 0), (q, y + .18, .5), (q, y + .2, .95), (q, y + .34, 1.75)], .04)
        tube('iron', [(q, y - .32, .92), (q, y + .2, .92)], .035)
        tube('iron', [(q, y + .22, 1.32), (q, y - .2, 1.32), (q, y - .3, 1.22), (q, y - .28, .94)], .03)
    for i in range(4):
        box('wood', x - 1.3, x + 1.3, y - .34 + .14 * i, y - .22 + .14 * i, .93, .99, .015, .006)
    for i in range(3):
        box('wood', x - 1.3, x + 1.3, y + .2 + .05 * i, y + .25 + .05 * i, 1.12 + .22 * i, 1.28 + .22 * i, .015, .006)


def lamp_post(x, y=.45, lit=False):
    tube('iron', [(x, y, 0), (x, y, .35), (x, y, .38), (x, y, 3.66)], [.13, .11, .06, .045], 12)
    for z in (.62, 2.0, 3.1):
        tube('iron', [(x, y, z), (x, y, z + .06)], .08, 12)
    for s in (-1, 1):
        ring('iron', (x + s * .2, y, 3.3), .2, .02, n=14, k=5, a0=math.pi * (1 if s > 0 else 0), a1=math.pi * (2.4 if s > 0 else -1.4))
    prism('glass_lit' if lit else 'glass', [(x - .2, 3.68), (x + .2, 3.68), (x + .27, 4.2), (x - .27, 4.2)], y - .2, y + .2)
    for s in (-1, 1):
        tube('iron', [(x + s * .2, y - .21, 3.66), (x + s * .27, y - .21, 4.22)], .02)
    box('iron', x - .24, x + .24, y - .24, y + .24, 3.62, 3.69, .01)
    k.buf('iron').add([(x - .38, y - .34, 4.2), (x + .38, y - .34, 4.2), (x + .38, y + .34, 4.2), (x - .38, y + .34, 4.2), (x, y, 4.52)],
                      [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)])
    ball('iron', (x, y, 4.55), .06, 8)
    if lit:
        k.lamp((x, y - .7, 3.3), 26, (1, .62, .28), .2)


def planter(x, y=1.9, flowers=('white', 'flower', 'white')):
    box('rust', x - .62, x + .62, y - .24, y + .24, 0, .34, .02)
    tuft(x, y, .3, 60, .5, .26)
    for _ in range(46):
        leaf(R.choice(flowers), (x + R.gauss(0, .3), y - .1 + R.gauss(0, .1), .45 + R.random() * .4), .045)


def crate(x, y, z, w, d, h, m='wood'):
    for i in range(4):
        box(m, x - w / 2, x + w / 2, y - d / 2, y - d / 2 + .04, z + h * i / 4 + .01, z + h * (i + 1) / 4 - .01, .01, .006)
    for s in (-1, 1):
        box('woodv', x + s * (w / 2 - .05) - .05, x + s * (w / 2 - .05) + .05, y - d / 2 - .03, y - d / 2 + .01, z, z + h, .01)
    box(m, x - w / 2, x + w / 2, y - d / 2 + .04, y + d / 2, z, z + h, .01)


def suitcase(m, x, y, z, w, d, h, rot=0.0):
    rt = ((x, y, z), Euler((0, 0, rot)))
    box(m, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + h, .05, 0, rt)
    for s in (-1, 1):
        box('rust', x + s * w * .28 - .035, x + s * w * .28 + .035, y - d / 2 - .015, y + d / 2 + .015, z - .005, z + h + .012, .008, 0, rt)
        for t in (z + .03, z + h - .03):
            box('brass', x + s * w * .46 - .05, x + s * w * .46 + .05, y - d / 2 - .02, y - d / 2 + .03, t - .05, t + .05, .01, 0, rt)
    tube('rust', [(x - .12, y - d / 2, z + h * .62), (x - .1, y - d / 2 - .07, z + h * .66), (x + .1, y - d / 2 - .07, z + h * .66), (x + .12, y - d / 2, z + h * .62)], .018, 6)


def churn(x, y, s=1.0):
    tube('zinc', [(x, y, 0), (x, y, .04), (x, y, .85 * s), (x, y, 1.02 * s), (x, y, 1.2 * s), (x, y, 1.24 * s), (x, y, 1.3 * s)], [.25 * s, .27 * s, .27 * s, .15 * s, .15 * s, .2 * s, .17 * s], 20)
    for q in (-1, 1):
        ring('zinc', (x + q * .24 * s, y, .92 * s), .08, .018, n=12, k=5)


def name_sign(x, y=1.5):
    """3-1 역명판. 글자 자리는 비워 둔다."""
    for s in (-1, 1):
        px = x + s * 1.4
        tube('iron', [(px, y, 0), (px, y, .3), (px, y, .32), (px, y, 3.5)], [.11, .1, .065, .055], 12)
        ball('iron', (px, y, 3.55), .1, 10)
        tube('iron', [(px, y, 2.0), (px - s * .5, y, 2.42)], .03, 6)
    z0, z1 = 2.42, 3.4
    box('iron', x - 1.98, x + 1.98, y - .1, y + .02, z0 - .06, z1 + .06, .02)
    box('enamel', x - 1.88, x + 1.88, y - .13, y - .09, z0 + .02, z1 - .02, .01)
    box('blue', x - 1.76, x + 1.76, y - .15, y - .12, z0 + .13, z1 - .13, .01)
    for sx in (-1, 1):
        for zz in (z0 + .075, z1 - .075):
            ball('iron', (x + sx * 1.82, y - .13, zz), .025, 6)
    prism('rust', [(x - 2.1, z1 + .06), (x + 2.1, z1 + .06), (x + 2.0, z1 + .16), (x - 2.0, z1 + .16)], y - .25, y + .15)
    ivy(x - 1.42, y - .05, 3.3, 380, .13)
    for s in (-1, 1):
        tuft(x + s * 1.4, y - .1, 0, 22, .45, .16)


def mailbox(x, y=1.5):
    tube('red', [(x, y, .02), (x, y, .1), (x, y, .12), (x, y, 1.5), (x, y, 1.52), (x, y, 1.6)], [.33, .33, .28, .28, .33, .33], 24)
    tube('red', [(x, y, 1.6), (x, y, 1.68), (x, y, 1.75), (x, y, 1.78)], [.33, .28, .16, .02], 24)
    box('dark', x - .16, x + .16, y - .3, y - .26, 1.26, 1.32, .01)
    box('enamel', x - .1, x + .1, y - .3, y - .26, .88, 1.08, .01)
    tuft(x - .3, y - .2, 0, 14, .3, .1)


def platform_clock(x, y=1.3):
    """멈춘 시계."""
    tube('iron', [(x, y, 0), (x, y, .4), (x, y, .42), (x, y, 4.5)], [.13, .11, .07, .055], 12)
    tube('iron', [(x, y, 4.2), (x + .2, y, 4.55), (x + .5, y, 4.7)], .04, 8)
    cx, cz = x + .5, 5.1
    disc('iron', (cx, y - .14, cz), .5, .28, 36, .02)
    disc('enamel', (cx, y - .17, cz), .42, .04, 36)
    for i in range(12):
        a = math.pi * i / 6
        disc('iron', (cx + .34 * math.sin(a), y - .185, cz + .34 * math.cos(a)), .028 if i % 3 else .04, .02, 8)
    tube('iron', [(cx, y - .2, cz), (cx + .19, y - .2, cz + .08)], .02, 5)
    tube('iron', [(cx, y - .2, cz), (cx - .04, y - .2, cz + .3)], .014, 5)


def bicycle(x, y=1.1):
    r = .5
    for s in (-1, 1):
        c = (x + s * .72, y, r)
        ring('dark', c, r - .03, .03, n=36, k=6)
        ring('zinc', c, r - .08, .012, n=36, k=4)
        for i in range(12):
            a = math.pi * i / 6 + .1
            tube('zinc', [c, (c[0] + (r - .08) * math.cos(a), y, r + (r - .08) * math.sin(a))], .005, 3)
        ring('case2', c, r + .05, .025, n=16, k=6, a0=math.radians(35 if s < 0 else 60), a1=math.radians(170 if s < 0 else 190))
    bb, seat, head = (x - .08, y, .42), (x - .28, y, 1.12), (x + .5, y, 1.14)
    rear, front = (x - .72, y, r), (x + .72, y, r)
    for a, b in ((rear, bb), (rear, seat), (bb, seat), (bb, head), (seat, head), (head, front)):
        tube('case2', [a, b], .028, 6)
    tube('iron', [seat, (seat[0] - .03, y, 1.3)], .02)
    ball('case1', (seat[0] - .05, y, 1.34), (.18, .1, .045), 10)
    tube('iron', [head, (head[0] - .05, y, 1.36), (head[0] - .1, y - .2, 1.4), (head[0] - .2, y - .24, 1.38)], .02)
    ring('iron', (bb[0], y - .06, .42), .13, .02, n=16, k=5)
    for i in range(5):
        ring('case3', (x + .8, y, 1.0 + .07 * i), .2 + .012 * i, .02, 'z', 16, 5)
    for i in range(9):
        leaf('dead', (x + .8 + R.gauss(0, .1), y + R.gauss(0, .08), 1.32), .07, (0, 0, 1))


def cart(x, y=1.15):
    for s in (-1, 1):
        for yy in (y - .5, y + .5):
            c = (x + s * .92, yy, .3)
            ring('iron', c, .26, .035, n=24, k=6)
            for i in range(6):
                a = math.pi * i / 3
                tube('wood', [c, (c[0] + .26 * math.cos(a), yy, .3 + .26 * math.sin(a))], .02, 5)
        tube('iron', [(x + s * .92, y - .55, .3), (x + s * .92, y + .55, .3)], .03)
    for i in range(6):
        box('wood', x - 1.35, x + 1.35, y - .5 + .17 * i, y - .34 + .17 * i, .6, .68, .012, .004)
    tube('iron', [(x + 1.3, y - .3, .62), (x + 1.75, y - .3, .95), (x + 2.05, y - .3, 1.45)], .03)
    tube('iron', [(x + 2.05, y - .4, 1.45), (x + 2.05, y + .3, 1.45)], .035)
    suitcase('case1', x - .55, y, .68, 1.25, .6, .62)
    suitcase('case3', x - .35, y + .02, 1.3, .9, .5, .4, .06)
    crate(x + .78, y, .68, 1.0, .62, .56, 'case2')


def cat(x, y, z):
    """짐수레 상자 위 검은 고양이. 꼬리는 게임(Fx_CatTail)이 흔든다."""
    ball('cat', (x, y, z + .2), (.19, .16, .22), 16)
    ball('cat', (x + .06, y - .02, z + .36), (.13, .12, .2), 14)
    ball('cat', (x + .1, y - .04, z + .6), (.135, .12, .12), 14)
    for s in (-1, 1):
        k.buf('cat').add([(x + .1 + s * .07 - .05, y - .06, z + .67), (x + .1 + s * .07 + .05, y - .06, z + .67), (x + .1 + s * .07, y + .02, z + .67), (x + .1 + s * .09, y - .04, z + .8)],
                         [(0, 1, 3), (1, 2, 3), (2, 0, 3)])
        tube('cat', [(x + .1 + s * .06, y - .08, z + .32), (x + .12 + s * .06, y - .14, z + .03)], .035, 6)
        ball('brass', (x + .1 + s * .05, y - .155, z + .62), (.018, .01, .022), 6)


def flower_pots(x, y=1.2):
    for dx, s in ((-.22, 1.0), (.24, .85), (.02, .7)):
        px, py = x + dx, y + (0 if dx else -.3)
        tube('terracotta', [(px, py, 0), (px, py, .3 * s), (px, py, .3 * s), (px, py, .38 * s)], [.13 * s, .18 * s, .21 * s, .21 * s], 16)
        for _ in range(60):
            leaf('leaf', (px + R.gauss(0, .13), py + R.gauss(0, .1), .45 * s + abs(R.gauss(0, .14))), .07)
        for _ in range(6):
            fx, fz = px + R.gauss(0, .14), .62 * s + R.random() * .2
            for _ in range(7):
                leaf('flower', (fx + R.gauss(0, .04), py - .12, fz + R.gauss(0, .04)), .04)


# ---------------------------------------------------------------- 짐 창고 + 대합실(3-6)
def annex():
    """대합실에 붙은 짐 창고: 낮은 벽돌 벽, 미닫이 나무 문, 창, 외쪽 지붕."""
    x0, x1, wy, ez = 73.6, DOOR - .1, 1.9, 3.75
    z, row = 0.0, 0
    box('brick', x0, x1, wy + .06, wy + .6, 0, ez, 0)
    holes = [(75.0, 76.4, 1.35, 2.95), (76.9, 78.1, 0, 0)]
    while z < ez:
        x = x0 + (row % 2) * .17
        if row % 2:
            box('brick', x0, x0 + .16, wy, wy + .08, z + .008, z + .137, .01, .004)
        while x < x1 - .05:
            b = min(x + .33, x1)
            if not (holes[0][0] - .1 < (x + b) / 2 < holes[0][1] + .1 and holes[0][2] - .05 < z < holes[0][3]):
                box('brick', x + .006, b - .006, wy - R.uniform(0, .012), wy + .08, z + .008, z + .137, .01, .004)
            x += .34
        z += .145
        row += 1
    stones(x0 - .04, x1, 0, .5, wy, .1)
    a, b, h0, h1 = holes[0]
    prism('dark', k.arch(a, b, h0, h1, .35), wy - .02, wy + .1)
    prism('glass', k.arch(a + .05, b - .05, h0 + .05, h1 - .05, .32), wy - .04, wy - .03)
    arch_stones(a, b, h1, .35, wy, .1, 9, .2)
    for t in (a + .47, b - .47):
        box('woodv', t - .025, t + .025, wy - .07, wy - .04, h0, h1 - .06)
    for zz in (1.85, 2.4):
        box('wood', a, b, wy - .07, wy - .04, zz - .025, zz + .025)
    box('trim', a - .25, b + .25, wy - .3, wy, h0 - .14, h0, .02)
    geraniums(a + .1, b - .1, wy - .42, h0 + .02)
    P = slates(x0 - .3, x1 + .1, wy - .5, ez - .02, 2.7, math.radians(34))
    box('trim', x0 - .36, x0 - .26, wy - .5, wy + 1.75, ez - .1, ez + .02, .01, 0, ((x0, wy - .5, ez), Euler((math.radians(34), 0, 0))))
    tube('rust', [(x0 - .3, wy - .57, ez - .06), (x1, wy - .57, ez - .1)], .065)
    ivy(74.0, wy, 3.6, 620, .22)
    for _ in range(12):
        tuft(R.uniform(x0, x1 - .4), wy - .25, 0, R.randint(6, 16), R.uniform(.2, .5), .1)


def waiting_room():
    x0, x1, wy, top = DOOR - .1, 96.3, 2.3, 9.2
    # 마루
    y = EDGE + .5
    while y < wy:
        x = x0 + .3 - R.random() * 3
        while x < x1:
            w = R.choice([2.2, 3.0, 3.8, 4.6])
            box('plank', max(x, x0 + .2) + .006, x + w - .006, y + .006, y + .294, -.1, R.uniform(-.004, .008), .012, .002)
            x += w
        y += .3
    # 뒷벽: 아래는 바랜 청록 판벽, 위는 회벽. 창은 뚫려 하늘이 비친다
    wins = [(81.45, 83.15, 2.35, 5.35, .8), (88.35, 90.05, 2.35, 5.35, .8)]
    wall_holes('cream', x0, x1, 0, top, wy, wy + .35, wins)
    x = x0 + .4
    while x < x1:
        box('wains', x + .006, x + .214, wy - .05, wy, .22, 1.62, .012, .003)
        x += .22
    box('wains', x0, x1, wy - .09, wy, 0, .24, .02)
    box('wood', x0, x1, wy - .12, wy, 1.62, 1.72, .02)
    box('wood', x0, x1, wy - .07, wy, 5.95, 6.08, .02)
    for a, b, h0, h1, rise in wins:
        arch_stones(a, b, h1, rise, wy, .07, 13, .17)
        for s, e in ((-1, a), (1, b)):
            p, q = sorted((e, e + s * .15))
            box('trim', p, q, wy - .07, wy + .02, h0, h1 - rise, .01)
        cx = (a + b) / 2
        for t in (cx - .43, cx, cx + .43):
            box('iron', t - .022, t + .022, wy + .12, wy + .16, h0, h1 - rise + rise * math.sqrt(1 - ((t - cx) / ((b - a) / 2)) ** 2), 0)
        for zz in (3.1, 3.85, h1 - rise):
            box('iron', a, b, wy + .12, wy + .16, zz - .022, zz + .022, 0)
        box('trim', a - .22, b + .22, wy - .3, wy + .1, h0 - .14, h0, .02)
    # 매표창과 멈춘 시계, 빈 시간표 판
    cx = 85.9
    box('wood', cx - 1.25, cx + 1.25, wy - .16, wy, 1.72, 4.35, .02)
    prism('dark', k.arch(cx - .95, cx + .95, 2.1, 4.05, .5), wy - .2, wy - .15)
    for i in range(9):
        t = cx - .84 + .21 * i
        tube('brass', [(t, wy - .24, 2.1), (t, wy - .24, 3.55 + .5 * math.sqrt(max(0, 1 - ((t - cx) / .95) ** 2)) - .04)], .016, 6)
    box('wood', cx - 1.4, cx + 1.4, wy - .5, wy, 1.98, 2.1, .02)
    box('wood', cx - 1.4, cx + 1.4, wy - .3, wy, 4.35, 4.5, .03)
    for s in (-1, 1):
        prism('wood', [(cx + s * 1.2 - .06, 1.5), (cx + s * 1.2 + .06, 1.5), (cx + s * 1.2 + .06, 1.98), (cx + s * 1.2 - .06, 1.98)], wy - .35, wy)
    tube('brass', [(cx + .5, wy - .4, 2.1), (cx + .5, wy - .4, 2.14), (cx + .5, wy - .4, 2.2)], [.1, .1, .02], 12)
    disc('wood', (cx, wy - .16, 5.15), .5, .16, 36, .02)
    disc('enamel', (cx, wy - .19, 5.15), .4, .04, 36)
    for i in range(12):
        a = math.pi * i / 6
        disc('iron', (cx + .32 * math.sin(a), wy - .2, 5.15 + .32 * math.cos(a)), .025, .02, 8)
    tube('iron', [(cx, wy - .22, 5.15), (cx + .17, wy - .22, 5.23)], .018, 5)
    tube('iron', [(cx, wy - .22, 5.15), (cx - .03, wy - .22, 5.43)], .013, 5)
    box('wood', 79.35, 80.85, wy - .08, wy, 2.2, 4.3, .02)
    box('enamel', 79.45, 80.75, wy - .1, wy - .07, 2.3, 4.2, .01)
    for i in range(7):
        box('trim', 79.5, 80.7, wy - .11, wy - .09, 2.5 + .25 * i, 2.52 + .25 * i, 0)
    # 긴 의자, 난로, 등, 들보
    for bx in (82.3, 89.2):
        bench(bx, 1.5)
    sx, sy = 92.7, 1.1
    for s in (-1, 1):
        for q in (-1, 1):
            tube('iron', [(sx + s * .3, sy + q * .22, 0), (sx + s * .25, sy + q * .2, .3)], .035, 6)
    tube('iron', [(sx, sy, .28), (sx, sy, .32), (sx, sy, .5), (sx, sy, 1.0), (sx, sy, 1.4), (sx, sy, 1.44), (sx, sy, 1.5), (sx, sy, 1.56)], [.38, .42, .44, .4, .36, .46, .46, .2], 20)
    for zz in (.52, 1.3):
        ring('rust', (sx, sy, zz), .43 if zz < 1 else .385, .022, 'z', 24, 5)
    box('rust', sx - .2, sx + .2, sy - .47, sy - .38, .58, .95, .02)
    box('ember', sx - .14, sx + .14, sy - .49, sy - .46, .64, .88, .01)
    for i in range(3):
        box('iron', sx - .15 + .13 * i, sx - .12 + .13 * i, sy - .51, sy - .48, .62, .9, 0)
    tube('iron', [(sx, sy, 1.5), (sx, sy, 5.2), (sx + .1, sy + .2, 5.6), (sx + .1, wy + .1, 5.9)], .1, 12)
    for zz in (2.6, 4.0, 5.1):
        ring('rust', (sx, sy, zz), .1, .022, 'z', 14, 5)
    box('stone', sx - .8, sx + .8, sy - .7, sy + .6, 0, .05, .02)
    k.lamp((sx, sy - .8, .7), 26, (1, .45, .16), .15)
    crate(94.0, 1.55, 0, .7, .6, .5)
    for i in range(7):
        tube('bark', [(93.72 + .09 * i, 1.2, .54 + .05 * (i % 2)), (93.74 + .09 * i, 1.9, .55 + .05 * (i % 2))], .05, 7)
    for lx in (84.2, 91.0):
        tube('iron', [(lx, .9, 7.0), (lx, .9, 4.75)], .014)
        tube('green', [(lx, .9, 4.78), (lx, .9, 4.68), (lx, .9, 4.5)], [.07, .12, .36], 18)
        ball('enamel', (lx, .9, 4.5), .09, 10)
    box('woodv', x0, x1, .75, 1.05, 6.6, 6.95, .03)
    for px in (80.2, 84.9, 87.4, 91.6, 95.0):
        prism('woodv', [(px - .13, 5.6), (px + .13, 5.6), (px + .13, 7.4), (px - .13, 7.4)], wy - .16, wy)
        tube('woodv', [(px, wy - .1, 5.75), (px, 1.1, 6.6)], .08, 6)
    # 화면에는 안 보이고 빛만 막는 천장과 오른쪽 벽
    box('dark', x0, x1 + .2, -4.5, wy + .3, 8.0, 8.1, 0, hidden=True)
    box('dark', x1, x1 + .2, -4.5, wy, 0, 8.0, 0, hidden=True)
    box('dark', x0, x1, wy + .4, wy + .5, 5.4, top, 0, hidden=True)      # 창 위 벽 틈으로 빛이 새지 않게
    box('woodv', x0 - .02, x0 + .24, EDGE + .5, wy, -.2, .025, .01)      # 문턱
    # 문 쪽 벽(옆으로 잘린 단면)과 문
    box('brick', x0, x0 + .5, 1.15, wy + .4, 0, top, .01)
    box('brick', x0, x0 + .5, -.3, 1.2, 4.05, top, .01)
    z = 0.0
    while z < top:
        lo = z < 4.0
        for i in range(1 if lo else 2):
            a = x0 - .03 + (0 if lo else .28 * i)
            box('trim' if lo else 'brick', a + .004, a + (.56 if lo else .276), 1.02 if lo else -.36, 1.2, z + .01, z + (.3 if lo else .145), .012, .008)
        z += .31 if lo else .155
    box('woodv', x0 - .06, x0 + .56, -.36, 1.2, 3.85, 4.08, .03)
    box('teal', x0 + .3, x0 + .42, -.1, 1.05, .03, 3.85, .015)
    ball('brass', (x0 + .26, .1, 1.5), .06, 10)
    tube('iron', [(x0 - .02, 1.0, 5.0), (x0 - .4, .9, 5.15), (x0 - .55, .8, 4.95)], .03, 8)       # 문 위 등
    tube('green', [(x0 - .55, .8, 4.98), (x0 - .55, .8, 4.9), (x0 - .55, .8, 4.76)], [.05, .1, .24], 16)
    # 오른쪽 끝: 숲으로 나가는 문설주
    box('brick', 95.75, 96.3, 1.2, wy + .4, 0, top, .01)
    box('woodv', 95.65, 95.8, 1.0, 1.3, 0, 4.3, .02)
    box('woodv', 95.55, 96.3, .9, 1.35, 4.2, 4.45, .02)


# ---------------------------------------------------------------- 옛 선로·객차(3-1 앞)
def end_wall(x, s):
    """승강장이 끊긴 옆면. s = -1이면 왼쪽을 본다."""
    for i, (z0, z1) in enumerate(((LOW - .1, -.62), (-.62, -.36), (-.36, -.13))):
        y = EDGE - .05 + (i % 2) * -.2
        while y < BACK:
            w = R.uniform(.45, .9)
            box('stone', x - .12, x + .12, max(y, EDGE) + .012, min(y + w, BACK) - .012, z0 + .01, z1 - .01, .03, .012)
            y += w
    box('coping', x - .16, x + .16, EDGE - .08, BACK, -.15, .03, .03, .01)


def siding():
    """풀에 묻힌 옛 선로: 하윤이 침목을 밟고 들어온다."""
    track(-1.2, 5.3, .35, LOW + .02, .8)
    box('dirt', -1.2, P0 + .3, EDGE + .1, 6, LOW - .5, LOW - .1, 0)
    for _ in range(1100):
        x, y = R.uniform(-1, P0 - .1), R.uniform(EDGE + .1, 4.6)
        if abs(y) > .5 or R.random() < .1:
            low = y < .9
            tuft(x, y, LOW - .1, R.randint(6, 14), R.uniform(.14, .34) if low else R.uniform(.3, .85), .12, ('grass', 'grass', 'grass2'), .017)
    # 뒤 선로(높이 0)로 올라가는 풀 둑
    k.quad('dirt', [(-1.2, 4.2, LOW - .12), (P0 + .4, 4.2, LOW - .12), (P0 + .4, 6.0, .05), (-1.2, 6.0, .05)])
    for _ in range(900):
        x, y = R.uniform(-1, P0 + .3), R.uniform(4.2, 6.0)
        tuft(x, y, LOW - .12 + (y - 4.2) * .57, R.randint(6, 13), R.uniform(.25, .6), .12, ('grass', 'grass2', 'grass2'), .017)
    for _ in range(170):
        x, y = R.uniform(-1, 7.4), R.choice((R.uniform(1.0, 2.2), R.uniform(-3, -1.2)))
        h = R.uniform(.25, .55)
        tube('grass2', [(x, y, LOW - .1), (x + R.uniform(-.06, .06), y, LOW + h)], .009, 4)
        for i in range(6):
            leaf(R.choice(('white', 'flower', 'white')), (x + R.gauss(0, .04), y - .02, LOW + h + R.gauss(0, .03)), .04)
    # 차막이
    for y in (-.35, 1.05):
        box('woodv', 5.3, 5.55, y - .13, y + .13, LOW - .1, .22, .02); k.beam('wood', (5.5, y, LOW + .9), (6.0, y, LOW - .05), .14, .14)
    box('red', 5.12, 5.32, -.75, 1.45, -.32, .06, .03, .02)
    for y in (-.4, 1.1):
        tube('iron', [(4.92, y, -.13), (5.14, y, -.13)], [.17, .07], 14)
    # 돌계단
    for i in range(6):
        a = 6.1 + .3 * i
        box('coping', a, P0 + .05, -.95, .95, LOW - .1, LOW + .15 * (i + 1), .03, .015)
        if R.random() < .8:
            tuft(a + .03, R.choice((-.8, .8)), LOW + .15 * i, 8, .22, .08)
    for y in (1.02, -1.0):
        prism('stone', [(5.95, LOW - .1), (P0 + .1, LOW - .1), (P0 + .1, .1), (P0 - .1, .1), (6.0, LOW + .12)], y - .02 if y < 0 else y, y + .2 if y > 0 else y + .08, .02)
    end_wall(P0, -1)
    lamp_post(8.5, 1.9)
    coach(-.6, 5.0, 2.15)


def coach(x0, x1, y):
    """버려진 나무 객차: 아래는 붉은 판, 위는 크림색, 깨진 창과 덩굴."""
    b = LOW + .72
    w = x1 - x0
    for c in (x0 + .9, x0 + 1.8, x1 - 1.8, x1 - .9):
        for q in (0,):
            ring('iron', (c, y - .12, LOW + .4), .33, .05, 'y', 28, 6); disc('rust', (c, y - .1, LOW + .4), .3, .05, 24); disc('iron', (c, y - .16, LOW + .4), .08, .08, 12)
    box('smokebox', x0, x1, y - .05, y + 1.6, b - .2, b, .02)
    for c in (x0 + .55, x1 - 2.15):
        box('rust', c, c + 1.6, y - .2, y - .1, LOW + .36, LOW + .5, .01)
    x = x0
    while x < x1 - .02:
        q = min(x + .2, x1)
        box('red', x + .004, q - .004, y, y + .1, b, b + 1.05, .008, .004); x += .2
    box('enamel', x0, x1, y + .02, y + 1.6, b + 1.05, b + 2.25, .01)
    for z in (b + 1.02, b + 2.22):
        box('brass' if z < b + 2 else 'wood', x0 - .03, x1 + .03, y - .05, y + .1, z, z + .08, .01)
    n = 5
    for i in range(n):
        c = x0 + w * (i + .5) / n
        if i == 3:
            box('wood', c - .38, c + .38, y - .04, y + .02, b + .02, b + 2.1, .015); box('dark', c - .24, c + .24, y - .06, y - .03, b + 1.2, b + 1.95, .01); ball('brass', (c + .28, y - .08, b + .95), .04, 8)
            for j in range(3):
                box('iron', c - .4, c + .4, y - .5 + .13 * j, y - .1, b - .6 + .2 * j, b - .56 + .2 * j, .005)
            continue
        box('wood', c - .4, c + .4, y - .03, y + .03, b + 1.17, b + 2.08, .012)
        box('glass_lit' if i == 1 else 'glass', c - .33, c + .33, y - .045, y - .025, b + 1.24, b + 2.01, 0)
        box('wood', c - .33, c + .33, y - .06, y - .03, b + 1.62, b + 1.66, 0)
        if i in (0, 2):                                      # 반쯤 내려온 커튼
            for j in range(7):
                box('flower' if i else 'case3', c - .32 + .09 * j, c - .24 + .09 * j, y - .052, y - .04, b + 1.62 + .05 * math.sin(j * 1.7), b + 2.0, .008)
    for i in range(12):                                      # 둥근 지붕
        a0, a1 = math.pi * i / 12, math.pi * (i + 1) / 12
        f = lambda a: (y + .78 - math.cos(a) * .98, b + 2.26 + math.sin(a) * .42)
        p, q = f(a0), f(a1)
        k.buf('slate').add([(x0 - .15, *p), (x1 + .15, *p), (x1 + .15, *q), (x0 - .15, *q)], [(0, 1, 2, 3)])
    for c in (x0 + 1.2, x0 + 3.4):
        tube('iron', [(c, y + .7, b + 2.6), (c, y + .7, b + 2.84), (c, y + .7, b + 2.86), (c, y + .7, b + 2.96)], [.09, .09, .16, .03], 12)
    ivy(x0 + .5, y, b + 2.1, 620, .3); ivy(x1 - .1, y, b + 1.6, 420, .2)
    k.lamp((x0 + w * .3, y - .5, b + 1.6), 8, (1, .7, .4), .1)


# ---------------------------------------------------------------- 증기기관차와 육교(3-5 뒤)
def loco():
    """승강장 사이에 선 채 잠든 증기기관차. 오른쪽을 본다. 덩굴과 들꽃에 덮였다."""
    y, z = .9, LOW + .1
    f = y - .78                                              # 앞쪽 바퀴 면
    track(P1 - .2, P2 + .2, .55, LOW + .05, 1.1)
    def wheel(x, r, n, big):
        c = (x, f, z + .1 + r)
        ring('red', c, r - .05, .06, 'y', 44, 7); ring('iron', c, r, .035, 'y', 44, 6)
        for i in range(n):
            a = 6.283 * i / n + .2
            tube('red', [c, (x + math.cos(a) * (r - .06), f, c[2] + math.sin(a) * (r - .06))], .028, 6)
        disc('red', (x, f - .05, c[2]), .13 if big else .09, .1, 16)
        if big:
            prism('red', [(x + math.cos(q) * (r - .08), c[2] + math.sin(q) * (r - .08)) for q in [2.4 + 1.5 * i / 8 for i in range(9)]], f - .04, f + .02, .005)
    for x in (55.75, 57.0, 58.25):
        wheel(x, .56, 12, True)
    for x in (59.55, 60.25):
        wheel(x, .3, 8, False)
    for x in (52.35, 53.15, 53.95):
        wheel(x, .33, 8, False)
    box('smokebox', 54.75, 61.0, f + .1, f + 1.4, z + .78, z + .98, .02)
    rz = z + .5
    box('zinc', 55.55, 58.5, f - .2, f - .14, rz - .06, rz + .06, .012)                 # 연결봉
    for x in (55.75, 57.0, 58.25):
        disc('brass', (x, f - .22, rz), .09, .07, 14)
    k.beam('zinc', (57.0, f - .28, rz), (59.3, f - .28, z + .72), .08, .05)
    box('smokebox', 59.2, 60.35, f - .38, f + .2, z + .5, z + .98, .03); disc('iron', (59.8, f - .42, z + .74), .15, .05, 18)
    # 보일러
    cz, r = z + 1.78, .72
    tube('loco', [(55.6, y, cz), (59.35, y, cz)], r, 40)
    tube('smokebox', [(59.35, y, cz), (60.5, y, cz), (60.62, y, cz), (60.7, y, cz)], [r + .03, r + .03, .5, .1], 40)
    for x in (56.4, 57.4, 58.4, 59.3):
        tube('brass', [(x, y, cz), (x + .07, y, cz)], r + .016, 40)
    for a in (-.35, .35):                                    # 난간 관
        tube('brass', [(55.7, y - r - .06, cz + .25), (60.4, y - r - .06, cz + .25)], .02, 6)
    ring('iron', (60.72, y, cz), .4, .03, 'x', 24, 6)
    # 굴뚝·모래통·증기통(육교 아래로 들어간다)
    tube('smokebox', [(59.95, y + .3, cz + .6), (59.95, y + .3, cz + .72), (59.95, y + .3, cz + .8), (59.95, y + .3, cz + 1.1), (59.95, y + .3, cz + 1.12), (59.95, y + .3, cz + 1.2)], [.3, .26, .19, .22, .29, .27], 22)
    tube('brass', [(57.9, y + .2, cz + .6), (57.9, y + .2, cz + .85), (57.9, y + .2, cz + .98), (57.9, y + .2, cz + 1.04)], [.27, .27, .19, .03], 22)
    tube('loco', [(56.7, y + .2, cz + .6), (56.7, y + .2, cz + .82), (56.7, y + .2, cz + .92)], [.24, .24, .08], 20)
    tube('brass', [(56.15, y + .2, cz + .6), (56.15, y + .2, cz + .95), (56.15, y + .2, cz + .97), (56.15, y + .2, cz + 1.02)], [.03, .03, .07, .05], 10)
    # 운전실
    a, b, h = 54.35, 55.75, z + 2.75
    k.wall_holes('loco', a, b, z + .85, h, f, f + .08, [(a + .3, b - .35, z + 1.75, z + 2.45, .12)])
    box('dark', a + .1, b - .1, f + .7, f + .75, z + .9, h, 0); box('loco', b - .08, b, f, f + 1.4, z + .85, h, 0)
    box('brass', a + .26, b - .31, f - .03, f, z + 1.68, z + 1.75, .008); box('brass', a + .3, b - .3, f - .015, f + .01, z + 1.08, z + 1.42, .02)
    prism('smokebox', [(a - .2, h), (b + .2, h), (b + .16, h + .1), (a - .16, h + .1)], f - .12, f + 1.5, .02)
    for i in range(3):
        box('iron', a + .35, a + .85, f - .14, f + .05, z + .12 + .28 * i, z + .16 + .28 * i, .005)
    # 탄수차
    a, b = 51.95, 54.2
    box('smokebox', a, b, f + .02, f + 1.4, z + .74, z + .92, .02)
    box('loco', a, b, f, f + 1.4, z + .92, z + 1.95, .03, .01)
    for q in (z + 1.0, z + 1.84):
        box('brass', a + .08, b - .08, f - .02, f, q, q + .025, .004)
    for x in (a + .08, b - .1):
        box('brass', x, x + .025, f - .02, f, z + 1.0, z + 1.86, .004)
    for _ in range(170):
        x = R.uniform(a + .1, b - .1)
        ball('dark', (x, f + R.uniform(.1, 1.2), z + 1.95 + .28 * math.sin(math.pi * (x - a) / (b - a)) * R.random()), R.uniform(.06, .12), 6)
    # 앞 완충기와 등
    box('red', 60.95, 61.1, f - .1, f + 1.5, z + .6, z + 1.0, .02)
    tube('iron', [(61.1, f + .1, z + .8), (61.3, f + .1, z + .8), (61.32, f + .1, z + .8), (61.38, f + .1, z + .8)], [.06, .06, .17, .17], 16)
    tube('brass', [(60.75, y - .1, cz + .82), (60.98, y - .1, cz + .82)], [.13, .16], 16)
    # 덩굴·풀·꽃
    for x, h, n, w in ((52.3, z + 2.0, 420, .3), (54.5, z + 2.6, 380, .2), (56.9, z + 2.3, 360, .34), (60.3, z + 2.2, 300, .22)):
        ivy(x, f - .05, h, n, w)
    for _ in range(260):
        x, yy = R.uniform(P1 + .1, P2 - .1), R.choice((R.uniform(-2.6, -.4), R.uniform(-.4, .1)))
        tuft(x, yy, LOW - .05, R.randint(6, 14), R.uniform(.2, .5), .12)
        if R.random() < .4:
            for _ in range(5):
                leaf(R.choice(('white', 'flower')), (x + R.gauss(0, .1), yy - .05, LOW + R.uniform(.25, .45)), .04)


def lattice(xa, za, xb, zb, y, h, m='green'):
    """비스듬할 수 있는 철 난간: 위아래 띠 사이에 엇갈린 살."""
    n = max(2, round((xb - xa) / .42))
    at = lambda t, u: (xa + (xb - xa) * t, y, za + (zb - za) * t + u)
    for u, w in ((.06, .09), (h, .08)):
        tube(m, [at(i / 12, u) for i in range(13)], w * .55, 6)
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        tube(m, [at(t0, .06), at(t1, h)], .02, 5); tube(m, [at(t1, .06), at(t0, h)], .02, 5)
        if i % 4 == 0:
            tube(m, [at(t0, 0), at(t0, h)], .035, 6)
    tube(m, [at(1, 0), at(1, h)], .035, 6)


def footbridge():
    """육교: 철 계단 → 기관차 위 다리 → 짐 미끄럼틀. 난간은 뒤쪽만 높다(하윤이 가리지 않게)."""
    y0, y1 = -.72, .95
    xs = (46.9, 51.9)
    n = 17
    for i in range(n):
        x = xs[0] + 5.0 * i / n
        z = BZ * (i + 1) / n
        box('plank', x, x + .36, y0 + .08, y1 - .06, z - .06, z, .012, .004)
        box('iron', x + .3, x + .32, y0 + .1, y1 - .08, z - .2, z - .05, 0)
    for y in (y0, y1 - .06):
        prism('green', [(xs[0] - .15, -.02), (xs[0] + .25, -.02), (xs[1] + .1, BZ - .28), (xs[1] + .1, BZ), (xs[1] - .1, BZ)], y, y + .07, .01)
        for i in range(12):
            t = (i + .7) / 12.4
            ball('iron', (xs[0] + .1 + 5 * t, y - .02, BZ * t - .06), .022, 6)
    lattice(xs[0], .0, xs[1], BZ, y1, 1.02)
    # 다리
    x0, x1 = 51.9, 60.4
    x = x0
    while x < x1 - .02:
        w = min(R.uniform(.18, .24), x1 - x)
        box('plank', x + .006, x + w - .006, y0 + .02, y1, BZ - .08, BZ - R.uniform(0, .012), .012, .003); x += w
    for y in (y0 - .02, y1 - .04):
        box('green', x0, x1, y, y + .07, BZ - .34, BZ - .06, .01)
        for i in range(21):
            ball('iron', (x0 + .2 + .405 * i, y - .02, BZ - .2), .024, 6)
    lattice(x0, BZ, x1, BZ, y1, 1.02)
    # 아치 받침
    for a, b in ((x0, x0 + 1.5), (x1 - 1.5, x1)):
        c = a if a == x0 else b
        s = 1 if a == x0 else -1
        tube('green', [(c + s * 1.4 * math.sin(t), y0, BZ - .34 - 1.2 * (1 - math.cos(t - math.pi / 2 + math.pi / 2)) ) for t in [math.pi / 2 * i / 9 for i in range(10)]][::-1], .045, 7)
    for x in (51.62, 60.75):                                 # 기둥
        for y in (y0 + .1, y1 + .1):
            zt = BZ - .3
            tube('green', [(x, y, LOW if x > 60 else -.05), (x, y, .25), (x, y, .27), (x, y, zt - .2), (x, y, zt)], [.15, .13, .09, .08, .13], 12)
    # 다리 위 등(켜짐)과 화분, 짐
    for x in (52.2, 60.1):
        tube('iron', [(x, y1 + .02, BZ), (x, y1 + .02, BZ + 2.25), (x + .1, y1 - .05, BZ + 2.4), (x + .32, y1 - .1, BZ + 2.4)], .035, 8)
        box('glass_lit', x + .24, x + .42, y1 - .19, y1 - .01, BZ + 2.02, BZ + 2.26, .02); box('iron', x + .2, x + .46, y1 - .23, y1 + .03, BZ + 2.26, BZ + 2.31, .02)
        k.lamp((x + .33, y1 - .5, BZ + 2.1), 18, (1, .66, .32), .15)
    for a, b in ((53.3, 54.5), (56.9, 58.2)):
        geraniums(a, b, y1 - .16, BZ + .98)
    suitcase('case1', 59.0, .55, BZ, .95, .45, .5); suitcase('case2', 59.04, .57, BZ + .5, .7, .38, .36, .08)
    # 짐 미끄럼틀: 닳아 반들거리는 나무 홈통
    pts = [(60.3, BZ - .01), (60.7, BZ - .13), (66.2, .04), (67.1, .0)]
    def at(x):
        for (a, p), (b, q) in zip(pts, pts[1:]):
            if a <= x <= b + 1e-6:
                return p + (q - p) * (x - a) / (b - a)
        return 0
    m = 30
    g = [60.3 + 6.8 * i / m for i in range(m + 1)]
    for a, b in zip(g, g[1:]):
        k.buf('chute').add([(a, y0 + .04, at(a)), (b, y0 + .04, at(b)), (b, y1 - .2, at(b)), (a, y1 - .2, at(a)), (a, y0 + .04, at(a) - .12), (b, y0 + .04, at(b) - .12)], [(0, 1, 2, 3), (4, 5, 1, 0)])
    for y, h in ((y0 - .02, .1), (y1 - .22, .42)):
        for a, b in zip(g[::3], g[3::3]):
            prism('wood', [(a + .006, at(a) - .16), (b - .006, at(b) - .16), (b - .006, at(b) + h), (a + .006, at(a) + h)], y, y + .06, .01)
        tube('brass', [(x, y + .03, at(x) + h + .01) for x in g], .032, 7)
    x = 61.9
    while x < 65.6:
        z = at(x)
        for y in (y0 + .1, y1 - .28):
            box('green', x - .06, x + .06, y - .05, y + .05, -.05, z - .14, .01)
        if z > .9:
            k.beam('green', (x, y0 + .1, .1), (x + 1.0, y0 + .1, at(x + 1.0) - .25), .06, .05)
        x += 1.2


# ---------------------------------------------------------------- 층
def ground():
    siding()
    platform(P0, P1)
    end_wall(P1, 1)
    end_wall(P2, -1)
    platform(P2, 97.5)
    loco()
    footbridge()
    track(-1, 97.5, EDGE - 1.95, -.85)
    track(P0, 73.8, 5.0, -.45)
    for _ in range(420):                      # 뒤 철길 너머 웃자란 풀
        tuft(R.uniform(-.5, 73.4), R.uniform(6.7, 7.3), -.5, R.randint(8, 18), R.uniform(.25, .7), .14, w=.022)
    name_sign(10.9)
    mailbox(13.7)
    station_house()
    bench(24.14, .44)
    tube('brass', [(24.0 + .05 * math.cos(t), .28 + .05 * math.sin(t), .04) for t in [2 * math.pi * i / 10 for i in range(11)]], .015, 5)   # 벤치 밑 열쇠
    tube('brass', [(24.05, .28, .04), (24.22, .3, .04)], .015, 5)
    churn(26.45, 1.5)
    churn(27.0, 1.75, .9)
    crate(17.0, 1.75, 0, 1.15, .8, .75)
    crate(16.75, 1.8, .75, .8, .65, .55)
    for x in (31.1, 38.2, 45.0, 72.6):
        planter(x)
    bench(33.25, .55)
    for x, lit in ((29.5, False), (45.9, True), (67.9, True), (73.0, False)):
        lamp_post(x, lit=lit)
    suitcase('case3', 36.4, 1.5, 0, 1.0, .5, .5)
    ball('white', (41.2, 1.4, .2), .2, 18)
    ball('red', (41.2, 1.39, .2), (.205, .205, .07), 18)
    bicycle(43.2, 1.7)
    cart(69.6)
    cat(70.48, 1.1, 1.24)
    churn(26.45 + 1.3, 1.9)
    platform_clock(71.6, 1.5)
    annex()
    flower_pots(76.1 + .4, 1.05)
    waiting_room()


def near():
    """철길 너머 풀밭: 억새, 끊긴 나무 울타리, 들꽃. 원점 y 0이 화면 706쯤."""
    b = k.z_at(708)
    box('grass2', -1, 82, 0, 2.5, b - 3, b, 0)
    for _ in range(2300):
        tuft(R.uniform(-.5, 81), R.uniform(0, 1.6), b - .02, R.randint(5, 11), R.uniform(.18, .5), .12, ('grass', 'grass', 'grass2'), .014)
    x = 1.0
    while x < 81:
        run = R.uniform(4, 9)
        posts = [x + .75 * i + R.uniform(-.05, .05) for i in range(int(run / .75))]
        tips = []
        for px in posts:
            t = R.uniform(-.08, .08)
            tube('sleeper', [(px, .9, b - .1), (px + t, .9, b + .62)], .035, 6)
            tips.append((px + t * .8, .86, b + .48))
        half = tips[:max(2, int(len(tips) * R.uniform(.5, 1)))]
        tube('sleeper', half, .02, 5)
        tube('sleeper', [(p[0], p[1], p[2] - .22) for p in half], .02, 5)
        x += run + R.uniform(4, 12)
    for _ in range(620):                      # 억새
        px, py, h = R.uniform(-.5, 81), R.uniform(0, 1.5), R.uniform(.5, .95)
        ln = R.uniform(-.32, -.08)
        tube('grass', [(px, py, b), (px + ln * .4, py, b + h * .6), (px + ln, py, b + h)], .007, 4)
        for i in range(7):
            t = i / 7
            leaf('white' if R.random() < .4 else 'grass', (px + ln - .03 - .12 * t, py, b + h + .05 - .16 * t), .035)
    for _ in range(300):
        px = R.uniform(0, 81)
        for _ in range(4):
            leaf(R.choice(['white', 'flower']), (px + R.gauss(0, .15), R.uniform(0, .4), b + R.uniform(.15, .4)), .026)


def mid():
    """철길 너머 옆 선로: 큰 나무, 급수탑, 신호소, 버려진 화차. 3-4(해) 앞은 비운다."""
    b = k.z_at(716)
    zf = lambda x, y: b + .08 * k.wave(x, (1, .5, 0), (.6, 1.3, 2))
    k.land('grass2', 66, 0, 3.0, zf, .4)
    for _ in range(900):
        tuft(R.uniform(0, 66), R.uniform(0, 2.8), b, R.randint(4, 9), R.uniform(.12, .32), .1, w=.014)
    oak = [k.tree_mesh('oakA', 3.2, k.OAK, 900, .11, seed=3), k.tree_mesh('oakB', 3.0, [(-x, y, z, r) for x, y, z, r in k.OAK], 900, .11, ('leaf2', 'leaf'), seed=9)]
    pop = k.tree_mesh('pop', 3.6, k.POPLAR, 2600, .1, seed=5)
    bush = k.tree_mesh('bush', .8, k.BUSH, 260, .1, trunk=.03, seed=6)
    L = lambda world: ((world - 960) * .6 + 960) / 100     # 장소 x → 이 층의 x(그 자리에 섰을 때 화면 가운데)
    for wx, p, s in ((150, oak[0], .85), (1100, pop, .95), (1330, pop, .8), (5000, oak[1], .95), (6050, pop, 1.0), (6260, pop, .82), (7900, oak[0], .9), (8600, pop, 1.0), (9500, oak[1], 1.0)):
        k.place_tree(p, L(wx), 1.9, b, s)
    for _ in range(46):
        x = R.uniform(0, 66)
        if abs(x - L(3850)) > 5:
            k.place_tree(bush, x, R.uniform(1.6, 2.7), b, R.uniform(.6, 1.2))
    # 급수탑
    wx = L(5400)
    for sx in (-1, 1):
        for sy in (0, 1):
            tube('woodv', [(wx + sx * .42, 1.2 + sy * .8, b), (wx + sx * .32, 1.3 + sy * .6, b + 1.75)], .05, 6)
    for z in (.5, 1.1):
        tube('woodv', [(wx - .4, 1.2, b + z), (wx + .38, 1.22, b + z + .5)], .025, 5)
        tube('woodv', [(wx + .4, 1.2, b + z), (wx - .38, 1.22, b + z + .5)], .025, 5)
    tube('wood', [(wx, 1.6, b + 1.75), (wx, 1.6, b + 1.8), (wx, 1.6, b + 2.75)], [.62, .58, .54], 22)
    for z in (1.95, 2.3, 2.62):
        ring('iron', (wx, 1.6, b + z), .57, .02, 'z', 24, 5)
    tube('slate', [(wx, 1.6, b + 2.74), (wx, 1.6, b + 2.78), (wx, 1.6, b + 3.25)], [.6, .66, .04], 22)
    tube('iron', [(wx + .5, 1.5, b + 1.95), (wx + .95, 1.4, b + 1.8), (wx + 1.0, 1.4, b + 1.4)], .045, 8)
    # 신호소
    sx = L(6750)
    box('brick', sx - .85, sx + .85, 1.2, 2.4, b, b + 1.35, .02)
    box('green', sx - .95, sx + .95, 1.05, 2.5, b + 1.35, b + 1.45, .02)
    box('glass_lit', sx - .85, sx + .85, 1.18, 2.4, b + 1.5, b + 2.1, .01)
    for i in range(6):
        box('white', sx - .87 + .34 * i, sx - .81 + .34 * i, 1.14, 1.2, b + 1.45, b + 2.12, 0)
    box('white', sx - .87, sx + .87, 1.14, 1.2, b + 1.78, b + 1.82, 0)
    k.buf('slate').add([(sx - 1.05, .95, b + 2.12), (sx + 1.05, .95, b + 2.12), (sx + 1.05, 2.65, b + 2.12), (sx - 1.05, 2.65, b + 2.12), (sx - .4, 1.8, b + 2.75), (sx + .4, 1.8, b + 2.75)],
                       [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (3, 2, 1, 0)])
    for i in range(7):
        box('wood', sx + .95 + .16 * i, sx + 1.14 + .16 * i, 1.2, 1.6, b + 1.3 - .19 * i, b + 1.35 - .19 * i, 0)
    tube('wood', [(sx + .95, 1.2, b + 1.75), (sx + 2.1, 1.2, b + .4)], .025, 5)
    # 화차
    wx, b = L(2700), b + .24      # 풀 위로 바퀴가 보이게 둑 위에
    for i in range(-1, 2, 2):
        for q in (-.42, .42):
            c = (wx + i * 1.15 + q * .6, 1.0, b + .18)
            ring('iron', c, .15, .04, n=18, k=6)
            disc('rust', (c[0], .98, c[2]), .13, .04, 16)
    box('iron', wx - 1.85, wx + 1.85, 1.0, 1.9, b + .32, b + .44, .01)
    for i in range(18):
        box('red', wx - 1.8 + .2 * i + .005, wx - 1.6 + .2 * i - .005, .95, 1.0, b + .44, b + 1.55, .005, .004)
    box('red', wx - 1.8, wx + 1.8, 1.0, 1.9, b + .44, b + 1.55, .01)
    box('rust', wx - .55, wx + .55, .9, .95, b + .46, b + 1.5, .01)
    for s in (-1, 1):
        tube('rust', [(wx + s * .65, .93, b + .5), (wx + s * 1.75, .93, b + 1.45)], .025, 5)
    prism('slate', [(wx - 1.92, b + 1.55), (wx + 1.92, b + 1.55), (wx + 1.88, b + 1.68), (wx - 1.88, b + 1.68)], .85, 2.0)
    b -= .24
    # 신호기
    for wx, up in ((4650, .5), (7350, -.1)):
        x = L(wx)
        tube('iron', [(x, 1.0, b), (x, 1.0, b + 2.3)], .035, 8)
        box('red', x - .62, x, .93, .97, b + 2.05, b + 2.2, .005, 0, ((x, .95, b + 2.12), Euler((0, up, 0))))
        ball('iron', (x, 1.0, b + 2.34), .06, 8)
    # 낮은 옆 선로
    for y in (.75, 1.15):
        box('rail', -1, 67, y - .02, y + .02, b + .02, b + .1, 0)


def _fields(w, zf, y0, y1, avoid, tree, bush, n):
    """밭 경계의 산울타리와 외딴 나무."""
    x = -1.0
    while x < w:
        lean = R.uniform(-.6, .6)
        d = y0 + .4
        while d < y1:
            px = x + lean * (d - y0) + R.uniform(-.05, .05)
            k.place_tree(bush, px, d, zf(px, d) - .02, R.uniform(.45, .8))
            d += .3
        x += R.uniform(2.4, 5.5)
    for yy in (y0 + (y1 - y0) * .4, y0 + (y1 - y0) * .75):
        x = -1.0
        while x < w:
            if R.random() < .8:
                k.place_tree(bush, x, yy + .15 * math.sin(x), zf(x, yy) - .02, R.uniform(.4, .8))
            x += R.uniform(.22, .4)
    for _ in range(n):
        px, py = R.uniform(0, w), R.uniform(y0 + .5, y1)
        if abs(px - avoid) > 3:
            k.place_tree(tree, px, py, zf(px, py) - .03, R.uniform(.7, 1.15))


def _house(x, y, z, s, lit=False):
    w, d, h = .5 * s * R.uniform(.8, 1.3), .4 * s, .32 * s
    box('plaster', x - w / 2, x + w / 2, y, y + d, z - .1, z + h, 0)
    k.buf('rust').add([(x - w * .58, y - .03, z + h), (x + w * .58, y - .03, z + h), (x + w * .58, y + d, z + h), (x - w * .58, y + d, z + h), (x - w * .5, y + d / 2, z + h * 1.9), (x + w * .5, y + d / 2, z + h * 1.9)],
                      [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])
    for q in (-.22, .18):
        box('glass_lit' if lit else 'dark', x + w * q - .03 * s, x + w * q + .03 * s, y - .01, y, z + .1 * s, z + .2 * s, 0)


def hills():
    """구릉: 조각보 밭, 산울타리, 외딴 나무, 농가, 전신주."""
    b = k.z_at(780)
    zf = lambda x, y: b + .1 * k.wave(x, (1, .35, 1), (.5, .9, 0)) + .07 * y * math.sin(x * .22 + 1.2) * .5
    k.land('field', 55, 0, 4.6, zf)
    tree = k.tree_mesh('t', .8, k.OAK, 170, .05, seed=11)
    bush = k.tree_mesh('bh', .3, k.BUSH, 60, .045, trunk=.03, seed=12)
    sunx = ((3850 - 960) * .45 + 960) / 100
    _fields(55, zf, 0, 4.6, sunx, tree, bush, 60)
    for x, y in ((8.2, 3.6), (8.9, 3.9), (31.5, 3.2), (32.4, 3.6), (45.0, 3.8)):
        _house(x, y, zf(x, y), 1.0, True)
    prev = None
    for i in range(23):
        x, y = .6 + 2.45 * i, 2.7
        z = zf(x, y)
        tube('iron', [(x, y, z), (x, y, z + .85)], .016, 5)
        tube('iron', [(x - .11, y, z + .76), (x + .11, y, z + .76)], .012, 4)
        if prev:
            tube('iron', [tuple(Vector(prev).lerp(Vector((x, y, z + .78)), t) - Vector((0, 0, .1 * math.sin(t * math.pi)))) for t in [j / 10 for j in range(11)]], .005, 3)
        prev = (x, y, z + .78)
    for _ in range(30):                       # 볏단
        x, y = R.uniform(0, 54), R.uniform(.6, 4)
        ball('grass', (x, y, zf(x, y) + .06), (.09, .09, .1), 8)


def far():
    """먼 언덕: 마을과 첨탑, 돌다리(철교), 나무 무리."""
    b = k.z_at(735)
    zf = lambda x, y: b + .12 * k.wave(x, (1, .3, 2), (.5, .7, 0)) + .03 * y
    k.land('field', 43, 0, 4.0, zf)
    tree = k.tree_mesh('t', .5, k.OAK, 110, .04, seed=21)
    bush = k.tree_mesh('bh', .2, k.BUSH, 40, .035, trunk=.03, seed=22)
    sunx = ((3850 - 960) * .3 + 960) / 100
    _fields(43, zf, 0, 4.0, sunx, tree, bush, 90)
    for cx in (11.0, 32.5):
        for _ in range(17):
            x, y = cx + R.gauss(0, 1.1), R.uniform(2.4, 3.9)
            _house(x, y, zf(x, y), .55, R.random() < .4)
        z = zf(cx, 3.6)
        box('plaster', cx - .1, cx + .1, 3.5, 3.7, z, z + .62, 0)
        k.buf('slate').add([(cx - .12, 3.48, z + .62), (cx + .12, 3.48, z + .62), (cx + .12, 3.72, z + .62), (cx - .12, 3.72, z + .62), (cx, 3.6, z + 1.12)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
    x0 = 23.2
    z = zf(x0 + 3, 3.4) - .1
    wall_holes('stone', x0, x0 + 6.6, z, z + .95, 3.3, 3.5, [(x0 + .15 + .72 * i, x0 + .7 + .72 * i, z, z + .78, .27) for i in range(9)], .04)
    box('stone', x0 - .1, x0 + 6.7, 3.25, 3.55, z + .95, z + 1.02, 0)


def mats_field():
    """밭: 조각보처럼 칸마다 다른 색(보로노이)."""
    import bpy
    m = k.mat('field', (150, 120, 70), (214, 164, 92), 2, line=0, vary=0)
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    g = nt.nodes.new('ShaderNodeNewGeometry')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.32, .7, 0); mp.inputs['Rotation'].default_value = (0, 0, .25)
    v = nt.nodes.new('ShaderNodeTexVoronoi'); v.distance = 'CHEBYCHEV'
    sp = nt.nodes.new('ShaderNodeSeparateColor')
    rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.interpolation = 'CONSTANT'
    cols = [(196, 148, 80), (132, 128, 72), (222, 178, 100), (164, 116, 78), (150, 150, 88), (206, 150, 96)]
    e = rp.color_ramp.elements
    e[0].color, e[1].color, e[1].position = k.lin(*cols[0]), k.lin(*cols[1]), 1 / 6
    for i, c in enumerate(cols[2:]):
        n = e.new((i + 2) / 6)
        n.color = k.lin(*c)
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 6; wv.inputs['Distortion'].default_value = 2
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'; mx.inputs[0].default_value = .22
    nt.links.new(g.outputs['Position'], mp.inputs[0]); nt.links.new(mp.outputs[0], v.inputs['Vector']); nt.links.new(g.outputs['Position'], wv.inputs['Vector'])
    nt.links.new(v.outputs['Color'], sp.inputs[0]); nt.links.new(sp.outputs[0], rp.inputs[0])
    nt.links.new(rp.outputs[0], mx.inputs[6]); nt.links.new(wv.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], bs.inputs['Base Color'])


# ---------------------------------------------------------------- 빛과 작업 목록(render.py가 읽는다)
def light(kind):
    warm, cool = (1, .58, .28), (.55, .5, 1)
    if kind == 'left':                        # 해가 오른쪽에
        k.sun((-1, .40, -.36), 10, warm); k.sky((96, 84, 168), (255, 176, 130), .5)
    elif kind == 'back':                      # 해가 뒤에: 그림자가 앞으로 눕는다
        k.sun((.12, -1, -.34), 4.2, (1, .54, .26)); k.sky((128, 100, 172), (176, 116, 160), .7)
        k.sun((.3, .9, -.5), 1.1, (1, .66, .6), 1.0)
    elif kind == 'right':                     # 해가 왼쪽에
        k.sun((1, .40, -.36), 10, warm); k.sky((255, 176, 130), (96, 84, 168), .5)
    elif kind == 'room':                      # 창으로 드는 빛만
        k.sun((.42, -1, -.86), 17, (1, .60, .30), .02); k.sky((206, 150, 136), (150, 116, 160), 1.5)
    elif kind == 'far':
        k.sun((-.35, -1, -.42), 8, warm); k.sky((150, 110, 170), (220, 150, 150), .8)


HAZE = (246, 178, 138)
JOBS = {
    # 층: 폭, 조각 수, 만드는 함수, [(빛, x0, x1)] — 겹친 구간은 서로 섞는다
    'ground': dict(width=W, tiles=2, build=ground, parts=[('left', 0, 1550), ('left', 1550, 3150), ('back', 2850, 4600), ('right', 4300, 6100), ('right', 6100, 7900), ('room', 7820, W)]),
    'near': dict(width=8080, build=near, parts=[('far', 0, 4040), ('far', 4040, 8080)], haze=(HAZE, .2)),
    'mid': dict(width=6544, build=mid, parts=[('far', 0, 3272), ('far', 3272, 6544)], haze=(HAZE, .3)),
    'hills': dict(width=5392, build=hills, parts=[('far', 0, 5392)], haze=((240, 168, 146), .5), lines=.5),
    'far': dict(width=4240, build=far, parts=[('far', 0, 4240)], haze=((236, 160, 150), .66), lines=.35),
}


def setup():
    materials()
    mats_field()


def finish(layer, img, P, s, mask):
    """붓질 뒤 손질: 빛줄기, 앞쪽 그늘, 대합실 위쪽 어둠."""
    if layer != 'ground':
        return img
    for x in (8230, 8920):
        img = P.glow(img, [(x - 80, 330), (x + 80, 330), (x + 330, 900), (x - 10, 900)], (255, 170, 96), .2, 30, s)
    img = P.shade(img, 900, 1080, .5, (36, 20, 42), s)
    x0 = int(7850 * s)
    img[:, x0:] = P.shade(img[:, x0:], 260, -60, .6, (34, 20, 36), s)
    return img
