# Data internet untuk Rp200 Jalak Bali dan Rp500 melati

Hanya dua koin ini yang kurang datanya. Foto internet tidak dipakai apa adanya: latar, cahaya, dan skala
disamakan dengan foto rekaman sendiri memakai `scripts/samakan_data_internet.py`.

## Sumber
Dataset Roboflow Universe "Coin Rupiah Detection" (chandras). Ambil kelas `coin_200_e2003` (Rp200 Jalak Bali)
dan `coin_500_e2003` (Rp500 melati). Kelas e2016 dan e1999 bukan koin Rp200/Rp500 Anda, jangan dipakai di sini.
Catatan lisensi: sebagian fotonya berwatermark situs lain (alamy, uCoin, allnumis). Sebut sumbernya di laporan
dan jangan menyebutnya data milik sendiri.

## Langkah
1. Unduh dataset format YOLOv8 dari halaman Universe (perlu login Roboflow), ekstrak.
2. Periksa gambar secara manual. Buang yang dicerminkan (tulisan terbalik), berwatermark besar, atau berisi dua koin
   dengan label salah.
3. Ukur diameter asli koin dengan jangka sorong, dan ukur lebar area yang terlihat kamera pada tinggi tetap (mm).
4. Jalankan:
   ```bash
   python scripts/samakan_data_internet.py --sumber internet/images --label internet/labels \
       --referensi dataset/asli_train --keluar dataset/internet_selaras \
       --kelas-sumber-id 0=rp200 1=rp500 --kelas-sumber coin_200_e2003=rp200 \
       --diameter-mm rp200=<ukuran> rp500=<ukuran> --mm-per-bingkai <lebar_mm> --jumlah 600
   ```
   `--kelas-sumber-id` memetakan nomor kelas di label sumber (lihat `data.yaml` unduhan). `--referensi` harus
   foto TRAIN sendiri (folder `images/` dan `labels/`).
5. Hasil masuk ke data latih saja. **Val dan test tetap foto sendiri.**

## Aturan
- Skala koin mengikuti diameter asli, sehingga petunjuk ukuran Rp200 vs Rp500 (sisi Garuda) tetap ada.
- Ukuran bingkai harus sama dengan saat merekam (tinggi kamera ±30 cm). Kalau berbeda, ukurannya salah.
