# Panduan Produksi: Seri Kisah Al-Qur'an (Shorts)

Panduan ini berlaku untuk **semua episode**. Isinya: aturan sumber, gaya visual realistis anti AI-slop, keamanan kebijakan YouTube, dan strategi supaya views tidak stuck.

---

## A. Aturan Sumber (WAJIB, tanpa pengecualian)

1. **Teks ayat dan terjemahan tidak boleh diketik dari ingatan.** Selalu ambil lewat tool:
   ```bash
   python konten/tools/ambil_ayat.py 68:17-33 --tafsir --out konten/episode_XX/ayat.md
   ```
   Sebelum publish, cocokkan dengan **quran.kemenag.go.id**.
2. Setiap kalimat narasi diberi label di naskah:
   - `[AYAT x]`: isinya tertulis langsung di ayat.
   - `[TAFSIR: nama kitab]`: detail dari tafsir (sebut kitabnya).
   - `[PENYEDERHANAAN]`: narasi yang diringkas atau dibahasakan ulang.
   - `[REFLEKSI]`: pesan atau ajakan dari kreator, bukan klaim isi ayat.
   Kalimat tanpa label tidak boleh masuk naskah.
3. **Tafsir yang dipakai:** Tafsir Kemenag (sudah tersedia lewat tool). Rujukan lain seperti Ibnu Katsir, Al-Muyassar, Al-Baghawi hanya boleh dikutip setelah kamu membaca sendiri teksnya (misalnya di tafsirweb.com atau kitab cetak) dan mencatat halaman/ayatnya. **Jangan pernah menyebut kitab yang belum kamu baca.**
4. **Hadits:** hanya yang derajatnya jelas (Bukhari/Muslim, atau yang disahihkan ulama dan dicek di sumber seperti dorar.net). Sebutkan perawinya. Kalau ragu, jangan dipakai.
5. **Detail yang tidak disebut ayat** (lokasi, zaman, nama tokoh, jenis tanaman, bentuk azab) masuk **"Catatan akurasi"** di deskripsi, dengan keterangan "menurut tafsir X" atau "rekonstruksi visual".
6. **Masalah khilafiyah** (yang diperselisihkan ulama) tidak boleh diklaim satu jawaban.
7. **Etika visual:** tidak menampilkan Nabi/Rasul, malaikat, atau sosok yang mewakili Allah. Azab tidak dijadikan tontonan sadis; cukup tampilkan akibatnya (contoh: kebun hangus), bukan penderitaan manusia secara grafis.

## B. Gaya Visual: Realistis & Anti AI-Slop

**Arah gaya:** *cinematic historical reconstruction*, nuansa film dokumenter sejarah. Bukan kartun flat seperti video referensi.

### Prinsip anti-slop
| Ciri AI-slop (hindari) | Gantinya |
|---|---|
| Wajah close-up hasil AI yang mulus, simetris, "plastik" | **Faceless storytelling**: tangan, kaki, siluet, punggung, bayangan, mata dari samping. Wajah hanya dari jauh atau tertutup kain/cahaya. |
| Tokoh berganti wajah atau pakaian antar shot | **Character sheet** tetap per tokoh: warna kain, aksesori, tongkat/keranjang khas. Kenali tokoh dari properti, bukan wajah. |
| Warna terlalu saturasi, glow, kilau HDR | **Color grade** natural: tanah, debu, cahaya matahari rendah. Satu LUT dipakai di seluruh seri. |
| Kamera "floating" tanpa motivasi | Gerakan kamera bermotivasi: dolly pelan, handheld ringan, rack focus. |
| Gambar terlalu bersih | Tambahkan **film grain halus, debu di udara, lens vignette, motion blur**. |
| Musik stok epik generik | Ambience asli (angin, daun, langkah di tanah, burung subuh) + drone minimal. Tanpa musik di momen kunci. |
| Narasi TTS datar | **Rekam suaramu sendiri** (sinyal keaslian paling kuat). Kalau memakai TTS, pilih suara natural, edit jeda dan tekanan per kalimat, dan jangan pakai satu take mentah. |
| Teks kapital penuh di semua layar | Tipografi konsisten: 1 font serif untuk ayat/judul, 1 sans untuk subtitle. Kutipan ayat dalam kartu khusus. |

### Pipeline produksi realistis
1. **Kunci gaya dulu:** buat 4–6 *style frame* (lanskap, interior, tangan tokoh, malam, subuh). Simpan prompt dan seed-nya.
2. **Gambar diam → animasi:** buat still image dengan prompt gaya (lihat naskah), lalu animasikan dengan image-to-video untuk shot 3–5 detik, **atau** pakai parallax 2.5D (pisahkan foreground/background lalu gerakkan kamera). Parallax lebih aman karena tidak memunculkan wajah yang berubah.
3. **Rekonstruksi berbasis riset:** pakaian, rumah, dan alat pertanian mengacu pada foto museum atau situs arkeologi Timur Tengah pra-modern. Tulis acuannya di catatan akurasi.
4. **Compositing manual:** overlay partikel (debu, asap, abu), grain, dan light leak yang **kamu rakit sendiri** di editor (CapCut/DaVinci/After Effects). Sentuhan manual ini yang membedakanmu dari video template.
5. **Sound design per shot** (foley), baru setelah itu narasi.
6. **Thumbnail/cover:** satu frame terkuat dari video (bukan gambar terpisah), ditambah 2–4 kata.

