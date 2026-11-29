KEYWORDS = new Set(['dingin', 'bulat', 'jendela', 'api', 'hangat', 'honai', 'kerucut', 'jerami', 'rendah', 'panas', 'menahan', 'pengap', 'pernapasan', 'segar', 'menusuk', 'Baliem']);

window.EXTRA_SFX = [
  { t: 0.0,                       type: 'angin', d: 9.0, gain: 0.45 },
  { t: 0.0,                       type: 'boom',  gain: 0.4 },
  { t: at('api') - 0.1,           type: 'api',   d: 4.0, gain: 0.35 },
  { t: at('menghangatkan') - 0.05, type: 'stamp', d: 0.5, gain: 0.9 },
  { t: at('mengintip') - 0.1,     type: 'langkah', d: 1.0, gain: 0.3 },
  { t: at('honai') - 0.05,        type: 'stamp', d: 0.4, gain: 0.7 },
  { t: at('unggun') - 0.1,        type: 'api',   d: 3.0, gain: 0.35 },
  { t: at('menahan') - 0.05,      type: 'stamp', d: 0.4, gain: 0.8 },
  { t: at('pengap', 1) - 0.1,        type: 'angin', d: 2.0, gain: 0.2 },
  { t: at('pernapasan') - 0.05,   type: 'stamp', d: 0.5, gain: 0.9 },
  { t: at('subuh') - 0.1,         type: 'angin', d: 4.0, gain: 0.35 },
  { t: at('menyalakan') - 0.1,    type: 'api',   d: 2.5, gain: 0.4 },
  { t: at('kabut') - 0.1,         type: 'angin', d: 4.0, gain: 0.4 },
];

const SKIN2 = '#7A4E34';
// Pak Wenda (Dani): ikat kepala merah, kemeja tenun cokelat, uban. Dimas: tamu kota, jaket biru, topi.
const WENDA = makeChar({ skin: SKIN2, shirt: '#6B4A2B', pattern: 'tenun', pat2: '#C8552E', hair: 'grey', hat: 'headband', hatCol: '#C8352E', mustache: true, beardCol: '#BEBEBE' });
const DIMAS = makeChar({ skin: '#B87A4B', shirt: '#2F6FB5', pants: '#3A3F5C', hair: 'black', hat: 'cap', hatCol: '#2A2A2A', glasses: true });

// ── honai: dinding bulat anyaman, atap kerucut jerami tebal, pintu kecil ──
function honai(s = 1) {
  const G = new THREE.Group();
  G.add(at3(cyl(1.05, 1.1, 0.95, texMat('planks', '#9A7040', '#6E4A28', [4, 1]), { ol: 0.012 }, 28), 0, 0.5, 0));
  const roof = cone(1.55, 1.9, texMat('weave', '#D2B96A', '#A98F4A', [6, 3]), { ol: 0.014 }, 28); at3(roof, 0, 1.9, 0); G.add(roof);
  G.add(at3(sph(0.11, '#8A6C3C', { ol: 0.008 }, 10, 8), 0, 2.88, 0));
  G.add(at3(box(0.34, 0.5, 0.06, '#1E140E', { ol: 0.006 }), 0, 0.3, 1.08));
  G.scale.setScalar(s);
  return G;
}
function lembah() {
  const G = new THREE.Group();
  G.add(at3(flat(60, 40, texMat('rumput2', '#6F9548', '#4E7334', [18, 12])), 0, 0, 0));
  const H1 = honai(1), H2 = honai(0.8), H3 = honai(0.9);
  at3(H1, 0, 0, -2.0); at3(H2, -4.2, 0, -4.0, 0, 0.6, 0); at3(H3, 4.6, 0, -4.6, 0, -0.5, 0);
  G.add(H1); G.add(H2); G.add(H3);
  [[-14, -22, 11, 6], [10, -26, 13, 7.5], [-2, -34, 16, 8.5]].forEach(([x, z, r, h], i) => G.add(at3(hill(r, h, i === 2 ? '#3F7A45' : '#4F8A45'), x, 0, z)));
  [[-6, 9, -26], [8, 12, -30]].forEach(([x, y, z], i) => G.add(at3(cloud(1.5 + i * 0.3), x, y, z)));
  G.add(at3(tree(2.4, '#2F7A3A'), -7, 0, -1.0)); G.add(at3(tree(2.2, '#2F7A3A'), 7.2, 0, -1.6));
  G.add(at3(bush(0.35), 2.4, 0, 0.8)); G.add(at3(bush(0.4), -2.8, 0, 0.6));
  return G;
}
const VIL = build('lembah_baliem', lembah);

