# Rencana Revisi Web Catatan Tani

Tujuan: web mudah dipakai Bapak (orang awam) tanpa diajari lama.

Dasar rencana:

- Panduan desain aplikasi untuk petani dari GSMA (*AgriTech UX Design Guidebook*, 2025), terutama hlm. 24–36.
- Aplikasi pembanding: Kisan Hisab (catatan tani per tanaman dan per musim), AgroBEET (satu catatan untuk tiap tanaman), dan BukuWarung (contoh aplikasi yang jadi ramai karena terlalu banyak fitur).

---

## 1. Masalah yang ditemukan di web sekarang

| No | Bagian | Masalahnya | Aturan GSMA yang dilanggar |
|---|---|---|---|
| 1 | Beranda | Ada 5 blok sekaligus (Mulai dari sini, hasil musim lalu, tombol Catat, musim berjalan, harga). Hanya satu musim yang tampil, jadi pisang dan tanaman lain tidak terlihat. | Kurangi isi layar, tindakan utama harus jelas (hlm. 26, 33) |
| 2 | Menu Catat | Ada 4 pilihan. "Hasil panen" dan "Hasil dijual" terpisah sehingga membingungkan: kapan pakai yang mana? | Batasi pilihan (hlm. 26) |
| 3 | Urutan langkah | Uang keluar: jenis → jumlah → tanaman. Jual: tanaman → kg → harga. Urutannya tidak sama di tiap catatan. | Ikuti urutan kerja di lahan (hlm. 24, 30) |
| 4 | Pertanyaan "Dibayar pakai uang?" | Istilah "tenaga sendiri" sulit dipahami. Sebenarnya bisa ditentukan otomatis dari jenis biaya. | Hindari tebakan, kurangi isian (hlm. 31) |
| 5 | Setelah menyimpan | Hanya muncul tulisan "Sudah tersimpan", tanpa hasil apa pun. | Isian harus langsung terlihat hasilnya (contoh MooMe, hlm. 25) |
| 6 | Laporan | Musim dipilih lewat daftar tarik-turun (dropdown) yang kecil. Tidak ada cara membagikan laporan selain mencetak. | Bandingkan per musim, catatan harus berguna di dunia nyata (hlm. 35–36) |

---

## 2. Rancangan baru

> Nama sistem: **Catat Tuai**. Nama use case, menu, alur, dan istilah mengikuti `acuan-sinkron.md`.

### A. Beranda (prioritas 1)

Isinya hanya tiga bagian:

1. **Kartu per tanaman** (Padi, Jagung, Pisang), masing-masing dengan:
   - satu kalimat besar: "Untung Rp …" (hijau) atau "Modal keluar Rp …, belum dijual" (abu-abu);
   - "Modal per kilo Rp …" dan "Harga hari ini Rp …".
2. **Satu tombol besar "+ Catat"** di bawah kartu.
3. **Pengingat kecil** kalau harga hari ini belum diisi.

Blok "Mulai dari sini" hanya muncul saat web pertama kali dipakai, lalu hilang.

### B. Menu Catat: dari 4 pilihan menjadi 2 (prioritas 1)

| Tombol | Warna | Isi |
|---|---|---|
| **Uang Keluar** | merah lembut | beli pupuk, benih, obat, bayar buruh, pajak |
| **Panen dan Jual** | hijau | hasil panen, dan kalau langsung dijual, uang masuknya |

"Harga hari ini" dipindah ke Beranda (pengingat) dan otomatis terisi di alur Jual.

### C. Urutan langkah sama di semua catatan (prioritas 1)

Selalu **pilih tanaman dulu**, karena petani berpikir "ini untuk padi".

- **Uang Keluar:** Tanaman (atau Semua lahan) → Jenis biaya (tombol bergambar) → Jumlah Rp → Sudah benar? → Simpan
- **Panen dan Jual:** Tanaman → Berapa kg dipanen? → "Dijual sekarang?" (Ya/Belum) → kalau Ya: harga per kg (otomatis terisi harga hari ini) → Total → Simpan

Pertanyaan "Dibayar pakai uang?" dihapus dan diatur otomatis. Jenis "Tenaga keluarga" dihitung sebagai biaya diperhitungkan, jenis lainnya sebagai biaya tunai.

### D. Setelah menyimpan, tampilkan hasilnya (prioritas 2)

Contoh tampilan:

> ✔ Tersimpan.
> Modal **padi** musim ini sekarang **Rp 2.350.000**.
> Modal per kilo kira-kira **Rp 4.700**.

Tambahkan pujian kecil kalau semua catatan hari ini lengkap, misalnya "Bagus, catatan hari ini sudah lengkap."

### E. Laporan (prioritas 2)

- Dropdown musim diganti **tab besar per tanaman**: Padi | Jagung | Pisang, lalu pilih musim di bawahnya.
- Kalimat utama tetap: "Untung/Rugi Rp …" dan "Setiap Rp100 modal kembali jadi Rp …".
- Tambah tombol **"Kirim ke WhatsApp"** berisi ringkasan teks (tanaman, musim, modal, hasil jual, untung/rugi), selain tombol Unduh PDF.
- Bagian "Istilah untuk laporan ilmiah" tetap disembunyikan (dilipat).

### F. Hal kecil yang tetap dijaga

- Huruf besar, tombol minimal setinggi 48 px, angka terbilang, dan tombol +10 rb dan seterusnya (sudah ada).
- Menu bawah tetap 4: Beranda, Catat, Laporan, Akun.
- Tetap login (tidak perlu masuk ulang setiap membuka web).

---

## 3. Urutan pengerjaan

| Tahap | Pekerjaan | Berkas yang berubah |
|---|---|---|
| 1 | Beranda baru (kartu per tanaman dan tombol Catat) | `beranda.html`, `app.py` (fungsi beranda) |
| 2 | Menu Catat 2 pilihan dan alur Panen dan Jual digabung | `catat_menu.html`, `catat_panen.html`, `catat_jual.html`, `app.py` |
| 3 | Urutan Uang Keluar: tanaman dulu, pertanyaan "Dibayar pakai uang?" dihapus | `catat.html`, `langkah.js` |
| 4 | Halaman berhasil menampilkan modal terbaru | `_berhasil.html`, `app.py` |
| 5 | Laporan dengan tab per tanaman dan tombol WhatsApp | `laporan.html`, `app.py` |
| 6 | Uji otomatis (pytest) diperbarui dan dijalankan | `tests/` |

Rumus dan basis data **tidak diubah**. Perubahan hanya pada tampilan dan urutan langkah, jadi isi BAB II tetap berlaku.

---

## 4. Dampak ke laporan dan Figma

Setelah web diubah, bagian berikut perlu disesuaikan:

- BAB IV 4.3 (gambar dan penjelasan tampilan) diganti dengan tangkapan layar baru.
- *Activity diagram* Uang Keluar dan Panen/Jual di BAB IV diperbarui mengikuti urutan baru.
- Bingkai Figma diperbarui (mengikuti batas kuota Figma).

---

## 5. Uji coba dengan Bapak (untuk BAB V)

Minta Bapak mengerjakan 5 tugas tanpa dibantu, lalu catat waktu dan kesulitannya:

1. Catat beli pupuk untuk padi Rp150.000.
2. Catat upah buruh jagung Rp200.000.
3. Catat panen padi 500 kg yang langsung dijual Rp6.000 per kg.
4. Lihat apakah padi musim ini untung atau rugi.
5. Kirim laporan padi ke WhatsApp.

Hasilnya (berhasil atau tidak, berapa menit, di mana bingung) dipakai sebagai bahan evaluasi prototipe di BAB V.
