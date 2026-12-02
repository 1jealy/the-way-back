"""발소리·효과음을 무료 음원(CC0)으로 만든다(#122).

원본 묶음은 저장소에 넣지 않는다. WAYBACK_SFX_SRC(기본 ~/.cache/the-way-back/sfx)에 아래 상대 경로로 풀어 둔다:
  kenney_impact-sounds/   Kenney "Impact Sounds" (https://kenney.nl/assets/impact-sounds), CC0
  kenney_rpg-audio/       Kenney "RPG Audio" (https://kenney.nl/assets/rpg-audio), CC0
  x/Fantozzi-footsteps/   Fantozzi "Footsteps (Grass/Sand & Stone)", OpenGameArt, CC0
  x/[kdd]DifferentSteps_0/ TinyWorlds "Different steps on wood, stone, leaves, gravel and mud", OpenGameArt, CC0
  x/footsteps_0/footsteps/gravel/ "Gravel Footsteps" Ali_6868 (congusbongus 묶음), OpenGameArt, CC0
  x/sounds_8/              laleksic "Various Sound Effects", OpenGameArt, CC0
  x/DoorLockSounds/        Cough-E "Door Lock Sounds", OpenGameArt, CC0
  x/qubodup-rustle/        qubodup "20 Rustles of dry leaves", OpenGameArt, CC0
  x/sfx_100_v2/            rubberduck "100 CC0 SFX #2", OpenGameArt, CC0
  x/tinysized/             Vehicle "Fantasy Sound Effects (Tinysized SFX)", OpenGameArt, CC0
  x/ezwa-water_splash/     ezwa "6 Short water splashes", OpenGameArt, CC0
  dl/                      낱개: dog_barking_mono.wav(Brandon Morris, CC0), snd_use_map.wav·snd_close_map.wav
                           (Spring Spring, CC0), short wind sound.wav(remaxim, CC0), Holga_shuttersound.ogg(공용 도메인)
출처 페이지는 CREDITS.md "소리" 표.

하윤은 아홉 살이라 발소리는 어른 신발 녹음을 조금 높이고(+2반음) 낮은 소리를 덜어 가볍게 한다.

    python3 tools/sfx_sound.py
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import placeholder_sound as ps  # noqa: E402

RATE = 44100
SRC = Path(os.environ.get("WAYBACK_SFX_SRC", Path.home() / ".cache/the-way-back/sfx"))
OUT = ROOT / "assets/audio/sfx"
K_IMP = "kenney_impact-sounds/Audio/"
K_RPG = "kenney_rpg-audio/Audio/"
FZ = "x/Fantozzi-footsteps/Fantozzi-footsteps/ogg/Fantozzi-"
TW = "x/[kdd]DifferentSteps_0/"


def load(rel: str) -> np.ndarray:
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "x.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(SRC / rel), "-ac", "1", "-ar", str(RATE),
                        "-sample_fmt", "s16", str(p)], check=True)
        with wave.open(str(p)) as w:
            return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768


def band(x: np.ndarray, lo: float = 0.0, hi: float = 0.0) -> np.ndarray:
    spec = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / RATE)
    g = np.ones_like(fr)
    if lo:
        g *= np.clip((fr - lo * 0.6) / (lo * 0.4), 0, 1)
    if hi:
        g *= np.clip((hi * 1.5 - fr) / (hi * 0.5), 0, 1)
    return np.fft.irfft(spec * g, len(x))


def pitch(x: np.ndarray, semitones: float) -> np.ndarray:
    r = 2 ** (semitones / 12)
    return np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x)


def trim(x: np.ndarray, start: float | None = None, end: float | None = None, floor_db: float = -42,
         max_len: float = 0.0, tail: float = 0.03) -> np.ndarray:
    """앞뒤 조용한 곳을 자르고(또는 start~end초) 끝을 짧게 사라지게."""
    if start is not None or end is not None:
        x = x[int((start or 0) * RATE):int(end * RATE) if end else None]
    else:
        peak = np.max(np.abs(x)) + 1e-9
        loud = np.where(np.abs(x) > peak * 10 ** (floor_db / 20))[0]
        if len(loud):
            x = x[max(0, loud[0] - int(0.004 * RATE)):loud[-1] + int(0.02 * RATE)]
    if max_len:
        x = x[:int(max_len * RATE)]
    n = int(tail * RATE)
    if len(x) > n:
        x = x.copy()
        x[-n:] *= np.linspace(1, 0, n)
        x[:16] *= np.linspace(0, 1, 16)
    return x


def level(x: np.ndarray, db: float) -> np.ndarray:
    """소리가 있는 부분의 RMS를 db에 맞춘다(짧은 소리라 전체 평균 대신)."""
    peak = np.max(np.abs(x)) + 1e-9
    body = x[np.abs(x) > peak * 0.05]
    rms = np.sqrt(np.mean(body ** 2)) if len(body) else peak
    return x * (10 ** (db / 20) / rms)


def reverb(x: np.ndarray, seconds: float = 0.9, wet: float = 0.35) -> np.ndarray:
    rng = np.random.default_rng(5)
    n = int(seconds * RATE)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / RATE / (seconds / 6.9))
    ir /= np.sqrt(np.sum(ir ** 2))
    y = np.convolve(np.concatenate([x, np.zeros(n)]), ir)[:len(x) + n]
    return np.concatenate([x, np.zeros(n)]) * (1 - wet) + y * wet * (np.std(x) / (np.std(y) + 1e-9))


def child_step(rel: str, semis: float = 2.0, lo: float = 140, db: float = -14, max_len: float = 0.35) -> np.ndarray:
    return level(trim(band(pitch(load(rel), semis), lo), max_len=max_len), db)


def slices(rel: str, spans) -> list[np.ndarray]:
    x = load(rel)
    return [trim(x, a, b) for a, b in spans]


def build() -> dict[str, np.ndarray]:
    out: dict[str, np.ndarray] = {}

    def many(name: str, xs):
        for i, x in enumerate(xs, 1):
            out[f"{name}_{i:02d}"] = x

    # ---- 하윤 발소리(바닥 여덟)
    many("step_wood", [child_step(f"{K_IMP}footstep_wood_{i:03d}.ogg") for i in range(5)])
    many("step_dirt", [child_step(f"{FZ}Sand{s}{i}.ogg", 1.5) for s in "LR" for i in (1, 2, 3)])
    many("step_grass", [child_step(f"{K_IMP}footstep_grass_{i:03d}.ogg", 1.5, max_len=0.4) for i in range(5)])
    many("step_concrete", [child_step(f"{FZ}Stone{s}{i}.ogg", 2.0, 180) for s in "LR" for i in (1, 2, 3)])
    many("step_soil", [child_step(f"{TW}leaves0{i}.ogg", 1.5, max_len=0.45) for i in (1, 2)]
         + [child_step(f"{K_RPG}footstep0{i}.ogg", 1.0) for i in (1, 4, 7)])
    many("step_pebble", [child_step(f"x/footsteps_0/footsteps/gravel/{i}.ogg", 1.5, 200, -15) for i in range(6)])
    # 철판: 가벼운 구두 소리 아래에 얇은 쇠판 울림을 깐다
    many("step_metal", [level(_layer(load(f"{FZ}StoneL{(i % 3) + 1}.ogg"), load(f"{K_IMP}impactPlate_light_{i:03d}.ogg")), -14)
                        for i in range(5)])
    # 나무 데크: 속 빈 판자 울림을 짧게 + 나무 발소리
    many("step_deck", [level(_layer(load(f"{K_IMP}footstep_wood_{i:03d}.ogg"),
                                    load(f"{K_IMP}impactPlank_medium_{i:03d}.ogg"), plate_db=-8, plate_len=0.3), -14)
                       for i in range(5)])

    # ---- 하늘이 짖기(가까이 넷, 멀리 둘). 한 녹음의 짖음 네 번을 잘랐다
    barks = slices("dl/dog_barking_mono.wav", [(0.0, 0.26), (0.50, 0.80), (1.10, 1.42), (1.67, 2.04)])
    many("sfx_dog_bark_near", [level(b, -18) for b in barks])
    many("sfx_dog_bark_far", [level(reverb(band(b, 300, 2500)), -26) for b in barks[:2]])

    # ---- 지도·줍기·서랍·나무·사과·바람·셔터·돌
    many("sfx_paper", [level(trim(load(f"dl/{n}.wav")), -20) for n in ("snd_use_map", "snd_close_map")])
    many("sfx_pickup", [level(trim(load(f"{K_RPG}{n}.ogg")), -21) for n in ("handleSmallLeather", "handleSmallLeather2")])
    many("sfx_locked", [level(trim(load("x/sounds_8/cant_open.wav")), -18),
                        level(trim(load("x/DoorLockSounds/DoorLockSounds/LockedDoorHandleJiggle.ogg"), max_len=0.8), -18)])
    many("sfx_tree_shake", [level(trim(band(load(f"x/qubodup-rustle/rustle/rustle0{i}.flac"), 120), max_len=1.6,
                                       tail=0.4), -20) for i in (3, 4, 7)])
    many("sfx_fruit_drop", [level(trim(load(f"{K_IMP}impactSoft_medium_{i:03d}.ogg")), -17) for i in range(3)])
    many("sfx_wind_gust", [level(trim(band(load("x/sfx_100_v2/sfx100v2_air_01.ogg"), 80), tail=0.6), -20),
                           level(trim(band(load("dl/short wind sound.wav"), 80), tail=0.5), -20)])
    out["sfx_shutter_01"] = level(trim(load("dl/Holga_shuttersound.ogg"), 0.29, 0.90), -12)
    many("sfx_stone_skip", [level(trim(load(f"x/tinysized/sfx-cc0/water-drop-0{i}.wav")), -18) for i in (1, 2, 3)])
    out["sfx_stone_sink_01"] = level(trim(load("x/ezwa-water_splash/ezwa-water_splash/water_splash-02.flac"), tail=0.15), -24)
    return out


def _layer(step: np.ndarray, plate: np.ndarray, plate_db: float = -10, plate_len: float = 0.4) -> np.ndarray:
    """가벼운 발소리 위에 판(쇠판·나무판) 울림을 얹는다."""
    a = trim(band(pitch(step, 2.0), 160), max_len=0.3)
    b = trim(band(pitch(plate, 1.0), 250), max_len=plate_len, tail=0.12)
    n = max(len(a), len(b))
    a = np.pad(level(a, -20), (0, n - len(a)))
    b = np.pad(level(b, -20 + plate_db), (0, n - len(b)))
    return a + b


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    ps.OUT = OUT
    ps.RATE = RATE
    for name, x in build().items():
        ps.save_ogg(name, x)
    return 0


if __name__ == "__main__":
    sys.exit(main())
