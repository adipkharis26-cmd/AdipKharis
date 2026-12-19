"""Menyamakan foto koin dari internet dengan foto rekaman sendiri (latar kertas, cahaya, ukuran koin).

Untuk apa: Rp200 Jalak Bali dan Rp500 melati paling sedikit datanya. Foto internet (studio, latar hitam/merah,
watermark, skala acak) tidak boleh dipakai apa adanya. Skrip ini:
  1. memotong koin (dari label YOLO bila ada, kalau tidak dicari otomatis dengan GrabCut),
  2. menyamakan warna dan kontras koin ke koin foto Anda (transfer statistik warna di ruang LAB),
  3. menempelkan koin ke latar kertas yang DIAMBIL DARI FOTO ANDA SENDIRI (bagian tanpa koin),
  4. mengatur ukuran koin sesuai diameter asli (mm) dan jarak kamera yang BERVARIASI seperti foto Anda
     (rentang skala dihitung dari label koin Anda sendiri), supaya Rp200 vs Rp500 tetap berbeda ukuran,
  5. menambah bayangan lembut, bentuk elips (kamera miring sedikit), kabur ringan, noise, dan kompresi JPEG,
  6. menulis label YOLO. Semua keluaran HANYA untuk data latih (train), tidak pernah untuk val atau test.

Contoh:
  python scripts/samakan_data_internet.py --sumber internet/images --label internet/labels \\
      --referensi dataset/asli_train --keluar dataset/internet_selaras \\
      --kelas-sumber coin_200_e2003=rp200 coin_500_e2003=rp500 \\
      --diameter-mm rp200=24 rp500=27 --jumlah 600   (24 dan 27 hanya contoh)

--referensi : folder berisi images/ dan labels/ (format YOLO) foto TRAIN milik Anda (bukan val/test).
--diameter-mm : UKUR sendiri dengan jangka sorong. Angka di contoh hanyalah contoh.
"""
import argparse
import random
from pathlib import Path

import cv2
import numpy as np

KELAS = {"rp100": 0, "rp1000": 1, "rp200": 2, "rp500": 3}      # urutan sama dengan dataset/data.yaml
EKS = {".jpg", ".jpeg", ".png", ".bmp"}


def baca_label(p):
    out = []
    if p.exists():
        for s in p.read_text().splitlines():
            t = s.split()
            if len(t) >= 5:
                out.append((int(t[0]), *map(float, t[1:5])))
    return out


def daftar_gambar(folder):
    return sorted(x for x in Path(folder).rglob("*") if x.suffix.lower() in EKS)


# ---------- 1. potong koin ----------
def lingkaran_koin(img, kotak=None):
    """Kembalikan (cx, cy, r) koin. kotak = (x0,y0,x1,y1) piksel bila ada label."""
    h, w = img.shape[:2]
    if kotak is None:
        m = int(0.03 * min(h, w))
        kotak = (m, m, w - m, h - m)
    x0, y0, x1, y1 = [float(v) for v in kotak]
    # gambar sudah dipotong ketat (kotak = seluruh gambar): koin memenuhi bingkai, tak ada latar untuk GrabCut
    if (x1 - x0) >= 0.96 * w and (y1 - y0) >= 0.96 * h:
        return w / 2, h / 2, min(w, h) / 2 * 0.98
    # kecilkan dulu supaya cepat
    f = min(1.0, 320.0 / max(h, w))
    kecil = cv2.resize(img, None, fx=f, fy=f, interpolation=cv2.INTER_AREA) if f < 1 else img
    hk, wk = kecil.shape[:2]
    rect = (max(int(x0 * f), 0), max(int(y0 * f), 0),
            max(int((x1 - x0) * f), 8), max(int((y1 - y0) * f), 8))
    rect = (rect[0], rect[1], min(rect[2], wk - rect[0] - 1), min(rect[3], hk - rect[1] - 1))
    mask = np.zeros((hk, wk), np.uint8)
    bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
    try:
        cv2.grabCut(kecil, mask, rect, bgd, fgd, 3, cv2.GC_INIT_WITH_RECT)
    except cv2.error:
        return None
    fg = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
    if n < 2:
        return None
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    fg = (lab == k).astype(np.uint8) * 255
    cnt, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    besar = max(cnt, key=cv2.contourArea)
    (cx, cy), r = cv2.minEnclosingCircle(besar)
    isi = cv2.contourArea(besar) / (np.pi * r * r + 1e-6)
    if isi < 0.80 or r * 2 < 0.15 * min(wk, hk):      # bentuk bukan lingkaran: kemungkinan salah potong
        return None
    return cx / f, cy / f, r / f


