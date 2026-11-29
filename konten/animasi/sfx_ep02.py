# Sound design sintetis Ep02. Waktu dari ep02_timeline.json. Signature beda dari Ep01:
# gemericik sungai, angin lembut, daun anggur, kayu retak & anggur jatuh, kalimba pentatonik, (tanpa jangkrik/"sst"/dentum Ep01).
import json, wave
import numpy as np
from scipy.signal import lfilter

TL = json.load(open("ep02_timeline.json")); T = TL["T"]
SH = {sid: (a, b) for sid, a, b in T["shots"]}
SR = 44100; DUR = T["end"] + 0.1; N = int(SR * DUR)
rng = np.random.default_rng(11)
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

def river(ids, g=0.16):
    a, b = span(ids); n = int((b - a) * SR)
    base = lp(hp(noise(b - a), 0.12), 0.35) * (0.7 + 0.3 * np.sin(np.linspace(0, 40, n)))
    add(fade(base) * g, a)
    for at in np.arange(a, b, 0.09):                      # gelembung air
        if rng.random() < 0.45:
            m = int(0.05 * SR); tt = np.arange(m) / SR; f = rng.uniform(600, 1800)
            add(np.sin(2 * np.pi * (f + 3000 * tt) * tt) * env(m, 0.002, 0.012) * 0.05, at)
def wind(ids, g=0.12, a_=0.008):
    a, b = span(ids); add(fade(lp(noise(b - a), a_)) * g, a)
def leaves(ids, g=0.04):
    a, b = span(ids); n = int((b - a) * SR); add(fade(hp(noise(b - a), 0.35) * (0.5 + 0.5 * np.sin(np.linspace(0, 9, n)))) * g, a)
def kalimba(at, f, g=0.1):
    n = int(0.9 * SR); tt = np.arange(n) / SR
    add((np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 4.1 * tt)) * env(n, 0.002, 0.22) * g, at)
PENTA = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5]
def steps(ids, rate, g=0.45):
    a, b = span(ids); s = a + 0.05
    while s < b: n = int(0.05 * SR); add(lp(noise(0.05), 0.07) * env(n, 0.002, 0.014) * g, s); s += rate
def crack(at, g=0.5):
    for k in range(5):
        n = int(0.04 * SR); add(hp(lp(noise(0.04), 0.5), 0.2) * env(n, 0.0005, 0.01) * g * rng.uniform(0.5, 1), at + k * rng.uniform(0.03, 0.1))
def thud(at, g=0.3):
    n = int(0.2 * SR); tt = np.arange(n) / SR; add(np.sin(2 * np.pi * (90 - 40 * tt) * tt) * env(n, 0.001, 0.05) * g, at)
def swish(at, length=0.35, g=0.25):
    n = int(length * SR); y = lfilter([0.07], [1, -0.93], noise(length)); add(y * np.sin(np.linspace(0, np.pi, n)) * g, at - length * 0.6)
def chime(at, g=0.05):
    n = int(1.6 * SR); tt = np.arange(n) / SR; add((np.sin(2 * np.pi * 660 * tt) + 0.5 * np.sin(2 * np.pi * 990 * tt)) * env(n, 0.01, 0.5) * g, at)

