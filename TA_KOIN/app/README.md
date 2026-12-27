# Penghitung Total Uang Logam Rupiah (real-time, YOLOv13)

Membaca kamera, video, atau foto, mengenali tiap koin, lalu menampilkan **total rupiah**. Model 4 kelas (rp100, rp200, rp500,
rp1000): sisi Garuda ikut dibaca nominalnya, jadi koin tidak perlu dibalik. Koin dengan keyakinan rendah ditampilkan abu-abu
("ragu") dan tidak dijumlahkan.

## A. Pasang di laptop baru (sekali saja)

Perlu **Python 3.12** (3.10 sampai 3.12 juga bisa), **Git**, internet, dan ruang kosong sekitar 5 GB. Buka Command Prompt (Windows) di folder ini, lalu:

```bash
python -m venv venv
venv\Scripts\activate
git clone --depth 1 https://github.com/iMoonLab/yolov13 yolov13
pip install -r requirements.txt
pip install --no-deps -e yolov13
```
(Linux/Mac: `source venv/bin/activate` sebagai ganti baris `venv\Scripts\activate`.)

Peringatan penting:
- Jangan jalankan `pip install -r yolov13/requirements.txt`. Isinya mengunci `torch==2.2.2` dan Python 3.11, dan bisa merusak pemasangan.
- Jangan `pip install ultralytics`. Itu YOLO resmi, bukan YOLOv13.

Cek pemasangan: `python -c "import ultralytics; print(ultralytics.__version__, ultralytics.__file__)"`
Harus menampilkan versi `8.3.63` dan jalur di dalam folder `yolov13`.

## B. Taruh model

Unduh `best.pt` model final E1 dari Google Drive (`TA_KOIN_Dataset/04_model_4kelas/E1/train/weights/best.pt`),
lalu simpan ke `app/models/best.pt`. Jangan bawa data foto. Cukup file ini.

## C. Jalankan

| Sumber | Perintah |
|---|---|
| Webcam laptop | `python app_koin.py` |
| Kamera ke-2 (misal DroidCam) | `python app_koin.py --sumber 1` |
| HP lewat IP Webcam | `python app_koin.py --sumber http://ALAMAT_DI_HP:8080/video` |
| File video | `python app_koin.py --video uji.mp4` |
| Satu foto (cadangan) | `python app_koin.py --gambar foto.jpg` |
| Semua foto di satu folder (uji untuk laporan) | `python app_koin.py --folder uji_nyata --kunci uji_nyata/kunci.csv` |

Mode folder: isi `kunci.csv` dengan total yang benar untuk tiap foto, misalnya
```
nama_file,total_benar
1foto.jpeg,1600
2foto.jpeg,3300
```
Aplikasi mencetak berapa foto yang totalnya tepat, lalu menyimpan gambar hasil dan `rekap.csv` di `hasil/uji_<nama folder>/`.
`--kunci` boleh dikosongkan; hasil tetap disimpan, hanya tanpa penilaian.

Tombol di jendela: **Q** keluar, **S** simpan screenshot (ke `app/hasil/`), **SPASI** bekukan atau lanjut.

Pilihan penting:
- `--imgsz` bawaan mengikuti ukuran latih model (sesuai model E1). Tidak perlu diubah.
- `--device 0` memakai GPU NVIDIA bila ada. Bawaan `cpu`.
- `--conf 0.50` ambang koin dijumlahkan. Naikkan bila sering salah hitung, turunkan bila banyak koin tidak terhitung.
- `--log hasil.csv` mencatat total tiap detik (bahan BAB IV).

## C2. Penanda skala (sisi Garuda di jarak kamera berapa pun)
Sisi Garuda Rp100, Rp200, dan Rp500 hampir kembar; pembedanya ukuran koin (sekitar 23 : 25 : 27 mm). Agar ukuran bisa dipakai di jarak
berapa pun, aplikasi perlu tahu skala setiap foto:
1. Cetak `marka_skala.png` di kertas A4, **ukuran 100%** (jangan "fit to page"). Kotak hitam harus tepat 40 mm (cek garis 100 mm dengan penggaris).
2. Letakkan lembar itu rata di dekat koin, seluruh kotak hitam terlihat kamera.
3. Jalankan seperti biasa. Layar menampilkan "skala: penanda terbaca" dan diameter tiap koin (mm).
4. **Ukur diameter asli koin Anda** dengan jangka sorong, lalu jalankan misalnya `python app_koin.py --diameter rp100=23,rp200=25,rp500=27`.

Dengan model 5 kelas (E6): koin sisi Garuda ditandai `sisi_garuda`, lalu nominalnya ditentukan dari ukuran. Tanpa penanda di foto, koin itu ditampilkan
"BALIK koin" dan tidak dijumlahkan. Dengan model 4 kelas (E1 sampai E5): peluang model digabung dengan peluang dari ukuran; model yang sangat yakin tetap menang.
Matikan dengan `--tanpa-skala`. Ketelitian: selisih ukuran hanya sekitar 8%, jadi koin harus terlihat utuh (tidak terpotong tepi) dan kamera tegak lurus.

