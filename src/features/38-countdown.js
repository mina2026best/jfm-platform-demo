/* ---------- v0.24：关键节点倒计时条（首屏今日提示） ---------- */
function renderCountdown(){
  var el = document.getElementById('cd-bar'); if(!el) return;
  var nodes = [];
  if(!document.querySelector('.cal-grid .cal')){
    nodes = [
      { t: new Date(2027, 5, 1), label: '幼升小报名与材料准备' },
      { t: new Date(2026, 8, 1), label: '转学与户籍材料核对' },
      { t: new Date(2026, 9, 1), label: '指标到校资格摸底' },
      { t: new Date(2027, 2, 1), label: '中考报名与体检（示例）' },
      { t: new Date(2027, 5, 1), label: '高考（示例）' }
    ];
  } else document.querySelectorAll('.cal-grid .cal').forEach(function(c){
    var dEl = c.querySelector('.date'), h = c.querySelector('h4');
    if(!dEl || !h) return;
    var m = (dEl.textContent || '').match(/(\d{4})-(\d{2})/);
    if(!m) return;
    nodes.push({ t: new Date(parseInt(m[1], 10), parseInt(m[2], 10) - 1, 1), label: h.textContent.trim() });
  });
  if(!nodes.length){ el.innerHTML = '<a href="calendar.html">近期节点见升学日历 →</a>'; return; }
  var now = new Date(); now.setHours(0, 0, 0, 0);
  var firstThisMonth = new Date(now.getFullYear(), now.getMonth(), 1);
  var best = null;
  nodes.forEach(function(n){
    if(n.t < firstThisMonth) return;
    if(!best || n.t < best.t) best = n;
  });
  if(!best){ el.innerHTML = '关键节点季进行中——以官方公告为准 · <a href="calendar.html">看升学日历 →</a>'; return; }
  var days = Math.round((best.t - now) / 86400000);
  var when = best.t.getFullYear() + ' 年 ' + (best.t.getMonth() + 1) + ' 月';
  var timing = days > 0 ? ('约 <b>' + days + '</b> 天') : '就在本月';
  el.innerHTML = '距「' + esc(best.label) + '」（' + when + '）' + timing + ' · <a href="calendar.html">看升学日历 →</a> <span class="cd-note">（以当年官方发布为准）</span>';
}
