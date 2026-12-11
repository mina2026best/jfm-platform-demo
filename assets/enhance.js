/* enhance.js · v1.22 「九章建站」行为层
   职责：①全站 banner/入口卡艺术照片注入（带缓存指纹）
        ②子页章节条（sticky 分节导航，自动从 DOM 生成）
        ③章节诗集（page-banner 一句诗性引言）
        ④入场动效（IntersectionObserver，尊重 prefers-reduced-motion）
   纪律：不触碰 school-* 实景照片的展示位（entry-art data-art="schools"/"fact" 保留原实景） */
(function () {
  'use strict';
  var ENH = '20261211a';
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
  if (page === '' || page === 'index.html') {
    /* 首页：诗集挂进 hero 文案列末尾（胶囊行之下，杂志封面引言位） */
    var hw = document.querySelector('.hero-flex') || document.querySelector('.hero .wrap');
    if (hw && motto) hw.insertAdjacentHTML('beforeend', '<p class="pb-motto hero-motto">' + motto + '</p>');
  } else if (motto) {
    var pbFirst = document.querySelector('.page-banner');
    if (pbFirst) {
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
})();
