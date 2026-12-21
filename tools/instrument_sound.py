"""미니게임에서 하윤이 내는 소리와 하늘이 발톱을 실제 녹음으로 만든다(#122의 남은 것).

예전에는 코드(사인파·잡음)로 만들었다. 이제 녹음한 악기 한 음을 음 높이별로 맞춰 자른다.

만드는 것(assets/audio/sfx/):
  sfx_flute_<MIDI>      숲 나무 피리(FluteEcho) — 아이오와 대학 MIS 플루트 비브라토 없음 pp
  sfx_kite_<MIDI>       들판 연줄이 우는 소리(KiteFly) — MIS 기타 pp 퉁김, 바람에 떨리는 꼬리
  sfx_toywhistle_<MIDI> 철교·나루터 호루라기(BridgeWhistle·FerryCall) — BigSoundBank "Wooden whistle (one note)"
  sfx_plink_<MIDI>      강가 물수제비 돌이 닿는 자리의 맑은 소리(StoneSkip) — MIS 비브라폰 mf(손으로 멈춤) + 물방울 녹음
  sfx_breath_NN         헛바람(틀린 음) — BigSoundBank "Blow on piece"
  sfx_dog_claw_NN       하늘이 발톱·발걸음(간이역·숲) — "Wolf run"(sabotovat, CC-BY 3.0, congusbongus 묶음)

<MIDI>는 실제로 울리는 음(휘파람 선율은 적힌 음보다 한 옥타브 위, WhistleTune.midi_hz)이다.
코드(PhraseGame.sampled_tone)는 이 파일이 있으면 쓰고, 없으면 예전처럼 코드로 만든다.

받은 원본은 저장소에 넣지 않고 CACHE(기본 ~/.cache/the-way-back/sound, ambience_sound.py와 같다)에 둔다.
없으면 SOURCES의 주소에서 받는다. 출처는 CREDITS.md "소리" 표.

    python3 tools/instrument_sound.py
"""
from __future__ import annotations

import io
import os
import subprocess
import sys
import tempfile
import urllib.request
import wave
import zipfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import placeholder_sound as ps  # noqa: E402  ogg 저장·선율 읽기를 같이 쓴다

RATE = 44100
CACHE = Path(os.environ.get("WAYBACK_SOUND_CACHE", Path.home() / ".cache/the-way-back/sound"))
OUT = ROOT / "assets/audio/sfx"
UA = "the-way-back-sound-tool/1.0"
MIS = "https://theremin.music.uiowa.edu/sound%20files/MIS/"
BSB = "https://bigsoundbank.com/UPLOAD/ogg/{:04d}.ogg"

# 이름: (받는 주소, 출처 페이지, 만든 사람, 라이선스)
SOURCES = {
    "flute_lo": (MIS + "Woodwinds/flute/Flute.nonvib.pp.B4Bb5.aiff",
                 "https://theremin.music.uiowa.edu/MISflute.html", "University of Iowa EMS (Lawrence Fritts)", "제약 없음"),
    "flute_hi": (MIS + "Woodwinds/flute/Flute.nonvib.pp.C6Bb6.aiff",
                 "https://theremin.music.uiowa.edu/MISflute.html", "University of Iowa EMS (Lawrence Fritts)", "제약 없음"),
    "guitar": (MIS + "Piano_Other/guitar/Guitar.pp.sul_E.C5B5.stereo.aif",
               "https://theremin.music.uiowa.edu/MISguitar.html", "University of Iowa EMS (Lawrence Fritts)", "제약 없음"),
    "vib_lo": (MIS + "Percussion/Vibraphone/Vibraphone.dampen.mf.C5B5.aif",
               "https://theremin.music.uiowa.edu/Misvibraphone.html", "University of Iowa EMS (Lawrence Fritts)", "제약 없음"),
    "vib_hi": (MIS + "Percussion/Vibraphone/Vibraphone.dampen.mf.C6F6.aif",
               "https://theremin.music.uiowa.edu/Misvibraphone.html", "University of Iowa EMS (Lawrence Fritts)", "제약 없음"),
    "wood_whistle": (BSB.format(196), "https://bigsoundbank.com/wooden-whistle-one-note-s0196.html", "Joseph SARDIN", "CC0"),
    "blow": (BSB.format(748), "https://bigsoundbank.com/blow-on-piece-s0748.html", "Joseph SARDIN", "CC0"),
    "water_drops": ("https://opengameart.org/sites/default/files/water%20drops.mp3",
                    "https://opengameart.org/content/water-drops", "CeoxBlackj", "CC0"),
    "footsteps_pack": ("https://opengameart.org/sites/default/files/footsteps_0.zip",
                       "https://opengameart.org/content/footsteps-on-different-surfaces",
                       "sabotovat (Wolf run), congusbongus 묶음", "CC-BY 3.0"),
}

