"""렌더(EXR) → 그림체 RGBA: 붓결로 뭉치고, 얇은 따뜻한 갈색 윤곽선을 두르고, 거리 안개를 섞는다."""
import cv2
import numpy as np
import OpenEXR

INK = np.array([44, 20, 26], np.float32) / 255 * .42


def _load(path):
    ch = {}
    for p in OpenEXR.File(path).parts:
        for k, c in p.channels.items():
            ch[k.lower()] = np.asarray(c.pixels, np.float32)

    def get(name):
        return next(v for k, v in ch.items() if name in k)
    rgba = get('combined')
    return rgba, np.dstack([get('normal.' + c) for c in 'xyz']), get('depth.z'), np.rint(get('material index')).astype(int)


def paint(path, line_weights, scale=1.0, lines=1.0, brush=1.0):
    """→ (float RGBA(0~1, sRGB, RGB 순서), 재질 번호). line_weights[재질 번호] = 윤곽선 세기."""
    rgba, nrm, z, mi = _load(path)
    a = np.clip(rgba[..., 3], 0, 1)
    rgb = np.clip(rgba[..., :3] / np.maximum(a, 1e-4)[..., None], 0, None)
    rgb = rgb / (1 + rgb * .18)                         # 밝은 곳만 눌러 준다
    s = np.where(rgb <= .0031308, rgb * 12.92, 1.055 * np.power(np.maximum(rgb, 1e-6), 1 / 2.4) - .055)
    img = (np.clip(s, 0, 1) * 255).astype(np.uint8)
    sm = cv2.edgePreservingFilter(img, flags=1, sigma_s=18 * scale * brush, sigma_r=.22)
    sm = cv2.addWeighted(sm, .82, img, .18, 0).astype(np.float32) / 255
    # 윤곽선: 깊이가 끊기는 곳은 굵게, 면이 꺾이는 곳은 얇게
    zz = np.where(a < .5, 400., np.minimum(z, 400.)).astype(np.float32)
    e1 = np.clip(np.maximum(np.abs(cv2.Laplacian(zz, cv2.CV_32F, ksize=1)) - .12, 0) / .35, 0, 1)
    if scale >= 1:
        e1 = cv2.dilate(e1, np.ones((2, 2), np.uint8))
    g = sum(np.abs(cv2.Sobel(nrm[..., i], cv2.CV_32F, 1, 0, ksize=3)) + np.abs(cv2.Sobel(nrm[..., i], cv2.CV_32F, 0, 1, ksize=3)) for i in range(3)) / 4
    e2 = np.clip(g - .55, 0, 1)
    w = np.array(line_weights, np.float32)[np.clip(mi, 0, len(line_weights) - 1)]
    w = cv2.erode(w, np.ones((3, 3), np.uint8))
    e = np.clip(np.maximum(e1 * .62, e2 * .3), 0, 1) * w * lines
    e = cv2.GaussianBlur(e, (0, 0), .7 * max(scale, .5))[..., None]
    out = sm * (1 - e) + (sm * .36 + INK) * e
    return np.dstack([np.clip(out, 0, 1), a]).astype(np.float32), mi


def haze(img, color, amount, top=None):
    """거리 안개. amount = 섞는 양, top = (위 y, 아래 y, 더할 양) 아래로 갈수록 짙게."""
    h = img.shape[0]
    k = np.full((h, 1, 1), amount, np.float32)
    if top:
        y = np.arange(h, dtype=np.float32) / h * 1080
        k += (np.clip((y - top[0]) / (top[1] - top[0]), 0, 1) * top[2])[:, None, None]
    k = np.clip(k, 0, 1)
    out = img.copy()
    out[..., :3] = img[..., :3] * (1 - k) + np.array(color, np.float32) / 255 * k
    return out


def glow(img, poly, color, amount, blur, scale=1.0):
    """빛줄기: 다각형을 흐리게 밝힌다(있는 그림 위에만)."""
    m = np.zeros(img.shape[:2], np.float32)
    cv2.fillPoly(m, [np.array([(x * scale, y * scale) for x, y in poly], np.int32)], 1.0)
    m = cv2.GaussianBlur(m, (0, 0), blur * scale)[..., None] * amount
    out = img.copy()
    c = np.array(color, np.float32) / 255
    out[..., :3] = 1 - (1 - img[..., :3]) * (1 - c * m)
    return out


