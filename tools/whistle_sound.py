"""할아버지 휘파람(#122): 사람이 분 휘파람 녹음 한 음을 높낮이별로 늘여 선율을 만든다.

원본: tools/sound_src/soft_whistle.ogg — "Soft Whistle", stilgar (pdsounds.org), 공용 도메인
      (https://commons.wikimedia.org/wiki/File:Soft_whistle.ogg). 2.00~2.92초에 고른 음(약 1455Hz)이 있다.
선율은 scripts/game/whistle_tune.gd 한 곳(TUNE BEGIN ~ END, placeholder_sound.py와 같은 방식으로 읽는다).

만드는 것(assets/audio/music/):
  mus_phrase_1~4        기억 장면 한 소절(들판·숲·강가·철교)
  mus_theme_full        배 위 전체 선율(숲+강가+철교, 세 번)
  pos_house_radio       집 라디오(좁은 대역 + 지직거림)
  sfx_whistle_<MIDI>    미니게임 메아리 한 음(PhraseGame.make_whistle이 찾는다)

    python3 tools/whistle_sound.py
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import placeholder_sound as ps  # noqa: E402  선율 읽기·ogg 저장을 같이 쓴다

RATE = 44100
SRC = ROOT / "tools/sound_src/soft_whistle.ogg"
OUT = ROOT / "assets/audio/music"
NOTE_START, NOTE_END = 2.00, 2.92   # 원본에서 고른 음 구간(초)
LOOP_A, LOOP_B = 2.22, 2.84         # 길게 늘일 때 되풀이하는 몸통
SRC_HZ = 1455.0


def load_src() -> np.ndarray:
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "s.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(SRC), "-ac", "1", "-ar", str(RATE), str(p)], check=True)
        with wave.open(str(p)) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768
    return x


def bandpass(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    spec = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / RATE)
    g = np.clip((fr - lo * 0.7) / (lo * 0.3), 0, 1) * np.clip((hi * 1.4 - fr) / (hi * 0.4), 0, 1)
    return np.fft.irfft(spec * g, len(x))


SOURCE = load_src()
# 원본은 조용하고 쉬 소리가 있어 휘파람 대역만 남긴다(숨결이 조금 남게 넓게).
BODY = bandpass(SOURCE[int(NOTE_START * RATE):int(NOTE_END * RATE)], 900, 3400)
BODY /= np.max(np.abs(BODY)) + 1e-9


def _stretch_body(seconds_at_src: float) -> np.ndarray:
    """원본 음을 seconds_at_src 길이로: 앞부분(붙는 소리) + 몸통을 겹쳐 되풀이(60ms 겹침)."""
    a, b = int((LOOP_A - NOTE_START) * RATE), int((LOOP_B - NOTE_START) * RATE)
    n = int(seconds_at_src * RATE)
    if n <= len(BODY):
        return BODY[:n].copy()
    out = BODY[:b].copy()
    seg = BODY[a:b]
    fade = int(0.06 * RATE)
    ramp = np.linspace(0, 1, fade)
    while len(out) < n:
        tail = out[-fade:] * (1 - ramp) + seg[:fade] * ramp
        out = np.concatenate([out[:-fade], tail, seg[fade:]])
    return out[:n]


def note(midi: int, seconds: float, rng: np.random.Generator) -> np.ndarray:
    """한 음: 원본을 그 높이로 늦추거나 당겨 읽는다(휘파람은 거의 순음이라 소리 결이 크게 안 바뀐다).
    시작은 조금 아래에서 미끄러져 오르고, 끝은 부드럽게 사라진다."""
    hz = 440.0 * 2 ** ((midi + 12 - 69) / 12)
    ratio = hz / SRC_HZ
    n_out = int(seconds * RATE)
    t = np.arange(n_out) / RATE
    scoop = 1 - 0.018 * np.exp(-t / 0.05)                    # 시작 미끄러짐(약 30센트)
    drift = 1 + 0.004 * np.sin(2 * np.pi * rng.uniform(0.3, 0.7) * t + rng.uniform(0, 6))
    speed = ratio * scoop * drift
    pos = np.cumsum(speed)
    src = _stretch_body(pos[-1] / RATE + 0.05)
    y = np.interp(pos, np.arange(len(src)), src)
    env = np.clip(t / 0.03, 0, 1) * np.clip((seconds - t) / min(0.22, seconds * 0.4), 0, 1)
    return y * env


def reverb(x: np.ndarray, seconds: float = 1.4, wet: float = 0.22, seed: int = 3) -> np.ndarray:
    """작은 방·저녁 공기 울림: 지수로 사그라드는 잡음 충격 응답을 겹친다."""
    rng = np.random.default_rng(seed)
    n = int(seconds * RATE)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / RATE / (seconds / 6.9))
    ir = bandpass(ir, 300, 5000)
    ir /= np.sqrt(np.sum(ir ** 2))
    m = len(x) + n
    size = 1 << (m - 1).bit_length()
    wetx = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[:len(x)]
    return x + wetx * wet * (np.std(x) / (np.std(wetx) + 1e-9))


def melody(notes, tempo: float, start: float, out: np.ndarray, rng) -> float:
    pos = start
    for midi, beats in notes:
        dur = beats * tempo
        if midi:
            y = note(midi, dur * 0.94, rng)
            i = int(pos * RATE)
            out[i:i + len(y)] += y[:max(0, len(out) - i)]
        pos += dur
    return pos


def save(name: str, x: np.ndarray, db: float) -> None:
    ps.OUT = OUT
    ps.RATE = RATE  # placeholder_sound의 저장은 그 모듈의 RATE로 wav 머리를 쓴다
    ps.save_ogg(name, ps.db_rms(x, db))


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(7)
    tune = ps.TUNE
    for i, key in enumerate(("field", "forest", "riverside", "bridge"), 1):
        seconds = sum(b for _, b in tune[key]) * 1.35 + 2.4
        out = np.zeros(int(seconds * RATE))
        melody(tune[key], 1.35, 0.4, out, rng)
        out = reverb(out)
        t = np.arange(len(out)) / RATE
        save(f"mus_phrase_{i}", out * np.clip((seconds - t) / 1.0, 0, 1), -22)
    # 배 위 전체 선율: 세 번(마지막은 느리게, 끝음을 길게)
    full = ps.THEME_FULL
    seconds = 72.0
    out = np.zeros(int(seconds * RATE))
    pos = melody(full, 1.35, 1.5, out, rng) + 2.0
    pos = melody(full, 1.35, pos, out, rng) + 2.0
    melody(full + [(67, 1.4)], 1.7, pos, out, rng)
    save("mus_theme_full", reverb(out, 2.0, 0.3), -22)
    # 집 라디오: 같은 선율을 낡은 라디오로
    seconds = 16.0
    out = np.zeros(int(seconds * RATE))
    melody(full, 1.0, 0.6, out, rng)
    out = bandpass(reverb(out, 0.8, 0.15), 450, 2600)
    hiss = bandpass(rng.standard_normal(len(out)), 1200, 6000)
    save("pos_house_radio", ps.db_rms(out, -30) + ps.db_rms(hiss, -52), -30)
    # 미니게임 메아리 한 음씩(소절에 나오는 음 + 위아래 한 음)
    used = sorted({m for v in tune.values() for m, _ in v if m})
    for midi in range(min(used) - 2, max(used) + 3):
        y = reverb(np.concatenate([note(midi, 0.55, rng), np.zeros(int(0.35 * RATE))]), 0.8, 0.18)
        save(f"sfx_whistle_{midi}", y, -20)
    return 0


if __name__ == "__main__":
    sys.exit(main())
