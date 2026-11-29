# Contact sheet berlabel waktu: python3 sheet.py out.jpg kolom file...
import sys
from PIL import Image, ImageDraw, ImageFont
out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
w, h = 360, 640
rows = (len(files) + cols - 1) // cols
S = Image.new("RGB", (cols * w + (cols + 1) * 12, rows * (h + 46) + 12), (24, 20, 18))
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 24)
for k, fn in enumerate(files):
    im = Image.open(fn).resize((w, h))
    x, y = 12 + (k % cols) * (w + 12), 12 + (k // cols) * (h + 46)
    S.paste(im, (x, y))
    name = fn.split("/")[-1][:-4]; t, sid = name.split("_", 1)
    m, s = divmod(float(t), 60)
    ImageDraw.Draw(S).text((x + 4, y + h + 8), f"{int(m)}:{s:05.2f}  {sid}", fill=(255, 214, 92), font=f)
S.save(out, quality=88)
