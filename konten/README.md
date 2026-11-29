# Seri Shorts: Kisah Al-Qur'an (Animasi 3D)

Kit produksi Shorts kisah Al-Qur'an dengan gaya cerita mengikuti video referensi, kutipan ayat yang valid, dan animasi 3D kartun bertekstur.

| File | Isi |
|---|---|
| `01_riset_video_referensi.md` | Bedah video referensi (struktur, gaya, metadata, alasan berhasil) |
| `02_panduan_produksi.md` | Aturan sumber, gaya animasi 3D anti AI-slop, kebijakan YouTube, strategi anti view-stuck, checklist |
| `03_ide_seri.md` | Daftar episode berikutnya + rentang ayat yang sudah dicek |
| `episode_01_pemilik_kebun/naskah.md` | Naskah VO berlabel sumber, shot list, prompt visual, metadata upload |
| `episode_01_pemilik_kebun/ayat_QS68_17-33.md` | Teks Arab + terjemahan & Tafsir Kemenag (hasil tool) |
| `tools/ambil_ayat.py` | Pengambil ayat/terjemahan/tafsir Kemenag, sehingga ayat tidak pernah diketik manual |

Mulai episode baru:
```bash
mkdir konten/episode_02_dua_kebun
python konten/tools/ambil_ayat.py 18:32-44 --tafsir --out konten/episode_02_dua_kebun/ayat_QS18_32-44.md
```
| `episode_01_pemilik_kebun/preview/` | Frame 3D mentah (`A0x_*.jpg`) + mockup dengan kartu judul & subtitle (`mock_A0x.jpg`) |
