const { chromium } = require('playwright'); const fs=require('fs');
(async () => {
  const b = await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files']});
  const p = await b.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.log('ERR '+e.message));
  await p.goto('file://'+process.cwd()+'/scene.html'); await p.evaluate(async()=>{await document.fonts.load('54px Quran');await document.fonts.load('62px Disp');await document.fonts.load('34px Body');await document.fonts.ready;});
  console.log('quran font', await p.evaluate(()=>document.fonts.check('54px Quran')));
  require('fs').writeFileSync('timeline.json', JSON.stringify(await p.evaluate(()=>({T:getT(),titleCards:getCards().filter(c=>typeof c[2]!=='object').map(c=>c[0])}))));
  fs.mkdirSync('frames',{recursive:true});
  const FPS=30; const T=await p.evaluate(()=>getT()); const N=Math.ceil(T.end*FPS);
  for(let i=0;i<N;i++){ await p.evaluate(t=>renderAt(t), i/FPS); await p.screenshot({path:`frames/f${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:92}); }
  await b.close(); console.log('done',N);
})();
