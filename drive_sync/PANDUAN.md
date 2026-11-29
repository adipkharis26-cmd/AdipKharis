# Branch → Google Drive → Zapier → YouTube

```
semua branch (file .mp4 di folder upload/, uploads/, releases/, rilis/)
   │  GitHub Actions "Kirim ke Drive (Zapier)", tiap 4 jam, 1 video per jalan
   ▼
Google Drive: folder "Rilis YouTube (Zapier)"
   nama file = judul video, deskripsi file = deskripsi video
   │  Zapier: Google Drive "New File in Folder"
   ▼
YouTube "Upload Video"
```

- Video yang sama di beberapa branch dikirim **sekali saja**.
- Video yang sudah dikirim dicatat di branch `drive-state` (`terkirim.json`), jadi tidak dikirim ulang walaupun file di Drive Anda hapus.
- Laju posting diatur dari sini: jadwal 4 jam × 1 video = maksimal 6 video per hari. Ubah lewat variabel `DRIVE_BATAS` atau baris `cron` di workflow.

## Judul, deskripsi, tag

Taruh file JSON di folder yang sama dengan videonya, bernama `<nama-video>.json` atau `rilis.json`:

```json
{
  "judul": "Kusaka: Operasi Traktir Nadia #Shorts",
  "deskripsi": "Nadia ditraktir... atau dijebak?",
  "tags": ["kusaka", "animasi", "shorts"]
}
```

- Tag ditambahkan ke akhir deskripsi sebagai `#hashtag`.
- Tanpa JSON, judul diambil dari nama file (`Kusaka-Eps01-Operasi-Traktir-Nadia.mp4` → `Kusaka Eps01 Operasi Traktir Nadia`) dan deskripsinya `#Shorts`.
- Jika JSON berisi `"cekFakta"` dengan nilai selain `"lolos"`, video tidak dikirim.

## Setup (sekali)

### 1. Google Cloud: izin Drive
Bisa memakai proyek Google Cloud yang sudah ada untuk YouTube.
1. *APIs & Services → Library* → aktifkan **Google Drive API**.
2. *OAuth consent screen*: pastikan statusnya **In production** (tombol *Publish app*). Dalam mode *Testing*, token mati tiap 7 hari.
3. *Credentials → Create credentials → OAuth client ID → Desktop app* → unduh JSON-nya.

### 2. Buat token (di PC Anda)
```bash
pip install google-auth-oauthlib
python drive_sync/buat_token.py client_secret_xxx.json
```
Login dengan Gmail Anda. Peringatan "aplikasi belum diverifikasi" wajar: klik *Advanced → Go to ...*. Skrip hanya meminta izin `drive.file`, artinya hanya bisa melihat file yang dibuatnya sendiri.

Salin JSON yang tercetak ke GitHub: **Settings → Secrets and variables → Actions → Secrets → New repository secret**, nama `DRIVE_TOKEN_JSON`.

### 3. Gabungkan workflow ke `main`
Jadwal GitHub hanya berjalan dari branch default. Gabungkan (merge) branch yang berisi `.github/workflows/kirim-ke-drive.yml` dan folder `drive_sync/` ke `main`.

### 4. Uji tanpa mengirim
Tab **Actions → Kirim ke Drive (Zapier) → Run workflow**, mode `lihat`. Di log terlihat semua video yang akan dikirim beserta judulnya. Tanda → menandai video yang akan dikirim pada jalan berikutnya.

- Ada video yang **sudah tayang** di YouTube? Jalankan sekali dengan mode `tandai`. Semua video yang ada saat itu dianggap sudah terkirim, jadi hanya video baru yang dikirim.
- Ada branch yang tidak boleh ikut? Isi variabel `DRIVE_BRANCH_ABAIKAN` (regex), misalnya `^(black-clover|claude/)`.

### 5. Kirim satu video ke Drive
Jalankan workflow dengan mode `kirim`. Folder **Rilis YouTube (Zapier)** akan muncul di Google Drive Anda berisi satu video. Video ini nanti dipakai sebagai contoh saat membuat Zap.

### 6. Buat Zap di zapier.com
1. **Create → Zap**.
2. **Trigger**: app *Google Drive*, event **New File in Folder**. Hubungkan Gmail yang sama. Drive: *My Google Drive*, Folder: `Rilis YouTube (Zapier)`. Klik *Test trigger*; video dari langkah 5 akan muncul.
3. **Action**: app *YouTube*, event **Upload Video**. Hubungkan akun channel tujuan, lalu isi kolomnya:
   - *Video*: pilih kolom **File** dari langkah Google Drive
   - *Title*: kolom **Title / Name** dari Google Drive
   - *Description*: kolom **Description** dari Google Drive
   - *Privacy Status*: `Public` (atau `Private` dulu untuk uji)

   Nama kolom di Zapier bisa sedikit berbeda; pilih yang isinya judul, deskripsi, dan file video.
4. *Test step* untuk mengunggah video contoh, lalu cek di YouTube Studio. Setelah itu **Publish** Zap.

### 7. Nyalakan jadwal otomatis
GitHub: **Settings → Secrets and variables → Actions → Variables → New repository variable**, nama `DRIVE_AKTIF`, nilai `1`. Sebelum variabel ini ada, jadwal hanya menjalankan mode `lihat`, jadi aman.

## Variabel opsional (Settings → Variables)

| Nama | Isi | Default |
|---|---|---|
| `DRIVE_AKTIF` | `1` = jadwal benar-benar mengirim | kosong (hanya `lihat`) |
| `DRIVE_BATAS` | jumlah video per jalan | `1` |
| `DRIVE_FOLDER` | nama folder di Drive | `Rilis YouTube (Zapier)` |
| `DRIVE_FOLDER_PER_BRANCH` | JSON `{"regex branch": "nama folder"}`, satu folder per seri/channel | kosong |
| `DRIVE_BRANCH_ABAIKAN` | regex branch yang dilewati | kosong |
| `DRIVE_POLA` | regex path video | `(^\|/)(upload\|uploads\|releases\|rilis)/.*\.mp4$` |
| `DRIVE_DESKRIPSI_DEFAULT` | deskripsi tanpa metadata | `#Shorts` |

**Beberapa channel:** satu Zap mengunggah ke satu channel. Untuk dua seri di dua channel, isi `DRIVE_FOLDER_PER_BRANCH`, misalnya
`{"^ccr-5483b159": "Kusaka (Zapier)", "quibble|global-shorts": "Quibble (Zapier)"}`,
lalu buat satu Zap per folder.

## Batasan yang perlu diketahui

- **Zapier gratis** memeriksa Drive secara berkala (bukan instan) dan jatah task per bulannya terbatas. Satu video yang diunggah memakai satu task. Cek angka terbaru di halaman harga Zapier.
- **Kuota Drive gratis 15 GB.** Hapus video lama di folder sesekali. Video itu tidak akan dikirim ulang.
- **File di atas 100 MB** tidak bisa disimpan di branch GitHub biasa. Itu batas GitHub, bukan batas sistem ini.
