# Gambaran Laporan (Kerangka Sebelum Ditulis Ulang)

Dokumen ini hanya kerangka. Isi lengkap ditulis setelah format disetujui.

## Aturan penulisan

1. Satu kalimat memuat satu gagasan. Istilah dijelaskan saat pertama kali muncul, lalu dipakai dengan arti yang sama sampai akhir.
2. Isi jurnal ditulis ulang dengan kalimat sendiri (parafrase), tidak disalin.
3. Klaim dari jurnal hanya ditulis jika benar-benar ada di jurnal itu. Angka diambil dari abstrak atau isi jurnal yang sudah dibaca.
4. Nama penulis, tahun, judul, nama jurnal, volume, halaman, dan DOI harus sama dengan sumber aslinya. Semuanya dicek ke Crossref.
5. Data lahan yang belum ada tetap ditandai **[isi nanti]**. Data tidak boleh dikarang.

## Kerangka artikel dan asalnya dari BAB I–V

| Bagian artikel | Isi singkat | Diambil dari | Perkiraan panjang |
|---|---|---|---|
| **Judul** | Perancangan SIM Keuangan Usaha Tani Padi, Jagung, dan Pisang Berbasis Web Responsif (Studi Kasus: Lahan Tegal Miring, Desa Sidomulyo, Kabupaten Batang) | Judul sekarang | 1 baris |
| **Abstrak** | Masalah (1 kalimat), tujuan (1), metode (1–2), hasil (2), simpulan (1) | Ringkasan semua bab | 150–200 kata |
| **Kata kunci** | Sistem informasi manajemen; usaha tani; harga pokok produksi; R/C ratio; web responsif | Baru | 5 kata kunci |
| **1. Pendahuluan** | Masalah pencatatan petani → kondisi di lahan Bapak → perlunya analisis biaya, HPP, dan R/C → peran SIM → celah penelitian terdahulu → tujuan | BAB I 1.1–1.3 dan BAB II 2.1.9 | ± 1 halaman |
| **2. Metode** | Prototyping dan tahapannya; cara mengumpulkan data (wawancara, observasi, dokumen); alat rancang (UML, Figma); rumus TC, TR, π, R/C, HPP, BEP, dan pembagian biaya bersama | BAB III dan BAB II 2.1.3–2.1.8 | ± 1,5 halaman |
| **3. Hasil dan Pembahasan** | 3.1 Kebutuhan pengguna; 3.2 Use case dan activity; 3.3 Tampilan; 3.4 Contoh hitungan satu musim; 3.5 Hasil uji coba dengan Bapak; 3.6 Perbandingan dengan penelitian terdahulu | BAB IV dan BAB V | ± 3 halaman |
| **4. Simpulan** | Jawaban atas tiap rumusan masalah, ditambah satu paragraf saran | BAB V | ± 0,5 halaman |
| **Daftar Pustaka** | Hanya jurnal yang dikutip (APA 7) | 02-referensi.md | 15 jurnal |

## Jurnal yang dipakai dan inti temuannya

Status cek: **Crossref** berarti judul, penulis, tahun, dan DOI cocok dengan data Crossref (dicek 14 Desember 2026). Kolom terakhir menunjukkan bagian artikel yang memakai jurnal tersebut.

