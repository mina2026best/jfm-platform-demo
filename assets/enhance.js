/* enhance.js · v1.24 「架构与层次」行为层
   职责：①全站 banner/入口卡艺术照片注入（带缓存指纹）
        ②子页章节条（sticky 分节导航，自动从 DOM 生成）
        ③章节诗集（page-banner 一句诗性引言）
        ④入场动效（IntersectionObserver，尊重 prefers-reduced-motion）
        ⑤阅读进度条（顶部金线，rAF 节流）
        ⑥章末 pager（上一章/下一章，hub-and-spoke 连续阅读）
   纪律：不触碰 school-* 实景照片的展示位（entry-art data-art="schools"/"fact" 保留原实景） */
(function () {
  'use strict';
  var ENH = '20261216a';
  var Q = '?v=' + ENH;

  /* ---------- ① 艺术照片注入 ---------- */
  var BANNERS = {
    'banner-policy': 'assets/photos/banners/banner-policy.jpg',
    'banner-faq': 'assets/photos/banners/banner-faq.jpg',
    'banner-wiki': 'assets/photos/banners/banner-wiki.jpg',
    'banner-problems': 'assets/photos/banners/banner-problems.jpg',
    'banner-zy': 'assets/photos/banners/banner-zy.jpg',
    'banner-guide': 'assets/photos/banners/banner-guide.jpg',
    'banner-calendar': 'assets/photos/banners/banner-calendar.jpg',
    'banner-daxue': 'assets/photos/banners/banner-daxue.jpg'
  };
  /* 入口卡照片：schools/fact 是用户认可的实景照片，绝不替换 */
  var ENTRIES = {
    'policy': 'assets/photos/entries/entry-policy.jpg',
    'toolbox': 'assets/photos/entries/entry-schools.jpg',
    'services': 'assets/photos/entries/entry-life.jpg',
    'profile': 'assets/photos/entries/entry-me.jpg'
  };
  function putImg(el, src, eager) {
    if (!el) return;
    el.innerHTML = '<img src="' + src + Q + '" alt="" ' +
      (eager ? 'loading="eager" fetchpriority="high" ' : 'loading="lazy" ') +
      'decoding="async">';
  }
  document.querySelectorAll('.pb-art[data-art]').forEach(function (el) {
    var k = el.getAttribute('data-art');
    if (BANNERS[k]) putImg(el, BANNERS[k], true);
  });
  document.querySelectorAll('.entry-art[data-art]').forEach(function (el) {
    var k = el.getAttribute('data-art');
    if (ENTRIES[k]) putImg(el, ENTRIES[k], false);
  });

  /* ---------- ③ 章节诗集 ---------- */
  var MOTTO = {
    '': '升学是一场按季耕种的农事——先把节气看准，再把每一步走稳。',
    'policy.html': '条文是根，人话是叶；读懂一句，就少跑一趟。',
    'calendar.html': '花有花期，升学有节点；漏一个节气，慢一整季。',
    'news.html': '消息先看来源，再谈判断——这里只递有出处的信。',
    'problems.html': '高频的坎，先人已经迈过；这里把脚印拓给你。',
    'faq.html': '问对问题，答案就到了一半。',
    'zy.html': '志愿是把位次翻译成去处——先看地图，再选路。',
    'daxue.html': '五年投档线是河床，位次是水位；看清了再渡河。',
    'wiki.html': '名词不吓人，吓人的是不懂；一本百科垫在脚下。',
    'schools.html': '学校档案逐项标来源——比较靠数据，不靠传闻。',
    'schools-guide.html': '摇号有摇号的规矩，划片有划片的边界——先看清，再落笔。'
  };
  var page = (location.pathname.split('/').pop() || '').toLowerCase();
  var motto = MOTTO[page];
  if ((page === '' || page === 'index.html') && !motto) motto = MOTTO[''];

  /* ---------- ②a 纯排版横幅：无照片页的统一页头（v1.23 层级一致性） ----------
     仅当页面无 .page-banner 且首个 .sec-head 完整时，把该节的章号眉题/标题/描述
     搬进深绿排版横幅（内容仍在 DOM，原眉题加 .taken 隐藏）；生成后与照片横幅
     同链路：自动接入诗集与章节条。 */
  if (!document.querySelector('.page-banner') && document.querySelector('main') && page !== '' && page !== 'index.html') {
    var firstHead = document.querySelector('main .sec-head');
    var firstSec = firstHead ? firstHead.closest('section[id]') : null;
    if (firstHead && firstSec && !firstHead.classList.contains('taken')) {
      var noEl2 = firstHead.querySelector('.no');
      var h2El2 = firstHead.querySelector('h2');
      var descEl2 = firstSec.querySelector('.sec-desc');
      if (h2El2 && h2El2.textContent.trim()) {
        var kickerTxt = noEl2 ? noEl2.textContent.trim() : '';
        var banner2 = '<div class="wrap"><div class="page-banner pb-plain"><div><div class="pb-kicker">' + kickerTxt + '</div>' +
          '<h2>' + h2El2.innerHTML + '</h2>' +
          (descEl2 ? '<p class="pb-sub">' + descEl2.innerHTML + '</p>' : '') +
          (motto ? '<p class="pb-motto">' + motto + '</p>' : '') +
          '</div></div></div>';
        var h1El = document.querySelector('.page-h1');
        var h1wrap = h1El ? h1El.closest('.wrap') : null;
        var mount = h1wrap || firstSec;
        mount.insertAdjacentHTML(h1wrap ? 'afterend' : 'beforebegin', banner2);
        firstHead.classList.add('taken');
        if (descEl2) descEl2.classList.add('taken');
      }
    }
  }

  if (page === '' || page === 'index.html') {
    /* 首页：诗集挂进 hero 文案列末尾（胶囊行之下，杂志封面引言位） */
    var hw = document.querySelector('.hero-flex') || document.querySelector('.hero .wrap');
    if (hw && motto) hw.insertAdjacentHTML('beforeend', '<p class="pb-motto hero-motto">' + motto + '</p>');
  } else if (motto) {
    var pbFirst = document.querySelector('.page-banner');
    if (pbFirst && !pbFirst.querySelector('.pb-motto')) {
      var anchor = pbFirst.querySelector('.pb-sub') || pbFirst.querySelector('h2');
      if (anchor) anchor.insertAdjacentHTML('afterend', '<p class="pb-motto">' + motto + '</p>');
    }
  }

  /* ---------- ② 章节条（子页 sticky 分节导航） ---------- */
  function secTitle(sec) {
    var h = sec.querySelector('.sec-head h2') || sec.querySelector('h2');
    if (h) return h.textContent.trim();
    h = sec.querySelector('h3');
    return h ? h.textContent.trim() : '';
  }
  function buildStrip(pb) {
    var secs = [];
    document.querySelectorAll('main section[id]').forEach(function (sec, i) {
      if (sec.classList.contains('chap-strip')) return;
      var t = secTitle(sec);
      if (!t) return;
      var noEl = sec.querySelector('.sec-head .no');
      var no = noEl ? noEl.textContent.trim() : String(i + 1).padStart(2, '0');
      /* 序号里常带「·」描述（如 01 · 升学日历）——保留原样最真实 */
      secs.push('<a href="#' + sec.id + '"><span class="cs-no">' + no + '</span>' + t + '</a>');
    });
    if (secs.length < 2) return;
    if (secs.length > 14) secs = secs.slice(0, 14);
    var nav = document.createElement('nav');
    nav.className = 'chap-strip';
    nav.setAttribute('aria-label', '本页分节导航');
    nav.innerHTML = '<div class="wrap cs-row">' + secs.join('') + '</div>';
    pb.insertAdjacentElement('afterend', nav);
  }
  document.querySelectorAll('.page-banner').forEach(buildStrip);

  /* ---------- ⑤ 阅读进度条（顶部金线） ---------- */
  var prog = document.createElement('div');
  prog.className = 'rd-progress';
  prog.setAttribute('aria-hidden', 'true');
  document.body.appendChild(prog);
  var pTick = false;
  window.addEventListener('scroll', function () {
    if (pTick) return;
    pTick = true;
    window.requestAnimationFrame(function () {
      var h = document.documentElement;
      var mx = h.scrollHeight - h.clientHeight;
      prog.style.transform = 'scaleX(' + (mx > 0 ? Math.min(1, h.scrollTop / mx) : 0) + ')';
      pTick = false;
    });
  }, { passive: true });

  /* ---------- ⑥ 章末 pager：上一章 / 下一章 ---------- */
  var FLOW = [
    ['index.html', '首页 · 升学总览'],
    ['news.html', '升学资讯'],
    ['calendar.html', '升学日历'],
    ['policy.html', '政策库与人话词典'],
    ['quiz.html', '入学自查'],
    ['schools.html', '学校档案库'],
    ['daxue.html', '大学与专业库'],
    ['zy.html', '志愿参考'],
    ['compare.html', '择校对比'],
    ['problems.html', '问题速查'],
    ['wiki.html', '升学百科'],
    ['faq.html', '家长 FAQ'],
    ['life.html', '生活服务'],
    ['about.html', '关于花期册']
  ];
  var curF = page || 'index.html';
  var fIdx = -1;
  for (var fi = 0; fi < FLOW.length; fi++) { if (FLOW[fi][0] === curF) { fIdx = fi; break; } }
  if (fIdx >= 0 && document.querySelector('main')) {
    var prevF = fIdx > 0 ? FLOW[fIdx - 1] : null;
    var nextF = fIdx < FLOW.length - 1 ? FLOW[fIdx + 1] : null;
    var pagerHtml = '<div class="wrap"><nav class="chap-pager" aria-label="章节翻页">' +
      (prevF ? '<a class="cp-prev" href="' + prevF[0] + '"><span class="cp-dir">← 上一章</span><span class="cp-title">' + prevF[1] + '</span></a>' : '<span class="cp-prev cp-off" aria-hidden="true"></span>') +
      (nextF ? '<a class="cp-next" href="' + nextF[0] + '"><span class="cp-dir">下一章 →</span><span class="cp-title">' + nextF[1] + '</span></a>' : '<span class="cp-next cp-off" aria-hidden="true"></span>') +
      '</nav></div>';
    document.querySelector('main').insertAdjacentHTML('beforeend', pagerHtml);
  }

  /* ---------- ④ 入场动效 ---------- */
  try {
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!reduce && 'IntersectionObserver' in window) {
      var targets = document.querySelectorAll('.g-flow li, .entries .entry, .stage-doors .sd, .toc-grid a');
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting) { e.target.classList.add('rv-in'); io.unobserve(e.target); }
        });
      }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
      targets.forEach(function (t, i) {
        t.classList.add('rv');
        t.style.transitionDelay = (Math.min(i % 6, 5) * 55) + 'ms';
        io.observe(t);
      });
      /* 兑底：页面加载 2.5s 后强制显影，保证打印/截图/异常场景不丢失内容 */
      setTimeout(function () {
        document.querySelectorAll('.rv:not(.rv-in)').forEach(function (t) { t.classList.add('rv-in'); });
      }, 2500);
    }
  } catch (e) { /* 动效失败不影响内容 */ }

  /* ---------- ⑦ 学段选择承接：点过学段卡/直达后，提醒下拉默认选中该学段 ---------- */
  try {
    var savedStage = localStorage.getItem('jfm_stage');
    var subStage = document.getElementById('sub-stage');
    if (savedStage && subStage) subStage.value = savedStage;
    document.querySelectorAll('.stage-chips a[data-stage], .stage-doors .sd[data-stage] a').forEach(function (a) {
      a.addEventListener('click', function () {
        var host = a.closest('[data-stage]');
        var stage = a.getAttribute('data-stage') || (host && host.getAttribute('data-stage'));
        if (stage) { try { localStorage.setItem('jfm_stage', stage); } catch (e) {} }
      });
    });
  } catch (e) {}
})();
