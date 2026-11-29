// Ohhiyaa! oh15 — BENAR/BOHONG: "rambut sekepala tumbuh setahun disambung lebih tinggi dari Everest". Format: benar-bohong · Alur: tangga · Jawaban: BENAR (hasil oh_format.py oh15).
// ±15 cm/tahun (AAD) × ≥80.000 helai (StatPearls/NCBI) = 12.000 m = ±12 km (≈ 14,5× Burj Khalifa 828 m; ≈ 1,36× Everest 8.849 m). Skala visual TIDAK linier → chip 'Ilustrasi skala'.
KEYWORDS = new Set(['rambut', 'helai', 'everest', 'burj', 'khalifa', 'benar', 'bohong', 'ohhiyaa', 'kilometer']);
window.EXTRA_SFX = [];
TOY.rambut = () => {   // seikat helai rambut di atas alas kecil
  const G = new THREE.Group(), c = PLASTIK('#3B2A22', { rough: 0.6 });
  const base = cyl(0.2, 0.22, 0.06, PLASTIK('#FFC93C'), { ol: 0.006 }); base.position.y = 0.03; G.add(base);
  for (let i = 0; i < 14; i++) { const a = rnd(i) * 6.28, r = rnd(i + 3) * 0.14, s = cyl(0.012, 0.012, 0.3 + rnd(i + 5) * 0.12, c, {}); s.position.set(Math.cos(a) * r, 0.2, Math.sin(a) * r); s.rotation.z = (rnd(i + 8) - 0.5) * 0.25; G.add(s); }
  return G;
};
const HG = [[0, 0], [828, 2.4], [8849, 6.8], [12000, 9.2]];
const vis = m => { for (let i = 0; i < HG.length - 1; i++) if (m < HG[i + 1][0]) return lerp(HG[i][1], HG[i + 1][1], (m - HG[i][0]) / (HG[i + 1][0] - HG[i][0])); return 9.2; };
const RISE = () => [[CUT[3], 0], [at('Burj'), 828], [at('Everest', 1), 8849], [CUT[4], 10500]];
const tower = m => towerOf('rambut', vis(m), { w: 0.9, c1: '#5A4036', c2: '#1E1410' });
function landmark() {
  place(toy('pencakar', 'b'), -1.7, 0, -1.0, 0.2, 1.05);
  place(toy('gunung', 'everest'), 4.0, 0, -7.5, -0.2, 6.8 / 1.4);
}

