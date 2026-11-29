# Mesin animasi (gaya referensi: dunia 3D toon + tokoh boneka 2D)

Semua aset dibuat dengan kode (three.js), tanpa gambar AI, sehingga tidak ada risiko jari rusak, teks rusak, atau wajah berubah.

| File | Fungsi |
|---|---|
| `scene.html` | Scene 3D (desa, kebun, tembok, pohon lebat/hangus, asap) + tokoh boneka 2D (jalan, kedip, ekspresi, gestur) + kartu judul & subtitle. `renderAt(t)` menggambar frame pada detik `t`. |
| `ayat.js` | Kartu ayat (Arab + terjemahan Kemenag) hasil ekstraksi otomatis dari dataset; potongan ayat diverifikasi sebagai substring teks Kemenag. |
| `fonts/AmiriQuran-Regular.ttf` | Font mushaf Amiri Quran (lisensi SIL OFL, lihat `fonts/OFL.txt`). |
| `words.js` | Timestamp kata dari ElevenLabs (`/with-timestamps`), dipakai untuk subtitle & waktu gerakan. |
| `render.js` | Render semua frame (30 fps) lewat Chromium headless → `frames/`. |
| `shot.js` | Render beberapa frame uji: `node shot.js 1.5 5.5 10.6` |
| `sfx.py` | Sound design sintetis yang waktunya diambil dari `timeline.json` (ditulis `render.js`): angin, daun, burung, jangkrik, langkah, api lampu, "sst", kain, bara, whoosh, pop kartu, dentum, nada sumbang, keranjang jatuh. |

Cara pakai (dari folder ini, setelah `npm install three@0.160.0` dan `vo.mp3` tersedia):
```bash
node render.js
python3 sfx.py
ffmpeg -framerate 30 -i frames/f%04d.jpg -i vo.mp3 -i sfx.wav -filter_complex "[1:a]adelay=200|200[vo];[2:a]volume=0.6[fx];[vo][fx]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]" -map 0:v -map "[a]" -c:v libx264 -pix_fmt yuv420p -c:a aac out.mp4
```

## Bug yang sudah diperbaiki (preview v2)
- Waktu shot, kartu, dan SFX dulu berupa angka tetap, jadi tidak sinkron saat suara diganti. Sekarang semuanya dihitung dari timestamp kata.
- Api lampu memakai skala absolut sehingga membesar jadi "tiang" setinggi 2 m. Sekarang dikalikan dari skala dasarnya.
- Kamera shot 2 menembus tembok kebun, karena jalur jalan diperpendek.
- Urutan tokoh terbalik di shot yang kamera-nya menghadap balik (kontinuitas arah layar).
- Lampu minyak berada di luar layar dan dipindah ke depan badan.
- Asap sudah terlihat di shot subuh, padahal tokoh belum tahu kebunnya terbakar.
- Gestur "sst" mengarah ke atas, sekarang ke bibir dengan jari.
- Tokoh terpotong di shot kaget.
- Tanda waqaf menabrak label kartu ayat, dan font mushaf belum dipastikan termuat sebelum render.
- Kenyaringan -16 LUFS, sekarang -14,9 LUFS (loudnorm 2 tahap).

## Preview v3: kenyamanan menonton
- Narator membacakan arti ayat sama persis dengan kartu, dengan highlight karaoke per kata (`ayat.js` + timestamp kata).
- Kartu ayat dan subtitle tidak pernah tampil bersamaan (cek otomatis per frame: 0 bentrok).
- Latar diredupkan dan SFX dikecilkan saat ayat inti dibacakan. Chime lembut saat kartu ayat masuk.
- Jeda baca 0,9 detik disisipkan ke VO setelah ayat 24. Caranya: potong `vo.mp3` di titik akhir kata + 0,22 detik, sisipkan `anullsrc`, lalu geser timestamp kata sesudahnya.
- Semua indeks kata dicari dengan `findSeq(...)` dari teks, bukan angka tetap.
- `vo_preview_v3.mp3` + `words.json` = narasi preview (Hanif, eleven_v4) yang sudah disisipi jeda.
