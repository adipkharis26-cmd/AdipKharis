# Panduan pasang aplikasi di laptop presentasi (Windows)

Folder tujuan: **`C:\S5 UNISS\App UAS YO Koin`** (hanya berisi aplikasi, tanpa laporan dan notebook)
Alamat ini berisi spasi, jadi selalu tulis di dalam tanda kutip `"..."` di terminal.

Prasyarat (sudah dicek): Python 3.12.10 dan Git 2.56. Terminal yang dipakai: **Command Prompt (cmd)** di VS Code, bukan PowerShell.

## Perintah untuk agent di VS Code (salin semua)

```
Tolong pasang aplikasi Python ini di laptop Windows saya. Kerjakan langkah demi langkah dan
tunjukkan hasil setiap perintah. Python 3.12.10 dan Git sudah terpasang.
Pakai terminal Command Prompt (cmd), bukan PowerShell.
Folder tujuan berisi spasi: "C:\S5 UNISS\App UAS YO Koin". Selalu tulis alamat dalam tanda kutip.

1. Masuk ke folder tujuan (folder ini sudah ada dan masih kosong). Semua langkah berikutnya dikerjakan di folder ini:
   cd /d "C:\S5 UNISS\App UAS YO Koin"
   dan buka folder itu di VS Code.
2. Unduh HANYA dua file aplikasi (jangan clone seluruh repositori), lalu buat folder models:
   curl -L -o app_koin.py https://raw.githubusercontent.com/adipkharis26-cmd/AdipKharis/claude/jolly-wozniak-b2qj60/TA_KOIN/app/app_koin.py
   curl -L -o requirements.txt https://raw.githubusercontent.com/adipkharis26-cmd/AdipKharis/claude/jolly-wozniak-b2qj60/TA_KOIN/app/requirements.txt
   curl -L -o skala.py https://raw.githubusercontent.com/adipkharis26-cmd/AdipKharis/claude/jolly-wozniak-b2qj60/TA_KOIN/app/skala.py
   curl -L -o marka_skala.png https://raw.githubusercontent.com/adipkharis26-cmd/AdipKharis/claude/jolly-wozniak-b2qj60/TA_KOIN/app/marka_skala.png
   mkdir models
   Pastikan kedua file berisi kode Python/teks, bukan halaman error "404".
3. Di folder ini, buat dan aktifkan virtual environment:
   python -m venv venv
   venv\Scripts\activate
4. Masih di folder ini (venv aktif), jalankan:
   git clone --depth 1 https://github.com/iMoonLab/yolov13 yolov13
   pip install -r requirements.txt
   pip install --no-deps -e yolov13
5. Di file yolov13\ultralytics\utils\metrics.py, ganti setiap "np.trapz(" menjadi
   "(getattr(np, 'trapezoid', None) or np.trapz)(" supaya cocok dengan NumPy versi baru.
6. Cek pemasangan:
   python -c "import ultralytics; print(ultralytics.__version__, ultralytics.__file__)"
   Hasil harus versi 8.3.63 dan jalurnya berada di dalam folder yolov13.

ATURAN PENTING:
- JANGAN menjalankan "pip install ultralytics" (itu YOLO resmi, bukan YOLOv13).
- JANGAN menjalankan "pip install -r yolov13/requirements.txt" (mengunci torch 2.2.2 dan merusak pemasangan).
- Jangan mengubah file lain selain metrics.py di langkah 5.
- Kalau ada error, berhenti dan tunjukkan pesan error lengkapnya.
```

## Bagian yang dikerjakan sendiri: pasang model

1. Buka drive.google.com, lalu buka folder **TA_KOIN_Dataset > 04_model_4kelas > E1 > train > weights**.
   (Bukan `04_model` atau `04_model_7020`. Itu model lama.)
2. Klik kanan **best.pt** > **Download**. Ukurannya sekitar 20 MB.
3. Salin `best.pt` dari folder Downloads ke:
   `C:\S5 UNISS\App UAS YO Koin\models\`
4. Pastikan namanya persis `best.pt` (bukan `best (1).pt`).

## Menjalankan aplikasi (setiap kali dipakai)

Di terminal Command Prompt VS Code:

```
cd /d "C:\S5 UNISS\App UAS YO Koin"
venv\Scripts\activate
python app_koin.py
```

Tombol di jendela aplikasi: **Q** keluar, **S** simpan tangkapan layar, **SPASI** bekukan atau lanjut.