// ── interior honai (kamera di tengah lingkaran, dinding BackSide) ──
let SMK = 0, FIRE_ON = true;
const SMOKE = [];
const FIRE = prop(PROP.api());
const INT = build('honai_dalam', () => {
  const G = new THREE.Group();
  const wm = texMat('planks', '#8A6038', '#5E3C20', [5, 1]); wm.side = THREE.BackSide;
  const rm = texMat('weave', '#B89A55', '#8A6C3C', [6, 3]); rm.side = THREE.BackSide;
  G.add(at3(cyl(2.4, 2.4, 1.4, wm, { cast: false, recv: false }, 28), 0, 0.7, 0));
  G.add(at3(cone(2.7, 2.6, rm, { cast: false }, 28), 0, 2.7, 0));
  G.add(at3(cyl(2.4, 2.4, 0.05, texMat('weave', '#B79A58', '#8A6C3C', [4, 4]), { cast: false }, 28), 0, 0.01, 0));
  for (let i = 0; i < 6; i++) { const a = i * 1.05; G.add(at3(stone(0.14), Math.cos(a) * 0.38, 0.06, Math.sin(a) * 0.38)); }
  [[0, 0, 0.0], [0, 0, 1.0]].forEach(([x, y, a]) => G.add(at3(cyl(0.035, 0.035, 0.7, '#4A2E1A', { cast: false }, 6), 0.0, 0.1, 0, 0.2, a * 1.57, 1.45)));
  const L = new THREE.PointLight(0xff9a40, 2.0, 9); L.position.set(0, 0.7, 0); G.add(L); G.userData.L = L;
  for (let i = 0; i < 9; i++) { const sm = sph(0.3, '#6A6560', { cast: false }, 10, 8); sm.material = mat('#6A6560', { opacity: 0.34, basic: true }); sm.userData.i = i; G.add(sm); SMOKE.push(sm); }
  G.userData.update = t => {
    L.intensity = (FIRE_ON ? 1.7 : 0.1) + Math.sin(t * 11) * 0.15 + Math.sin(t * 17.3) * 0.1;
    SMOKE.forEach((sm, i) => { const k = (t * 0.22 + i / 9) % 1; sm.visible = SMK > 0.02; sm.position.set((rnd(i) - 0.5) * (0.5 + SMK * 2.2) , 0.45 + k * (0.55 + SMK * 0.5), (rnd(i + 3) - 0.5) * (0.5 + SMK * 2.0)); sm.scale.setScalar((0.5 + k * 1.2) * (0.6 + SMK)); sm.material.opacity = 0.14 + SMK * 0.28; });
  };
  return G;
});
const WOOD = prop(grp(at3(cyl(0.04, 0.04, 0.5, '#5A3A22', { ol: 0.006 }, 6), 0, 0, 0, 0, 0, 1.2)));

const DARK = ['#1B2547', '#3B4F86'], DAWN = ['#9FB6D6', '#F2DCC0'], INSKY = ['#1E140E', '#3A2616'];
function hazeFog(k) { if (SCN.fog) { SCN.fog.near = lerp(18, 3.5, k); SCN.fog.far = lerp(60, 22, k); } }
function setV(m, sk, fog) { sky(sk); mood(m); show(VIL); hazeFog(fog || 0); DIMAS.visible = false; WENDA.visible = false; if (sk === DARK) { SUN.intensity = 0.28; HEMI.intensity = 0.5; HEMI.color.setHex(0x8fa4d8); } }
function setI(smk, fire = true) { sky(INSKY); mood('dalam'); show(INT); SMK = smk; FIRE_ON = fire; DIMAS.visible = false; WENDA.visible = false; HEMI.intensity = 0.16; SUN.intensity = 0.0; AMB.intensity = 0.12; if (fire) place(FIRE, 0, 0.06, 0, 0, 0.8); }

const posW = (t, o) => pose(WENDA, t, Object.assign({ x: 1.6, z: 0.9, ry: -0.6 }, o));
const posD = (t, o) => pose(DIMAS, t, Object.assign({ x: -0.5, z: 1.1, ry: 0.5 }, o));
const hookD = (t, o) => pose(DIMAS, t, Object.assign({ x: 0.3, z: 1.4, ry: -0.2, expr: 'shock', arms: 'cross', shake: 0.6 }, o));
const HOOKCU = { side: 0.25, dist: 2.2, up: -0.05 };