## C. Aman Kebijakan YouTube (Konten Autentik)

YouTube menolak monetisasi untuk *konten tidak autentik* (produksi massal / template berulang dengan variasi minim) dan *konten pakai ulang* (memakai konten orang lain tanpa nilai tambah). Cek halaman resmi YPP sebelum mendaftar, karena aturannya bisa berubah.

Supaya aman:
- **Semua visual, narasi, dan naskah dibuat sendiri.** Jangan memakai potongan video channel lain, termasuk video referensi.
- **Ada komentar/edukasi orisinal** di setiap video: bagian makna & refleksi adalah nilai tambahnya.
- **Variasi antar episode harus nyata:** kisah berbeda, latar berbeda, struktur hook berbeda (lihat bagian E). Yang sama cukup "rasa seri"-nya saja (warna, font, intro audio 0,5 detik).
- **Label konten sintetis:** kalau visualnya AI realistis yang bisa dikira rekaman asli, centang **"Altered or synthetic content"** di YouTube Studio saat upload. Tambahkan juga di deskripsi: *"Visual adalah rekonstruksi ilustratif, bukan rekaman peristiwa."*
- **Musik berlisensi** (YouTube Audio Library atau buatan sendiri).
- Jangan pernah re-upload, menghapus lalu mengunggah ulang video yang sama, atau mengunggah video yang sama di banyak channel.

> Catatan untuk repo ini: fitur downloader + auto re-upload Shorts orang lain di `downloader.py`/`uploader.py` bertentangan langsung dengan kebijakan konten pakai ulang. Untuk channel Islami ini, pakai uploader hanya untuk video buatan sendiri.

## D. Strategi Anti "View Stuck"

Video Shorts biasanya diuji dulu ke sekelompok kecil penonton. Kalau banyak yang menggeser lewat (swipe away) atau penonton keluar cepat, distribusinya berhenti. Tidak ada cara yang menjamin video naik, tapi yang paling berpengaruh adalah:

1. **Detik 0–1 menentukan.** Langsung masuk ke visual konflik. Tanpa logo, tanpa salam, tanpa "di video kali ini". Salam boleh di detik 4–8 setelah hook, atau di akhir.
2. **Hook visual + audio + teks sekaligus** di frame pertama. Contoh: kebun lebat lalu hard cut ke kebun hitam, disertai teks 3–5 kata.
3. **Durasi 55–75 detik.** Lebih pendek dari referensi (119 detik) supaya persentase tonton lebih tinggi.
4. **Ganti shot tiap 1,5–3 detik**, dengan "re-hook" kecil tiap ±15 detik (pertanyaan, twist, atau kutipan ayat).
5. **Loop ending:** kalimat terakhir menyambung ke kalimat pertama, dan frame terakhir sama dengan frame pertama. Penonton yang menonton ulang menaikkan retensi.
6. **Pertanyaan komentar yang personal** di akhir + **pin komentar** berisi pertanyaan yang sama. Balas 20–30 komentar pertama di jam pertama.
7. **Konsistensi:** jadwal tetap (contoh 1 video/hari di jam yang sama) dan niche yang sama, supaya sistem paham siapa penontonmu.
8. **Evaluasi per video** di YouTube Studio: lihat "Ditonton vs digeser" dan grafik retensi. Kalau penonton banyak keluar di detik tertentu, perbaiki pola itu di episode berikutnya. Jangan menghapus video yang performanya rendah.
9. **Jangan memakai** bot, jasa view, atau grup "sub4sub". Ini merusak sinyal penonton asli dan melanggar kebijakan.

## E. Format Seri (Bisa Diulang tapi Tidak Template)

**Kerangka tetap (65 detik):**
`Hook akibat (0–4s) → Sumber ayat (4–8s) → Latar & tokoh (8–20s) → Ujian/keputusan salah (20–35s) → Akibat + kutipan ayat (35–50s) → Makna/inti (50–58s) → Pertanyaan loop (58–65s)`

**Variasi wajib antar episode** (pilih kombinasi yang berbeda dari 3 episode sebelumnya):
- Jenis hook: *akibat dulu* / *pertanyaan paradoks* / *kutipan ucapan tokoh* / *"bayangin kamu…"* / *angka/fakta dari ayat*.
- Sudut pandang: narator / salah satu tokoh / orang yang menonton dari jauh.
- Palet dan lokasi: kebun, gurun, gua, kota, pesisir.
- Momen "suara penonton" (bantahan) diletakkan di posisi yang berbeda.

## F. Checklist Sebelum Publish

- [ ] Semua ayat diambil lewat `ambil_ayat.py` dan dicek di quran.kemenag.go.id
- [ ] Setiap kalimat narasi berlabel `[AYAT]` / `[TAFSIR]` / `[PENYEDERHANAAN]` / `[REFLEKSI]`
- [ ] Catatan akurasi + daftar sumber sudah ada di deskripsi
- [ ] Tidak menampilkan Nabi, malaikat, atau azab yang sadis
- [ ] Detik pertama sudah berisi konflik (tanpa intro/logo)
- [ ] Ending bisa loop
- [ ] Label "Altered or synthetic content" dicentang bila visualnya realistis
- [ ] Musik/ambience berlisensi
- [ ] Pertanyaan komentar di-pin
