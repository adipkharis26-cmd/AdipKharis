"""
Server web pembaca koin dengan info jarak kamera secara langsung (prototipe).

Jalankan dari folder TA_KOIN/web:
  ..\\..\\venv\\Scripts\\python.exe server.py
Lalu buka http://localhost:8000 di browser. (Kamera browser hanya jalan di localhost atau HTTPS.)

Alur satu gambar: detektor.py (YOLOv13 mencari koin) -> jarak.py (jarak kamera, diameter mm, nominal sisi Garuda) -> total.
Referensi kode ada di kepala berkas detektor.py dan jarak.py, dan di docs/11_referensi_dan_tanya_jawab.md.
"""
import argparse
import json
import math
import ssl
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

import cv2
import numpy as np

DIR_WEB = Path(__file__).resolve().parent
ROOT = DIR_WEB.parents[1]
sys.path.insert(0, str(DIR_WEB.parent / "app"))
import jarak as jk                         # noqa: E402
from detektor import Detektor              # noqa: E402

NILAI = {"rp100": 100, "rp200": 200, "rp500": 500, "rp1000": 1000}
BATAS_KOIN = 3                             # batasan masalah: 1 sampai 3 koin
SISI_MAKS = 1280                           # gambar diperkecil dulu supaya cepat
MAKS_BYTE = 15 * 1024 * 1024
CONF_HITUNG = 0.50
KUNCI = threading.Lock()                   # satu deteksi pada satu waktu
det = None


def rupiah(n):
    return "Rp" + f"{n:,}".replace(",", ".")


