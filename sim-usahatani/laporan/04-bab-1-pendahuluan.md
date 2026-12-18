# BAB I PENDAHULUAN

> Bagian bertanda **[isi nanti]** menunggu hasil wawancara dengan pemilik lahan (lihat `05-pertanyaan-untuk-bapak.md`).

## 1.1 Latar Belakang

Digitalisasi itu sendiri mengacu pada penggunaan berbagai teknologi dan data digital dengan tujuan agar bisa efektif dan efisien dalam meningkatkan proses kegiatan yang ada. Digitalisasi pertanian menjadi keniscayaan dalam membangun pertanian saat ini dikarenakan kebutuhan akan pangan semakin meningkat sementara lahan pertanian semakin menyusut. Tujuan dari adanya digitalisasi pertanian diharapkan dapat meningkatkan ketidakefektifan jalur pemasaran yang telah ada selama ini, selain itu petani diharapkan dapat lebih mengetahui dan transparansi terhadap informasi seputar harga-harga produk pertanian, kondisi pasar, bahan baku dan perkembangan pasar atau pertaniannya agar petani lebih efisien dan mewujudkan kemandirian petani (Johan dkk., 2022).

Sistem Informasi Manajemen (M.I.S.) adalah pada dasarnya berkaitan dengan pengolahan data menjadi informasi. Untuk tujuan penelitian ini, MIS dapat didefinisikan sebagai sistem yang menyediakan manajemen dengan informasi yang akurat dan tepat waktu yang diperlukan untuk memfasilitasi proses pengambilan keputusan dan memungkinkan organisasi perencanaan, pengendalian, dan fungsi operasional harus dilaksanakan secara efektif. Dengan cara ini, MIS adalah bagian dari keseluruhan kegiatan perencanaan dan pengendalian yang mencakup penerapan manusia, teknologi, dan prosedur organisasi (Syahputra dkk., 2022).

Untuk mencapai tujuan tersebut petani selalu memperhitungkan untung ruginya walaupun tidak secara tertulis. Petani tidak dapat memahami pentingnya pembukuan dan analisis usahatani. Keadaan ini disebabkan oleh rendahnya tingkat perilaku, sikap, pengetahuan dan keterampilan petani terkait akuntansi dan analisis usahatani (Septiadi dkk., 2021).

Menurut Hermawan dkk. (2022), pada desa sidodadi belum memiliki sistem pengelolaan keuangan hasil panen pertanian, disana masih menggunakan pencatatan manual dan kebanyakan petani mengeluh sistem tersebut karena banyak kerugian-kerugian yang tidak terduga akan mengakibatkan kegagalan panen atau kurang mendapatkan hasil yang di inginkan oleh para petani. Teknologi yang di gunakan dalam pengembangan sistem keuangan pertanian adalah aplikasi berbasis web. Metode penetitian menggunakan Research and Development (RnD) model waterfall, dengan tahapan Requirements, analisis, desain, coding, testing dan operasi. Hasil Pengujian kelayakan ini didukung berdasarkan hasil pengujian blackbox testing sebesar 90,909%, juga pengujian oleh pengguna dan alhi IT dengan jumlah persentase angket pengujian dengan yang dihasilkan adalah sebesar 85,42% yang dapat disimpulkan bahwa aplikasi keuangan pertanian memasuki kategori “Layak”. Aplikasi ini masih sangat sederhana, maka kedepannya bisa menambah kriteria yang lebih luas guna menghasilkan output yang lebih baik.

