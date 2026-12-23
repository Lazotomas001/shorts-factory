"""Tiny offline music + sound-effect synthesizer (numpy only, no samples, no licensing)."""
import wave
import numpy as np

SR = 44100
_NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(note: str) -> int:
    """'C#5' -> 73. Middle C = C4 = 60."""
    name, rest = note[0].upper(), note[1:]
    acc = 0
    while rest and rest[0] in "#b":
        acc += 1 if rest[0] == "#" else -1
        rest = rest[1:]
    return 12 * (int(rest) + 1) + _NOTE[name] + acc


def hz(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def _t(dur):
    return np.arange(int(dur * SR)) / SR


def _env(n, attack=0.005, decay=1.0, release=0.05):
    t = np.arange(n) / SR
    e = np.exp(-t / max(decay, 1e-3))
    a = int(attack * SR)
    if a > 0:
        e[:a] *= np.linspace(0, 1, a)
    r = min(int(release * SR), n)
    if r > 0:
        e[-r:] *= np.linspace(1, 0, r)
    return e


# ---------------------------------------------------------------- instruments
def music_box(f, dur):
    t = _t(dur + 0.6)
    s = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 4.0 * t) * np.exp(-t * 6)
         + 0.2 * np.sin(2 * np.pi * f * 2.0 * t))
    return s * _env(len(t), 0.002, 0.55, 0.05)


def celesta(f, dur):
    t = _t(dur + 0.5)
    s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 8) \
        + 0.15 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 4)
    return s * _env(len(t), 0.003, 0.7, 0.08)


def bell(f, dur):
    t = _t(dur + 1.2)
    parts = [(1, 1, 1.2), (2.76, .5, .6), (5.4, .25, .35), (0.5, .3, 1.5), (8.93, .1, .2)]
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d) for r, a, d in parts)
    return s * _env(len(t), 0.001, 99, 0.1)


def piano(f, dur):
    t = _t(dur + 0.4)
    s = sum((0.6 ** k) * np.sin(2 * np.pi * f * (k + 1) * (1 + 0.0004 * k * k) * t)
            * np.exp(-t * (1.5 + k)) for k in range(6))
    return s * _env(len(t), 0.004, 2.0, 0.1) * np.where(t < dur, 1, np.exp(-(t - dur) * 12))


def pluck_bass(f, dur):
    t = _t(dur + 0.2)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 5)
    return s * _env(len(t), 0.01, 0.9, 0.08) * np.where(t < dur, 1, np.exp(-(t - dur) * 20))


def pad(f, dur):
    t = _t(dur + 0.4)
    s = sum(np.sin(2 * np.pi * f * d * t) for d in (0.996, 1.0, 1.004, 2.0 * 1.002)) / 3
    a = np.minimum(1, t / 0.35)
    rel = np.where(t < dur, 1, np.clip(1 - (t - dur) / 0.4, 0, 1))
    return s * a * rel


def strings(f, dur):
    """Soft string-section pad: harmonic stack, gentle vibrato, slow attack/release."""
    t = _t(dur + 0.5)
    vib = 1 + 0.0035 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.6)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    s = sum((1 / k) * np.sin(k * ph + k) for k in range(1, 7)) * 0.5
    s += 0.25 * np.sin(2 * np.pi * f * 1.003 * t)          # slight chorus
    a = np.minimum(1, t / 0.18)
    rel = np.where(t < dur, 1, np.clip(1 - (t - dur) / 0.45, 0, 1))
    return s * a * rel


def harp(f, dur):
    t = _t(max(dur, 0.6) + 1.0)
    s = sum((0.55 ** k) * np.sin(2 * np.pi * f * (k + 1) * t) * np.exp(-t * (1.2 + 1.5 * k)) for k in range(5))
    return s * _env(len(t), 0.002, 99, 0.2)


def cello(f, dur):
    t = _t(dur + 0.3)
    s = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(4 * np.pi * f * t) + 0.2 * np.sin(6 * np.pi * f * t)
    a = np.minimum(1, t / 0.06)
    rel = np.where(t < dur, 1, np.clip(1 - (t - dur) / 0.25, 0, 1))
    return s * a * rel * np.exp(-t * 0.25)


