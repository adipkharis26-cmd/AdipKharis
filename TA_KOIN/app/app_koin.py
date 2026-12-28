"""
Penghitung total uang logam Rupiah secara real-time (TA Koin, YOLOv13).

Contoh:
  python app_koin.py                                   # webcam laptop (kamera 0)
  python app_koin.py --sumber 1                        # webcam lain (kamera 1, misal DroidCam)
  python app_koin.py --sumber http://192.168.1.5:8080/video   # HP lewat aplikasi IP Webcam
  python app_koin.py --video uji.mp4                   # file video
  python app_koin.py --gambar foto.jpg                 # satu foto (mode cadangan)

Tombol di jendela:  Q = keluar   S = simpan screenshot   SPASI = bekukan / lanjut
"""
from __future__ import annotations

import argparse
import csv
import sys
import threading
import statistics
import time
from collections import Counter, deque
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np

try:                                   # penanda skala (opsional): lihat skala.py
    import skala as skala_mod
except ImportError:
    skala_mod = None

import diameter as diameter_mod       # nominal sisi Garuda dari diameter (jarak kamera tetap)

DIR_APP = Path(__file__).resolve().parent

# Nilai rupiah per kelas. Model 4 kelas: sisi Garuda ikut dikenali sebagai nominalnya,
# sehingga semua koin langsung dijumlahkan tanpa perlu dibalik.
FRAKSI_LATIH = 0.11        # diameter koin / sisi panjang foto pada data latih (diukur dari foto uji)
NILAI = {"rp100": 100, "rp200": 200, "rp500": 500, "rp1000": 1000}
WARNA = {  # BGR
    "rp100": (60, 180, 75), "rp200": (255, 144, 30), "rp500": (0, 165, 255), "rp1000": (200, 60, 200),
    "ragu": (150, 150, 150),
}
BATAS_KOIN = 3  # batasan masalah: 1 sampai 3 koin dalam satu bingkai


def rupiah(n: int) -> str:
    return "Rp" + f"{n:,}".replace(",", ".")


# ------------------------------------------------------------------------------ pembaca kamera
class Pembaca:
    """Membaca frame di thread terpisah agar selalu memakai frame TERBARU (penting untuk kamera jaringan)."""

    GAGAL_MAKS = 60  # 60 kali gagal baca berturut-turut (beberapa detik) baru dianggap putus

    def __init__(self, sumber):
        self.cap = cv2.VideoCapture(sumber)
        if not self.cap.isOpened() and isinstance(sumber, int) and sys.platform.startswith("win"):
            self.cap = cv2.VideoCapture(sumber, cv2.CAP_DSHOW)   # cadangan untuk webcam di Windows
        if not self.cap.isOpened():
            raise RuntimeError(f"Sumber video tidak bisa dibuka: {sumber!r}")
        self.frame, self.ok, self.berhenti, self.nomor = None, True, False, 0
        self.kunci = threading.Lock()
        self.t = threading.Thread(target=self._loop, daemon=True)
        self.t.start()

    def _loop(self):
        gagal = 0
        while not self.berhenti:
            ok, f = self.cap.read()
            if ok:
                gagal = 0
                with self.kunci:
                    self.frame, self.nomor = f, self.nomor + 1
                continue
            gagal += 1                         # satu frame gagal (umum di kamera Wi-Fi): coba lagi dulu
            if gagal >= self.GAGAL_MAKS:
                with self.kunci:
                    self.ok = False
                break
            time.sleep(0.05)

    def baca(self):
        """Mengembalikan (ok, frame, nomor_frame)."""
        with self.kunci:
            return self.ok, (None if self.frame is None else self.frame.copy()), self.nomor

    def tutup(self):
        self.berhenti = True
        self.t.join(timeout=1)
        self.cap.release()