# ---- hook: hasil panen, jalan di lorong anggur ----
river(["h1", "h2"], 0.09); wind(["h1", "h2"], 0.1); leaves(["h1", "h2"], 0.05)
steps(["h2"], 0.5, 0.35)
a, b = SH["h1"]
for k, f in enumerate([PENTA[0], PENTA[2], PENTA[4]]): kalimba(a + 1.15 + k * 0.1, f, 0.07)   # anggur dipetik
kalimba(T["masya"] + 0.1, PENTA[5], 0.08)                                                    # "Masya Allah"
# ---- hook: roboh ----
a, b = SH["h3"]
for k in range(5): crack(T["roboh0"] + 0.05 + k * 0.18, 0.5); thud(T["roboh0"] + 0.3 + k * 0.2, 0.25)
wind(["h3"], 0.18, 0.006)
# ---- perkenalan kebun ----
river(["salam", "dua", "kebun", "sungai", "buah"], 0.14); wind(["salam", "kebun"], 0.1); leaves(["salam", "kebun", "buah"], 0.05)
river(["sungai"], 0.12)
a, b = SH["buah"]
for k in range(6): kalimba(a + 0.2 + k * 0.28, PENTA[(k * 2) % 6], 0.05)
# ---- obrolan, bangga, masuk, dinasihati ----
river(["ngobrol", "bangga", "masuk", "kira", "teman", "zikir"], 0.07); leaves(["ngobrol", "bangga", "masuk", "kira", "teman", "zikir"], 0.035); wind(["ngobrol", "teman", "zikir"], 0.07)
steps(["ngobrol"], 0.55, 0.3); steps(["masuk"], 0.5, 0.35)
kalimba(T["zikir"], PENTA[3], 0.07); kalimba(T["zikir"] + 0.4, PENTA[5], 0.06)
# ---- binasa: angin menguat, kayu retak, anggur jatuh ----
a, b = span(["binasa", "tangan", "roboh", "sesal"])
n = int((b - a) * SR); add(fade(lp(noise(b - a), 0.012) * np.linspace(0.3, 1, n)) * 0.3, a)
for at in np.arange(T["binasa"] + 0.3, T["pohon"] - 0.2, 0.7): crack(at, 0.15)
for k in range(10): crack(T["pohon"] - 0.1 + k * 0.28, 0.45); thud(T["pohon"] + 0.2 + k * 0.27, 0.3)
for k in range(14): thud(T["pohon"] + 0.5 + k * 0.17 + rng.uniform(0, 0.08), 0.12)             # buah berjatuhan
river(["binasa", "tangan", "roboh"], 0.05)
for k in range(6): n = int(0.3 * SR); add(lp(hp(noise(0.3), 0.1), 0.3) * np.sin(np.linspace(0, np.pi, n)) * 0.05, T["tangan"] + k * 0.4)   # gesekan tangan
a, b = SH["sesal"]; wind(["sesal"], 0.14, 0.006)
tt = np.arange(int(2.4 * SR)) / SR; add(np.sin(2 * np.pi * 196 * tt) * env(len(tt), 0.3, 1.0) * 0.05, T["ay2"][0] + 0.2)   # nada rendah renung
# ---- zaman sekarang: kafe ----
a, b = span(["kini", "usaha", "cicilan", "hartaku", "tutup"]); n = int((b - a) * SR)
add(fade(lp(noise(b - a), 0.02) * 0.08 + hp(lp(noise(b - a), 0.2), 0.05) * (0.5 + 0.5 * np.sin(np.linspace(0, 60, n))) * 0.05), a)   # dengung kafe
a, b = SH["kini"]; steps(["kini"], 0.42, 0.35)
a, b = SH["usaha"]
for at in np.arange(a + 0.1, b - 0.1, 0.11):
    if rng.random() < 0.6: n = int(0.012 * SR); add(hp(noise(0.012), 0.6) * env(n, 0.0005, 0.003) * 0.14, at)              # ketik
for k in range(7): kalimba(a + 0.3 + k * ((b - a - 0.5) / 7), PENTA[min(5, k)], 0.05)                                  # grafik naik
for at in [T["cicilan"] + 0.1, T["cicilan"] + (T["hartaku"] - T["cicilan"]) * 0.33, T["lunas"] - 0.1]: kalimba(at, PENTA[3], 0.09); kalimba(at + 0.1, PENTA[5], 0.07)   # LUNAS
a, b = span(["hartaku"]); n = int(0.9 * SR)
add(lp(hp(noise(0.9), 0.15), 0.35) * np.sin(np.linspace(0, np.pi, n)) * 0.05, a + 1.0)                                         # seruput kopi
a, b = span(["loop"]); river(["loop"], 0.08); wind(["loop"], 0.08)

# ---- transisi & kartu ----
for sid, a, b in T["shots"][1:]: swish(a, 0.3, 0.22)
for cs in TL["titleCards"]: kalimba(cs, PENTA[1], 0.05)
for lo, hi in [T["ay1"], T["ay2"]]:                          # SFX latar dikecilkan saat ayat inti dibacakan
    g = np.ones(N); i0, i1 = int(lo * SR), min(N, int(hi * SR)); r = int(0.4 * SR)
    g[i0:i1] = 0.35; g[i0:i0 + r] = np.linspace(1, 0.35, r); g[max(i0, i1 - r):i1] = np.linspace(0.35, 1, i1 - max(i0, i1 - r)); out *= g
    chime(lo)
out = out / max(1e-6, np.abs(out).max()) * 0.9
with wave.open("sfx2.wav", "w") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767).astype(np.int16).tobytes())
print("sfx2 ok", round(DUR, 2), "detik")
