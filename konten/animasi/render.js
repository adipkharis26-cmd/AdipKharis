const { chromium } = require('playwright'); const fs=require('fs');
(async () => {
  const b = await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files']});
  const p = await b.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.log('ERR '+e.message));
  await p.goto('file://'+process.cwd()+'/scene.html'); await p.evaluate(()=>document.fonts.ready);
  fs.mkdirSync('frames',{recursive:true});
  const FPS=30, N=12*FPS;
  for(let i=0;i<N;i++){ await p.evaluate(t=>renderAt(t), i/FPS); await p.screenshot({path:`frames/f${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:92}); }
  await b.close(); console.log('done',N);
})();