## C3. Koin patokan (web): jarak bebas, tanpa cetak
1. Di web, pada **Cara membaca sisi Garuda**, pilih koin patokan Rp500, Rp200, atau Rp100.
2. Foto koin patokan dengan **sisi angka** menghadap atas, bersama koin yang dibaca, tegak lurus dari atas.
3. Nominal sisi Garuda ditentukan dari perbandingan diameter dengan patokan. Patokan ikut dijumlahkan dan
   ikut dihitung dalam batas 3 koin.

Keterbatasan: semua koin harus satu bidang, kamera miring merusak perbandingan, dan bila patokan salah dibaca
model maka hasil koin lain ikut salah. Selisih Rp100, Rp200, dan Rp500 hanya sekitar 8%.

## C4. Jarak bebas (web)
Model dilatih pada satu jarak (diameter koin sekitar 11% dari sisi panjang foto). Di web, bila koin di foto jauh lebih
kecil atau besar dari itu, aplikasi mencari koinnya dulu lalu memotong atau memberi tepi supaya ukurannya seperti data
latih. Pembacaan jadi lebih lambat (beberapa kali lipat di CPU) pada jarak yang tidak sama dengan data latih.
Uji simulasi (11 foto diubah ukurannya, bukan difoto ulang): benar lebih banyak di jarak jauh dan dekat, tetapi
tetap tidak sempurna. Jarak terbaik masih sekitar 15 cm.

## C5. Kalibrasi dari foto (web di HP)
1. Pasang HP di dudukan (misalnya 15 cm), tanpa zoom.
2. Foto satu Rp500 lima kali: tengah, atas, bawah, kiri, kanan (geser koinnya, HP tetap).
3. Di web tekan **Kalibrasi dari 5 foto**, pilih kelima foto sekaligus.
4. Foto koin yang mau dibaca dengan dudukan yang sama. Pilihan "Cara membaca sisi Garuda" = jarak tetap.

## D. HP sebagai kamera

Laptop dan HP harus **satu Wi-Fi**. Wi-Fi kampus kadang memblokir antarperangkat. Cadangannya: hotspot dari HP lain.

**IP Webcam (Android, mudah):** pasang aplikasi "IP Webcam" > **Start server** > catat alamat di layar (mis. `http://192.168.1.5:8080`). Pakai `--sumber http://192.168.1.5:8080/video`.
Buka alamat itu di browser laptop dulu: bila gambar muncul, berarti jaringan aman.

**DroidCam:** pasang aplikasinya di HP dan klien di laptop, sambungkan, lalu pakai `--sumber 1` (atau 2) sesuai nomor kamera yang muncul.

## E. Ukur kecepatan (untuk laporan)

```bash
python app_koin.py --video uji.mp4 --tanpa-jendela --maks-frame 300
```
Di akhir tercetak rata-rata FPS (tanpa frame pertama yang lambat karena pemanasan) dan milidetik inferensi per frame. Catat bersama spesifikasi laptop.
Dengan kamera, FPS tidak bisa melebihi kecepatan kamera itu sendiri (sering 15 sampai 30 FPS; kamera HP lewat Wi-Fi bisa lebih rendah). Bila FPS jauh di bawah `1000 / ms inferensi`, berarti kamera yang membatasi, bukan model.

## F. Bila bermasalah

| Pesan | Artinya |
|---|---|
| `Model tidak ditemukan` | `best.pt` belum ada di `app/models/` |
| `Sumber video tidak bisa dibuka` | kamera dipakai aplikasi lain, nomor kamera salah, atau alamat HP salah |
| `Kamera tidak mengirim gambar selama 15 detik` | sambungan putus atau HP tidur |
| Sangat lambat | pakai `--imgsz 640`, tutup aplikasi lain, atau GPU dengan `--device 0` |

## Batas yang disadari
- 1 sampai 3 koin dalam satu bingkai, tidak bertumpuk (batasan masalah). Lebih dari 3 koin, panel menampilkan peringatan.
- Koin di luar data (asing, desain lama) bisa saja ditebak sebagai salah satu kelas. Perlindungannya hanya ambang `--conf`.

## Kalibrasi diameter (sisi Garuda Rp100/200/500)

Dipakai bila kamera diam pada jarak tetap (15 cm). Kalibrasi berlaku untuk satu kamera dan satu posisi; bila kamera bergeser, ulangi.

- Web: tekan **Kalibrasi**, lalu foto satu koin Rp500 di lima posisi (tengah, atas, bawah, kiri, kanan).
- Aplikasi desktop: `python app_koin.py --imgsz 1280 --kalibrasi tengah.jpg atas.jpg bawah.jpg kiri.jpg kanan.jpg` (pakai `--imgsz 1280` juga saat membaca)
- Hasil tersimpan di `kalibrasi.json`. Untuk mematikan: hapus berkas itu (atau `--tanpa-diameter`).

Bila terkalibrasi, kotak "rp1000" yang tidak dibenarkan model kedua diperlakukan sebagai sisi Garuda (ukuran yang memutuskan).
Batasan: baru diuji pada 12 koin sisi Garuda (3 keping, satu sesi). Koin emisi lain (misal Rp500 kuning) di luar cakupan.