def shade(img, y0, y1, amount, color=(30, 16, 34), scale=1.0):
    """세로 방향 그늘: 화면 y0에서 0, y1에서 amount."""
    y = np.arange(img.shape[0], dtype=np.float32) / scale
    k = (np.clip((y - y0) / (y1 - y0), 0, 1) * amount)[:, None, None]
    out = img.copy()
    out[..., :3] = img[..., :3] * (1 - k) + np.array(color, np.float32) / 255 * k
    return out


def _noise(h, w, seed, cell):
    """0~1 부드러운 잡음(가로로 긴 덩어리)."""
    g = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp = 0.0
    for k in range(3):
        cx, cy = cell[0] / 2 ** k, cell[1] / 2 ** k
        q = g.random((max(2, int(h / cy) + 2), max(2, int(w / cx) + 2)), np.float32)
        out += cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC) * .5 ** k
        amp += .5 ** k
    return np.clip(out / amp, 0, 1)


def mist(img, color, density, seed=1, cell=(420, 70), rough=.7, under=False, scale=1.0):
    """안개. density(x, y) → 0~1(제 크기 좌표, numpy 배열). under면 그림 뒤에 깔고, 아니면 그림 위에 덮는다(빈 곳에도 생긴다)."""
    h, w = img.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) / scale
    n = _noise(h, w, seed, (cell[0] * scale, cell[1] * scale))
    k = np.clip(density(x, y) * (1 - rough + rough * 2 * n), 0, 1)[..., None]
    c = np.array(color, np.float32) / 255
    a = img[..., 3:]
    if under:
        oa = a + k * (1 - a)
        rgb = (img[..., :3] * a + c * k * (1 - a)) / np.maximum(oa, 1e-4)
    else:
        oa = k + a * (1 - k)
        rgb = (c * k + img[..., :3] * a * (1 - k)) / np.maximum(oa, 1e-4)
    return np.dstack([rgb, oa]).astype(np.float32)


def streaks(img, color, density, seed=1, cell=(170, 6), scale=1.0):
    """물비늘: 가로로 긴 밝은 결. density(x, y) → 0~1. 그림이 있는 곳에만 묻는다."""
    h, w = img.shape[:2]
    x, y = grid(img, scale)
    n = _noise(h, w, seed, (cell[0] * scale, max(2.0, cell[1] * scale)))
    return tint(img, color, np.clip((n - .53) * 7, 0, 1) * density(x, y))


def tint(img, color, k):
    """그림이 있는 곳만 색에 묻는다. k = 0~1 배열."""
    out = img.copy()
    k = np.clip(k, 0, 1)[..., None]
    out[..., :3] = img[..., :3] * (1 - k) + np.array(color, np.float32) / 255 * k
    return out


def grid(img, scale=1.0):
    """제 크기 좌표의 (x, y) 배열."""
    y, x = np.mgrid[0:img.shape[0], 0:img.shape[1]].astype(np.float32) / scale
    return x, y


def ramp(v, a, b):
    """a에서 0, b에서 1(부드럽게)."""
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def halo(img, x, y, r, color, amount, scale=1.0):
    """등불 번짐: 그림과 빈 곳 모두에 빛무리."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / scale
    d = np.hypot(xx - x, yy - y) / r
    k = (np.exp(-d * d * 3.2) * .75 + np.exp(-d * d * 28) * .6) * amount
    k = np.clip(k, 0, .95)[..., None]
    c = np.array(color, np.float32) / 255
    a = img[..., 3:]
    oa = a + k * (1 - a)
    lit = 1 - (1 - img[..., :3]) * (1 - c * k)
    rgb = (lit * a + c * k * (1 - a)) / np.maximum(oa, 1e-4)
    return np.dstack([rgb, oa]).astype(np.float32)


def fade(img, k):
    """k(0~1 배열)만큼 투명하게 남긴다."""
    out = img.copy()
    out[..., 3] *= k
    return out


def save(img, path):
    o = (np.clip(img, 0, 1) * 255 + .5).astype(np.uint8)
    o[o[..., 3] == 0] = 0
    cv2.imwrite(path, cv2.cvtColor(o, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 9])
