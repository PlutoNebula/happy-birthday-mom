"""Compose and render the original music-box lullaby used on the site.

Run: python tools/generate_music.py
Needs numpy and ffmpeg on PATH. The rendered MP3 is committed.
"""
from __future__ import annotations

import shutil
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "audio" / "birthday-music-box.mp3"
SR = 44100
BPM = 76
BEAT = 60.0 / BPM
BARS = 16

NOTE_OFFSETS = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def midi(name: str) -> int:
    pitch = name[:-1]
    octave = int(name[-1])
    return 12 * (octave + 1) + NOTE_OFFSETS[pitch]


def hz(midi_note: int) -> float:
    return 440.0 * 2 ** ((midi_note - 69) / 12)


# Each chord is (low bass, arpeggio notes for six eighth-note positions, sustained pad notes)
CHORDS = [
    ("C3", ["C4", "G4", "B4", "G4", "E4", "G4"], ["C4", "E4", "G4"]),
    ("A2", ["A3", "E4", "G4", "E4", "C4", "E4"], ["A3", "C4", "E4"]),
    ("F3", ["F3", "C4", "E4", "C4", "A3", "C4"], ["F3", "A3", "C4"]),
    ("G3", ["G3", "D4", "E4", "D4", "B3", "D4"], ["G3", "B3", "D4"]),
    ("E3", ["E3", "B3", "D4", "B3", "G3", "B3"], ["E3", "G3", "B3"]),
    ("A2", ["A3", "E4", "G4", "E4", "C4", "E4"], ["A3", "C4", "E4"]),
    ("D3", ["D3", "A3", "C4", "A3", "F3", "A3"], ["D3", "F3", "A3"]),
    ("G3", ["G3", "D4", "F4", "D4", "B3", "D4"], ["G3", "B3", "D4"]),
    ("C3", ["C4", "G4", "B4", "G4", "E4", "G4"], ["C4", "E4", "G4"]),
    ("A2", ["A3", "E4", "G4", "E4", "C4", "E4"], ["A3", "C4", "E4"]),
    ("F3", ["F3", "C4", "E4", "C4", "A3", "C4"], ["F3", "A3", "C4"]),
    ("G3", ["G3", "D4", "E4", "D4", "B3", "D4"], ["G3", "B3", "D4"]),
    ("F3", ["F3", "C4", "E4", "C4", "A3", "C4"], ["F3", "A3", "C4"]),
    ("E3", ["E3", "B3", "D4", "B3", "G3", "B3"], ["E3", "G3", "B3"]),
    ("D3", ["D3", "A3", "C4", "A3", "F3", "A3"], ["D3", "F3", "A3"]),
    ("C3", ["C4", "G4", "C5", "G4", "E4", "G4"], ["C4", "E4", "G4"]),
]

# (MIDI note, duration in beats) for each of the 16 bars; 3 beats per bar.
MELODY_BARS = [
    [("E5", 1), ("G5", 0.5), ("B5", 0.5), ("G5", 1)],
    [("A5", 1), ("C6", 0.5), ("B5", 0.5), ("G5", 1)],
    [("A5", 1), ("F5", 0.5), ("A5", 0.5), ("C6", 1)],
    [("B5", 1.5), ("A5", 0.5), ("G5", 1)],
    [("G5", 1), ("B5", 0.5), ("D6", 0.5), ("B5", 1)],
    [("C6", 1), ("A5", 0.5), ("G5", 0.5), ("E5", 1)],
    [("F5", 1), ("A5", 0.5), ("C6", 0.5), ("A5", 1)],
    [("G5", 1.5), ("A5", 0.5), ("B5", 0.5), ("D6", 0.5)],
    [("E6", 1), ("C6", 0.5), ("G5", 0.5), ("B5", 0.5), ("C6", 0.5)],
    [("A5", 1), ("E5", 0.5), ("G5", 0.5), ("C6", 1)],
    [("A5", 0.5), ("C6", 0.5), ("E6", 1), ("C6", 0.5), ("A5", 0.5)],
    [("B5", 1), ("D6", 0.5), ("B5", 0.5), ("G5", 1)],
    [("A5", 1), ("C6", 0.5), ("A5", 0.5), ("F5", 1)],
    [("G5", 1), ("B5", 0.5), ("E5", 0.5), ("G5", 1)],
    [("F5", 0.5), ("A5", 0.5), ("D6", 1), ("C6", 0.5), ("A5", 0.5)],
    [("G5", 1), ("E5", 1), ("C5", 1)],
]


