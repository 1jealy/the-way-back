"""손그림 컷신 자리(그림 담당의 손그림이 오기 전까지): 0-1 사고 뒤 길가(cut_accident), 7-7 빛 속으로(cut_boat). 1920x1080, 원근 카메라.

그림을 담당이 그려 assets/art/cut/에 넣으면 게임은 그것을 먼저 쓴다(CutscenePlayer.find_art).
0-1에는 사람도 하윤의 물건도 그리지 않는다(반전). 7-7은 셋의 뒷모습만 보인다.
"""
import math

from mathutils import Euler, Vector

import ferry
import kit as k
import riverside as rv
from kit import R, ball, box, disc, leaf, prism, quad, ring, tube, tuft

ACC_EYE, ACC_AT = (-.35, -4.7, 1.05), (.35, .6, .5)
BOAT_EYE, BOAT_AT = (3.2, -2.3, 2.85), (14.6, 1.72, .95)
LAMP = (2.35, 2.55, .98)                       # 깨지지 않고 남은 헤드라이트
HAT, CAM = (-.95, -.75), (.42, -1.35)
LILIES = ((8.6, -2.6, .95), (12.5, 5.9, .9), (15.6, -1.7, .85), (21, 8.6, .9), (24, .2, .85), (33, 9.5, .8), (40, 3.5, .8), (9.2, 3.7, .75))


def setup():
    ferry.setup()
    m = k.mat
    m('pad', (96, 132, 108), (142, 172, 130), 2, rough=.35, line=.35, vary=.16)
    m('road', (26, 28, 36), (44, 46, 56), 3, rough=.32, bump=.5, line=.1, patch=((20, 22, 30), 1.6, .55))
    m('verge', (24, 34, 32), (40, 54, 44), 2, bump=.6, line=.15)
    m('wet1', (34, 52, 44), (66, 86, 62), 2, rough=.4, line=.2)
    m('wet2', (26, 42, 40), (48, 66, 54), 2, rough=.4, line=.2)
    m('wall', (52, 56, 66), (82, 84, 92), 3, rough=.5, bump=.6, line=.6)
    m('felt', (74, 58, 48), (112, 88, 70), 6, bump=.35, rough=.8, line=.8)
    m('band', (40, 32, 34), (58, 46, 46), 4, rough=.5, line=.5)
    m('leather', (48, 38, 36), (76, 58, 50), 12, rough=.45, bump=.4, line=.7)
    m('steel', (150, 154, 162), (196, 198, 204), 3, rough=.25, metal=.7, line=.6)
    m('strap', (92, 60, 40), (130, 88, 58), 8, rough=.5, line=.7)
    m('lens', (18, 22, 40), (40, 52, 84), 1, rough=.05, line=.3)
    m('car', (34, 52, 66), (52, 76, 92), 1.2, rough=.18, line=.6)
    m('tyre', (18, 18, 22), (30, 30, 36), 3, rough=.7, line=.4)
    m('beam', (255, 236, 190), (255, 246, 220), 1, line=.1, emit=((255, 226, 168), 3.2))
    m('shard', (180, 196, 206), (224, 234, 240), 1, rough=.05, line=.7, emit=((255, 240, 210), .25))
    m('tree', (12, 18, 26), (22, 30, 38), 2, line=.1)
    k.water('puddle', (16, 20, 30), (28, 34, 46), (.9, 1.6, 1), bump=.05, rough=.03)
    m('coat', (112, 92, 82), (150, 126, 110), 3, bump=.3, line=.4)
    m('hair', (214, 208, 200), (238, 234, 226), 5, (1, 1, .3), line=.6)
    m('skin', (240, 204, 176), (252, 222, 198), 2, line=.6)
    m('jacket', (226, 168, 88), (248, 200, 122), 3, bump=.2, line=.5)
    m('blond', (238, 214, 120), (252, 236, 160), 5, (2, 2, .3), line=.7)
    m('cap', (190, 146, 100), (218, 176, 128), 4, bump=.3, line=.8)
    m('tie', (206, 72, 64), (232, 104, 92), 3, line=.6)
    m('fur', (236, 214, 170), (252, 236, 200), 6, (2, 2, 1), bump=.5, line=.8)
    m('ear', (196, 156, 112), (220, 182, 136), 5, line=.7)
    m('mist', (226, 230, 226), (242, 240, 230), 2, line=0)
    m('mist2', (214, 220, 220), (234, 234, 226), 2, line=0)


