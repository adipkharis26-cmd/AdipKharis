# Mesin animasi (gaya referensi: dunia 3D toon + tokoh boneka 2D)

Semua aset dibuat dengan kode (three.js), tanpa gambar AI, sehingga tidak ada risiko jari rusak, teks rusak, atau wajah berubah.

| File | Fungsi |
|---|---|
| `scene.html` | Scene 3D (desa, kebun, tembok, pohon lebat/hangus, asap) + tokoh boneka 2D (jalan, kedip, ekspresi, gestur) + kartu judul & subtitle. `renderAt(t)` menggambar frame pada detik `t`. |
| `words.js` | Timestamp kata dari ElevenLabs (`/with-timestamps`), dipakai untuk subtitle & waktu gerakan. |
| `render.js` | Render semua frame (30 fps) lewat Chromium headless → `frames/`. |
| `shot.js` | Render beberapa frame uji: `node shot.js 1.5 5.5 10.6` |
| `sfx.py` | Sound design sintetis (angin, burung, jangkrik, langkah, whoosh, dentum, keranjang jatuh). |

Cara pakai (dari folder ini, setelah `npm install three@0.160.0` dan `vo.mp3` tersedia):
```bash
node render.js
python3 sfx.py
ffmpeg -framerate 30 -i frames/f%04d.jpg -i vo.mp3 -i sfx.wav -filter_complex "[1:a]adelay=200|200[vo];[2:a]volume=0.55[fx];[vo][fx]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]" -map 0:v -map "[a]" -c:v libx264 -pix_fmt yuv420p -c:a aac out.mp4
```
