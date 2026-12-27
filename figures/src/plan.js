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
// 小队的记号（帮主选的）：攻1 攻2 攻3、守1 守2 守3，数字用 1 2 3。不靠颜色分，我们都是蓝色，对面是红色
const badge=(x,y,sd,n,k=1)=>pill(x,y,sd+n,BLUE,72*k,24*k);
// 步骤牌：方牌加底色跟着横幅走，跟蓝色的小队牌分开
const stepTag=(x,y,n,t)=>{const w=t?84+tw(t,40):64;return `<rect x="${x}" y="${y-32}" width="${w}" height="64" rx="10" fill="${HEAD}" stroke="#fff" stroke-width="6" paint-order="stroke"/>`+T(x+32,y+18,n,50,`${mid} font-weight="900" ${fill('#fff')}`)+(t?T(x+66,y+15,t,40,fill('#fff')):'')};
// 地图下面的说明：每一步一行，最后一行小字
const steps=(y,rows,note)=>{layer('标题');h+=`<rect y="${y}" width="1080" height="300" fill="${INK}"/>`+rows.map((t,i)=>stepTag(34,y+54+i*76,i+1)+T(118,y+70+i*76,t,44,fill('#fff'))).join('')+T(118,y+274,note,36,fill('#e9d9bd'));return y+356};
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
// 地图下面的说明，不分步骤：第一行大字，后面小字
const notes=(y,big,...small)=>{layer('标题');const H=84+small.length*48;h+=`<rect y="${y}" width="1080" height="${H}" fill="${INK}"/>`+T(40,y+62,big,46,fill('#fff'))+small.map((m,i)=>T(40,y+112+i*48,m,36,fill('#e9d9bd'))).join('');return y+H+56};
// 清野图用的圆圈野怪和塔；gone 是塔已经被拆
const camp=(x,y,c,r=46)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="#fffaf0" stroke="${c}" stroke-width="${r*.22}"/>`+mob(x,y-2,r*.0165);
const fort=(x,y,c,gone,r=56)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="#fffaf0" fill-opacity=".9" stroke="${gone?MUTED:c}" stroke-width="${r*.12}"/><g opacity="${gone?.35:1}">${tower(x,y+r*.82,r*.0034,gone?MUTED:c)}</g>`+(gone?line(`M${x-r*.5} ${y-r*.5}L${x+r*.5} ${y+r*.5}M${x+r*.5} ${y-r*.5}L${x-r*.5} ${y+r*.5}`,INK,r*.16):'');
// 野怪加首领：上半张首领刷在左边（靠我们家），下半张刷在右边（靠对面家）。25:00 和 15:00 共用
function bossPlan(y0,rows,note){
  const HH=570;
  [['首领刷在左边（靠我们家）',1],['首领刷在右边（靠对面家）',0]].forEach(([t,left],i)=>{
    const y=y0+i*(86+HH);step(y,0,t);
    const M=planMapUp(y+86,557.5,980,1.14,HH),go=(...p)=>path(M,p);
    layer('图形');
    if(left)h+=arrow(go([492,355],[592,355],[592,215],[606,190]),BLUE,18)+arrow(go([731,759],[731,217],[664,172]),BLUE,18);
    else h+=arrow(go([492,759],[731,759],[731,895],[806,948]),BLUE,18)+arrow(go([869,785],[869,922]),BLUE,18);
    for(const y of [355,557,759])h+=fort(...M(562,y),BLUE,0,32)+fort(...M(900,y),RED,0,32);
    for(const [x,yy,sd,n,dx,dy] of [[523.5,470.5,'守',1,-71,0],[643.5,470.5,'守',2,-78,0],[643.5,685.5,'守',2,0,54],[523.5,631.5,'守',3,71,0],[933.5,470.5,'攻',1,-71,0],[818.5,423.5,'攻',2,-78,0],[818.5,631.5,'攻',2,78,0],[933.5,631.5,'攻',3,71,0]]){
      const [a,b]=M(x,yy);h+=camp(a,b,sd=='守'?BLUE:RED,31)+badge(a+dx,b+dy,sd,n,.46)}
    for(const [p,o] of [[[614,139],left],[[855,976],!left]]){const [a,b]=M(...p);h+=o?`<circle cx="${a}" cy="${b}" r="54" fill="#fffaf0" stroke="${GOLD}" stroke-width="10"/>`+pic('boss',a,b,80):`<circle cx="${a}" cy="${b}" r="44" fill="#fffaf0" stroke="#8b7a5c" stroke-width="5"/><g opacity=".3">${pic('boss',a,b,62)}</g>`}
    for(const p of [[855,139],[614,976]]){const [a,b]=M(...p);h+=`<circle cx="${a}" cy="${b}" r="44" fill="#fffaf0" stroke="#8b7a5c" stroke-width="5"/>`+pic('outpost',a,b,62)}
    if(left){const [a,b]=M(592,235);h+=badge(a+52,b,'守',3,.56)+chick(a+40,b+72,.8)+badge(...M(731,700),'攻',3,.56)}
    else h+=badge(...M(690,759),'守',3,.56)+chick(M(0,759)[0]+104,M(690,0)[1],.8)+badge(M(0,850)[0],M(869,0)[1],'攻',3,.56);
  });
  done(steps(y0+2*(86+HH),rows,note),[640,620],[380,1300]);
}