# ---------------------------------------------------------------- 0-1 사고 뒤 비 오는 밤 길가
def hat(x, y):
    """할아버지의 둥근 모자: 젖은 길에 한쪽 챙을 대고 비스듬히."""
    n, rot, o = 44, Euler((.16, -.2, .5)), Vector((x, y, .1))
    prof = [(.0, .34), (.12, .335), (.21, .29), (.255, .2), (.265, .06), (.27, .02), (.4, .0), (.445, .035), (.45, .05), (.4, .02), (.25, .0)]
    vs = [tuple(o + rot.to_matrix() @ Vector((r * math.cos(6.283 * i / n), r * 1.08 * math.sin(6.283 * i / n), h + .03 * (r > .35) * math.cos(12.566 * i / n)))) for r, h in prof for i in range(n)]
    k.buf('felt').add(vs, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(len(prof) - 1) for i in range(n)])
    for j in range(5):
        pts = [tuple(o + rot.to_matrix() @ Vector((.274 * math.cos(6.283 * i / 40), .296 * math.sin(6.283 * i / 40), .045 + .018 * j))) for i in range(41)]
        tube('band', pts, .011, 5)


def camera(x, y):
    """필름 카메라: 렌즈가 이쪽을 본다. 가죽 끈이 길에 풀려 있다."""
    a = -.3
    rot = Euler((.05, .1, a))
    c = Vector((x, y, .19))
    b = lambda m, x0, x1, y0, y1, z0, z1, bev: box(m, c.x + x0, c.x + x1, c.y + y0, c.y + y1, c.z + z0, c.z + z1, bev, rot=(c, rot))
    b('leather', -.29, .29, -.09, .09, -.16, .08, .02)
    b('steel', -.29, .29, -.092, .092, .075, .155, .018)
    b('steel', -.09, .11, -.075, .08, .15, .225, .02)
    w = lambda p: tuple(c + rot.to_matrix() @ Vector(p))
    for r, y0, y1, m in ((.135, -.09, -.17, 'steel'), (.115, -.17, -.225, 'leather'), (.118, -.225, -.24, 'steel')):
        tube(m, [w((.02, y0, -.045)), w((.02, y1, -.045))], r, 28)
    ball('lens', w((.02, -.222, -.045)), .088, 18)
    ball('shard', w((-.012, -.302, -.012)), .013, 8)
    for q, r in ((-.21, .04), (.2, .048)):
        tube('steel', [w((q, 0, .15)), w((q, 0, .195))], r, 16)
    b('lens', -.055, .075, -.082, -.07, .162, .212, .004)
    pts = [w((-.3, 0, .1)), (x - .5, y - .02, .12), (x - .62, y - .22, .03), (x - .4, y - .42, .02), (x + .1, y - .5, .02), (x + .62, y - .4, .02), (x + .78, y - .06, .02), (x + .56, y + .1, .05), w((.3, 0, .1))]
    fine = []
    for i in range(len(pts) - 1):                              # 매끈한 곡선으로(Catmull-Rom)
        p = [Vector(pts[max(0, min(len(pts) - 1, i + j))]) for j in (-1, 0, 1, 2)]
        for s in range(8):
            t = s / 8
            fine.append(tuple(.5 * (2 * p[1] + (p[2] - p[0]) * t + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * t * t + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * t ** 3)))
    tube('strap', fine + [pts[-1]], .017, 7)


def car():
    """화면 오른쪽 어둠 속 자동차 앞머리. 한쪽 등만 남아 빛난다."""
    x, y, z = LAMP
    ball('car', (x + .12, y + 1.0, z - .1), (.46, .94, .5), 30)                 # 앞 흙받이
    ball('car', (x + 1.35, y + 1.35, z + .12), (.98, 1.5, .56), 34)              # 보닛
    ball('car', (x + 2.6, y + 1.0, z - .1), (.46, .94, .5), 30)
    box('car', x + .2, x + 2.5, y + .4, y + 1.6, .3, z + .1, .06)
    for i in range(9):                                                           # 앞 창살
        tube('steel', [(x + .95 + .1 * i, y - .02 + .06 * abs(i - 4) / 4, .52), (x + .95 + .1 * i, y - .04 + .06 * abs(i - 4) / 4, z + .28 - .012 * (i - 4) ** 2)], .018, 6)
    tube('steel', [(x - .5, y + .5, .42), (x - .36, y + .02, .42), (x + .3, y - .22, .4), (x + 1.4, y - .3, .4), (x + 2.8, y - .2, .42)], .062, 12)   # 범퍼
    tube('tyre', [(x - .3, y + 1.0, .38), (x + .12, y + 1.0, .38)], .4, 28)
    tube('steel', [(x, y + .28, z), (x, y - .03, z)], [.25, .285], 32)
    ring('steel', (x, y - .04, z), .28, .028, n=36)
    disc('beam', (x, y - .035, z), .262, .02, 36)
    for a in (.5, 1.7, 2.6, 3.9, 5.2):                                           # 금 간 유리
        p, q = (x + .03, y - .06, z + .05), (x + .26 * math.cos(a), y - .06, z + .26 * math.sin(a))
        m = tuple((s + e) / 2 + R.uniform(-.03, .03) * (i != 1) for i, (s, e) in enumerate(zip(p, q)))
        tube('band', [p, m, q], .006, 4)
    X = x + 2.6                                                                  # 꺼진 등
    ring('steel', (X, y - .04, z), .28, .028, n=36); disc('tyre', (X, y - .03, z), .262, .02, 36)


