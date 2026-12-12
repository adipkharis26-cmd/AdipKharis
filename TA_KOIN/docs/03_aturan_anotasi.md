# Langkah 3 — Aturan anotasi (setelah semua foto terkumpul)

Alat: Roboflow (gratis) atau Label Studio / CVAT. Format ekspor: **YOLO** (satu file `.txt` per gambar).

## Kelas (urutan tetap, sama dengan `dataset/data.yaml`)

| ID | Nama kelas | Yang diberi label ini |
|---|---|---|
| 0 | `rp100`  | koin Rp100 sisi nominal (berangka 100), tahun berapa pun |
| 1 | `rp1000` | semua koin Rp1000, kedua sisi |
| 2 | `rp200`  | koin Rp200 sisi nominal (Jalak Bali + angka 200) |
| 3 | `rp500`  | koin Rp500 (kedua sisi pada emisi 2016) |
| 4 | `sisi_garuda` | sisi Garuda Rp100/200/500 emisi 2003 (tanpa angka nominal) |

Tahun **bukan kelas**; sudah tercatat di nama file dan `catatan_koin.csv`. Istilah sisi: lihat `09_istilah_sisi.md`. Sisi Garuda tidak dijumlahkan; aplikasi meminta koin dibalik.

## Aturan kotak (bounding box)

1. Satu kotak per keping, **mepet ke tepi lingkaran koin** (bayangan tidak ikut).
2. Koin terpotong tepi bingkai: diberi label hanya jika **≥ 70%** koin terlihat dan nominalnya masih bisa dikenali. Selain itu, ambil ulang fotonya.
3. Benda mirip (kancing, tutup botol, token) **tidak diberi label**. Foto negatif dibiarkan tanpa kotak (file label kosong).
4. Ragu nominalnya? Cek ID di nama file/`catatan_campuran.csv`. Jangan menebak.

## Pemeriksaan kualitas

- Cek acak 10% gambar per kelas setelah selesai, catat jumlah koreksi (untuk BAB III).
- Jumlah kotak per kelas harus kira-kira seimbang.
