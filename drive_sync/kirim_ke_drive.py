"""Kirim video .mp4 dari semua branch repo ke satu folder Google Drive.

Zapier memantau folder itu ("New File in Folder") lalu mengunggah setiap file
baru ke YouTube. Nama file di Drive dipakai sebagai judul video, dan deskripsi
file Drive sebagai deskripsi video.

Video mana yang dikirim:
  - file .mp4 yang path-nya cocok dengan DRIVE_POLA (default: di dalam folder
    upload/, uploads/, releases/ atau rilis/)
  - video yang sama persis (blob git sama) di beberapa branch hanya dikirim sekali
  - video yang sudah tercatat di state (branch `drive-state`) dilewati

Metadata per video (opsional), dicari berurutan:
  1. <nama-video>.json di folder yang sama
  2. rilis.json di folder yang sama
  isi: {"judul": "...", "deskripsi": "...", "tags": ["a", "b"]}
  (kunci "title"/"description" juga diterima). Jika ada "cekFakta" dan nilainya
  bukan "lolos", video dilewati. Tanpa metadata, judul diambil dari nama file.

Mode (argumen pertama):
  lihat  : hanya menampilkan apa yang akan dikirim (tanpa Drive, tanpa state)
  kirim  : unggah ke Drive dan catat di state
  tandai : catat semua kandidat sebagai "sudah" TANPA mengunggah
           (untuk video yang sudah tayang di YouTube lewat cara lain)

Variabel lingkungan:
  DRIVE_TOKEN_JSON      token OAuth (hasil drive_sync/buat_token.py) - wajib untuk mode kirim
  DRIVE_FOLDER          nama folder di Drive (default "Rilis YouTube (Zapier)")
  DRIVE_FOLDER_PER_BRANCH  JSON {"regex branch": "nama folder"}, mis. satu folder (= satu Zap
                        = satu channel) per seri. Branch yang tidak cocok memakai DRIVE_FOLDER.
  DRIVE_POLA            regex path video (lihat POLA_DEFAULT)
  DRIVE_BRANCH_ABAIKAN  regex nama branch yang dilewati (default: kosong)
  DRIVE_BATAS           maksimal video dikirim per jalan (default 1)
  DRIVE_DESKRIPSI_DEFAULT  deskripsi bila tidak ada metadata (default "#Shorts")
  DRIVE_STATE_FILE      path file state (default data/drive-state/terkirim.json)
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

POLA_DEFAULT = r"(^|/)(upload|uploads|releases|rilis)/.*\.mp4$"
SCOPES = ["https://www.googleapis.com/auth/drive.file"]
FOLDER_MIME = "application/vnd.google-apps.folder"
JUDUL_MAKS = 100  # batas judul YouTube
DESKRIPSI_MAKS = 5000  # batas deskripsi YouTube


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def daftar_branch() -> list[str]:
    keluar = git("for-each-ref", "--format=%(refname:short)", "refs/remotes/origin")
    branch = []
    for baris in keluar.splitlines():
        nama = baris.removeprefix("origin/")
        if nama in ("HEAD", "origin") or baris == "origin":
            continue
        branch.append(nama)
    return sorted(branch)


def baca_blob(sha: str) -> bytes:
    return subprocess.run(["git", "cat-file", "blob", sha], check=True, capture_output=True).stdout


def urutan_alami(teks: str) -> list:
    return [int(b) if b.isdigit() else b.lower() for b in re.split(r"(\d+)", teks)]


def folder_untuk(branch: str) -> str:
    """Nama folder Drive untuk branch ini (DRIVE_FOLDER_PER_BRANCH: {"regex": "nama folder"})."""
    peta = os.environ.get("DRIVE_FOLDER_PER_BRANCH", "").strip()
    if peta:
        for pola, nama in json.loads(peta).items():
            if re.search(pola, branch):
                return nama
    return os.environ.get("DRIVE_FOLDER") or "Rilis YouTube (Zapier)"


def judul_dari_nama(path: str) -> str:
    stem = PurePosixPath(path).stem
    stem = re.sub(r"[-_](final|upload|render|v\d+)$", "", stem, flags=re.I)
    return re.sub(r"[-_]+", " ", stem).strip()


def muat_metadata(isi_tree: dict[str, str], path: str) -> dict:
    p = PurePosixPath(path)
    for kandidat in (str(p.with_suffix(".json")), str(p.parent / "rilis.json")):
        sha = isi_tree.get(kandidat)
        if not sha:
            continue
        try:
            data = json.loads(baca_blob(sha).decode("utf-8"))
        except (ValueError, subprocess.CalledProcessError) as e:
            print(f"  ! metadata {kandidat} tidak terbaca: {e}")
            continue
        if isinstance(data, dict):
            data["_sumber"] = kandidat
            return data
    return {}


def susun_paket(branch: str, path: str, sha: str, meta: dict) -> dict:
    judul = (meta.get("judul") or meta.get("title") or judul_dari_nama(path)).strip()
    deskripsi = (meta.get("deskripsi") or meta.get("description") or os.environ.get("DRIVE_DESKRIPSI_DEFAULT", "#Shorts")).strip()
    tags = meta.get("tags") or []
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",")]
    hashtag = " ".join("#" + re.sub(r"\s+", "", t.lstrip("#")) for t in tags if t and t.strip())
    if hashtag and hashtag not in deskripsi:
        deskripsi = f"{deskripsi}\n\n{hashtag}"
    return {
        "branch": branch,
        "folder": folder_untuk(branch),
        "path": path,
        "blob": sha,
        "judul": judul[:JUDUL_MAKS],
        "deskripsi": deskripsi[:DESKRIPSI_MAKS],
        "metadata": meta.get("_sumber", ""),
        "cekFakta": meta.get("cekFakta"),
    }


def cari_kandidat() -> list[dict]:
    pola = re.compile(os.environ.get("DRIVE_POLA") or POLA_DEFAULT, re.I)
    abaikan_teks = os.environ.get("DRIVE_BRANCH_ABAIKAN", "").strip()
    abaikan = re.compile(abaikan_teks) if abaikan_teks else None
    terlihat: set[str] = set()
    hasil = []
    for branch in daftar_branch():
        if abaikan and abaikan.search(branch):
            continue
        isi_tree: dict[str, str] = {}
        for baris in git("ls-tree", "-r", f"origin/{branch}").splitlines():
            info, path = baris.split("\t", 1)
            _mode, jenis, sha = info.split()
            if jenis == "blob":
                isi_tree[path] = sha
        for path in sorted(isi_tree, key=urutan_alami):
            sha = isi_tree[path]
            if not pola.search(path) or sha in terlihat:
                continue
            terlihat.add(sha)
            meta = muat_metadata(isi_tree, path)
            paket = susun_paket(branch, path, sha, meta)
            if paket["cekFakta"] is not None and paket["cekFakta"] != "lolos":
                print(f"  - lewati {branch}:{path} (cekFakta={paket['cekFakta']!r})")
                continue
            hasil.append(paket)
    return hasil


def muat_state(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"terkirim": {}}


def simpan_state(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def layanan_drive():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    mentah = os.environ.get("DRIVE_TOKEN_JSON", "").strip()
    if not mentah:
        sys.exit("DRIVE_TOKEN_JSON kosong. Buat token dengan drive_sync/buat_token.py lalu simpan sebagai secret.")
    cred = Credentials.from_authorized_user_info(json.loads(mentah), SCOPES)
    if not cred.valid:
        cred.refresh(Request())
    return build("drive", "v3", credentials=cred, cache_discovery=False)


def ambil_folder(drive, nama: str) -> str:
    q = f"name = '{nama.replace(chr(39), chr(92) + chr(39))}' and mimeType = '{FOLDER_MIME}' and trashed = false"
    ada = drive.files().list(q=q, fields="files(id)", pageSize=1).execute().get("files", [])
    if ada:
        return ada[0]["id"]
    baru = drive.files().create(body={"name": nama, "mimeType": FOLDER_MIME}, fields="id").execute()
    print(f"Folder Drive baru dibuat: {nama}")
    return baru["id"]


def sudah_di_drive(drive, folder_id: str, sha: str) -> str | None:
    q = f"'{folder_id}' in parents and appProperties has {{ key='blob' and value='{sha}' }} and trashed = false"
    ada = drive.files().list(q=q, fields="files(id)", pageSize=1).execute().get("files", [])
    return ada[0]["id"] if ada else None


def unggah(drive, folder_id: str, paket: dict) -> dict:
    from googleapiclient.http import MediaFileUpload

    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tmp:
        tmp.write(baca_blob(paket["blob"]))
        lokasi = tmp.name
    try:
        ukuran = os.path.getsize(lokasi) / 1_048_576
        print(f"  ↑ {ukuran:.1f} MB")
        body = {
            "name": paket["judul"],
            "description": paket["deskripsi"],
            "mimeType": "video/mp4",
            "parents": [folder_id],
            "appProperties": {"blob": paket["blob"], "branch": paket["branch"][:100]},
        }
        media = MediaFileUpload(lokasi, mimetype="video/mp4", resumable=True, chunksize=16 * 1_048_576)
        req = drive.files().create(body=body, media_body=media, fields="id,webViewLink")
        resp = None
        while resp is None:
            _status, resp = req.next_chunk()
        return resp
    finally:
        os.unlink(lokasi)


def main() -> None:
    mode = (sys.argv[1] if len(sys.argv) > 1 else "lihat").lower()
    if mode not in ("lihat", "kirim", "tandai"):
        sys.exit(f"Mode tidak dikenal: {mode} (pilih lihat / kirim / tandai)")
    batas = int(os.environ.get("DRIVE_BATAS") or "1")
    state_path = Path(os.environ.get("DRIVE_STATE_FILE", "data/drive-state/terkirim.json"))
    state = muat_state(state_path)
    terkirim = state.setdefault("terkirim", {})

    kandidat = cari_kandidat()
    antre = [p for p in kandidat if p["blob"] not in terkirim]
    print(f"Kandidat: {len(kandidat)} video, belum dikirim: {len(antre)}\n")

    if mode == "lihat":
        for i, p in enumerate(antre, 1):
            tanda = "→" if i <= batas else " "
            print(f"{tanda} [{p['branch']}] {p['path']}\n    folder: {p['folder']}\n    judul: {p['judul']}\n    metadata: {p['metadata'] or '(dari nama file)'}")
        print(f"\nJalan berikutnya akan mengirim {min(batas, len(antre))} video (tanda →).")
        return

    sekarang = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if mode == "tandai":
        for p in antre:
            terkirim[p["blob"]] = {"branch": p["branch"], "path": p["path"], "judul": p["judul"], "waktu": sekarang, "drive_id": None, "ditandai": True}
            print(f"✓ ditandai: [{p['branch']}] {p['path']}")
        simpan_state(state_path, state)
        return

    if not antre:
        print("Tidak ada video baru.")
        return
    drive = layanan_drive()
    folder_cache: dict[str, str] = {}
    for p in antre[:batas]:
        if p["folder"] not in folder_cache:
            folder_cache[p["folder"]] = ambil_folder(drive, p["folder"])
        folder_id = folder_cache[p["folder"]]
        print(f"• [{p['branch']}] {p['path']}  →  \"{p['judul']}\"")
        drive_id = sudah_di_drive(drive, folder_id, p["blob"])
        if drive_id:
            print("  sudah ada di Drive, hanya dicatat")
            link = f"https://drive.google.com/file/d/{drive_id}/view"
        else:
            resp = unggah(drive, folder_id, p)
            drive_id, link = resp["id"], resp.get("webViewLink", "")
        terkirim[p["blob"]] = {"branch": p["branch"], "path": p["path"], "judul": p["judul"], "waktu": sekarang, "drive_id": drive_id}
        simpan_state(state_path, state)  # simpan tiap video agar tidak dobel jika jalan berikutnya gagal
        print(f"  ✓ {link}")

    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write("### Dikirim ke Drive\n\n")
            for p in antre[:batas]:
                f.write(f"- **{p['judul']}** (`{p['branch']}`: `{p['path']}`)\n")
            f.write(f"\nSisa antre: {max(0, len(antre) - batas)}\n")


if __name__ == "__main__":
    main()