def accident():
    k.land('road', 26, -8, 5.4, lambda x, y: .035 * math.sin(x * .7 + y) * k.smooth(3, 5, y), .3, x0=-13)
    k.land('verge', 40, 5.2, 16, lambda x, y: .12 + .06 * k.wave(x, (1, 1.1, 0), (.5, 2.3, 1)) + .03 * (y - 5), .4, x0=-20)
    for cx, cy, rx, ry in ((-2.4, .5, 1.5, .55), (.9, .55, 1.25, .5), (-.2, -2.3, 1.0, .3), (2.2, -1.0, .9, .32), (-3.4, -1.7, .8, .28), (-.6, 2.7, 1.8, .4)):
        n = 40
        f = lambda a, p=R.uniform(0, 6): 1 + .16 * math.sin(3 * a + p) + .1 * math.sin(5 * a + 2 * p)
        k.buf('puddle').add([(cx + rx * f(6.283 * i / n) * math.cos(6.283 * i / n), cy + ry * f(6.283 * i / n) * math.sin(6.283 * i / n), .008) for i in range(n)], [tuple(range(n))])
    hat(*HAT); camera(*CAM); car()
    for _ in range(46):                                         # 유리 조각
        x, y, s = LAMP[0] - .6 + R.gauss(-.7, .75), R.uniform(-1.6, 2.0), R.uniform(.016, .055)
        s *= .45 + .55 * k.smooth(-1.6, 1.0, y) * 1.2                  # 가까운 조각이 커 보이지 않게
        if abs(x - CAM[0]) < .4 and abs(y - CAM[1]) < .35:
            continue
        a = R.uniform(0, 6.3)
        k.buf('shard').add([(x + s * math.cos(a), y + s * math.sin(a), .015), (x + s * math.cos(a + 2), y + s * math.sin(a + 2), .012), (x + s * .8 * math.cos(a + 4), y + s * math.sin(a + 4), .02 + s * R.uniform(.2, .8))], [(0, 1, 2)])
    k.stones(-14, 12, .1, .95, 6.0, .25, 'wall')
    for _ in range(900):
        x, y = R.uniform(-13, 12), R.uniform(5.2, 5.95)
        tuft(x, y, .1, 7, R.uniform(.18, .55), .1, ('wet1', 'wet2'), .014)
    t = [k.tree_mesh('n1', 5.5, k.OAK, 700, .2, ('tree', 'tree'), seed=3), k.fir_mesh('n2', 7.5, 'tree', 2)]
    for x, y, i, s in ((-11, 11, 0, 1.2), (-8, 13, 1, 1.1), (-5.2, 12, 0, 1.0), (-2.6, 14, 1, .95), (.4, 13, 0, 1.1), (3.4, 14, 1, 1.2), (6.5, 12, 0, 1.3), (10, 13, 1, 1.2)):
        k.place_tree(t[i], x, y, 0, s)


def night(kind):
    k.sky((30, 40, 62), (46, 52, 70), .5)
    k.sun((.3, .8, -.8), .16, (.6, .74, 1), .8)
    x, y, z = LAMP
    k.spot((x, y - .12, z), (-.9, -1.5, .1), 1100, (1, .82, .56), 78, .12, .8)
    k.lamp((x - .1, y - .5, z), 14, (1, .84, .6), .2)
    k.spot((-3.5, -4, 2.6), (0, -.8, 0), 230, (.56, .7, 1), 60, .8, 1)      # 앞쪽 물건의 푸른 윤곽


