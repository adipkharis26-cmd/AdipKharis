# Istilah sisi koin (keputusan 2026-12-12)

Dipakai di seluruh dokumen dan laporan. Istilah "depan" dan "belakang" tidak dipakai, karena
pembagiannya menurut Bank Indonesia berbeda antar emisi dan belum diverifikasi ke sumber resminya.

| Istilah | Arti |
|---|---|
| **Sisi nominal** | Sisi yang memuat angka nominal (100, 200, 500, atau 1000). Kode berkas `_A` |
| **Sisi Garuda** | Sisi Rp100, Rp200, dan Rp500 emisi 2003 yang memuat Garuda Pancasila, tulisan BANK INDONESIA, dan tahun, tanpa angka nominal. Kode berkas `_G` |
| **Sisi lain** | Sisi non-nominal pada koin yang bukan Rp100/200/500 2003: gambar tokoh (emisi 2016) atau angklung (Rp1000 emisi 2010). Kode berkas `_G` |

Kode berkas: `_A` = sisi nominal, `_G` = sisi non-nominal (sisi Garuda atau sisi lain). Pegangan di lapangan: ada angka nominalnya atau tidak.

| Jenis koin | `_A` sisi nominal | `_G` |
|---|---|---|
| Rp100 kakatua, Rp200 Jalak Bali, Rp500 melati (2003) | gambar hewan atau bunga + angka | **sisi Garuda** |
| Rp500 dan Rp1000 emisi 2016 | angka + tahun 2016 | sisi lain (tokoh) |
| Rp1000 emisi 2010 | Garuda kecil + angka 1000 | sisi lain (angklung) |

Label anotasi: hanya `_G` dari Rp100/200/500 2003 yang diberi kelas `sisi_garuda`. Semua sisi lain diberi kelas nominalnya.
