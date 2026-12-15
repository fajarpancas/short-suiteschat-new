"""Synthesised, royalty-free UI sounds: a soft tap and phone-keyboard typing bursts (pure python + ffmpeg, no credits)."""
import math, os, random, struct, subprocess, tempfile, wave

SR = 44100


def _write_mp3(samples, path):
    peak = max(1e-9, max(abs(x) for x in samples))
    norm = 0.9 / peak if peak > 0.9 else 1.0
    tmp = tempfile.mktemp(suffix='.wav')
    with wave.open(tmp, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, x * norm)) * 32767)) for x in samples))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-c:a', 'libmp3lame', '-b:a', '160k', path], check=True)
    os.remove(tmp)


def _tap_samples():
    n = int(SR * 0.12)
    out = []
    rnd = random.Random(3)
    for i in range(n):
        t = i / SR
        f = 520 - 260 * min(1, t / 0.05)                       # soft downward "pop"
        s = 0.8 * math.sin(2 * math.pi * f * t) * math.exp(-t / 0.022)
        s += 0.35 * math.sin(2 * math.pi * 1500 * t) * math.exp(-t / 0.006)
        s += 0.25 * (rnd.random() * 2 - 1) * math.exp(-t / 0.002)
        out.append(s)
    return out


def _add_key(buf, at, rnd, gain=1.0):
    """one keyboard tick: two damped sines + a noise transient"""
    f1, f2 = 1900 * rnd.uniform(0.9, 1.12), 950 * rnd.uniform(0.9, 1.1)
    g = gain * rnd.uniform(0.7, 1.0)
    n = int(SR * 0.05)
    prev = 0.0
    for i in range(n):
        t = i / SR
        noise = rnd.random() * 2 - 1
        hp = noise - prev  # crude high-pass
        prev = noise
        s = 0.55 * math.sin(2 * math.pi * f1 * t) * math.exp(-t / 0.005)
        s += 0.45 * math.sin(2 * math.pi * f2 * t) * math.exp(-t / 0.009)
        s += 0.35 * hp * math.exp(-t / 0.0018)
        j = at + i
        if j < len(buf):
            buf[j] += g * s


def make_tap(path):
    _write_mp3(_tap_samples(), path)


def make_typing(path, dur, rate=12.0, seed=1, min_keys=1):
    """typing burst of `dur` seconds, ~rate keys/second with natural jitter and an occasional pause"""
    rnd = random.Random(seed)
    buf = [0.0] * int(SR * (dur + 0.06))
    n = max(min_keys, round(dur * rate))
    t = 0.0 if n > 1 else 0.0
    step = dur / n
    for k in range(n):
        at = k * step + rnd.uniform(-0.3, 0.3) * step
        at = max(0.0, min(dur - 0.01, at))
        if rnd.random() < 0.07:
            at = min(dur - 0.01, at + 0.4 * step)  # hesitation
        _add_key(buf, int(at * SR), rnd)
    _write_mp3(buf, path)
    return n


def make_typing_runs(path, dur, runs, rate=12.0, seed=1):
    """keyboard ticks ONLY inside `runs` (list of (start, end) seconds relative to the file start); silence elsewhere"""
    rnd = random.Random(seed)
    buf = [0.0] * int(SR * (dur + 0.06))
    total = 0
    for a, b in runs:
        a, b = max(0.0, a), min(dur, b)
        span = max(0.0, b - a)
        n = max(1, round(span * rate))
        step = span / n if n else 0
        for k in range(n):
            at = a + k * step + rnd.uniform(-0.25, 0.25) * step
            at = max(0.0, min(dur - 0.01, at))
            _add_key(buf, int(at * SR), rnd)
            total += 1
    _write_mp3(buf, path)
    return total
