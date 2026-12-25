"""
Server web app pembaca koin (prototipe). Hanya pustaka standar Python + yang sudah ada di venv.

Jalankan dari folder TA_KOIN/web:
  ..\\..\\venv\\Scripts\\python.exe server.py
Lalu buka http://localhost:8000 di browser. (Kamera browser hanya jalan di localhost atau HTTPS.)

Pipeline sama dengan app/app_koin.py: model utama membaca koin, model kedua (4 kelas) menebak nominal
sisi Garuda, penanda skala 40 mm (bila terlihat) mengoreksi nominal dari diameter.
"""
import argparse
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import cv2
import numpy as np

DIR_WEB = Path(__file__).resolve().parent
ROOT = DIR_WEB.parents[1]
sys.path.insert(0, str(DIR_WEB.parent / "app"))
import app_koin as ak                      # noqa: E402

MAKS_BYTE = 15 * 1024 * 1024
KUNCI = threading.Lock()                   # satu inferensi pada satu waktu
pc = None


def muat_model(a):
    utama = a.model or next((str(p) for p in (ROOT / "model_7020" / "E4.pt", DIR_WEB.parent / "app" / "models" / "best.pt") if p.exists()), None)
    garuda = a.model_garuda or (str(ROOT / "E1" / "best.pt") if (ROOT / "E1" / "best.pt").exists() else None)
    if not utama:
        sys.exit("Model tidak ditemukan. Pakai --model <jalur .pt>.")
    if utama and "model_7020" not in utama and not a.model_garuda:
        garuda = None                      # model utama sudah 4 kelas: tidak perlu model kedua
    p = ak.Penghitung(utama, a.imgsz, a.conf, a.conf_min, a.iou, a.device)
    if garuda:
        from ultralytics import YOLO
        p.model_garuda = YOLO(garuda)
    print("Model utama :", utama, "| kelas", p.names)
    print("Model Garuda:", garuda or "(tidak dipakai)", "| imgsz", p.imgsz)
    return p


def baca(data: bytes) -> dict:
    frame = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        raise ValueError("gambar tidak bisa dibaca")
    h, w = frame.shape[:2]
    t0 = time.perf_counter()
    with KUNCI:
        det = pc.proses(frame)
    ms = (time.perf_counter() - t0) * 1000
    r = ak.ringkas(det)
    koin = []
    for d in det:
        nama = d["nama"]
        koin.append(dict(
            nama=nama, nominal=ak.rupiah(ak.NILAI[nama]) if nama in ak.NILAI else "BALIK koin",
            conf=round(d["conf"], 3), box=list(d["box"]), status=d["status"], d_mm=d.get("d_mm")))
    n = sum(r["jumlah"].values()) + r["ragu"]
    return dict(total=r["total"], total_teks=ak.rupiah(r["total"]), jumlah=r["jumlah"], ragu=r["ragu"],
                koin=koin, lebar=w, tinggi=h, ms=round(ms), skala_terbaca=any("d_mm" in k and k["d_mm"] for k in koin),
                melebihi_batas=n > ak.BATAS_KOIN, batas=ak.BATAS_KOIN)


class Handler(BaseHTTPRequestHandler):
    def _kirim(self, kode, tipe, isi: bytes):
        self.send_response(kode)
        self.send_header("Content-Type", tipe)
        self.send_header("Content-Length", str(len(isi)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(isi)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._kirim(200, "text/html; charset=utf-8", (DIR_WEB / "index.html").read_bytes())
        elif self.path == "/status":
            self._kirim(200, "application/json", json.dumps(dict(ok=True, kelas=list(pc.names.values()), imgsz=pc.imgsz)).encode())
        else:
            self._kirim(404, "text/plain; charset=utf-8", b"tidak ditemukan")

    def do_POST(self):
        if self.path != "/baca":
            return self._kirim(404, "text/plain; charset=utf-8", b"tidak ditemukan")
        try:
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= MAKS_BYTE:
                return self._kirim(413, "application/json", json.dumps(dict(galat="ukuran gambar tidak valid")).encode())
            self._kirim(200, "application/json", json.dumps(baca(self.rfile.read(n))).encode())
        except Exception as e:                                         # noqa: BLE001
            self._kirim(400, "application/json", json.dumps(dict(galat=str(e))).encode())

    def log_message(self, fmt, *args):
        print("[%s] %s" % (time.strftime("%H:%M:%S"), fmt % args))


def main():
    global pc
    ap = argparse.ArgumentParser(description="Web app pembaca koin (prototipe)")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--host", default="127.0.0.1", help="bawaan hanya laptop ini. 0.0.0.0 = bisa diakses dari jaringan")
    ap.add_argument("--model"); ap.add_argument("--model-garuda")
    ap.add_argument("--imgsz", type=int, default=1280)
    ap.add_argument("--conf", type=float, default=0.50); ap.add_argument("--conf-min", type=float, default=0.25)
    ap.add_argument("--iou", type=float, default=0.70); ap.add_argument("--device", default="cpu")
    a = ap.parse_args()
    pc = muat_model(a)
    pc.pakai_skala = pc.pakai_skala and ak.skala_mod is not None
    pc.proses(np.zeros((480, 640, 3), np.uint8))                       # pemanasan
    srv = ThreadingHTTPServer((a.host, a.port), Handler)
    print(f"Siap: http://localhost:{a.port}   (Ctrl+C untuk berhenti)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nBerhenti.")


if __name__ == "__main__":
    main()
