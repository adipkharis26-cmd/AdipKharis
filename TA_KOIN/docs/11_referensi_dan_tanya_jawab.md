# Bahan presentasi: cara kerja, referensi, dan tanya jawab

## 1. Alur dari awal sampai akhir

| Langkah | Yang terjadi | Kode |
|---|---|---|
| 1 | Browser mengambil gambar kamera, mengecilkannya ke 1280 piksel, lalu mengirimnya ke server | `web/index.html`, `bingkai()` |
| 2 | YOLOv13 mencari letak koin dan kelasnya: rp100, rp200, rp500, rp1000, atau sisi_garuda | `app/detektor.py` |
| 3 | Diameter tiap koin diukur dalam piksel dengan mencocokkan lingkaran pada tepinya | `app/diameter.py`, `ukur()` |
| 4 | Jarak dihitung dari koin yang nominalnya sudah terbaca | `app/jarak.py`, `cari_jarak()` |
| 5 | Dengan jarak itu, diameter koin lain dihitung dalam mm | `app/jarak.py`, `cari_diameter()` |
| 6 | Sisi Garuda diberi nominal yang diameternya paling dekat, selisih paling besar 4% | `app/jarak.py`, `nominal_dari_diameter()` |
| 7 | Koin yang yakin dijumlahkan, yang ragu ditampilkan bersama alasannya | `app/jarak.py`, `baca()` |
| 8 | Browser menampilkan jarak dan total, lalu mengulang dari langkah 1 | `web/index.html`, `putar()` |

## 2. Rumus jarak

Benda yang makin jauh terlihat makin kecil, dan perbandingannya tetap (kesamaan segitiga):

    piksel / fokus = diameter asli / jarak

Dari satu persamaan itu didapat tiga rumus:

| Yang dicari | Rumus | Dipakai saat |
|---|---|---|
| fokus | piksel x jarak / diameter | kalibrasi, sekali per kamera |
| jarak | diameter x fokus / piksel | nominal koin sudah terbaca |
| diameter | piksel x jarak / fokus | jarak sudah diketahui |

"Piksel" di sini adalah diameter koin dibagi sisi panjang gambar.

**Contoh hitung.** Fokus kamera 0,64. Koin Rp500 (27 mm) terlihat 134 piksel pada gambar 1280 piksel, jadi 134 / 1280 = 0,1047.

- Jarak = 27 x 0,64 / 0,1047 = 165 mm = 16,5 cm.
- Pada jarak yang sama, koin sisi Garuda terlihat 114 piksel, jadi 0,0891.
- Diameternya = 0,0891 x 165 / 0,64 = 23,0 mm. Yang paling dekat adalah Rp100 (23 mm).

| Koin | Diameter |
|---|---|
| Rp100 aluminium | 23,0 mm |
| Rp1000 | 24,15 mm |
| Rp200 aluminium | 25,0 mm |
| Rp500 aluminium | 27 mm |

Sumber: situs Bank Indonesia, halaman Gambar Uang (Rp100 emisi 1999, Rp200 dan Rp500 emisi 2003, Rp1000 emisi 2010), diakses 2 Januari 2027. Hasil ukur penggaris peneliti: 23, 25, 27, dan 24 mm.

## 3. Referensi kode dan yang diubah

