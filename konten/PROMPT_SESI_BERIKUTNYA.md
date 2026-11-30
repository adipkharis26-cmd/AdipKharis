# Prompt untuk sesi berikutnya

Salin seluruh blok di bawah ke sesi Claude Code baru, di repo `adipkharis26-cmd/AdipKharis`.

---

```
Kamu melanjutkan produksi seri YouTube Shorts kisah Al-Qur'an berbahasa Indonesia. Semua bahan ada di repo ini, branch `claude/sharp-euler-1q89qr` (checkout branch itu dulu, kerjakan dan push di sana). Balas saya dalam Bahasa Indonesia, singkat, dan jujur: kalau ada yang tidak bisa kamu lakukan atau lihat, katakan di awal, jangan pura-pura.

## Baca dulu (wajib, sebelum mengerjakan apa pun)
1. konten/README.md (peta file)
2. konten/01_riset_video_referensi.md (bedah video referensi)
3. konten/02_panduan_produksi.md (aturan sumber, YouTube, anti view-stuck)
4. konten/04_registri_anti_berulang.md (latar/shot/palet/sound yang SUDAH dipakai)
5. konten/episode_01_pemilik_kebun/naskah_v5.md (naskah final Ep01)
6. konten/animasi/README.md + konten/animasi/scene.html (mesin animasi)
7. Lihat konten/episode_01_pemilik_kebun/preview/set_v3.jpg (standar visual yang sudah disetujui)

## Gaya visual (hasil bedah video referensi, jangan diubah)
- Dunia 3D toon/cel-shaded dengan outline tebal (three.js), kamera bergerak terus di ruang 3D (fly-over, tracking, push-in), potong shot tiap 3–6 detik.
- Tokoh boneka 2D berbentuk kacang di dalam dunia 3D: kepala bulat, janggut di bawah mata, sorban, kaki-tangan garis. Animasi: jalan, kedip, napas, gestur, ekspresi.
- Kartu judul putih di atas (2–4 kata) + subtitle putih tebal outline gelap di bawah.
- TIDAK memakai gambar/video hasil AI generatif. Semua dibangun dengan kode supaya tidak ada AI-slop (jari, teks, wajah rusak).

## Aturan sumber (tidak bisa ditawar)
- Dilarang mengarang ayat atau hadis. Teks Arab dan terjemahan Kemenag hanya diambil lewat `konten/tools/ambil_ayat.py` atau dataset `github.com/rioastamal/quran-json`. Jangan diketik manual. Potongan ayat harus substring persis dari teks Kemenag (cek dengan assert).
- Hadis hanya boleh dipakai kalau teks dan nomornya ditemukan di dataset `github.com/fawazahmed0/hadith-api` (raw.githubusercontent.com), lengkap dengan perawi dan nomor. Kalau tidak ketemu, jangan dipakai.
- Setiap kalimat narasi diberi label: AYAT / TAFSIR (sebut kitabnya) / PENYEDERHANAAN / REFLEKSI. Detail yang tidak ada di ayat masuk "Catatan akurasi" di deskripsi.
- Tidak menampilkan Nabi, malaikat, atau sosok yang mewakili Allah. Azab tidak ditampilkan secara sadis.

## Aturan kartu ayat & kenyamanan menonton
- Maksimal 1–2 kartu ayat per video, hanya ayat yang menjadi inti cerita. Ayat lain cukup diceritakan lewat narasi.
- Narator MEMBACAKAN arti ayat sama persis dengan teks kartu. Kartu memakai highlight karaoke per kata dari timestamp ElevenLabs.
- Kartu ayat dan subtitle TIDAK BOLEH tampil bersamaan. Jalankan cek otomatis per frame (contoh ada di riwayat konten/animasi) dan hasilnya harus 0.
- Kartu tetap tampil sampai selesai dibacakan + jeda baca ±1 detik. Kalau jeda audio kurang, sisipkan hening di VO dan geser timestamp kata.
- Latar diredupkan dan SFX latar dikecilkan saat ayat inti dibacakan, kecuali saat momen reveal visual.
- Hook (3 detik pertama) bersih: tanpa salam, tanpa logo, tanpa kartu ayat yang panjang.

## Naskah: gaya bercerita
- Mengalir seperti orang ngobrol, bahasa Indonesia santai (nggak, udah, gue/kamu), dengan kalimat pendek dan panjang diselang-seling. Hindari pola tulisan mesin: triad paksa, "bukan X tapi Y" berulang, kalimat quotable kosong, em-dash berlebihan.
- Hook menyebut akibat atau ironi di detik pertama. Ada satu "benang merah" (kata/benda) yang ditanam di hook lalu dipanen di penutup.
- Penutup relate dengan kehidupan sekarang di Indonesia (gaji, THR, cicilan, medsos, kerja, keluarga), lalu ditutup dengan pertanyaan "coba jujur…".
- Pola dari referensi yang dipertahankan: salam setelah hook, "Bayangin…" / suara penonton yang membantah, makna ayat dibawa ke zaman sekarang.

## Suara (VO)
- ElevenLabs sudah tersambung lewat proxy (pakai API key dummy, proxy yang mengisi). Voice `z74Ral4W13U7aC4c0rKy` (Hanif – Friendly), model `eleven_v4`, `language_code: "id"`, endpoint `/v1/text-to-speech/{voice}/with-timestamps`.
- Ini kuota berbayar milik saya dan sisanya sedikit. Cek dulu `GET /v1/user/subscription`. Jangan render VO sebelum naskah saya setujui. Render naskah penuh SEKALI saja. Untuk uji, pakai kalimat pendek.

## SFX (wajib, supaya cerita hidup)
- Sintetis lewat `konten/animasi/sfx.py`, dengan waktu dari `timeline.json`, bukan angka tetap. Sesuaikan per adegan: ambience lokasi, langkah, gesekan kain, benda jatuh, whoosh di potongan shot, "pop" kartu judul, chime lembut kartu ayat, dentum di momen kaget.
- Sound signature tiap episode harus beda (lihat registri).

## QA & cari bug (wajib sebelum menunjukkan hasil)
- Cek otomatis: bentrok kartu+subtitle = 0, `blackdetect`/`freezedetect` = 0, loudness -14 LUFS (loudnorm 2 tahap, toleransi ±1).
- Cek visual frame: kontinuitas arah layar (urutan tokoh kiri-kanan konsisten antar shot), kamera tidak menembus tembok atau objek, tokoh tidak terpotong tepi layar, prop terlihat, teks tidak keluar dari kartu, tanda waqaf tidak menabrak label, font mushaf termuat (`document.fonts.check`).
- Untuk benda yang aneh di frame, lacak dengan raycast. Jangan menebak.
- Semua waktu animasi diturunkan dari timestamp kata (`findSeq`), bukan indeks atau angka tetap.

## Aturan preview
- Untuk preview perbaikan, cukup kirim SET GAMBAR (contact sheet 6–8 frame berlabel waktu), bukan video.
- Video penuh hanya dikirim saat episode selesai.

## Tugas
1. EPISODE 01 FULL: render episode penuh dari `naskah_v5.md`.
   - Shot yang sudah ada di scene.html: kebun lebat siang, jalan subuh, tiba di gerbang, reveal kebun hangus.
   - Shot baru yang perlu dibangun (masing-masing beda sudut dan lokasi): ayah membagi panen ke antrean orang miskin; saudara-saudara menghitung di rumah; sumpah malam di bawah lampu minyak; badai/kilat di atas kebun saat malam (petir mengikuti Tafsir Kemenag); saudara bijak bicara; mereka berlutut di abu; adegan zaman sekarang di Indonesia untuk bagian relate (misalnya notifikasi gajian/THR di HP, latar kota/kantor/kos, dengan gaya toon yang sama dan tokoh modern bukan tokoh kisah).
   - Ending loop kembali ke shot pembuka.
   - Kirim set gambar dulu. Setelah saya setujui, render VO penuh, video final, dan paket upload 3 bagian saja: 1 JUDUL, DESKRIPSI (+ sumber + catatan akurasi), dan TAG. Tulis di `UPLOAD_episode_XX.txt` sebelah mp4 dan tampilkan siap salin di balasan, di bawah mp4.
2. EPISODE 02: pilih dari `konten/04_registri_anti_berulang.md` (usulan: Dua pemilik kebun, QS Al-Kahf 32–44).
   - Semua latar, shot pembuka, palet, sound, dan desain tokoh harus BEDA dari Ep01.
   - Tulis naskah dulu, lalu minta persetujuan saya sebelum render VO.
   - Setelah selesai, update registri anti-berulang.
3. Commit dan push setiap tahap ke branch `claude/sharp-euler-1q89qr`. Jangan buat PR kecuali saya minta.
```
