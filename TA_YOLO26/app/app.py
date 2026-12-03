"""
HardwareScan — Aplikasi web deteksi & inventarisasi komponen perangkat keras komputer (YOLO26 + Streamlit).

Jalankan:  streamlit run app.py
"""
from __future__ import annotations

import io
import sqlite3
import tempfile
import time
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import streamlit as st

from detector import NAMA_TAMPILAN, Detektor

DIR_APP = Path(__file__).resolve().parent
DIR_MODEL = DIR_APP / "models"
DB_PATH = DIR_APP / "riwayat.db"
MODEL_CADANGAN = "yolo26n.pt"  # model COCO resmi, hanya untuk mencoba tampilan bila best.pt belum ada

st.set_page_config(page_title="HardwareScan — YOLO26", page_icon="🖥️", layout="wide")


# =============================================================================== database riwayat
def db() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH)
    con.execute("""CREATE TABLE IF NOT EXISTS riwayat (
        id INTEGER PRIMARY KEY AUTOINCREMENT, waktu TEXT, mode TEXT, sumber TEXT, model TEXT,
        kelas TEXT, jumlah INTEGER, conf_rata2 REAL)""")
    return con


def simpan_riwayat(mode: str, sumber: str, model: str, jumlah: dict, conf: dict) -> None:
    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with db() as con:
        if not jumlah:
            con.execute("INSERT INTO riwayat (waktu,mode,sumber,model,kelas,jumlah,conf_rata2) VALUES (?,?,?,?,?,?,?)",
                        (waktu, mode, sumber, model, "(tidak ada objek)", 0, None))
        for k, n in jumlah.items():
            con.execute("INSERT INTO riwayat (waktu,mode,sumber,model,kelas,jumlah,conf_rata2) VALUES (?,?,?,?,?,?,?)",
                        (waktu, mode, sumber, model, k, int(n), conf.get(k)))


def baca_riwayat() -> pd.DataFrame:
    with db() as con:
        return pd.read_sql_query("SELECT * FROM riwayat ORDER BY id DESC", con)


# =============================================================================== util
@st.cache_resource(show_spinner="Memuat model YOLO26 ...")
def muat_detektor(path: str) -> Detektor:
    return Detektor(path)


def ke_excel(sheets: dict[str, pd.DataFrame]) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as xw:
        for nama, df in sheets.items():
            df.to_excel(xw, sheet_name=nama[:31], index=False)
    return buf.getvalue()


