"""강 위(7-6). 시간을 알 수 없는 흰 금빛 속을 배가 저절로 흘러간다. 끝(오른쪽)에 빛이 있다.

자리(게임과 같게): 배는 y 810 물 위를 x 1100 → 6500으로 지난다. 물에 비친 셋·배는 게임이 그리므로 그 아래(y 810~960)는 비워 둔다.
강 건너 y 196~650은 지나온 장소가 비치는 자리라 비워 둔다. 떠 있는 꽃 등불 (2350, 842)·(3980, 838)·(5520, 846).
나루터(ferry)와 같은 강이라 재질과 백합을 그대로 쓴다.
"""
import math

from mathutils import Vector

import ferry
import kit as k
import riverside as rv
from kit import R, ball, quad, tube, tuft

W = 7696
WZ = 0.0
BACK = 40           # 물 뒤 끝: 화면 위로 벗어나게 멀리 둔다(물 끝 선이 비치지 않게). 윗물은 finish가 지운다
LIGHTS = ((23.5, 842, 1.3), (39.8, 838, 1.1), (55.2, 846, 1.4))
SMALL = ((11.8, 790, 1.0), (26.5, 782, .85), (35.2, 800, 1.1), (44.6, 786, .9), (50.4, 796, 1.05))   # 가까운 물에 떠 가는 작은 등(near 층)
TINY = ((9.2, 722, .7), (19.6, 716, .55), (28.4, 726, .75), (37.6, 718, .6), (40.4, 728, .7))      # 먼 물의 작은 등(mid 층)
SUN = 6920


def setup():
    ferry.setup()
    m = k.mat
    m('pad', (116, 150, 122), (160, 188, 144), 2, rough=.35, line=.35, vary=.16)
    m('reed2', (120, 142, 112), (166, 176, 128), 2, line=.15)
    m('paper', (246, 232, 208), (255, 246, 226), 2, line=.4, emit=((255, 222, 164), .55))
    m('flame', (255, 226, 150), (255, 236, 180), 1, line=0, emit=((255, 214, 130), 2.4))
    k.water('water', (92, 120, 146), (112, 142, 166), bump=.14, rough=.09)
    rv.WZ = WZ


def petals(n, y0, y1, w):
    for _ in range(n):
        x, y = R.uniform(0, w), R.uniform(y0, y1)
        s = R.uniform(.05, .09)
        ferry.petal('petal', Vector((x, y, WZ + .01)), Vector((math.cos(x * 9), math.sin(x * 9), 0)), Vector((0, 0, 1)), s * 1.8, s * .5, .2)


def lantern(x, sy, s, pad=True):
    """꽃잎 종이 등: 받침 잎 위에 흰 꽃잎, 가운데 작은 불."""
    y = (810 - sy) / 100 / k.SN
    c = Vector((x, y, WZ + .05))
    if pad:
        rv.pad(x, y, .3 * s)
    for n, ln, up, q in ((9, .3, .55, 0), (8, .25, 1.1, .4)):
        for i in range(n):
            a = 6.283 * i / n + q
            ferry.petal('paper', c, Vector((math.cos(a), math.sin(a), 0)), Vector((0, 0, up)), ln * s, .075 * s, .15)
    ball('flame', tuple(c + Vector((0, -.02, .13 * s))), (.04 * s, .04 * s, .075 * s), 9)


def ground():
    quad('water', [(-1, -12.5, WZ), (78, -12.5, WZ), (78, BACK, WZ), (-1, BACK, WZ)])
    for q in LIGHTS:
        lantern(*q)
    x = 1.0
    while x < 77:                                              # 맨 아래쪽 수련 무리(비친 배 아래)
        rv.pads(x, R.uniform(-10.4, -8.2), R.randint(3, 8), R.uniform(1.0, 2.1), R.randint(0, 3))
        x += R.uniform(3.0, 7.5)
    petals(150, -11, -1.2, 77)