# ------------------------------------------------------------------------------ inti: deteksi dan hitung
class Penghitung:
    def __init__(self, model_path: str, imgsz: int | None, conf_hitung: float, conf_min: float, iou: float, device: str):
        from ultralytics import YOLO
        self.model = YOLO(model_path)
        if not imgsz:                         # pakai ukuran saat model dilatih (E1/E2/E4 = 640, E3 = 960)
            try:
                imgsz = int(self.model.ckpt["train_args"]["imgsz"])
            except (AttributeError, KeyError, TypeError, ValueError):
                imgsz = 640
        self.imgsz, self.iou, self.device = imgsz, iou, device
        self.conf_hitung, self.conf_min = conf_hitung, min(conf_min, conf_hitung)
        self.names = self.model.names
        tak_dikenal = [n for n in self.names.values() if n not in NILAI and n != "sisi_garuda"]
        if tak_dikenal:
            print(f"PERINGATAN: kelas model {tak_dikenal} tidak ada di tabel nilai; tidak akan dihitung.")
        self.ms_inferensi = deque(maxlen=60)
        self.panas = False
        self.pakai_skala = skala_mod is not None      # koreksi ukuran bila penanda skala terlihat di foto
        self.marka_mm = skala_mod.MARKA_MM if skala_mod else 40.0
        self.ref = None                               # diameter asli per kelas (mm); None = bawaan skala.py
        self.model_garuda = None                      # model 4 kelas untuk menebak nominal sisi Garuda
        self.kalibrasi = None                         # hasil kalibrasi diameter (lihat diameter.py)
        self.patokan = None                           # "rp100"/"rp200"/"rp500": ukur dari koin patokan di foto yang sama
        self.patokan_gagal = False                    # ada sisi Garuda tetapi koin patokan tidak terbaca
        self.hanya_lingkaran = False                  # web: abaikan benda di luar lingkaran panduan
        self.di_luar = 0                              # banyaknya benda yang diabaikan pada gambar terakhir
        self.samakan_jarak = False                    # baca koin yang terlalu jauh/dekat (lihat _samakan_jarak)

    def _kotak_kasar(self, frame, imgsz):
        """Deteksi awal untuk mencari letak dan ukuran koin: daftar (conf, box) yang bentuknya mendekati bulat."""
        r = self.model.predict(frame, imgsz=imgsz, conf=self.conf_min, iou=self.iou,
                               device=self.device, verbose=False, agnostic_nms=True)[0]
        hasil = []
        for b in r.boxes:
            x1, y1, x2, y2 = b.xyxy[0].tolist()
            if max(x2 - x1, y2 - y1) <= 1.35 * max(1, min(x2 - x1, y2 - y1)):
                hasil.append((float(b.conf), (x1, y1, x2, y2)))
        return hasil

    def _samakan_jarak(self, frame):
        """Model dilatih pada satu jarak: diameter koin sekitar FRAKSI_LATIH dari sisi panjang foto. Bila koin di foto
        jauh lebih kecil atau besar, potong/beri tepi di sekitar koin supaya ukurannya kembali seperti data latih.

        Kembalikan (gambar untuk dibaca, x0, y0); koordinat di frame asli = koordinat di gambar itu + (x0, y0).
        """
        H, W = frame.shape[:2]

        def sisi(b):
            return max(b[2] - b[0], b[3] - b[1])

        kotak = self._kotak_kasar(frame, self.imgsz)
        yakin = [sisi(b) for c, b in kotak if c >= self.conf_hitung]
        if yakin and 0.09 <= statistics.median(yakin) / max(W, H) <= 0.135:
            return frame, 0, 0                              # jarak sudah seperti data latih
        for ukuran in (448, 2240):                          # 448 untuk koin dekat, 2240 untuk koin jauh
            kotak += self._kotak_kasar(frame, ukuran)
        if not kotak:
            return frame, 0, 0
        conf_acuan, acuan = max(kotak)
        d = sisi(acuan)
        pakai = [b for c, b in kotak if c >= max(self.conf_min, 0.5 * conf_acuan) and 0.7 * d <= sisi(b) <= 1.4 * d]
        x1, y1 = min(b[0] for b in pakai), min(b[1] for b in pakai)
        x2, y2 = max(b[2] for b in pakai), max(b[3] for b in pakai)
        L = int(max(d / FRAKSI_LATIH, (x2 - x1) * 1.25, (y2 - y1) * 1.25))
        x0, y0 = int((x1 + x2) / 2 - L / 2), int((y1 + y2) / 2 - L / 2)
        tepi = np.concatenate([frame[0], frame[-1], frame[:, 0], frame[:, -1]])
        kanvas = np.full((L, L, 3), np.median(tepi, axis=0).astype(np.uint8), np.uint8)
        ax, ay, bx, by = max(0, x0), max(0, y0), min(W, x0 + L), min(H, y0 + L)
        kanvas[ay - y0:by - y0, ax - x0:bx - x0] = frame[ay:by, ax:bx]
        return kanvas, x0, y0

    def proses(self, frame):
        t0 = time.perf_counter()
        gambar, x0, y0 = self._samakan_jarak(frame) if self.samakan_jarak else (frame, 0, 0)
        r = self.model.predict(gambar, imgsz=self.imgsz, conf=self.conf_min, iou=self.iou,
                               device=self.device, verbose=False,
                               agnostic_nms=True)[0]   # satu kotak = satu koin, jadi kotak kelas berbeda yang bertumpuk digabung
        if self.panas:
            self.ms_inferensi.append((time.perf_counter() - t0) * 1000)
        self.panas = True                     # panggilan pertama = pemanasan, tidak ikut rata-rata
        deteksi = []
        for b in r.boxes:
            nama = self.names[int(b.cls)]
            c = float(b.conf)
            x1, y1, x2, y2 = (int(v) for v in b.xyxy[0].tolist())
            panjang = max(x2 - x1, y2 - y1) / max(1, min(x2 - x1, y2 - y1))
            if panjang > 2.0 or (c < self.conf_hitung and panjang > 1.6):
                continue                   # kotak memanjang: bukan koin (koin itu bulat)
            if c < self.conf_hitung:
                status = "ragu"            # terlihat tapi keyakinan rendah: tidak dijumlahkan
            elif nama in NILAI:
                status = "hitung"
            else:
                status = "ragu"
            deteksi.append(dict(nama=nama, conf=c, box=(x1, y1, x2, y2), status=status,
                                garuda=nama == "sisi_garuda", conf_deteksi=c))
        cek = ("sisi_garuda", "rp1000") if self.kalibrasi or self.patokan else ("sisi_garuda",)
        if self.model_garuda and any(d["nama"] in cek for d in deteksi):
            self._baca_garuda(gambar, deteksi)
        if gambar is not frame:                             # kembalikan kotak ke koordinat foto asli
            H, W = frame.shape[:2]
            for d in deteksi:
                x1, y1, x2, y2 = d["box"]
                d["box"] = (max(0, x1 + x0), max(0, y1 + y0), min(W, x2 + x0), min(H, y2 + y0))
        self.di_luar = 0
        if self.hanya_lingkaran:
            H, W = frame.shape[:2]
            dalam = [d for d in deteksi if not _di_luar_lingkaran(d["box"], W, H)]
            self.di_luar, deteksi = len(deteksi) - len(dalam), dalam
        if self.pakai_skala and deteksi:
            skala_mod.koreksi(deteksi, frame, self.ref, self.marka_mm)       # gabung peluang model dengan ukuran koin
            for d in deteksi:
                if d["nama"] in NILAI:
                    d["status"] = "hitung" if d["conf"] >= self.conf_hitung else "ragu"
        kal, self.patokan_gagal = self.kalibrasi, False
        if self.patokan:                              # koin patokan menggantikan kalibrasi jarak tetap
            # Patokan salah baca: bila hanya SATU koin sisi angka di foto, itu pasti patokan yang disebut pengguna.
            angka = [d for d in deteksi if not d.get("garuda")]
            if len(angka) == 1 and len(deteksi) > 1 and angka[0]["nama"] not in (self.patokan, "rp1000"):
                angka[0].update(nama=self.patokan, status="hitung" if angka[0]["conf_deteksi"] >= self.conf_hitung else "ragu")
            kal = diameter_mod.dari_patokan(frame, deteksi, self.patokan)
            if kal is None:                           # tanpa patokan nominal sisi Garuda tidak boleh ditebak
                for d in deteksi:
                    if d.get("garuda"):
                        d.update(nama="sisi_garuda", conf=d["conf_deteksi"], status="ragu")
                        self.patokan_gagal = True
        if kal:                                       # diameter yang memutuskan nominal sisi Garuda
            diameter_mod.terapkan(kal, frame, deteksi, self.conf_hitung)
        return deteksi

    def _baca_garuda(self, frame, deteksi):
        """Kotak 'sisi_garuda' dari model utama diberi nominal dari model kedua (kotak yang paling berimpit)."""
        r = self.model_garuda.predict(frame, imgsz=self.imgsz, conf=self.conf_min, iou=self.iou,
                                      device=self.device, verbose=False, agnostic_nms=True)[0]
        kandidat = [(self.model_garuda.names[int(b.cls)], float(b.conf), b.xyxy[0].tolist()) for b in r.boxes]
        for d in deteksi:
            if d["nama"] == "rp1000" and (self.kalibrasi or self.patokan):
                # model kedua tidak sependapat bahwa ini Rp1000: perlakukan sebagai sisi Garuda, ukuran yang memutuskan
                lain = [(c, n) for n, c, box in kandidat if _iou(d["box"], box) >= 0.5]
                if lain and max(lain)[1] != "rp1000":
                    d.update(nama="sisi_garuda", garuda=True, status="ragu")
                continue
            if d["nama"] != "sisi_garuda":
                continue
            cocok = [(c, n) for n, c, box in kandidat if n in NILAI and _iou(d["box"], box) >= 0.5]
            if cocok:
                c, n = max(cocok)
                d.update(nama=n, conf=c, status="hitung" if c >= self.conf_hitung else "ragu")


