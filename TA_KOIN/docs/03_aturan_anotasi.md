# Langkah 3 — Aturan anotasi (setelah semua foto terkumpul)

Alat: Roboflow (gratis) atau Label Studio / CVAT. Format ekspor: **YOLO** (satu file `.txt` per gambar).

## Kelas (urutan tetap, sama dengan `dataset/data.yaml`)

| ID | Nama kelas | Yang diberi label ini |
|---|---|---|
| 0 | `rp100`  | semua koin Rp100, sisi angka maupun gambar, tahun berapa pun |
| 1 | `rp1000` | semua koin Rp1000 |
| 2 | `rp200`  | semua koin Rp200 |
| 3 | `rp500`  | semua koin Rp500 |

Sisi dan tahun **bukan kelas**. Keduanya sudah tercatat di nama file dan `catatan_koin.csv`, dan dipakai untuk analisis.

## Aturan kotak (bounding box)

1. Satu kotak per keping, **mepet ke tepi lingkaran koin** (bayangan tidak ikut).
2. Koin terpotong tepi bingkai: diberi label hanya jika **≥ 70%** koin terlihat dan nominalnya masih bisa dikenali. Selain itu, ambil ulang fotonya.
3. Benda mirip (kancing, tutup botol, token) **tidak diberi label**. Foto negatif dibiarkan tanpa kotak (file label kosong).
4. Ragu nominalnya? Cek ID di nama file/`catatan_campuran.csv`. Jangan menebak.

## Pemeriksaan kualitas

- Cek acak 10% gambar per kelas setelah selesai, catat jumlah koreksi (untuk BAB III).
- Jumlah kotak per kelas harus kira-kira seimbang.