def pan_gains(pan: float) -> tuple[float, float]:
    angle = (pan + 1) * np.pi / 4
    return float(np.cos(angle)), float(np.sin(angle))


def add_note(bus: np.ndarray, start: float, freq: float, duration: float, amplitude: float, kind: str, pan: float) -> None:
    length = int((duration + (2.3 if kind == "box" else 1.6)) * SR)
    first = max(0, int(start * SR))
    if first >= len(bus):
        return
    length = min(length, len(bus) - first)
    if length <= 0:
        return

    t = np.arange(length, dtype=np.float64) / SR
    if kind == "box":
        envelope = (1 - np.exp(-t / 0.0025))
        wave_data = (
            0.60 * np.sin(2 * np.pi * freq * t) * np.exp(-t / 1.35)
            + 0.24 * np.sin(2 * np.pi * freq * 2.005 * t + 0.35) * np.exp(-t / 0.64)
            + 0.10 * np.sin(2 * np.pi * freq * 3.01 * t + 0.1) * np.exp(-t / 0.32)
            + 0.055 * np.sin(2 * np.pi * freq * 4.18 * t) * np.exp(-t / 0.19)
            + 0.11 * np.sin(2 * np.pi * freq * 1.0025 * t) * np.exp(-t / 1.8)
        ) * envelope
    elif kind == "glock":
        envelope = (1 - np.exp(-t / 0.002))
        wave_data = (
            0.72 * np.sin(2 * np.pi * freq * t) * np.exp(-t / 1.0)
            + 0.22 * np.sin(2 * np.pi * freq * 2.01 * t) * np.exp(-t / 0.48)
            + 0.07 * np.sin(2 * np.pi * freq * 3.02 * t) * np.exp(-t / 0.22)
        ) * envelope
    else:  # warm accompaniment
        envelope = (1 - np.exp(-t / 0.012)) * np.exp(-t / 1.9)
        wave_data = (
            0.72 * np.sin(2 * np.pi * freq * t)
            + 0.16 * np.sin(2 * np.pi * freq * 2 * t + 0.2) * np.exp(-t / 0.8)
            + 0.06 * np.sin(2 * np.pi * freq * 3 * t) * np.exp(-t / 0.35)
        ) * envelope

    left, right = pan_gains(pan)
    signal = wave_data * amplitude
    bus[first:first + length, 0] += signal * left
    bus[first:first + length, 1] += signal * right


def add_pad(bus: np.ndarray, start: float, duration: float, notes: list[str], amplitude: float) -> None:
    first = int(start * SR)
    release = 0.8
    length = min(int((duration + release) * SR), len(bus) - first)
    if length <= 0:
        return
    t = np.arange(length, dtype=np.float64) / SR
    attack = np.clip(t / 0.55, 0, 1) ** 1.5
    fade_start = duration - 0.15
    release_env = np.clip(1 - (t - fade_start) / release, 0, 1) ** 1.4
    envelope = attack * release_env
    for note_name in notes:
        freq = hz(midi(note_name))
        signal = (
            0.7 * np.sin(2 * np.pi * freq * t)
            + 0.17 * np.sin(2 * np.pi * freq * 2 * t + 0.6) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * t))
            + 0.08 * np.sin(2 * np.pi * freq * 1.003 * t + 1.2)
        ) * envelope * amplitude
        left, right = pan_gains(float(np.random.default_rng(midi(note_name)).uniform(-0.18, 0.18)))
        bus[first:first + length, 0] += signal * left
        bus[first:first + length, 1] += signal * right


