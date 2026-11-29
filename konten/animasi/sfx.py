# Sound design sintetis, semua waktu diambil dari timeline.json + words.json (sinkron dengan narasi).
import json, wave
import numpy as np

LEAD = 0.2
TL = json.load(open("timeline.json")); T = TL["T"]
W = [(w, s + LEAD, e + LEAD) for w, s, e in json.load(open("words.json"))]
st = lambda i: W[i][1]; en = lambda i: W[i][2]
SR = 44100; DUR = T["end"] + 0.1; N = int(SR * DUR)
rng = np.random.default_rng(3)
out = np.zeros(N)

def add(sig, at, gain=1.0):
    i = int(at * SR)
    if i < 0: sig = sig[-i:]; i = 0
    j = min(N, i + len(sig))
    if i < N: out[i:j] += sig[:j - i] * gain

def lp(x, a):
    y = np.empty_like(x); acc = 0.0
    for k in range(len(x)): acc += a * (x[k] - acc); y[k] = acc
    return y

def hp(x, a): return x - lp(x, a)

def env(n, att, dec):
    e = np.exp(-np.arange(n) / max(1, dec * SR)); a = int(att * SR)
    if a: e[:a] *= np.linspace(0, 1, a)
    return e

def noise(sec): return rng.standard_normal(int(sec * SR))

# ---------- SHOT 1: siang ----------
d = T["s2"]
add(lp(noise(d + 0.3), 0.012) * 0.22 * np.linspace(0.6, 1, int((d + 0.3) * SR)), 0)          # angin
rustle = hp(noise(d), 0.3) * (0.5 + 0.5 * np.sin(np.linspace(0, 7, int(d * SR)))) * 0.035
add(rustle, 0)                                                                                  # daun
for at in np.arange(0.35, d - 0.2, 0.55) + rng.uniform(-0.1, 0.1, len(np.arange(0.35, d - 0.2, 0.55))):
    n = int(0.11 * SR); tt = np.arange(n) / SR
    f = 2700 + 1300 * np.sin(tt * rng.uniform(45, 75)) + rng.uniform(-300, 300)
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.004, 0.035) * 0.10, at)            # kicau

# ---------- SHOT 2: subuh ----------
a, b = T["s2"], T["s3a"]
for k in np.arange(a, b, 0.52):
    for r in range(3):
        n = int(0.018 * SR); tt = np.arange(n) / SR
        add(np.sin(2 * np.pi * 4700 * tt) * env(n, 0.002, 0.005) * 0.045, k + r * 0.045)     # jangkrik
step = np.pi / 4.0
s = a + 0.05
while s < b + 0.6:
    n = int(0.06 * SR); add(lp(noise(0.06), 0.08) * env(n, 0.002, 0.016) * 0.75, s)       # langkah
    s += step
for k in np.arange(a, b, 0.07):
    if rng.random() < 0.35:
        n = int(0.012 * SR); add(hp(noise(0.012), 0.5) * env(n, 0.0005, 0.003) * 0.12, k)   # api lampu berderak
n = int(0.55 * SR)
add(hp(noise(0.55), 0.35) * np.sin(np.linspace(0, np.pi, n)) ** 0.7 * 0.16, T["shh"] - 0.05)    # "ssst"
for k in [a + 0.2, T["bisik"]]:
    n = int(0.35 * SR); add(lp(hp(noise(0.35), 0.15), 0.4) * np.sin(np.linspace(0, np.pi, n)) * 0.08, k)  # gesekan kain

# ---------- SHOT 3: pagi berasap ----------
c = T["s3a"]
add(lp(noise(DUR - c), 0.006) * 0.32, c)                                                       # angin dingin
for k in np.arange(T["s3b"], DUR, 0.09):
    if rng.random() < 0.3:
        n = int(0.02 * SR); add(hp(noise(0.02), 0.45) * env(n, 0.0005, 0.005) * 0.10, k)     # bara
n = int(1.5 * SR); tt = np.arange(n) / SR
add(np.sin(2 * np.pi * (44 + 42 * np.exp(-7 * tt)) * tt) * np.exp(-2.6 * tt) * 0.9, T["shock"])   # dentum kaget
n = int(0.9 * SR); tt = np.arange(n) / SR
add((np.sin(2 * np.pi * 330 * tt) + 0.6 * np.sin(2 * np.pi * 311 * tt)) * env(n, 0.01, 0.35) * 0.07, T["shock"] + 0.02)  # nada sumbang
n = int(0.12 * SR)
add(lp(noise(0.12), 0.15) * env(n, 0.001, 0.03) * 1.1, T["shock"] + 0.43)                     # keranjang jatuh
add(lp(noise(0.12), 0.15) * env(n, 0.001, 0.02) * 0.45, T["shock"] + 0.57)

# ---------- transisi & kartu ----------
def whoosh(at, length=0.35, g=0.5):
    n = int(length * SR); x = noise(length); a_ = np.linspace(0.02, 0.25, n); y = np.zeros(n); acc = 0.0
    for k in range(n): acc += a_[k] * (x[k] - acc); y[k] = acc
    add(y * np.sin(np.linspace(0, np.pi, n)) * g, at - length * 0.6)
whoosh(T["s2"]); whoosh(T["s3a"], 0.25, 0.3); whoosh(T["s3b"], 0.4, 0.6)
for cs in TL["titleCards"]:
    n = int(0.07 * SR); tt = np.arange(n) / SR
    add(np.sin(2 * np.pi * (900 - 3000 * tt) * tt) * env(n, 0.002, 0.02) * 0.18, cs)       # pop kartu

a0, a1 = T["ay24"]
g = np.ones(N); i0, i1 = int(a0 * SR), min(N, int(a1 * SR)); r = int(0.4 * SR)
g[i0:i1] = 0.35; g[i0:i0 + r] = np.linspace(1, 0.35, r); g[max(i0, i1 - r):i1] = np.linspace(0.35, 1, i1 - max(i0, i1 - r))
out *= g
for at in [T["ay24"][0], T["ay20"][0]]:
    n = int(1.6 * SR); tt = np.arange(n) / SR
    add((np.sin(2 * np.pi * 784 * tt) + 0.5 * np.sin(2 * np.pi * 1176 * tt)) * env(n, 0.01, 0.5) * 0.06, at)   # chime kartu ayat
out = np.clip(out, -1, 1)
with wave.open("sfx.wav", "w") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
    f.writeframes((out * 32767 * 0.8).astype(np.int16).tobytes())
print("sfx ok", round(DUR, 2), "detik")