# ---------------------------------------------------------------- 7-7 빛 속으로
def sit_grandpa(x, y, z):
    ball('coat', (x + .06, y, z + .22), (.42, .5, .3), 24)
    ball('coat', (x, y, z + .68), (.32, .43, .7), 28)
    ball('coat', (x, y, z + 1.1), (.27, .46, .27), 26)
    for s in (-1, 1):
        tube('coat', [(x, y + s * .36, z + 1.14), (x + .08, y + s * .5, z + .74), (x + .34, y + s * .44, z + .4)], [.15, .14, .12], 12)
    tube('tie', [(x - .02, y, z + 1.26), (x, y, z + 1.44)], [.23, .2], 20)       # 목도리 자리
    ball('skin', (x + .04, y, z + 1.7), (.26, .25, .28), 24)
    ball('hair', (x - .04, y, z + 1.67), (.255, .27, .22), 22)
    n = 40
    prof = [(.47, 1.84), (.48, 1.87), (.29, 1.885), (.285, 2.05), (.23, 2.17), (.0, 2.22)]
    k.buf('felt').add([(x + .02 + r * math.cos(6.283 * i / n), y + r * math.sin(6.283 * i / n), z + h) for r, h in prof for i in range(n)], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(5) for i in range(n)] + [tuple(range(n))[::-1]])
    ring('band', (x + .02, y, z + 1.915), .294, .03, 'z', 36, 8)


def sit_hayun(x, y, z):
    ball('jacket', (x + .05, y, z + .16), (.32, .34, .22), 22)
    ball('jacket', (x, y + .02, z + .5), (.25, .32, .5), 26)
    ball('jacket', (x, y + .03, z + .8), (.21, .34, .2), 22)
    for s in (-1, 1):
        tube('jacket', [(x, y + .03 + s * .28, z + .82), (x + .08, y + s * .4, z + .52), (x + .3, y + s * .3, z + .3)], [.12, .115, .09], 12)
    h = Vector((x + .02, y + .1, z + 1.2))                                        # 할아버지 쪽으로 살짝 기댄 머리
    ball('blond', h, (.27, .275, .27), 26)
    ball('blond', h + Vector((-.05, 0, -.12)), (.22, .26, .2), 20)
    ball('cap', h + Vector((.02, .02, .2)), (.33, .335, .15), 28)
    ball('cap', h + Vector((-.02, .02, .345)), .035, 8)
    ring('cap', tuple(h + Vector((.01, .01, .12))), .275, .035, 'z', 36, 8)
    a = h + Vector((-.24, -.02, -.12))
    for s in (-1, 1):
        ball('tie', a + Vector((0, s * .05, .01)), .05, 12)
    tube('blond', [tuple(a), (a.x - .12, a.y - .02, a.z - .16), (a.x - .13, a.y - .08, a.z - .5), (a.x - .06, a.y - .13, a.z - .84), (a.x - .1, a.y - .1, a.z - 1.05)], [.07, .115, .125, .08, .012], 14)


def sit_dog(x, y, z):
    ball('fur', (x, y, z + .26), (.32, .29, .3), 24)
    ball('fur', (x + .1, y, z + .56), (.24, .23, .42), 24)
    h = Vector((x + .16, y + .02, z + 1.02))
    ball('fur', h, (.2, .19, .19), 22)
    ball('fur', h + Vector((.18, 0, -.05)), (.15, .09, .09), 14)
    for s in (-1, 1):
        ball('ear', h + Vector((-.01, s * .2, -.05)), (.09, .05, .16), 14, Euler((s * .22, 0, 0)))
    ring('tie', (x + .12, y, z + .85), .2, .026, 'z', 30, 8)
    tube('fur', [(x - .26, y - .05, z + .12), (x - .44, y - .2, z + .2), (x - .5, y - .36, z + .42), (x - .42, y - .42, z + .6)], [.07, .11, .11, .03], 12)