def build() -> np.ndarray:
    total_beats = BARS * 3
    total_seconds = total_beats * BEAT + 2.9
    bus = np.zeros((int(total_seconds * SR), 2), dtype=np.float64)
    rng = np.random.default_rng(921)

    for bar in range(BARS):
        bar_start = bar * 3 * BEAT
        bass, arpeggio, pad_notes = CHORDS[bar]

        # low, round bass once per bar
        add_note(bus, bar_start, hz(midi(bass)), 1.2, 0.090, "warm", -0.08)
        # broken chords, six gentle eighth notes
        for step, note_name in enumerate(arpeggio):
            start = bar_start + step * 0.5 * BEAT
            velocity = [0.096, 0.068, 0.074, 0.062, 0.070, 0.055][step]
            add_note(bus, start, hz(midi(note_name)), 0.94, velocity, "warm", -0.28 + step * 0.035)
        add_pad(bus, bar_start, 3 * BEAT, pad_notes, 0.024)

        # melody
        beat_cursor = 0.0
        for note_name, duration in MELODY_BARS[bar]:
            start = bar_start + beat_cursor * BEAT
            # tiny expressive timing, never enough to sound off-beat
            start += rng.uniform(-0.004, 0.006)
            velocity = 0.19 + rng.uniform(-0.012, 0.012)
            add_note(bus, start, hz(midi(note_name)), duration * BEAT, velocity, "box", 0.2)
            # an octave-below shadow under longer melody notes adds body
            if duration >= 1:
                add_note(bus, start + 0.012, hz(midi(note_name) - 12), duration * BEAT, 0.045, "glock", -0.05)
            beat_cursor += duration

    # A few high glass-like sparkles at phrase endings (bars 4, 8, 12, 16).
    for bar, notes in [(3, ["D6", "G6"]), (7, ["D6", "B6"]), (11, ["D6", "G6"]), (15, ["E6", "C6"])]:
        start = bar * 3 * BEAT + 2.5 * BEAT
        for index, note_name in enumerate(notes):
            add_note(bus, start + index * 0.22 * BEAT, hz(midi(note_name) + (0 if bar != 15 else -12)), 0.8, 0.038, "glock", 0.38 - index * 0.22)

    # gentle room reverb through FFT convolution
    tail = int(2.4 * SR)
    nfft = 1 << (len(bus) + tail - 1).bit_length()
    ir_t = np.arange(tail, dtype=np.float64) / SR
    wet = np.zeros_like(bus)
    for channel in range(2):
        ir_rng = np.random.default_rng(380 + channel)
        impulse = ir_rng.standard_normal(tail) * np.exp(-ir_t / 0.52)
        impulse[: int(0.018 * SR)] *= np.linspace(0, 1, int(0.018 * SR))
        impulse /= np.sqrt(np.sum(impulse ** 2))
        spectrum = np.fft.rfft(bus[:, channel], nfft) * np.fft.rfft(impulse, nfft)
        convoluted = np.fft.irfft(spectrum, nfft)[: len(bus)]
        wet[:, channel] = convoluted
    mixed = bus * 0.82 + wet * 0.16

    # Gently blend in the stereo image and tame peaks.
    mixed[:, 0] *= 1.02
    mixed[:, 1] *= 0.98
    peak = np.max(np.abs(mixed))
    mixed = mixed / peak * 0.86
    mixed = np.tanh(mixed * 1.06) / np.tanh(1.06) * 0.88
    peak = np.max(np.abs(mixed))
    mixed = mixed / peak * 0.88

    # short fades so the loop restarts cleanly
    fade_in = int(0.05 * SR)
    fade_out = int(1.05 * SR)
    mixed[:fade_in] *= np.linspace(0, 1, fade_in)[:, None] ** 1.4
    mixed[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None] ** 1.6

    # trim the last silent-ish bit
    stop = int((total_beats * BEAT + 2.0) * SR)
    return mixed[: min(len(mixed), stop)]


def write_wave(path: Path, data: np.ndarray) -> None:
    pcm = np.clip(data, -1, 1)
    pcm = (pcm * 32767).astype("<i2")
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(2)
        handle.setsampwidth(2)
        handle.setframerate(SR)
        handle.writeframes(pcm.tobytes())


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        fallback = Path.home() / "Downloads" / "ffmpeg-8.0-essentials_build" / "ffmpeg-8.0-essentials_build" / "bin" / "ffmpeg.exe"
        ffmpeg = str(fallback) if fallback.exists() else None
    if not ffmpeg:
        raise SystemExit("ffmpeg was not found on PATH.")

    temp_dir = Path(tempfile.mkdtemp(prefix="birthday-music-"))
    wav_path = temp_dir / "music-box.wav"
    data = build()
    write_wave(wav_path, data)
    print(f"Rendered {len(data) / SR:.1f}s of audio, peak {float(np.max(np.abs(data))):.3f}")

    subprocess.run(
        [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(wav_path),
            "-codec:a", "libmp3lame", "-b:a", "128k", "-ar", "44100",
            "-metadata", "title=写给妈妈的音乐盒",
            "-metadata", "artist=Birthday Letter",
            "-metadata", "comment=Original music-box lullaby generated for this birthday site.",
            str(OUT),
        ],
        check=True,
    )
    shutil.rmtree(temp_dir, ignore_errors=True)
    print(f"{OUT.name:<30} {OUT.stat().st_size / 1024:7.1f} KB")


if __name__ == "__main__":
    main()
