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
# Tiga kalimat pertama = stabilo jurnal/Utomo2022_stabilo.pdf; dua kalimat berikutnya (Wibawa & Saputri, 2026,
# hlm. 6585, 1 Pendahuluan, paragraf pertama) = stabilo jurnal/Wibawa2026_stabilo.pdf. Paragraf 1 memakai 2 jurnal.
LATAR_P1 = ("Menghitung jumlah objek secara manual pada dunia industri dan riset biologi sel misalnya, sangat "
            "memerlukan waktu yang banyak jika dikerjakan secara manual. Pekerjaan ini juga mudah salah oleh karena "
            "sifat keletihan pada manusia. Akibat dari kesalahan menghitung jumlah objek ini dapat menimbulkan "
            "kesalahan seperti jumlah produksi yang tidak konsisten dalam pembukuan, hasil analisa yang tidak "
            "akurat, dan kerugian lainnya (Utomo, 2022). "
            "Dalam pelaksanaannya, kemampuan mengenali nilai uang secara cepat dan tepat sangat krusial, terutama "
            "dalam situasi di mana transaksi dilakukan secara langsung dan dalam waktu singkat. Masalah ini menjadi "
            "semakin signifikan bagi mereka yang memiliki keterbatasan penglihatan, karena kurangnya kemampuan "
            "penglihatan membuat identifikasi nilai uang menjadi lebih sulit (Wibawa & Saputri, 2026).")

# Paragraf 1.1 kedua (dipilih "seadanya yang mendekati" atas permintaan peneliti; jurnal: Ananda dkk., 2025, hlm. 50, bagian Hasil dan Pembahasan, pengujian gambar dan video).
# Dua kalimat sama persis dengan yang di-stabilo pada jurnal/Ananda2025_stabilo.pdf (kalimat tentang kamera
# real-time sengaja tidak diambil). Penulis ditulis "Ananda" mengikuti kepala halaman PDF ("Ananda, dkk").
LATAR_P2 = ("Pada pengujian menggunakan gambar statis, model mampu mendeteksi posisi uang dan menampilkan label "
            "nominal secara konsisten pada berbagai kondisi pencahayaan dan jarak yang wajar. Hasil ini menunjukkan "
            "bahwa integrasi YOLOv8 dan Streamlit memberikan pengalaman penggunaan yang praktis, dengan kombinasi "
            "deteksi visual dan audio yang mendukung aksesibilitas serta penggunaan sehari-hari (Ananda dkk., 2025).")

# Paragraf 1.1 ketiga (alasan YOLO; jurnal: Kinanti dkk., 2024, hlm. 412, bagian Metode Penelitian, paragraf tanpa sitasi).
# Dua kalimat sama persis dengan yang di-stabilo pada jurnal/Kinanti2024_stabilo.pdf. Penulis pertama mengikuti halaman
# judul PDF (Alicia Kinanti); metadata situs menaruh Mas Aly Afandi lebih dulu, perlu dipastikan untuk daftar pustaka.
LATAR_P3 = ("Citra yang diambil dengan kamera peneliti menggunakan pengaturan yang sama sehingga tidak perlu "
            "dilakukan _/preprocessing_/. Hal ini juga menjadi salah satu kelebihan DL dan YOLO karena ekstraksi "
            "fitur yang umumnya dilakukan pada tahap _/preprocessing_/ tidak diperlukan lagi karena dilakukan "
            "otomatis oleh model (Kinanti dkk., 2024).")


# Paragraf 1.1 keempat (manfaat sistem; jurnal: Sihombing dkk., 2024, hlm. 5904, bagian 5 Kesimpulan dan Saran).
# Dua kalimat sama persis dengan yang di-stabilo pada jurnal/Sihombing2024_stabilo.pdf (ejaan "Tingkat" mengikuti sumber).
LATAR_P4 = ("Model YOLOv8 yang telah diajukan mampu mengidentifikasi uang kertas dengan Tingkat presisi, nilai F-1 "
            "dan _/recall_/ yang tinggi. Kinerja model ini mencapai Tingkat keakuratan yang tinggi pada pengujian "
            "gambar (Sihombing dkk., 2024).")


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
    bl.isi(doc, LATAR_P3)
    bl.isi(doc, LATAR_P4)

    OUT.parent.mkdir(exist_ok=True)
    doc.save(OUT)
    print("Tersimpan:", OUT)


if __name__ == "__main__":
    main()
