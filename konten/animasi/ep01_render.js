// node ep01_render.js sheet [t1 t2 ...]  -> sheet/ (default: titik tengah tiap shot)
// node ep01_render.js qa                 -> cek bentrok kartu ayat + subtitle per frame (tanpa screenshot)
// node ep01_render.js frames             -> frames/ 30 fps + timeline.json
const { chromium } = require('playwright'); const fs=require('fs');
(async () => {
  const mode=process.argv[2]||'sheet';
  const b = await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files']});
  const p = await b.newPage({viewport:{width:1080,height:1920}});
  const errs=[];p.on('pageerror',e=>errs.push('ERR '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
  await p.goto('file://'+process.cwd()+'/ep01.html');
  await p.waitForFunction(()=>window.renderAt,null,{timeout:30000}).catch(()=>{});
  if(errs.length){console.log(errs.join('\n'));}
  await p.evaluate(async()=>{await document.fonts.load('54px Quran');await document.fonts.load('62px Disp');await document.fonts.load('34px Body');await document.fonts.ready;});
  const fonts=await p.evaluate(()=>['54px Quran','62px Disp','34px Body'].map(f=>document.fonts.check(f)));
  console.log('font termuat', fonts);
  const T=await p.evaluate(()=>getT());
  fs.writeFileSync('timeline.json', JSON.stringify({T,titleCards:await p.evaluate(()=>getCards().filter(c=>typeof c[2]!=='object').map(c=>c[0]))}));
  const FPS=30,N=Math.ceil(T.end*FPS);
  if(mode==='qa'){let clash=0,list=[];for(let i=0;i<N;i++){const s=await p.evaluate(t=>{renderAt(t);return window.__state},i/FPS);if(s.ayat&&s.sub){clash++;list.push(i/FPS)}}
    console.log('frame',N,'bentrok kartu ayat+subtitle:',clash,list.slice(0,5));}
  else if(mode==='frames'){fs.mkdirSync('frames',{recursive:true});
    const from=+(process.argv[3]||0);
    const to=+(process.argv[4]||N);for(let i=from;i<Math.min(N,to);i++){await p.evaluate(t=>renderAt(t),i/FPS);await p.screenshot({path:`frames/f${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:92});if(i%300===0)console.log('frame',i,'/',N)}
    console.log('done',N);}
  else{fs.mkdirSync('sheet',{recursive:true});
    let ts=process.argv.slice(3).map(Number);
    if(!ts.length)ts=T.shots.map(([id,a,e])=>+(a+(e-a)*0.62).toFixed(2));
    for(const t of ts){const id=await p.evaluate(t=>{renderAt(t);return window.__shot},t);await p.screenshot({path:`sheet/${t.toFixed(2)}_${id}.jpg`,type:'jpeg',quality:85});}
    console.log('shots',T.shots.map(s=>s[0]+'@'+s[1].toFixed(1)+'('+(s[2]-s[1]).toFixed(1)+')').join(' '));}
  if(errs.length)console.log(errs.slice(0,8).join('\n'));
  await b.close();
})();
