"""배경 붓 (#154). 장소 그리기(painters)가 쓰는 픽셀 바탕 도구.

예전 그리기는 단색 도형(원·타원·사각형)을 겹쳤다. 그래서 잎이 동그라미, 바위가 타원, 빛이 반듯한 띠로 보였다.
이 도구는 화풍 기준(docs/design.md "배경 화풍 기준")을 지키려고 만든 것이다.

- 모양은 잡음으로 흔든 외곽(`blob`, `edge_band`)으로 만든다. 원·타원을 그대로 쓰지 않는다.
- 색은 한 가지로 칠하지 않고 자리마다 계산한다(`fill`에 함수를 넘긴다): 빛 쪽 가장자리, 아래로 갈수록 그늘, 결.
- 층 하나 = `Canvas` 하나(층 전체 폭, 미리 곱한 알파). 칠할 때는 모양이 있는 네모 안만 계산한다.
- 다 그리면 `Canvas.layer()`가 placeholder_art의 `Layer`로 넘긴다(그림 마무리 `finish`는 쓰지 않는다 — 빛은 그릴 때 넣는다).
"""

from __future__ import annotations

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import placeholder_art as pa

H = pa.H
SS = 3  # 모양을 3배로 그려 줄인다(가장자리 부드럽게)


def col(*c) -> np.ndarray:
    return np.array(c[:3], np.float32) / 255.0


def mix(a, b, t):
    return a + (b - a) * t


