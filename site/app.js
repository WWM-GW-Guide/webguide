(function(){
  var $=function(s,r){return (r||document).querySelector(s)}, $$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
  var side=$('#side'), q=$('#q'), results=$('#results'), body=document.body;
  var page=body.dataset.page, cid=body.dataset.cid;

  /* 手机抽屉 */
  function closeDrawer(){body.classList.remove('drawer')}
  $('#menuBtn').onclick=function(){body.classList.toggle('drawer')};
  $('#searchBtn').onclick=function(){body.classList.add('drawer');setTimeout(function(){q.focus()},220)};
  $('#scrim').onclick=closeDrawer;
  side.addEventListener('click',function(e){if(e.target.closest('a'))closeDrawer()});

  /* 目录：本页当前位置高亮 */
  var heads=$$('article h1, article h2'), links={};
  $$('#toc a').forEach(function(a){
    var h=a.getAttribute('href'), i=h.indexOf('#'), p=i<0?h:h.slice(0,i);
    if(p!==page) return;
    links[i<0?cid:h.slice(i+1)]=a;
    if(i>=0) a.setAttribute('href',h.slice(i));   // 同一页内的链接只改锚点，不重新加载
  });
  var curA=null;
  function markCurrent(){
    var y=window.scrollY+90, cur=null;
    for(var i=0;i<heads.length;i++){ if(heads[i].offsetParent===null) continue; if(heads[i].getBoundingClientRect().top+window.scrollY<=y) cur=heads[i]; else break; }
    var a=cur&&links[cur.id]; if(a===curA) return;
    if(curA) curA.classList.remove('cur');
    curA=a; if(!a) return; a.classList.add('cur');
    if(!side.classList.contains('searching')){var r=a.getBoundingClientRect(), n=$('#toc').getBoundingClientRect(); if(r.top<n.top||r.bottom>n.bottom) a.scrollIntoView({block:'nearest'});}
  }
  var ticking=false;
  window.addEventListener('scroll',function(){ if(!ticking){ticking=true;requestAnimationFrame(function(){ticking=false;markCurrent();$('#totop').classList.toggle('show',window.scrollY>800)})} },{passive:true});
  $('#totop').onclick=function(){window.scrollTo(0,0)};
  var curCh=$('#toc .ch.open>a'), tocBox=$('#toc');
  if(curCh) tocBox.scrollTop=curCh.getBoundingClientRect().top-tocBox.getBoundingClientRect().top-8;  // 侧栏滚到本章

  /* 层级筛选 */
  function applyLevels(){
    var on={}; $$('.lvbar input').forEach(function(c){on[c.dataset.lv]=c.checked});
    $$('section.sec[data-lv]').forEach(function(s){s.hidden=!on[s.dataset.lv]});
    $$('#toc [data-lv]').forEach(function(li){li.style.display=on[li.dataset.lv]?'':'none'});
    try{localStorage.setItem('gvg-lv',JSON.stringify(on))}catch(e){}
    markCurrent();
  }
  function showAllLevels(){ $$('.lvbar input').forEach(function(c){c.checked=true}); applyLevels(); }
  try{var saved=JSON.parse(localStorage.getItem('gvg-lv')||'null'); if(saved) $$('.lvbar input').forEach(function(c){if(c.dataset.lv in saved)c.checked=saved[c.dataset.lv]})}catch(e){}
  $$('.lvbar input').forEach(function(c){c.onchange=applyLevels}); applyLevels();

  /* 全文搜索：索引在 assets/search-index.js，第一次搜索时才加载 */
  function withIndex(cb){
    if(window.GUIDE_INDEX){cb();return}
    var s=document.createElement('script'); s.src='assets/search-index.js?v='+body.dataset.stamp;
    s.onload=cb; s.onerror=function(){results.innerHTML='<div class="none">搜索索引加载失败，请刷新页面再试。</div>'};
    document.head.appendChild(s);
  }
  function esc(s){return s.replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function reEsc(s){return s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')}
  function clearMarks(){ $$('main mark.hl').forEach(function(m){var p=m.parentNode;p.replaceChild(document.createTextNode(m.textContent),m);p.normalize()}) }
  function markIn(el,terms){
    var re=new RegExp('('+terms.map(reEsc).join('|')+')','gi'), w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT,null), nodes=[], n;
    while(n=w.nextNode()){ re.lastIndex=0; if(re.test(n.nodeValue)) nodes.push(n); }
    nodes.forEach(function(t){ var f=document.createDocumentFragment(), parts=t.nodeValue.split(re);
      parts.forEach(function(p,i){ if(!p) return; if(i%2){var m=document.createElement('mark');m.className='hl';m.textContent=p;f.appendChild(m)} else f.appendChild(document.createTextNode(p)) });
      t.parentNode.replaceChild(f,t) });
  }
  /* 锚点 id → 要高亮的区域（小节本身；章首则是导语） */
  function regionOf(id){
    var t=document.getElementById(id); if(!t) return null;
    if(t.tagName==='H1'){ var art=t.closest('article'); return (art&&$('.intro',art))||t; }
    return t.closest('section.sec')||t;
  }
  function highlight(id,terms){
    var el=regionOf(id); if(!el) return;
    if(el.closest('section.sec[hidden]')) showAllLevels();
    clearMarks(); if(terms.length) markIn(el,terms);
    var t=document.getElementById(id); if(t) t.scrollIntoView();
  }
  var lastTerms=[];
  function search(){
    var v=q.value.trim(); clearMarks();
    if(!v){side.classList.remove('searching');results.innerHTML='';return}
    side.classList.add('searching');
    withIndex(function(){
      if(q.value.trim()!==v) return;
      var terms=v.split(/\s+/).filter(Boolean), low=terms.map(function(t){return t.toLowerCase()}); lastTerms=terms;
      var hits=window.GUIDE_INDEX.filter(function(x){var s=(x.t+' '+x.x).toLowerCase();return low.every(function(t){return s.indexOf(t)>=0})});
      hits.sort(function(a,b){var at=low.some(function(t){return a.t.toLowerCase().indexOf(t)>=0}), bt=low.some(function(t){return b.t.toLowerCase().indexOf(t)>=0}); return bt-at});
      if(!hits.length){results.innerHTML='<div class="none">没有找到「'+esc(v)+'」。试试换个说法，或少输入几个字。</div>';return}
      var re=new RegExp('('+terms.map(reEsc).join('|')+')','gi');
      results.innerHTML='<div class="none">找到 '+hits.length+' 个小节</div>'+hits.slice(0,80).map(function(x){
        var s=x.x, i=s.toLowerCase().indexOf(low[0]); var a=Math.max(0,i-24), snip=(a>0?'…':'')+s.slice(a,a+80)+(s.length>a+80?'…':'');
        var k=x.u.indexOf('#'), p=x.u.slice(0,k), id=x.u.slice(k+1);
        var href=p===page?'#'+id:p+'?hl='+encodeURIComponent(v)+'#'+id;
        return '<a class="hit" href="'+href+'" data-id="'+id+'" data-here="'+(p===page?1:0)+'"><b>'+esc(x.t).replace(re,'<mark>$1</mark>')+'</b><span>'+esc(x.c)+'</span><span>'+esc(snip).replace(re,'<mark>$1</mark>')+'</span></a>';
      }).join('');
    });
  }
  var timer; q.addEventListener('input',function(){clearTimeout(timer);timer=setTimeout(search,120)});
  q.addEventListener('keydown',function(e){ if(e.key==='Escape'){q.value='';search()} if(e.key==='Enter'){var h=$('#results .hit'); if(h) h.click()} });
  results.addEventListener('click',function(e){
    var a=e.target.closest('a.hit'); if(!a||a.dataset.here!=='1') return;
    e.preventDefault(); history.replaceState(null,'','#'+a.dataset.id);
    highlight(a.dataset.id,lastTerms); closeDrawer();
  });
  /* 从别的页面搜索跳过来：?hl=关键词#小节 */
  var hl=new URLSearchParams(location.search).get('hl');
  if(hl&&location.hash){
    q.value=hl; var terms=hl.split(/\s+/).filter(Boolean); lastTerms=terms;
    setTimeout(function(){highlight(decodeURIComponent(location.hash.slice(1)),terms)},0);
  }else if(location.hash){
    var tgt=document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if(tgt&&tgt.closest('section.sec[hidden]')){ showAllLevels(); tgt.scrollIntoView(); }
  }

  /* 配图切换（自家在左 / 在右） */
  $$('.figtabs').forEach(function(g){
    g.classList.add('js'); var bs=$$('.tabs button',g), fs=$$('figure',g);
    function show(i){bs.forEach(function(b,j){b.classList.toggle('on',i===j)});fs.forEach(function(f,j){f.classList.toggle('on',i===j)})}
    bs.forEach(function(b,i){b.onclick=function(){show(i)}}); show(0);
  });

  /* 看大图：显示原图 */
  var v=$('#viewer'), vi=$('#viewer img');
  function vfit(f){v.classList.toggle('fit',f);$('#vZoom').textContent=f?'原图大小':'适应屏幕'}
  $$('figure img').forEach(function(img){img.onclick=function(){vi.src=img.dataset.full||img.src;vi.alt=img.alt;vfit(true);v.classList.add('show');body.style.overflow='hidden'}});
  function vclose(){v.classList.remove('show');body.style.overflow='';vi.removeAttribute('src')}
  $('#vClose').onclick=vclose; vi.onclick=function(){vfit(!v.classList.contains('fit'))}; $('#vZoom').onclick=function(){vfit(!v.classList.contains('fit'))};
  v.addEventListener('click',function(e){if(e.target===v)vclose()});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&v.classList.contains('show'))vclose()});

  markCurrent();
})();
