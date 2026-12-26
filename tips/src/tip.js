// 一图流公用部分：标题、底栏、署名、水印和常用图形。画法和 tip-03-chaita.html 一致。
// 图层：layer('名字') 之后的 h+= 都画进这一层，先出现的在下面。导出分层文件时按这个拆。
const LAYERS=new Map();let cur='';
const layer=n=>{cur=n;if(!LAYERS.has(n))LAYERS.set(n,'')};
Object.defineProperty(window,'h',{get:()=>LAYERS.get(cur),set:v=>LAYERS.set(cur,v)});
layer('底色');h+='<rect width="1080" height="1410" fill="#efe5d0"/>';
const BLUE='#2563a8',RED='#b3261e',GREEN='#1f8a4c',ORANGE='#b4530f',GOLD='#c8922a',INK='#2a2320',CREAM='#ffe9c9';
let HEAD='#9c2f24'; // 图里面的深红。横幅的颜色按给谁看来分，见 AUD
const AUD={进攻队看:'#b0470f',防守队看:'#17605c',所有人看:'#4a5568'};
const halo='paint-order="stroke" stroke="#fffaf0" stroke-width="10" stroke-linejoin="round"';
const mid='text-anchor="middle"',end='text-anchor="end"';
const T=(x,y,t,size,o='')=>`<text x="${x}" y="${y}" font-size="${size}" ${o}>${t}</text>`;
const fill=c=>`style="fill:${c}"`;
const defs=`<defs>
<radialGradient id="glow"><stop offset="0" stop-color="#ffe08a"/><stop offset=".65" stop-color="#ffd15a" stop-opacity=".6"/><stop offset="1" stop-color="#ffd15a" stop-opacity="0"/></radialGradient>
<linearGradient id="gold" x2="0" y2="1"><stop offset="0" stop-color="#f7cf5e"/><stop offset="1" stop-color="#c98a14"/></linearGradient></defs>`;
// 人
const man=(x,y,c,label='',k=.84)=>`<g transform="translate(${x} ${y}) scale(${k})"><g fill="${c}" stroke="#fff" stroke-width="6" paint-order="stroke"><path d="M-34 38C-34 8 -18 0 0 0S34 8 34 38Z"/><circle cy="-20" r="20"/></g>${label?T(0,31,label,30,`${mid} ${fill('#fff')}`):''}</g>`;
// 塔：x、y 是塔底中心
const tower=(x,y,k,c)=>`<g transform="translate(${x-183*k} ${y-490*k}) scale(${k})"><path d="M85 0L135 22H235L283 0V62L353 105L310 122L270 127L272 165L277 190H290L295 200L303 385L366 490H0L65 385L75 200L90 190L95 165V127L60 124L14 105L85 62Z" fill="${c}" stroke="#fff" stroke-width="20" paint-order="stroke" stroke-linejoin="round"/></g>`;
// 野怪：戴斗笠的人
const mob=(x,y,k=1)=>`<g transform="translate(${x} ${y}) scale(${k})" fill="${GOLD}" stroke="#fff" stroke-width="6" paint-order="stroke" stroke-linejoin="round"><path d="M-34 44C-34 14 -18 6 0 6S34 14 34 44Z"/><circle cy="-8" r="18"/><path d="M0 -44L44 -12H-44Z"/></g>`;
const img=(src,x,y,w,hh)=>`<image href="icons/${src}.png" x="${x-w/2}" y="${y-hh/2}" width="${w}" height="${hh}"/>`;
// 键盘按键
const key=(x,y,t,s=84)=>`<rect x="${x-s/2}" y="${y-s/2+6}" width="${s}" height="${s}" rx="14" fill="#b9a988"/><rect x="${x-s/2}" y="${y-s/2}" width="${s}" height="${s}" rx="14" fill="#fff" stroke="#8b7a5c" stroke-width="4"/>`+T(x,y+s*.2,t,s*.56,mid);
const house=(x,y,w,hh)=>`<rect x="${x}" y="${y}" width="${w}" height="${hh}" rx="6" fill="#7b8a9d"/><path d="M${x+w/2} ${y}H${x+w-6}Q${x+w} ${y} ${x+w} ${y+6}V${y+hh-6}Q${x+w} ${y+hh} ${x+w-6} ${y+hh}H${x+w/2}Z" fill="#6a798c"/><path d="M${x+w/2} ${y+14}V${y+hh-14}" stroke="#55637a" stroke-width="6" stroke-linecap="round"/>`;
const big=(x,y,rot,c,k=1)=>`<path transform="translate(${x} ${y}) rotate(${rot}) scale(${k})" d="M-58 -26H4V-56L66 0L4 56V26H-58Z" fill="${c}" stroke="#fff" stroke-width="8" paint-order="stroke" stroke-linejoin="round"/>`;
const num=(x,y,t,c=HEAD,r=34)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`+T(x,y+r*.42,t,r*1.2,`${mid} ${fill('#fff')}`);
const pill=(x,y,t,c,size=36,pad=26)=>{const w=[...t].reduce((a,ch)=>a+(ch.charCodeAt(0)<256?.56:1),0)*size+pad*2,hh=size*1.6;return `<rect x="${x-w/2}" y="${y-hh/2}" width="${w}" height="${hh}" rx="${hh/2}" fill="${c}" stroke="#fff" stroke-width="5"/>`+T(x,y+size*.36,t,size,`${mid} ${fill('#fff')}`)};
// 标题、底栏、署名条
function frame(title,sub,who,foot,footL,footR){
  const c=AUD[who];
  layer('标题和底栏');
  h+=`<rect width="1080" height="170" fill="${c}"/>`+T(40,92,title,80,fill('#fff'))+T(42,148,sub,42,fill(CREAM));
  h+=`<rect x="846" y="34" width="194" height="70" rx="35" fill="${CREAM}"/>`+T(943,84,who,40,`${mid} ${fill(c)}`);
  h+=`<rect y="1218" width="1080" height="132" fill="${INK}"/>`+T(40,1274,foot,44,fill('#fff'))+T(40,1326,footL,32,fill('#e9d9bd'))+T(1040,1326,footR,28,`${end} ${fill('#e9d9bd')}`);
  layer('署名');
  h+=`<rect y="1350" width="1080" height="60" fill="${c}"/>`+T(40,1391,'© 雪钰儿',30,fill('#fff'))+T(1040,1391,'北美百业「乱世尘湮」· 百业战指南',30,`${end} ${fill(CREAM)}`);
}
// 水印：在想压住的那一层之后调用
function marks(...at){
  layer('水印');
  for(const [x,y] of at) h+=`<g transform="rotate(-24 ${x} ${y})" opacity=".12">`+T(x,y,'雪钰儿 · 乱世尘湮',46,mid)+`</g>`;
}
const draw=()=>{document.body.innerHTML=`<svg width="1080" height="1410" viewBox="0 0 1080 1410" xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape">${defs}${[...LAYERS].map(([n,c])=>`<g data-layer="${n}" inkscape:groupmode="layer" inkscape:label="${n}">${c}</g>`).join('')}</svg>`};
