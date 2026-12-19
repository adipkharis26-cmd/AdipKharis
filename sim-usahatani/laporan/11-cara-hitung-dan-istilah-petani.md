# Cara Hitung, Ubah/Hapus, dan Istilah — dalam Bahasa Petani

> Usulan untuk disepakati **sebelum** kode web diubah. Angka contoh hanya ilustrasi, bukan data lahan bapak.
> Status: menunggu data dari bapak (lihat `output/Lembar_Pengumpulan_Data_Bapak.docx`).

## 1. Kenapa Catat Biaya sekarang membingungkan

Di data contoh, bapak mengetik uang keluar musim jagung **Rp3.450.000**, tetapi beranda menampilkan **Rp4.881.429**. Selisih Rp1.431.429 itu angka yang tidak pernah bapak ketik:

| Angka yang muncul | Asalnya | Masalahnya |
|---|---|---|
| Rp1.200.000 "tenaga sendiri" | Bapak diminta menaksir sendiri nilai tenaganya dalam rupiah | Harus mengarang angka |
| Rp231.429 "bagian biaya semua lahan" | Hasil bagi otomatis pajak dan alat | Tidak kelihatan cara membaginya |
| Pertanyaan "Dibayar pakai uang?" | Mencampur uang sungguhan dengan nilai tenaga | Tidak jelas bedanya |

## 2. Usulan: tiga kantong, masing-masing jelas asalnya

| Kantong | Isinya | Bapak mengisi | Sistem menghitung |
|---|---|---|---|
| **1. Uang keluar** | benih, pupuk, obat, upah buruh, sewa alat | jumlah uang, seperti sekarang | langsung masuk ke tanaman yang dipilih |
| **2. Biaya semua lahan** | pajak lahan, alat yang dipakai bersama | **sekali setahun**, tanpa memilih tanaman | dibagi ke padi, jagung, dan pisang menurut luas dan lama tanam. Bagiannya tampil sebagai baris terpisah |
| **3. Tenaga sendiri** | kerja bapak dan ibu sendiri | **hari kerja**, misalnya "bapak 12 hari" | hari kerja × **upah sehari** (diisi sekali, sebaiknya sama dengan upah buruh harian di desa) |

Pokok perubahannya: **bapak tidak pernah mengetik angka rupiah yang bukan uang sungguhan.** Untuk tenaga sendiri bapak cukup menghitung hari, dan rupiahnya dihitung sistem.

Di layar, hasilnya dibaca berdampingan, bukan digabung:

- **Kalau hanya uang yang dihitung:** modal per kg, untung, dan setiap Rp1 modal kembali berapa.
- **Kalau tenaga sendiri ikut dihitung:** ketiganya dihitung ulang dengan tenaga sendiri.

Tampilan berdampingan ini yang di laporan disebut R/C atas biaya tunai dan R/C atas biaya total.

## 3. Contoh hitungan satu musim padi (ilustrasi)

| Langkah | Hitungan | Hasil |
|---|---|---|
| Hasil jual | 1.200 kg × Rp6.700 | Rp8.040.000 |
| Uang keluar | benih 450.000 + pupuk 1.350.000 + obat 400.000 + upah buruh 2.200.000 + sewa alat 400.000 | Rp4.800.000 |
| Bagian biaya semua lahan | pajak lahan setahun dibagi otomatis | ± Rp300.000 |
| **Modal uang** | 4.800.000 + 300.000 | **Rp5.100.000** |
| Modal per kg (uang) | 5.100.000 ÷ 1.200 kg | **Rp4.250 per kg** |
| Untung (uang) | 8.040.000 − 5.100.000 | **Rp2.940.000** |
| Setiap Rp1 modal kembali | 8.040.000 ÷ 5.100.000 | **Rp1,58** |
| Tenaga sendiri | 14 hari × Rp80.000 | Rp1.120.000 |
| **Modal + tenaga sendiri** | 5.100.000 + 1.120.000 | **Rp6.220.000** |
| Modal per kg (dengan tenaga) | 6.220.000 ÷ 1.200 | **Rp5.183 per kg** |
| Untung (dengan tenaga) | 8.040.000 − 6.220.000 | **Rp1.820.000** |
| Setiap Rp1 modal kembali | 8.040.000 ÷ 6.220.000 | **Rp1,29** |

Cara membaca harga pengepul: kalau pengepul menawar Rp6.700 per kg, untungnya Rp2.450 per kg kalau hanya uang yang dihitung, dan Rp1.517 per kg kalau tenaga sendiri ikut dihitung. Kalau harga turun ke Rp5.000, kondisinya masih untung dari sisi uang tetapi rugi kalau tenaga sendiri dihitung. Dua kalimat inilah yang akan ditampilkan.

## 4. Ubah dan hapus catatan

