# BAB V PENUTUP

## 5.1 Kesimpulan

Berdasarkan hasil perancangan pada BAB IV, penelitian ini menyimpulkan hal-hal berikut:

1. Pencatatan transaksi per komoditas dan per musim tanam sudah dirancang melalui *use case* Catat Uang Keluar, Catat Panen dan Jual, dan Kelola Musim Tanam. Biaya yang dipakai bersama, seperti pajak lahan, dibagi ke setiap tanaman menurut luas petak dan lama tanam dengan rumus (2.8).
2. Fitur harga harian dari pengepul sudah dirancang melalui *use case* Isi Harga Hari Ini. Harga yang dimasukkan dibandingkan dengan biaya produksi per kilogram (HPP), sehingga pemilik langsung tahu apakah harga hari itu menguntungkan atau belum menutup modal.
3. Penyajian hasil usaha sudah dirancang melalui *use case* Lihat Beranda dan Lihat Laporan Untung Rugi. Keduanya menampilkan HPP, pendapatan, dan R/C *ratio* untuk setiap tanaman, dan laporannya dapat dibagikan dalam bentuk PDF atau lewat WhatsApp.
4. Sistem dibagi untuk dua pengguna. Admin hanya menyiapkan akun dan data petak, sedangkan Pemilik Kebun mengerjakan pencatatan sehari-hari. Catatan yang salah dapat diperbaiki atau dihapus melalui Riwayat, dan untung rugi dihitung ulang secara otomatis.
5. Rancangan sistem yang diberi nama *Catat Tuai* dituangkan dalam dua *use case diagram*, tiga belas *activity diagram*, dan desain antarmuka bergaya aplikasi bank yang ramah bagi pengguna yang belum terbiasa dengan aplikasi: angka untung ditampilkan seperti saldo, catatan seperti mutasi rekening, dan pencatatan dibuat langkah demi langkah. Purwarupa web responsif berbasis Flask dan SQLite sudah dibuat dan lulus pengujian otomatis. **[isi nanti: hasil uji coba dan penilaian pemilik lahan]**

## 5.2 Saran

1. **Uji coba lebih lama.** Purwarupa perlu dicoba pemilik lahan selama satu musim tanam penuh agar ketepatan perhitungan dan kemudahan pemakaiannya dapat dinilai dengan data nyata.
2. **Penyederhanaan hitungan biaya.** Setelah data dari pemilik lahan terkumpul, pencatatan biaya dapat disederhanakan menjadi tiga kelompok, yaitu uang keluar, biaya semua lahan, dan tenaga sendiri (dihitung dari hari kerja), dengan istilah yang lebih dekat dengan bahasa petani.
3. **Pengembangan fitur.** Penelitian berikutnya dapat menambahkan pencatatan stok sarana produksi, pengingat jadwal tanam, dan prakiraan hasil panen.
4. **Akses di lapangan.** Sistem dapat dikembangkan agar tetap bisa dipakai tanpa sinyal di lahan dan menyimpan data saat sinyal kembali.
5. **Cakupan lebih luas.** Rancangan dapat diuji pada lahan lain atau komoditas lain untuk melihat apakah cara pembagian biaya dan perhitungannya tetap sesuai.
