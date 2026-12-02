# VO penuh Ep01 lewat ElevenLabs (SEKALI saja; kuota terbatas). Pakai: python3 vo_ep01.py --render
# Tanpa --render: hanya memproses ulang vo3_raw.mp3 + vo3_align.json yang sudah ada (tanpa memakai kuota).
# Hasil: vo.mp3 (sudah disisipi jeda baca setelah kartu ayat) + ep03_words.json/js (timestamp kata yang sudah digeser).
import base64, json, re, subprocess, sys, urllib.request

VOICE = "z74Ral4W13U7aC4c0rKy"
src = open("../episode_03_qarun/naskah.md").read()
TEXT = re.search(r"## Narasi.*?```\n(.*?)```", src, re.S).group(1).strip()
PAUSE_AFTER = ["padaku.", "kehendaki."]   # kartu ayat: butuh jeda baca >= 1.1 dtk sesudah kata ini
MIN_GAP = 1.15
PAUSE_IDX = None

if "--render" in sys.argv:
    sub = json.load(urllib.request.urlopen(urllib.request.Request("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": "dummy"})))
    left = sub["character_limit"] - sub["character_count"]
    print("sisa kuota", left, "butuh", len(TEXT))
    assert left >= len(TEXT), "kuota tidak cukup"
    body = json.dumps({"text": TEXT, "model_id": "eleven_v4", "language_code": "id"}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128",
                                 data=body, headers={"xi-api-key": "dummy", "Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=300))
    open("vo3_raw.mp3", "wb").write(base64.b64decode(r["audio_base64"]))
    json.dump(r.get("normalized_alignment") or r["alignment"], open("vo3_align.json", "w"))
    json.dump(r["alignment"], open("vo3_align_raw.json", "w"))

al = json.load(open("vo3_align_raw.json"))
ch, s0, e0 = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
words, cur = [], None
for c, a, b in zip(ch, s0, e0):
    if c.isspace():
        if cur: words.append(cur); cur = None
        continue
    if cur is None: cur = [c, a, b]
    else: cur[0] += c; cur[2] = b
if cur: words.append(cur)
toks = TEXT.split()
assert [w[0] for w in words] == toks, "token VO tidak sama dengan naskah"

PAUSE_IDX = {max(i for i,w in enumerate(words) if w[0]==p) for p in PAUSE_AFTER}
# sisipkan hening setelah kata kartu ayat bila jedanya kurang
cuts = []
for k, w in enumerate(words):
    if k in PAUSE_IDX and k + 1 < len(words):
        gap = words[k + 1][1] - w[2]
        if gap < MIN_GAP: cuts.append((w[2] + 0.22, MIN_GAP - gap))
shift_words = [list(w) for w in words]
for at, d in cuts:
    for w in shift_words:
        if w[1] >= at: w[1] += d; w[2] += d
# rakit audio
parts, prev, inputs = [], 0.0, []
filt = []
for n, (at, d) in enumerate(cuts):
    filt.append(f"[0:a]atrim={prev}:{at},asetpts=PTS-STARTPTS[p{n}];anullsrc=r=44100:cl=mono,atrim=0:{d:.3f}[z{n}]")
    parts += [f"[p{n}]", f"[z{n}]"]; prev = at
filt.append(f"[0:a]atrim=start={prev},asetpts=PTS-STARTPTS[pl]"); parts.append("[pl]")
fc = ";".join(filt) + ";" + "".join(parts) + f"concat=n={len(parts)}:v=0:a=1[o]"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "vo3_raw.mp3", "-filter_complex", fc, "-map", "[o]", "-ac", "1", "-b:a", "192k", "vo3.mp3"], check=True)
out = [[w[0], round(w[1], 3), round(w[2], 3)] for w in shift_words]
json.dump(out, open("ep03_words.json", "w"))
open("ep03_words.js", "w").write("const WORDS=" + json.dumps(out) + ";")
print("kata", len(out), "durasi", out[-1][2], "jeda disisipkan", [(round(a, 2), round(d, 2)) for a, d in cuts])