def bgr_ke_rgb(img: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def baca_upload_gambar(file) -> np.ndarray | None:
    data = np.frombuffer(file.getvalue(), np.uint8)
    return cv2.imdecode(data, cv2.IMREAD_COLOR)


def tabel_inventaris(jumlah: dict) -> pd.DataFrame:
    df = pd.DataFrame(sorted(jumlah.items(), key=lambda x: -x[1]), columns=["Komponen", "Jumlah"])
    return df


# =============================================================================== sidebar
st.sidebar.title("⚙️ Pengaturan")
DIR_MODEL.mkdir(exist_ok=True)
pilihan_model = sorted(p.name for p in DIR_MODEL.glob("*.pt"))
if not pilihan_model:
    st.sidebar.warning(f"Belum ada model di `app/models/`. Sementara memakai **{MODEL_CADANGAN}** (COCO). "
                       "Salin `best.pt` hasil training ke `app/models/`.")
    model_path = MODEL_CADANGAN
else:
    nama_model = st.sidebar.selectbox("Model", pilihan_model,
                                      index=pilihan_model.index("best.pt") if "best.pt" in pilihan_model else 0)
    model_path = str(DIR_MODEL / nama_model)

det = muat_detektor(model_path)
conf = st.sidebar.slider("Confidence threshold", 0.05, 0.95, 0.40, 0.05,
                         help="Deteksi dengan keyakinan di bawah nilai ini dibuang.")
iou = st.sidebar.slider("IoU threshold", 0.1, 0.95, 0.70, 0.05,
                        help="Batas tumpang tindih kotak (dipakai saat NMS).")
imgsz = st.sidebar.select_slider("Ukuran input (imgsz)", [320, 416, 480, 640, 800, 960], value=640,
                                 help="Lebih besar = objek kecil lebih terdeteksi, tetapi lebih lambat.")
semua_kelas = {det.tampil(n): i for i, n in det.names.items()}
kelas_dipilih = st.sidebar.multiselect("Filter komponen (kosong = semua)", list(semua_kelas))
filter_kelas = [semua_kelas[k] for k in kelas_dipilih] or None
st.sidebar.caption(f"Model: `{Path(model_path).name}` · {len(det.names)} kelas")

# =============================================================================== header
st.title("🖥️ HardwareScan")
st.markdown("**Deteksi & inventarisasi otomatis komponen perangkat keras komputer menggunakan YOLO26.**")

tab_gbr, tab_vid, tab_cam, tab_riw, tab_info = st.tabs(
    ["📷 Gambar", "🎞️ Video", "🔴 Kamera Real-time", "🗂️ Riwayat", "ℹ️ Tentang Model"])

# =============================================================================== tab gambar
with tab_gbr:
    files = st.file_uploader("Unggah satu atau beberapa gambar", type=["jpg", "jpeg", "png", "bmp", "webp"],
                             accept_multiple_files=True)
    if files and st.button("🔍 Deteksi", type="primary", key="btn_gbr"):
        semua_baris, total = [], {}
        for f in files:
            img = baca_upload_gambar(f)
            if img is None:
                st.error(f"{f.name}: file gambar tidak valid")
                continue
            hasil_img, deteksi, info = det.deteksi_gambar(img, conf, iou, imgsz, filter_kelas)
            jumlah = det.ringkas(deteksi)
            conf_rata = {k: round(float(np.mean([d.confidence for d in deteksi if d.nama_tampilan == k])), 3)
                         for k in jumlah}
            for k, n in jumlah.items():
                total[k] = total.get(k, 0) + n
            for d in deteksi:
                semua_baris.append({"file": f.name, **d.ke_dict()})
            simpan_riwayat("gambar", f.name, Path(model_path).name, dict(jumlah), conf_rata)

            st.subheader(f.name)
            c1, c2 = st.columns([3, 2])
            c1.image(bgr_ke_rgb(hasil_img), width="stretch")
            with c2:
                st.metric("Objek terdeteksi", len(deteksi))
                st.caption(f"Inferensi {info['inference']} ms · total {info['total_ms']} ms · ±{info['fps']} FPS")
                if jumlah:
                    st.dataframe(tabel_inventaris(jumlah), hide_index=True, width="stretch")
                else:
                    st.info("Tidak ada komponen terdeteksi. Coba turunkan confidence threshold.")
                ok, png = cv2.imencode(".png", hasil_img)
                st.download_button("⬇️ Unduh gambar hasil", png.tobytes(), f"hasil_{Path(f.name).stem}.png",
                                   "image/png", key=f"dl_{f.name}")

        if len(files) > 1 or semua_baris:
            st.divider()
            st.subheader("📋 Rekap inventaris semua gambar")
            df_total = tabel_inventaris(total) if total else pd.DataFrame(columns=["Komponen", "Jumlah"])
            st.dataframe(df_total, hide_index=True)
            df_detail = pd.DataFrame(semua_baris)
            c1, c2 = st.columns(2)
            c1.download_button("⬇️ Unduh CSV detail", df_detail.to_csv(index=False).encode("utf-8"),
                               "inventaris_detail.csv", "text/csv")
            c2.download_button("⬇️ Unduh Excel (rekap + detail)",
                               ke_excel({"Rekap": df_total, "Detail": df_detail}), "inventaris.xlsx",
                               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

# =============================================================================== tab video
with tab_vid:
    vfile = st.file_uploader("Unggah video (mp4/avi/mov)", type=["mp4", "avi", "mov", "mkv"])
    lewati = st.number_input("Proses setiap N frame (1 = semua frame; 2–3 mempercepat di CPU)", 1, 10, 1)
    if vfile and st.button("▶️ Proses video", type="primary"):
        tmp_dir = Path(tempfile.mkdtemp())
        path_in = tmp_dir / vfile.name
        path_in.write_bytes(vfile.getvalue())
        path_out = tmp_dir / f"hasil_{Path(vfile.name).stem}.mp4"
        bar = st.progress(0.0, "Memproses ...")
        pratinjau = st.columns([3, 1])[0].empty()
        akhir = None
        for p in det.proses_video(str(path_in), str(path_out), conf, iou, imgsz, filter_kelas, int(lewati)):
            bar.progress(p["progres"], f"Memproses ... {p['progres']:.0%} · {p['fps_proses']:.1f} FPS")
            if p["frame"] is not None:
                pratinjau.image(bgr_ke_rgb(p["frame"]), width="stretch")
            akhir = p
        bar.progress(1.0, "Selesai")
        st.success(f"{akhir['frame_diproses']} frame diproses dalam {akhir['durasi_s']} s "
                   f"(rata-rata {akhir['fps_proses']} FPS).")
        df = pd.DataFrame({
            "Komponen": list(akhir["objek_unik"].keys() | akhir["maks_bersamaan"].keys()),
        })
        df["Objek unik (tracking)"] = df["Komponen"].map(akhir["objek_unik"]).fillna(0).astype(int)
        df["Maks. terlihat bersamaan"] = df["Komponen"].map(akhir["maks_bersamaan"]).fillna(0).astype(int)
        df["Confidence rata-rata"] = df["Komponen"].map(akhir["conf_rata2"])
        st.dataframe(df, hide_index=True)
        st.caption("*Objek unik* = jumlah ID tracking berbeda (ByteTrack). Bila objek keluar-masuk frame, ID bisa "
                   "bertambah; *Maks. terlihat bersamaan* adalah batas bawah yang lebih konservatif.")
        simpan_riwayat("video", vfile.name, Path(model_path).name, akhir["maks_bersamaan"], akhir["conf_rata2"])
        data_vid = path_out.read_bytes()
        if not akhir["h264"]:
            st.warning("Video hasil belum H.264 sehingga mungkin tidak bisa diputar di browser. "
                       "Pasang `imageio-ffmpeg` (ada di requirements.txt) atau unduh videonya.")
        st.video(data_vid)
        st.download_button("⬇️ Unduh video hasil", data_vid, path_out.name, "video/mp4")
        st.download_button("⬇️ Unduh rekap (Excel)", ke_excel({"Rekap_Video": df}), "rekap_video.xlsx")

# =============================================================================== tab kamera
with tab_cam:
    mode_cam = st.radio("Sumber kamera", ["Webcam laptop (real-time, aplikasi dijalankan lokal)",
                                          "Kamera browser (ambil foto)"], horizontal=True)
    if mode_cam.startswith("Webcam"):
        c1, c2 = st.columns([1, 3])
        indeks_cam = c1.number_input("Indeks kamera", 0, 5, 0, help="0 = kamera bawaan, 1 = kamera USB")
        jalan = c1.toggle("Mulai kamera")
        c1.caption("Matikan toggle untuk berhenti.")
        layar = c2.empty()
        info_box = c1.empty()
        if jalan:
            cap = cv2.VideoCapture(int(indeks_cam))
            if not cap.isOpened():
                st.error("Kamera tidak bisa dibuka. Pastikan aplikasi dijalankan di laptop (bukan server) "
                         "dan kamera tidak dipakai aplikasi lain.")
            else:
                fps_hist: list[float] = []
                while jalan:
                    ok, frame = cap.read()
                    if not ok:
                        st.warning("Gagal membaca frame dari kamera.")
                        break
                    t0 = time.perf_counter()
                    hasil_img, deteksi, info = det.deteksi_gambar(frame, conf, iou, imgsz, filter_kelas)
                    fps_hist = (fps_hist + [1 / max(time.perf_counter() - t0, 1e-6)])[-30:]
                    fps = sum(fps_hist) / len(fps_hist)
                    cv2.putText(hasil_img, f"FPS: {fps:.1f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    layar.image(bgr_ke_rgb(hasil_img), width="stretch")
                    jumlah = det.ringkas(deteksi)
                    info_box.markdown("**Terdeteksi saat ini:**\n\n" +
                                      ("\n".join(f"- {k}: **{n}**" for k, n in jumlah.items()) or "_tidak ada_") +
                                      f"\n\nFPS rata-rata: **{fps:.1f}**")
                cap.release()
    else:
        foto = st.camera_input("Arahkan kamera ke komponen lalu ambil foto")
        if foto is not None:
            img = baca_upload_gambar(foto)
            hasil_img, deteksi, info = det.deteksi_gambar(img, conf, iou, imgsz, filter_kelas)
            st.image(bgr_ke_rgb(hasil_img), width="stretch")
            jumlah = det.ringkas(deteksi)
            if jumlah:
                st.dataframe(tabel_inventaris(jumlah), hide_index=True)
            st.caption(f"Total {info['total_ms']} ms")
            if st.button("💾 Simpan ke riwayat"):
                conf_rata = {k: round(float(np.mean([d.confidence for d in deteksi if d.nama_tampilan == k])), 3)
                             for k in jumlah}
                simpan_riwayat("kamera", "camera_input", Path(model_path).name, dict(jumlah), conf_rata)
                st.success("Tersimpan.")

# =============================================================================== tab riwayat
with tab_riw:
    df_r = baca_riwayat()
    if df_r.empty:
        st.info("Belum ada riwayat pemindaian.")
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Total pemindaian", df_r["waktu"].nunique())
        c2.metric("Total komponen tercatat", int(df_r["jumlah"].sum()))
        c3.metric("Jenis komponen", df_r.loc[df_r["jumlah"] > 0, "kelas"].nunique())
        rekap = df_r[df_r["jumlah"] > 0].groupby("kelas", as_index=False)["jumlah"].sum()
        if not rekap.empty:
            st.bar_chart(rekap, x="kelas", y="jumlah")
        st.dataframe(df_r, hide_index=True, width="stretch")
        c1, c2 = st.columns(2)
        c1.download_button("⬇️ Unduh riwayat (Excel)", ke_excel({"Riwayat": df_r, "Rekap": rekap}), "riwayat.xlsx")
        if c2.button("🗑️ Hapus semua riwayat"):
            with db() as con:
                con.execute("DELETE FROM riwayat")
            st.rerun()

# =============================================================================== tab info
with tab_info:
    st.markdown(f"""
**Model aktif:** `{model_path}`
**Arsitektur:** Ultralytics YOLO26 (end-to-end, NMS-free secara native; rilis Januari 2026, lisensi AGPL-3.0)
**Jumlah kelas:** {len(det.names)}
""")
    st.dataframe(pd.DataFrame([{"ID": i, "Kelas": n, "Nama tampilan": NAMA_TAMPILAN.get(n, n)}
                               for i, n in det.names.items()]), hide_index=True)
    st.caption("Metrik evaluasi model ada di folder `hasil/` (dibuat oleh scripts/evaluasi_test.py).")