def smooth(e0: float, e1: float, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- 잡음


def fbm1(x, seed: int, scale: float, octaves: int = 4):
    """1차원 잡음(대략 -1~1). 외곽선을 흔들 때 쓴다."""
    x = np.asarray(x, np.float64)
    out = np.zeros_like(x)
    amp, s, total = 1.0, scale, 0.0
    for o in range(octaves):
        r = np.random.default_rng(seed * 31 + o)
        n = int(np.max(np.abs(x)) / s) + 4 if x.size else 4
        grid = r.uniform(-1, 1, n * 2 + 4)
        g = x / s + n + 2
        i = np.floor(g).astype(np.int64)
        f = g - i
        f = f * f * (3 - 2 * f)
        out += amp * (grid[i] + (grid[i + 1] - grid[i]) * f)
        total += amp
        amp *= 0.5
        s *= 0.5
    return out / total


def noise2(xx, yy, sx: float, sy: float, seed: int, octaves: int = 3):
    """2차원 잡음(0~1), 세계 좌표 격자라 조각끼리 이어진다."""
    out = np.zeros_like(xx, dtype=np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        out += amp * pa._hash_noise(xx, yy, sx, sy, seed + o * 17).astype(np.float32)
        total += amp
        amp *= 0.5
        sx *= 0.5
        sy *= 0.5
    return out / total


# ---------------------------------------------------------------- 모양


def blob(cx: float, cy: float, rx: float, ry: float, seed: int, rough: float = 0.22, n: int = 72,
         flat_bottom: float | None = None) -> list[tuple[float, float]]:
    """잡음으로 흔든 덩어리 외곽. flat_bottom이 있으면 그 y 아래는 잘라 평평하게(땅에 놓인 것)."""
    a = np.linspace(0, math.tau, n, endpoint=False)
    k = np.cos(a) * 3 + np.sin(a) * 3  # 둘레를 따라 잡음(이음매 없게 원 위에서 샘플)
    d = 1 + rough * fbm1(k * 40 + 1000, seed, 60, 4)
    pts = []
    for ang, r in zip(a, d):
        x, y = cx + math.cos(ang) * rx * r, cy + math.sin(ang) * ry * r
        if flat_bottom is not None:
            y = min(y, flat_bottom)
        pts.append((x, y))
    return pts


def edge_band(x0: float, x1: float, y: float, amp: float, seed: int, scale: float = 180, step: float = 6,
              down: bool = True, far: float | None = None, bumps: float = 0.0, bump_w: float = 60) -> list[tuple[float, float]]:
    """가로로 긴 띠의 흔들린 가장자리. down=True면 위(화면 밖)에서 내려와 흔들린 아래 가장자리에서 끝난다(잎 덮개).
    False면 아래(far)에서 올라와 흔들린 위 가장자리(땅·덤불). bumps > 0이면 잎 덩어리처럼 둥근 혹이 생긴다."""
    xs = np.arange(x0 - step, x1 + step * 2, step)
    ys = y + amp * fbm1(xs, seed, scale, 4)
    if bumps:
        ph = xs / bump_w + fbm1(xs, seed + 5, bump_w * 3, 2) * 2
        ys = ys + (1 if down else -1) * bumps * np.abs(np.sin(ph * math.pi))
    edge = list(zip(xs.tolist(), ys.tolist()))
    if far is None:
        far = -40 if down else H + 40
    return edge + [(x1 + step * 2, far), (x0 - step, far)]


def leaf(x: float, y: float, size: float, ang: float, ratio: float = 0.42) -> list[tuple[float, float]]:
    """뾰족한 잎 하나(끝이 뾰족한 렌즈 모양)."""
    pts = []
    for i in range(9):
        t = i / 8
        w = math.sin(t * math.pi) * size * ratio * (1 - 0.35 * t)
        pts.append((t * size, w))
    pts += [(t, -w) for t, w in reversed(pts[1:-1])]
    c, s = math.cos(ang), math.sin(ang)
    return [(x + px * c - py * s, y + px * s + py * c) for px, py in pts]


def tapered(path: list[tuple[float, float]], w0: float, w1: float) -> list[tuple[float, float]]:
    """선을 따라 굵기가 w0 → w1로 가늘어지는 띠."""
    left, right = [], []
    n = len(path)
    for i, (x, y) in enumerate(path):
        xa, ya = path[max(i - 1, 0)]
        xb, yb = path[min(i + 1, n - 1)]
        dx, dy = xb - xa, yb - ya
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln
        w = (w0 + (w1 - w0) * i / max(n - 1, 1)) / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return left + right[::-1]


def bbox(polys) -> tuple[float, float, float, float]:
    xs = [p[0] for poly in polys for p in poly]
    ys = [p[1] for poly in polys for p in poly]
    return min(xs), min(ys), max(xs), max(ys)


# ---------------------------------------------------------------- 캔버스


class Canvas:
    """층 하나. 미리 곱한 RGBA(0~1)."""

    def __init__(self, width: int, name: str):
        self.w = width
        self.name = name
        self.p = np.zeros((H, width, 4), np.float32)

    # 모양 → 덮개(0~1). 네모 [x0, x1) × [y0, y1) 안에서만.
    def mask(self, polys, pad: float = 4, blur: float = 0.0):
        if not polys:
            return None
        bx0, by0, bx1, by1 = bbox(polys)
        pad += blur * 3
        x0, y0 = max(int(math.floor(bx0 - pad)), 0), max(int(math.floor(by0 - pad)), 0)
        x1, y1 = min(int(math.ceil(bx1 + pad)), self.w), min(int(math.ceil(by1 + pad)), H)
        if x1 <= x0 or y1 <= y0:
            return None
        im = Image.new("L", ((x1 - x0) * SS, (y1 - y0) * SS), 0)
        d = ImageDraw.Draw(im)
        for poly in polys:
            if len(poly) >= 3:
                d.polygon([((x - x0) * SS, (y - y0) * SS) for x, y in poly], fill=255)
        im = im.resize((x1 - x0, y1 - y0), Image.BOX)
        if blur > 0:
            im = im.filter(ImageFilter.GaussianBlur(blur))
        return x0, y0, np.asarray(im).astype(np.float32) / 255.0

    def fill(self, polys, color, alpha: float = 1.0, blur: float = 0.0, m=None):
        """모양을 칠한다. color = 색(배열 3) 또는 함수 f(xx, yy, mask) → (h, w, 3) (xx·yy는 층 좌표)."""
        m = m or self.mask(polys, blur=blur)
        if m is None:
            return
        x0, y0, a = m
        h, w = a.shape
        if callable(color):
            yy, xx = np.mgrid[y0:y0 + h, x0:x0 + w].astype(np.float32)
            c = color(xx, yy, a)
            if isinstance(c, tuple):  # (색, 알파 곱)
                c, am = c
                a = a * am
        else:
            c = np.broadcast_to(np.asarray(color, np.float32), (h, w, 3))
        a = (a * alpha)[:, :, None]
        reg = self.p[y0:y0 + h, x0:x0 + w]
        reg[:, :, :3] = c * a + reg[:, :, :3] * (1 - a)
        reg[:, :, 3:] = a + reg[:, :, 3:] * (1 - a)

    def glow(self, polys, color, alpha: float, blur: float):
        """빛: 흐린 모양을 밝게 얹는다(이미 칠한 곳만 밝히고, 빈 곳에는 옅은 빛 자체를 남긴다)."""
        self.fill(polys, color, alpha, blur)

    def gradient_rect(self, x0, y0, x1, y1, stops):
        """세로 그라데이션 네모(하늘 등). stops = [(0~1, 색 배열)]."""
        def f(xx, yy, a):
            t = (yy - y0) / max(y1 - y0, 1)
            out = np.zeros(xx.shape + (3,), np.float32)
            ts = [s[0] for s in stops]
            for ch in range(3):
                out[:, :, ch] = np.interp(t, ts, [s[1][ch] for s in stops])
            return out
        self.fill([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], f)

    def image(self, blur: float = 0.0, grain: float = 0.012, seed: int = 0) -> Image.Image:
        p = self.p.copy()
        if grain:  # 종이 결(아주 약하게, 큰 무늬 — 낟알 잡음은 PNG를 키운다)
            yy, xx = np.mgrid[0:H, 0:self.w].astype(np.float32)
            n = noise2(xx, yy, 140, 30, seed + 900, 2) - 0.5
            p[:, :, :3] *= (1 + n * grain * 2)[:, :, None]
        a = p[:, :, 3:4]
        rgb = np.where(a > 1e-4, p[:, :, :3] / np.maximum(a, 1e-4), 0)
        arr = np.concatenate([np.clip(rgb, 0, 1), np.clip(a, 0, 1)], axis=2)
        out = Image.fromarray((arr * 255 + 0.5).astype(np.uint8), "RGBA")
        if blur > 0:
            pm = np.asarray(out).astype(np.float32)
            pm[:, :, :3] *= pm[:, :, 3:4] / 255.0
            bl = np.asarray(Image.fromarray(pm.astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(blur))).astype(np.float32)
            al = np.maximum(bl[:, :, 3:4], 1e-3)
            bl[:, :, :3] = np.where(al > 1, bl[:, :, :3] * 255.0 / al, 0)
            out = Image.fromarray(np.clip(bl, 0, 255).astype(np.uint8), "RGBA")
        return out

    def layer(self, blur: float = 0.0, seed: int = 0) -> "pa.Layer":
        return pa.Layer(self.w, self.image(blur, seed=seed))


def rng_for(*key) -> random.Random:
    return random.Random("|".join(map(str, key)))


# ---------------------------------------------------------------- 움직이는 띠(#158)


def wrapped(polys, w: float):
    """가로로 되풀이하는 띠(fx_ 구름·안개)용: 양 끝을 넘는 모양을 반대쪽에도 그려 이음매가 안 보이게."""
    out = []
    for poly in polys:
        out.append(poly)
        xs = [p[0] for p in poly]
        if min(xs) < 0:
            out.append([(x + w, y) for x, y in poly])
        if max(xs) > w:
            out.append([(x - w, y) for x, y in poly])
    return out


def cloud(cv: "Canvas", cx: float, cy: float, w: float, h: float, seed: int,
          top, bottom, rim=None, sun_dx: float = 1.0, alpha: float = 0.9, flat: float = 0.3,
          puffs: int | None = None, soft: float = 4.0, wrap: bool = True, tails: int = 2) -> None:
    """붓으로 칠한 듯한 납작한 구름(#158). 둥근 공을 쌓지 않는다 — 옆으로 긴 덩이 몇 개가 겹친 실루엣,
    가장자리는 잡음으로 갉아 부드럽게 번지고, 바람 아래쪽(왼쪽)으로 옅은 꼬리가 끌린다.
    색은 장면 하늘에서 가져온다: top(빛 받는 윗면) → bottom(아랫면, 노을·그늘), 해 쪽(sun_dx 부호) 가장자리에 rim.
    명암 차이를 작게 두어 하늘에 녹게 한다. cy = 구름 바닥 높이. wrap이면 띠 양 끝에서 이어진다(fx_ 띠)."""
    rng = random.Random(seed)
    n = puffs or max(3, int(w / (h * 1.1)))
    sd = 1.0 if sun_dx >= 0 else -1.0
    polys = []
    for i in range(n):
        t = (i + 0.5) / n
        bx = cx - w / 2 + t * w + rng.uniform(-0.3, 0.3) * w / n
        rise = math.sin(t * math.pi) ** 0.6
        rx = w / n * rng.uniform(0.75, 1.15)
        ry = h * (0.3 + 0.45 * rise) * rng.uniform(0.8, 1.15)
        polys.append(blob(bx, cy - ry * 0.55, rx, ry, seed * 31 + i, 0.22, 80, flat_bottom=cy + h * 0.06))
    polys.append(blob(cx, cy - h * 0.12, w * 0.55, h * flat, seed * 7 + 99, 0.18, 90, flat_bottom=cy + h * 0.08))
    if wrap:
        polys = wrapped(polys, cv.w)
    y_top = cy - h

    def color(xx, yy, a):
        nz = noise2(xx, yy, 46, 22, seed + 3, 3)
        v = np.clip(smooth(y_top, cy + h * 0.1, yy) + (nz - 0.5) * 0.35, 0, 1)[:, :, None]
        c = mix(top, bottom, v)
        if rim is not None:
            side = np.clip((xx - cx) / (w * 0.5) * sd, 0, 1)
            k = np.clip(side * (1 - v[:, :, 0]) * 0.7 + (1 - a) * side * 0.6, 0, 0.75)[:, :, None]
            c = mix(c, rim, k)
        # 가장자리를 잡음으로 갉는다(붓 끝이 마른 듯)
        en = noise2(xx, yy, 18, 10, seed + 9, 2)
        am = np.clip((a - 0.25 + (en - 0.5) * 0.7) / 0.5, 0, 1)
        return c, am

    cv.fill(polys, color, alpha=alpha, blur=soft)
    # 바람 아래(왼쪽)로 끌리는 옅은 꼬리
    for k in range(tails):
        ty = cy - h * rng.uniform(0.05, 0.45)
        x0 = cx - w * rng.uniform(0.25, 0.45)
        ln = w * rng.uniform(0.35, 0.7)
        path = [(x0, ty), (x0 - ln * 0.5, ty + rng.uniform(-6, 6)), (x0 - ln, ty + rng.uniform(-10, 4))]
        tail = [tapered(path, h * rng.uniform(0.12, 0.22), 1.0)]
        if wrap:
            tail = wrapped(tail, cv.w)
        cv.fill(tail, mix(top, bottom, 0.45), alpha=alpha * 0.4, blur=soft * 1.5)
