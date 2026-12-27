// Panduan posisi koin (seperti Face ID). Deteksi kasar di browser supaya cepat; pembacaan nominal tetap di server.
// cariKoin: RGBA gambar kecil (sisi panjang 320) -> daftar {x, y, r} dalam piksel gambar kecil.
function cariKoin(rgba, W, H) {
  const g = new Float32Array(W * H), e = new Uint8Array(W * H), m = new Uint8Array(W * H);
  for (let i = 0; i < W * H; i++) g[i] = 0.299 * rgba[i*4] + 0.587 * rgba[i*4+1] + 0.114 * rgba[i*4+2];
  for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {       // tepi (Sobel)
    const i = y * W + x, a = g[i-W-1], b = g[i-W], c = g[i-W+1], d = g[i-1], f = g[i+1], h = g[i+W-1], k = g[i+W], l = g[i+W+1];
    if (Math.abs(c + 2*f + l - a - 2*d - h) + Math.abs(h + 2*k + l - a - 2*b - c) > 70) e[i] = 1;
  }
  for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {       // tebalkan agar satu koin menyatu
    const i = y * W + x; if (e[i]) for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) m[i + dy*W + dx] = 1;
  }
  const hasil = [], pendek = Math.min(W, H), tumpuk = [];
  for (let s = 0; s < W * H; s++) {
    if (m[s] !== 1) continue;
    let x0 = W, x1 = 0, y0 = H, y1 = 0, n = 0; tumpuk.push(s); m[s] = 2;
    while (tumpuk.length) {
      const i = tumpuk.pop(), x = i % W, y = (i - x) / W; n++;
      if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
      for (const j of [x > 0 ? i-1 : -1, x < W-1 ? i+1 : -1, i-W, i+W]) if (j >= 0 && j < W*H && m[j] === 1) { m[j] = 2; tumpuk.push(j); }
    }
    const lb = x1 - x0 + 1, tg = y1 - y0 + 1, sisi = Math.max(lb, tg);
    if (x0 <= 1 || y0 <= 1 || x1 >= W - 2 || y1 >= H - 2) continue;                    // menyentuh tepi bingkai
    if (sisi < 0.07 * pendek || sisi > 0.75 * pendek) continue;                         // terlalu kecil atau besar
    if (sisi > 1.45 * Math.min(lb, tg) || n < 0.35 * lb * tg) continue;                // bukan bentuk bulat berisi
    hasil.push({ x: (x0 + x1) / 2, y: (y0 + y1) / 2, r: sisi / 2 });
  }
  const besar = Math.max(0, ...hasil.map(k => k.r));
  return hasil.filter(k => k.r >= 0.48 * besar);   // bintik jauh lebih kecil dari koin lain: bukan koin
}
// Petunjuk geser: semua koin harus berada di dalam lingkaran (cx, cy, R). Kembalikan null bila sudah pas.
function arahGeser(koin, cx, cy, R) {
  let jauh = null, lebih = 0;
  for (const k of koin) { const l = Math.hypot(k.x - cx, k.y - cy) + k.r - R; if (l > lebih) { lebih = l; jauh = k; } }
  if (!jauh) return null;
  if (koin.some(k => k.r > 0.8 * R)) return 'DEKAT';         // koin memenuhi lingkaran: bukan soal geser
  const dx = jauh.x - cx, dy = jauh.y - cy;
  return Math.abs(dx) > Math.abs(dy) ? (dx < 0 ? 'KANAN' : 'KIRI') : (dy < 0 ? 'BAWAH' : 'ATAS');
}
if (typeof module !== 'undefined') module.exports = { cariKoin, arahGeser };
