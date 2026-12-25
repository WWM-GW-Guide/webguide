// 用法：node render.js tip-03-chaita.html ../out/拆塔站哪.png
const {chromium}=require('playwright'),path=require('path');
(async()=>{const [i,o]=process.argv.slice(2);const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1410},deviceScaleFactor:2});
await p.goto('file://'+path.resolve(i));await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:o});await b.close()})()
