# Episode 01: Kebun yang Hangus dalam Semalam (naskah v6: dipangkas untuk durasi 1–2 menit)

Menggantikan `naskah_v5.md`. Isi, label sumber, dan 2 kartu ayat sama; kalimat dipadatkan supaya durasi ±1:50 (v5 ±2:20). Yang dibuang: "Kita mundur sedikit", "Mereka nggak tahu apa-apa", "jalan pelan-pelan", "Sampai ada yang bilang", dan pengulangan di bagian relate.

- **Kisah:** QS Al-Qalam (68): 17–33 · **Durasi:** ±105–115 detik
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

Dulu kebun itu punya seorang bapak yang saleh. Tiap panen, orang-orang miskin dia panggil, bagiannya dikasih langsung di tempat.

Bapaknya meninggal, kebunnya diwarisin ke anak-anaknya. Panen tahun itu bagus banget, dan mulailah mereka ngitung. Kalau dibagi, berkurang. Kalau nggak, semuanya masuk kantong sendiri.

Cuma satu yang nggak setuju, tapi kalah suara. Mereka bersumpah: besok pagi-pagi kita petik semuanya. Tanpa ngucap insya Allah.

Malam itu, waktu mereka tidur pulas, kebunnya ditimpa bencana dari Allah. Subuh mereka saling bangunin, jalan sambil bisik-bisik. Bisikan itu diabadikan Al-Qur'an... Pada hari ini, jangan sampai ada orang miskin masuk ke dalam kebunmu.

Begitu nyampe, mereka bengong. "Kayaknya kita salah jalan." Nggak. Itu kebun mereka.

Saudara yang tadi ngingetin cuma bilang, "Bukankah sudah kubilang, kenapa kalian tidak bertasbih?" Kali ini nggak ada yang ngeles. "Mahasuci Tuhan kami. Sungguh, kami adalah orang-orang yang zalim."

Sekarang kita. Gajian masuk, THR cair, bonus keluar, dan bisikan yang sama muncul: "Ini kan hasil kerja gue sendiri, ngapain dibagi-bagi." Padahal di rezeki yang kita pegang, ada hak orang lain.

Jadi coba jujur... tiap rezeki datang, bisikan apa yang paling sering kamu dengar di kepala sendiri?
```

Panjang: 1524 karakter (sisa kuota ElevenLabs 2.508). 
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
