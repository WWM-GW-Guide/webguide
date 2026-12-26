// 指南正文配图的公用部分。先加载 ../../tips/src/tip.js（人、塔、箭头等图形和一图流共用），再加载这个文件。
// 宽 1080，高度自己定：head(标题, 副标题) … done(高度)。手机上会缩到约三分之一，主要的字不小于 40，说明不小于 32。
const PURPLE='#6d4a9c',MUTED='#6b5a42',PAPER='#fffdf8',LINE='#cdbb95',SOFT='#fbdcae';
LAYERS.set('底色','');
for(const n of ['地图','街道和房子','距离圈','卡片','水印','图形','文字']) layer(n);
const pic=(n,x,y,w)=>{const r={boss:157/150,goose_red:141/121,goose_blue:130/110,tree_red:134/140,tree_blue:129/138,outpost:1}[n];return `<image href="${n==='goose_blue'?'icons':'../../tips/src/icons'}/${n}.png" x="${x-w/2}" y="${y-w*r/2}" width="${w}" height="${w*r}"/>`};
const tw=(t,size)=>[...t].reduce((a,c)=>a+(c.charCodeAt(0)<256?.57:1),0)*size;
const card=(x,y,w,hh,f=PAPER,o='')=>`<rect x="${x}" y="${y}" width="${w}" height="${hh}" rx="18" fill="${f}" ${o}/>`;
const bar=(x,y,w,hh,f)=>`<rect x="${x}" y="${y}" width="${w}" height="${hh}" rx="${Math.min(8,hh/2,w/2)}" fill="${f}"/>`;
const line=(d,c=LINE,w=10,o='')=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${o}/>`;
const cross=(x,y,r=26,w=12)=>line(`M${x-r} ${y-r}L${x+r} ${y+r}M${x+r} ${y-r}L${x-r} ${y+r}`,'#fff',w+8)+line(`M${x-r} ${y-r}L${x+r} ${y+r}M${x+r} ${y-r}L${x-r} ${y+r}`,RED,w);
const tick=(x,y,r=26,w=12)=>line(`M${x-r} ${y}L${x-r*.25} ${y+r*.75}L${x+r} ${y-r*.75}`,GREEN,w);
// 左对齐的圆角标签，返回图形；宽度用 tagW 算
const tagW=(t,s=36,p=20)=>tw(t,s)+p*2;
const tag=(x,y,t,c,s=36,p=20)=>`<rect x="${x}" y="${y-s*.8}" width="${tagW(t,s,p)}" height="${s*1.6}" rx="${s*.8}" fill="${c}"/>`+T(x+p,y+s*.36,t,s,fill('#fff'));
const coin=(x,y,r=34)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${GOLD}" stroke="#fff" stroke-width="5"/><rect x="${x-r*.32}" y="${y-r*.32}" width="${r*.64}" height="${r*.64}" fill="${PAPER}"/>`;
const chick=(x,y,k=1)=>`<g transform="translate(${x} ${y}) scale(${k})" stroke="#fff" stroke-width="6" paint-order="stroke" stroke-linejoin="round"><path d="M-8 34V52M12 34V52" stroke="${ORANGE}" stroke-width="7"/><path d="M14 -42q6 -16 14 -4q10 -10 12 4q8 0 2 12H14Z" fill="${RED}"/><path d="M-56 -22Q-34 -8 -14 -14Q0 -44 24 -40Q46 -36 44 -12Q46 38 0 38Q-50 36 -56 -22Z" fill="#f4c542"/><path d="M44 -20L62 -12L43 -5Z" fill="${ORANGE}"/><circle cx="28" cy="-20" r="5" fill="${INK}" stroke="none"/><path d="M-28 4Q-8 26 12 4" fill="none" stroke="${ORANGE}" stroke-width="6"/></g>`;
const mapOf=(src,ux,uy,uw,y,hh,wash=.42)=>{ // 地图裁一块：ux,uy,uw 用地图单位（1430×1100）
  const k=1080/uw,M=(x,yy)=>[(x-ux)*k,y+(yy-uy)*k];
  h+=`<defs><clipPath id="mc"><rect x="0" y="${y}" width="1080" height="${hh}"/></clipPath></defs><g clip-path="url(#mc)"><image href="${src}" x="${-ux*k}" y="${y-uy*k}" width="${1430*k}" height="${1100*k}"/><rect x="0" y="${y}" width="1080" height="${hh}" fill="#fff" opacity="${wash}"/></g>`;
  return M;
};
const arrow=(d,c,w=14,id='a'+c.slice(1))=>`<defs><marker id="${id}" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="3.2" markerHeight="3.2" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="${c}"/></marker></defs>`+line(d,'#fff',w+8)+line(d,c,w,`marker-end="url(#${id})"`);
let sub_='';
// who 是给谁看：进攻队看 / 防守队看 / 所有人看。横幅和图里的小标题都用这个颜色，所以 head() 要最先调用
function head(title,sub,who='所有人看'){
  HEAD=AUD[who];
  layer('标题');
  h+=`<rect width="1080" height="150" fill="${HEAD}"/>`+T(40,82,title,68,fill('#fff'))+T(42,130,sub,36,fill(CREAM));
  layer('对象');
  h+=`<rect x="850" y="30" width="190" height="64" rx="32" fill="${CREAM}"/>`+T(945,76,who,38,`${mid} ${fill(HEAD)}`);
}
function done(H,...wm){
  layer('署名');
  h+=`<rect y="${H-56}" width="1080" height="56" fill="${HEAD}"/>`+T(40,H-18,'© 雪钰儿',28,fill('#fff'))+T(1040,H-18,'北美百业「乱世尘湮」· 百业战指南',28,`${end} ${fill(CREAM)}`);
  if(wm.length) marks(...wm);
  LAYERS.set('底色',`<rect width="1080" height="${H}" fill="#efe5d0"/>`);
  document.body.innerHTML=`<svg width="1080" height="${H}" viewBox="0 0 1080 ${H}" xmlns="http://www.w3.org/2000/svg">${defs}${[...LAYERS].filter(([,c])=>c).map(([n,c])=>`<g data-layer="${n}">${c}</g>`).join('')}</svg>`;
}
