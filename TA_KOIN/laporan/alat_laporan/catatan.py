import docx,re
from docx.shared import Pt,Cm
d=docx.Document(); st=d.styles['Normal']; st.font.name='Times New Roman'; st.font.size=Pt(12)
for s in d.sections: s.page_width,s.page_height=Cm(21),Cm(29.7); s.left_margin=s.right_margin=Cm(2.5)
d.add_heading('Catatan Belajar Presentasi TA Koin',1)
d.add_paragraph('Semua angka di sini sama dengan laporan v8. Jika ditanya di luar catatan ini, jawab sesuai data, dan katakan "belum diuji" untuk yang memang belum.')
def tj(j,L):
    d.add_heading(j,2)
    for q,a in L:
        p=d.add_paragraph(); p.add_run(q).bold=True; p.paragraph_format.space_after=Pt(0); p.paragraph_format.keep_with_next=True; d.add_paragraph(a)
tj('Cara kerja',[
('Bagaimana alurnya?','Gambar masuk, model utama mencari letak dan kelas koin. Jika yang terlihat sisi Garuda, model kedua memperkirakan nominalnya. Koin dengan keyakinan minimal 0,50 dijumlahkan.'),
('Mengapa dua model?','Sisi Garuda tidak memuat angka. Model utama hanya bisa mengatakan "ini sisi Garuda", lalu model kedua memperkirakan nominalnya.'),
('Mengapa YOLO?','YOLO menemukan letak dan kelas objek sekaligus, sehingga satu foto bisa berisi beberapa koin dan langsung dihitung.'),
('Apa itu foto sintetis?','Koin dari foto asli dipotong lalu ditempel ke latar lain secara acak. Tujuannya melatih model pada foto berisi 1 sampai 3 koin, karena foto asli hanya berisi satu koin.')])
tj('Hasil',[
('Berapa akurasinya?','Total benar pada 18 dari 26 foto (69,2%). Nominal per koin benar pada 39 dari 45 koin (86,7%). Total lebih rendah karena satu koin salah membuat total foto itu salah.'),
('Mengapa validasi 0,995 tetapi uji 0,849?','Data validasi tidak memuat rp200, sedangkan data uji memuatnya. Rp200 hanya punya satu koin latih, sehingga 8 foto ujinya salah semua. Tiga foto Rp1000 juga terbaca rp500.'),
('Apa kelemahan terbesar?','Sisi Garuda Rp500: benar 2 dari 7. Data latihnya hanya dari satu koin dan gambarnya mirip Rp100 dan Rp200.'),
('Apa arti precision dan recall?','Precision: dari semua yang ditebak kelas X, berapa yang benar. Recall: dari semua koin X yang ada, berapa yang ditemukan.'),
('Mengapa precision rp200 bernilai 1 tetapi recall 0?','Karena tidak ada tebakan rp200 sama sekali pada ambang itu. Tidak ada tebakan yang salah, tetapi juga tidak ada koin yang ditemukan. Jadi ini hasil buruk, bukan bagus.'),
('Mengapa mAP@0.5 dan mAP@0.5-0.95 hampir sama?','Letak kotaknya sangat tepat. Pada 39 foto uji, IoU terendah 0,969. Kesalahannya ada pada kelas, bukan letak.')])
tj('Pertanyaan yang sulit',[
('E1 lebih baik di data uji, mengapa memakai E4?','E4 dipilih dari data validasi, sebelum melihat data uji. Mengganti model setelah melihat hasil uji membuat penilaian tidak adil.'),
('Kalau begitu mengapa model kedua memakai E1?','Ini kelemahan yang ditulis terbuka di laporan. E1 dipilih karena hasil ujinya lebih baik, sehingga nilai uji model kedua tidak sepenuhnya independen.'),
('Foto ujinya memakai koin yang sama dengan data latih?','Ya, sebagian besar koinnya sama tetapi fotonya baru. Jadi yang diuji adalah foto baru, bukan koin baru. Satu koin Rp500 kuning memang tidak ada di dataset dan terbaca salah.'),
('Bukankah ukuran koin tidak boleh dipakai?','Hasil utama 69,2% tidak memakai ukuran. Koin patokan hanya pilihan tambahan dan diuji terpisah: dari 4 menjadi 6 benar pada 6 foto. Tanyakan persetujuan dosen sebelum sidang.'),
('Bagaimana koin patokan bekerja jika jaraknya berubah?','Koin patokan dan koin Garuda ada di foto yang sama, jadi keduanya membesar atau mengecil bersama. Yang dibandingkan adalah rasionya: Rp100 sekitar 0,849 dan Rp200 sekitar 0,925 dari diameter Rp500.'),
('Mengapa kardus terbaca sebagai koin?','Ada lingkaran bertulisan RGB pada kardus yang bentuknya mirip koin. Aplikasi web kini mengabaikan benda di luar lingkaran panduan. Setelah itu kelompok B menjadi 12 dari 15, tetapi angka ini tidak dipakai sebagai hasil utama karena perbaikannya dibuat setelah melihat foto tersebut.'),
('Berapa kecepatannya?','Yang sudah diukur baru di komputer server tanpa GPU, nilai tengah 1,9 detik per foto. Angka laptop belum diukur.'),
('Apakah sudah diuji dengan video dan kamera?','Belum ada datanya di laporan. Isi jawaban ini setelah pengujian selesai.')])
d.save('/home/user/AdipKharis/TA_KOIN/laporan/draf/Catatan_Belajar_Presentasi.docx')