def potong_bulat(img, cx, cy, r):
    r = int(r)
    cx, cy = int(cx), int(cy)
    pad = cv2.copyMakeBorder(img, r, r, r, r, cv2.BORDER_REFLECT)
    crop = pad[cy:cy + 2 * r, cx:cx + 2 * r]
    yy, xx = np.mgrid[:2 * r, :2 * r]
    d = np.sqrt((xx - r) ** 2 + (yy - r) ** 2)
    alpha = np.clip((r * 0.985 - d) / 1.5, 0, 1).astype(np.float32)      # tepi halus
    return crop, alpha


# ---------- 2. statistik warna foto sendiri ----------
def stat_lab(img, alpha):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    m = alpha > 0.9
    px = lab[m]
    return px.mean(0), px.std(0) + 1e-3


def muat_referensi(folder, rasio=16 / 9):
    """Kumpulkan: statistik warna koin per kelas, dan potongan kertas tanpa koin."""
    koin = {}
    kertas = []
    skala = {}
    for p in daftar_gambar(Path(folder) / "images"):
        img = cv2.imread(str(p))
        if img is None:
            continue
        h, w = img.shape[:2]
        lab = baca_label(Path(folder) / "labels" / (p.stem + ".txt"))
        bebas = np.ones((h, w), np.uint8)
        for c, cx, cy, bw, bh in lab:
            x0, y0 = int((cx - bw / 2) * w), int((cy - bh / 2) * h)
            x1, y1 = int((cx + bw / 2) * w), int((cy + bh / 2) * h)
            bebas[max(y0 - 12, 0):y1 + 12, max(x0 - 12, 0):x1 + 12] = 0
            r = min(x1 - x0, y1 - y0) / 2
            if r > 30:
                c_, a_ = potong_bulat(img, (x0 + x1) / 2, (y0 + y1) / 2, r)
                a_ = a_ * (np.hypot(*(np.mgrid[:a_.shape[0], :a_.shape[1]] - a_.shape[0] / 2)) < 0.88 * a_.shape[0] / 2)
                koin.setdefault(c, []).append(stat_lab(c_, a_.astype(np.float32)))
        # cari jendela kertas bebas koin, berasio sama dengan kanvas
        for _ in range(60):
            ww = random.choice([0.45, 0.55, 0.65]) * w
            hh = ww / rasio
            if hh > h:
                continue
            ww, hh = int(ww), int(hh)
            x, y = random.randint(0, w - ww), random.randint(0, h - hh)
            if bebas[y:y + hh, x:x + ww].all():
                kertas.append(img[y:y + hh, x:x + ww].copy())
                break
        for c, cx, cy, bw, bh in lab:
            skala.setdefault(c, []).append(bw)           # lebar kotak relatif terhadap lebar gambar
    return koin, kertas, skala


def transfer_warna(src, alpha, tgt_mean, tgt_std, kekuatan=0.85):
    lab = cv2.cvtColor(src, cv2.COLOR_BGR2LAB).astype(np.float32)
    m, s = stat_lab(src, alpha)
    rasio = np.clip(tgt_std / s, 0.5, 1.6)
    hasil = (lab - m) * rasio + tgt_mean
    hasil = lab * (1 - kekuatan) + hasil * kekuatan
    hasil = np.clip(hasil, 0, 255).astype(np.uint8)
    return cv2.cvtColor(hasil, cv2.COLOR_LAB2BGR)