def near():
    quad('water', [(-1, -6, WZ), (66.5, -6, WZ), (66.5, BACK, WZ), (-1, BACK, WZ)])
    x = 1.5
    while x < 65:
        q = R.random()
        if q < .6:
            rv.pads(x, R.uniform(.5, 1.7), R.randint(3, 9), R.uniform(.8, 1.6), R.randint(1, 3))
        else:
            for _ in range(R.randint(12, 26)):
                px, py, h = x + R.gauss(0, .4), 1.3 + R.gauss(0, .16), R.uniform(.35, .85)
                tube(R.choice(('reed', 'reed2')), [(px, py, -.05), (px - .05 * h, py, h * .6), (px - .16 * h, py, h)], [.014, .011, .005], 4)
                if R.random() < .3:
                    tube('head', [(px - .15 * h, py, h * .96), (px - .18 * h, py, h + .16)], .028, 6)
            rv.pads(x + .6, 1.0, 4, .9, 1)
        x += R.uniform(3.4, 8.5)
    for q in SMALL:
        lantern(*q)


ISLES = ((5.5, 1.5), (15.5, 1.0), (24.0, 1.7), (33.0, 1.1), (43.0, 1.4))


def mid():
    """백합이 핀 작은 섬들(낮게 — 비친 장소를 가리지 않게)."""
    quad('water', [(-1, -8, WZ), (55, -8, WZ), (55, BACK, WZ), (-1, BACK, WZ)])
    for q in TINY:
        lantern(*q, pad=False)
    for x, s in ISLES:
        y = 3.3
        ball('turf', (x, y, -.06), (s, .5, .2), 28)
        for a in range(9):
            k.rock('rock', (x + s * 1.02 * math.cos(.7 * a), y + .52 * math.sin(.7 * a), 0), R.uniform(.05, .13), .6)
        for _ in range(int(70 * s)):
            px, py = x + R.gauss(0, s * .42), y + R.gauss(0, .2)
            tuft(px, py, .06, 6, R.uniform(.1, .3), .08, ('grass', 'grass2', 'reed2'), .011)
        for _ in range(int(13 * s)):
            ferry.lily(x + max(-.8, min(.8, R.gauss(0, .4))) * s, y - .1 + R.gauss(0, .16), .06, R.uniform(.34, .62), .13, R.randint(1, 3))
        for _ in range(int(14 * s)):
            h = R.uniform(.3, .62)
            px = x + R.choice((-1, 1)) * R.uniform(.7, 1.1) * s
            tube('reed', [(px, y, -.02), (px - .05 * h, y, h * .6), (px - .14 * h, y, h)], [.011, .009, .004], 4)


def far():
    """안개에 잠긴 강 건너 물과 아주 낮은 풀숲."""
    b = k.z_at(652)
    f = lambda x, y: b + .03 * k.wave(x, (1, .7, 2), (.6, 1.6, 0)) + .02 * y
    k.land('turf', 37.5, 0, .8, f)
    bush = k.tree_mesh('b', .26, k.BUSH, 90, .035, trunk=.02, seed=7)
    x = 0
    while x < 37.5:
        k.place_tree(bush, x, .5, f(x, .5) - .03, R.uniform(.35, .9))
        x += R.choice((R.uniform(.1, .3), R.uniform(.1, .3), R.uniform(.8, 2.6)))
    quad('water', [(-1, -16, b - .05), (38, -16, b - .05), (38, .15, b - .05), (-1, .15, b - .05)])


