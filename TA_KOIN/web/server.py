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
from urllib.parse import parse_qs
from pathlib import Path

import cv2
import numpy as np

DIR_WEB = Path(__file__).resolve().parent
ROOT = DIR_WEB.parents[1]
sys.path.insert(0, str(DIR_WEB.parent / "app"))
import app_koin as ak                      # noqa: E402
import diameter as dm                      # noqa: E402

MAKS_BYTE = 15 * 1024 * 1024
KUNCI = threading.Lock()                   # satu inferensi pada satu waktu
pc = None
sampel_kal = {}                            # nomor posisi -> ukuran koin kalibrasi


def muat_model(a):
    utama = a.model or next((str(p) for p in (ROOT / "model_7020" / "E4.pt", DIR_WEB.parent / "app" / "models" / "best.pt") if p.exists()), None)
    garuda = a.model_garuda or (str(ROOT / "E1" / "best.pt") if (ROOT / "E1" / "best.pt").exists() else None)
    if not utama:
        sys.exit("Model tidak ditemukan. Pakai --model <jalur .pt>.")
    if utama and "model_7020" not in utama and not a.model_garuda:
        garuda = None                      # model utama sudah 4 kelas: tidak perlu model kedua
    p = ak.Penghitung(utama, a.imgsz, a.conf, a.conf_min, a.iou, a.device)
    p.samakan_jarak = True                 # web: jarak kamera bebas
    if garuda:
        from ultralytics import YOLO
        p.model_garuda = YOLO(garuda)
    print("Model utama :", utama, "| kelas", p.names)
    print("Model Garuda:", garuda or "(tidak dipakai)", "| imgsz", p.imgsz)
    return p


def _gambar(data: bytes):
    frame = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        raise ValueError("gambar tidak bisa dibaca")
    return frame


def kalibrasi(data: bytes, langkah: int) -> dict:
    """Terima satu foto Rp500 untuk posisi ke-`langkah`. Setelah posisi kelima, kalibrasi disimpan."""
    if not 0 <= langkah < len(dm.URUTAN):
        raise ValueError("langkah kalibrasi tidak valid")
    frame = _gambar(data)
    if langkah == 0:
        sampel_kal.clear()
    with KUNCI:
        lama, pc.kalibrasi = pc.kalibrasi, None
        try:
            det = [d for d in pc.proses(frame) if d["conf"] >= pc.conf_hitung]     # abaikan kotak lemah
        finally:
            pc.kalibrasi = lama
    if len(det) != 1:
        raise ValueError(f"harus ada tepat 1 koin Rp500 (terlihat {len(det)})")
    s = dm.sampel(frame, det[0]["box"])
    if s is None:
        raise ValueError("tepi koin tidak jelas: perbaiki cahaya lalu ambil lagi")
    sampel_kal[langkah] = s
    if langkah < len(dm.URUTAN) - 1:
        return dict(selesai=False)
    try:                                   # gagal di akhir: mulai lagi dari posisi pertama
        if len(sampel_kal) < len(dm.URUTAN):
            raise ValueError("data kalibrasi tidak lengkap (server sempat dimulai ulang)")
        kal = dm.hitung([sampel_kal[i] for i in range(len(dm.URUTAN))])
    except ValueError as e:
        sampel_kal.clear()
        return dict(galat=str(e), ulang=True)
    dm.simpan(kal)
    pc.kalibrasi = kal
    sampel_kal.clear()
    return dict(selesai=True, sisa_persen=kal["sisa_persen"])


def baca(data: bytes, pakai_diameter: bool = True, patokan: str | None = None, lingkaran: bool = False) -> dict:
    frame = _gambar(data)
    h, w = frame.shape[:2]
    t0 = time.perf_counter()
    kal_beda = bool(not patokan and pakai_diameter and pc.kalibrasi and abs((w / h) / pc.kalibrasi["aspek"] - 1) > 0.01)
    with KUNCI:
        lama = pc.kalibrasi
        if not pakai_diameter:            # berkas dari kamera lain: kalibrasi diameter tidak berlaku
            pc.kalibrasi = None
        pc.patokan = patokan if patokan in dm.RASIO else None
        pc.hanya_lingkaran = lingkaran
        try:
            det = pc.proses(frame)
            patokan_gagal, di_luar = pc.patokan_gagal, pc.di_luar
        finally:
            pc.kalibrasi, pc.patokan, pc.hanya_lingkaran = lama, None, False
    ms = (time.perf_counter() - t0) * 1000
    r = ak.ringkas(det)
    koin = []
    for d in det:
        nama = d["nama"]
        koin.append(dict(
            nama=nama, nominal=ak.rupiah(ak.NILAI[nama]) if nama in ak.NILAI else "BALIK koin",
            conf=round(d["conf"], 3), box=list(d["box"]), status=d["status"], d_mm=d.get("d_mm"),
            # sisi Garuda yang nominalnya tidak dipastikan lewat ukuran (kalibrasi, patokan, penanda)
            tebakan=bool(d.get("garuda") and d["status"] == "hitung" and "selisih_persen" not in d and not d.get("d_mm"))))
    n = sum(r["jumlah"].values()) + r["ragu"]
    return dict(total=r["total"], total_teks=ak.rupiah(r["total"]), jumlah=r["jumlah"], ragu=r["ragu"],
                koin=koin, lebar=w, tinggi=h, ms=round(ms), skala_terbaca=any("d_mm" in k and k["d_mm"] for k in koin),
                melebihi_batas=n > ak.BATAS_KOIN, batas=ak.BATAS_KOIN, kalibrasi_beda=kal_beda, di_luar=di_luar, patokan_gagal=patokan_gagal)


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
        elif self.path == "/pandu.js":
            self._kirim(200, "text/javascript; charset=utf-8", (DIR_WEB / "pandu.js").read_bytes())
        elif self.path == "/status":
            self._kirim(200, "application/json", json.dumps(dict(ok=True, kelas=list(pc.names.values()), imgsz=pc.imgsz, kalibrasi=bool(pc.kalibrasi))).encode())
        else:
            self._kirim(404, "text/plain; charset=utf-8", b"tidak ditemukan")

    def do_POST(self):
        jalur, _, tanya = self.path.partition("?")
        if jalur not in ("/baca", "/kalibrasi"):
            return self._kirim(404, "text/plain; charset=utf-8", b"tidak ditemukan")
        try:
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= MAKS_BYTE:
                return self._kirim(413, "application/json", json.dumps(dict(galat="ukuran gambar tidak valid")).encode())
            data = self.rfile.read(n)
            if jalur == "/kalibrasi":
                hasil = kalibrasi(data, int(tanya.partition("=")[2]))
            else:
                q = parse_qs(tanya)
                hasil = baca(data, q.get("diameter") != ["0"], q.get("patokan", [None])[0], q.get("lingkaran") == ["1"])
            self._kirim(200, "application/json", json.dumps(hasil).encode())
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
    pc.kalibrasi = dm.muat()
    print("Ukur diameter sisi Garuda:", "AKTIF" if pc.kalibrasi else "belum dikalibrasi (tombol Kalibrasi di web)")
    pc.proses(np.zeros((480, 640, 3), np.uint8))                       # pemanasan
    srv = ThreadingHTTPServer((a.host, a.port), Handler)
    print(f"Siap: http://localhost:{a.port}   (Ctrl+C untuk berhenti)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nBerhenti.")


if __name__ == "__main__":
    main()