function heat(t, a, b, k = 1) {
  ui(tt => { g.save(); g.lineCap = 'round'; g.lineWidth = 9;
    for (let i = 0; i < 5; i++) { const x = 300 + i * 120, ph = (tt * 0.9 + i * 0.37) % 1, y = 980 - ph * 360;
      g.strokeStyle = `rgba(255,150,60,${0.8 * k * Math.sin(ph * Math.PI)})`; g.beginPath(); g.moveTo(x - 14, y + 40); g.quadraticCurveTo(x + 18, y + 10, x - 6, y - 30); g.stroke(); }
    g.restore(); });
}

function scene(t) {
  const k = beatOf(t);
  if (k === 0) {                                   // Hook v4: malam dingin, wajah kaget gemetar + honai bercahaya
    if (t < at('api')) {
      setV('malam', DARK, 0.7);
      if (t < 2.8) { hookD(t, { ry: -0.2 }); closeUp(t, DIMAS, 0, 2.8, Object.assign({ push: 0.08 }, HOOKCU)); }
      else shot(t, 2.8, at('api'), [1.2, 1.5, 4.6], [0.0, 1.0, -2.0], { push: 0.1 });
      chip('Malam · pegunungan Papua', 540, 230, 0.0, { size: 50, t1: at('Tapi') });
      if (t >= at('Tapi')) chip('Rumah bulat tanpa jendela', 540, 230, at('Tapi'), { size: 50 });
    } else {
      setI(0.0); shot(t, at('api'), CUT[1], [0.9, 0.9, 1.5], [0, 0.35, 0], { push: 0.1, fov: 42 });
      chip('Satu api kecil', 540, 230, at('api') - 0.1, { size: 54 });
      bigWord('Hangat!', at('menghangatkan') - 0.05, CUT[1] - 0.05);
    }
  } else if (k === 1) {                            // Konflik: siang, tamu mengintip pintu
    setV('siang', 'desa', 0);
    if (t < at('Pak')) {
      posW(t, { expr: 'smile' });
      posD(t, { walk: true, x: -0.5 - (1 - seg(t, CUT[1], at('mengintip'))) * 1.2, z: 1.1, expr: 'smile', arms: t > at('mengintip') ? 'point' : 'down' });
      shot(t, CUT[1], at('Pak'), [0.2, 1.7, 5.6], [0.4, 1.1, -0.8], { push: 0.08 });
    } else {
      posW(t, { expr: 'smile' }); posD(t, { expr: 'laugh', arms: 'point', talk: true, ry: -0.1 });
      closeUp(t, DIMAS, at('Pak'), CUT[2], { side: 0.5, dist: 2.0, up: 0.15 });
    }
    chip('Tamu dari kota', 540, 230, CUT[1] + 0.1, { size: 50, t1: at('Pak') });
    card(['"Rumah kok', 'tanpa jendela?"'], 540, 1560, at('Pak') - 0.1);
  } else if (k === 2) {                            // Rahasia leluhur: honai, bulat, atap kerucut, pintu kecil, api unggun
    if (t < at('honai', 0) - 0.3) { setV('siang', 'desa', 0); posW(t, { expr: 'talk', talk: true, arms: 'point', ry: -0.2 }); posD(t, { expr: 'flat', arms: 'chin' }); closeUp(t, WENDA, CUT[2], at('honai') - 0.3, { side: 0.4, dist: 1.7, up: 0.1 }); }
    else if (t < at('Bentuknya')) { setV('siang', 'desa', 0); shot(t, at('honai') - 0.3, at('Bentuknya'), [2.6, 1.6, 4.0], [0.0, 1.2, -2.0], { push: 0.1 }); }
    else if (t < at('pintunya', 1)) { setV('siang', 'desa', 0); shot(t, at('Bentuknya'), at('pintunya', 1), [-2.0, 2.8, 2.6], [0.0, 1.8, -2.0], { push: 0.1 }); }
    else if (t < at('Di', 3) - 0.05) { setV('siang', 'desa', 0); shot(t, at('pintunya', 1), at('Di', 3) - 0.05, [0.0, 0.7, 1.8], [0.0, 0.4, -1.0], { push: 0.1, fov: 40 }); }
    else { setI(0.04); shot(t, at('Di', 3) - 0.05, CUT[3], [0.9, 0.9, 1.5], [0, 0.35, 0], { push: 0.1, fov: 42 }); }
    chip('Honai · Lembah Baliem', 540, 240, at('Lembah') - 0.1, { size: 50, t1: at('Bentuknya') });
    chip('Bulat · atap kerucut jerami', 540, 240, at('Bentuknya') - 0.05, { size: 46, t1: at('pintunya', 1) });
    chip('Pintu kecil + rendah', 540, 240, at('pintunya', 1) - 0.05, { size: 50, t1: at('Di', 3) });
    chip('Api unggun di tengah', 540, 240, at('Di', 3), { size: 50 });
  } else if (k === 3) {                            // Sains: panas tertahan
    setV('sore', 'sore', 0.1);
    shot(t, CUT[3], CUT[4], [1.4, 1.5, 4.8], [0.0, 1.3, -2.0], { push: 0.08 });
    heat(t, CUT[3], CUT[4], seg(t, at('udara') - 0.1, at('udara') + 0.8));
    chip('Panas gampang kabur', 540, 240, at('udara') - 0.1, { size: 50, t1: at('Dinding') });
    chip('Dinding rapat · atap tebal · pintu kecil', 540, 240, at('Dinding') - 0.05, { size: 42, t1: at('Jadi', 1) });
    chip('Panas tertahan di dalam', 540, 240, at('menahan') - 0.1, { size: 50, stamp: true });
  } else if (k === 4) {                            // Lapisan kedua: harga yang dibayar — asap, pengap
    const sm = ease(seg(t, CUT[4] + 1.5, at('pernapasan')));
    setI(sm);
    shot(t, CUT[4], at('Hangat', 1), [1.2, 0.8, 1.5], [0, 0.75, 0], { push: 0.08, fov: 44 });
    if (t >= at('Hangat', 1)) { setI(0.8); shot(t, at('Hangat', 1), CUT[5], [-0.9, 0.8, 1.4], [0.1, 0.75, 0], { push: 0.08, fov: 44 }); }
    chip('Penelitian di honai', 540, 240, at('Penelitian') - 0.1, { size: 50, t1: at('minim') });
    chip('Minim bukaan → udara pengap', 540, 240, at('minim') - 0.1, { size: 46, t1: at('Hangat', 1) });
    chip('Hangat vs segar', 540, 240, at('Hangat', 1) - 0.05, { size: 52, stamp: true });
  } else if (k === 5) {                            // Perubahan: menginap, subuh dingin, honai hangat, belajar api
    if (t < at('Menjelang')) { setI(0.15); posD(t, { x: 0.35, z: 0.3, ry: 3.4, expr: 'closed', arms: 'down' }); DIMAS.visible = true; shot(t, CUT[5], at('Menjelang'), [-0.9, 1.1, -1.0], [0.3, 0.5, 0.1], { push: 0.1, fov: 44 }); }
    else if (t < at('tapi', 2) - 0.2) { setV('siang', DAWN, 0.8); shot(t, at('Menjelang'), at('tapi', 2) - 0.2, [-1.4, 1.5, 4.8], [0.0, 1.2, -2.0], { push: 0.1 }); }
    else if (t < at('Paginya')) { setI(0.1); posD(t, { x: 0.3, z: 0.4, ry: -0.2, expr: 'smile', arms: 'down' }); DIMAS.visible = true; closeUp(t, DIMAS, at('tapi', 2) - 0.2, at('Paginya'), { side: 0.4, dist: 1.5, up: 0.1 }); }
    else { setI(0.1); posD(t, { x: 0.45, z: 0.5, ry: -0.5, expr: 'happy', arms: 'hold', talk: true }); hold(DIMAS, 'R', WOOD); DIMAS.visible = true; closeUp(t, DIMAS, at('Paginya'), CUT[6], { side: 0.4, dist: 1.7, up: 0.1 }); }
    chip('Menginap semalam', 540, 230, CUT[5] + 0.1, { size: 50, t1: at('Menjelang') });
    chip('Subuh: udara luar menusuk', 540, 230, at('Menjelang') + 0.1, { size: 48, t1: at('tapi', 2) });
    chip('Di dalam masih hangat', 540, 1560, at('dalam', 1) - 0.1, { size: 48, t1: at('Paginya') });
  } else {                                         // Akhiran loop: kabut turun → kembali ke komposisi frame 0
    const gl = ease(seg(t, CUT[6], DURATION));
    setV('sore', 'sore', gl * 0.8);
    if (t < DURATION - 1.6) shot(t, CUT[6], DURATION - 1.6, [-2.4, 1.8, 5.0], [0.5, 2.8, -12], { push: 0.1 });
    else { setV('malam', DARK, 0.7); hookD(t, { expr: 'worried', shake: 0.2 }); DIMAS.visible = true; closeUp(t, DIMAS, DURATION - 1.6, DURATION, Object.assign({ push: 0.04 }, HOOKCU)); }
  }
}
renderFrame(0);
