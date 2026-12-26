// 用法：node render.js <输出目录> <图名...>     每张图：<目录>/<图名>/01-底色.png、02-…（透明），再写 text.json（图上的字，给搜索和读屏用）
//       node render.js <输出目录> --flat <图名...>  只出整张 <图名>.png（1 倍，自己看效果用）
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
(async()=>{let [out,...names]=process.argv.slice(2);const flat=names[0]==='--flat';if(flat)names.shift();
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1400},deviceScaleFactor:flat?1:2});
p.on('pageerror',e=>{console.error(String(e));process.exitCode=1});
const texts={};
for(const n of names){
  await p.goto('file://'+path.join(__dirname,n+'.html'));await p.evaluate(()=>document.fonts.ready);
  const H=await p.$eval('svg',s=>+s.getAttribute('height'));await p.setViewportSize({width:1080,height:H});
  // 出界的字
  const bad=await p.$$eval('text',(t)=>t.filter(e=>!e.closest('[data-layer="水印"]')).map(e=>[e.textContent,e.getBoundingClientRect()]).filter(([,r])=>r.left<8||r.right>1072).map(([t,r])=>t+` ${r.left|0}–${r.right|0}`));
  if(bad.length)console.error(n,'字出界：',bad.join('；'));
  if(flat){await p.screenshot({path:path.join(out,n+'.png')});continue}
  texts[n]=await p.$$eval('g[data-layer]',g=>{const o=g.filter(e=>!['水印','署名','对象'].includes(e.dataset.layer));o.sort((a,b)=>(b.dataset.layer==='标题')-(a.dataset.layer==='标题'));return o.flatMap(e=>[...e.querySelectorAll('text')].map(t=>t.textContent)).filter(t=>t.trim()).join(' ')});
  const dir=path.join(out,n);fs.mkdirSync(dir,{recursive:true});
  await p.addStyleTag({content:'body{background:transparent!important}'});
  const ls=await p.$$eval('g[data-layer]',g=>g.map(e=>e.dataset.layer));
  for(const [k,l] of ls.entries()){
    await p.$$eval('g[data-layer]',(g,k)=>g.forEach((e,j)=>e.style.display=j===k?'':'none'),k);
    await p.screenshot({path:path.join(dir,String(k+1).padStart(2,'0')+'-'+l+'.png'),omitBackground:true});
  }
}
if(!flat)fs.writeFileSync(path.join(out,'text.json'),JSON.stringify(texts));
await b.close()})()
