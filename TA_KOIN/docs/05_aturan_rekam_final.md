# Aturan rekam final (usulan, 2026-12-10)

| Hal | Aturan |
|---|---|
| Jumlah koin | 27 koin (Rp100: 5, Rp200: 2 menjadi minimal 5, Rp500: 10, Rp1000: 10) |
| Video per koin | 2: sisi nominal (`_A`) dan sisi Garuda (`_G`) |
| Durasi video | 45 sampai 60 detik |
| Alas | kertas HVS putih |
| Cahaya | lampu putih terang, tanpa bayangan HP |
| Kamera | HP mendatar, tegak lurus ke bawah, sekitar 15 cm |
| Zoom | sebagian besar video tanpa zoom; sebagian kecil zoom atau satu koin penuh layar |
| Gerakan | tengah, kiri, kanan, atas, bawah, lalu putar 360 derajat pelan |
| Hindari | gerak cepat, jari menutupi koin, bayangan HP, koin terpotong |
| Penyimpanan | satu folder satu video: `01_video_mentah/R100-01_A/VID_....mp4` |
| Foto dari video | `python scripts/video_ke_foto.py --video-folder video/ --jumlah 8` (8 foto per video, tersebar rata) |
| Total foto | sekitar 430 (27 koin x 2 sisi x 8) |
| Urutan | rekam R100-01_A dan R100-01_G dulu sebagai percobaan, periksa hasilnya, baru rekam yang lain |
| Setelah itu | video campuran (3 sampai 10 koin dalam satu bingkai, satu kelompok split), lalu anotasi |

Angka 45 sampai 60 detik, persentase zoom, dan 8 foto per video adalah usulan, belum diuji pada video koin sungguhan.
