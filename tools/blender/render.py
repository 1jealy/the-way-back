"""블렌더로 장소의 배경 층을 뽑는다.

  python tools/blender/render.py station                 # 모든 층을 제 크기로 → assets/art/placeholder/station/
  python tools/blender/render.py station ground --scale .5 --out /tmp/p   # 빠르게 훑어보기
"""
import argparse
import importlib
import pathlib
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE / 'places')]
import numpy as np  # noqa: E402

import bpy  # noqa: E402
import kit  # noqa: E402
import paint  # noqa: E402

LAP = 24


def render_layer(place, layer, job, scale, samples, span):
    kit.reset(job.get('seed', 7))
    place.setup()
    job['build']()
    n = kit.flush()
    w = round(job['width'] * scale)
    h = round(1080 * scale)
    acc = np.zeros((h, w, 4), np.float32)
    mask = np.zeros((h, w), np.float32)     # job['mask'] 재질이 보이는 곳(물 등)
    ids = [kit.MATS[m].pass_index for m in job.get('mask', ())]
    lines = [1.0] + list(kit.LINE.values())
    made_lights = {}
    done = 0                                # 지금까지 채운 오른쪽 끝
    for i, (light, x0, x1) in enumerate(job['parts']):
        if span and (x1 <= span[0] or x0 >= span[1]):
            continue
        x0, x1 = max(0, x0 - LAP), min(job['width'], x1 + LAP)     # 이웃 조각과 겹쳐 이음매를 없앤다
        rx0, rx1 = (max(x0, span[0]), min(x1, span[1])) if span else (x0, x1)
        if light not in made_lights:
            before = set(bpy.data.objects)
            place.light(light)
            made_lights[light] = list(set(bpy.data.objects) - before)
            made_lights[light, 'world'] = bpy.context.scene.world
        for key, objs in made_lights.items():
            if isinstance(key, str):
                for o in objs:
                    o.hide_render = key != light
        bpy.context.scene.world = made_lights[light, 'world']
        job.get('camera', kit.camera)(rx0 / 100, rx1 / 100)
        with tempfile.TemporaryDirectory() as t:
            p = f'{t}/r.exr'
            kit.render(p, samples, scale)
            img, mi = paint.paint(p, lines, scale, job.get('lines', 1.0), job.get('brush', 1.0))
        a, b = round(rx0 * scale), round(rx0 * scale) + img.shape[1]
        img, mi = img[:, :w - a], mi[:, :w - a]
        b = min(b, w)
        k = np.ones(b - a, np.float32)
        if done > a:                        # 앞 조각과 겹친 구간은 서서히 바뀐다
            t = np.linspace(0, 1, done - a)
            k[:done - a] = t * t * (3 - 2 * t)
        k = k[None, :, None]
        acc[:, a:b] = acc[:, a:b] * (1 - k) + img * k
        mask[:, a:b] = mask[:, a:b] * (1 - k[..., 0]) + np.isin(mi, ids) * k[..., 0]
        done = b
    if job.get('haze'):
        acc = paint.haze(acc, *job['haze'])
    return place.finish(layer, acc, paint, scale, mask), n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('place')
    ap.add_argument('layers', nargs='*')
    ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--samples', type=int, default=20)
    ap.add_argument('--span', type=int, nargs=2, help='장소 x 구간만(훑어보기)')
    ap.add_argument('--out')
    a = ap.parse_args()
    place = importlib.import_module(a.place)
    out = pathlib.Path(a.out) if a.out else HERE.parents[1] / 'assets/art/placeholder' / a.place
    out.mkdir(parents=True, exist_ok=True)
    if (a.scale != 1.0 or a.span) and not a.out:
        sys.exit('훑어보기(--scale, --span)는 --out이 있어야 한다')
    for layer in a.layers or place.JOBS:
        job, t = place.JOBS[layer], time.time()
        img, n = render_layer(place, layer, job, a.scale, a.samples, a.span)
        if 'sprite' in job:                     # 장소 층이 아니라 물건 그림 하나(prop/)
            name, y0, y1 = job['sprite']
            to = out if a.out or a.place == 'cut' else out.parent / 'prop'
            paint.save(img[round(y0 * a.scale):round(y1 * a.scale)], str(to / f'{name}.png'))
            print(f'{name}: 꼭짓점 {n}, {time.time() - t:.0f}초', flush=True)
            continue
        tiles = job.get('tiles', 1)
        w = img.shape[1] // tiles
        for i in range(tiles):
            name = f'bg_{a.place}_{layer}' + (f'_{i + 1:02d}' if tiles > 1 else '') + '.png'
            paint.save(img[:, i * w:(i + 1) * w], str(out / name))
        print(f'{layer}: 꼭짓점 {n}, {time.time() - t:.0f}초', flush=True)


main()