Penelitian tersebut belum membahas usaha tani yang menanam beberapa komoditas secara bergiliran dalam satu lahan. Kondisi seperti itu terdapat di Lahan Tegal Miring, Desa Sidomulyo, Kabupaten Batang, dengan luas **[isi nanti]**. Petak utama ditanami padi pada musim hujan dan jagung ketika curah hujan rendah secara bergantian, sedangkan petak kecil di sisinya ditanami pisang. Pekerjaan dilakukan pemilik bersama keluarga, dibantu 2–5 buruh harian saat tanam dan panen, lalu hasil panen dijual kepada pengepul. Pengeluaran selama ini dicatat dengan cara **[isi nanti]**, sehingga biaya tiap musim tanam sulit dipisahkan, biaya bersama seperti pajak lahan belum dibagi ke setiap tanaman, dan tenaga keluarga yang tidak dibayar belum ikut dihitung. Penelitian ini merancang Sistem Informasi Manajemen Keuangan Usaha Tani Padi, Jagung, dan Pisang Berbasis Web Responsif yang memisahkan biaya per komoditas dan per musim tanam, membagi biaya bersama menurut luas petak dan lama tanam, serta membandingkan Harga Pokok Produksi (HPP) dengan harga jual harian dari pengepul.

## 1.2 Rumusan Masalah

Berdasarkan latar belakang yang telah diuraikan, rumusan masalah dalam penelitian ini adalah sebagai berikut:

1. Bagaimana merancang sistem informasi berbasis web responsif untuk mencatat transaksi usaha tani per komoditas dan per musim tanam, termasuk pembagian biaya bersama?
2. Bagaimana merancang fitur pencatatan harga jual harian dari pengepul sebagai acuan nilai jual hasil panen?
3. Bagaimana merancang penyajian HPP, pendapatan, *Revenue Cost Ratio* (R/C *ratio*), dan laporan laba rugi per komoditas untuk mendukung keputusan pemilik lahan?

## 1.3 Tujuan dan Manfaat

### 1.3.1 Tujuan

Sesuai dengan rumusan masalah, tujuan penelitian ini adalah sebagai berikut:

1. Menghasilkan rancangan sistem pencatatan transaksi usaha tani per komoditas dan per musim tanam, termasuk pembagian biaya bersama.
2. Menghasilkan rancangan fitur harga jual harian yang dapat dibandingkan dengan HPP.
3. Menghasilkan rancangan laporan HPP, pendapatan, R/C *ratio*, dan laba rugi per komoditas sebagai pendukung keputusan.

### 1.3.2 Manfaat

Penelitian ini diharapkan memberikan manfaat sebagai berikut:

1. Bagi pemilik lahan, penelitian ini membantu mengetahui keuntungan setiap komoditas dan memberikan acuan harga saat menjual hasil panen kepada pengepul.
2. Bagi penulis, penelitian ini menjadi sarana menerapkan ilmu Sistem Informasi Manajemen, pemodelan *Unified Modeling Language* (UML), dan perancangan antarmuka pada masalah nyata.
3. Bagi akademik, penelitian ini dapat menjadi referensi perancangan sistem informasi keuangan untuk usaha tani yang menanam beberapa komoditas dalam satu lahan.

## 1.4 Batasan Masalah

Agar pembahasan lebih terarah, penelitian ini dibatasi pada hal-hal berikut:

1. Studi kasus dilakukan di Lahan Tegal Miring, Desa Sidomulyo, Kabupaten Batang.
2. Komoditas yang dicakup adalah padi **[konfirmasi: padi gogo?]** dan jagung yang ditanam bergiliran, serta pisang sebagai komoditas pelengkap.
3. Periode analisis padi dan jagung adalah per musim tanam, sedangkan pisang per tahun.
4. Biaya bersama dibagi berdasarkan luas petak dan lama musim tanam.
5. Upah buruh harian dihitung sebagai biaya tunai, sedangkan tenaga kerja keluarga dihitung sebagai biaya yang diperhitungkan.
6. Harga jual harian diisi secara manual oleh pemilik berdasarkan informasi dari pengepul.
7. Pengguna sistem terdiri atas dua aktor, yaitu Admin dan Pemilik Kebun. Sistem diakses melalui peramban dan memerlukan koneksi internet.
8. Penelitian dibatasi pada perancangan berupa *use case diagram*, *activity diagram*, dan desain antarmuka di Figma, ditambah purwarupa web sederhana sebagai bukti bahwa rancangan dapat dijalankan. Sistem belum diuji pada banyak pengguna.
