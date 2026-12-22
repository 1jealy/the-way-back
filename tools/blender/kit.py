"""블렌더(bpy)로 배경 층을 만드는 공용 부품. 담당: B(월드·연출).

좌표: 1 단위 = 화면 100px. X = 장소 x / 100, Y = 안쪽(뒤)이 +, Z = 위. 땅 z 0 · y 0 = 화면 810(하윤 발).
카메라는 정투영으로 TILT도 내려다본다 → 화면 y = 810 - 100 × (z·cos + y·sin). 어느 x에서나 같은 모양이라 옆으로 이어 붙는다.
조각은 재질마다 한 메시에 모으고(`box`, `tube`, `prism` …) `flush()`가 물체로 만든다.
렌더(EXR) → `paint.py`가 붓결·윤곽선을 입혀 PNG로 낸다. 쓰는 법은 README.md.
"""
import math
import random

import bpy
from mathutils import Euler, Vector

TILT = math.radians(14)
SN, CS = math.sin(TILT), math.cos(TILT)
GROUND = 810.0
R = random.Random(7)

MATS: dict = {}       # 이름 → 재질
LINE: dict = {}       # 이름 → 윤곽선 세기(paint.py가 쓴다)
_buf: dict = {}


def reset(seed: int = 7):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear(); LINE.clear(); _buf.clear(); R.seed(seed)


def screen_y(y: float, z: float) -> float:
    return GROUND - 100 * (z * CS + y * SN)


def z_at(sy: float, y: float = 0.0) -> float:
    """화면 y가 sy로 보이는 높이."""
    return ((GROUND - sy) / 100 - y * SN) / CS


def lin(r, g, b):
    f = lambda v: (v / 255 / 12.92) if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4
    return (f(r), f(g), f(b), 1)


