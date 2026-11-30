const { chromium } = require('playwright');
(async()=>{const b=await chromium.launch();const D=process.cwd();
 for(const [f,w,h,id,out] of [['logo.html',800,800,'logo','logo_ibrah_kita_800.png'],['banner.html',2560,1440,'banner','banner_ibrah_kita_2560x1440.png']]){
  const p=await b.newPage({viewport:{width:w,height:h}});await p.goto('file://'+D+'/'+f);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
  await p.locator('#'+id).screenshot({path:out});await p.close();}
 await b.close();})();
