# Penghitung Total Uang Logam Rupiah (real-time, YOLOv13)

Membaca kamera, mengenali tiap koin, lalu menampilkan **total rupiah**. Sisi Garuda (tanpa nominal) **tidak dijumlahkan**:
aplikasi menampilkan "BALIK koin". Koin dengan keyakinan rendah ditampilkan abu-abu ("ragu") dan tidak dijumlahkan.

## A. Pasang di laptop baru (sekali saja)

Perlu **Python 3.10 sampai 3.12** dan internet. Buka Command Prompt (Windows) di folder ini, lalu:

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

Unduh `best.pt` dari Google Drive (`TA_KOIN_Dataset/04_model/E3/train/weights/best.pt`),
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
- `--imgsz 960` sama dengan ukuran latih E3 (lebih akurat, lebih lambat). `--imgsz 640` lebih cepat. Pilih yang FPS-nya mulus di laptop Anda.
- `--device 0` memakai GPU NVIDIA bila ada. Bawaan `cpu`.
- `--conf 0.50` ambang koin dijumlahkan. Naikkan bila sering salah hitung, turunkan bila banyak koin tidak terhitung.
- `--log hasil.csv` mencatat total tiap detik (bahan BAB IV).

## D. HP sebagai kamera

Laptop dan HP harus **satu Wi-Fi**. Wi-Fi kampus kadang memblokir antarperangkat. Cadangannya: hotspot dari HP lain.

**IP Webcam (Android, mudah):** pasang aplikasi "IP Webcam" > **Start server** > catat alamat di layar (mis. `http://192.168.1.5:8080`). Pakai `--sumber http://192.168.1.5:8080/video`.
Buka alamat itu di browser laptop dulu: bila gambar muncul, berarti jaringan aman.

**DroidCam:** pasang aplikasinya di HP dan klien di laptop, sambungkan, lalu pakai `--sumber 1` (atau 2) sesuai nomor kamera yang muncul.

## E. Ukur kecepatan (untuk laporan)

```bash
python app_koin.py --video uji.mp4 --tanpa-jendela --imgsz 640
python app_koin.py --video uji.mp4 --tanpa-jendela --imgsz 960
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
- Maksimal 10 koin, tidak bertumpuk. Lebih dari itu panel menampilkan peringatan.
- Koin di luar data (asing, desain lama) bisa saja ditebak sebagai salah satu kelas. Perlindungannya hanya ambang `--conf`.
- Nilai ambang belum ditentukan berdasarkan uji. Itu bagian pengujian berikutnya.
