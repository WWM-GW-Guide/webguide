// 按时间线的小队战术图的公用部分。先加载 tip.js、fig.js，再加载这个文件。
// 一张图分几步，每一步一条标题加一块地图：step(y, 第几步, 一句话) + planMap(y, 左, 上, 宽, 高)
const planMap=(y,ux,uy,uw,hh,wash=.4)=>{layer('地图');const id='pm'+y;const k=1080/uw,M=(x,yy)=>[(x-ux)*k,y+(yy-uy)*k];
  h+=`<defs><clipPath id="${id}"><rect x="0" y="${y}" width="1080" height="${hh}"/></clipPath></defs><g clip-path="url(#${id})"><image href="../../images/maps/gvg-map-clean.jpg" x="${-ux*k}" y="${y-uy*k}" width="${1430*k}" height="${1100*k}"/><rect y="${y}" width="1080" height="${hh}" fill="#fff" opacity="${wash}"/></g>`;return M};
// 竖着的地图：我们家在下，对面家在上，左右就是出门时的左右。地图转半圈一样，所以自家在左在右都能用同一张
// 坐标还是横图的地图单位（自家在左），x 往上走，y 往右走
const planMapUp=(y,cy,x1,k,hh,wash=.4)=>{layer('地图');const id='pm'+y,M=(x,yy)=>[540+(yy-cy)*k,y+(x1-x)*k];
  h+=`<defs><clipPath id="${id}"><rect x="0" y="${y}" width="1080" height="${hh}"/></clipPath></defs><g clip-path="url(#${id})"><image href="../../images/maps/gvg-map-clean.jpg" width="1430" height="1100" transform="matrix(0 ${-k} ${k} 0 ${540-cy*k} ${y+x1*k})"/><rect y="${y}" width="1080" height="${hh}" fill="#fff" opacity="${wash}"/></g>`;return M};
