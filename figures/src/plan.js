// 按时间线的小队战术图的公用部分。先加载 tip.js、fig.js，再加载这个文件。
// 一张图分几步，每一步一条标题加一块地图：step(y, 第几步, 一句话) + planMap(y, 左, 上, 宽, 高)
const planMap=(y,ux,uy,uw,hh,wash=.4)=>{layer('地图');const id='pm'+y;const k=1080/uw,M=(x,yy)=>[(x-ux)*k,y+(yy-uy)*k];
  h+=`<defs><clipPath id="${id}"><rect x="0" y="${y}" width="1080" height="${hh}"/></clipPath></defs><g clip-path="url(#${id})"><image href="../../images/maps/gvg-map-clean.jpg" x="${-ux*k}" y="${y-uy*k}" width="${1430*k}" height="${1100*k}"/><rect y="${y}" width="1080" height="${hh}" fill="#fff" opacity="${wash}"/></g>`;return M};
const step=(y,n,t,time='')=>{layer('卡片');h+=`<rect y="${y}" width="1080" height="86" fill="${PAPER}"/>`;layer('文字');h+=num(62,y+43,n,HEAD,30)+T(112,y+60,t,46);if(time)h+=T(1040,y+60,time,46,`${end} ${fill(HEAD)}`)};
// 顺着路走的线：几个地图坐标，拐角用圆弧
const path=(M,p)=>{const q=p.map(a=>M(...a));let d=`M${q[0]}`;for(let i=1;i<q.length-1;i++){const [a,b,c]=[q[i-1],q[i],q[i+1]],m=(u,v)=>{const l=Math.hypot(v[0]-u[0],v[1]-u[1]),r=Math.min(l/2,60)/l;return [u[0]+(v[0]-u[0])*r,u[1]+(v[1]-u[1])*r]};d+=`L${m(b,a)}Q${b} ${m(b,c)}`}return d+`L${q.at(-1)}`};
// 小队：蓝底大字，下面五个小人
const squad=(x,y,t,s=44,c=BLUE)=>{const w=tw(t,s)+s*1.1,hh=s*2.15;return `<rect x="${x-w/2}" y="${y-hh/2}" width="${w}" height="${hh}" rx="${s*.4}" fill="${c}" stroke="#fff" stroke-width="6"/>`+T(x,y+s*.12,t,s,`${mid} ${fill('#fff')}`)+[-2,-1,0,1,2].map(i=>{const a=x+i*s*.46,b=y+s*.66;return `<g fill="#fff"><circle cx="${a}" cy="${b-s*.12}" r="${s*.12}"/><path d="M${a-s*.19} ${b+s*.24}a${s*.19} ${s*.22} 0 0 1 ${s*.38} 0Z"/></g>`}).join('')};
const ring=(x,y,r,c)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" fill-opacity=".25" stroke="${c}" stroke-width="6"/>`;
const home=M=>{const [a,b]=M(246,551),[c,d]=M(1180,662);return pill(a,b,'我们家',BLUE,38,16)+pill(c,d,'对面家',RED,38,16)};
const strip=(y,t,r)=>{layer('标题');h+=`<rect y="${y}" width="1080" height="130" fill="${INK}"/>`+T(40,y+56,t,46,fill('#fff'))+T(40,y+108,r+'。自家在右时，左右对调',34,fill('#e9d9bd'))};
