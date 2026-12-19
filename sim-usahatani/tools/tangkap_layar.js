// Tangkapan layar web Catat Tuai untuk gambar BAB IV (subbab 4.3).
//
// Pemakaian (web harus sudah berjalan dengan data contoh, basis data baru):
//   SIM_DB=/tmp/uji.db PORT=5077 python web/app.py      (terminal 1)
//   node tools/tangkap_layar.js http://localhost:5077 assets   (terminal 2)
//
// Hasil: assets/ui-NN-*.png. Gambar satu halaman = versi komputer (kiri) + versi HP (kanan).
// Gambar alur (catat uang keluar, panen dan jual) = beberapa layar HP berurutan.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const [BASE = 'http://localhost:5077', OUT = 'assets'] = process.argv.slice(2);
const TMP = fs.mkdtempSync(path.join(require('os').tmpdir(), 'catattuai-'));
const PC = { width: 1280, height: 800 }, HP = { width: 360, height: 780 };

async function masuk(p, user) {
  await p.goto(BASE + '/login');
  await p.fill('[name=username]', user);
  await p.fill('[name=password]', 'tani123');
  await p.click('button[type=submit]');
  await p.waitForLoadState('networkidle');
}

async function foto(p, nama) {
  await p.waitForTimeout(350);
  const f = path.join(TMP, nama + '.png');
  await p.screenshot({ path: f });
  return f;
}

// susun beberapa gambar berjajar dengan sedikit jarak, lalu simpan sebagai satu PNG
async function susun(b, berkas, keluar) {
  const img = berkas.map((f) => `<img src="data:image/png;base64,${fs.readFileSync(f).toString('base64')}">`).join('');
  const p = await b.newPage({ viewport: { width: 400, height: 400 }, deviceScaleFactor: 1 });
  await p.setContent(`<style>body{margin:0;background:#fff}div{display:inline-flex;gap:28px;padding:16px;align-items:flex-start}
    img{height:1200px;border:2px solid #D8E2DA;border-radius:10px}</style><div>${img}</div>`);
  await p.waitForTimeout(200);
  const kotak = await p.$('div');
  await kotak.screenshot({ path: path.join(OUT, keluar) });
  await p.close();
  console.log('OK:', path.join(OUT, keluar));
}

(async () => {
  const b = await chromium.launch({ args: ['--lang=id-ID'] });
  const sesi = {};
  for (const [alat, vp, skala] of [['pc', PC, 1.5], ['hp', HP, 2]]) {
    const ctx = await b.newContext({ viewport: vp, deviceScaleFactor: skala, locale: 'id-ID' });
    const p = await ctx.newPage();
    const s = (sesi[alat] = {});
    await p.goto(BASE + '/login');
    s.masuk = await foto(p, alat + '_masuk');
    await masuk(p, 'bapak');
    for (const [n, u] of [['beranda', '/'], ['harga', '/harga'], ['laporan', '/laporan'], ['riwayat', '/catatan'],
                          ['menu', '/catat/menu'], ['akun', '/akun'], ['musim', '/musim']]) {
      await p.goto(BASE + u);
      s[n] = await foto(p, alat + '_' + n);
    }
    // Ubah dan Hapus catatan: buka catatan pertama di Riwayat
    await p.goto(BASE + '/catatan');
    await p.click('a.m >> nth=0');
    await p.waitForLoadState('networkidle');
    s.ubah = await foto(p, alat + '_ubah');
    await p.click('[data-tanya]');
    s.hapus = await foto(p, alat + '_hapus');

    if (alat === 'hp') {
      // alur Catat Uang Keluar
      await p.goto(BASE + '/catat');
      s.k1 = await foto(p, 'k1');
      await p.click('text=Pupuk');
      s.k2 = await foto(p, 'k2');
      await p.fill('#jumlah', '150000');
      await p.click('section.aktif [data-lanjut]');
      s.k3 = await foto(p, 'k3');
      await p.click('section.aktif button[type=submit]');
      await p.waitForLoadState('networkidle');
      s.k4 = await foto(p, 'k4');
      // alur Catat Panen dan Jual
      await p.goto(BASE + '/catat/panen');
      s.p1 = await foto(p, 'p1');
      await p.click('section.aktif label:has-text("Jagung")');
      await p.waitForTimeout(300);
      await p.fill('#kg', '500');
      s.p2 = await foto(p, 'p2');
      await p.click('section.aktif [data-lanjut]');
      s.p3 = await foto(p, 'p3');
      await p.click('section.aktif button[type=submit]');
      await p.waitForLoadState('networkidle');
      s.p4 = await foto(p, 'p4');
    }
    await p.goto(BASE + '/keluar');
    await masuk(p, 'admin');
    s.pengguna = await foto(p, alat + '_pengguna');
    await p.goto(BASE + '/petak');
    s.petak = await foto(p, alat + '_petak');
    await ctx.close();
  }
  const { pc, hp } = sesi;
  const dua = (k) => [pc[k], hp[k]];
  await susun(b, dua('masuk'), 'ui-01-masuk.png');
  await susun(b, dua('beranda'), 'ui-02-beranda.png');
  await susun(b, [hp.k1, hp.k2, hp.k3, hp.k4], 'ui-03-catat-uang-keluar.png');
  await susun(b, [hp.p1, hp.p2, hp.p3, hp.p4], 'ui-04-catat-panen-jual.png');
  await susun(b, dua('harga'), 'ui-05-isi-harga.png');
  await susun(b, dua('laporan'), 'ui-06-laporan.png');
  await susun(b, dua('riwayat'), 'ui-07-riwayat.png');
  await susun(b, [pc.ubah, hp.ubah, hp.hapus], 'ui-08-ubah-hapus.png');
  await susun(b, dua('musim'), 'ui-09-musim.png');
  await susun(b, dua('pengguna'), 'ui-10-pengguna.png');
  await susun(b, dua('petak'), 'ui-11-petak.png');
  await b.close();
})().catch((e) => { console.error(e); process.exit(1); });