def _di_luar_lingkaran(box, W, H) -> bool:
    """True bila benda sama sekali tidak menyentuh lingkaran panduan web (tengah gambar, jari-jari 0,45 sisi pendek)."""
    x1, y1, x2, y2 = box
    r = max(x2 - x1, y2 - y1) / 2
    return ((x1 + x2 - W) ** 2 + (y1 + y2 - H) ** 2) ** 0.5 / 2 - r > 0.45 * min(W, H)


def _iou(a, b) -> float:
    lebar = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    tinggi = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    irisan = lebar * tinggi
    gabung = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - irisan
    return irisan / gabung if gabung > 0 else 0.0


def ringkas(deteksi) -> dict:
    jumlah = Counter(d["nama"] for d in deteksi if d["status"] == "hitung")
    return dict(
        jumlah=dict(jumlah),
        total=sum(NILAI[k] * n for k, n in jumlah.items()),
        ragu=sum(d["status"] == "ragu" for d in deteksi),
    )


def baca_kunci(f_kunci) -> dict:
    """Baca kunci jawaban nama_file,total_benar. Menerima pemisah ',' atau ';' (Excel berbahasa Indonesia)
    dan total yang ditulis '3000', '3.000', atau 'Rp3.000'."""
    with open(f_kunci, newline="", encoding="utf-8-sig") as f:
        teks = f.read()
    baris = [b for b in teks.splitlines() if b.strip()]
    if not baris:
        raise ValueError(f"{f_kunci} kosong. Isi baris pertama: nama_file,total_benar")
    pemisah = ";" if baris[0].count(";") > baris[0].count(",") else ","
    kunci = {}
    for i, b in enumerate(csv.reader(baris, delimiter=pemisah)):
        if i == 0 and b and b[0].strip().lower() == "nama_file":
            continue                                    # baris judul
        if len(b) < 2 or not b[0].strip():
            continue
        angka = "".join(ch for ch in b[1] if ch.isdigit())
        if not angka:
            raise ValueError(f"{f_kunci} baris {i + 1}: total '{b[1]}' bukan angka")
        kunci[b[0].strip()] = int(angka)
    return kunci


