# SFX Ep03 (kota dagang Karun). Waktu dari ep03_timeline.json. Signature: gemerincing logam, riuh pasar/sorak,
# gemuruh tanah. Tanpa jangkrik/"sst"/dentum (Ep01) dan tanpa sungai/kalimba (Ep02). Dibuat jarang & lembut (fokus ke narator).
import json, wave
import numpy as np
from scipy.signal import lfilter

TL = json.load(open("ep03_timeline.json")); T = TL["T"]
SH = {sid: (a, b) for sid, a, b in T["shots"]}
SR = 44100; DUR = T["end"] + 0.1; N = int(SR * DUR)
rng = np.random.default_rng(21)
out = np.zeros(N)

def add(sig, at, gain=1.0):
    i = int(at * SR)
    if i < 0: sig = sig[-i:]; i = 0
    j = min(N, i + len(sig))
    if i < N: out[i:j] += sig[:j - i] * gain
def lp(x, a): return lfilter([a], [1, a - 1], x)
def hp(x, a): return x - lp(x, a)
def env(n, att, dec):
    e = np.exp(-np.arange(n) / max(1, dec * SR)); a = int(att * SR)
    if a: e[:a] *= np.linspace(0, 1, a)
    return e
def noise(sec): return rng.standard_normal(max(1, int(sec * SR)))
def fade(x, f=0.3):
    n = min(len(x) // 2, int(f * SR)); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x
def span(ids): return min(SH[i][0] for i in ids), max(SH[i][1] for i in ids)

def jingle(at, g=0.08):                                   # gemerincing koin/logam
    for k in range(rng.integers(3, 6)):
        n = int(0.5 * SR); tt = np.arange(n) / SR; f = rng.uniform(2200, 4200)
        add((np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.7 * tt)) * env(n, 0.001, 0.07) * g * rng.uniform(0.5, 1), at + k * rng.uniform(0.04, 0.11))
def clank(at, g=0.12):                                    # kunci besi berat
    n = int(0.6 * SR); tt = np.arange(n) / SR
    add((np.sin(2 * np.pi * 420 * tt) + 0.5 * np.sin(2 * np.pi * 1130 * tt)) * env(n, 0.001, 0.09) * g, at)
def steps(ids, rate, g=0.3):
    a, b = span(ids); s = a + 0.05
    while s < b: n = int(0.05 * SR); add(lp(noise(0.05), 0.07) * env(n, 0.002, 0.014) * g, s); s += rate
def crowd(ids, g=0.05, cheer=False):
    a, b = span(ids); n = int((b - a) * SR)
    x = lp(hp(noise(b - a), 0.1), 0.25) * (0.6 + 0.4 * np.sin(np.linspace(0, 25, n)))
    add(fade(x) * g * (1.8 if cheer else 1), a)
def wind(ids, g=0.08, a_=0.006):
    a, b = span(ids); add(fade(lp(noise(b - a), a_)) * g, a)
def rumble(at, length, g=0.5):
    n = int(length * SR); tt = np.arange(n) / SR
    x = lp(noise(length), 0.012) * g * (np.sin(np.pi * np.clip(tt / length, 0, 1)) ** 0.6)
    x += np.sin(2 * np.pi * (38 + 6 * np.sin(tt * 9)) * tt) * g * 0.6 * np.sin(np.pi * np.clip(tt / length, 0, 1))
    add(x, at)
def swish(at, length=0.3, g=0.18):
    n = int(length * SR); y = lfilter([0.07], [1, -0.93], noise(length)); add(y * np.sin(np.linspace(0, np.pi, n)) * g, at - length * 0.6)
def chime(at, g=0.05):
    n = int(1.6 * SR); tt = np.arange(n) / SR; add((np.sin(2 * np.pi * 587 * tt) + 0.5 * np.sin(2 * np.pi * 880 * tt)) * env(n, 0.01, 0.5) * g, at)
def pop(at, g=0.1):
    n = int(0.12 * SR); tt = np.arange(n) / SR; add(np.sin(2 * np.pi * (700 - 2500 * tt) * tt) * env(n, 0.002, 0.03) * g, at)

