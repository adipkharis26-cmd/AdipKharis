# 01 — Rekomendasi Judul, Objek Penelitian, dan Dataset

## 1. Kriteria memilih topik (dipakai untuk menilai semua opsi)

| Kriteria | Mengapa penting |
|---|---|
| Objek bisa difoto sendiri dalam ≤ 3 minggu | Dataset wajib buatan sendiri |
| Manfaat nyata di bidang Teknik Informatika | Syarat A.3 |
| Objek kecil–sedang, 6–10 kelas | Cukup kompleks untuk analisis, cukup ringan untuk Colab gratis |
| Jarang dipakai mahasiswa lain | Syarat E.1 (judul & objek harus berbeda) |
| Ada kelas yang mirip satu sama lain | Membuat confusion matrix & pembahasan BAB IV lebih "berisi" |

## 2. Rekomendasi UTAMA

**Judul:** *Sistem Deteksi dan Inventarisasi Otomatis Komponen Perangkat Keras Komputer Menggunakan Algoritma YOLO26 Berbasis Aplikasi Web Streamlit*

**Masalah nyata:** Pencatatan inventaris komponen di laboratorium komputer kampus, ruang praktikum, dan toko servis umumnya masih manual (dihitung dan diketik satu per satu), lambat, dan rawan salah catat. Mahasiswa baru juga sering tidak bisa membedakan komponen (mis. SSD SATA vs HDD 2,5", RAM DDR laptop vs desktop).

**Sumber foto (gratis):** lab hardware/jaringan kampus, komputer bekas di rumah, toko servis/komputer (minta izin), teman.

### 2.1 Daftar kelas (FINAL — jangan ubah urutan setelah anotasi dimulai)

Urutan ID dibuat **alfabetis** dengan sengaja: Roboflow dan beberapa alat anotasi otomatis mengurutkan kelas secara alfabetis saat ekspor, sehingga dengan urutan ini ID tidak akan pernah tertukar.

| ID | Nama kelas (di `data.yaml`) | Termasuk | TIDAK termasuk |
|---|---|---|---|
| 0 | `cpu_cooler` | Heatsink + kipas prosesor (stock/aftermarket) | Kipas casing |
| 1 | `hdd` | Hard disk 3,5" dan 2,5" (piringan) | Casing/enclosure eksternal tertutup |
| 2 | `processor` | Chip CPU (Intel/AMD) tanpa pendingin, tampak atas/bawah | CPU yang masih tertutup cooler |
| 3 | `psu` | Power supply unit (kotak, kipas, kabel) | Adaptor charger laptop |
| 4 | `ram` | Modul RAM desktop (DIMM) & laptop (SO-DIMM), semua generasi DDR | Slot RAM kosong di motherboard |
| 5 | `ssd_m2` | SSD bentuk stik M.2 (NVMe maupun SATA M.2) | Kartu Wi-Fi M.2 (tidak dianotasi) |
| 6 | `ssd_sata` | SSD bentuk 2,5" (SATA) | SSD M.2 |
| 7 | `vga` | Kartu grafis (GPU) diskrit, lepas atau terpasang | Chip grafis onboard |

Pasangan "sulit" yang sengaja dimasukkan untuk analisis: `hdd` 2,5" vs `ssd_sata`; `ram` SO-DIMM vs `ssd_m2`.

### 2.2 Target jumlah data (angka minimum)

| Item | Minimum | Ideal |
|---|---|---|
| Objek fisik berbeda per kelas | 10 unit | 20 unit |
| Instance (kotak) per kelas | 200 | 350 |
| Total gambar | 1.200 | 2.000 |
| Gambar latar kosong (tanpa objek, *background*) | 5% dari total (±60) | 8% |
| Gambar berisi ≥ 2 kelas sekaligus | 25% dari total | 35% |

> Jika suatu kelas sulit didapat 10 unit fisik (mis. `vga`), boleh 6 unit tetapi variasikan sudut/latar/cahaya lebih banyak, dan **tuliskan keterbatasan ini di BAB I 1.3 Batasan Masalah.**

### 2.3 Pembagian 70/20/10 (aturan pasti)

- Pembagian dilakukan **per objek fisik**, bukan per gambar acak. Contoh: RAM unit `RAM-07` seluruh fotonya masuk satu split saja.
- Alasan: jika foto RAM yang sama ada di train dan test, nilai mAP test akan "terlalu bagus" (kebocoran data) dan melanggar ketentuan E.5.
- Skrip `scripts/split_dataset.py` melakukan ini otomatis berdasarkan kode objek di nama file (lihat `docs/02`).

## 3. Alternatif topik (jika topik utama sudah dipakai teman)

| Opsi | Judul ringkas | Kelas contoh | Catatan |
|---|---|---|---|
| B | Deteksi komponen elektronika praktikum (lab mikrokontroler) | resistor, kapasitor_elco, kapasitor_keramik, led, transistor, ic_dip, potensiometer, push_button | Objek kecil → pakai `imgsz=960`; lebih sulit, nilai analisis tinggi |
| C | Deteksi perangkat & konektor jaringan | konektor_rj45, kabel_utp, switch, router, access_point, patch_panel, sfp | Cocok untuk inventaris ruang server |
| D | Deteksi kerusakan papan sirkuit (PCB) buatan sendiri | short, open_circuit, missing_component, solder_bridge, burnt | Butuh PCB rusak; lebih sulit dikumpulkan |
| E | Deteksi port & konektor laptop untuk aksesibilitas | usb_a, usb_c, hdmi, rj45, audio_jack, sd_slot | Objek sangat kecil |

Struktur proyek, skrip, notebook, dan aplikasi tetap sama — cukup ganti daftar kelas di `dataset/data.yaml` dan `app/detector.py` (variabel `NAMA_TAMPILAN`).