def boat(part):
    """셋이 탄 나룻배(나루터와 같은 배)를 뒤(prop_boat_back)와 앞 뱃전(prop_boat_front) 두 장으로. 물 아래는 비워 낸다."""
    def build():
        ferry.boat(part)
        m = k.mat('hold', (0, 0, 0), (0, 0, 0), line=0)
        nt = m.node_tree
        nt.links.new(nt.nodes.new('ShaderNodeHoldout').outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
        quad('hold', [(5, -6, ferry.WZ), (25, -6, ferry.WZ), (25, 9, ferry.WZ), (5, 9, ferry.WZ)])
    return build


def boat_cam(a, b):
    """배 가운데(14.8)를 1.2배로. 화면 y는 540을 중심으로 커진다."""
    import bpy
    k.camera(10.3, 19.3)
    bpy.context.scene.camera.data.ortho_scale /= 1.2


def light(kind):
    ferry.light(kind)


P4 = lambda w, n: [('day', w * i // n, w * (i + 1) // n) for i in range(n)]
JOBS = {
    'ground': dict(width=W, build=ground, parts=P4(W, 4), mask=('water',)),
    'near': dict(width=6544, build=near, parts=P4(6544, 3), lines=.6, mask=('water',)),
    'mid': dict(width=5392, build=mid, parts=P4(5392, 2), lines=.5, mask=('water',)),
    'boat_back': dict(width=900, build=boat('back'), parts=[('day', 0, 900)], sprite=('prop_boat_back', 560, 960), camera=boat_cam),
    'boat_front': dict(width=900, build=boat('front'), parts=[('day', 0, 900)], sprite=('prop_boat_front', 560, 960), camera=boat_cam),
    'far': dict(width=3664, build=far, parts=P4(3664, 1), lines=.3, mask=('water',)),
}
LIGHT, WHITE, DEEP = (255, 240, 206), (248, 245, 236), (112, 132, 160)


def finish(layer, img, P, s, mask):
    import numpy as np
    x, y = P.grid(img, s)
    if layer.startswith('boat'):
        img = P.tint(img, LIGHT, np.full_like(x, .1))
        return P.halo(img, 805, 679, 84, (255, 214, 140), .45, s) if layer == 'boat_back' else P.tint(img, (70, 84, 104), .5 * P.ramp(y, 840, 925))
    sc = {'ground': 1.0, 'near': .8, 'mid': .6, 'far': .3}[layer]
    sun = (SUN - 960 - 520) * sc + 960 + 520                    # 배가 다 갔을 때 화면 오른쪽
    g = np.exp(-((x - sun) / (900 * sc + 400)) ** 2)
    path = lambda y0, y1, w0, w1: np.exp(-((x - sun) / (w0 + (w1 - w0) * P.ramp(y, y0, y1))) ** 2) * P.ramp(y, y0 - 4, y0 + 10)
    calm = lambda k_: lambda *_: mask * k_
    top = {'ground': 806, 'near': 758, 'mid': 690, 'far': 652}[layer]
    dry = 1 - mask
    if layer != 'far':                                           # 뒷물과 이어지게 위쪽 물을 지운다
        img = P.fade(img, 1 - mask * (1 - P.ramp(y, top, top + 70)))
    # 물색은 층이 달라도 한 결로: 지평선은 흰빛, 앞으로 올수록 짙은 청회색
    deep = P.ramp(y, 670, 1070)
    img = P.tint(img, WHITE, mask * .74 * (1 - deep) ** 1.5)
    img = P.tint(img, DEEP, mask * .5 * deep)
    img = P.tint(img, LIGHT, mask * .46 * g * (1 - .7 * deep))
    if layer == 'ground':
        img = P.streaks(img, (255, 244, 214), calm(.85 * path(820, 1080, 420, 760)), 21, (170, 7), s)
        img = P.streaks(img, (236, 242, 248), calm(.2 * P.ramp(y, 820, 900)), 27, (260, 6), s)
        for cx, sy, q in LIGHTS:
            img = P.halo(img, cx * 100, sy - 12, 80 * q, (255, 214, 140), .42, s)
        return img
    if layer == 'near':
        img = P.tint(img, WHITE, dry * (.1 + .2 * P.ramp(y, 800, 740)))
        img = P.tint(img, LIGHT, dry * .3 * g)
        img = P.streaks(img, (255, 246, 222), calm(.85 * path(760, 1080, 300, 560)), 22, (140, 5), s)
        for cx, sy, q in SMALL:
            img = P.halo(img, cx * 100, sy - 7, 46 * q, (255, 214, 140), .4, s)
        return img
    if layer == 'mid':
        img = P.tint(img, WHITE, dry * .2)
        img = P.tint(img, LIGHT, dry * .4 * g)
        img = P.streaks(img, (255, 248, 228), calm(.9 * path(696, 960, 160, 420)), 23, (120, 4), s)
        for cx, sy, q in TINY:
            img = P.halo(img, cx * 100, sy - 5, 34 * q, (255, 214, 140), .4, s)
        return P.mist(img, WHITE, lambda x, y: np.exp(-((y - 742) / 16) ** 2) * .34, 6, (800, 40), .8, scale=s)
    img = P.tint(img, WHITE, dry * .5)
    img = P.tint(img, LIGHT, .5 * g + .1)
    return P.mist(img, WHITE, lambda x, y: np.exp(-((y - 656) / 16) ** 2) * .8, 7, (700, 34), .8, scale=s)