| Acuan | Yang diambil | Lisensi |
|---|---|---|
| [Asadullah-Dal17/Yolov4-Detector-and-Distance-Estimator](https://github.com/Asadullah-Dal17/Yolov4-Detector-and-Distance-Estimator), berkas `DistanceEstimation.py` | fungsi `focal_length_finder` dan `distance_finder`, serta alur deteksi, lebar, lalu jarak | tidak dicantumkan |
| [PyImageSearch, Rosebrock 2015](https://pyimagesearch.com/2015/01/19/find-distance-camera-objectmarker-using-python-opencv/) | penjelasan kesamaan segitiga | artikel |
| [iMoonLab/yolov13](https://github.com/iMoonLab/yolov13) | arsitektur dan kode YOLOv13 | AGPL-3.0 |
| [OpenVINO](https://github.com/openvinotoolkit/openvino) | mesin hitung supaya lebih cepat | Apache-2.0 |

Karena repo pertama tidak mencantumkan lisensi, kodenya tidak disalin. Rumusnya ditulis ulang dan sumbernya disebut.

| Bagian | Repo acuan | Aplikasi ini |
|---|---|---|
| Objek | orang dan HP | uang logam Rupiah |
| Model | YOLOv4-tiny siap pakai | YOLOv13 yang dilatih dengan foto koin sendiri |
| Ukuran | lebar kotak YOLO | diameter lingkaran koin |
| Fokus | piksel, terikat resolusi | relatif, tetap berlaku bila resolusi berubah |
| Kalibrasi | foto acuan ditulis di kode | tombol di web, disimpan per kamera |
| Warna | tidak dipakai | membedakan Rp500 kuning dari Rp1000 |
| Hasil | jarak saja | jarak, diameter mm, nominal sisi Garuda, dan total |
| Pengaman | tidak ada | kunci jarak, peringatan bergeser, koin ragu tidak dijumlahkan |

## 4. Hasil uji

Jalankan sendiri dari `TA_KOIN/app`: `..\..\venv\Scripts\python.exe uji_jarak.py --lengkap`

Data: 35 foto (14 dari `UJI FOTO BARU`, 21 dari `UJI JARAK`). Dua foto lain dipakai untuk mengunci jarak dan tidak dinilai.
Benar berarti total rupiah tepat dan tidak ada koin yang ditandai ragu.

| Kondisi, jarak terkunci | Benar | Ditandai ragu | Salah tanpa tanda |
|---|---|---|---|
| Foto asli | 31 | 4 | 0 |
| Diputar 90 derajat | 31 | 3 | 1 |
| Diputar 180 derajat | 31 | 3 | 1 |
| Gelap (terang x 0,5) | 31 | 4 | 0 |
| Terang (x 1,3) | 31 | 4 | 0 |
| Buram | 21 | 13 | 1 |
| Berderau | 29 | 6 | 0 |
| Simulasi jarak x 1,3 | 29 | 6 | 0 |
| Simulasi jarak x 1,6 | 22 | 12 | 1 |
| Simulasi jarak x 2 | 21 | 11 | 3 |

Tanpa kunci, foto asli yang benar hanya 9 dari 35 dan 26 ditandai ragu, karena kebanyakan foto hanya berisi sisi Garuda.
Kecepatan di laptop (Core i5-10210U, tanpa GPU): sekitar 1,8 pembacaan per detik. Cara lama umumnya 3 sampai 8 detik per foto.

### Yang belum diuji, isi sebelum presentasi

Ketelitian cm belum pernah dibandingkan dengan penggaris. Kalibrasi di 15 cm, lalu pindahkan kamera dan catat:

| Jarak penggaris | Jarak di web | Selisih |
|---|---|---|
| 10 cm | | |
| 15 cm | | |
| 20 cm | | |
| 25 cm | | |
| 30 cm | | |

## 5. Tanya jawab

**Bagaimana satu kamera bisa tahu jarak?**
Karena ukuran asli koin sudah diketahui. Kamera tidak mengukur jarak secara langsung. Aplikasi membandingkan ukuran koin di gambar dengan ukuran aslinya.

**Mengapa perlu kalibrasi?**
Tiap kamera punya panjang fokus berbeda. Dengan satu koin pada jarak yang sudah diukur, fokusnya bisa dihitung. Cukup sekali per kamera.

**Kalau belum dikalibrasi, apakah nominalnya salah?**
Tidak. Yang meleset hanya angka cm. Nominal sisi Garuda memakai fokus yang sama dua kali, saat menghitung jarak dan saat menghitung diameter, sehingga pengaruhnya saling menghapus.

**Mengapa sisi Garuda sendirian tidak langsung dibaca?**
Rp100 yang dekat dan Rp500 yang agak jauh terlihat sama besar. Dari satu gambar tidak ada cara membedakannya, jadi jarak harus diketahui dulu dari koin sisi angka.

**Mengapa jaraknya dikunci?**
Setelah kamera diam di dudukan, jaraknya tidak berubah. Jarak dari satu koin Rp500 bisa dipakai untuk koin berikutnya, termasuk yang hanya terlihat sisi Garudanya.

**Apakah ini masih YOLOv13, atau hanya mengukur lingkaran?**
YOLOv13 menemukan koin, membaca nominal sisi angka, dan mengenali sisi Garuda. Ukuran hanya dipakai untuk hal yang tidak bisa dilihat dari gambar, yaitu nominal sisi Garuda, dan untuk memeriksa hasil model.

**Mengapa toleransinya 4%?**
Diameter Rp100, Rp200, dan Rp500 berbeda sekitar 8 sampai 9%. Batas 4% kira-kira setengahnya, sehingga satu koin tidak bisa cocok dengan dua nominal.

**Mengapa Rp1000 tidak dipakai untuk menentukan jarak?**
Model kadang membaca sisi Garuda Rp500 sebagai Rp1000. Kalau itu dijadikan patokan, semua koin lain ikut salah.

**Apa kelemahannya?**
Kamera harus tegak lurus: pada foto uji, koin di pinggir terlihat sekitar 4% lebih besar karena HP agak miring. Tiga dari empat foto yang ragu disebabkan hal ini. Hasil juga menurun bila gambar buram atau jarak lebih dari sekitar 21 cm.

**Mengapa Rp500 dulu terbaca Rp1000, dan bagaimana diperbaiki?**
Ada dua sebab. Pertama, Rp500 kuning lama berdiameter 24 mm, hampir sama dengan Rp1000, dan tidak ada di data latih. Koin ini dibedakan dari warnanya: perbandingan merah dan biru koin dibagi perbandingan yang sama pada alasnya. Pada foto uji, koin kuning bernilai 2,4 dan koin putih paling tinggi 1,3, sehingga batasnya 1,7. Kedua, Rp500 putih kadang terbaca Rp1000 saat cahaya kuning atau buram. Setelah jarak dikunci, ukurannya (27,2 mm dan 24,1 mm) menentukan mana yang benar. Batas warna baru didasarkan pada satu keping kuning, dan alasnya harus polos putih atau abu-abu. Rp500 kuning emisi 1991 sudah ditarik dari peredaran sejak Desember 2023.

**Mengapa Rp200 sisi angka lemah?**
Data latihnya hanya dari satu keping. Bila terbaca Rp100 padahal jarak terkunci, ukurannya tidak cocok dan koin ditandai ragu.

**Apakah foto ujinya memakai koin yang sama dengan data latih?**
Sebagian besar kepingnya sama, tetapi fotonya baru. Jadi yang diuji adalah foto baru, bukan koin baru.

**Apakah kodenya dari AI?**
Jawab apa adanya: rumus dan alurnya mengacu pada repo GitHub di bagian 3, penulisan dan pengujian kodenya dibantu AI, sedangkan data, foto, pelatihan, dan pengujian di alat asli dikerjakan sendiri (sebutkan hanya yang memang Anda kerjakan). Lalu tunjukkan bahwa Anda paham lewat contoh hitung di bagian 2.

## 6. Latihan supaya menguasai

1. Ulangi contoh hitung di bagian 2 dengan angka dari layar Anda sendiri.
2. Ukur diameter koin dengan jangka sorong, ganti `DIAMETER_MM` di `app/jarak.py`, lalu jalankan `uji_jarak.py`.
3. Ubah `TOLERANSI` menjadi 0,02 lalu 0,06, jalankan lagi, dan jelaskan mengapa jumlah ragu dan salah berubah.
