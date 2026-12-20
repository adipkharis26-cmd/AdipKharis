"""buat_laporan_bertahap.py: laporan TA yang disusun pelan-pelan, satu paragraf per persetujuan.

Dijalankan dari folder TA_KOIN/:   python laporan/buat_laporan_bertahap.py
Hasil: laporan/draf/Laporan_TA_Koin_bertahap.docx  (berkas kerja; BUKAN berkas akhir)

Aturan isi:
- Kutipan jurnal ditempel PERSIS seperti yang di-stabilo di PDF jurnal, tanpa parafrase.
  Parafrase hanya dilakukan setelah peneliti memerintahkannya.
- 1 paragraf = 1 jurnal = 1 sitasi di akhir paragraf.
Format (margin, font, spasi, sampul) memakai fungsi dari buat_laporan.py.
"""
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buat_laporan as bl  # noqa: E402

bl.JUDUL = ("PENGEMBANGAN APLIKASI PENGENALAN NOMINAL DAN PENGHITUNG TOTAL UANG LOGAM RUPIAH "
            "PADA GAMBAR DAN VIDEO MENGGUNAKAN YOLOv13")
OUT = Path(__file__).resolve().parent / "draf" / "Laporan_TA_Koin_bertahap.docx"

# Paragraf 1.1 (jurnal: Utomo, 2022, hlm. 189, bagian 1 Pendahuluan, paragraf pertama).
# Tiga kalimat di bawah sama persis dengan yang di-stabilo pada jurnal/Utomo2022_stabilo.pdf.
LATAR_P1 = ("Menghitung jumlah objek secara manual pada dunia industri dan riset biologi sel misalnya, sangat "
            "memerlukan waktu yang banyak jika dikerjakan secara manual. Pekerjaan ini juga mudah salah oleh karena "
            "sifat keletihan pada manusia. Akibat dari kesalahan menghitung jumlah objek ini dapat menimbulkan "
            "kesalahan seperti jumlah produksi yang tidak konsisten dalam pembukuan, hasil analisa yang tidak "
            "akurat, dan kerugian lainnya (Utomo, 2022).")

# Paragraf 1.1 kedua (jurnal: Sihombing dkk., 2024, hlm. 5900, bagian 1 Pendahuluan, paragraf "You Only Look Once").
# Tiga kalimat sama persis dengan yang di-stabilo pada jurnal/Sihombing2024_stabilo.pdf
# (kalimat tengah yang bersitasi [4] sengaja tidak diambil). Istilah asing dimiringkan dengan _/ ... _/.
LATAR_P2 = ("You Only Look Once (YOLO) adalah sebuah algoritma dalam _/deep learning_/ yang memiliki beberapa "
            "kelebihan yang membuatnya popular dalam tugas deteksi objek. YOLO adalah sebuah rangkaian algoritma "
            "yang digunakan untuk melakukan deteksi objek secara _/real-time_/. YOLO sendiri memiliki kelebihan "
            "utama dalam _/deep learning_/, antara lain kecepatan yang tinggi, akurasi yang baik, kemampuan "
            "deteksi objek kecil dan implementasinya yang mudah (Sihombing dkk., 2024).")


def main():
    doc = Document()
    bl.atur_style(doc)
    bl.atur_halaman(doc.sections[0])
    bl.sampul(doc)

    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    bl.atur_halaman(sec)
    bl.nomor_halaman(sec)
    bl.bab(doc, "I", "PENDAHULUAN", baru=False)
    bl.sub(doc, "1.1 Latar Belakang")
    bl.isi(doc, LATAR_P1)
    bl.isi(doc, LATAR_P2)

    OUT.parent.mkdir(exist_ok=True)
    doc.save(OUT)
    print("Tersimpan:", OUT)


if __name__ == "__main__":
    main()
