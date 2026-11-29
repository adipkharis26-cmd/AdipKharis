# Episode 01: Kebun yang Hangus dalam Semalam (naskah v5, final untuk render penuh)

Menggantikan `naskah_v4.md`. Perubahannya: **hanya 2 kartu ayat** (yang jadi inti cerita), dan **arti ayat dibacakan narator kata per kata** sama dengan kartu (karaoke), supaya penonton tidak harus memilih antara mendengar atau membaca.

- **Kisah:** QS Al-Qalam (68): 17–33 · **Durasi:** ±85–95 detik
- **Suara:** Hanif – Friendly (`z74Ral4W13U7aC4c0rKy`), model `eleven_v4`, `language_code: id`, endpoint `/with-timestamps`
- **Benang merah:** kata **"bisikan"**.
- **Hadis:** tidak dipakai.

## Kartu ayat (maksimal 2)

| Kartu | Ayat | Teks yang dibacakan narator = teks di kartu | Posisi | Alasan |
|---|---|---|---|---|
| 1 | QS 68:20 (potongan) | "…hitam seperti malam yang gelap gulita…" | atas, latar **tidak** diredupkan (momen reveal visual) | Akibat, dipakai di hook |
| 2 | QS 68:24 | "Pada hari ini jangan sampai ada orang miskin masuk ke dalam kebunmu." | atas, latar diredupkan | **Inti cerita**: bisikan yang jadi benang merah |

Ayat lain (17–18, 19, 26, 28, 29) **diceritakan lewat narasi dan subtitle biasa**, tanpa kartu. Kutipan ucapan tokoh di ayat 28–29 tetap mengikuti terjemahan Kemenag.

## Narasi (teks persis untuk ElevenLabs)

```
Ada satu keluarga, kebunnya lagi lebat-lebatnya. Subuh-subuh mereka berangkat mau panen, jalan diem-diem, sambil bisik-bisik. Tapi pas nyampe, kebunnya udah hitam, seperti malam yang gelap gulita.

Assalamualaikum. Kisah ini ada di Al-Qur'an, surah Al-Qalam.

Kita mundur sedikit. Dulu kebun itu punya seorang bapak yang saleh. Setiap musim panen, dia manggil orang-orang miskin ke kebunnya, terus bagian mereka dia kasih langsung di tempat.

Bapaknya meninggal, kebunnya diwarisin ke anak-anaknya. Dan tahun itu, panennya lagi bagus-bagusnya. Di sinilah mulai ada yang ngitung. Kalau dibagi kayak zaman bapak, hasilnya berkurang. Kalau nggak dibagi, semuanya masuk kantong sendiri.

Cuma satu dari mereka yang nggak setuju. Dia sempat ngingetin, tapi kalah suara. Akhirnya mereka bersumpah: besok pagi-pagi kita petik semuanya. Sumpahnya tanpa ngucap insya Allah.

Malam itu, waktu mereka tidur pulas, kebunnya ditimpa bencana dari Allah. Mereka nggak tahu apa-apa. Subuh mereka saling bangunin, jalan pelan-pelan, sambil bisik-bisik. Bisikan itu diabadikan Al-Qur'an... Pada hari ini, jangan sampai ada orang miskin masuk ke dalam kebunmu.

Begitu nyampe, mereka bengong. Sampai ada yang bilang, "Kayaknya kita salah jalan." Nggak salah jalan. Itu kebun mereka.

Saudara yang dari awal ngingetin cuma ngomong pelan, "Bukankah sudah kubilang, kenapa kalian tidak bertasbih?" Dan kali ini nggak ada lagi yang ngeles. "Mahasuci Tuhan kami. Sungguh, kami adalah orang-orang yang zalim."

Sekarang coba lihat diri kita. Gajian masuk, THR cair, bonus akhir tahun keluar, dan bisikan yang sama muncul lagi: "Ini kan hasil kerja gue sendiri, ngapain dibagi-bagi." Padahal kisah tadi ngingetin, di rezeki yang kita pegang, ada hak orang lain di dalamnya.

Jadi coba jujur... tiap rezeki datang, bisikan apa yang paling sering kamu dengar di kepala sendiri?
```

Perkiraan panjang: ±1.500 karakter. **Render sekali saja**, karena kuota ElevenLabs tinggal sedikit.

## Label sumber per bagian

| Bagian | Label |
|---|---|
| Hook (kebun lebat, berangkat subuh diam-diam, berbisik, kebun hitam) | AYAT 17, 20, 23–24 |
| Ayah saleh membagi panen, diwarisi anak-anak, ditolak, satu saudara mengingatkan | TAFSIR Kemenag 68:17 (+ penyederhanaan) |
| Bersumpah memetik pagi hari tanpa insya Allah | AYAT 17–18 |
| Bencana malam saat mereka tidur | AYAT 19 |
| Saling memanggil, berbisik, ayat 24 | AYAT 21–24 |
| "Kayaknya kita salah jalan" / itu kebun mereka | AYAT 26 + TAFSIR 68:27 |
| "Bukankah sudah kubilang…" / "Mahasuci Tuhan kami…" | AYAT 28–29 |
| Gajian/THR/bonus, pertanyaan penutup | REFLEKSI kreator |
| "ada hak orang lain di dalamnya" | TAFSIR Kemenag 68:31–32 |

## Aturan kenyamanan menonton (wajib)

1. **Satu fokus per saat.** Kartu ayat dan subtitle tidak pernah tampil bersamaan. Ini dicek otomatis per frame dan hasilnya harus 0.
2. **Narator membacakan arti ayat sama persis dengan kartu**, dengan highlight karaoke per kata.
3. **Kartu ayat tetap tampil** sampai selesai dibacakan, ditambah jeda baca ±0,9–1,1 detik. Kalau jeda di audio terlalu pendek, sisipkan hening (lihat `konten/animasi/README.md`).
4. **Latar diredupkan dan efek suara latar dikecilkan** saat kartu ayat inti dibacakan, kecuali saat momen reveal visual.
5. **Hook tanpa kartu ayat yang panjang.** Kartu judul boleh asal 2–4 kata.