class Penghalus:
    """Hasil per frame bisa berkedip. Tampilkan nilai tengah (median) dari N frame terakhir."""

    def __init__(self, n: int):
        self.riwayat = deque(maxlen=max(1, n))

    def tambah(self, r: dict) -> dict:
        self.riwayat.append(r)
        if len(self.riwayat) == 1:
            return r
        kelas = set().union(*(x["jumlah"] for x in self.riwayat))
        jumlah = {k: int(np.median([x["jumlah"].get(k, 0) for x in self.riwayat])) for k in kelas}
        jumlah = {k: v for k, v in jumlah.items() if v > 0}
        return dict(
            jumlah=jumlah, total=sum(NILAI[k] * v for k, v in jumlah.items()),
            ragu=int(np.median([x["ragu"] for x in self.riwayat])),
        )


# ------------------------------------------------------------------------------ tampilan
def gambar_hasil(frame, deteksi, r: dict, fps: float | None, ms: float | None):
    out = frame.copy()
    H, W = out.shape[:2]
    tebal = max(2, W // 400)
    skala = max(0.5, W / 1400)
    for d in deteksi:
        x1, y1, x2, y2 = d["box"]
        warna = WARNA["ragu"] if d["status"] == "ragu" else WARNA.get(d["nama"], (255, 255, 255))
        cv2.rectangle(out, (x1, y1), (x2, y2), warna, tebal)
        if d["nama"] == "sisi_garuda":
            teks = f"BALIK koin (sisi Garuda) {d['conf']:.2f}"
        elif d["status"] == "ragu":
            teks = f"ragu {d['nama']} {d['conf']:.2f}"
        else:
            teks = f"{rupiah(NILAI[d['nama']])} {d['conf']:.2f}"
        if "d_mm" in d:
            teks += f" {d['d_mm']:.0f}mm"
        (tw, th), _ = cv2.getTextSize(teks, cv2.FONT_HERSHEY_SIMPLEX, skala, tebal)
        cv2.rectangle(out, (x1, max(0, y1 - th - 8)), (x1 + tw + 6, y1), warna, -1)
        cv2.putText(out, teks, (x1 + 3, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, skala, (0, 0, 0), tebal)

    # panel ringkasan di sisi kanan (tidak menutupi koin)
    baris = [f"TOTAL  {rupiah(r['total'])}"]
    baris += [f"{rupiah(NILAI[k])} x {n}" for k, n in sorted(r["jumlah"].items(), key=lambda x: NILAI[x[0]])]
    if r["ragu"]:
        baris.append(f"{r['ragu']} koin: tidak yakin")
    n_koin = sum(r["jumlah"].values()) + r["ragu"]
    if n_koin > BATAS_KOIN:
        baris.append(f"> {BATAS_KOIN} koin: di luar cakupan")
    if any("d_mm" in d for d in deteksi):
        baris.append("skala: penanda terbaca")
    if fps is not None:
        baris.append(f"{fps:.1f} FPS" + (f" ({ms:.0f} ms)" if ms else ""))
    pw = max(320, int(W * 0.30))
    panel = np.full((H, pw, 3), 25, np.uint8)
    sk = pw / 380.0
    tb = max(1, int(round(sk * 2)))
    lh = int(46 * sk)
    for i, b in enumerate(baris):
        besar = i == 0
        cv2.putText(panel, b, (int(14 * sk), int(14 * sk) + lh * (i + 1)), cv2.FONT_HERSHEY_SIMPLEX,
                    sk * (0.95 if besar else 0.7), (0, 255, 255) if besar else (255, 255, 255), tb)
    out = np.hstack([out, panel])
    return out


# ------------------------------------------------------------------------------ program utama
def cari_model(arg: str | None) -> str:
    if arg:
        return arg
    for p in (DIR_APP / "models" / "best.pt", DIR_APP.parents[1] / "model_7020" / "E4.pt"):
        if p.exists():
            return str(p)
    sys.exit("Model tidak ditemukan. Salin best.pt hasil latih ke folder app/models/ atau pakai --model <jalur>.")


def uji_folder(pc, folder, f_kunci, folder_hasil):
    """Proses semua foto di folder. Bila ada kunci jawaban, hitung berapa foto yang totalnya tepat."""
    if not folder.is_dir():
        sys.exit(f"Folder tidak ditemukan: {folder}")
    foto = sorted(p for p in folder.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".bmp", ".webp"))
    if not foto:
        sys.exit(f"Tidak ada foto di {folder}")
    kunci = {}
    if f_kunci:
        try:
            kunci = baca_kunci(f_kunci)
        except (OSError, ValueError) as e:
            sys.exit(f"Kunci jawaban tidak bisa dibaca: {e}")
        nama_foto = {p.name for p in foto}
        hilang = [k for k in kunci if k not in nama_foto]
        if hilang:
            print("PERINGATAN: nama di kunci tidak ada di folder (cek ejaan/ekstensi):", ", ".join(hilang))
    keluar_dir = folder_hasil / f"uji_{folder.name}"
    keluar_dir.mkdir(parents=True, exist_ok=True)
    baris, tepat, dinilai = [], 0, 0
    for i, p in enumerate(foto):
        frame = cv2.imread(str(p))
        if frame is None:
            print("Lewati (tidak bisa dibaca):", p.name); continue
        if i == 0:
            pc.proses(frame)  # pemanasan
        det = pc.proses(frame)
        r = ringkas(det)
        cv2.imwrite(str(keluar_dir / f"hasil_{p.stem}.jpg"), gambar_hasil(frame, det, r, None, None))
        benar = kunci.get(p.name)
        cocok = "" if benar is None else ("YA" if benar == r["total"] else "TIDAK")
        if benar is not None:
            dinilai += 1; tepat += benar == r["total"]
        baris.append({"nama_file": p.name, "total_aplikasi": r["total"], "total_benar": "" if benar is None else benar,
                      "tepat": cocok, "rincian": " ".join(f"{k}={v}" for k, v in r["jumlah"].items()),
                      "ragu": r["ragu"]})
        print(f"{p.name:40s} aplikasi {rupiah(r['total']):>9s}" + (f"  benar {rupiah(benar):>9s}  {cocok}" if benar is not None else ""))
    if not baris:
        sys.exit("Tidak ada foto yang bisa dibaca.")
    with open(keluar_dir / "rekap.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(baris[0])); w.writeheader(); w.writerows(baris)
    if dinilai:
        print(f"\nTotal tepat: {tepat} dari {dinilai} foto ({100 * tepat / dinilai:.0f}%)")
    print("Gambar hasil dan rekap.csv disimpan di", keluar_dir)


def main():
    ap = argparse.ArgumentParser(description="Penghitung total uang logam Rupiah (YOLOv13)")
    ap.add_argument("--sumber", default="0", help="nomor kamera (0,1,..) atau alamat video/jaringan. Bawaan: 0")
    ap.add_argument("--video", help="jalankan pada file video")
    ap.add_argument("--gambar", help="jalankan pada satu foto lalu simpan hasilnya")
    ap.add_argument("--folder", help="jalankan pada semua foto di satu folder (uji untuk laporan)")
    ap.add_argument("--kunci", help="CSV kunci jawaban untuk --folder: kolom nama_file,total_benar")
    ap.add_argument("--model", help="jalur file .pt (bawaan: app/models/best.pt)")
    ap.add_argument("--model-garuda", help="model 4 kelas untuk menebak nominal koin yang terbaca sisi_garuda oleh --model")
    ap.add_argument("--imgsz", type=int, default=None, help="ukuran input; bawaan = ukuran saat model dilatih (sesuai model yang dipakai)")
    ap.add_argument("--conf", type=float, default=0.50, help="keyakinan minimum agar koin DIJUMLAHKAN (bawaan 0,50)")
    ap.add_argument("--conf-min", type=float, default=0.25, help="keyakinan minimum agar koin DITAMPILKAN sebagai 'ragu'")
    ap.add_argument("--iou", type=float, default=0.70)
    ap.add_argument("--halus", type=int, default=5, help="jumlah frame untuk perataan hasil (1 = mati)")
    ap.add_argument("--device", default="cpu", help="cpu, 0 (GPU pertama), atau mps")
    ap.add_argument("--tanpa-jendela", action="store_true", help="tanpa tampilan (untuk mengukur FPS)")
    ap.add_argument("--maks-frame", type=int, default=0, help="berhenti setelah N frame (0 = tanpa batas)")
    ap.add_argument("--log", help="simpan total per detik ke file CSV")
    ap.add_argument("--tanpa-skala", action="store_true", help="matikan koreksi ukuran dari penanda skala")
    ap.add_argument("--marka-mm", type=float, default=40.0, help="sisi kotak hitam penanda skala hasil cetak, mm (bawaan 40)")
    ap.add_argument("--kalibrasi", nargs=5, metavar=("TENGAH", "ATAS", "BAWAH", "KIRI", "KANAN"),
                    help="buat kalibrasi diameter dari 5 foto satu koin Rp500, lalu keluar")
    ap.add_argument("--tanpa-diameter", action="store_true", help="abaikan kalibrasi diameter")
    ap.add_argument("--diameter", default="", help="diameter asli koin dalam mm, misal rp100=23,rp200=25,rp500=27 (UKUR SENDIRI)")
    a = ap.parse_args()

    if not 0 < a.conf_min <= a.conf <= 1:
        sys.exit("Nilai --conf-min harus lebih kecil atau sama dengan --conf, dan keduanya antara 0 dan 1.")

    jalur_model = cari_model(a.model)
    if not a.model_garuda and "model_7020" in jalur_model:      # bawaan repo: model 5 kelas + model Garuda 4 kelas
        e1 = DIR_APP.parents[1] / "E1" / "best.pt"
        a.model_garuda = str(e1) if e1.exists() else None
    if not a.imgsz and "model_7020" in jalur_model:
        a.imgsz = 1280                    # sama dengan web; pada 640 banyak sisi Garuda salah baca
    pc = Penghitung(jalur_model, a.imgsz, a.conf, a.conf_min, a.iou, a.device)
    print("Model dimuat. Kelas:", pc.names, "| imgsz", pc.imgsz)
    if a.model_garuda:
        from ultralytics import YOLO
        pc.model_garuda = YOLO(a.model_garuda)
        print("Sisi Garuda dibaca dengan model kedua:", a.model_garuda)
    if a.kalibrasi:
        sampel = []
        for f in a.kalibrasi:
            frame = cv2.imread(f)
            if frame is None:
                sys.exit(f"Foto tidak bisa dibaca: {f}")
            det = [d for d in pc.proses(frame) if d["conf"] >= pc.conf_hitung]     # abaikan kotak lemah
            s = diameter_mod.sampel(frame, det[0]["box"]) if len(det) == 1 else None
            if s is None:
                sys.exit(f"{f}: harus berisi tepat satu koin yang tepinya jelas (terdeteksi {len(det)})")
            sampel.append(s)
        try:
            kal = diameter_mod.hitung(sampel)
        except ValueError as e:
            sys.exit(f"Kalibrasi gagal: {e}")
        diameter_mod.simpan(kal)
        print(f"Kalibrasi tersimpan di {diameter_mod.FILE_KALIBRASI} (sisa {kal['sisa_persen']}%)")
        return
    if not a.tanpa_diameter:
        pc.kalibrasi = diameter_mod.muat()
    print("Ukur diameter sisi Garuda:", "AKTIF" if pc.kalibrasi else "belum dikalibrasi")
    pc.pakai_skala = pc.pakai_skala and not a.tanpa_skala
    pc.marka_mm = a.marka_mm
    if a.diameter:
        pc.ref = {k: float(v) for k, v in (x.split("=") for x in a.diameter.split(","))}
    print("Koreksi ukuran dari penanda skala:", "AKTIF" if pc.pakai_skala else "mati",
          "(berlaku hanya bila penanda `marka_skala.png` terlihat di foto)" if pc.pakai_skala else "")
    folder_hasil = DIR_APP / "hasil"
    folder_hasil.mkdir(exist_ok=True)

    # ---- mode folder: semua foto, dibandingkan dengan kunci jawaban bila ada
    if a.folder:
        uji_folder(pc, Path(a.folder), a.kunci, folder_hasil)
        return

    # ---- mode foto
    if a.gambar:
        if not Path(a.gambar).is_file():
            sys.exit(f"Foto tidak ditemukan: {a.gambar}\nPastikan nama file persis sama (cek ekstensi .jpg/.jpeg) "
                     f"dan file ada di folder: {Path.cwd()}")
        frame = cv2.imread(a.gambar)
        if frame is None:
            sys.exit(f"Foto tidak bisa dibaca: {a.gambar}")
        pc.proses(frame)  # pemanasan
        det = pc.proses(frame)
        r = ringkas(det)
        keluar = folder_hasil / f"hasil_{Path(a.gambar).stem}.jpg"
        cv2.imwrite(str(keluar), gambar_hasil(frame, det, r, None, None))
        print(f"Total {rupiah(r['total'])}  rincian {r['jumlah']}  ragu {r['ragu']}")
        print("Disimpan:", keluar)
        return

    # ---- mode kamera / video
    sumber = a.video or (int(a.sumber) if a.sumber.isdigit() else a.sumber)
    if not a.video and isinstance(sumber, str) and Path(sumber).is_file():
        a.video = sumber                     # jalur file diberikan lewat --sumber: perlakukan sebagai video
    if a.video:
        cap = cv2.VideoCapture(a.video)
        if not cap.isOpened():
            sys.exit(f"Video tidak bisa dibuka: {a.video}")
        nomor_video = [0]

        def baca():                          # file: baca berurutan, jangan lewati frame
            ok, f = cap.read()
            nomor_video[0] += 1
            return ok, f, nomor_video[0]
        tutup = cap.release
    else:
        try:
            pb = Pembaca(sumber)
        except RuntimeError as e:
            sys.exit(f"{e}\nPeriksa: kamera terpasang, tidak dipakai aplikasi lain, atau alamat HP benar (satu Wi-Fi).")
        baca = pb.baca
        tutup = pb.tutup

    halus = Penghalus(a.halus)
    log, f_log = None, None
    if a.log:
        f_log = open(a.log, "w", newline="", encoding="utf-8")
        log = csv.writer(f_log)
        log.writerow(["waktu", "total_rupiah", "rincian", "ragu", "fps"])
    beku, nomor_terakhir, n, t_awal, t_log = False, -1, 0, time.perf_counter(), 0.0
    tampil, t_pertama, t_akhir = None, 0.0, 0.0
    cap_waktu = deque(maxlen=30)   # waktu selesai tiap frame: FPS = frame baru yang benar-benar diproses per detik
    jendela = "Penghitung Koin Rupiah  (Q keluar | S simpan | SPASI bekukan)"
    try:
        while True:
            if not beku:
                ok, frame, nomor = baca()
                if ok and frame is not None and nomor == nomor_terakhir:
                    time.sleep(0.003)        # kamera belum mengirim frame baru: jangan proses frame yang sama
                    if not a.tanpa_jendela and tampil is not None and cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                        break
                    continue
                nomor_terakhir = nomor
                if not ok or frame is None:
                    if a.video or n > 0:
                        print("Sumber video selesai atau terputus.")
                        break
                    # kamera belum mengirim frame pertama: tunggu sebentar, lalu menyerah dengan pesan jelas
                    if time.perf_counter() - t_awal > 15:
                        sys.exit("Kamera tidak mengirim gambar selama 15 detik. Periksa sambungan, alamat, atau aplikasi kamera HP.")
                    time.sleep(0.05)
                    continue
                det = pc.proses(frame)
                r = halus.tambah(ringkas(det))
                cap_waktu.append(time.perf_counter())
                if n == 0:
                    t_pertama = cap_waktu[-1]        # frame pertama lambat (pemanasan): tidak ikut rata-rata
                t_akhir = cap_waktu[-1]
                fps = (len(cap_waktu) - 1) / (cap_waktu[-1] - cap_waktu[0]) if len(cap_waktu) > 1 else 0.0
                ms = float(np.mean(pc.ms_inferensi)) if pc.ms_inferensi else None
                tampil = gambar_hasil(frame, det, r, fps, ms)
                n += 1
                if log and time.perf_counter() - t_log >= 1.0:
                    t_log = time.perf_counter()
                    log.writerow([datetime.now().isoformat(timespec="seconds"), r["total"], r["jumlah"], r["ragu"], f"{fps:.1f}"])
                if a.maks_frame and n >= a.maks_frame:
                    break
            if not a.tanpa_jendela:
                cv2.imshow(jendela, tampil)
                k = cv2.waitKey(1) & 0xFF
                if k in (ord("q"), 27):
                    break
                try:
                    if cv2.getWindowProperty(jendela, cv2.WND_PROP_VISIBLE) < 1:
                        break                # jendela ditutup dengan tombol X
                except cv2.error:
                    break
                if k == ord("s"):
                    p = folder_hasil / f"screenshot_{datetime.now():%Y%m%d_%H%M%S}.jpg"
                    cv2.imwrite(str(p), tampil)
                    print("Disimpan:", p)
                if k == ord(" "):
                    beku = not beku
    except KeyboardInterrupt:
        print("\nDihentikan (Ctrl+C).")
    finally:
        tutup()
        if f_log:
            f_log.close()
        if not a.tanpa_jendela:
            cv2.destroyAllWindows()
    if n > 1 and t_akhir > t_pertama:
        print(f"\nSelesai: {n} frame. Rata-rata {(n - 1) / (t_akhir - t_pertama):.1f} FPS (tanpa frame pertama), "
              f"inferensi rata-rata {np.mean(pc.ms_inferensi) if pc.ms_inferensi else float('nan'):.0f} ms/frame (imgsz {pc.imgsz}, device {a.device})")


if __name__ == "__main__":
    main()