# 녹음 음 높이(반음계로 한 음씩 분 녹음). 음 이름 → 이 녹음에서의 순서.
SCALES = {
    "flute_lo": 71, "flute_hi": 84,   # B4~Bb5, C6~Bb6
    "guitar": 72,                     # C5~B5 (E 줄)
    "vib_lo": 72, "vib_hi": 84,       # C5~B5, C6~F6
}
NOTES = range(77, 89)  # 만들 음(F5~E6). 지금 선율은 79·81·84·86만 쓴다.


# ---- 읽기 ----

def fetch(name: str) -> Path:
    url = SOURCES[name][0]
    path = CACHE / f"{name}{Path(url.replace('%20', ' ')).suffix}"
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=180) as r, open(path, "wb") as f:
            f.write(r.read())
    return path


def decode(src: Path | bytes) -> np.ndarray:
    """모노 44.1kHz 실수로(ffmpeg로 읽기만 한다)."""
    with tempfile.TemporaryDirectory() as tmp:
        if isinstance(src, bytes):
            p_in = Path(tmp) / "in.bin"
            p_in.write_bytes(src)
            src = p_in
        p = Path(tmp) / "x.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-ac", "1", "-ar", str(RATE),
                        "-sample_fmt", "s16", str(p)], check=True)
        with wave.open(str(p)) as w:
            return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768


def load(name: str) -> np.ndarray:
    return decode(fetch(name))


def load_dog_steps() -> list[np.ndarray]:
    with zipfile.ZipFile(fetch("footsteps_pack")) as z:
        names = sorted(n for n in z.namelist() if n.startswith("footsteps/dog/") and n.endswith(".ogg"))
        return [decode(z.read(n)) for n in names]


# ---- 소리 다루기 ----

def envelope(x: np.ndarray, hop: int = 441) -> np.ndarray:
    n = len(x) // hop
    return np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)


def _spectrum(x: np.ndarray, size: int = 1 << 17) -> tuple[np.ndarray, np.ndarray]:
    s = np.abs(np.fft.rfft(x * np.hanning(len(x)), size)) ** 2
    return s, np.fft.rfftfreq(size, 1 / RATE)


def pitch_near(x: np.ndarray, target: float, cents: float = 80.0) -> float:
    """target 둘레(±cents)에서 가장 센 봉우리의 높이(포물선 보간). 이미 무슨 음인지 알 때 정확히 잰다."""
    size = 1 << 18
    s, f = _spectrum(x, size)
    m = np.where((f > target * 2 ** (-cents / 1200)) & (f < target * 2 ** (cents / 1200)))[0]
    i = m[np.argmax(s[m])]
    a, b, c = np.log(s[i - 1:i + 2] + 1e-30)
    off = 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) else 0.0
    return float((i + off) * RATE / size)


def _band(s: np.ndarray, f: np.ndarray, target: float, cents: float = 35.0) -> float:
    return float(np.sum(s[(f > target * 2 ** (-cents / 1200)) & (f < target * 2 ** (cents / 1200))]))


def find_note(x: np.ndarray, midi: int) -> int:
    """반음계 녹음에서 midi 음이 시작하는 자리(표본).
    소리가 커지는 자리마다 그 음 높이의 힘이 앞(0.2초)보다 얼마나 늘었는지 재서 가장 크게 는 곳을 고른다.
    앞 음이 울리고 있어도(비브라폰) 되고, 배음이 기음보다 세도(기타) 안 헷갈린다.
    이웃 반음보다 그 음이 세야 한다(옆 음을 집지 않게)."""
    hop = int(0.01 * RATE)
    env = envelope(x, hop)
    target = hz(midi)
    win = int(0.2 * RATE)
    best = (0.0, -1)
    for i in range(5, len(env) - 30):
        if not (env[i] > env[i - 5] * 1.6 and env[i] > env.max() * 0.02):
            continue
        o = i * hop
        if o - win < 0 or o + int(0.03 * RATE) + win > len(x):
            continue
        sa, f = _spectrum(x[o + int(0.03 * RATE):o + int(0.03 * RATE) + win])
        sb, _ = _spectrum(x[o - win:o])
        here = _band(sa, f, target)
        if here < max(_band(sa, f, target * 2 ** (1 / 12)), _band(sa, f, target * 2 ** (-1 / 12))) * 2:
            continue
        gain = (here - _band(sb, f, target)) / (np.sum(sa[(f > 150) & (f < 6000)]) + 1e-20)
        if gain > best[0]:
            best = (gain, o)
    if best[1] < 0:
        raise RuntimeError(f"{midi}: 녹음에서 음을 못 찾음")
    return best[1]


