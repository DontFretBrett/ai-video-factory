"""Original music bed for a motion graphic, generated from an arrangement JSON. Needs numpy.

  python3 score.py arrangement.json out.wav

Arrangement keys (times in seconds; see skills/narration-and-sound/references/audio.md):
  bpm            tempo; a bar is 4 beats. Put scene cuts on beats.
  duration       length of the piece
  prog           one chord name per bar, e.g. ["Am","F","C","G", ...]; names must exist in CHORDS (or add "chords")
  chords         optional {name: [bass_midi, [pad midi notes...]]}
  bass_from      bar start time from which the sub bass plays
  pulse          [start, end] of the half-time kick
  shaker_from    start of the offbeat shaker (within pulse)
  arp            [start, end] of the quarter-note arpeggio; arp_soft_until softens its first part
  sparse         [start, end] where the arp thins to half notes (a pull-back)
  quiet_bass     [start, end] with lower bass
  cuts           times to swell into; impacts: times for a low hit
  bells          [[time, midi, gain], ...]
  accents        [[time, "high"|"mid"], ...]: plucks whose pitch is taken from the chord at that time
The script refuses to write a file if any one-shot note is outside its chord.
"""
import json
import sys
import wave

import numpy as np

SR = 48000
CHORDS = {
    'C': (36, [55, 60, 64, 71, 74]),     # Cmaj9
    'Am': (33, [57, 60, 64, 67, 71]),    # Am9
    'F': (41, [53, 57, 64, 67, 72]),     # Fmaj9
    'G': (43, [55, 59, 62, 64, 69]),     # G6/9
}