def boat():
    quad('water', [(-20, -160, -.8), (420, -160, -.8), (420, 160, -.8), (-20, 160, -.8)])
    ferry.boat()
    zs = ferry.hull_at(.24, .84)[2]
    sit_grandpa(13.32, 2.35 + .44, zs)
    sit_hayun(13.36, 2.35 - .5, zs)
    sit_dog(16.1, 2.3, ferry.hull_at(.72, .84)[2])
    rv.WZ = -.8
    for x, y, s in LILIES:                                      # 물에 뜬 꽃 등
        c = Vector((x, y, -.74))
        rv.pad(x, y, .34 * s)
        for n, ln, up, q in ((9, .32, .55, 0), (8, .27, 1.1, .4)):
            for i in range(n):
                a = 6.283 * i / n + q
                ferry.petal('petal', c, Vector((math.cos(a), math.sin(a), 0)), Vector((0, 0, up)), ln * s, .08 * s, .15)
        ball('lit', tuple(c + Vector((0, 0, .15 * s))), .07 * s, 10)
    for _ in range(220):                                        # 꽃잎과 수련 잎
        x = R.uniform(5.5, 40)
        y = R.uniform(-3 - x * .25, 5 + x * .25)
        if 11 < x < 18.4 and .9 < y < 3.8:
            continue
        s = R.uniform(.05, .1)
        ferry.petal('petal', Vector((x, y, -.79)), Vector((math.cos(x * 9), math.sin(x * 9), 0)), Vector((0, 0, 1)), s * 1.8, s * .5, .2)
    for cx, cy in ((7.6, -.9), (8.2, 4.6), (11.5, -3.2), (19, 7.5), (21, -4.5)):
        for _ in range(7):
            rv.pad(cx + R.gauss(0, .55), cy + R.gauss(0, .5), R.uniform(.12, .28))
    # 빛에 잠긴 건너편: 양옆에만, 가운데는 빛으로 열려 있다
    k.land('mist2', 60, -190, 190, lambda x, y: -.9 + 1.6 * k.smooth(26, 60, abs(y - 26)) + .3 * math.sin(y * .2), 4, x0=150)
    oak = [k.tree_mesh('m1', 9, k.OAK, 900, .34, ('mist', 'mist2'), seed=3), k.tree_mesh('m2', 11, k.POPLAR, 1500, .34, ('mist', 'mist2'), seed=6)]
    for _ in range(150):
        y = 26 + R.choice((-1, 1)) * (34 + 120 * R.random() ** 1.2)
        k.place_tree(R.choice(oak), R.uniform(152, 176), y, -.4, R.uniform(.6, 1.35))


def dawn(kind):
    k.sun((-1, -.16, -.13), 8.5, (1, .84, .58), .14)
    k.sun((.7, .3, -.6), .7, (.8, .88, 1), 1.3)
    k.sky_up([(-1, (150, 172, 186)), (-.05, (220, 222, 214)), (.04, (255, 240, 206)), (.2, (250, 230, 204)), (.42, (200, 214, 224)), (1, (150, 184, 214))], 1.0)


JOBS = {
    'accident': dict(width=1920, build=accident, parts=[('night', 0, 1920)], sprite=('cut_accident', 0, 1080), camera=lambda a, b: k.look(ACC_EYE, ACC_AT, 34), mask=('road', 'puddle')),
    'boat': dict(width=1920, build=boat, parts=[('dawn', 0, 1920)], sprite=('cut_boat', 0, 1080), camera=lambda a, b: k.look(BOAT_EYE, BOAT_AT, 36), mask=('water',)),
}


def light(kind):
    (night if kind == 'night' else dawn)(kind)


def under(img, sky):
    """빈 곳에 하늘(h, w, 3; 0~1)을 깐다."""
    a = img[..., 3:]
    img[..., :3] = img[..., :3] * a + sky * (1 - a)
    img[..., 3] = 1
    return img


