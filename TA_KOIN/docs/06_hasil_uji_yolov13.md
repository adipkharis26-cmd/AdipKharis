# Hasil uji teknis YOLOv13 (2026-12-10)

Diuji di sesi pengembangan (CPU, Python 3.13, NumPy 2.5.5, PyTorch dari PyPI). Ini uji teknis, **bukan hasil penelitian**:
dataset yang dipakai sintetis (lingkaran buatan) dan hanya untuk memastikan jalur kerja berfungsi.

| Uji | Hasil |
|---|---|
| Pasang repo iMoonLab/yolov13 dengan `pip install --no-deps -e .` | Berhasil. Paket `ultralytics` versi 8.3.63 |
| Muat arsitektur dari `yolov13.yaml` skala s, 4 kelas | Berhasil. 9,03 juta parameter |
| Forward pass 640 dan 960 piksel | Berhasil |
| Unduh `yolov13s.pt` dari halaman rilis | Berhasil (36,9 MB) |
| Muat bobot, prediksi gambar nyata | Berhasil (80 kelas COCO; terdeteksi "person") |
| Pindah bobot ke model 4 kelas | Berhasil (886 dari 898 item; sisanya kepala deteksi, normal) |
| Training dari nol, 2 epoch | Berhasil (loss turun dari 6,45 ke 5,06; mAP 0 karena terlalu singkat) |
| Training dari bobot pretrained, 4 kelas | **Gagal** tanpa perbaikan: `np.trapz` tidak ada di NumPy baru |
| Training dari bobot pretrained setelah tambal `np.trapz` | Berhasil (mAP50 0,533 pada data sintetis; hanya bukti jalur kerja) |

## Temuan penting

1. Flash Attention **tidak wajib**. Tanpa GPU kelas Ampere, kode memakai `scaled_dot_product_attention`.
2. `requirements.txt` repo mengunci `torch==2.2.2` dan Python 3.11. Tidak dipakai di uji ini.
3. Perbaikan NumPy diperlukan: ganti `np.trapz` menjadi `np.trapezoid` (lihat sel 5b di notebook Colab).
4. Pustaka mencoba mengirim data analitik. Matikan dengan `settings.update({'sync': False})`.
5. Lisensi AGPL-3.0 (file LICENSE di repo).

## Yang belum teruji

- Colab dengan GPU T4 (notebook `notebooks/Uji_Instalasi_YOLOv13_Colab.ipynb`).
- Kecepatan GPU dan FPS aplikasi.
- Kinerja di dataset koin sungguhan.