def main(arr_path, out_path):
    A = json.load(open(arr_path))
    chords = {**CHORDS, **{k: (v[0], v[1]) for k, v in A.get('chords', {}).items()}}
    beat = 60 / A['bpm']
    bar = beat * 4
    dur = A['duration']
    N = int(SR * dur)
    rng = np.random.default_rng(11)
    L, R, arpL, arpR = (np.zeros(N) for _ in range(4))
    win = lambda key, d=(0, 0): A.get(key, list(d))

    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
    tt = lambda d: np.arange(int(d * SR)) / SR

    def add(buf, start, sig, gain=1.0):
        i = int(start * SR)
        if 0 <= i < N:
            j = min(N, i + len(sig))
            buf[i:j] += sig[: j - i] * gain

    def chord_at(t):
        return A['prog'][min(int(t // bar), len(A['prog']) - 1)]

    def pad_voice(m, d):
        t = tt(d)
        sig = np.zeros_like(t)
        for det in (-0.06, 0.0, 0.07):
            f = hz(m + det)
            for n in range(1, 9):
                if f * n > 9000:
                    break
                sig += np.sin(2 * np.pi * f * n * t + n * det * 10) * (1 / n) * np.exp(-n / 2.6)
        return sig / 3

    def pluck(m, d=1.2, bright=1.0):
        t = tt(d)
        f = hz(m)
        env = np.minimum(1, t / 0.004) * np.exp(-t * 5.5)
        return (np.sin(2 * np.pi * f * t) + 0.35 * bright * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 9)
                + 0.12 * bright * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 14)) * env

    # pad + bass
    for b, name in enumerate(A['prog']):
        start = b * bar
        if start >= dur:
            break
        d = bar + 1.4
        t = tt(d)
        env = np.minimum(1, t / (0.15 if b == 0 else 0.6)) * np.where(t > bar, np.exp(-(t - bar) * 3.0), 1)
        bass, notes = chords[name]
        sig = sum(pad_voice(m, d) for m in notes) * env * (0.85 + 0.15 * np.sin(np.pi * np.minimum(t, bar) / bar))
        add(L, start, sig * (1 + 0.1 * np.sin(t * 0.7)), 0.06)
        add(R, start, sig * (1 + 0.1 * np.cos(t * 0.7)), 0.06)
        if start >= A.get('bass_from', 1e9):
            bt = tt(bar + 0.6)
            bsig = (np.sin(2 * np.pi * hz(bass) * bt) + 0.25 * np.sin(4 * np.pi * hz(bass) * bt)) * np.minimum(1, bt / 0.04) * np.exp(-bt * 1.1)
            q = win('quiet_bass')
            g = 0.045 if q[0] <= start < q[1] else 0.065
            add(L, start, bsig, g)
            add(R, start, bsig, g)

    # arpeggio, quarter notes
    pattern = [0, 2, 1, 3, 2, 4, 3, 1]
    arp, sparse = win('arp'), win('sparse')
    k, s = 0, arp[0]
    while s < max(arp[1], sparse[1]) - 1e-6:
        notes = chords[chord_at(s)][1]
        if not (sparse[0] <= s < sparse[1]) or k % 2 == 0:
            vel = 0.55 + 0.25 * (k % 4 == 0) + 0.08 * rng.standard_normal()
            vel *= 0.6 if s < A.get('arp_soft_until', 0) else 1
            pan = 0.5 + 0.35 * np.sin(k * 0.9)
            sig = pluck(notes[pattern[k % 8]] + 12) * vel
            add(arpL, s, sig * (1 - pan), 0.13)
            add(arpR, s, sig * pan, 0.13)
        k += 1
        s += beat
    dly, fb = int(beat * 0.75 * SR), 0.33
    dl, dr = arpL.copy(), arpR.copy()
    for _ in range(5):
        dl, dr = np.concatenate([np.zeros(dly), dr[:-dly]]) * fb, np.concatenate([np.zeros(dly), dl[:-dly]]) * fb
        arpL += dl
        arpR += dr
    L += arpL
    R += arpR

    # pulse
    def kick():
        t = tt(0.45)
        f = 45 + 75 * np.exp(-t * 28)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * np.minimum(1, t / 0.002)

    def shaker():
        t = tt(0.09)
        return np.diff(rng.standard_normal(len(t)), prepend=0) * np.exp(-t * 55)

    pulse = win('pulse')
    bt = pulse[0]
    while bt < pulse[1] - 1e-6:
        if round((bt % bar) / beat) == 0:
            add(L, bt, kick(), 0.12)
            add(R, bt, kick(), 0.12)
        if bt >= A.get('shaker_from', 1e9):
            add(L, bt + beat / 2, shaker(), 0.03)
            add(R, bt + beat / 2 + 0.004, shaker(), 0.026)
        bt += beat

    # transitions
    def swell(d=0.9):
        t = tt(d)
        n = rng.standard_normal(len(t))
        out, acc = np.zeros_like(n), 0.0
        for i in range(len(n)):
            acc += (0.02 + 0.5 * (i / len(n)) ** 2) * (n[i] - acc)
            out[i] = acc
        return out * (t / d) ** 2.2

    def impact():
        t = tt(1.6)
        f = 38 + 30 * np.exp(-t * 10)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6) * np.minimum(1, t / 0.003)

    def bell(m, d=6):
        t = tt(d)
        sig = sum(a * np.sin(2 * np.pi * hz(m) * r * t) * np.exp(-t * dc)
                  for r, a, dc in ((1, 1, 1.4), (2.0, .45, 2.2), (2.76, .3, 3.0), (5.4, .15, 5.0), (8.93, .06, 7.0)))
        return sig * np.minimum(1, t / 0.002)

    for c in A.get('cuts', []):
        sw = swell()
        add(L, c - len(sw) / SR, sw, 0.08)
        add(R, c - len(sw) / SR, sw, 0.08)
    for c in A.get('impacts', []):
        add(L, c, impact(), 0.14)
        add(R, c, impact(), 0.14)

    played = []
    for t0, m, g in A.get('bells', []):
        add(L, t0, bell(m), g)
        add(R, t0 + 0.02, bell(m), g)
        played.append((t0, m))
    for n, (t0, kind) in enumerate(A.get('accents', [])):
        notes = chords[chord_at(t0)][1]
        m = notes[(n % 3) * 2 % len(notes)] + (24 if kind == 'high' else 12)
        add(L if n % 2 else R, t0, pluck(m, 0.6, 0.5), 0.045)
        played.append((t0, m))

    tones = {k: {n % 12 for n in v[1]} for k, v in chords.items()}
    bad = [(round(t0, 2), m) for t0, m in played if m % 12 not in tones[chord_at(t0)]]
    if bad:
        sys.exit(f'out-of-chord one-shots (time, midi): {bad}')

    def reverb(x, seed, secs=2.2, mix=0.22):
        r = np.random.default_rng(seed)
        t = tt(secs)
        ir = r.standard_normal(len(t)) * np.exp(-t * 3.2)
        ir[: int(0.012 * SR)] = 0
        ir /= np.sqrt(np.sum(ir ** 2))
        size = 1 << int(np.ceil(np.log2(len(x) + len(ir))))
        return x + np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[: len(x)] * mix

    L, R = reverb(L, 1), reverb(R, 2)
    t = np.arange(N) / SR
    fade = np.minimum(1, t / 0.05) * np.clip((dur - t) / 1.2, 0, 1)
    L, R = L * fade, R * fade
    peak = max(np.abs(L).max(), np.abs(R).max())
    L, R = np.tanh(L / peak * 1.1) * 0.89, np.tanh(R / peak * 1.1) * 0.89
    with wave.open(out_path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.stack([L, R], axis=1) * 32767).astype('<i2').tobytes())
    print(f'wrote {out_path}: {dur:.1f}s at {A["bpm"]} BPM, {len(played)} one-shots in key')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