def jazz_piano(f, dur):
    """Warm electric-piano voice for slow Christmas jazz: FM tine (decaying index) + soft bell bark + slow tremolo."""
    t = _t(dur + 0.6)
    idx = 1.6 * np.exp(-t * 3.0) + 0.25                      # brighter attack, mellow sustain
    s = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    s += 0.18 * np.sin(2 * np.pi * f * 7.0 * t) * np.exp(-t * 30)   # tine "bark"
    s += 0.25 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 2.5)
    trem = 1 - 0.12 * (0.5 - 0.5 * np.cos(2 * np.pi * 4.5 * t)) * np.minimum(1, t / 0.4)
    rel = np.where(t < dur, 1, np.exp(-(t - dur) * 9))
    return s * trem * _env(len(t), 0.003, 1.6, 0.1) * rel * 0.8


def brush(rng, dur=0.18):
    """Soft brushed-snare swish (filtered noise with a slow attack)."""
    n = int(dur * SR)
    x = np.diff(rng.standard_normal(n), prepend=0) * 0.5
    x = np.convolve(x, np.ones(3) / 3, mode="same")
    e = np.minimum(1, np.arange(n) / (0.02 * SR)) * np.exp(-np.arange(n) / SR / (dur / 3))
    return x * e


INSTRUMENTS = {"music_box": music_box, "celesta": celesta, "bell": bell, "piano": piano, "harp": harp,
               "jazz_piano": jazz_piano}


# ---------------------------------------------------------------- effects
def sleigh_bells(dur, rng):
    n = int(dur * SR)
    noise = rng.standard_normal(n)
    # crude high-pass: difference filter, then jingle partials
    hp = np.diff(noise, prepend=0) * 0.5
    t = np.arange(n) / SR
    jingle = sum(np.sin(2 * np.pi * fr * t + rng.uniform(0, 6)) for fr in (5200, 6900, 8100, 9600)) * 0.15
    return (hp + jingle) * _env(n, 0.002, 0.07, 0.01)


def pop(rng=None):
    t = _t(0.12)
    f = 300 + 900 * np.exp(-t * 40)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), 0.001, 0.05, 0.01)


def ding(f=1318.5):
    return bell(f, 0.3) * 0.6 + bell(f * 1.5, 0.3) * 0.3


def tick():
    t = _t(0.04)
    return np.sin(2 * np.pi * 2000 * t) * _env(len(t), 0.0005, 0.008, 0.005)


def whoosh(rng, dur=0.35):
    n = int(dur * SR)
    x = rng.standard_normal(n)
    k = 60
    x = np.convolve(x, np.ones(k) / k, mode="same")
    return x * np.sin(np.linspace(0, np.pi, n)) * 3


def fanfare():
    out = np.zeros(int(1.2 * SR))
    for i, m in enumerate([72, 76, 79, 84]):
        s = celesta(hz(m), 0.25 if i < 3 else 0.6)
        st = int(i * 0.12 * SR)
        out[st:st + len(s)] += s[: len(out) - st]
    return out


# ---------------------------------------------------------------- mixing
class Mix:
    def __init__(self, seconds):
        self.buf = np.zeros(int(seconds * SR) + SR)

    def add(self, sig, at, gain=1.0):
        st = int(at * SR)
        if st >= len(self.buf):
            return
        end = min(len(self.buf), st + len(sig))
        self.buf[st:end] += sig[: end - st] * gain

    def note(self, inst, m, at, dur, gain=1.0):
        self.add(inst(hz(m), dur), at, gain)


def reverb(x, seconds=1.8, wet=0.25, seed=1):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * (6.9 / seconds))
    ir /= np.sqrt(np.sum(ir ** 2))
    size = 1 << int(np.ceil(np.log2(len(x) + n)))
    y = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[: len(x)]
    return x * (1 - wet) + y * wet


