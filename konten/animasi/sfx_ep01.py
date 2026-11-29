# Sound design sintetis Ep01 penuh. Semua waktu dari timeline.json (ditulis ep01_render.js) -> sinkron dengan narasi.
import json, wave
import numpy as np
from scipy.signal import lfilter

TL = json.load(open("timeline.json")); T = TL["T"]
SH = {sid: (a, b) for sid, a, b in T["shots"]}
SR = 44100; DUR = T["end"] + 0.1; N = int(SR * DUR)
rng = np.random.default_rng(3)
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
def fade(x, f=0.25):
    n = min(len(x) // 2, int(f * SR)); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x
def span(ids):
    a = min(SH[i][0] for i in ids); b = max(SH[i][1] for i in ids); return a, b

def wind(ids, g=0.22, a_=0.012):
    a, b = span(ids); add(fade(lp(noise(b - a), a_)) * g, a)
def birds(ids, g=0.1):
    a, b = span(ids)
    for at in np.arange(a + 0.35, b - 0.2, 0.6) + rng.uniform(-0.12, 0.12, len(np.arange(a + 0.35, b - 0.2, 0.6))):
        n = int(0.11 * SR); tt = np.arange(n) / SR; f = 2700 + 1300 * np.sin(tt * rng.uniform(45, 75)) + rng.uniform(-300, 300)
        add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.004, 0.035) * g, at)
def leaves(ids, g=0.035):
    a, b = span(ids); n = int((b - a) * SR)
    add(fade(hp(noise(b - a), 0.3) * (0.5 + 0.5 * np.sin(np.linspace(0, 7, n)))) * g, a)
def crickets(ids, g=0.045):
    a, b = span(ids)
    for k in np.arange(a, b, 0.52):
        for r in range(3):
            n = int(0.018 * SR); tt = np.arange(n) / SR; add(np.sin(2 * np.pi * 4700 * tt) * env(n, 0.002, 0.005) * g, k + r * 0.045)
def steps(ids, rate=np.pi / 4.0, g=0.75):
    a, b = span(ids); s = a + 0.05
    while s < b:
        n = int(0.06 * SR); add(lp(noise(0.06), 0.08) * env(n, 0.002, 0.016) * g, s); s += rate
def crackle(ids, p=0.35, g=0.12):
    a, b = span(ids)
    for k in np.arange(a, b, 0.07):
        if rng.random() < p: n = int(0.012 * SR); add(hp(noise(0.012), 0.5) * env(n, 0.0005, 0.003) * g, k)
def cloth(at, g=0.08):
    n = int(0.35 * SR); add(lp(hp(noise(0.35), 0.15), 0.4) * np.sin(np.linspace(0, np.pi, n)) * g, at)
def whoosh(at, length=0.35, g=0.45):
    n = int(length * SR); x = noise(length); y = lfilter([0.12], [1, -0.88], x)
    add(y * np.sin(np.linspace(0, np.pi, n)) * g, at - length * 0.6)
def boom(at, g=0.9):
    n = int(1.5 * SR); tt = np.arange(n) / SR; add(np.sin(2 * np.pi * (44 + 42 * np.exp(-7 * tt)) * tt) * np.exp(-2.6 * tt) * g, at)
def chime(at, g=0.06):
    n = int(1.6 * SR); tt = np.arange(n) / SR; add((np.sin(2 * np.pi * 784 * tt) + 0.5 * np.sin(2 * np.pi * 1176 * tt)) * env(n, 0.01, 0.5) * g, at)
def plink(at, f=1320, g=0.09):
    n = int(0.5 * SR); tt = np.arange(n) / SR; add((np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2 * tt)) * env(n, 0.003, 0.12) * g, at)

