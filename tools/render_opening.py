"""Render the New Avalon film edit of J. S. Bach, BWV 847, bars 1–4.

Source: Franz Kroll, Bach-Gesellschaft Ausgabe XIV, Leipzig 1866, p. 6.
https://s9.imslp.org/files/imglnks/usimg/5/52/IMSLP02207-BWV0847.pdf
This is a synth adaptation of the prelude, using its repeated two-hand figures
and pedal, octave doubling and a drum-machine orchestration. No samples.
Requires Python 3, NumPy, SciPy and an ffmpeg build with libvorbis.
"""
from pathlib import Path
import subprocess

import numpy as np
from scipy import signal

RATE = 48000
DURATION = 51.9
TAU = np.pi * 2
OUTPUT = Path(__file__).resolve().parents[1] / "data/story/opening/bwv847.ogg"
# Four principal notes per figure in each hand, in MIDI pitch notation.
# a b c b d b c b is played twice per bar, over Bach's C pedal.
FIGURES = [
    ((75, 72, 71, 67), (48, 51, 50, 55)),
    ((80, 74, 72, 77), (48, 56, 55, 53)),
    ((74, 71, 69, 65), (48, 53, 51, 56)),
    ((75, 72, 71, 67), (48, 51, 50, 55)),
]
# Tempo map. The opening lens and apartment cut land on bar lines, the
# film reveal drops the drums, and the title brings back the resolving bar.
CUES = [(0, 0.), (1, 2.4), (8, 17.5), (12, 26.1), (19, 40.8),
        (21, 46.7), (23, 51.9)]
EDIT = [0, 0, 1, 2, 3, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 1, 2, 3, 3]
rng = np.random.default_rng(847)
frames = round(RATE * DURATION)


def seconds(length):
    return np.arange(round(length * RATE)) / RATE


def envelope(t, attack, decay, release):
    return (1 - np.exp(-t / attack)) * np.exp(-t / decay) * np.clip((t[-1] - t) / release, 0, 1)


def filt(x, freq, mode="lowpass", order=2):
    return signal.sosfilt(signal.butter(order, freq, mode, fs=RATE, output="sos"), x, axis=0)


def put(dest, offset, wave, gain, pan=0.):
    i = max(0, round(offset * RATE))
    count = min(len(wave), len(dest) - i)
    if count <= 0:
        return
    spread = np.sqrt([1 - pan, 1 + pan])
    dest[i:i + count] += wave[:count, None] * (spread * gain)


