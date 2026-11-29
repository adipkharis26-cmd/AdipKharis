"""Buat token Google Drive (sekali saja, dijalankan di PC/laptop Anda).

    pip install google-auth-oauthlib
    python drive_sync/buat_token.py path/ke/client_secret_xxx.json

Browser akan terbuka untuk login Gmail. Setelah selesai, isi JSON yang tercetak
disalin ke GitHub: Settings > Secrets and variables > Actions > New repository
secret, nama: DRIVE_TOKEN_JSON. Token juga disimpan ke data/drive_token.json
(sudah di .gitignore, JANGAN di-commit).

Izin yang diminta hanya `drive.file`: skrip hanya bisa melihat file/folder yang
dibuatnya sendiri, bukan isi Drive Anda yang lain.
"""

import sys
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/drive.file"]


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("Pakai: python drive_sync/buat_token.py client_secret.json")
    flow = InstalledAppFlow.from_client_secrets_file(sys.argv[1], SCOPES)
    cred = flow.run_local_server(port=0, access_type="offline", prompt="consent")
    if not cred.refresh_token:
        sys.exit("Tidak ada refresh_token. Ulangi; pastikan client bertipe 'Desktop app'.")
    teks = cred.to_json()
    keluar = Path("data/drive_token.json")
    keluar.parent.mkdir(parents=True, exist_ok=True)
    keluar.write_text(teks, encoding="utf-8")
    print("\n=== Salin semua teks di bawah ini ke secret DRIVE_TOKEN_JSON ===\n")
    print(teks)
    print(f"\n(tersimpan juga di {keluar})")


if __name__ == "__main__":
    main()