# ---- hook: siang, subuh, tiba, reveal ----
wind(["s1"]); leaves(["s1"]); birds(["s1"])
crickets(["s2"]); steps(["s2"]); crackle(["s2"])
n = int(0.55 * SR); add(hp(noise(0.55), 0.35) * np.sin(np.linspace(0, np.pi, n)) ** 0.7 * 0.16, T["shh"] - 0.05)   # "ssst"
cloth(SH["s2"][0] + 0.2); cloth(T["bisik"])
wind(["s3a", "s3b", "salam"], 0.3, 0.006); crackle(["s3b", "salam"], 0.3, 0.1)
boom(T["shock"])
n = int(0.9 * SR); tt = np.arange(n) / SR
add((np.sin(2 * np.pi * 330 * tt) + 0.6 * np.sin(2 * np.pi * 311 * tt)) * env(n, 0.01, 0.35) * 0.07, T["shock"] + 0.02)
n = int(0.12 * SR); add(lp(noise(0.12), 0.15) * env(n, 0.001, 0.03) * 1.1, T["shock"] + 0.43); add(lp(noise(0.12), 0.15) * env(n, 0.001, 0.02) * 0.45, T["shock"] + 0.57)
# ---- kilas balik (hangat, kicau) ----
wind(["fb1", "fb2", "waris", "panen"], 0.15); birds(["fb1", "fb2", "panen"], 0.08); leaves(["waris", "panen"], 0.04)
steps(["fb1"], 0.45, 0.4)
a, b = SH["fb2"]
for k in range(4): plink(a + (b - a) * (0.1 + k * 0.21 + 0.1), 1046 + k * 131, 0.07)   # keranjang berpindah tangan
# ---- rumah: menghitung, menolak (api lampu, buah) ----
crackle(["hitung", "meja", "tolak"], 0.25, 0.08); crickets(["hitung", "meja", "tolak"], 0.02)
for k in range(5): n = int(0.05 * SR); add(lp(noise(0.05), 0.2) * env(n, 0.001, 0.012) * 0.35, T["split"] + k * 0.16)   # buah digeser
for k in range(8): n = int(0.07 * SR); add(lp(noise(0.07), 0.1) * env(n, 0.001, 0.02) * 0.4, T["masuk"] - 0.4 + k * 0.13)   # masuk karung
for k in range(3): cloth(T["kalah"] - 0.1 + k * 0.05, 0.07)                                                                 # tangan terangkat
# ---- sumpah malam ----
crickets(["sumpah"], 0.05); crackle(["sumpah"], 0.35, 0.1); cloth(T["sumpah"], 0.1)
# ---- tidur, badai, petir ----
crickets(["tidur"], 0.04)
a, b = span(["badai", "tidur2"])
add(fade(hp(noise(b - a), 0.6) * 0.06 + lp(noise(b - a), 0.02) * 0.25), a)                                        # hujan + angin badai
boom(T["bolt"], 1.0)
n = int(0.25 * SR); add(hp(noise(0.25), 0.4) * env(n, 0.001, 0.06) * 0.5, T["bolt"])                               # retakan petir
for k in np.arange(T["bolt"] + 0.2, SH["badai"][1], 0.05):
    if rng.random() < 0.5: n = int(0.02 * SR); add(hp(noise(0.02), 0.45) * env(n, 0.0005, 0.006) * 0.16, k)   # api
add(lp(noise(2.5), 0.008) * env(int(2.5 * SR), 0.2, 1.0) * 0.5, SH["tidur2"][0])                                    # gemuruh jauh
# ---- bangun, jalan subuh, bisikan ----
crickets(["bangun", "jalan2", "bisik"], 0.04); steps(["jalan2"], 0.98, 0.6); crackle(["jalan2", "bisik"], 0.3, 0.1)
cloth(T["bangun"], 0.1)
# ---- tiba lagi, salah jalan, sadar ----
wind(["tiba2", "salah", "crane", "bijak", "sujud"], 0.26, 0.006); crackle(["tiba2", "crane", "bijak"], 0.2, 0.08)
boom(T["bengong"], 0.6)
for k in range(4): cloth(SH["sujud"][0] + 1.0 + k * 0.12, 0.08)
# ---- zaman sekarang: kota, HP, kos, jalan ----
a, b = span(["kota", "jalan3"])
add(fade(lp(noise(b - a), 0.01) * 0.12), a)                                                                         # dengung kota
for at in [T["gajian"], T["thr"], T["bonus"]]: plink(at, 1568, 0.12); plink(at + 0.09, 2093, 0.09)                 # notifikasi
a, b = SH["jalan3"]
for k in range(3):
    at = a + 0.6 + k * 2.1; n = int(1.4 * SR); tt = np.arange(n) / SR
    add(lp(noise(1.4), 0.05) * np.sin(np.pi * tt / 1.4) * 0.18, at)                                                 # motor lewat
steps(["jalan3"], 0.5, 0.35)
n = int(2.0 * SR); tt = np.arange(n) / SR
add(np.sin(2 * np.pi * 220 * tt) * env(n, 0.3, 1.2) * 0.04, SH["tutup"][0])                                        # nada renung
wind(["loop"], 0.2); birds(["loop"], 0.08)

# ---- transisi & kartu ----
for sid, a, b in T["shots"][1:]: whoosh(a, 0.3, 0.35)
for cs in TL["titleCards"]:
    n = int(0.07 * SR); tt = np.arange(n) / SR; add(np.sin(2 * np.pi * (900 - 3000 * tt) * tt) * env(n, 0.002, 0.02) * 0.16, cs)
# SFX latar dikecilkan saat ayat inti (68:24) dibacakan
a0, a1 = T["ay24"]; g = np.ones(N); i0, i1 = int(a0 * SR), min(N, int(a1 * SR)); r = int(0.4 * SR)
g[i0:i1] = 0.35; g[i0:i0 + r] = np.linspace(1, 0.35, r); g[max(i0, i1 - r):i1] = np.linspace(0.35, 1, i1 - max(i0, i1 - r)); out *= g
for at in [T["ay20"][0], T["ay24"][0]]: chime(at)
out = out / max(1e-6, np.abs(out).max()) * 0.9
with wave.open("sfx.wav", "w") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767).astype(np.int16).tobytes())
print("sfx ok", round(DUR, 2), "detik")