def mat(name, c1, c2, scale=3.0, stretch=(1, 1, 1), rough=.85, bump=0.0, metal=0.0, emit=None, line=1.0, vary=.2, patch=None, thin=0.0):
    """잡음으로 두 색을 섞는 재질. vary = 조각마다 다른 밝기, patch = (색, 크기, 문턱[, 번짐]) 얼룩(이끼·벗겨짐), thin = 뒤에서 온 빛이 비쳐 드는 정도(잎)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    new, link = nt.nodes.new, nt.links.new
    g = new('ShaderNodeNewGeometry')
    mp = new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch
    n = new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 4
    r = new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .32, .68
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = lin(*c1), lin(*c2)
    link(g.outputs['Position'], mp.inputs[0]); link(mp.outputs[0], n.inputs['Vector']); link(n.outputs[0], r.inputs[0])
    hv = new('ShaderNodeHueSaturation')
    ma = new('ShaderNodeMapRange'); ma.inputs['To Min'].default_value = 1 - vary; ma.inputs['To Max'].default_value = 1 + vary
    link(g.outputs['Random Per Island'], ma.inputs['Value']); link(ma.outputs[0], hv.inputs['Value'])
    link(r.outputs[0], hv.inputs['Color'])
    out = hv.outputs[0]
    if patch:
        c3, sc, th, soft = (*patch, .06)[:4]
        pn = new('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value = sc; pn.inputs['Detail'].default_value = 5
        link(g.outputs['Position'], pn.inputs['Vector'])
        pr = new('ShaderNodeMapRange'); pr.inputs['From Min'].default_value = th; pr.inputs['From Max'].default_value = th + soft
        link(pn.outputs[0], pr.inputs['Value'])
        mx = new('ShaderNodeMix'); mx.data_type = 'RGBA'
        link(pr.outputs[0], mx.inputs[0]); link(out, mx.inputs[6]); mx.inputs[7].default_value = lin(*c3)
        out = mx.outputs[2]
    link(out, b.inputs['Base Color'])
    if bump:
        bp = new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .05
        link(n.outputs[0], bp.inputs['Height']); link(bp.outputs[0], b.inputs['Normal'])
    if emit:
        b.inputs['Emission Color'].default_value = lin(*emit[0]); b.inputs['Emission Strength'].default_value = emit[1]
    if thin:
        tr, ms = new('ShaderNodeBsdfTranslucent'), new('ShaderNodeMixShader')
        end = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        link(out, tr.inputs['Color']); ms.inputs[0].default_value = thin
        link(b.outputs[0], ms.inputs[1]); link(tr.outputs[0], ms.inputs[2]); link(ms.outputs[0], end.inputs[0])
    MATS[name] = m
    LINE[name] = line
    m.pass_index = len(MATS)
    return m


# ---------------------------------------------------------------- 조각 모으기
class _Mesh:
    def __init__(self):
        self.v, self.f = [], []

    def add(self, vs, fs):
        o = len(self.v)
        self.v += vs
        self.f += [tuple(i + o for i in f) for f in fs]


def buf(m, bev=0.0, hidden=False) -> _Mesh:
    if m not in MATS:
        raise KeyError(f"재질 {m} 없음")
    return _buf.setdefault((m, bev, hidden), _Mesh())


_CF = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def box(m, x0, x1, y0, y1, z0, z1, bev=.012, j=0.0, rot=None, hidden=False):
    """rot = (축 점, Euler). hidden이면 카메라에는 안 보이고 그림자만 진다."""
    u = R.uniform
    vs = [Vector((x + u(-j, j), y + u(-j, j), z + u(-j, j))) for x, y, z in
          [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]]
    if rot:
        p, q = Vector(rot[0]), rot[1].to_matrix()
        vs = [q @ (v - p) + p for v in vs]
    buf(m, bev, hidden).add([tuple(v) for v in vs], _CF)


def tube(m, pts, r, n=8):
    pts = [Vector(p) for p in pts]
    vs, fs = [], []
    rr = r if isinstance(r, (list, tuple)) else [r] * len(pts)
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))).normalized()
        w = d.cross(u)
        vs += [tuple(p + (u * math.cos(a) + w * math.sin(a)) * rr[i]) for a in [2 * math.pi * k / n for k in range(n)]]
    for i in range(len(pts) - 1):
        fs += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    fs += [tuple(range(n))[::-1], tuple(range((len(pts) - 1) * n, len(pts) * n))]
    buf(m).add(vs, fs)


def ring(m, c, rad, r, axis='y', n=28, k=8, a0=0.0, a1=2 * math.pi):
    c = Vector(c)
    e = {'y': (Vector((1, 0, 0)), Vector((0, 0, 1))), 'z': (Vector((1, 0, 0)), Vector((0, 1, 0))), 'x': (Vector((0, 1, 0)), Vector((0, 0, 1)))}[axis]
    tube(m, [c + (e[0] * math.cos(a0 + (a1 - a0) * i / n) + e[1] * math.sin(a0 + (a1 - a0) * i / n)) * rad for i in range(n + 1)], r, k)


def disc(m, c, rad, thick, n=32, bev=.0):
    """앞(-y)을 보는 둥근 판."""
    x, y, z = c
    prism(m, [(x + rad * math.cos(2 * math.pi * k / n), z + rad * math.sin(2 * math.pi * k / n)) for k in range(n)], y, y + thick, bev)


def ball(m, c, r, n=14, rot=None):
    """r = 반지름 하나 또는 (rx, ry, rz)."""
    rx, ry, rz = r if isinstance(r, (list, tuple)) else (r, r, r)
    h = n // 2
    vs = []
    q = rot.to_matrix() if rot else None
    for i in range(h + 1):
        t = math.pi * i / h
        for k in range(n):
            a = 2 * math.pi * k / n
            v = Vector((rx * math.sin(t) * math.cos(a), ry * math.sin(t) * math.sin(a), rz * math.cos(t)))
            vs.append(tuple((q @ v if q else v) + Vector(c)))
    fs = [(i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n) for i in range(h) for k in range(n)]
    buf(m).add(vs, fs)


def rock(m, c, s, flat=.7, n=12):
    """울퉁불퉁한 돌."""
    a, b, d = R.uniform(0, 9), R.uniform(0, 9), R.uniform(0, 9)
    q = Euler((R.uniform(-.3, .3), R.uniform(-.3, .3), R.random() * 6.3)).to_matrix()
    ax, ay, az = s * R.uniform(.9, 1.45), s * R.uniform(.75, 1.05), s * flat * R.uniform(.8, 1.15)
    h = n // 2
    vs = []
    for i in range(h + 1):
        t = math.pi * i / h
        for k in range(n):
            u = 2 * math.pi * k / n
            v = Vector((math.sin(t) * math.cos(u), math.sin(t) * math.sin(u), math.cos(t)))
            r = 1 + .16 * math.sin(v.x * 3.1 + a) * math.cos(v.z * 2.7 + b) + .1 * math.sin(v.y * 5 + d + v.z * 4)
            v = Vector([math.copysign(abs(e) ** .8, e) for e in v]) * r      # 살짝 각지게
            vs.append(tuple(q @ Vector((v.x * ax, v.y * ay, v.z * az)) + Vector(c)))
    buf(m).add(vs, [(i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n) for i in range(h) for k in range(n)])


def prism(m, prof, y0, y1, bev=.0, hidden=False):
    """(x, z) 윤곽을 y로 민다."""
    n = len(prof)
    vs = [(x, y0, z) for x, z in prof] + [(x, y1, z) for x, z in prof]
    buf(m, bev, hidden).add(vs, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)])


def quad(m, pts, hidden=False):
    buf(m, 0.0, hidden).add([tuple(p) for p in pts], [tuple(range(len(pts)))])


def arch(x0, x1, z0, z1, rise, n=12):
    cx, hw = (x0 + x1) / 2, (x1 - x0) / 2
    return [(x0, z0), (x1, z0)] + [(cx + hw * math.cos(a), z1 - rise + rise * math.sin(a)) for a in [math.pi * k / n for k in range(n + 1)]]


def wall_holes(m, x0, x1, z0, z1, y0, y1, holes, step=.05):
    """아치 구멍(x0, x1, z0, z1, rise)을 뚫은 벽. 구멍은 가로로 잘게 나눈 기둥으로 만든다(불리언 없이)."""
    holes = sorted(holes)
    x = x0
    for a, b, h0, h1, rise in holes:
        if a > x:
            box(m, x, a, y0, y1, z0, z1, 0)
        if h0 > z0:
            box(m, a, b, y0, y1, z0, h0, 0)
        cx, hw = (a + b) / 2, (b - a) / 2
        n = max(4, int((b - a) / step))
        top = lambda t: h1 - rise + rise * math.sqrt(max(0, 1 - ((t - cx) / hw) ** 2))
        lo = [(a + (b - a) * k / n, top(a + (b - a) * k / n)) for k in range(n + 1)]
        for (p, zp), (q, zq) in zip(lo, lo[1:]):
            prism(m, [(p, zp), (q, zq), (q, z1), (p, z1)], y0, y1)
        x = b
    if x < x1:
        box(m, x, x1, y0, y1, z0, z1, 0)


def stones(x0, x1, z0, z1, y, out, m='stone', wr=(.45, .9), hr=.3):
    z = z0
    while z < z1 - .02:
        h = min(hr, z1 - z)
        x = x0 - R.random() * .3
        while x < x1:
            w = R.uniform(*wr)
            a, b = max(x, x0), min(x + w, x1)
            if b - a > .08:
                box(m, a + .012, b - .012, y - out - R.uniform(0, .03), y + .05, z + .012, z + h - .012, .03, .012)
            x += w
        z += h


def beam(m, p, q, w, d, bev=.01, j=0.0, hidden=False):
    """(x, z) 두 점을 잇는 각재. p·q = (x, y, z), w = 면 폭, d = 안쪽 두께(y는 p의 y가 가운데)."""
    dx, dz = q[0] - p[0], q[2] - p[2]
    n = math.hypot(dx, dz)
    box(m, p[0], p[0] + n, p[1] - d / 2, p[1] + d / 2, p[2] - w / 2, p[2] + w / 2, bev, j, (p, Euler((0, -math.atan2(dz, dx), 0))), hidden)


def rivets(m, p, q, step, r=.02):
    p, q = Vector(p), Vector(q)
    n = max(1, int((q - p).length / step))
    for i in range(n + 1):
        ball(m, tuple(p.lerp(q, i / n)), (r, r * .7, r), 6)


# ---------------------------------------------------------------- 풀·잎·나무
_LEAF = [(0, -1, 0), (.6, -.2, .12), (.35, .6, .1), (0, 1, 0), (-.35, .6, .1), (-.6, -.2, .12)]


def leaf(m, p, s, nrm=None, slim=0.0):
    """slim > 0이면 길고 가는 잎(버들잎)이 아래로 처진다."""
    u = R.uniform
    if nrm is None:
        e = Euler((u(-1, 1), u(-1, 1), u(0, 6.3))).to_matrix()
    else:
        e = (Vector(nrm) + Vector((u(-.6, .6), u(-.6, .6), u(-.6, .6)))).to_track_quat('Z', 'Y').to_matrix() @ Euler((0, 0, u(0, 6.3))).to_matrix()
    if slim:
        a = u(-.5, .5)
        e = Euler((u(-.4, .4), u(-.9, .9), a)).to_matrix() @ Euler((-math.pi / 2 + u(-.5, .5), 0, 0)).to_matrix()
        buf(m).add([tuple(Vector(p) + e @ Vector((q[0] * slim, q[1] * 1.5, q[2])) * s) for q in _LEAF], [(0, 1, 2, 3, 4, 5)])
        return
    buf(m).add([tuple(Vector(p) + e @ Vector(q) * s) for q in _LEAF], [(0, 1, 2, 3, 4, 5)])


def blade(p, h, lean, m, w=.018):
    x, y, z = p
    dy = R.uniform(-.1, .1) * h
    buf(m).add([(x - w, y, z), (x + w, y, z), (x + w * .8 + lean * .35, y + dy * .4, z + h * .55), (x - w * .8 + lean * .35, y + dy * .4, z + h * .55),
                (x + lean, y + dy, z + h)], [(0, 1, 2, 3), (3, 2, 4)])


def tuft(x, y, z=0.0, n=14, h=.4, sp=.12, mats=('grass', 'grass', 'grass2'), w=.018):
    for _ in range(n):
        blade((x + R.gauss(0, sp), y + R.gauss(0, sp * .5), z), h * R.uniform(.5, 1.2), R.uniform(-.28, .12) * h * 2, R.choice(mats), w)


def smooth(a, b, v):
    t = min(1.0, max(0.0, (v - a) / (b - a)))
    return t * t * (3 - 2 * t)


def ivy(x, y, h, n, sp, m='leaf', stem='bark'):
    path, px = [], x
    for k in range(40):
        px += R.gauss(0, .05)
        path.append((px, y - .05, h * k / 39))
    tube(stem, path, .025, 5)
    for _ in range(n):
        q = path[int(39 * R.random() ** 1.1)]
        leaf(m, (q[0] + R.gauss(0, sp), y - .09 - R.random() * .1, max(.03, q[2] + R.gauss(0, .2))), R.uniform(.07, .13), (0, -1, .35))


def mesh(name, draw, seed=1):
    """draw()가 그린 것을 메시 자료로 만든다(place_tree로 여러 번 놓는다 — 메모리를 아낀다)."""
    keep, state = dict(_buf), R.getstate()
    _buf.clear(); R.seed(seed)
    draw()
    parts = _take(name)
    _buf.clear(); _buf.update(keep); R.setstate(state)
    return parts


def tree_mesh(name, height, lobes, leaves, leaf_size, m_leaf=('leaf', 'leaf2'), trunk=.09, spread=1.0, seed=1):
    """잎 뭉치 나무 하나를 메시 자료로 만든다(place_tree로 여러 번 심는다). lobes = (x, y, z, r) 비율 목록."""
    keep, state = dict(_buf), R.getstate()
    _buf.clear(); R.seed(seed)
    h = height
    tube('bark', [(0, 0, 0), (.02 * h, 0, h * .2), (-.01 * h, 0, h * .42), (.01 * h, 0, h * .7)], [trunk * h * .55, trunk * h * .36, trunk * h * .28, trunk * h * .1], 8)
    for lx, ly, lz, lr in lobes:
        c = Vector((lx * h * spread, ly * h * spread, lz * h))
        tube('bark', [(0, 0, h * .34), (c.x * .55, c.y * .55, (h * .34 + c.z) / 2), tuple(c)], [trunk * h * .2, trunk * h * .13, trunk * h * .04], 5)
        k = int(leaves * lr * lr * 12)
        for _ in range(k):
            d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized()
            rad = lr * h * (R.random() ** .3)
            p = c + Vector((d.x * rad, d.y * rad, d.z * rad * .8))
            leaf(m_leaf[0] if R.random() < .65 else m_leaf[1], p, leaf_size * R.uniform(.7, 1.3), d + Vector((0, 0, .4)))
    parts = _take(name)
    _buf.clear(); _buf.update(keep); R.setstate(state)
    return parts


OAK = [(0, 0, .72, .2), (-.2, .05, .62, .17), (.2, -.04, .63, .18), (-.1, -.08, .8, .15), (.12, .06, .82, .15), (-.3, 0, .52, .12), (.31, .02, .52, .12), (0, -.12, .58, .14)]
POPLAR = [(0, 0, .3, .09), (.02, 0, .42, .105), (-.02, .02, .54, .1), (.01, 0, .66, .09), (0, 0, .78, .075), (0, 0, .89, .055)]
BUSH = [(0, 0, .45, .4), (-.45, 0, .35, .32), (.45, .05, .36, .34), (.1, -.2, .3, .3)]


def place_tree(parts, x, y, z, s=1.0, rz=None, hidden=False):
    for me in parts:
        o = bpy.data.objects.new(me.name, me)
        o.location, o.scale = (x, y, z), (s, s, s)
        o.rotation_euler = (0, 0, R.uniform(0, 6.3) if rz is None else rz)
        o.visible_camera = not hidden
        bpy.context.scene.collection.objects.link(o)


def land(m, w, y0, y1, zf, step=.35, drop=2.0, x0=-1.0):
    """x-y 격자 땅. zf(x, y) = 높이. 뒤 끝은 떨어뜨려 능선이 되게 한다."""
    xs = [x0 + step * i for i in range(int((w + 1 - x0) / step) + 1)]
    ys = [y0 + step * i for i in range(int((y1 - y0) / step) + 1)]
    vs = [(x, y, zf(x, y)) for y in ys for x in xs] + [(x, ys[-1] + .1, zf(x, ys[-1]) - drop) for x in xs]
    n = len(xs)
    buf(m).add(vs, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(ys)) for i in range(n - 1)])
    buf(m).add([(x0, y0, -6), (w + 1, y0, -6), (w + 1, y0, zf(w, y0)), (x0, y0, zf(x0, y0))], [(0, 1, 2, 3)])


def wave(x, *ps):
    return sum(a * math.sin(x * f + p) for a, f, p in ps)


def fir_mesh(name, height, m='needle', seed=1, tiers=11, n=15):
    """전나무: 층마다 처진 가지를 두른다."""
    keep, state = dict(_buf), R.getstate()
    _buf.clear(); R.seed(seed)
    h = height
    tube('bark', [(0, 0, 0), (0, 0, h * .95)], [h * .022, h * .004], 6)
    for i in range(tiers):
        t = i / tiers
        z, r = h * (.13 + .85 * t), h * .23 * (1 - t) ** .85 + h * .012
        for j in range(n):
            a = 2 * math.pi * (j + R.random() * .7) / n
            q = r * R.uniform(.72, 1.12)
            c, s = math.cos(a), math.sin(a)
            w = r * .24
            buf(m).add([(0, 0, z + h * .085), (c * q * .55 - s * w, s * q * .55 + c * w, z + h * .015), (c * q, s * q, z - h * .035 * R.uniform(.6, 1.4)),
                        (c * q * .55 + s * w, s * q * .55 - c * w, z + h * .015)], [(0, 1, 2, 3)])
    parts = _take(name)
    _buf.clear(); _buf.update(keep); R.setstate(state)
    return parts


def willow_mesh(name, height, m=('willow', 'willow2'), seed=1, strands=150, lean=-.12, width=.46):
    """버드나무: 굵은 몸통, 둥글게 벌어진 가지, 바깥일수록 길게 늘어진 잎 줄기."""
    keep, state = dict(_buf), R.getstate()
    _buf.clear(); R.seed(seed)
    h = height
    top = Vector((lean * h, 0, h * .4))
    tube('bark', [(0, 0, -.05 * h), (lean * h * .15, 0, h * .1), (lean * h * .7, .02, h * .27), tuple(top)], [h * .06, h * .04, h * .036, h * .042], 10)
    arms = []
    for i in range(17):
        a = 2 * math.pi * i / 17 + R.uniform(-.15, .15)
        r = h * width * R.choice([R.uniform(.25, .6), R.uniform(.6, 1.0)])
        z = h * (.98 - .3 * (r / (h * width)) ** 2 + R.uniform(-.05, .03))
        c = Vector((top.x + math.cos(a) * r, math.sin(a) * r * .5, z))
        mid = top.lerp(c, .5) + Vector((0, 0, h * .09))
        arms.append((top - Vector((0, 0, .1)), mid, c))
        tube('bark', [tuple(v) for v in arms[-1]], [h * .018, h * .011, h * .003], 6)
    for _ in range(strands):
        p0, p1, p2 = R.choice(arms)
        t = R.random() ** .6
        c = p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) * 1.0 + p2 * t * t + Vector((R.gauss(0, h * .025), R.gauss(0, h * .03), R.uniform(0, h * .03)))
        out = min(1.0, abs(c.x - top.x) / (h * width))
        n = h * R.uniform(.16, .4 + .3 * out) * (.6 + .5 * out)
        n = min(n, c.z - h * R.uniform(.08, .3))
        dx = (c.x - top.x) * .14
        pts = [c + Vector((dx * math.sin(t * 1.6), 0, h * .035 * math.sin(t * 3.1) - n * t ** 1.5)) for t in [i / 8 for i in range(9)]]
        tube(m[0], [tuple(p) for p in pts], .007, 3)
        tone = m[0] if R.random() < .7 else m[1]      # 줄기마다 한 색 — 가닥이 읽힌다
        for i in range(int(n * 44)):
            t = R.random() ** .75
            k = min(7, int(t * 8))
            leaf(tone if R.random() < .8 else m[1], pts[k].lerp(pts[k + 1], t * 8 - k) + Vector((R.gauss(0, .03), R.gauss(0, .03), 0)), h * R.uniform(.009, .0155), None, .55)
    parts = _take(name)
    _buf.clear(); _buf.update(keep); R.setstate(state)
    return parts


def _take(name):
    parts = []
    for (m, _, _), q in _buf.items():
        me = bpy.data.meshes.new(name + m)
        me.from_pydata(q.v, [], q.f); me.update(); me.materials.append(MATS[m])
        parts.append(me)
    return parts


def water(name, dark, sheen, scale=(.55, 5.5, 1), bump=.12, rough=.06, line=0.0):
    """물: 어두운 바탕 + 하늘·물건이 비치는 매끈한 면. 물결은 가로로 길게 흔든다."""
    m = mat(name, dark, sheen, .7, (.4, 2.5, 1), rough=rough, line=line, vary=0)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Specular IOR Level'].default_value = 1.0
    g, mp = nt.nodes.new('ShaderNodeNewGeometry'), nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 3
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .1
    nt.links.new(g.outputs['Position'], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs['Vector'])
    nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m


def sky_up(stops, strength):
    """둘레 빛을 높이로 정한다(밤·물 비침). stops = [(높이 -1~1, 색), …]"""
    rp, bg = sky((0, 0, 0), (0, 0, 0), strength)
    nt = bpy.context.scene.world.node_tree
    sp = next(n for n in nt.nodes if n.type == 'SEPXYZ')
    mr = next(n for n in nt.nodes if n.type == 'MAP_RANGE')
    nt.links.new(sp.outputs['Z'], mr.inputs['Value'])
    e = rp.color_ramp.elements
    for i, (z, c) in enumerate(stops):
        q = e[i] if i < 2 else e.new((z + 1) / 2)
        q.position, q.color = (z + 1) / 2, lin(*c)


# ---------------------------------------------------------------- 물체로 만들기·빛·카메라·렌더
def flush():
    sc = bpy.context.scene
    n = 0
    for (m, bev, hidden), q in _buf.items():
        if not q.v:
            continue
        n += len(q.v)
        me = bpy.data.meshes.new(m)
        me.from_pydata(q.v, [], q.f); me.update(); me.materials.append(MATS[m])
        if not bev:                          # 둥근 것은 매끈하게, 모난 것은 그대로(모따기한 조각은 건드리지 않는다)
            me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(50))
        o = bpy.data.objects.new(m, me)
        sc.collection.objects.link(o)
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent()
        bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
        if hidden:
            o.visible_camera = False
        if bev:
            d = o.modifiers.new('b', 'BEVEL')
            d.width, d.segments, d.limit_method = bev, 2, 'ANGLE'
    _buf.clear()
    return n


def sun(direction, energy, color, angle=.03):
    l = bpy.data.lights.new('sun', 'SUN')
    l.energy, l.color, l.angle = energy, color, angle
    o = bpy.data.objects.new('sun', l)
    o.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def lamp(p, energy, color, size=.15):
    l = bpy.data.lights.new('lamp', 'POINT')
    l.energy, l.color, l.shadow_soft_size = energy, color, size
    o = bpy.data.objects.new('lamp', l)
    o.location = p
    bpy.context.scene.collection.objects.link(o)
    return o


def sky(left, right, strength):
    """둘레 빛: 왼쪽·오른쪽 색을 x로 섞는다."""
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    tc, sp = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeSeparateXYZ')
    mr, rp = nt.nodes.new('ShaderNodeMapRange'), nt.nodes.new('ShaderNodeValToRGB')
    mr.inputs['From Min'].default_value = -1
    nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs['X'], mr.inputs['Value'])
    nt.links.new(mr.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0])
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = lin(*left), lin(*right)
    bg.inputs[1].default_value = strength
    return rp, bg


def camera(x0, x1):
    """장소 x0~x1(단위)을 화면 높이 1080 그대로 담는다."""
    sc = bpy.context.scene
    if sc.camera is None:
        cam = bpy.data.cameras.new('c')
        cam.type, cam.clip_end = 'ORTHO', 400
        o = bpy.data.objects.new('c', cam)
        sc.collection.objects.link(o)
        sc.camera = o
        o.rotation_euler = (math.pi / 2 - TILT, 0, 0)
    o = sc.camera
    w = x1 - x0
    o.data.ortho_scale = max(w, 10.8)
    up, fwd = Vector((0, SN, CS)), Vector((0, CS, -SN))
    o.location = Vector(((x0 + x1) / 2, 0, 0)) + up * 2.7 - fwd * 120
    r = sc.render
    r.resolution_x, r.resolution_y = round(w * 100), 1080


def look(pos, target, lens=35.0):
    """원근 카메라(손그림 컷신용): pos에서 target을 1920x1080으로 본다."""
    sc = bpy.context.scene
    cam = bpy.data.cameras.new('p')
    cam.lens, cam.clip_end = lens, 900
    o = bpy.data.objects.new('p', cam)
    sc.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = o
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080


def project(p):
    """원근 카메라에서 점 p가 보이는 화면 자리(1920x1080)."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    q = world_to_camera_view(sc, sc.camera, Vector(p))
    return q.x * 1920, (1 - q.y) * 1080


def spot(p, to, energy, color, angle=50, size=.05, blend=.6):
    d = bpy.data.lights.new('spot', 'SPOT')
    d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = energy, color, math.radians(angle), blend, size
    o = bpy.data.objects.new('spot', d)
    o.location = p
    o.rotation_euler = (Vector(to) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False
    bpy.context.scene.collection.objects.link(o)


def render(path, samples=20, scale=1.0):
    sc = bpy.context.scene
    r = sc.render
    r.engine, r.film_transparent, r.resolution_percentage = 'CYCLES', True, int(100 * scale)
    c = sc.cycles
    c.samples, c.use_denoising, c.max_bounces, c.device = samples, True, 5, 'CPU'
    c.transparent_max_bounces = 8
    sc.view_settings.view_transform = 'Standard'
    vl = sc.view_layers[0]
    vl.use_pass_normal = vl.use_pass_z = vl.use_pass_material_index = True
    r.use_persistent_data = True
    r.image_settings.media_type = 'MULTI_LAYER_IMAGE'
    r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'
    r.filepath = path
    bpy.ops.render.render(write_still=True)
