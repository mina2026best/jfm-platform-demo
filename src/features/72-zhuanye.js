/* ---------- v1.12：专业库页（对标掌上高考 /special；数据=516 条真实在渝招生专业条目反查） ---------- */
var ZYM = { all: [], view: [], cat: "" };
function zymInit(){
  if(typeof DAXUE === 'undefined') return;
  var freq = {};
  DAXUE.schools.forEach(function(sc){ (sc.majors || []).forEach(function(m){ if(m && String(m).trim()){ var mm = String(m).trim(); (freq[mm] = freq[mm] || []).push(sc); } }); });
  ZYM.all = Object.keys(freq).map(function(m){
    var schools = freq[m];
    function latest(s, cat){
      var L = (s.L && s.L[cat]) || {};
      var ys = ['2026','2025','2024','2023','2022'];
      for(var i=0;i<ys.length;i++){ var r = L[ys[i]]; if(r) return r[0]; }
      return null;
    }
    var wl = schools.map(function(s){ return latest(s, 'wl'); }).filter(function(x){ return x; });
    var wlmin = wl.length ? Math.min.apply(null, wl) : null;
    var wlmax = wl.length ? Math.max.apply(null, wl) : null;
    var top3 = schools.slice().sort(function(a, b){ return (latest(b, 'wl') || 0) - (latest(a, 'wl') || 0); }).slice(0, 3);
    return { m: m, n: schools.length, top: top3, wmin: wlmin, wmax: wlmax };
  });
  ZYM.all.sort(function(a, b){ return b.n - a.n || a.m.localeCompare(b.m, 'zh'); });
  /* v1.17：学科门类（教育部目录精确匹配；未匹配如实「未标注」） */
  var MC = window.MOE_CAT || {};
  ZYM.all.forEach(function(x){ x.c = MC[x.m] || ''; });
  var ORDER = (window.MOE_ORDER && window.MOE_ORDER.length ? window.MOE_ORDER : []);
  var cnts = {}; ZYM.all.forEach(function(x){ cnts[x.c] = (cnts[x.c] || 0) + 1; });
  var chips = '<button class="ff on" data-zc="" aria-pressed="true">全部（' + ZYM.all.length + '）</button>';
  ORDER.forEach(function(c){
    if(cnts[c]) chips += '<button class="ff" data-zc="' + esc(c) + '" aria-pressed="false">' + esc(c) + '（' + cnts[c] + '）</button>';
  });
  if(cnts['']) chips += '<button class="ff" data-zc="__none__" aria-pressed="false">未标注（' + cnts[''] + '）</button>';
  var catBox = document.getElementById('zym-cats');
  if(catBox){
    catBox.innerHTML = chips;
    catBox.addEventListener('click', function(e){
      var b = e.target.closest('.ff'); if(!b) return;
      zymCat(b.getAttribute('data-zc') || '');
    });
  }
  var letters = {};
  ZYM.all.forEach(function(x){
    var L = x.m.charAt(0).toUpperCase();
    if(/[A-Z]/.test(L)) letters[L] = 1;
  });
  var sel = document.getElementById('zym-letter');
  if(sel){
    sel.innerHTML = '<option value="">全部</option>' + Object.keys(letters).sort().map(function(L){
      return '<option value="' + L + '">' + L + '</option>';
    }).join('');
  }
  zymRender();
}
function zymRender(){
  var q = (document.getElementById('zym-q') || {}).value || '';
  var Lsel = (document.getElementById('zym-letter') || {}).value || '';
  q = q.trim().toLowerCase();
  ZYM.view = ZYM.all.filter(function(x){
    if(ZYM.cat === '__none__' && x.c) return false;
    if(ZYM.cat && ZYM.cat !== '__none__' && x.c !== ZYM.cat) return false;
    if(Lsel && x.m.charAt(0).toUpperCase() !== Lsel) return false;
    if(q && x.m.toLowerCase().indexOf(q) < 0) return false;
    return true;
  });
  var cnt = document.getElementById('zym-count');
  if(cnt) cnt.textContent = '命中 ' + ZYM.view.length + ' / ' + ZYM.all.length + ' 个专业（按开设校数排序）';
  var grid = document.getElementById('zym-grid'); if(!grid) return;
  /* v1.19：首屏 30 + 加载更多（原一次性 60 条列表过长） */
  ZYM.shown = ZYM.shown || 30;
  grid.innerHTML = ZYM.view.slice(0, ZYM.shown).map(function(x){
    var wl = (x.wmin !== null) ? ' 最新投档 ' + x.wmin + '–' + x.wmax : '';
    return '<article class="school-card"><div class="sc-top"><span class="sc-badge">' + x.n + ' 校开设</span>' + (x.c ? '<span class="sc-badge" style="background:var(--paper2);color:var(--muted);font-weight:400">' + esc(x.c) + '</span>' : '') + '<span class="sc-qu">' + esc(x.m.charAt(0)) + '</span></div>'
      + '<h4>' + esc(x.m) + '</h4>'
      + '<p>' + esc('代表校：' + x.top.map(function(s){ return s.name; }).join('、')) + '</p>'
      + '<p class="mono" style="font-size:12px;color:var(--muted)">' + wl + '</p>'
      + '<div class="sc-actions"><button class="mini-btn" onclick="zymOpen(\'' + esc(x.m) + '\')">查看开设院校 →</button></div></article>';
  }).join('') + (ZYM.view.length > ZYM.shown ? '<div class="cmp-note" style="text-align:center;padding:14px 0"><button class="btn-main" onclick="zymMore()">加载更多（已显示 ' + Math.min(ZYM.shown, ZYM.view.length) + ' / ' + ZYM.view.length + '）</button></div>' : (ZYM.view.length > 60 ? '<div class="cmp-empty">命中较多——请用搜索或字母索引缩小范围。</div>' : ''));
}
function zymMore(){ ZYM.shown += 30; zymRender(); }
function zymCat(c){
  ZYM.cat = c || '';
  document.querySelectorAll('#zym-cats .ff').forEach(function(b){
    var on = (b.getAttribute('data-zc') || '') === ZYM.cat;
    b.classList.toggle('on', on);
    b.setAttribute('aria-pressed', String(on));
  });
  zymRender();
}
function zymOpen(m){
  var target = 'daxue.html#dxm';
  if(typeof DAXUE !== 'undefined'){
    try{
      sessionStorage.setItem('dxm_prefill', m);
    }catch(e){}
  }
  location.href = target;
}

(function(){
  function boot(){
    if(document.getElementById('zym-grid') && typeof DAXUE !== 'undefined'){ zymInit(); }
  }
  if(document.readyState === 'loading'){ document.addEventListener('DOMContentLoaded', boot); }
  else { boot(); }
})();
