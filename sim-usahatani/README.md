# Catat Tuai — SIM Keuangan Usaha Tani, Lahan Tegal Miring

Proyek UAS Sistem Informasi Manajemen.

**Judul:**
Perancangan Sistem Informasi Manajemen Keuangan Usaha Tani Padi, Jagung, dan Pisang Berbasis Web Responsif
(Studi Kasus: Lahan Tegal Miring, Desa Sidomulyo, Kabupaten Batang)

**Penulis:** Adip Kharis Sofan (20124501) — Teknik Informatika, Universitas Selamat Sri Kendal

## Struktur folder

| Folder | Isi |
|---|---|
| `laporan/` | Draf per bab laporan (Markdown) dan daftar referensi |
| `acuan-sinkron.md` | Satu-satunya acuan nama, menu, alur, dan istilah (web, diagram, Figma, BAB IV) |
| `diagram/` | File diagram `.drawio`: `01` prototyping, `02` use case Admin dan Pemilik Kebun, `03-activity-diagram.drawio` (13 activity diagram dalam satu berkas; Masuk digambar untuk kedua aktor) |
| `assets/` | Gambar laporan: `act-01`…`act-13` (activity), `ui-01`…`ui-11` (tampilan web) |
| `web/` | Purwarupa web responsif (Flask + SQLite) — lihat `web/README.md` |

## Progres

- [x] Tahap 1 — Judul, batasan masalah, metode
- [x] Tahap 2 — Referensi jurnal 2021–2026 (terverifikasi DOI)
- [x] Tahap 3 — BAB I Pendahuluan (draf v3 ringkas, ada [isi nanti])
- [x] Audit celah proyek (`laporan/03-audit-celah.md`)
- [x] Tahap 4 — BAB II Landasan Teori (draf v1)
- [x] Tahap 5 — BAB III Metodologi (draf v1, gambar 3.1 + lampiran pedoman wawancara)
- [x] Tahap 6 — BAB IV Perancangan: 4.1 use case, 4.2 activity (5 dibahas, 8 di Lampiran 2), 4.3 antarmuka (11 gambar dari web)
- [x] Tahap 7 — Implementasi web responsif *Catat Tuai* (`web/`, Flask + SQLite, 38 tes lulus)
- [ ] **Sekarang: kumpulkan data dari bapak** (`output/Lembar_Pengumpulan_Data_Bapak.docx`) sebelum mengubah kode web
- [x] **Desain ulang Catat Tuai** (palet F "Sawah Pagi", gaya aplikasi bank): menu Beranda · Laporan · (+) Catat · Riwayat · Akun, untung musim ini seperti saldo, Riwayat seperti mutasi rekening, Panen & Jual sekaligus, Bagikan laporan PDF/WhatsApp
- [x] **Ubah/Hapus catatan** selesai (menu Riwayat → ketuk catatan)
- [x] **Sinkronisasi** web, use case, activity, Figma, dan BAB IV mengikuti `acuan-sinkron.md`
- [ ] Setelah data: sederhanakan hitungan Catat Biaya (3 kantong), ganti istilah ke bahasa petani (`laporan/11-cara-hitung-dan-istilah-petani.md`)
- [x] BAB V Penutup (draf v1, ada [isi nanti] untuk hasil uji coba)
- [ ] Tahap 8 — finalisasi .docx (isi semua [isi nanti] dan [cek], periksa daftar pustaka)

## Pindah ke laptop lain

```bash
git clone https://github.com/adipkharis26-cmd/AdipKharis.git
```

```bash
cd AdipKharis
git checkout claude/charming-cannon-5xh7nt
```

Lalu buka folder `sim-usahatani` di VS Code atau Antigravity.

## Membuat ulang file Word

```bash
pip install python-docx
```

```bash
python sim-usahatani/tools/build_docx.py
```

## Diagram (draw.io / diagrams.net)

Diagram disimpan sebagai file `.drawio` di folder `diagram/` (activity diagram digabung dalam satu berkas), jadi tersimpan di repo dan ikut tersinkron.

**Cara A — di browser (app.diagrams.net):**
1. Buka https://app.diagrams.net → pilih **GitHub** sebagai penyimpanan → izinkan akses akun GitHub.
2. **Open Existing Diagram** → repo `AdipKharis` → branch `claude/charming-cannon-5xh7nt` → folder `sim-usahatani/diagram/`.
3. Setiap **Save** di diagrams.net langsung menjadi commit di repo.

**Cara B — di VS Code / Antigravity:** pasang ekstensi **Draw.io Integration** (`hediet.vscode-drawio`), lalu klik file `.drawio` untuk mengedit langsung.

**Ekspor gambar untuk laporan:** File → Export as → PNG, *zoom* 250%, *border* 20, simpan ke `sim-usahatani/assets/` dengan nama yang sama (misal `02-use-case-admin.png`), lalu jalankan `python sim-usahatani/tools/build_docx.py`.

**Membuat ulang semua gambar dengan skrip:**
- Diagram: `python tools/make_drawio.py --force --png-dir <folder>` lalu ekspor tiap `.drawio` dengan `tools/export_drawio.js` (butuh `DRAWIO_WEBAPP`).
- Tangkapan layar BAB IV: jalankan web dengan basis data baru, lalu `node tools/tangkap_layar.js http://localhost:5077 assets`.
- Pratinjau diagram tanpa draw.io: `python tools/render_referensi.py` (hasil di `diagram/referensi/`).
