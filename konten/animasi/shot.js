const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files']});
  const p = await b.newPage({viewport:{width:1080,height:1920}});
  const logs=[]; p.on('console',m=>logs.push(m.text())); p.on('pageerror',e=>logs.push('ERR '+e.message));
  await p.goto('file://'+process.cwd()+'/scene.html');
  await p.waitForFunction(()=>window.renderAt, null, {timeout:20000}).catch(()=>{});
  await p.evaluate(()=>document.fonts.ready);
  const ts = process.argv.slice(2).map(Number);
  for (const t of ts){ const t0=Date.now(); await p.evaluate(t=>renderAt(t), t); await p.screenshot({path:`test_${t}.jpg`,type:'jpeg',quality:85}); console.log('t',t,Date.now()-t0,'ms'); }
  console.log(logs.slice(0,10).join('\n'));
  await b.close();
})();