| No | Jurnal | Status cek | Inti temuan yang dipakai | Dipakai di |
|---|---|---|---|---|
| 1 | Hermawan dkk. (2022), JATI 6(2) | Crossref, PDF ada | Membangun sistem keuangan hasil panen berbasis web dengan metode waterfall; uji black box 90,9% | Pendahuluan, Pembahasan |
| 2 | Pertiwi & Wulandari (2022), Agrikultura 33(1) | Crossref, PDF ada | Survei 52 petani kentang: pencatatan keuangan berbasis teknologi berkaitan dengan pendapatan dan pelatihan | Pendahuluan, Pembahasan |
| 3 | Ingesti & Saragih (2025), VIGOR 10(2) | PDF ada (tanpa DOI) | Rumus TC, TR, pendapatan, dan R/C untuk menilai usaha tani | Metode |
| 4 | Septiadi dkk. (2021), J. Siar Ilmuwan Tani 2(2) | Crossref | Penyuluhan tentang pentingnya pencatatan usaha tani bagi petani | Pendahuluan |
| 5 | Nurcahya dkk. (2022), JIMAG 9(1), 246–256 | Halaman jurnal (DOI tidak terdaftar di Crossref, jadi dikutip dengan URL) | Pendapatan jagung lahan kering di Ciamis; R/C rata-rata 1,91 | Pendahuluan, Pembahasan |
| 6 | Siswanto dkk. (2023), IJSE 9(2) | Crossref | Catatan manual rawan salah dan hilang; aplikasi KasirTa (prototype) menyajikan laporan laba rugi | Pendahuluan, Pembahasan |
| 7 | Rayhan dkk. (2024), MEA 8(3) | Crossref | Membandingkan biaya, pendapatan, dan R/C padi dan jagung di satu desa | Pendahuluan, Metode |
| 8 | Rahmah dkk. (2024), Mimbar Agribisnis 10(2) | Crossref | Perhitungan HPP padi per kilogram | Metode |
| 9 | Nirmala & Hardjanto (2022), IJAREE 1(1) | Crossref | Perbedaan R/C atas biaya tunai dan atas biaya total | Metode |
| 10 | Johan dkk. (2022), JABM 8(1) | Crossref | Persepsi petani terhadap digitalisasi pertanian; posisi tawar petani masih lemah | Pendahuluan |
| 11 | Syahputra dkk. (2022), JMASIF 1(1) | Crossref | SIM menyediakan informasi yang akurat dan tepat waktu untuk mengambil keputusan | Pendahuluan |
| 12 | Hasugian dkk. (2026), JAMIKA 16(1) | Crossref | SIM pertanian untuk Gapoktan, dari pendaftaran anggota sampai penjualan | Pendahuluan, Pembahasan |
| 13 | Sarfiah dkk. (2023), Jati 6(1) | Crossref | Aplikasi laporan keuangan berbasis web (prototype) yang bisa dibuka dari HP dan komputer | Pendahuluan, Metode |
| 14 | Setiaji & Sastra (2021), J. Teknik Komputer 7(1) | Crossref | Pemodelan sistem dengan UML, dimulai dari use case | Metode |
| 15 | Tazkiyah & Arifin (2022), J. Teknologi Terpadu 8(2) | Crossref | Desain UI/UX dengan Figma agar sistem mudah dipakai | Metode |

Cadangan (cek Crossref sudah cocok, belum dikutip): Dolorosa dkk. (2024), Fadila dkk. (2025), Harun dkk. (2024), Hidayat & Warnaen (2026), Nurhadi & Ridwan (2022), Sahara dkk. (2022), Sari dkk. (2023), Sugiarto dkk. (2022), Syaikhuddin dkk. (2022), Anardani dkk. (2023), dan Wardhani dkk. (2023). Srigiardita dkk. (2026) belum punya DOI, jadi tidak dipakai.

## Yang masih perlu dicek sebelum menulis

1. **Nurcahya dkk. (2022).** BAB I menulis bahwa petani sering hanya melihat selisih uang keluar dan masuk. Kalimat ini harus dicocokkan dengan isi PDF jurnalnya. Jika tidak ada, kalimat diganti dengan temuan yang memang ada di jurnal itu.
2. **Johan dkk. (2022).** Crossref tidak memuat abstraknya. Klaim "posisi tawar petani lemah" perlu dicek di PDF.
3. **Data dari Bapak** (luas lahan, cara mencatat sekarang, biaya satu musim) diperlukan untuk Hasil dan Pembahasan bagian 3.4–3.5.