def frequency(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def pluck(note, dark):
    t = seconds(.49)
    phase = TAU * frequency(note) * (t + .00008 * np.sin(TAU * 4.7 * t))
    # FM electric piano attack, detuned ramp and a short low-pass contour.
    body = np.sin(phase + (1.65 if dark else 2.8) * np.exp(-29*t) * np.sin(2*phase))
    body += .35 * np.sin(phase * 1.004) + .36 * np.sin(phase * .996)
    return filt(body * envelope(t, .002, .092 if dark else .135, .07), 1450 if dark else 4800)


def bass(note):
    t = seconds(.31)
    phase = TAU * frequency(note) * (t - .00075 * np.exp(-t*160))
    x = np.sin(phase) + .33 * np.sin(2*phase) + .17 * np.sin(3.006*phase)
    x += .18 * np.sin(4*phase) * np.exp(-t * 18)
    return np.tanh(x * 1.28) * envelope(t, .003, .16, .06)


def string_pad(note, duration, side, dark):
    t = seconds(duration + .42)
    f = frequency(note)
    phase = TAU * f * t + .14 * np.sin(TAU * (.27+side*.05)*t)
    x = np.zeros_like(t)
    for detune in (1.0038, .9967, 1.):
        voice = phase * (detune + side * .0016) + rng.uniform(0, TAU)
        for n in range(1, 11):
            x += np.sin(n*voice) / n
    x = filt(x / 3, 920 if dark else 2400)
    return x * envelope(t, .145, 4., .55)


def kit():
    t = seconds(.55)
    kick = np.sin(TAU * (48*t + 2.05*(1-np.exp(-t*51)))) * envelope(t, .0008, .12, .12)
    kick += .07 * rng.normal(size=len(t)) * np.exp(-t*570)
    snare = .58 * np.sin(TAU*(182*t - .53*np.exp(-t*103))) * np.exp(-t*19)
    noise = filt(rng.normal(size=len(t)), [1050, 9600], "bandpass")
    snare += noise * (.85+sum(.5*np.exp(-((t-d)/.004)**2) for d in [.014,.026,.037]))
    snare *= envelope(t, .001, .115, .06)
    # Gated tail from a short diffusion impulse.
    impulse = rng.normal(size=len(t))*np.exp(-t*3.8)
    tail = signal.fftconvolve(snare, impulse)[:len(t)] / 65
    snare += tail * np.clip((.253-t)*60, 0, 1)
    hats = filt(rng.normal(size=len(t)), 8300, "highpass")
    return kick, snare, hats * envelope(t, .001, .029, .01), hats * envelope(t, .001, .099, .08)


def render():
    pads, pulse, arp, drums = [np.zeros((frames, 2), dtype=np.float32) for _ in range(4)]
    kick, snare, closed, opened = kit()
    lines = np.interp(np.arange(24), *zip(*CUES))
    air = np.ones(frames, dtype=np.float32)
    for bar, figure in enumerate(EDIT):
        start = lines[bar]
        span = lines[bar+1] - start
        step = span/16
        quiet = bar == 0 or 8 <= bar < 12 or 19 <= bar < 21
        high, low = FIGURES[figure]
        for side in [-1, 1]:
            # Hold the structural notes of both hands through their neighbors.
            for note in (low[1], low[3], high[1]-12, high[0]-12):
                put(pads, start, string_pad(note, span, side, quiet), .074, .74*side)
        for n in range(16):
            at = start + step*n
            k = [0,1,2,1,3,1,2,1][n % 8]
            if bar == 22 and n >= 8:
                break
            if not quiet or n % 2 == 0 or bar in [0, 20]:
                put(arp, at, pluck(high[k] - 12, quiet), (.063 if quiet else .084) * (1 if n%4 else 1.32), -.23)
            if not quiet and bar >= 3:
                put(arp, at, pluck(low[k], False), .047, .28)
                if n % 4 == 0:
                    put(arp, at, pluck(high[k], False), .054, .24)
            if n % 2 == 0 and (not quiet or n in (0, 8)):
                put(pulse, at, bass(low[0]-12 if n%8==0 else low[k]-12), .235 if not quiet else .105)
            if quiet:
                continue
            if n % 4 == 0 or (bar in [7, 15] and n == 14):
                put(drums, at, kick, .48)
                t = seconds(.21)
                i = round(at * RATE)
                count = min(len(t), len(air) - i)
                air[i:i+count] = 1 - .67*np.exp(-t[:count]*16)
            if n in [4, 12]:
                put(drums, at+.007, snare, .215)
            if n%2 == 0:
                put(drums, at+.003, opened if n%8==6 else closed, .052 if n%4 else .025, .32)
    for index, delay in enumerate([.205,.409,.614,.818]):
        d = round(delay*RATE)
        pads[d:] += filt(arp[:-d, ::-1], 3300) * (.24 * .53**index)
    ir_time = seconds(1.85)
    for side in [0,1]:
        ir = filt(rng.normal(size=len(ir_time)), [340,5600], "bandpass") * envelope(ir_time,.032,.43,.3)
        pads[:,side] += signal.fftconvolve(arp[:,side]+pads[:,side],ir)[:frames]*.0045
    mix = drums + pulse*air[:,None] + (pads + arp)*(.38+.62*air[:,None])
    mix = np.tanh(filt(mix,29,"highpass")*1.65)
    mix *= np.minimum(np.linspace(0,1600,frames),np.clip(np.linspace(45,0,frames),0,1))[:,None]
    return (.87*mix/np.max(np.abs(mix))).astype("<f4")


if __name__ == "__main__":
    audio = render()
    OUTPUT.parent.mkdir(exist_ok=True, parents=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le",
                    "-ar", str(RATE), "-ac", "2", "-i", "pipe:0", "-c:a", "libvorbis",
                    "-q:a", "6", "-metadata", "artist=Johann Sebastian Bach",
                    "-metadata", "title=Prelude in C minor BWV 847 - New Avalon synth edit",
                    str(OUTPUT)], input=audio.tobytes(), check=True)
    print(OUTPUT, DURATION, "seconds")
