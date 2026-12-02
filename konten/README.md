# Seri Shorts: Kisah Al-Qur'an (Animasi 3D)

Kit produksi Shorts kisah Al-Qur'an dengan gaya cerita mengikuti video referensi, kutipan ayat yang valid, dan animasi 3D kartun bertekstur.

| File | Isi |
|---|---|
| `01_riset_video_referensi.md` | Bedah video referensi (struktur, gaya, metadata, alasan berhasil) |
| `02_panduan_produksi.md` | Aturan sumber, gaya animasi 3D anti AI-slop, kebijakan YouTube, strategi anti view-stuck, checklist |
| `03_ide_seri.md` | Daftar episode berikutnya + rentang ayat yang sudah dicek |
| `04_registri_anti_berulang.md` | Registri latar/shot/palet/sound per episode, supaya tidak ada yang berulang |
| `episode_01_pemilik_kebun/naskah_v5.md` | **Naskah final Ep01**: 2 kartu ayat (68:20, 68:24) dibacakan karaoke, alur mengalir, penutup relate Indonesia |
| `episode_01_pemilik_kebun/naskah_v6.md` | **Naskah final Ep01 (dipakai render)**: dipangkas ke ±1:46 |
| `episode_01_pemilik_kebun/metadata_upload.md` | Judul A/B, deskripsi + catatan akurasi + sumber, tag, komentar pin |
| `animasi/ep01.html` + `ep01_render.js` + `vo_ep01.py` + `sfx_ep01.py` | Scene penuh Ep01 (29 shot), render/QA, VO sekali-render, SFX |
| `episode_02_dua_kebun/` | Ep02 (QS 18:32–44): `naskah.md`, `ayat_QS18_32-44.md`, `metadata_upload.md` |
| `animasi/ep02.html` + `vo_ep02.py` + `sfx_ep02.py` | Scene, VO sekali-render, dan SFX Ep02 (render: `EP=ep02 node ep01_render.js ...`) |
| `05_riset_strategi_retensi.md` | Riset algoritma Shorts, diagnosis data Ep01, strategi hook/panjang/ritme + rencana uji |
| `episode_03_qarun/` | Ep03 (QS 28:76–82): `naskah.md`, `ayat_QS28_76-82.md`, `UPLOAD_episode_03.txt` |
| `animasi/ep03.html` + `vo_ep03.py` + `sfx_ep03.py` | Scene, VO, SFX Ep03 (render: `EP=ep03 node ep01_render.js ...`; mix: `mix_audio.py`) |
| `PROMPT_SESI_BERIKUTNYA.md` | Prompt siap-tempel untuk sesi baru: render full Ep01 + lanjut Ep02 |
| `animasi/` | Mesin animasi 3D toon + tokoh boneka 2D + SFX (lihat README di dalamnya) |
| `episode_01_pemilik_kebun/naskah.md` | Naskah VO berlabel sumber, shot list, prompt visual, metadata upload |
| `episode_01_pemilik_kebun/ayat_QS68_17-33.md` | Teks Arab + terjemahan & Tafsir Kemenag (hasil tool) |
| `episode_01_pemilik_kebun/preview/` | Frame 3D mentah (`A0x_*.jpg`) + mockup dengan kartu judul & subtitle (`mock_A0x.jpg`) |
| `tools/ambil_ayat.py` | Pengambil ayat/terjemahan/tafsir Kemenag, sehingga ayat tidak pernah diketik manual |

Mulai episode baru:
```bash
mkdir konten/episode_02_dua_kebun
python konten/tools/ambil_ayat.py 18:32-44 --tafsir --out konten/episode_02_dua_kebun/ayat_QS18_32-44.md
```