def finish(layer, img, P, s, mask):
    import numpy as np
    import cv2
    x, y = P.grid(img, s)
    h, w = img.shape[:2]
    col = lambda *c: np.array(c, np.float32) / 255
    if layer == 'accident':
        t = P.ramp(y, 0, 620)[..., None]
        img = under(img, col(16, 22, 38) * (1 - t) + col(48, 58, 78) * t)
        lx, ly = k.project(LAMP)
        # 불빛 둘레의 안개비와 바닥으로 퍼지는 빛
        img = P.halo(img, lx, ly, 760, (255, 214, 150), .3, s)
        img = P.halo(img, lx, ly, 230, (255, 226, 176), .62, s)
        beam = np.exp(-(((y - ly) - (lx - x) * .34) / (70 + (lx - x).clip(0) * .3)) ** 2) * P.ramp(x, lx - 1500, lx - 60) * (x < lx)
        img = P.tint(img, (255, 220, 164), beam * .1)
        d = np.exp(-(np.hypot(x - lx, (y - ly) * 1.2) / 760) ** 2)
        rng = np.random.default_rng(4)
        rain = np.zeros((h, w), np.float32)
        for _ in range(900):                                    # 빗줄기: 바람에 조금 기울고, 불빛 속에서만 환하다
            px, py, ln = rng.uniform(-60, 1980), rng.uniform(-60, 1000), rng.uniform(30, 120)
            q = rng.uniform(.25, 1)
            cv2.line(rain, (int(px * s), int(py * s)), (int((px - ln * .16) * s), int((py + ln) * s)), float(q), max(1, round(1.5 * s)), cv2.LINE_AA)
        img = P.tint(img, (232, 230, 226), cv2.GaussianBlur(rain, (0, 0), .7 * s + .1) * (.12 + .5 * d))
        ring_ = np.zeros((h, w), np.float32)
        for _ in range(120):                                    # 길에 튀는 빗방울
            px, py = rng.uniform(0, 1920), 600 + 470 * rng.random() ** .8
            r = 5 + (py - 600) / 26
            cv2.ellipse(ring_, (int(px * s), int(py * s)), (max(1, int(r * s)), max(1, int(r * .3 * s))), 0, 0, 360, float(rng.uniform(.3, 1)), max(1, round(1.4 * s)), cv2.LINE_AA)
            for q in ((-1, 0, 1) if rng.random() < .4 else ()):
                cv2.line(ring_, (int(px * s), int(py * s)), (int((px + q * r * .5) * s), int((py - r * .8) * s)), .8, max(1, round(1.2 * s)), cv2.LINE_AA)
        img = P.tint(img, (240, 232, 214), cv2.GaussianBlur(ring_, (0, 0), .7 * s + .1) * mask * (.12 + .5 * np.exp(-((x - lx + 420) / 720) ** 2)))
        edge = np.hypot((x - 1000) / 1250, (y - 600) / 800)
        return P.tint(img, (8, 10, 18), P.ramp(edge, .55, 1.25) * .8)
    # 7-7
    hz = k.project((420, 0, -.8))[1]
    sx = k.project((300, 48, 0))[0]
    d = np.hypot((x - sx) / 1.35, (y - hz) * 1.25)
    t = P.ramp(y, -120, hz)[..., None]
    sky = col(176, 200, 222) * (1 - t) + col(255, 238, 206) * t
    n = P._noise(h, w, 31, (520 * s, 60 * s)) * .6 + P._noise(h, w, 32, (180 * s, 26 * s)) * .4
    c = (np.clip((n - .5) * 5, 0, 1) * (1 - .3 * t[..., 0]))[..., None] * .55
    sky = sky * (1 - c) + (col(255, 246, 228) * t + col(238, 236, 240) * (1 - t)) * c                # 옅은 구름 결
    g = np.exp(-(d / 520) ** 2)[..., None]
    bx = k.project((14.6, 2.35, 1.5))[0]
    img = P.tint(img, (255, 247, 228), (1 - mask) * (y < hz + 40) * P.ramp(np.abs(x - bx), 330, 420) * (.5 + .4 * P.ramp(y, hz - 70, hz)))   # 먼 나무는 빛에 바랜다
    img = under(img, sky * (1 - g * .9) + col(255, 250, 232) * g * .9)
    down = P.ramp(y, hz, 1080)
    img = P.tint(img, (255, 246, 224), mask * .55 * (1 - down) ** 1.6)
    img = P.tint(img, (104, 134, 164), mask * .3 * down)
    path = np.exp(-((x - sx + (y - hz) * .1) / (110 + 420 * down)) ** 2) * mask
    img = P.streaks(img, (255, 246, 216), lambda *_: path * .95, 41, (150, 7), s)
    img = P.streaks(img, (246, 248, 250), lambda *_: mask * .2 * down, 42, (240, 7), s)
    for p in LILIES:
        px, py = k.project((p[0], p[1], -.55))
        r = 900 / max(3.0, p[0] - BOAT_EYE[0])
        if -100 < px < 2020:
            img = P.halo(img, px, py, r, (255, 216, 144), .5, s)
    img = P.mist(img, (255, 248, 230), lambda x, y: .62 * np.exp(-((y - hz) / 34) ** 2), 9, (700, 40), .7, scale=s)
    img = P.halo(img, sx, hz - 34, 620, (255, 248, 222), .75, s)                                      # 빛이 앞의 것들을 감싼다
    return P.halo(img, sx, hz - 34, 230, (255, 255, 246), .9, s)