const step=(y,n,t,time='')=>{layer('卡片');h+=`<rect y="${y}" width="1080" height="86" fill="${PAPER}"/>`;layer('文字');h+=(n?num(62,y+43,n,HEAD,30):'')+T(n?112:40,y+60,t,46);if(time)h+=T(1040,y+60,time,46,`${end} ${fill(HEAD)}`)};
// 顺着路走的线：几个地图坐标，拐角用圆弧
const path=(M,p)=>{const q=p.map(a=>M(...a));let d=`M${q[0]}`;for(let i=1;i<q.length-1;i++){const [a,b,c]=[q[i-1],q[i],q[i+1]],m=(u,v)=>{const l=Math.hypot(v[0]-u[0],v[1]-u[1]),r=Math.min(l/2,60)/l;return [u[0]+(v[0]-u[0])*r,u[1]+(v[1]-u[1])*r]};d+=`L${m(b,a)}Q${b} ${m(b,c)}`}return d+`L${q.at(-1)}`};
// 小队的记号，不靠颜色分：进攻是双剑，防守是盾牌，里面写队号。我们都是蓝色，对面是红色
const blade=r=>`<path transform="rotate(${r})" d="M-9 -84L0 -100L9 -84V60H24V76H7V98H-7V76H-24V60H-9Z"/>`;
const badge=(x,y,sd,n,k=1)=>`<g transform="translate(${x} ${y}) scale(${k})" stroke-linejoin="round">`+(sd==='攻'?`<g fill="${INK}" stroke="#fff" stroke-width="12" paint-order="stroke">${blade(45)}${blade(-45)}</g><circle r="54" fill="${BLUE}" stroke="#fff" stroke-width="7"/>`:`<path d="M-54 -54H54V4Q54 46 0 70Q-54 46 -54 4Z" fill="${BLUE}" stroke="#fff" stroke-width="12" paint-order="stroke"/>`)+T(0,sd==='攻'?29:26,n,82,`${mid} font-weight="900" ${fill('#fff')}`)+'</g>';
// 队员：头上是队号，身上是职业
const mate=(x,y,n,label='',k=.84)=>man(x,y,BLUE,label,k)+T(x,y-11*k,n,30*k,`${mid} font-weight="900" ${fill('#fff')}`);
// 小队：蓝底大字，下面五个小人
const squad=(x,y,t,s=44,c=BLUE)=>{const w=tw(t,s)+s*1.1,hh=s*2.15;return `<rect x="${x-w/2}" y="${y-hh/2}" width="${w}" height="${hh}" rx="${s*.4}" fill="${c}" stroke="#fff" stroke-width="6"/>`+T(x,y+s*.12,t,s,`${mid} ${fill('#fff')}`)+[-2,-1,0,1,2].map(i=>{const a=x+i*s*.46,b=y+s*.66;return `<g fill="#fff"><circle cx="${a}" cy="${b-s*.12}" r="${s*.12}"/><path d="M${a-s*.19} ${b+s*.24}a${s*.19} ${s*.22} 0 0 1 ${s*.38} 0Z"/></g>`}).join('')};
// 虚线箭头：下一步
const next=(d,c=BLUE,w=14)=>line(d,'#fff',w+8)+arrow(d,c,w).replace(/<path (?!d="M0 0)(?=[^>]*marker-end)/,'<path stroke-dasharray="2 26" ');
const ring=(x,y,r,c)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" fill-opacity=".25" stroke="${c}" stroke-width="6"/>`;
const home=M=>{const [a,b]=M(246,551),[c,d]=M(1180,662);return pill(a,b,'我们家',BLUE,38,16)+pill(c,d,'对面家',RED,38,16)};
// 分进攻、防守的小队：上面一条是进攻橙或防守青绿，下面蓝底写几队
const SIDE={攻:['进攻',AUD.进攻队看],守:['防守',AUD.防守队看]};
const team=(x,y,sd,t,k=1)=>{const w=124*k,a=42*k,b=60*k,l=x-w/2,u=y-(a+b)/2,r=14*k,[n,c]=SIDE[sd];return `<rect x="${l}" y="${u}" width="${w}" height="${a+b}" rx="${r}" fill="${BLUE}" stroke="#fff" stroke-width="10" paint-order="stroke"/><path d="M${l} ${u+a}V${u+r}q0 ${-r} ${r} ${-r}H${l+w-r}q${r} 0 ${r} ${r}V${u+a}Z" fill="${c}"/>`+T(x,u+a*.78,n,32*k,`${mid} ${fill('#fff')}`)+T(x,u+a+b*.76,t+'队',46*k,`${mid} ${fill('#fff')}`)};
// 野怪：青绿圈归防守三队，橙圈归进攻三队
const MOBS=[[523.5,470.5,'守'],[523.5,631.5,'守'],[643.5,470.5,'守'],[643.5,685.5,'守'],[818.5,423.5,'攻'],[818.5,631.5,'攻'],[933.5,470.5,'攻'],[933.5,631.5,'攻']];
const mobs=(M,k=1,y0=0,y1=9999)=>MOBS.filter(m=>m[1]>y0&&m[1]<y1).map(([x,y,s])=>{const [a,b]=M(x,y);return `<circle cx="${a}" cy="${b}" r="${42*k}" fill="#fffaf0" stroke="${SIDE[s][1]}" stroke-width="${9*k}"/>`+mob(a,b-2,.66*k)}).join('');
const towers=(M,ys=[352,551,762])=>ys.map(y=>{const [a,b]=M(562,y),[c,d]=M(900,y);return tower(a,b+36,.15,BLUE)+tower(c,d+36,.15,RED)}).join('');
// 底栏：第一行大字，后面小字；最后一行永远讲自家在右怎么看
let FLIP='把图倒过来看';
const strip=(y,t,...more)=>{more.push('图上自家在左。自家在右时，'+FLIP);layer('标题');const H=78+more.length*46;h+=`<rect y="${y}" width="1080" height="${H}" fill="${INK}"/>`+T(40,y+58,t,46,fill('#fff'))+more.map((m,i)=>T(40,y+108+i*46,m,36,fill('#e9d9bd'))).join('');return y+H+56};
// 抢首领：上半张刷在北边，下半张刷在南边。两张首领图共用
const sides=(M,y)=>{layer('文字');const [,b]=M(0,y);h+=pill(92,b,'我们家',BLUE,38,16)+pill(988,b,'对面家',RED,38,16)};
function bossPlan(note){
  FLIP='把图倒过来，南边靠我们家';
  const put=(M,x,y,s,t)=>team(...M(x,y),s,t),HH=648,mids=(M,y)=>put(M,650,y,'守','二')+put(M,812,y,'攻','二');
  const boss=(M,x,y)=>{const [a,b]=M(x,y);return `<circle cx="${a}" cy="${b}" r="58" fill="#fffaf0" stroke="${GOLD}" stroke-width="9"/>`+pic('boss',a,b,84)};
  step(150,1,'刷在北边（靠我们家）：两个三队都去');let M=planMap(236,281,75,900,HH);const go=(...p)=>path(M,p);
  layer('图形');h+=mobs(M,1,0,600)+towers(M,[352,551]);
  h+=arrow(go([330,492],[382,450],[425,389],[500,352],[592,352],[592,206]),BLUE,16)+arrow(go([731,430],[731,217],[678,190]),BLUE,16)+boss(M,614,139);
  h+=put(M,425,392,'守','三')+chick(...M(340,372),.8)+put(M,731,440,'攻','三')+put(M,652,352,'守','一')+put(M,812,335,'攻','一')+mids(M,565);
  sides(M,551);
  const y2=236+HH;step(y2,2,'刷在南边（靠对面家）：两个三队都去');M=planMap(y2+86,281,499,900,HH);
  layer('图形');h+=mobs(M,1,520)+towers(M,[551,762]);
  h+=arrow(go([330,622],[367,664],[418,715],[491,760],[731,762],[731,900],[794,928]),BLUE,16)+arrow(go([810,762],[869,762],[869,906]),BLUE,16)+boss(M,855,976);
  h+=put(M,430,715,'守','三')+chick(...M(340,735),.8)+put(M,800,768,'攻','三')+mids(M,549);
  sides(M,563);
  done(strip(y2+86+HH,...note),[640,620],[380,1500]);
}