function scene(t) {
  const k = beatOf(t);
  studio(['studio', 'mint', 'langit', 'langit', 'angkasa', 'studio'][k]);
  if (k === 0) {                                   // hook: klaim
    const P = toy('rambut'); place(P, 0.3, 0, 0.6, 0.3, 2.0); muncul(P, t, 0.1);
    place(toy('gunung', 'everest'), 1.5, 0, -1.6, 0.2, 1.1);
    ohi(t, { x: -1.2, z: 1.4, ry: 0.4, expr: 'mikir', s: 0.75 });
    shot(t, 0, CUT[1], [0, 2.0, 5.8], [0.2, 0.8, 0.2], { push: 0.15 });
    card(['KATANYA...', 'rambut sekepala setahun disambung', 'lebih tinggi dari Everest'], 540, 380, 0.15, { size: 52, w: 940 });
  } else if (k === 1) {                            // BENAR / BOHONG
    place(toy('rambut'), -1.0, 0, 0.5, 0.4, 1.7); place(toy('gunung', 'everest'), 1.4, 0, -1.0, 0.2, 1.0);
    ohi(t, { x: 0, z: -0.2, expr: 'mikir', s: 0.8 });
    shot(t, CUT[1], CUT[2], [0, 1.5, 4.5], [0, 0.8, 0], { push: 0.1 });
    tebak(at('Benar'), CUT[2] - 0.1, { y: 250, txt: 'BENAR / BOHONG?', opsi: ['BENAR', 'BOHONG'] });
  } else if (k === 2) {                            // satuan: 15 cm/tahun, 80.000 helai
    const ts = at('delapan');
    if (t < ts - 0.1) {
      place(toy('rambut'), 0, 0, 0, 0.2, 1.8); place(toy('penggaris'), 0, 0, 0.6, 0, 0.45);
      shot(t, CUT[2], ts, [0.2, 1.6, 3.6], [0, 0.3, 0.2], { push: 0.2 });
      angka('± 15 CM / TAHUN', 330, at('lima'), { sub: 'rambut tumbuh (AAD)', col: '#8E5A3A', t1: ts - 0.1, size: 100 });
    } else {
      grow(stack('rambut', 36, { cols: 4, rows: 3, gap: 0.8, layer: 0.5 }), t, ts - 0.1, CUT[3] - 0.3, 0, 0, 1.0);
      shot(t, ts - 0.2, CUT[3], [0, 2.4, 5.0], [0, 0.5, 0], { eye2: [0.5, 3.0, 6.0], target2: [0, 0.5, 0] });
      angka('≥ 80.000 HELAI', 330, ts, { sub: 'batas bawah rambut kulit kepala (StatPearls)', col: '#FF6FAE', size: 104 });
      chip('Ilustrasi skala', 540, 1640, ts, { size: 40, bg: '#FFFFFF' });
    }
  } else if (k === 3) {                            // tangga: Burj Khalifa → Everest
    landmark();
    const h = vis(hOf(t, RISE())); tower(hOf(t, RISE())).position.set(0, 0, 0);
    ohi(t, { x: -0.95, z: 0.8, ry: 0.4, expr: 'kaget', s: 0.45 });
    garisCepat(CUT[3] + 0.4, CUT[4] - 0.2); follow(h);
    tangga([{ label: '1 tahun', sub: '15 cm × 80.000', t: CUT[3] + 0.1 }, { label: 'Burj Khalifa', sub: '828 m', t: at('Burj') }, { label: 'Everest', sub: '8.849 m', t: at('Everest', 1) }], { t1: CUT[4] });
    chip('Ilustrasi skala', 540, 1640, CUT[3] + 0.2, { size: 40, bg: '#FFFFFF' });
  } else if (k === 4) {                            // BENAR! ±12 km → OHHIYAA!
    landmark();
    const m = hOf(t, [[CUT[4], 10500], [at('Dua') + 0.6, 12000]]); tower(m).position.set(0, 0, 0);
    ohi(t, { x: 5.2, z: 8, ry: -0.6, expr: 'kaget', s: 2.6, jump: t > at('Ohhiyaa') - 0.2 });
    const up = seg(t, CUT[4], at('Dua') + 0.6);
    shot(t, CUT[4], CUT[5], [0, 5 + up * 3, 20 + up * 5], [0, 5 + up * 3, 0], { eye2: [0, 9, 26], target2: [0, 8, 0] });
    jawab(at('benar', 1), 'Jawaban: BENAR!', { col: '#2FBF71' });
    angka('± 12 KM', 330, at('Dua'), { sub: '80.000 helai × 15 cm', col: '#FF6FAE', t1: at('Ohhiyaa') - 0.1 });
    chip('≈ 1,4× Gunung Everest', 540, 560, at('Dua') + 0.8, { size: 60, bg: '#FFC93C', t1: at('Ohhiyaa') - 0.1 });
    ohhiyaa(at('Ohhiyaa'), { y: 860 });
  } else {                                         // personal + loop
    const P = toy('rambut'); place(P, 0.9, 0, 0.7, -0.4, 2.2); muncul(P, t, CUT[5] + 0.3);
    ohi(t, { x: -0.7, z: 0.8, ry: 0.2, expr: 'mikir', s: 0.85, point: t > at('Jadi') });
    shot(t, CUT[5], DURATION, [0, 1.6, 5.6], [0, 0.7, 0.2], { push: 0.1 });
    angka('1 KEPALA · 1 TAHUN', 330, at('satu'), { sub: 'rambutmu = 12 km', col: '#8E5A3A', size: 90, t1: at('Jadi') - 0.1 });
    chip('Benar atau bohong?', 540, 520, at('benar', 2), { size: 84, bg: '#FF6FAE', fg: '#fff' });
  }
}