def duck(music, voice, amount=0.75, smooth=0.15):
    """Lower `music` wherever `voice` is active."""
    env = np.abs(voice)
    k = int(smooth * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    env = np.clip(env / (env.max() + 1e-9) * 6, 0, 1)
    return music * (1 - amount * env)


def normalize(x, peak=0.89):
    m = np.max(np.abs(x)) + 1e-9
    return x / m * peak


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    data = (x * 32767).astype(np.int16)
    stereo = np.repeat(data[:, None], 2, axis=1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(stereo.tobytes())


# ---------------------------------------------------------------- background loop
CHORDS = {"": [0, 4, 7], "m": [0, 3, 7], "7": [0, 4, 7, 10]}
DEGREE = {"I": (0, ""), "ii": (2, "m"), "iii": (4, "m"), "IV": (5, ""), "V": (7, ""), "vi": (9, "m")}


def cheerful_loop(seconds, rng, key=None, bpm=None, inst=None):
    """Original, randomly generated happy backing track (arpeggios + bass)."""
    key = key if key is not None else int(rng.integers(0, 7))
    bpm = bpm or int(rng.integers(104, 128))
    inst = INSTRUMENTS[inst or rng.choice(["music_box", "celesta", "piano"])]
    prog = [["I", "V", "vi", "IV"], ["I", "IV", "V", "I"], ["I", "vi", "IV", "V"], ["vi", "IV", "I", "V"]][
        int(rng.integers(0, 4))]
    pattern = [[0, 1, 2, 1], [0, 2, 1, 2], [0, 1, 2, 3 % 3]][int(rng.integers(0, 3))]
    beat = 60 / bpm
    mix = Mix(seconds)
    t, bar = 0.0, 0
    while t < seconds:
        root, q = DEGREE[prog[bar % 4]]
        tones = [60 + key + root + i for i in CHORDS[q]]
        mix.note(pluck_bass, 36 + key + root, t, beat * 2, 0.5)
        mix.note(pluck_bass, 36 + key + root + 7, t + beat * 2, beat * 2, 0.35)
        for i in range(8):
            m = tones[pattern[i % 4]] + (12 if i >= 4 else 0)
            mix.note(inst, m, t + i * beat / 2, beat / 2, 0.22)
        t += beat * 4
        bar += 1
    out = reverb(mix.buf, 1.2, 0.2)[: int(seconds * SR)]
    fade = int(0.8 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)
    return normalize(out, 0.5)


# ---------------------------------------------------------------- cartoon sound effects
def _sweep(f0, f1, dur, shape="sin"):
    t = _t(dur)
    f = f0 * (f1 / f0) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) if shape == "sin" else np.sign(np.sin(ph)) * 0.4


def boing(rng=None):
    t = _t(0.45)
    f = 180 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4) + 140 * np.exp(-t * 6)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), 0.002, 0.25, 0.05)


def slide_whistle(up=True, dur=0.5):
    f0, f1 = (500, 1600) if up else (1600, 450)
    t = _t(dur)
    vib = 1 + 0.02 * np.sin(2 * np.pi * 6 * t)
    f = f0 * (f1 / f0) ** (t / dur) * vib
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), 0.03, 99, 0.08) * 0.8


def bonk():
    t = _t(0.25)
    s = np.sin(2 * np.pi * np.cumsum(220 * np.exp(-t * 8) + 90) / SR) * np.exp(-t * 18)
    return s + 0.3 * np.random.default_rng(3).standard_normal(len(t)) * np.exp(-t * 60)


def rustle(rng, dur=0.8):
    n = int(dur * SR)
    x = rng.standard_normal(n)
    x = np.diff(x, prepend=0) * 0.5
    env = np.abs(np.sin(np.linspace(0, np.pi * 6, n))) * np.sin(np.linspace(0, np.pi, n))
    return x * env * 0.8


def munch(rng):
    out = np.zeros(int(0.9 * SR))
    for i in range(3):
        n = int(0.12 * SR)
        x = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 35)
        x = np.convolve(x, np.ones(8) / 8, mode="same")
        st = int(i * 0.28 * SR)
        out[st:st + n] += x * 1.5
    return out


def twinkle():
    out = np.zeros(int(0.9 * SR))
    for i, m in enumerate([84, 88, 91, 96, 91]):
        s = celesta(hz(m), 0.12)
        st = int(i * 0.08 * SR)
        out[st:st + len(s)] += s[: len(out) - st] * 0.6
    return out