# ---------- 3. susun gambar ----------
def latar_dari_kertas(kertas, lebar, tinggi):
    p = random.choice(kertas)
    if random.random() < 0.5:
        p = cv2.flip(p, 1)
    bg = cv2.resize(p, (lebar, tinggi), interpolation=cv2.INTER_AREA if p.shape[1] > lebar else cv2.INTER_CUBIC)
    gy, gx = np.mgrid[:tinggi, :lebar].astype(np.float32)
    gx, gy = gx / lebar, gy / tinggi
    arah = random.uniform(0, 2 * np.pi)
    grad = 1 + random.uniform(-0.12, 0.12) * (np.cos(arah) * gx + np.sin(arah) * gy)
    return np.clip(bg.astype(np.float32) * grad[..., None], 0, 255).astype(np.uint8)


def tempel(bg, koin, alpha, cx, cy, sudut, elips):
    d = koin.shape[0]
    M = cv2.getRotationMatrix2D((d / 2, d / 2), sudut, 1.0)
    # elips: mampatkan satu sumbu (kamera tidak benar-benar tegak lurus)
    sq = np.array([[1, 0, 0], [0, elips, d * (1 - elips) / 2]], np.float32)
    M3 = np.vstack([M, [0, 0, 1]])
    S3 = np.vstack([sq, [0, 0, 1]])
    T = (S3 @ M3)[:2]
    tinggi, lebar = bg.shape[:2]
    geser = np.array([[1, 0, cx - d / 2], [0, 1, cy - d / 2], [0, 0, 1]], np.float32)
    A = (geser @ np.vstack([T, [0, 0, 1]]))[:2]
    k = cv2.warpAffine(koin, A, (lebar, tinggi), flags=cv2.INTER_AREA, borderValue=0)
    a = cv2.warpAffine(alpha, A, (lebar, tinggi), flags=cv2.INTER_LINEAR, borderValue=0)
    # bayangan lembut
    off = random.randint(3, 8)
    sh = np.roll(np.roll(a, off, 0), off, 1)
    sh = cv2.GaussianBlur(sh, (0, 0), random.uniform(4, 9)) * random.uniform(0.25, 0.45)
    out = bg.astype(np.float32) * (1 - sh[..., None])
    out = out * (1 - a[..., None]) + k.astype(np.float32) * a[..., None]
    ys, xs = np.where(a > 0.5)
    if len(xs) == 0:
        return None, None
    return np.clip(out, 0, 255).astype(np.uint8), (xs.min(), ys.min(), xs.max(), ys.max())


