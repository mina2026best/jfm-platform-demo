/* ---------- v0.16：返回顶部 / 阅读进度条 ---------- */
function initPageUI(){
  var btn = document.getElementById('toTop');
  var bar = document.getElementById('readBar');
  function onScroll(){
    var doc = document.documentElement;
    var y = window.scrollY || doc.scrollTop || 0;
    if(btn) btn.classList.toggle('show', y > 600);
    if(bar){
      var max = doc.scrollHeight - window.innerHeight;
      var pct = max > 0 ? Math.min(100, Math.max(0, (y / max) * 100)) : 0;
      bar.style.width = pct.toFixed(1) + '%';
    }
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  onScroll();
}

/* ---------- v1.19：最近看过（本机记忆，零后端，降二次进入成本） ---------- */
function jfmRecordRecent(){
  try{
    var key = (location.pathname.split('/').pop() || 'index.html');
    if(key.indexOf('.html') < 0) return;
    var t = (document.title || '').replace(/\s*[·｜].*$/, '').trim() || key;
    var L = JSON.parse(localStorage.getItem('jfm_recent') || '[]');
    if(!Array.isArray(L)) L = [];
    L = L.filter(function(x){ return x && x.k !== key; });
    L.unshift({ k: key, t: t, ts: Date.now() });
    localStorage.setItem('jfm_recent', JSON.stringify(L.slice(0, 6)));
  }catch(e){}
}
function jfmRenderRecent(elId){
  var box = document.getElementById(elId); if(!box) return;
  var here = (location.pathname.split('/').pop() || 'index.html');
  var L = [];
  try{ L = JSON.parse(localStorage.getItem('jfm_recent') || '[]'); }catch(e){}
  L = (L || []).filter(function(x){ return x && x.k && x.k !== here && x.k.indexOf('.html') > 0; });
  if(!L.length){ box.hidden = true; return; }
  box.innerHTML = '<span class="rs-t">接着上次看：</span>' + L.slice(0, 3).map(function(x){
    return '<a class="rs-chip" href="' + esc(x.k) + '">' + esc(x.t) + '</a>';}).join('')
    + '<span class="rs-note">保存在本机</span>';
  box.hidden = false;
}

/* ---------- v0.62：学段深链 ----------
   首页「按学段直达」把家长送到 wiki.html#初升高 / calendar.html#初升高 这类地址，
   但 details 不会因 hash 自动展开、日历也不会自动按学段过滤——这里做落地处理。 */
var STAGE_HASH_KEYS = ['幼升小', '小升初', '初升高', '高考'];
function initStageDeepLink(){
  var h = location.hash || '';
  if(h.length < 2) return;
  var key;
  try { key = decodeURIComponent(h.slice(1)); } catch(e) { key = h.slice(1); }
  if(STAGE_HASH_KEYS.indexOf(key) < 0) return;      // 白名单：hash 不参与选择器拼接
  var btn = document.querySelector('#calendar .ff[data-cf="' + key + '"]');   // v1.18：v1.16 视图/学段工具条重构后不再有 .cal-filter 容器，改为不依赖容器
  if(btn) filterCal(key);                            // 日历页：按学段过滤
  var d = document.querySelector('#wiki details[data-cat="' + key + '"]');
  if(d){
    document.querySelectorAll('#wiki details[open]').forEach(function(x){ if(x !== d) x.open = false; });
    d.open = true;                                   // 百科页：只展开命中的那一阶段
  }
  var target = btn ? document.querySelector('#calendar .cal-tools') || document.querySelector('#calendar') : d;
  if(target && target.scrollIntoView) target.scrollIntoView({ block: 'center' });
}

/* v0.99：档案库分区导航当前项高亮（不依赖 boot 时序，DOMContentLoaded 即执行） */
document.addEventListener('DOMContentLoaded', function(){
  var nav = document.querySelector('.sec-nav'); if(!nav) return;
  var here = (location.pathname.split('/').pop() || 'index.html');
  Array.prototype.forEach.call(nav.querySelectorAll('a'), function(a){
    if(a.getAttribute('href') === here){ a.classList.add('on'); a.setAttribute('aria-current','page'); }
  });
});
