"""장소 환경음·자리 소리·긴 효과음을 실제 현장 녹음으로 만든다(#122).

녹음은 대부분 BigSoundBank.com(Joseph SARDIN 등, CC0)과 위키미디어 공용·OpenGameArt(CC0)에서 받는다.
받은 원본은 저장소에 넣지 않고 CACHE(기본 ~/.cache/the-way-back/sound)에 둔다. 없으면 URL에서 받는다.
출처는 CREDITS.md "소리" 표. 원본마다 가장 고른(소리 크기가 덜 출렁이는) 구간을 골라
끝과 처음을 겹쳐(크로스페이드) 딸깍 없이 이어지는 반복 소리로 만들고, 장면표의 소리 흐름에 맞게 겹친다.

    python3 tools/ambience_sound.py            # 다 만든다
    python3 tools/ambience_sound.py amb_field  # 이름 앞머리로 골라서
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import urllib.request
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import placeholder_sound as ps  # noqa: E402  ogg 저장·소리 크기 맞추기를 같이 쓴다

RATE = 44100
OUT = ROOT / "assets/audio/ambience"
CACHE = Path(os.environ.get("WAYBACK_SOUND_CACHE", Path.home() / ".cache/the-way-back/sound"))
UA = "TheWayBackGame/1.0 (indie game; sound build tool)"
BSB = "https://bigsoundbank.com/UPLOAD/bwf-en/{:04d}.wav"

# 원본: 이름 → (받을 곳, 출처 페이지, 지은이, 라이선스). CREDITS.md와 같이 고친다.
SOURCES = {
    "house_room": (BSB.format(2458), "https://bigsoundbank.com/sound-atmosphere-in-a-house-s2458.html", "Joseph SARDIN", "CC0"),
    "house_window_wind": (BSB.format(147), "https://bigsoundbank.com/whistling-of-the-wind-1-s0147.html", "Joseph SARDIN", "CC0"),
    "house_chimes": (BSB.format(2687), "https://bigsoundbank.com/cluster-chimes-1-s2687.html", "Pierre SIBANARCO", "CC0"),
    "field_grass": (BSB.format(908), "https://bigsoundbank.com/wind-in-tall-grass-s0908.html", "Joseph SARDIN", "CC0"),
    "field_birds": (BSB.format(912), "https://bigsoundbank.com/campaign-morning-s0912.html", "Joseph SARDIN", "CC0"),
    "station_birds": (BSB.format(1859), "https://bigsoundbank.com/evening-birds-s1859.html", "Joseph SARDIN", "CC0"),
    "station_breeze": (BSB.format(907), "https://bigsoundbank.com/wind-in-shrub-s0907.html", "Joseph SARDIN", "CC0"),
    "forest_crickets": (BSB.format(1880), "https://bigsoundbank.com/campaign-at-night-4-s1880.html", "Joseph SARDIN", "CC0"),
    "forest_trees": (BSB.format(904), "https://bigsoundbank.com/forest-wind-in-the-trees-s0904.html", "Joseph SARDIN", "CC0"),
    "forest_owls": (BSB.format(429), "https://bigsoundbank.com/owls-s0429.html", "Joseph SARDIN", "CC0"),
    "river_stream": (BSB.format(1354), "https://bigsoundbank.com/small-stream-4-s1354.html", "Joseph SARDIN", "CC0"),
    "bridge_wind": (BSB.format(154), "https://bigsoundbank.com/strong-wind-4-s0154.html", "Joseph SARDIN", "CC0"),
    "bridge_masts": (BSB.format(2443), "https://bigsoundbank.com/masts-whistling-1-s2443.html", "Dorian CLAIR", "CC0"),
    "bridge_creak": (BSB.format(616), "https://bigsoundbank.com/creaking-metallic-door-s0616.html", "Joseph SARDIN", "CC0"),
    "ferry_pontoon": (BSB.format(1444), "https://bigsoundbank.com/pontoon-marina-s1444.html", "Joseph SARDIN", "CC0"),
    "ferry_ropes": (BSB.format(3417), "https://bigsoundbank.com/rope-s3417.html", "Joseph SARDIN & Axeline T.", "CC0"),
    "brook_waterfall": (BSB.format(996), "https://bigsoundbank.com/mini-waterfall-s0996.html", "Joseph SARDIN", "CC0"),
    "rain_puddle": (BSB.format(1290), "https://bigsoundbank.com/rain-on-puddle-s1290.html", "Joseph SARDIN", "CC0"),
    "tractor_baler": (BSB.format(949), "https://bigsoundbank.com/tractor-and-baler-s0949.html", "Joseph SARDIN", "CC0"),
}


def fetch(name: str) -> Path:
    url = SOURCES[name][0]
    path = CACHE / f"{name}{Path(url).suffix}"
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
            f.write(r.read())
    return path


def load(name: str) -> np.ndarray:
    """원본을 모노 44.1kHz 실수로(ffmpeg로 읽기만 한다)."""
    src = fetch(name)
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "x.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-ac", "1", "-ar", str(RATE),
                        "-sample_fmt", "s16", str(p)], check=True)
        with wave.open(str(p)) as w:
            return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768


def band(x: np.ndarray, lo: float = 0.0, hi: float = 0.0) -> np.ndarray:
    """부드러운 대역 거르개(FFT). lo만 주면 낮은 소리를 걷고, hi만 주면 높은 소리를 걷는다."""
    spec = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / RATE)
    g = np.ones_like(fr)
    if lo:
        g *= np.clip((fr - lo * 0.6) / (lo * 0.4), 0, 1)
    if hi:
        g *= np.clip((hi * 1.5 - fr) / (hi * 0.5), 0, 1)
    return np.fft.irfft(spec * g, len(x))


def evenest(x: np.ndarray, seconds: float, skip: float = 2.0) -> int:
    """seconds 길이 창 중 소리 크기가 가장 덜 출렁이는 곳의 시작(표본). 처음 skip초는 건너뛴다."""
    hop = RATE // 2
    frames = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2) + 1e-12) for i in range(0, len(x) - hop, hop)])
    db = 20 * np.log10(frames)
    win = int(seconds * 2)
    best, best_i = 1e9, int(skip * 2)
    for i in range(int(skip * 2), max(int(skip * 2) + 1, len(db) - win)):
        seg = db[i:i + win]
        score = np.std(seg) + 0.5 * (np.max(seg) - np.median(seg))
        if score < best:
            best, best_i = score, i
    return best_i * hop


def loop(x: np.ndarray, seconds: float, start: int | None = None, fade: float = 3.0) -> np.ndarray:
    """끝과 처음이 이어지는 seconds초 반복: seconds + fade초를 잘라 끝 fade초를 처음에 겹친다(같은 세기로)."""
    n, f = int(seconds * RATE), int(fade * RATE)
    if start is None:
        start = evenest(x, seconds + fade)
    seg = x[start:start + n + f]
    if len(seg) < n + f:  # 원본이 짧으면 이어 붙인다
        seg = np.concatenate([seg] * (int((n + f) / max(1, len(seg))) + 1))[:n + f]
    t = np.linspace(0, np.pi / 2, f)
    out = seg[:n].copy()
    out[:f] = seg[:f] * np.sin(t) + seg[n:n + f] * np.cos(t)
    return out


def events(x: np.ndarray, count: int, length: float, gap: float = 6.0) -> list[np.ndarray]:
    """원본에서 가장 또렷한 순간 count개를 length초씩 잘라(앞뒤로 사라지게) 돌려준다."""
    hop = RATE // 10
    rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    picks, used = [], np.zeros_like(rms, dtype=bool)
    for i in np.argsort(rms)[::-1]:
        if used[i]:
            continue
        c = i * hop
        a = max(0, c - int(length * RATE * 0.3))
        seg = x[a:a + int(length * RATE)]
        if len(seg) < int(length * RATE) * 0.8:
            continue
        env = np.minimum(1, np.minimum(np.arange(len(seg)), np.arange(len(seg))[::-1]) / (0.25 * RATE))
        picks.append(seg * env)
        used[max(0, i - int(gap * 10)):i + int(gap * 10)] = True
        if len(picks) >= count:
            break
    return picks


def place(bed: np.ndarray, ev: np.ndarray, at: float) -> None:
    i = int(at * RATE) % len(bed)
    end = min(len(bed), i + len(ev))
    bed[i:end] += ev[:end - i]
    if end - i < len(ev):  # 반복 소리라 넘친 만큼 처음으로
        bed[:len(ev) - (end - i)] += ev[end - i:]


def rms_db(x: np.ndarray, db: float) -> np.ndarray:
    return ps.db_rms(x, db)


def pitch(x: np.ndarray, semitones: float) -> np.ndarray:
    r = 2 ** (semitones / 12)
    return np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x)


LOOP = 40.0

# ---------------------------------------------------------------- 장소 환경음 (장면표 소리 흐름: 생활음 → 자연음 → 물소리)


def amb_house():
    # 오래된 나무집 오후: 고른 방 공기 + 창으로 드는 바람(낮게) + 현관 풍경(드문드문)
    room = loop(load("house_room"), LOOP)
    wind = band(loop(load("house_window_wind"), LOOP), 200, 2500)
    bed = rms_db(room, -38) + rms_db(wind, -48)
    for k, ev in enumerate(events(load("house_chimes"), 3, 4.0, gap=20)):
        place(bed, rms_db(band(ev, 800), -46) * 1.0, 6 + k * 13)
    return rms_db(bed, -36)


def amb_field():
    # 금빛 들판: 키 큰 풀 사이 바람 + 멀리 새
    grass = loop(load("field_grass"), LOOP)
    birds = band(loop(load("field_birds"), LOOP), 1200)
    return rms_db(rms_db(grass, -27) + rms_db(birds, -36), -27)


def amb_station():
    # 저녁 간이역: 마지막 새소리 + 덤불 바람. 안내 방송·기차는 없다(노을 정적)
    birds = band(loop(load("station_birds"), LOOP), 900)
    breeze = band(loop(load("station_breeze"), LOOP), 150, 3000)
    return rms_db(rms_db(birds, -40) + rms_db(breeze, -43), -38)


def amb_forest():
    # 저녁 숲: 풀벌레 + 나뭇잎 바람, 멀리 올빼미 한 번
    crickets = loop(load("forest_crickets"), LOOP)
    trees = band(loop(load("forest_trees"), LOOP), 150)
    bed = rms_db(crickets, -34) + rms_db(trees, -38)
    owl = events(load("forest_owls"), 1, 3.0)
    if owl:
        place(bed, rms_db(band(owl[0], 250, 3000), -44), 24)
    return rms_db(bed, -32)


def amb_riverside():
    # 강가: 돌 위를 흐르는 고른 물
    return rms_db(loop(load("river_stream"), LOOP), -28)


def amb_bridge():
    # 철교: 높은 바람 + 줄이 우는 쇳소리 같은 바람, 드문 쇠 삐걱임, 아래 먼 강물
    wind = band(loop(load("bridge_wind"), LOOP), 120)
    masts = loop(load("bridge_masts"), LOOP)
    river = band(loop(load("river_stream"), LOOP), 0, 1500)
    bed = rms_db(wind, -30) + rms_db(masts, -38) + rms_db(river, -44)
    for k, ev in enumerate(events(load("bridge_creak"), 2, 2.5, gap=8)):
        place(bed, rms_db(band(pitch(ev, -5), 120, 3000), -44), 11 + k * 17)
    return rms_db(bed, -29)


def amb_ferry():
    # 안개 낀 나루터: 나무 배에 찰랑이는 물, 밧줄 삐걱임 드문드문(물소리와 주제 선율만 남는다)
    water = band(loop(load("ferry_pontoon"), LOOP), 120, 6000)
    bed = rms_db(water, -38)
    for k, ev in enumerate(events(load("ferry_ropes"), 2, 3.0, gap=10)):
        place(bed, rms_db(band(ev, 200), -48), 9 + k * 19)
    return rms_db(bed, -38)


def amb_crossing():
    # 강 위: 배 밑의 아주 작은 물소리만
    water = band(loop(load("ferry_pontoon"), LOOP, start=int(70 * RATE)), 120, 2500)
    return rms_db(water, -44)


def pos_forest_water():
    # 숲 끝(4-4) 물소리: 가까이 갈수록 커진다(자리 소리)
    return rms_db(loop(load("brook_waterfall"), 30.0), -25)


def sfx_rain_01():
    # 0-1 오프닝 밤 빗소리(한 번, 약 14초): 앞뒤가 부드럽게
    x = load("rain_puddle")
    s = evenest(x, 14.0)
    seg = x[s:s + 14 * RATE]
    t = np.arange(len(seg)) / RATE
    seg = np.tanh(seg / (np.percentile(np.abs(seg), 99.5) + 1e-9)) * np.percentile(np.abs(seg), 99.5)  # 빗방울 끝을 눌러 고르게
    return rms_db(seg * np.clip(t / 1.5, 0, 1) * np.clip((14 - t) / 3.0, 0, 1), -25)


def sfx_tractor_01():
    # 2-4 트랙터 엔진(한 번, 약 16초, 트랙터에 붙은 2D 소리라 거리는 게임이 맞춘다)
    x = load("tractor_baler")
    s = evenest(x, 16.0, skip=1.0)
    seg = x[s:s + 16 * RATE]
    t = np.arange(len(seg)) / RATE
    return rms_db(band(seg, 60) * np.clip(t / 1.0, 0, 1) * np.clip((16 - t) / 2.0, 0, 1), -23)


SOUNDS = {
    "amb_house": amb_house, "amb_field": amb_field, "amb_station": amb_station, "amb_forest": amb_forest,
    "amb_riverside": amb_riverside, "amb_bridge": amb_bridge, "amb_ferry": amb_ferry, "amb_crossing": amb_crossing,
    "pos_forest_water": pos_forest_water, "sfx_rain_01": sfx_rain_01, "sfx_tractor_01": sfx_tractor_01,
}


def main() -> int:
    only = sys.argv[1:]
    OUT.mkdir(parents=True, exist_ok=True)
    ps.OUT = OUT
    ps.RATE = RATE
    for name, fn in SOUNDS.items():
        if only and not any(name.startswith(o) for o in only):
            continue
        ps.save_ogg(name, fn())
    return 0


if __name__ == "__main__":
    sys.exit(main())
