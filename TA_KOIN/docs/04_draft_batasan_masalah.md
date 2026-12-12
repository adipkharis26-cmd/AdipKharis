# Draft Batasan Masalah (BAB I, 1.3) dan penempatan celah sisi Garuda

Status: DRAFT. Revisi 2026-12-11: 5 kelas (tambah `sisi_garuda`). Keputusan 2026-12-10: jarak kamera sekitar 15 cm; sebelumnya 4 kelas, jarak kamera sekitar 15 cm. Interval foto menunggu konfirmasi.

## Celah yang ditemukan dosen

Sisi Garuda koin Rp100, Rp200, dan Rp500 seri 2003 sampai 2005 tampak hampir sama.
Pada foto referensi, yang terlihat berbeda hanya ukuran koin. Ukuran di gambar bergantung
pada jarak kamera dan zoom, sehingga ukuran saja tidak bisa menjadi dasar pembeda.

## Draft kalimat 1.3 Batasan Masalah

1. Objek penelitian adalah koin Rupiah Rp100, Rp200, Rp500, dan Rp1000 dengan desain yang beredar sejak 1999 milik peneliti. Tahun yang tercetak pada koin beragam dan satu desain dapat dicetak dalam beberapa tahun, sehingga yang dibedakan model adalah desain, bukan angka tahun.
2. Koin diletakkan terpisah di atas alas putih dan tidak bertumpuk, paling banyak 10 koin dalam satu bingkai.
3. Kamera diarahkan tegak lurus dari atas dengan jarak sekitar 15 cm dan pencahayaan putih. Sebagian video memakai zoom yang bervariasi.
4. Nominal dikenali dari tampilan visual (angka, gambar, warna). Ukuran fisik koin tidak dijadikan penentu nominal,
   karena ukuran di gambar bergantung pada jarak kamera dan zoom.
5. Sisi Garuda pada Rp100, Rp200, dan Rp500 seri 2003 sampai 2005 memiliki tampilan yang hampir sama antar nominal.
   Sisi tersebut tidak dipakai untuk menentukan nominal. Model mengenalinya sebagai kelas `sisi_garuda`, tidak dijumlahkan, dan aplikasi meminta koin dibalik. Cakupan (persen koin yang langsung dihitung) dilaporkan bersama akurasi.
6. Di luar cakupan: uang kertas, koin asing, koin dengan desain sebelum 1999 (misalnya Rp100 rumah gadang dan Rp1000 kelapa sawit 1993), koin bertumpuk, dan deteksi koin palsu.

## Penempatan di laporan

| Bagian | Isi |
|---|---|
| BAB I, 1.3 | Butir 1 sampai 6 di atas (cakupan dan kondisi pengambilan data) |
| BAB III | Cara pengambilan data: jarak kamera, cahaya, variasi zoom, catatan sisi nominal dan sisi Garuda |
| BAB IV | Akurasi dan confusion matrix dipisah per sisi, lalu dibahas kenapa sisi Garuda lebih sulit (bila hasilnya memang begitu) |
| BAB V, 5.1 | Kesimpulan jujur: hasil per sisi, dengan angka yang benar-benar didapat |
| BAB V, 5.2 | Saran: tambah data dan jenis koin, jarak kamera tetap dengan kalibrasi ukuran, kelas terpisah per sisi |

## Istilah

Pakai "sisi nominal" (sisi dengan angka nominal besar) dan "sisi Garuda" (sisi dengan lambang Garuda dan tulisan BANK INDONESIA).
Jangan memakai "depan" dan "belakang". Keputusan 2026-12-12: pakai "sisi nominal" dan "sisi Garuda" (lihat `09_istilah_sisi.md`).

## Pertanyaan untuk dosen

Apakah celah sisi Garuda yang ditulis di batasan masalah dan dievaluasi per sisi dapat diterima?

## Yang harus diverifikasi (revisi 2026-12-11)

- Daftar Tahun Emisi (TE) tiap desain, dari halaman Histori tiap pecahan di bi.go.id. Pencarian awal hanya memuat TE 2003 (Rp200), 2010 (Rp1000), dan 2016 (keempatnya). TE 1999 belum ditemukan.
- Koin Rp500 "melati" (R500-05 tahun 2000, R500-06 tahun 2003, dan calon R500-07/08): BI mencabut Rp500 TE 1997 per 1 Desember 2023. Cek apakah koin melati itu TE 1997. Jika ya, tentukan masuk atau keluar cakupan dan catat di batasan masalah.

## Rancangan penanganan sisi Garuda (2026-12-11)

- Kelas ke-5 `sisi_garuda`: label untuk sisi Garuda Rp100, Rp200, Rp500. Rp1000 tidak termasuk karena sisi Garuda-nya memuat angka 1000.
- Aplikasi: koin berkelas `sisi_garuda` tidak dijumlahkan; layar menampilkan "balik koin". Pola ini sama dengan mesin yang mengembalikan uang bila tidak terbaca (reject option).
- Eksperimen pembanding: 4 kelas (dipaksa menebak) vs 5 kelas. Hasil confusion matrix sisi Garuda menjadi dasar empiris keputusan ini.
- Metrik tambahan: cakupan = koin yang langsung dihitung / seluruh koin; akurasi pada koin yang dihitung.
- Keterbatasan (BAB V): total benar hanya jika koin dihadapkan sisi nominalnya.
- Pertanyaan tambahan untuk dosen: apakah aplikasi yang meminta koin dibalik pada sisi Garuda dan tidak menghitungnya dapat diterima?
