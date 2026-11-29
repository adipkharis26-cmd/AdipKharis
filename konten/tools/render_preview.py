# Render preview Shorts dari frame diam: gerak kamera, kartu judul, subtitle per frasa, VO.
# Butuh words.json (timestamp kata dari ElevenLabs /with-timestamps) dan vo.mp3 di direktori kerja.
# Pakai: python render_preview.py <folder_frame> <output.mp4>
import json, math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = sys.argv[1]  # preview folder with A0x images
OUT = sys.argv[2]
W, H, FPS = 1080, 1920, 30
LEAD = 0.25            # audio delay
TOTAL = 10.0
words = json.load(open("words.json"))
words = [(w, s + LEAD, e + LEAD) for w, s, e in words]
t_of = lambda i: words[i][1]

# shots: (image, start, end, zoom_from, zoom_to, focus_x, focus_y)  focus = point to zoom toward (0..1)
cut1 = t_of(5) - 0.05   # "hangus"
cut2 = t_of(9)          # "Padahal"
cut3 = t_of(15)         # "Kedengerannya"
cut4 = t_of(18)         # "ujungnya"
shots = [
    ("A01_kebun_lebat.jpg", 0, cut1, 1.00, 1.12, 0.35, 0.70),
    ("A02_kebun_hangus.jpg", cut1, cut2, 1.18, 1.05, 0.50, 0.40),
    ("A03_sumpah_bisik.jpg", cut2, cut3, 1.02, 1.16, 0.50, 0.62),
    ("A02_kebun_hangus.jpg", cut3, cut4, 1.05, 1.15, 0.45, 0.80),
    ("A02_kebun_hangus.jpg", cut4, TOTAL, 1.30, 1.55, 0.40, 0.88),  # punch-in ke keranjang jatuh
]
imgs = {}
def load(n):
    if n not in imgs:
        imgs[n] = Image.open(os.path.join(D, n)).convert("RGB").resize((W, H), Image.LANCZOS)
    return imgs[n]

ease = lambda x: 0.5 - 0.5 * math.cos(math.pi * min(max(x, 0), 1))

def camera(img, z, fx, fy, shake=0.0, t=0):
    cw, chh = W / z, H / z
    cx = fx * W; cy = fy * H
    x0 = min(max(cx - cw / 2, 0), W - cw) + shake * math.sin(t * 47)
    y0 = min(max(cy - chh / 2, 0), H - chh) + shake * math.cos(t * 53)
    return img.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + chh), Image.BICUBIC)

# --- subtitle chunks (frasa pendek, gaya Shorts) ---
chunks_idx = [(0, 2), (3, 4), (5, 8), (9, 11), (12, 14), (15, 16), (17, 21)]
chunks = [(" ".join(w[0] for w in words[a:b + 1]), words[a][1], words[b][2] + 0.12) for a, b in chunks_idx]
HL = {"hangus", "malam.", "bisik-bisik", "habis."}

FB = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FR = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
if not os.path.exists(FR): FR = FB
f_title = ImageFont.truetype(FB, 62); f_sub = ImageFont.truetype(FR, 34); f_cap = ImageFont.truetype(FB, 64)

def card(base, t):
    # kartu judul putih (gaya referensi), masuk dengan slide+fade 0.25s
    p = ease(t / 0.35)
    d = ImageDraw.Draw(base, "RGBA")
    tw = d.textlength("HANGUS DALAM SEMALAM", font=f_title)
    Wc, Hc = int(tw + 110), 190
    x0 = (W - Wc) // 2; y0 = int(140 - 40 * (1 - p))
    a = int(240 * p)
    d.rounded_rectangle([x0 + 6, y0 + 8, x0 + Wc + 6, y0 + Hc + 8], 30, fill=(0, 0, 0, int(70 * p)))
    d.rounded_rectangle([x0, y0, x0 + Wc, y0 + Hc], 30, fill=(255, 252, 244, a), outline=(58, 38, 20, a), width=5)
    d.text((W // 2, y0 + 40), "HANGUS DALAM SEMALAM", font=f_title, fill=(45, 30, 18, a), anchor="ma")
    d.text((W // 2, y0 + 124), "QS Al-Qalam : 17–33", font=f_sub, fill=(160, 98, 38, a), anchor="ma")

def caption(base, t):
    for text, s, e in chunks:
        if s <= t < e:
            pop = 1 + 0.12 * (1 - ease((t - s) / 0.12))
            f = ImageFont.truetype(FB, int(64 * pop))
            d = ImageDraw.Draw(base)
            ws = text.split()
            space = d.textlength(" ", font=f)
            total = sum(d.textlength(w, font=f) for w in ws) + space * (len(ws) - 1)
            if total > 900:
                f = ImageFont.truetype(FB, int(64 * pop * 900 / total))
                space = d.textlength(" ", font=f)
                total = sum(d.textlength(w, font=f) for w in ws) + space * (len(ws) - 1)
            x = W / 2 - total / 2; y = 1450
            for w in ws:
                col = (255, 214, 92) if w in HL else (255, 255, 255)
                d.text((x, y), w, font=f, fill=col, stroke_width=7, stroke_fill=(18, 12, 6))
                x += d.textlength(w, font=f) + space

grain = [Image.effect_noise((W // 2, H // 2), 22).resize((W, H)).convert("L") for _ in range(4)]

os.makedirs("frames", exist_ok=True)
n = int(TOTAL * FPS)
for i in range(n):
    t = i / FPS
    for name, s, e, z0, z1, fx, fy in shots:
        if s <= t < e:
            p = ease((t - s) / (e - s))
            z = z0 + (z1 - z0) * p
            shake = 6 * max(0, 1 - (t - s) / 0.25) if name.startswith("A02") and s == cut1 else 0
            fr = camera(load(name), z, fx, fy, shake, t)
            # flash putih singkat di cut "hangus"
            if s == cut1 and t - s < 0.08:
                fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 255, 255)), 0.55)
            break
    # vignette + grain halus (anti tampilan plastik)
    g = grain[i % 4]
    fr = Image.blend(fr, Image.merge("RGB", (g, g, g)), 0.035)
    card(fr, t)
    caption(fr, t)
    # fade out 0.3s terakhir
    if t > TOTAL - 0.3:
        fr = Image.blend(fr, Image.new("RGB", (W, H)), (t - (TOTAL - 0.3)) / 0.3)
    fr.save(f"frames/f{i:04d}.jpg", quality=90)

# audio: VO (delay) + dentum rendah di cut "hangus" + dengung angin tipis
boom = f"aevalsrc='0.55*sin(2*PI*(48+30*exp(-6*t))*t)*exp(-3.2*t)':s=44100:d=1.6"
cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", "frames/f%04d.jpg",
       "-i", "vo.mp3",
       "-f", "lavfi", "-i", boom,
       "-f", "lavfi", "-i", f"anoisesrc=color=brown:amplitude=0.02:d={TOTAL}",
       "-filter_complex",
       f"[1:a]adelay={int(LEAD*1000)}|{int(LEAD*1000)},volume=1.0[vo];"
       f"[2:a]adelay={int(cut1*1000)}|{int(cut1*1000)},volume=0.9[bm];"
       f"[3:a]lowpass=f=500,volume=0.8[amb];"
       f"[vo][bm][amb]amix=inputs=3:normalize=0:duration=longest,atrim=0:{TOTAL},afade=t=out:st={TOTAL-0.3}:d=0.3,loudnorm=I=-14:TP=-1.5:LRA=7[a]",
       "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium",
       "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT]
subprocess.run(cmd, check=True)
print("ok", OUT)