def onset(x: np.ndarray, at: int, look: float = 0.3) -> int:
    """at 둘레에서 소리가 처음 올라오는 자리(1ms 해상도)."""
    a = max(0, at - int(look * RATE))
    seg = np.abs(x[a:at + int(look * RATE)])
    env = np.convolve(seg, np.ones(44) / 44, mode="same")
    k = np.argmax(env > env.max() * 0.06)
    return a + max(0, k - 44)


def resample(x: np.ndarray, ratio: float) -> np.ndarray:
    """ratio배 빠르게 읽는다(높이가 ratio배). FFT 대역 제한 재표본화."""
    n = max(8, int(round(len(x) / ratio)))
    spec = np.fft.rfft(x)
    keep = min(len(spec), n // 2 + 1)
    out = np.zeros(n // 2 + 1, complex)
    out[:keep] = spec[:keep]
    return np.fft.irfft(out, n) * (n / len(x))


def warp(x: np.ndarray, speed: np.ndarray) -> np.ndarray:
    """시간마다 다른 빠르기로 읽는다(떨림). 4배로 늘린 뒤 보간."""
    up = resample(x, 0.25)
    pos = np.cumsum(speed) * 4
    pos = pos[pos < len(up) - 2]
    return np.interp(pos, np.arange(len(up)), up)


def shelf(x: np.ndarray, lo: float = 0.0, hi: float = 0.0, hi_floor: float = 0.0) -> np.ndarray:
    """부드러운 대역 거르기. hi 위는 hi_floor까지 천천히 줄인다."""
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    g = np.ones_like(f)
    if lo:
        g *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi:
        g *= hi_floor + (1 - hi_floor) / (1 + (f / hi) ** 2)
    return np.fft.irfft(spec * g, len(x))


def fade(x: np.ndarray, attack: float, release: float) -> np.ndarray:
    t = np.arange(len(x)) / RATE
    dur = len(x) / RATE
    return x * np.clip(t / max(attack, 1e-4), 0, 1) * np.clip((dur - t) / release, 0, 1)


def room(x: np.ndarray, seconds: float, wet: float, seed: int, lo: float = 400, hi: float = 5000) -> np.ndarray:
    """바깥 공기의 짧은 울림(잡음 충격 응답). 꼬리가 붙게 뒤를 늘린다."""
    rng = np.random.default_rng(seed)
    n = int(seconds * RATE)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / RATE / (seconds / 6.9))
    ir = shelf(ir, lo, hi)
    ir /= np.sqrt(np.sum(ir ** 2))
    x = np.concatenate([x, np.zeros(n)])
    size = 1 << (2 * len(x) - 1).bit_length()
    w = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[:len(x)]
    out = x + w * wet * (np.std(x) / (np.std(w) + 1e-9))
    tail = int(0.02 * RATE)
    out[-tail:] *= np.linspace(1, 0, tail)
    return out


def hz(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


def tuned(x: np.ndarray, at: int, midi: int, body: tuple[float, float], src_midi: int | None = None) -> float:
    """잘라 낸 음(녹음 음 src_midi)의 실제 높이를 재서 midi에 맞추는 빠르기."""
    a, b = int(at + body[0] * RATE), int(at + body[1] * RATE)
    return hz(midi) / pitch_near(x[a:b], hz(src_midi if src_midi is not None else midi), 80)


def synth_rms(fn, seconds: float) -> float:
    """예전 코드 소리의 크기(같은 크기로 맞춘다 — 게임의 volume_db를 그대로 쓸 수 있게)."""
    t = np.arange(int(seconds * RATE)) / RATE
    rng = np.random.default_rng(0)
    y = fn(t, rng)
    return float(np.sqrt(np.mean(y ** 2)))


def loudness(x: np.ndarray) -> float:
    """가장 센 0.3초의 RMS(음 하나의 들리는 크기). 꼬리 길이가 달라도 같은 크기로 맞추려고."""
    w = int(0.3 * RATE)
    if len(x) <= w:
        return float(np.sqrt(np.mean(x ** 2)))
    c = np.concatenate([[0], np.cumsum(x ** 2)])
    return float(np.sqrt(np.max(c[w:] - c[:-w]) / w))


def save_set(items: list[tuple[str, np.ndarray]], level: float) -> None:
    """한 악기의 음을 모두 같은 크기(가장 센 0.3초 = 예전 코드 소리)로 맞추고, 하나라도 넘치면 다 같이 줄인다
    (소절 안에서 음마다 크기가 달라지지 않게)."""
    norm = [(n, y / (loudness(y) + 1e-12)) for n, y in items]
    gain = min(level, 0.9 / max(np.max(np.abs(y)) for _, y in norm))
    ps.OUT = OUT
    ps.RATE = RATE
    for n, y in norm:
        ps.save_ogg(n, y * gain)


# ---- 악기마다 ----

def pick_note(sources: dict[str, np.ndarray], midi: int) -> tuple[np.ndarray, int, int]:
    """midi에 가장 가까운 녹음 음(녹음 범위 밖이면 끝 음을 옮긴다). (녹음, 시작 자리, 녹음 음)"""
    best = None
    for name, x in sources.items():
        base = SCALES[name]
        top = base + 11 if name != "vib_hi" else base + 5
        src_midi = min(max(midi, base), top)
        d = abs(src_midi - midi)
        if best is None or d < best[0]:
            best = (d, name, src_midi)
    _, name, src_midi = best
    x = sources[name]
    return x, onset(x, find_note(x, src_midi)), src_midi


def make_flute() -> None:
    """나무 피리: 플루트 pp를 조금 어둡게(나무 결), 숨이 비치게. 0.55초, 숲의 짧은 울림."""
    src = {"flute_lo": load("flute_lo"), "flute_hi": load("flute_hi")}
    level = synth_rms(lambda t, r: (np.sin(2 * np.pi * 900 * t) + 0.18 * np.sin(4 * np.pi * 900 * t))
                      * np.minimum(1, t / 0.04) * np.clip((0.45 - t) / 0.18, 0, 1) * 0.45, 0.3)
    out = []
    for midi in NOTES:
        x, at, src_midi = pick_note(src, midi)
        ratio = tuned(x, at, midi, (0.25, 0.75), src_midi)
        seg = x[at:at + int(0.9 * RATE * ratio)]
        y = resample(seg, ratio)[:int(0.55 * RATE)]
        y = shelf(y, 250, 3200, 0.25)
        y = fade(y, 0.012, 0.2)
        out.append((f"sfx_flute_{midi}", room(y, 0.9, 0.22, midi)))
    save_set(out, level)


def make_kite() -> None:
    """연줄: 기타 pp 퉁김을 바람에 살짝 떨게(줄이 바람에 운다). 1초."""
    x = load("guitar")
    level = synth_rms(lambda t, r: (np.sin(2 * np.pi * 900 * t) * np.exp(-t * 3.2)) * 0.36, 0.3)
    out = []
    for midi in NOTES:
        src_midi = min(max(midi, 72), 83)
        at = onset(x, find_note(x, src_midi))
        base = tuned(x, at, midi, (0.08, 0.5), src_midi)
        n = int(1.0 * RATE)
        t = np.arange(n) / RATE
        speed = base * (1 + 0.006 * np.sin(2 * np.pi * 5.8 * t) * np.clip((t - 0.15) / 0.3, 0, 1))
        seg = x[at:at + int(1.3 * RATE * base) + RATE // 10]
        y = warp(seg, speed)
        y = shelf(y, 300, 5000, 0.5)
        y = fade(y, 0.002, 0.25)
        out.append((f"sfx_kite_{midi}", room(y, 1.4, 0.25, midi + 100, 300, 6000)))
    save_set(out, level)


def make_plink() -> None:
    """물수제비 돌이 닿는 자리: 비브라폰 mf 한 음(손으로 멈춘 것 — 앞 음 울림이 안 섞인다) + 맨 앞에 진짜 물방울 소리. 0.8초."""
    src = {"vib_lo": load("vib_lo"), "vib_hi": load("vib_hi")}
    drops = load("water_drops")
    # 짧고 맑은 물방울 몇 개(녹음에서 고른 자리, 초).
    drop_list = []
    for s in [39.63, 41.27, 51.84, 54.23]:
        a = onset(drops, int(s * RATE), 0.05)
        d = shelf(drops[a:a + int(0.14 * RATE)], 700, 0)
        drop_list.append(fade(d, 0.001, 0.06))
    level = synth_rms(lambda t, r: (np.sin(2 * np.pi * 900 * t) * np.minimum(1, t / 0.005) * np.exp(-t * 6)) * 0.45, 0.3)
    out = []
    for midi in NOTES:
        x, at, src_midi = pick_note(src, midi)
        ratio = tuned(x, at, midi, (0.05, 0.4), src_midi)
        y = resample(x[at:at + int(0.9 * RATE * ratio)], ratio)[:int(0.8 * RATE)]
        y = fade(y * np.exp(-np.arange(len(y)) / RATE * 2.5), 0.001, 0.2)
        y /= loudness(y) + 1e-12
        d = drop_list[midi % len(drop_list)]
        d = d / (loudness(d) + 1e-12) * 0.35
        y[:len(d)] += d
        out.append((f"sfx_plink_{midi}", room(y, 0.8, 0.3, midi + 200)))
    save_set(out, level)


def make_toywhistle() -> None:
    """호루라기: 나무 호루라기 녹음(한 음, 약 866Hz)을 음 높이별로. 0.45초."""
    x = load("wood_whistle")
    level = synth_rms(lambda t, r: (np.sin(2 * np.pi * 1000 * t) + 0.18 * (r.random(len(t)) - 0.5))
                      * np.minimum(1, t / 0.015) * np.clip((0.42 - t) / 0.1, 0, 1) * 0.4, 0.3)
    blows = [5.89, 9.36, 12.09, 13.39]  # 고르게 분 짧은 소리들(초)
    out = []
    for k, midi in enumerate(NOTES):
        at = onset(x, int(blows[k % len(blows)] * RATE), 0.1)
        ratio = tuned(x, at, midi, (0.15, 0.5), 81)
        y = resample(x[at:at + int(0.6 * RATE * ratio)], ratio)[:int(0.45 * RATE)]
        y = shelf(y, 400, 0)
        y = fade(y, 0.004, 0.12)
        out.append((f"sfx_toywhistle_{midi}", room(y, 0.8, 0.2, midi + 300)))
    save_set(out, level)


def make_breath() -> None:
    """헛바람: 입으로 부는 숨(음 없이). 0.4초 셋."""
    x = load("blow")
    level = synth_rms(lambda t, r: (r.random(len(t)) * 2 - 1) * 0.25 * np.minimum(1, t / 0.03)
                      * np.clip((0.35 - t) / 0.2, 0, 1), 0.3)
    out = []
    for i, s in enumerate([0.09, 2.06, 19.37], 1):
        at = onset(x, int(s * RATE), 0.1)
        y = shelf(x[at:at + int(0.4 * RATE)], 250, 4000, 0.3)
        out.append((f"sfx_breath_{i:02d}", fade(y, 0.02, 0.2)))
    save_set(out, level * 0.7)


def make_claws() -> None:
    """하늘이 발걸음: 늑대 발걸음 녹음에서 발톱(높은 결)을 살리고 무게를 덜어 작은 개로."""
    out = []
    for i, x in enumerate(load_dog_steps(), 1):
        at = onset(x, int(0.05 * RATE), 0.05)
        y = x[at:at + int(0.22 * RATE)]
        y = resample(y, 2 ** (3 / 12))               # 세 반음 높여 몸집을 줄인다
        y = 0.35 * shelf(y, 300, 0) + shelf(y, 2200, 0)  # 발톱 딸깍임을 앞으로
        out.append((f"sfx_dog_claw_{i:02d}", fade(y, 0.001, 0.05)))
    save_set(out, 10 ** (-28 / 20))  # 하윤 발소리(약 -22dB)보다 작게


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = {"flute": make_flute, "kite": make_kite, "plink": make_plink, "toywhistle": make_toywhistle,
            "breath": make_breath, "claw": make_claws}
    only = sys.argv[1:] or list(jobs)
    for key in only:
        jobs[key]()
        print("만듦", key)
    # 같은 이름의 임시 소리는 지운다(SoundBank가 겹친 이름을 막는다).
    for p in (ROOT / "assets/audio/placeholder").glob("sfx_dog_claw_*"):
        if "claw" in only or not sys.argv[1:]:
            p.unlink()
    return 0


if __name__ == "__main__":
    sys.exit(main())
