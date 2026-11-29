# Sound design sintetis (tanpa aset pihak ketiga): ambience, langkah kaki, whoosh, dentum, keranjang jatuh.
import numpy as np, wave
SR = 44100; DUR = 12.0; N = int(SR * DUR)
rng = np.random.default_rng(3)
out = np.zeros(N)
t_all = np.arange(N) / SR

def add(sig, at, gain=1.0):
    i = int(at * SR); j = min(N, i + len(sig))
    if i < N: out[i:j] += sig[:j - i] * gain

def lowpass(x, a):  # one-pole
    y = np.zeros_like(x); acc = 0.0
    for k in range(len(x)): acc += a * (x[k] - acc); y[k] = acc
    return y

def env(n, att, dec):
    e = np.ones(n); a = int(att * SR); e[:a] = np.linspace(0, 1, a) if a else 1
    e *= np.exp(-np.arange(n) / (dec * SR)); return e

# S1 siang (0–3.25): angin lembut + kicau burung
wind = lowpass(rng.standard_normal(int(3.3 * SR)), 0.01) * 0.25
add(wind * np.linspace(1, 0.7, len(wind)), 0, 1)
for at in [0.4, 0.9, 1.7, 2.3, 2.8]:
    n = int(0.12 * SR); tt = np.arange(n) / SR
    f = 2600 + 1400 * np.sin(tt * 60) + rng.uniform(-200, 200)
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.005, 0.04) * 0.12, at)

# S2 subuh (3.25–8.45): jangkrik + langkah kaki
for k in range(int(3.25 * SR), int(8.45 * SR), int(0.5 * SR)):
    for r in range(3):
        n = int(0.02 * SR); tt = np.arange(n) / SR
        add(np.sin(2 * np.pi * 4700 * tt) * env(n, 0.002, 0.006) * 0.05, k / SR + r * 0.045)
step = np.pi / 7.5  # sesuai siklus jalan di animasi
s = 3.3
while s < 8.4:
    n = int(0.06 * SR)
    th = lowpass(rng.standard_normal(n), 0.08) * env(n, 0.002, 0.018)
    add(th * 0.9, s); s += step

# whoosh di tiap potongan shot
def whoosh(at, length=0.35, g=0.5):
    n = int(length * SR); x = rng.standard_normal(n)
    a = np.linspace(0.02, 0.25, n); y = np.zeros(n); acc = 0
    for k in range(n): acc += a[k] * (x[k] - acc); y[k] = acc
    add(y * np.sin(np.linspace(0, np.pi, n)) * g, at - length * 0.6)
whoosh(3.25); whoosh(8.45, 0.25, 0.3); whoosh(9.42, 0.4, 0.6)

# S3 pagi berasap: angin dingin rendah
w2 = lowpass(rng.standard_normal(int(3.6 * SR)), 0.006) * 0.35
add(w2, 8.45)

# kaget: dentum rendah + keranjang jatuh
n = int(1.4 * SR); tt = np.arange(n) / SR
add(np.sin(2 * np.pi * (46 + 40 * np.exp(-7 * tt)) * tt) * np.exp(-2.8 * tt) * 0.9, 10.15)
n = int(0.12 * SR)
add(lowpass(rng.standard_normal(n), 0.15) * env(n, 0.001, 0.03) * 1.2, 10.58)
add(lowpass(rng.standard_normal(n), 0.15) * env(n, 0.001, 0.02) * 0.5, 10.72)

out = np.clip(out, -1, 1)
with wave.open("sfx.wav", "w") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
    f.writeframes((out * 32767 * 0.8).astype(np.int16).tobytes())
print("sfx ok")