> **Status: sudah dibuat.** Catatan diubah atau dihapus dari menu **Riwayat** (ketuk catatan → Ubah catatan / Hapus catatan). Di *use case diagram*, Ubah Catatan dan Hapus Catatan «extend» Lihat Riwayat (lihat `acuan-sinkron.md`). Tabel di bawah adalah usulan awalnya.

| Hal | Aturan usulan |
|---|---|
| Yang punya tombol | Uang keluar, hasil panen, hasil dijual, dan harga harian. Musim tanam: ubah tanggal atau lama; hapus hanya kalau belum ada catatan di dalamnya |
| Letak | Setiap baris di "Catatan sebelumnya" punya tombol **Ubah** dan **Hapus** |
| **Ubah** | Membuka layar yang sama seperti mencatat, **sudah terisi nilai lama**. Tombolnya "Simpan perubahan" |
| **Hapus** | Muncul pertanyaan: "Hapus catatan ini? *Pupuk Rp460.000, 20 Nov.*" dengan tombol merah **Ya, hapus** dan tombol **Batal** |
| Salah pencet | Setelah dihapus muncul tombol **Batalkan hapus** selama bapak masih di layar itu |
| Siapa | Hanya Pemilik Kebun. Admin tidak bisa membuka catatan keuangan |
| Dampak ke hitungan | Laporan dan beranda **dihitung ulang otomatis** setelah ubah atau hapus |
| Jejak | Sistem menyimpan tanggal "terakhir diubah" di belakang layar |
| Di laporan | Dua use case baru untuk Pemilik Kebun: **Ubah Catatan** dan **Hapus Catatan** (relasi «extend» dari ketiga use case Catat), sehingga diagram hanya bertambah dua elips |

## 5. Kamus istilah: web untuk bapak, laporan untuk dosen

> Kamus yang berlaku sekarang ada di `acuan-sinkron.md` bagian 6. Tabel ini dipertahankan sebagai catatan alasan.

Sebagian istilah di laporan memang baku dalam ilmu usaha tani (penerimaan, pendapatan, R/C, biaya tunai, biaya yang diperhitungkan) dan dipakai jurnal yang dikutip. Karena itu **laporan tetap memakainya**, sedangkan **web memakai bahasa petani**.

| Di web (untuk bapak) | Di laporan (untuk dosen) |
|---|---|
| Hasil jual | Penerimaan (TR) |
| Uang keluar | Biaya tunai |
| Tenaga sendiri (hari kerja) | Biaya yang diperhitungkan (tenaga kerja dalam keluarga) |
| Biaya semua lahan, dibagi otomatis | Biaya bersama (alokasi, rumus 2.8) |
| Modal per kg | Biaya produksi per kg (HPP) |
| Untung | Pendapatan usahatani (π) |
| Setiap Rp1 modal kembali Rp… | R/C ratio |
| Panen minimal supaya tidak rugi | Titik impas (BEP) |
| Untung per kg | Selisih harga dan HPP |
| Menguntungkan / Masih rugi | Layak / Belum layak |
| Beranda | Beranda (use case Lihat Beranda) |
| Masuk | Masuk |
| Catatan | Transaksi |
| Harga hari ini | Harga jual harian dari pengepul (use case Isi Harga Hari Ini) |
| Unduh PDF / Kirim WA | Bagikan Laporan |
| Riwayat | Daftar catatan (use case Lihat Riwayat) |

Istilah yang akan dihapus dari layar web: HPP, R/C, BEP, TC, TR, π, "diperhitungkan", "alokasi", "margin", dan "dashboard". Istilah akademisnya tetap ada di laporan dan di catatan kecil pada halaman laporan.

## 6. Dampak ke rumus di laporan

Rumus (2.1)–(2.8) tidak berubah. Yang bertambah satu rumus untuk tenaga sendiri:

```
Biaya tenaga sendiri = hari kerja × upah sehari
```

## 7. Hal yang menentukan desain akhir (ditanyakan ke bapak)

1. **Pajak lahan dan alat bersama: berapa nominalnya per tahun?** Kalau ternyata kecil dibanding uang keluar, pembagian otomatis (kantong 2) bisa **dihapus** dan cukup dicatat sebagai uang keluar biasa untuk tanaman terbanyak.
2. **Apakah tenaga sendiri mau dihitung?** Kalau bapak tidak mau, kantong 3 menjadi pilihan yang bisa dimatikan.
3. **Upah buruh sehari berapa?** Dipakai untuk menilai tenaga sendiri.
4. **Siapa yang mengetik dan dari HP apa?** Menentukan ukuran huruf dan tombol.
5. **Satuan yang dipakai bapak saat menjual:** kg, kuintal, atau karung. Jagung dan padi dijual dalam bentuk apa?