def _gambar(data: bytes):
    frame = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        raise ValueError("gambar tidak bisa dibaca")
    s = SISI_MAKS / max(frame.shape[:2])
    return cv2.resize(frame, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else frame


def _angka(q, nama, bawaan, kecil, besar):
    """Ambil angka dari alamat, tolak nilai yang tidak masuk akal."""
    if not q.get(nama):
        return bawaan
    v = float(q[nama][0])
    if not (math.isfinite(v) and kecil <= v <= besar):
        raise ValueError(f"nilai {nama} harus {kecil} sampai {besar}")
    return v


def baca(data: bytes, q: dict) -> dict:
    t0 = time.perf_counter()
    fokus = _angka(q, "fokus", jk.FOKUS_BAWAAN, 0.2, 5)
    kunci = _angka(q, "kunci", None, 20, 2000)
    frame = _gambar(data)
    with KUNCI:
        mentah = det(frame)
    koin, info = jk.baca(frame, mentah, fokus, kunci, CONF_HITUNG)
    total = sum(NILAI[d["nama"]] for d in koin if d["status"] == "hitung")
    bawah, atas = jk.jarak_ideal(fokus)
    j = info["jarak_mm"]
    return dict(
        total=total, total_teks=rupiah(total), lebar=frame.shape[1], tinggi=frame.shape[0],
        koin=[dict(nama=d["nama"], nominal=rupiah(NILAI[d["nama"]]) if d["nama"] in NILAI else "Sisi Garuda",
                   conf=round(d["conf"], 2), box=d["box"], status=d["status"], mm=d["mm"], alasan=d["alasan"]) for d in koin],
        ragu=sum(d["status"] == "ragu" for d in koin), melebihi_batas=len(koin) > BATAS_KOIN, batas=BATAS_KOIN,
        ideal_mm=[bawah, atas], posisi=None if j is None else "dekat" if j < 0.97 * bawah else "jauh" if j > 1.03 * atas else "pas",
        ms=round((time.perf_counter() - t0) * 1000), **info)


def kalibrasi(data: bytes, q: dict) -> dict:
    """Cari panjang fokus dari satu koin sisi angka yang jaraknya sudah diukur dengan penggaris."""
    cm = _angka(q, "cm", None, 5, 100)
    if cm is None:
        raise ValueError("isi jarak dalam cm")
    frame = _gambar(data)
    with KUNCI:
        mentah = det(frame)
    semua = [d for d in jk.ukur_semua(frame, mentah, CONF_HITUNG) if d["conf"] >= CONF_HITUNG]
    koin = [d for d in semua if d["piksel"]] or semua                  # benda yang tepinya bukan lingkaran diabaikan
    if len(koin) != 1:
        raise ValueError(f"harus terlihat tepat 1 koin Rp500 (terlihat {len(koin)})")
    d = koin[0]
    if not d["piksel"]:
        raise ValueError(d["alasan"] + ", ulangi")
    if d["nama"] not in jk.GARUDA:                                     # yang diminta Rp500, model kadang salah baca
        d["nama"] = "rp500"
    f = jk.cari_fokus(cm * 10, jk.asli(d), d["piksel"])
    if not 0.2 <= f <= 5:
        raise ValueError("hasil tidak masuk akal, cek lagi jarak yang diisi")
    return dict(fokus=f, koin=rupiah(NILAI[d["nama"]]))


class Handler(BaseHTTPRequestHandler):
    def _kirim(self, kode, tipe, isi: bytes):
        self.send_response(kode)
        self.send_header("Content-Type", tipe)
        self.send_header("Content-Length", str(len(isi)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(isi)

    def _json(self, kode, isi: dict):
        self._kirim(kode, "application/json", json.dumps(isi).encode())

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._kirim(200, "text/html; charset=utf-8", (DIR_WEB / "index.html").read_bytes())
        elif self.path == "/status":
            self._json(200, dict(ok=True, mesin=det.mesin, imgsz=det.imgsz, fokus_bawaan=jk.FOKUS_BAWAAN))
        else:
            self._kirim(404, "text/plain; charset=utf-8", b"tidak ditemukan")

    def do_POST(self):
        jalur, _, tanya = self.path.partition("?")
        fungsi = {"/baca": baca, "/kalibrasi": kalibrasi}.get(jalur)
        if not fungsi:
            return self._kirim(404, "text/plain; charset=utf-8", b"tidak ditemukan")
        try:
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= MAKS_BYTE:
                return self._json(413, dict(galat="ukuran gambar tidak valid"))
            self._json(200, fungsi(self.rfile.read(n), parse_qs(tanya)))
        except Exception as e:                                         # noqa: BLE001
            self._json(400, dict(galat=str(e)))

    def log_message(self, fmt, *args):
        if "/baca" not in str(args[0]):                                # pembacaan langsung terlalu ramai untuk dicatat
            print("[%s] %s" % (time.strftime("%H:%M:%S"), fmt % args))


class Server(ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], (ConnectionError, ssl.SSLError)):      # browser ditutup di tengah jalan: wajar
            super().handle_error(request, client_address)


def main():
    global det
    ap = argparse.ArgumentParser(description="Web pembaca koin dengan info jarak")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--host", default="127.0.0.1", help="bawaan hanya laptop ini. 0.0.0.0 = bisa diakses dari jaringan")
    ap.add_argument("--model", default=str(ROOT / "model_7020" / "E4.pt"), help="model 5 kelas (dengan kelas sisi_garuda)")
    ap.add_argument("--imgsz", type=int, default=960, help="640 lebih cepat tetapi lebih sering salah")
    ap.add_argument("--torch", action="store_true", help="jangan pakai OpenVINO")
    ap.add_argument("--cert", help="berkas sertifikat: aktifkan HTTPS (perlu agar kamera jalan di HP)")
    ap.add_argument("--key", help="kunci sertifikat")
    a = ap.parse_args()
    if not Path(a.model).exists():
        sys.exit(f"Model tidak ditemukan: {a.model}")
    det = Detektor(a.model, a.imgsz, pakai_ov=not a.torch)
    if "sisi_garuda" not in det.names.values():
        sys.exit("Model harus punya kelas sisi_garuda (5 kelas), misalnya model_7020/E4.pt.")
    print("Menyiapkan model (pertama kali bisa sampai satu menit)...", flush=True)
    for h, w in ((720, 1280), (1280, 720)):                            # mendatar dan tegak
        det(np.zeros((h, w, 3), np.uint8))
    srv = Server((a.host, a.port), Handler)
    skema = "http"
    if a.cert:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(a.cert, a.key)
        srv.socket = ctx.wrap_socket(srv.socket, server_side=True, do_handshake_on_connect=False)
        skema = "https"
    print(f"Mesin hitung: {det.mesin} | imgsz {det.imgsz}")
    print(f"Siap: {skema}://localhost:{a.port}   (Ctrl+C untuk berhenti)", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nBerhenti.")


if __name__ == "__main__":
    main()