# ---- hook: tanah amblas + kunci raksasa ----
rumble(0.0, 2.6, 0.5); wind(["h0", "h1"], 0.1)
a, b = SH["h1"]; steps(["h1"], 0.5, 0.3)
for k in range(5): clank(a + 0.3 + k * 0.5, 0.08)
rumble(T["dibenam0"] - 0.2, T["bumi0"] - T["dibenam0"] + 1.4, 0.7)
# ---- kota & perbendaharaan ----
crowd(["salam", "harta"], 0.035); wind(["salam"], 0.06)
for k in range(8): jingle(SH["harta"][0] + 0.3 + k * 0.5, 0.05)
steps(["kunci"], 0.46, 0.3); a, b = SH["kunci"]
for k in range(6): clank(a + 0.2 + k * 0.5, 0.09)
# ---- nasihat & jawaban (sunyi, hanya udara) ----
wind(["nasihat1", "nasihat2", "jawab"], 0.05); crowd(["nasihat1", "nasihat2"], 0.015)
# ---- keluar dengan kemegahan: arak-arakan, sorak ----
crowd(["keluar", "ingin"], 0.06, True); steps(["keluar"], 0.42, 0.35)
for k in range(8): jingle(SH["keluar"][0] + 0.2 + k * 0.45, 0.05)
crowd(["berilmu"], 0.02)
# ---- dibenamkan: gemuruh tanah ----
a, b = SH["benam"]
rumble(T["dibenam"] - 0.3, 3.8, 0.9)
for k in range(10):
    n = int(0.15 * SR); add(lp(noise(0.15), 0.1) * env(n, 0.001, 0.04) * 0.5, T["dibenam"] + 0.2 + k * 0.28 + rng.uniform(0, 0.1))   # batu runtuh
add(fade(lp(noise(5.0), 0.012)) * 0.3, SH["tolong"][0] - 0.5)
wind(["tolong", "kemarin", "ucap"], 0.08, 0.005)
# ---- zaman sekarang: kantor ----
a, b = span(["kini", "karier", "bisnis", "ucapan", "tutup"]); n = int((b - a) * SR)
add(fade(lp(noise(b - a), 0.02) * 0.07 + hp(lp(noise(b - a), 0.2), 0.05) * 0.03), a)                                           # dengung AC
steps(["kini"], 0.42, 0.3)
for k in range(5): pop(SH["karier"][0] + 0.3 + k * 0.12, 0.06)                                                                 # tepuk tangan
a, b = SH["bisnis"]
for k in range(8): pop(a + 0.1 + k * ((b - a - 0.2) / 8), 0.05)                                                                 # notifikasi pesanan
a, b = SH["tutup"]
for k in range(3): jingle(a + 0.4 + k * 1.6, 0.05)                                                                              # gantungan kunci
tt = np.arange(int(2.4 * SR)) / SR; add(np.sin(2 * np.pi * 220 * tt) * env(len(tt), 0.3, 1.0) * 0.04, a + 0.2)                    # nada renung
wind(["loop"], 0.06)

# ---- transisi & kartu ----
for sid, a, b in T["shots"][1:]: swish(a, 0.3, 0.16)
for cs in TL["titleCards"]: pop(cs, 0.05)
for lo, hi in [T["ay1"], T["ay2"]]:                          # SFX latar dikecilkan saat ayat inti dibacakan
    g = np.ones(N); i0, i1 = int(lo * SR), min(N, int(hi * SR)); r = int(0.4 * SR)
    g[i0:i1] = 0.35; g[i0:i0 + r] = np.linspace(1, 0.35, r); g[max(i0, i1 - r):i1] = np.linspace(0.35, 1, i1 - max(i0, i1 - r)); out *= g
    chime(lo)
out = out / max(1e-6, np.abs(out).max()) * 0.9
with wave.open("sfx3.wav", "w") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767).astype(np.int16).tobytes())
print("sfx3 ok", round(DUR, 2), "detik")
