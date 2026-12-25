// 用法：node render.js tip-03-chaita.html 图.png            整张
//       node render.js tip-03-chaita.html 目录 layers       每个图层一张透明 PNG：01-底色.png、02-…
const {chromium}=require('playwright'),path=require('path');
(async()=>{const [i,o,m]=process.argv.slice(2);const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1410},deviceScaleFactor:2});
await p.goto('file://'+path.resolve(i));await p.evaluate(()=>document.fonts.ready);
if(m==='layers'){
  await p.addStyleTag({content:'body{background:transparent!important}'});
  const names=await p.$$eval('g[data-layer]',g=>g.map(e=>e.dataset.layer));
  for(const [k,n] of names.entries()){
    await p.$$eval('g[data-layer]',(g,k)=>g.forEach((e,j)=>e.style.display=j===k?'':'none'),k);
    await p.screenshot({path:path.join(o,String(k+1).padStart(2,'0')+'-'+n+'.png'),omitBackground:true});
  }
}else await p.screenshot({path:o});
await b.close()})()