def efek_kamera(img):
    img = cv2.GaussianBlur(img, (0, 0), random.uniform(0.4, 1.1))
    f = img.astype(np.float32) * random.uniform(0.72, 1.08)                      # 3 kondisi cahaya
    f = f + np.random.normal(0, random.uniform(1.0, 3.5), f.shape)
    img = np.clip(f, 0, 255).astype(np.uint8)
    ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, random.randint(70, 92)])
    return cv2.imdecode(buf, 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sumber", help="folder gambar internet (tidak perlu bila memakai --potongan)")
    ap.add_argument("--label", help="folder label YOLO milik gambar internet (disarankan)")
    ap.add_argument("--referensi", required=True, help="folder foto TRAIN milik sendiri (images/ dan labels/)")
    ap.add_argument("--keluar", required=True)
    ap.add_argument("--kelas-sumber", nargs="*", default=[],
                    help="pemetaan nama kelas sumber=kelas kita, misal coin_200_e2003=rp200")
    ap.add_argument("--kelas-sumber-id", nargs="*", default=[],
                    help="bila label sumber berupa angka: 3=rp200 ...")
    ap.add_argument("--diameter-mm", nargs="+", default=[], help="rp200=24 rp500=27 (ukur sendiri!)")
    ap.add_argument("--lebar-relatif", nargs="+", default=[],
                    help="JARAK KAMERA TETAP: lebar koin sebagai pecahan lebar bingkai, misal rp100=0.116 rp200=0.126 "
                         "rp500=0.136 (ambil dari median kotak foto Anda pada jarak 'jauh'). Menggantikan --diameter-mm.")
    ap.add_argument("--bobot", nargs="*", default=[], help="peluang relatif tiap kelas, misal rp100=1 rp200=3 rp500=2")
    ap.add_argument("--jitter", type=float, default=0.03, help="variasi acak ukuran pada --lebar-relatif")
    ap.add_argument("--simpan-potongan", help="simpan koin hasil potong (PNG RGBA) ke folder ini untuk disaring manual")
    ap.add_argument("--potongan", help="pakai koin PNG yang sudah disaring (nama berkas: kelas__apa-saja.png)")
    ap.add_argument("--jumlah", type=int, default=400)
    ap.add_argument("--lebar", type=int, default=1280)
    ap.add_argument("--tinggi", type=int, default=720)
    ap.add_argument("--kelas-skala", default="rp500",
                    help="kelas milik Anda yang diameter aslinya diketahui; dipakai menghitung rentang jarak kamera")
    ap.add_argument("--koin-per-gambar", default="1,3")
    ap.add_argument("--set-lengkap", action="store_true",
                    help="setiap gambar berisi SATU koin dari tiap kelas (misal Rp100+Rp200+Rp500 sekaligus), "
                         "urutan acak; gambar dibuang bila ada koin yang gagal ditempel")
    ap.add_argument("--awalan", default="NET", help="awalan nama berkas keluaran (agar tidak bentrok)")
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    random.seed(a.seed)
    np.random.seed(a.seed)

    peta = dict(x.split("=") for x in a.kelas_sumber)
    peta_id = dict(x.split("=") for x in a.kelas_sumber_id)
    mm = {k: float(v) for k, v in (x.split("=") for x in a.diameter_mm)}
    lr = {k: float(v) for k, v in (x.split("=") for x in a.lebar_relatif)}
    kelas_aktif = list(lr) if lr else list(mm)
    if not kelas_aktif:
        raise SystemExit("Isi --lebar-relatif (jarak kamera tetap) atau --diameter-mm.")
    lo, hi = [int(v) for v in a.koin_per_gambar.split(",")]

    koin_ref, kertas, skala = muat_referensi(a.referensi, a.lebar / a.tinggi)
    if not kertas:
        raise SystemExit("Tidak ada potongan kertas tanpa koin di --referensi. Pastikan ada folder images/ dan labels/.")
    semua = [s for c, v in koin_ref.items() if c != KELAS["rp1000"] for s in v]   # rp1000 dua warna, beda tampilan
    if not semua:
        raise SystemExit("Tidak ada koin berlabel di --referensi.")
    rata = (np.mean([s[0] for s in semua], 0), np.mean([s[1] for s in semua], 0))
    print(f"Referensi: {len(semua)} koin, {len(kertas)} potongan kertas.")

    # potongan koin internet
    pool = {k: [] for k in kelas_aktif}
    tm, ts = np.mean([s[0] for s in semua], 0), np.mean([s[1] for s in semua], 0)
    if a.potongan:
        for p in sorted(Path(a.potongan).glob("*.png")):
            k = p.stem.split("__")[0]
            im = cv2.imread(str(p), cv2.IMREAD_UNCHANGED)
            if k in pool and im is not None and im.shape[2] == 4:
                al = im[..., 3].astype(np.float32) / 255
                pool[k].append((transfer_warna(im[..., :3], al, tm, ts), al))
    semua_gambar = [] if a.potongan else daftar_gambar(a.sumber)
    for no, p in enumerate(semua_gambar):
        if no % 25 == 0:
            print(f"  memotong koin internet {no}/{len(semua_gambar)}", flush=True)
        img = cv2.imread(str(p))
        if img is None:
            continue
        h, w = img.shape[:2]
        if a.label:
            lab = baca_label(Path(a.label) / (p.stem + ".txt"))
        else:
            lab = [(None, 0.5, 0.5, 0.94, 0.94)]
        if a.label:
            pass
        for c, cx, cy, bw, bh in lab:
            tujuan = None
            if c is None:
                tujuan = peta.get(p.stem.split("__")[0]) or peta.get("*")
            else:
                tujuan = peta_id.get(str(c))
            if tujuan not in pool:
                continue
            kotak = ((cx - bw / 2) * w, (cy - bh / 2) * h, (cx + bw / 2) * w, (cy + bh / 2) * h)
            lk = lingkaran_koin(img, kotak)
            if lk is None:
                continue
            crop, al = potong_bulat(img, *lk)
            if a.simpan_potongan:
                Path(a.simpan_potongan).mkdir(parents=True, exist_ok=True)
                n_ = len(list(Path(a.simpan_potongan).glob(tujuan + "__*.png")))
                cv2.imwrite(str(Path(a.simpan_potongan) / f"{tujuan}__{n_:03d}.png"),
                            np.dstack([crop, (al * 255).astype(np.uint8)]))
            crop = transfer_warna(crop, al, tm, ts)
            pool[tujuan].append((crop, al))
    for k, v in pool.items():
        print(f"  {k}: {len(v)} koin internet lolos dipotong")
        if not v:
            raise SystemExit(f"Tidak ada koin {k} yang lolos. Periksa --sumber/--label/--kelas-sumber.")

    out = Path(a.keluar)
    (out / "images" / "train").mkdir(parents=True, exist_ok=True)
    (out / "labels" / "train").mkdir(parents=True, exist_ok=True)
    if lr:
        p10 = p90 = None
        print("Jarak kamera TETAP, lebar koin (pecahan lebar bingkai):", lr)
    else:
        ks = skala.get(KELAS[a.kelas_skala])
        if not ks:
            raise SystemExit(f"Referensi tidak punya kotak kelas {a.kelas_skala}; ganti --kelas-skala.")
        if a.kelas_skala not in mm:
            raise SystemExit("--diameter-mm harus memuat kelas yang dipakai di --kelas-skala.")
        ppm = np.array(ks) / mm[a.kelas_skala]
        p10, p90 = np.percentile(ppm, [10, 90])                   # lebar koin relatif per mm
        print(f"Rentang jarak kamera dari data Anda: koin {a.kelas_skala} = {np.percentile(ks, 10):.2f}-{np.percentile(ks, 90):.2f} lebar bingkai")
    bobot = {k: float(v) for k, v in (x.split("=") for x in a.bobot)}
    kelas_list = [k for k in kelas_aktif for _ in range(int(round(2 * bobot.get(k, 1))))]
    for i in range(a.jumlah):
        bg = latar_dari_kertas(kertas, a.lebar, a.tinggi)
        ppm_img = np.exp(random.uniform(np.log(p10), np.log(p90))) if not lr else None   # satu jarak kamera per gambar
        urut = random.sample(kelas_aktif, len(kelas_aktif)) if a.set_lengkap else None
        n = len(urut) if urut else random.randint(lo, hi)
        baris, ada = [], []
        for _j in range(n):
            k = urut[_j] if urut else random.choice(kelas_list)
            crop, al = random.choice(pool[k])
            if lr:
                d = int(lr[k] * a.lebar * random.uniform(1 - a.jitter, 1 + a.jitter))
            else:
                d = int(mm[k] * ppm_img * a.lebar * random.uniform(0.96, 1.04))     # skala jujur menurut ukuran asli
            if d < 24:
                continue
            crop = cv2.resize(crop, (d, d), interpolation=cv2.INTER_AREA)
            al = cv2.resize(al, (d, d), interpolation=cv2.INTER_AREA)
            for _try in range(30):                                       # jangan menumpuk
                cx = random.randint(d // 2 + 5, a.lebar - d // 2 - 5)
                cy = random.randint(d // 2 + 5, a.tinggi - d // 2 - 5)
                if all(np.hypot(cx - x, cy - y) > (d + dd) / 2 * 1.08 for x, y, dd in ada):
                    break
            else:
                continue
            hasil, bb = tempel(bg, crop, al, cx, cy, random.uniform(0, 360), random.uniform(0.82, 1.0))
            if hasil is None:
                continue
            bg = hasil
            ada.append((cx, cy, d))
            x0, y0, x1, y1 = bb
            baris.append(f"{KELAS[k]} {(x0 + x1) / 2 / a.lebar:.6f} {(y0 + y1) / 2 / a.tinggi:.6f} "
                         f"{(x1 - x0) / a.lebar:.6f} {(y1 - y0) / a.tinggi:.6f}")
        if not baris or (urut and len(baris) < n):
            continue
        bg = efek_kamera(bg)
        nm = f"{a.awalan}_{i:04d}"
        cv2.imwrite(str(out / "images" / "train" / f"{nm}.jpg"), bg)
        (out / "labels" / "train" / f"{nm}.txt").write_text("\n".join(baris) + "\n")
    print("Selesai:", out)


if __name__ == "__main__":
    main()
