#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""花期册平台 · 多页构建脚本（v0.29 架构改版）
src/ 的样式 / 数据 / 功能模块 / HTML 骨架 → 多页站点（每页单文件自包含、可双击打开）。
用法：python3 build.py   （在网站目录执行）
"""
import os, re, sys, hashlib, json, datetime, email.utils

# v0.85：站点 URL 单源配置——切换正式域名时只改这一行（canonical/OG/JSON-LD/sitemap/robots 全站生效）
import os as _os
SITE_BASE = _os.environ.get('SITE_BASE', "https://mina2026best.github.io/jfm-platform-demo")

# v1.19d：版本双源——ENHANCE_VER 供缓存参数，PAGE_VER 供页脚可见版本戳（用户可辨识当前所看版本，排查「没变化」）
ENHANCE_VER = "20261230b"
PAGE_VER = "v1.27"
_os.environ.setdefault('SITE_BASE', SITE_BASE)
ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
OUT_DIR = ROOT  # 页面直接输出到网站根目录

# ============ 页面定义：文件名 / 标题 / 描述 / 包含 section / 页面主 CSS 钩子 ============
PAGES = [
    dict(file="index.html",  title="花期册 · 重庆家长升学指南（小升初 / 初升高 / 高考志愿）",
         desc="小升初对口与摇号、初升高指标到校与中考志愿、大学与专业选报的位次法——官方原文＋人话解读、升学日历、学校档案、择校对比，逐条标注来源。",
         sections=["stages", "home-top", "daohang", "cal-preview", "how"], hero=True),
    dict(file="news.html",   title="升学资讯中心 · 花期册",
         desc="政策速递、升学动态、家庭教育、安全提醒与办事提醒——编辑部采集并审核后发布，30 条内置资讯带官方来源；八卦社收录自媒体升学观点索引（非官方）。",
         sections=["news", "bagua"]),
    dict(file="calendar.html", title="升学日历 · 花期册",
         desc="幼升小到高考的关键节点、行动清单与提醒导出——按孩子学段自动过滤。",
         sections=["calendar"]),
    dict(file="policy.html", title="政策库与人话词典 · 花期册",
         desc="招生政策原文要点 + 人话版解读 + 32 条高频术语词典，逐条标注文号与生效日期。",
         sections=["policy"]),
    dict(file="quiz.html",   title="入学自查与材料清单 · 花期册",
         desc="3 问自查「我家能不能报」，一键生成入学材料清单（学段 × 户籍 × 住房）。",
         sections=["quiz"]),
    dict(file="schools.html", title="学校档案库 · 花期册",
         desc="学校档案库：公开概况（创办 / 校训 / 规模 / 师资 / 地址 / 官网）、招生范围与通勤参考，逐字段标注来源与核验日期。",
         sections=["sch-subnav", "schools"]),
    dict(file="schools-xx.html", title="小学档案 · 花期册",
         desc="5 所小学 + 九年一贯制学校档案：概况、划片、口碑来源层（官方/媒体/社区）、示范批次与学位紧张标注——逐条标注来源。",
         sections=["sch-subnav", "schools-xx"]),
    dict(file="schools-cz.html", title="初中档案 · 花期册",
         desc="12 所纯初中 + 23 所含初中部的完全中学档案：划片/摇号口径、七系系属与民转公标注——逐条标注来源。",
         sections=["sch-subnav", "schools-cz"]),
    dict(file="schools-gz.html", title="高中档案（含完中） · 花期册",
         desc="市级重点联招校、区县高中与完中档案：联招口径、指标到校、收费标准与市级重点标注——逐条标注来源。",
         sections=["sch-subnav", "schools-gz"]),
    dict(file="zhuanye.html", title="在渝招生专业库 · 花期册",
         desc="985/211 在渝招生专业库（210 个专业，掌上高考公开数据集采集；专业数随每年招生计划刷新）：开设校数、代表校与最新投档线区间，按专业找校——不做推荐排序、不含无来源统计。",
         sections=["sch-subnav", "zhuanye"]),
    # 档案库按主题拆页（原单页桌面 18420px / 手机 43102px）
    dict(file="schools-liangjiang.html", title="两江新区升学专题 · 花期册",
         desc="原江北 / 渝北家长必读：两江新区区划变动对划片、学校归属与报名口径的影响，逐条标注来源。",
         sections=["sch-subnav", "sch-lj"]),
    dict(file="schools-map.html", title="按通勤看学校（主城九区）· 花期册",
         desc="主城九区学校分布示意：按片区与通勤距离看学校，点击片区直接筛出该区学校档案。",
         sections=["sch-subnav", "sch-map"]),
    dict(file="schools-tier.html", title="梯队与七龙珠图谱 · 花期册",
         desc="七龙珠系直属 / 分校区 / 共办校怎么区分，小学初中高中的民间梯队口径与必读声明——不排位次、无官方背书。",
         sections=["sch-subnav", "sch-tier"]),
    dict(file="schools-koubei.html", title="各区口碑小学名单（民间口径）· 花期册",
         desc="按区分组的口碑小学参考名单：来源分官方 / 媒体 / 社区三级，不排位次、不构成择校承诺。",
         sections=["sch-subnav", "sch-koubei"]),
    dict(file="schools-guide.html", title="民办摇号与划片速查指南 · 花期册",
         desc="民办摇号怎么查与防骗、9 区划片公告官方直链、11 区县入学指南官方入口，入口逐条实测可达。",
         sections=["sch-subnav", "sch-guide"]),
    dict(file="compare.html", title="择校对比器 · 花期册",
         desc="选 2–3 所学校横向对比，差异标记「●」与「仅看差异」折叠视图；数据缺失如实标注。",
         sections=["compare"]),
    dict(file="zy.html",     title="志愿参考与路径地图 · 花期册",
         desc="2026 特招线位次换算 + 六大升学路径地图（普高统招 / 指标到校 / 民办 / 中职 / 艺体 / 国际班）。",
         sections=["zy"]),
    dict(file="daxue.html",  title="大学与专业库 · 近五年在渝投档线趋势 · 花期册",
         desc="C9 / 985 / 211 共 129 个在渝招生实体：2022–2026 本科批投档线五年趋势图（物理类 / 历史类，含位次与批线差）、一流学科、就业数据与官网直达，逐条标注来源与核验日期；不做排名、不构成录取预测。",
         sections=["daxue"]),
    dict(file="xiaoxue.html", title="小学名校库 · 示范名单与口碑参考 · 花期册",
         desc="重庆市级示范小学历批评定名单（5 批 24 所）+ 各区口碑参考（60 所，来源分层标注）+ 幼升小工具联动，逐条标注来源与核验日期；不做排名、不构成择校承诺。",
         sections=["xiaoxue"]),
    dict(file="chuzhong.html", title="初中名校库 · 七龙珠系办学图谱 · 花期册",
         desc="七龙珠系 64 实体办学关系图谱（直属本部 / 分校区 / 共办托管 / 民转公逐实体区分）+ 民办摇号防骗 + 各区头部公办参考，逐条标注来源与核验日期；不做排名、不构成录取预测。",
         sections=["chuzhong"]),
    dict(file="gaozhong.html", title="高中与联招库 · 六年联招线趋势 · 花期册",
         desc="重庆中考联招统一送档线 2021–2026 六年趋势、头部高中逐校录取线（逐条标注来源）、统招与指标到校双轨口径；不做排名、不构成录取预测。",
         sections=["gaozhong"]),
    dict(file="forum.html",  title="家长论坛 · 花期册",
         desc="幼升小 / 小升初 / 初升高 / 高考志愿 / 陪读生活分区讨论：择校对比、材料办理、政策疑问，同区家长一起交流；禁广告、涉政策需注明官方来源。",
         sections=["forum"]),
    dict(file="community.html", title="家长社区 · 花期册",
         desc="同城家长的实操帖与讨论：长幼随学实测、陪读房选择、跨区联招、复习计划分享。",
         sections=["community", "learn"]),
    dict(file="life.html",   title="生活服务 · 花期册",
         desc="陪读租房行情样本 + 陪读成本速算器（房租 + 生活 + 通勤 → 月度区间）；平台不参与居间。",
         sections=["life"]),
    dict(file="beans.html",  title="升学豆中心 · 花期册",
         desc="站内权益凭证：不生息、不可提现、不可转让；签到与内容贡献即可获得，发放四道闸门防通胀。",
         sections=["beans"]),
    dict(file="me.html",     title="我的 · 孩子档案与数据 · 花期册",
         desc="多孩档案、提醒收藏、升学豆、外观与数据管理（导出 / 导入 / 清空）——本机存储，可跨页联动。",
         sections=["fund", "me"]),
    dict(file="plans.html",  title="会员体系 · 花期册",
         desc="信息基础永远免费；工具与提醒付费，服务按权益分配。免费层完整可用。",
         sections=["plans"]),
    dict(file="biz.html",    title="B 端合作 · 花期册",
         desc="三类合作形态 + 资质审核 + 平台不背书承诺；意向登记通道。",
         sections=["biz"]),
    dict(file="data-sources.html", title="数据来源与核验 · 花期册",
         desc="站上每个数字都有出处：9 项已核验数据点，官方原文入口可点击。",
         sections=["data-sources"]),
    dict(file="daohang.html", title="常用网址导航 · 花期册",
         desc="69 个家长常用入口，逐条实测可打开：报名查分、区县划片、政策办事、学习资源、同城社区、健康心理、生活出行，分类导航 + 实时筛选。",
         sections=["daohang"]),
    dict(file="about.html",  title="关于与联系 · 花期册",
         desc="编辑与审核规范、线索通道、站点地图、边界与承诺。",
         sections=["how", "about"]),
    dict(file="search.html", title="站内搜索 · 花期册",
         desc="搜全站：学校 / 资讯 / 政策 / 术语一框聚合，附热门搜索词。",
         sections=["searchpage"]),
    dict(file="contact.html", title="联系与留言 · 花期册",
         desc="留言必达：内容纠错、功能建议、合作意向——留言写入本站后台，按时间可查。",
         sections=["contact"]),
    dict(file="wiki.html",   title="升学百科 · 花期册",
         desc="幼升小 / 小升初 / 初升高 / 高考四阶段全流程指南：时间轴 + 必办事项 + 常见误区 + 工具入口。",
         sections=["wiki"]),
    dict(file="problems.html", title="问题速查 · 花期册",
         desc="「我遇到 X 问题」组合速查：场景 → 政策条目 + 高频术语 + 站内工具，答案可点进原文核验。",
         sections=["problems", "guide-index"]),
    dict(file="faq.html",    title="家长 FAQ · 花期册",
         desc="20 个最常被问到的问题：入学 / 择校 / 政策 / 生活 / 会员，快问快答带入口链接。",
         sections=["faq"]),
    dict(file="sitemap.html", title="站点地图 · 花期册",
         desc="全部页面一览。",
         sections=[]),
]

# section 原文提取：从 template.html 抓 <section id="xxx">…</section>（含嵌套 div 的配对）
def extract_sections(tpl):
    secs = {}
    for m in re.finditer(r'<section id="([a-z-]+)"(\s+class="[^"]*")?>', tpl):
        sid = m.group(1)
        start = m.start()
        # 配对 </section>
        depth = 1
        idx = m.end()
        while depth > 0:
            nxt_open = tpl.find("<section", idx)
            nxt_close = tpl.find("</section>", idx)
            if nxt_close == -1:
                raise SystemExit("[build] section 未闭合：" + sid)
            if nxt_open != -1 and nxt_open < nxt_close:
                depth += 1
                idx = nxt_open + 8
            else:
                depth -= 1
                idx = nxt_close + len("</section>")
        secs[sid] = tpl[start:idx]
    return secs

def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()

def guard(name, body):
    if not body.strip():
        sys.exit(f"[build] 空模块：{name}")
    if "/*__BUILD_" in body or "__BUILD_PLACEHOLDER__" in body:
        sys.exit(f"[build] 模块含未解析占位符：{name}")
    # v0.54 防回归：bundle 用 defer 加载，执行期 readyState='interactive'，
    # 任何"非 loading 就同步 boot"的写法都会在 bundle 中段提前触发 boot，
    # 导致其后续模块的顶层 var 尚未赋值 → boot 链在 renderNews() 抛错中断。
    if "; bootOnce();" in body and "readyState !== 'loading'" in body:
        sys.exit(f"[build] {name}：禁止在 defer bundle 中同步 boot（须交由 DOMContentLoaded）")

def build_css():
    parts = ["/* ============ base ============ */\n" + read(f"{SRC}/styles/base.css")]
    for m in sorted(os.listdir(f"{SRC}/styles/modules")):
        if m.endswith(".css"):
            parts.append(f"\n/* ============ {m[:-4]} ============ */\n" + read(f"{SRC}/styles/modules/{m}"))
    css = "\n".join(parts)
    guard("css", css)
    return css

def build_js():
    """返回 (data_js, code_js)：数据与代码分文件——数据每天变，代码不变，
    合在一起会让每日更新把整个 bundle 换名、回访用户重下全部代码。"""
    data = read(f"{SRC}/data.js")
    guard("data.js", data)
    dn = os.path.join(SRC, "data-news.js")
    if os.path.exists(dn):
        extra = read(dn)
        guard("data-news.js", extra)
        data = data + "\n\n" + extra
    bg = os.path.join(SRC, "news", "bagua.json")
    if os.path.exists(bg):
        _bagua = json.load(open(bg, encoding="utf-8"))
        guard("news/bagua.json", json.dumps(_bagua, ensure_ascii=False))
        data = data + "\n\nwindow.BAGUA_DATA = " + json.dumps(_bagua, ensure_ascii=False) + ";"
    am = os.path.join(SRC, "data", "artmap.json")
    # 构建时自动重生成 artmap（N|资讯 / S|学校 / L|学堂），与数据文件保持同步
    try:
        if SRC not in sys.path: sys.path.insert(0, SRC)
        from article_gen import slugify as _sg
        artmap = {}
        _seed = json.load(open(os.path.join(SRC, "news", "seed.json"), encoding="utf-8"))
        for x in (_seed if isinstance(_seed, list) else []):
            t = x.get("t")
            if t: artmap["N|" + t] = "article-news-" + _sg(t) + ".html"
        _sch = json.load(open(os.path.join(SRC, "data", "schools.json"), encoding="utf-8"))
        for name in _sch:
            artmap["S|" + name] = "article-school-" + _sg(name) + ".html"

        _learn = json.load(open(os.path.join(SRC, "data", "learn.json"), encoding="utf-8"))
        for q in _learn.get("qa", []):
            artmap["L|" + q["q"]] = "article-learn-" + _sg(q["q"]) + ".html"
        for x in _learn.get("tips", []):
            artmap["L|" + x["q"]] = "article-experience-" + _sg(x["q"]) + ".html"
        json.dump(artmap, open(am, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"  · artmap 自动重生成 · {len(artmap)} 键")
    except Exception as _e:
        print("[build] artmap 重生成失败，回退读取现有文件:", _e)
        artmap = json.load(open(am, encoding="utf-8")) if os.path.exists(am) else {}
    if artmap:
        data += "\n\nvar ARTMAP = " + json.dumps(artmap, ensure_ascii=False) + ";"
    ln = os.path.join(SRC, "data", "learn.json")
    if os.path.exists(ln):
        learn = json.load(open(ln, encoding="utf-8"))
        data += "\n\nvar LEARN_QA = " + json.dumps(learn["qa"], ensure_ascii=False) + ";\nvar LEARN_TIPS = " + json.dumps(learn["tips"], ensure_ascii=False) + ";"
    sp = os.path.join(SRC, "data", "school_photos.json")
    if os.path.exists(sp):
        sphotos = json.load(open(sp, encoding="utf-8"))
        data += "\n\nvar SCHOOL_PHOTOS = " + json.dumps(sphotos, ensure_ascii=False) + ";"
    # v0.40：学校档案单一数据源——前端 SCHOOL_DB 由构建时从 src/data/schools.json 注入
    sj = os.path.join(SRC, "data", "schools.json")
    if os.path.exists(sj):
        _schools = json.load(open(sj, encoding="utf-8"))
        data += "\n\nvar SCHOOL_DB = " + json.dumps(_schools, ensure_ascii=False) + ";"
    # v1.13：学段核对稿（逐校人工核对，basis=分类依据）
    stj = os.path.join(SRC, "data", "schools_stage.json")
    if os.path.exists(stj):
        _stage = json.load(open(stj, encoding="utf-8"))
        data += "\n\nvar SCHOOL_STAGE_MAP = " + json.dumps(_stage, ensure_ascii=False) + ";"
    feats = []
    data_feats = []
    daxue_data = ""
    # 纯数据模块进数据文件（改数据不动代码缓存）
    DATA_FILES = {"10-demo-data.js", "55-daxue-data.js", "61-dragon-data.js", "64-koubei-data.js"}
    fdir = f"{SRC}/features"
    order = [l.strip() for l in read(f"{fdir}/_order.txt").splitlines() if l.strip() and not l.startswith("#")]
    seen = set()
    for f in order:
        p = os.path.join(fdir, f)
        if not os.path.exists(p):
            sys.exit(f"[build] _order.txt 引用了不存在的模块：{f}")
        seen.add(f)
        body = read(p)
        guard(f"features/{f}", body)
        block = f"/* ---------- {f[:-3]} ---------- */\n" + body
        if f == "55-daxue-data.js":
            daxue_data = block
        elif f in DATA_FILES:
            data_feats.append(block)
        else:
            feats.append(block)
    for f in sorted(os.listdir(fdir)):
        if f.endswith(".js") and f not in seen and f != "_order.txt":
            sys.exit(f"[build] 模块 {f} 未登记进 _order.txt")
    return data + "\n\n" + "\n\n".join(data_feats), "\n\n".join(feats), daxue_data

def nav_html(cur_file, demo_tag, searchbox):
    """生成顶栏（含真跳转链接）。cur_file 用于 aria-current。"""
    # v0.80：导航归并——6 个一级入口 + 下拉分组；全部子页面保留可达（解决 16 项认知过载）
    def _cur(href):
        return ' aria-current="page"' if href == cur_file else ""
    groups = [
        ("news.html", "资讯", None),
        ("calendar.html", "日历", None),
        ("quiz.html", "工具", [
            ("quiz.html", "入学自查"), ("schools.html", "学校档案"), ("compare.html", "择校对比"),
            ("zy.html", "志愿参考"), ("daxue.html", "大学与专业库"), ("zhuanye.html", "专业库"), ("gaozhong.html", "高中与联招库"), ("xiaoxue.html", "小学名校库"), ("chuzhong.html", "初中名校库"), ("problems.html", "问题速查"), ("daohang.html", "网址导航"),
        ]),
        ("policy.html", "政策资料", [
            ("policy.html", "政策库与人话词典"), ("wiki.html", "升学百科"), ("faq.html", "家长 FAQ"),
            ("data-sources.html", "数据来源与核验"),
        ]),
        ("forum.html", "论坛社区", [
            ("forum.html", "家长论坛"), ("community.html", "家长社区"), ("life.html", "生活服务"),
            ("beans.html", "升学豆"),
        ]),
        ("me.html", "我的", [
            ("me.html", "孩子档案"), ("plans.html", "会员体系"), ("biz.html", "B 端合作"), ("contact.html", "联系留言"), ("about.html", "关于"),
        ]),
    ]
    def a_group(g):
        href, label, children = g
        cur = ' aria-current="page"' if href == cur_file else ""
        if not children:
            return f'<a href="{href}"{cur}>{label}</a>'
        subs = "".join(f'<a href="{ch}"{_cur(ch)}>{t}</a>' for ch, t in children)
        return (f'<div class="nav-drop"{cur}>'
                f'<a href="{href}" aria-haspopup="true">{label}<span class="nd-caret" aria-hidden="true"></span></a>'
                f'<div class="nav-panel">{subs}</div></div>')
    nav = '<nav class="nav-main">' + "".join(a_group(g) for g in groups) + "</nav>"
    mobile = [
        ("daohang.html", "网址导航"), ("news.html", "升学资讯"), ("quiz.html", "入学自查"), ("calendar.html", "升学日历"),
        ("policy.html", "政策库"), ("schools.html", "学校档案"), ("compare.html", "择校对比"),
        ("zy.html", "志愿参考"), ("daxue.html", "大学与专业库"), ("gaozhong.html", "高中与联招库"), ("forum.html", "家长论坛"), ("community.html", "家长社区"),
        ("life.html", "生活服务"),
        ("search.html", "站内搜索"), ("problems.html", "问题速查"), ("faq.html", "家长 FAQ"), ("beans.html", "升学豆"),
        ("me.html", "我的"), ("biz.html", "B端合作"), ("plans.html", "会员", "cta"),
    ]
    mm = "<a href=\"{}\"{}>{}</a>".format
    mobile_html = "".join(
        (f'<a href="{m[0]}" class="{m[2]}">{m[1]}</a>' if len(m) > 2 and m[2] else f'<a href="{m[0]}">{m[1]}</a>')
        for m in mobile
    )
    logo_href = "index.html"
    return f'''<header class="top" role="banner">
  <div class="wrap">
    <a class="logo" href="{logo_href}" style="color:inherit;text-decoration:none"><span class="dot"></span>花期册<small>BLOOM ALMANAC · 重庆</small></a>
    {demo_tag}
    {searchbox}
    <div class="fs-ctl" role="group" aria-label="字号调节">
      <span class="fs-lead">字号</span>
      <button type="button" class="fs-btn" data-fs="md" aria-pressed="true">A</button>
      <button type="button" class="fs-btn" data-fs="lg" aria-pressed="false">A+</button>
      <button type="button" class="fs-btn" data-fs="xl" aria-pressed="false">A++</button>
    </div>
    {nav}
    <button class="nav-burger" id="navBurger" aria-label="打开菜单" aria-expanded="false" onclick="toggleMobileMenu()"><span></span><span></span><span></span></button>
  </div>
  <div class="mobile-menu" id="mobileMenu" hidden>
    {mobile_html}
  </div>
</header>'''

QUICKBAR = (
    '<nav class="m-quickbar" aria-label="移动端快捷导航">'
    '<a href="index.html">首页</a>'
    '<a href="schools.html">学校库</a>'
    '<a href="zy.html">志愿参考</a>'
    '<a href="news.html">资讯</a>'
    '<a href="faq.html">FAQ</a>'
    '</nav>'
)

def convert_links(html):
    """站内 #锚点 → 对应 .html 页面（模板正文用）。JS 里 goSearch/goNewsByKey 等已在源码跨页化。"""
    mapping = {
        "#news": "news.html", "#calendar": "calendar.html", "#policy": "policy.html",
        "#quiz": "quiz.html", "#schools": "schools.html", "#compare": "compare.html",
        "#zy": "zy.html", "#daxue": "daxue.html", "#gaozhong": "gaozhong.html", "#forum": "forum.html", "#community": "community.html",
        "#learn": "community.html", "#life": "life.html", "#beans": "beans.html",
        "#me": "me.html", "#plans": "plans.html", "#biz": "biz.html",
        "#data-sources": "data-sources.html", "#about": "about.html", "#how": "about.html",
        "#main": "index.html", "#searchpage": "search.html", "#faq": "faq.html", "#problems": "problems.html", "#wiki": "wiki.html", "#contact": "contact.html",
    }
    for anchor, page in mapping.items():
        html = html.replace(f'href="{anchor}"', f'href="{page}"')
    return html


# ---------- v0.81：资讯列表静态预渲染（与 30-news.js 渲染结果逐字节对齐） ----------
def _js_esc(x):
    return (str(x if x is not None else '').replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;'))

def _href_enc(u):
    import urllib.parse as _up
    try: return _js_esc(_up.quote(str(u), safe=":/?#[]@!$&'()*+,;=%~"))
    except Exception: return _js_esc(u)

def _js_seed(s):
    h = 5381
    for ch in str(s or ''):
        h = ((h * 33) ^ ord(ch)) & 0xFFFFFFFF
    return h

def _photo_pool_assign(items):
    """复刻 44-photos.js photoURLForItem：确定性 + 同页唯一（线性探测）"""
    pool = ['school-gate-1.jpg','school-gate-2.jpg','school-gate-3.jpg','school-gate-4.jpg',
            'school-gate-5.jpg','school-gate-6.jpg','school-gate-7.jpg',
            'school-building.jpg','school-building-2.jpg','school-building-3.jpg','school-building-4.jpg',
            'school-panorama.jpg','school-playground.jpg','school-library.jpg','school-courtyard.jpg',
            'school-students.jpg','school-hill.jpg','school-river.jpg','school-plaza.jpg',
            'school-gym.jpg','school-arts.jpg','school-science.jpg','school-culture.jpg',
            'study-desk.jpg','classroom.jpg','office-docs.jpg','calendar-desk.jpg','city-scape.jpg']
    used, out = {}, []
    for seed in items:
        n = len(pool); start = _js_seed(seed) % n; pick = pool[start]
        for i in range(n):
            f = pool[(start + i) % n]
            if not used.get(f): used[f] = 1; pick = f; break
        out.append(pick)
    return out

def _news_relevance(x):
    srcs = ['重庆市教育委员会','重庆市教育考试院','重庆招考网','华龙网','重庆市政府网','新华网重庆','人民网重庆','上游新闻','重庆日报','第1眼','上游','华龙']
    local_kw = ['重庆','渝','巴南','江北','渝北','沙坪坝','九龙坡','南岸','渝中','北碚','大渡口','涪陵','万州']
    k12_kw = ['小升初','幼升小','中考','高考','划片','摇号','指标到校','志愿填报','中考志愿','高考志愿','招生','学位','学区','转学','中小学','义务教育','双减','课后服务','教材','校园','家长','教委','普高','联招','考试','报名','录取','入学','K12','中小学校','区县','学业水平','合格考']
    neg_kw = ['职业','职教','高校','大学','学院','研究生','考研','雅思','托福','留学','党建','思政','国际交流','世校赛','技能大赛','双一流','就业','科研','论文','竞赛','本科','旅游','游客','文旅','出入境','马拉松','研考','研招','调剂']
    hay = x.get('t','') + ' ' + x.get('sum','') + ' ' + x.get('src','')
    score = 5 if any(k in x.get('src','') for k in srcs) else 0
    hits = 0
    for k in local_kw:
        if k in hay:
            hits += 1
            if hits >= 3: break
    score += min(hits, 3) * 2
    k12 = 0
    for k in k12_kw:
        if k in hay:
            k12 += 1
            if k12 >= 3: break
    score += min(k12, 3) * 2
    if any(k in hay for k in neg_kw): score -= 6
    return score

def build_news_static(artmap, limit=12):
    dn = os.path.join(SRC, "data-news.js")
    if not os.path.exists(dn): return ""
    txt = read(dn)
    m = re.search(r'var NEWS_FEED = (\[.*\]);?\s*$', txt, re.S)
    if not m:
        m = re.search(r'var NEWS_FEED = (\[.*?\n\]);', txt, re.S)
    if not m: return ""
    try:
        feed = json.loads(m.group(1))
    except Exception as _e:
        print("[build] 资讯静态化解析失败，跳过:", _e); return ""
    arr = [dict(x, _k='b'+str(i), _local=False) for i, x in enumerate(feed)]
    arr.sort(key=lambda x: str(x.get('date','')), reverse=True)                     # newsCombined 日期排序
    for x in arr: x['_rel'] = _news_relevance(x)
    arr.sort(key=lambda x: (0 if x['_rel'] >= 4 else 1,), )                          # 相关性分组（稳定排序保日期序）
    shown = arr[:limit]
    alts = {'政策速递':'政策文件主题配图','升学动态':'校园新闻主题配图','家庭教育':'家庭教育主题配图','安全提醒':'校园安全主题配图','办事提醒':'日历办事主题配图'}
    photos = _photo_pool_assign([x['_k'] + '|' + (x.get('t') or '') for x in shown])
    html = []
    for x, ph in zip(shown, photos):
        lead = x is shown[0]
        cat = x.get('cat','')
        art = artmap.get('N|' + x.get('t',''), '')
        if art: link = '<a class="ni-link" href="articles/' + art + '" title="阅读全文">' + _js_esc(x.get('t')) + '</a>'
        elif x.get('url'): link = '<a class="ni-link" href="' + _href_enc(x.get('url')) + '" target="_blank" rel="noopener" title="阅读原文">' + _js_esc(x.get('t')) + ' ↗</a>'
        else: link = '<span class="ni-link" role="text">' + _js_esc(x.get('t')) + '</span>'
        body = ''
        if x.get('body') or x.get('url'):
            body = '<div class="ni-body" hidden>' + _js_esc(x.get('body') or '') + ('<div style="margin-top:6px"><a href="' + _href_enc(x.get('url')) + '" target="_blank" rel="noopener">原文链接 ↗</a></div>' if x.get('url') else '') + '</div>'
        html.append('<div class="news-item' + (' lead' if lead else '') + '" data-key="' + _js_esc(x['_k']) + '" data-cat="' + _js_esc(cat) + '">'
            + '<div class="ni-cover" aria-hidden="true"><img loading="lazy" decoding="async" src="assets/photos/' + ph + '" alt="' + _js_esc(alts.get(cat) or '教育资讯主题配图') + '"></div>'
            + '<div class="ni-main"><div class="ni-head"><span class="ni-cat">' + _js_esc(cat) + '</span>'
            + ''.join('<span class="stage-tag">' + _js_esc(sg) + '</span>' for sg in (x.get('stages') or []))
            + '<span>' + _js_esc(x.get('src','')) + '</span><span>' + _js_esc(x.get('date','')) + '</span></div>'
            + '<h4 class="ni-title">' + link + ' <button class="ni-more" onclick="toggleNewsBody(this)" data-target="self">摘要 ▾</button></h4>'
            + ('<p class="ni-sum">' + _js_esc(x.get('sum')) + '</p>' if x.get('sum') else '')
            + body
            + '<div class="ni-actions"><button class="mini-btn" onclick="copyNewsItem(\'' + _js_esc(x['_k']) + '\')">复制转发</button></div>'
            + '</div></div>')
    return ''.join(html)


DIALOGS = None  # 缓存弹窗块

def extract_dialogs(tpl):
    """从模板尾部抓 4 个 <dialog>…</dialog> 与 toast/toTop。"""
    global DIALOGS
    if DIALOGS is not None:
        return DIALOGS
    blocks = []
    for did in ["school-modal", "order-modal", "news-editor", "kbd-modal"]:
        m = re.search(r'<dialog id="' + did + r'">[\s\S]*?</dialog>', tpl)
        if not m:
            raise SystemExit("[build] 未找到 dialog：" + did)
        blocks.append(m.group(0))
    toast = re.search(r'<div id="toast"[^>]*></div>', tpl)
    totop = re.search(r'<button class="to-top"[\s\S]*?</button>', tpl)
    toscript = re.search(r'<script>\s*\(function\(\)\{\s*var btn = document\.getElementById\(\'toTop\'\);[\s\S]*?</script>', tpl)
    DIALOGS = {
        "dialogs": "\n".join(blocks),
        "toast": toast.group(0) if toast else '<div id="toast" role="status" aria-live="polite"></div>',
        "totop": totop.group(0) if totop else "",
        "toscript": toscript.group(0) if toscript else "",
    }
    return DIALOGS

def page_title_tag(title):
    return f"<title>{title}</title>"

OG_TAGS = ('<meta property="og:image" content="' + SITE_BASE + '/assets/og-cover.jpg" />\n'
           '<meta property="og:url" content="' + SITE_BASE + '/{fname}" />\n'
           '<link rel="canonical" href="' + SITE_BASE + '/{fname}" />\n'
           '<meta property="og:site_name" content="花期册 · 重庆家长升学信息与生活服务平台" />\n'
           '<meta name="twitter:card" content="summary_large_image" />')

def encode_hrefs(html):
    """v0.53：href 中的非 ASCII（如中文百科链接）统一百分号编码，保证任何浏览器/环境都能打开。"""
    import urllib.parse as _up

    def _rep(m):
        u = m.group(1)
        if all(ord(ch) < 128 for ch in u):
            return m.group(0)
        return 'href="' + _up.quote(u, safe=":/?#[]@!$&'()*+,;=%~") + '"'
    return re.sub(r'href="([^"]+)"', _rep, html)

def build_page(page, tpl, secs, css, js):
    fname = page["file"]
    # 1) head：标题与描述替换（首屏页保留原 title/desc；其余用页面专属）
    head = tpl[: tpl.find("</head>") + len("</head>")]
    if fname != "index.html":
        head = re.sub(r"<title>[\s\S]*?</title>", page_title_tag(page["title"]), head, count=1)
        head = re.sub(r'<meta name="description" content="[^"]*" />',
                      f'<meta name="description" content="{page["desc"]}" />', head, count=1)
    # v0.43：全页注入分享标签
    head = head.replace('</head>', OG_TAGS.replace('{fname}', fname) + '\n</head>')
    # v0.80：每页 BreadcrumbList 结构化数据（首页 > 当前页）
    if fname != 'index.html':
        _base = SITE_BASE + '/'
        _pt = page.get('title', fname)
        _crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList",
                  "itemListElement": [
                      {"@type": "ListItem", "position": 1, "name": "首页", "item": _base},
                      {"@type": "ListItem", "position": 2, "name": _pt, "item": _base + fname}]}
        head = head.replace('</head>',
            '<script type="application/ld+json">' + json.dumps(_crumb, ensure_ascii=False) + '</script>\n</head>')
    # v0.96：FAQPage 结构化数据（faq 页专用，26 问 → 搜索富摘要）
    if fname == 'faq.html':
        _faq = re.search(r'<section id="faq"[^>]*>([\s\S]*?)\n</section>', tpl)
        if _faq:
            _ents = []
            for _m in re.finditer(r'<details class="faq-item"[^>]*data-cat="([^"]+)"(?! open)[^>]*>([\s\S]*?)</details>', _faq.group(1)):
                _qm = re.search(r'<span class="cat">[^<]*</span>(?:<a[^>]*>)?([^<]+?)(?:</a>)?</summary>\s*<div class="a">([\s\S]*?)</div>', _m.group(2))
                if not _qm:
                    continue
                _strip = lambda x: re.sub(r'<[^>]+>', '', re.sub(r'\s+', ' ', x)).strip()
                _ents.append({"@type": "Question", "name": _strip(_qm.group(1)),
                              "acceptedAnswer": {"@type": "Answer", "text": _strip(_qm.group(2))[:300]}})
            if _ents:
                _faqld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": _ents}
                head = head.replace('</head>',
                    '<script type="application/ld+json">' + json.dumps(_faqld, ensure_ascii=False) + '</script>\n</head>')
    # 2) body：三段式（ann+top 头部 / 主内容 / 尾部）
    body_start = tpl.find("<body>") + len("<body>")
    footer_start = tpl.find("<footer>")
    first_dialog = tpl.find('<dialog id="school-modal">')
    body_tpl = tpl[body_start:footer_start]
    footer = convert_links(tpl[footer_start:first_dialog])
    # 头部：ann-bar + .top 块（到 mobile-menu 结束）
    ann_m = re.search(r'<div class="ann-bar"[^>]*>[\s\S]*?</button>\s*</div>\s*</div>', body_tpl)
    ann = ann_m.group(0) if ann_m else ""
    # .top 整块（含 mobile-menu）：从 <div class="top"> 到 mobile-menu 结束的 </div>\n</div>
    top_m = re.search(r'<div class="top">[\s\S]*?</div>\s*</div>\s*(?=<header|<section|<main)', body_tpl)
    # 兜底：直接重建头部
    demo_tag_m = re.search(r'<span class="demo-tag">[^<]*</span>', body_tpl)
    demo_tag = demo_tag_m.group(0) if demo_tag_m else '<span class="demo-tag">重庆升学信息平台</span>'
    search_m = re.search(r'<(?:div|form) class="searchbox"[\s\S]*?<div id="search-panel"[^>]*></div>\s*</(?:div|form)>', body_tpl)
    searchbox = search_m.group(0) if search_m else ""
    top_html = nav_html(fname, demo_tag, searchbox)
    # 3) 主内容
    if page.get("hero"):
        hero_m = re.search(r'<header class="hero"[\s\S]*?</header>', body_tpl)
        hero = convert_links(hero_m.group(0)) if hero_m else ""
    else:
        hero = ""
    content = ""
    for sid in page["sections"]:
        if sid in secs:
            content += "\n" + convert_links(secs[sid])
    # v0.81b：节点提醒订阅条——全站页面统一注入（此前仅存在于模板、未进组装，属遗漏）
    if "subscribe" in secs and 'id="subscribe"' not in content:
        content += "\n" + convert_links(secs["subscribe"])
    # v0.81：资讯列表静态预渲染（SEO/CLS/无 JS 三收益）
    if fname == "news.html" and 'id="news-list"></div>' in content:
        try:
            _am = json.load(open(os.path.join(SRC, "data", "artmap.json"), encoding="utf-8"))
        except Exception:
            _am = {}
        _cards = build_news_static(_am, limit=12)
        if _cards:
            content = content.replace('id="news-list"></div>', 'id="news-list" data-covers="1">' + _cards + '</div>', 1)
    # v0.43：内容页注入页面级 h1（无障碍文档大纲 + SEO；首屏页跳过）
    # 有 page-banner 的页面：h1 以视觉隐藏方式并入 banner（避免与 banner 标题重复）；无 banner：显示 page-h1
    if not page.get("hero") and content and '<h1' not in content:
        page_h1 = re.sub(r'\s*·\s*花期册$', '', page.get("title", "")) or page.get("title", "")
        if 'class="page-banner"' in content:
            content = content.replace('class="page-banner"',
                'class="page-banner"', 1)
            content = re.sub(r'(<div class="page-banner">)',
                r'\1<h1 class="sr-only-h1">' + page_h1 + '</h1>', content, count=1)
        else:
            content = '<div class="wrap"><h1 class="page-h1">' + page_h1 + '</h1></div>\n' + content
    dlg = extract_dialogs(tpl)
    # 4) 公告条链接改 news.html
    ann = ann.replace('href="#news"', 'href="news.html"')
    # 旧锚点书签重定向脚本（进页后若带旧 #hash 自动跳对应页）
    hash_redirect = '<script>(function(){var h=location.hash;var m={"#news":"news.html","#calendar":"calendar.html","#policy":"policy.html","#quiz":"quiz.html","#schools":"schools.html","#compare":"compare.html","#zy":"zy.html","#daxue":"daxue.html","#gaozhong":"gaozhong.html","#forum":"forum.html","#community":"community.html","#learn":"community.html","#life":"life.html","#beans":"beans.html","#me":"me.html","#plans":"plans.html","#biz":"biz.html","#data-sources":"data-sources.html","#about":"about.html","#faq":"faq.html","#problems":"problems.html","#searchpage":"search.html","#wiki":"wiki.html","#contact":"contact.html"};if(h&&m[h]&&location.pathname.indexOf(m[h])===-1){location.replace(m[h]);}})();</script>'

    _crumb_html = ""
    _crumb_paths = {
        "schools.html": [("首页", "index.html"), ("学校档案库", "")],
        "schools-liangjiang.html": [("首页", "index.html"), ("学校档案库", "schools.html"), ("两江专题", "")],
        "schools-map.html": [("首页", "index.html"), ("学校档案库", "schools.html"), ("通勤地图", "")],
        "schools-tier.html": [("首页", "index.html"), ("学校档案库", "schools.html"), ("梯队与图谱", "")],
        "schools-koubei.html": [("首页", "index.html"), ("学校档案库", "schools.html"), ("口碑名单", "")],
        "schools-guide.html": [("首页", "index.html"), ("学校档案库", "schools.html"), ("报名指南", "")],
        "schools-xx.html": [("首页", "index.html"), ("学校档案库", "schools.html"), ("小学档案", "")],
        "schools-cz.html": [("首页", "index.html"), ("学校档案库", "schools.html"), ("初中档案", "")],
        "schools-gz.html": [("首页", "index.html"), ("学校档案库", "schools.html"), ("高中档案", "")],
        "xiaoxue.html": [("首页", "index.html"), ("小学名校库", "")],
        "chuzhong.html": [("首页", "index.html"), ("初中名校库", "")],
        "gaozhong.html": [("首页", "index.html"), ("高中与联招库", "")],
        "daxue.html": [("首页", "index.html"), ("大学与专业库", "")],
        "zy.html": [("首页", "index.html"), ("志愿参考", "")],
    }
    if fname in _crumb_paths:
        _parts = []
        for _nm, _hr in _crumb_paths[fname]:
            if _hr:
                _parts.append('<a href="' + _hr + '">' + _nm + '</a>')
            else:
                _parts.append('<span aria-current="page">' + _nm + '</span>')
        _crumb_html = '<nav class="crumbs" aria-label="面包屑">' + '<span class="c-sep">›</span>'.join(_parts) + '</nav>'
    out = head + "\n<body>\n\n" + f'<div id="readBar" aria-hidden="true"></div>\n\n<a class="skip-link" href="#main">跳到主要内容</a>\n\n' \
        + ann + "\n\n" + top_html + "\n\n" + '<main id="main">' + _crumb_html + hero + content + '</main>' \
        + "\n\n" + footer + "\n" + hash_redirect + "\n" + dlg["dialogs"] + "\n" + QUICKBAR + "\n" + dlg["toast"] + "\n" + dlg["totop"] + "\n" + dlg["toscript"] + "\n</body>\n</html>"
    # skip-link 目标：无 #main 时指到 body 顶部主内容
    if 'id="main"' not in out:
        out = out.replace('<a class="skip-link" href="#main">跳到主要内容</a>',
                          '<a class="skip-link" href="index.html">回到首页</a>')
    # og:* 页面级差异化（原全站同一串）
    _ogt = (page.get("title") or "").replace('"', "&quot;")
    _ogd = (page.get("desc") or "").replace('"', "&quot;")
    if _ogt:
        out = out.replace('<meta property="og:title" content="花期册 - 重庆升学政策与志愿指南" />',
                          f'<meta property="og:title" content="{_ogt}" />')
    if _ogd:
        out = out.replace('<meta property="og:description" content="小升初 / 初升高 / 高考志愿三条主线：可核验的政策原文、节点日历与工具，逐条标注来源。" />',
                          f'<meta property="og:description" content="{_ogd}" />')
    return encode_hrefs(out)

def main():
    tpl = read(f"{SRC}/template.html")
    # v2.3：学校计数替换必须在 extract_sections 之前（否则各页 secs 携带未替换占位符）
    try:
        _sch = json.load(open(os.path.join(SRC, "data", "schools.json"), encoding="utf-8"))
        _gg = sum(1 for v in _sch.values() if (v.get("办学性质") or "").startswith("公办"))
        _mb = sum(1 for v in _sch.values() if (v.get("办学性质") or "").startswith("民办"))
        tpl = (tpl.replace("__SCH_ALL__", str(len(_sch)))
                  .replace("__SCH_GG__", str(_gg))
                  .replace("__SCH_MB__", str(_mb))
                  .replace("20 所学校档案", f"{len(_sch)} 所学校档案"))
        # 大学与专业库计数（从 55-daxue-data.js 读取，防陈旧）
        try:
            _dxsrc = read(f"{SRC}/features/55-daxue-data.js")
            import re as _re
            _dxn = _re.search(r'schools\s*:\s*\[', _dxsrc)
            _dx_count = len(_re.findall(r'\{"id"', _dxsrc)) or len(_re.findall(r'"id"\s*:', _dxsrc))
            tpl = tpl.replace("__DX_ALL__", str(_dx_count))
        except Exception as _e2:
            print('[warn] 大学库计数注入失败：', repr(_e2))
            tpl = tpl.replace("__DX_ALL__", "129")
        tpl = tpl.replace("__BUILD_DATE__", datetime.date.today().isoformat())
    except Exception as _e:
        print('[warn] 学校计数注入失败：', repr(_e))
    css = build_css()
    data_js, js, daxue_js = build_js()
    # v1.12：专业总数（DAXUE majors 去重）注入 __ZY_ALL__
    try:
        _dm_start = daxue_js.index('var DAXUE = ') + len('var DAXUE = ')
        _daxue = json.loads(daxue_js[_dm_start : daxue_js.rindex('}') + 1])
        _majors = set()
        for _s in _daxue.get("schools", []):
            for _m in (_s.get("majors") or []):
                if _m and str(_m).strip(): _majors.add(str(_m).strip())
        tpl = tpl.replace("__ZY_ALL__", str(len(_majors)))
        # v1.17：门类映射（教育部《本科专业目录（2025年）》精确匹配；目录外名称如实不标）
        try:
            _catj = json.loads(read(os.path.join(SRC, "moe_catalog_2025.json")))
            _cmap = {m: c for m, c in _catj["map"].items() if m in _majors}
            tpl = tpl.replace("__MOE_CAT__", json.dumps(_cmap, ensure_ascii=False, separators=(",", ":")))
            tpl = tpl.replace("__MOE_ORDER__", json.dumps(_catj["order"], ensure_ascii=False))
        except Exception as _e2:
            print("[build] 门类映射注入失败:", _e2)
            tpl = tpl.replace("__MOE_CAT__", "{}")
            tpl = tpl.replace("__MOE_ORDER__", "[]")
    except Exception as _e:
        print("[build] __ZY_ALL__ 注入失败:", _e)
        tpl = tpl.replace("__ZY_ALL__", "210")
    # v0.44：P| 政策条目映射（ARTMAP 运行时合并），供问题速查真链
    _pmap = {}
    for _m in re.finditer(r'<div class="pol-item"[^>]*>\s*<(?:h3|h4)><a class="art-t" href="articles/(article-policy-[a-z0-9]+\.html)">([^<]+)</a>', tpl):
        _pmap["P|" + _m.group(2).strip()] = _m.group(1)
    if _pmap:
        data_js += "\n;(function(){ if(typeof ARTMAP !== 'undefined'){ for(var k in " + json.dumps(_pmap, ensure_ascii=False) + "){ ARTMAP[k] = " + json.dumps(_pmap, ensure_ascii=False) + "[k]; } } })();"
    secs = extract_sections(tpl)
    missing = [p for pg in PAGES for p in pg["sections"] if p not in secs]
    if missing:
        sys.exit("[build] 模板缺少 section：" + ",".join(set(missing)))
    # ---------- v0.51：CSS/JS 拆为外链资源（内容哈希命名，跨页长缓存） ----------
    # 文章页样式 = 主 css + art 附加段，两个使用方共享同一份 app.css
    built = []
    total = 0
    ART_CSS_EXTRA = """
  /* 文章详情页样式 */
  .crumb{font-size:12.5px;color:var(--muted);margin:18px 0 4px}
  .crumb a{color:var(--accent);text-decoration:none}
  .art{background:var(--paper);border:1px solid var(--line);border-radius:14px;padding:34px 36px;margin-top:10px}
  .art-kicker{font-family:var(--mono);font-size:11px;letter-spacing:.16em;color:var(--accent);text-transform:uppercase;margin-bottom:10px}
  .art h1{font-family:var(--serif);font-size:27px;color:var(--navy);line-height:1.35;margin:0 0 10px}
  .art-meta{display:flex;gap:14px;flex-wrap:wrap;font-family:var(--mono);font-size:11.5px;color:var(--muted);padding-bottom:16px;border-bottom:1px solid var(--line);margin-bottom:18px}
  .art-status{color:var(--acc);color:var(--accent)}
  .art-body{font-size:14.5px;color:var(--ink2);line-height:1.9}
  .art-body p{margin:0 0 14px}
  .art-body h3{font-family:var(--serif);font-size:17px;color:var(--navy);margin:18px 0 8px}
  .art-body a{color:var(--accent)}
  .art-table{width:100%;border-collapse:collapse;margin:12px 0}
  .art-table td{padding:9px 12px;border-bottom:1px solid var(--line);font-size:13.5px;vertical-align:top}
  .art-table td:first-child{width:110px;color:var(--ink);font-weight:500}
  .art-quote{background:var(--accent-soft);border-radius:8px;padding:10px 14px;font-size:13.5px;margin:8px 0;color:var(--ink2)}
  .badge-ok{font-family:var(--mono);font-size:10.5px;color:var(--accent);margin-right:6px}
  .verdict-big{display:inline-block;font-family:var(--mono);font-size:13px;font-weight:700;border-radius:6px;padding:4px 12px;margin-bottom:14px}
  .verdict-big.false{background:#F5E0DE;color:#B3261E}
  .verdict-big.warn{background:#F7EDD9;color:#8A6116}
  .verdict-big.ok{background:#E2F1EA;color:#0E7C66}
  .verdict-big.tag{background:var(--accent-soft);color:var(--accent)}
  .art-src{font-size:12.5px;color:var(--muted);border-left:3px solid var(--accent);padding:6px 12px;margin:12px 0}
  .art-tip{font-size:13px;color:var(--muted)}
  .art-link{color:var(--accent);text-decoration:none;border-bottom:1px dashed var(--accent)}
  .art-foot{margin-top:26px;padding-top:14px;border-top:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
  .art-back{font-size:13px;color:var(--accent);text-decoration:none;font-weight:600}
  .art-back:hover{text-decoration:underline}
  .art-note{font-size:12px;color:var(--muted)}
  html.theme-dark .art{background:var(--paper)}
  html.theme-dark .art-body{color:var(--ink2)}
  .art-photo{margin:2px 0 16px;border-radius:12px;overflow:hidden}
  .art-photo img{width:100%;display:block;aspect-ratio:21/9;object-fit:cover;object-position:center 42%}
  @media print{ .art-photo{display:none} }
  @media (max-width:720px){ .art{padding:22px 18px} .art h1{font-size:22px} }
  """
    full_css = css + ART_CSS_EXTRA
    assets_dir = os.path.join(ROOT, "assets")
    os.makedirs(assets_dir, exist_ok=True)
    css_hash = hashlib.sha256(full_css.encode()).hexdigest()[:8]
    js_hash = hashlib.sha256(js.encode()).hexdigest()[:8]
    data_hash = hashlib.sha256(data_js.encode()).hexdigest()[:8]
    css_file = f"app.{css_hash}.css"
    js_file = f"app.{js_hash}.js"
    data_file = f"data.{data_hash}.js"
    with open(os.path.join(assets_dir, css_file), "w", encoding="utf-8") as f:
        f.write(full_css)
    with open(os.path.join(assets_dir, js_file), "w", encoding="utf-8") as f:
        f.write(js)
    # v1.09：构建期从模板日历卡提取节点数据（订阅 CTA 全站可用，P1-2）
    import re as _re
    _cal_nodes = []
    for _m in _re.finditer(r'<div class="cal" data-stage="([^"]+)">([\s\S]*?)(?=<div class="cal" data-stage=|</section>|</div>\s*<div class="cal-wrap|$)', tpl):
        _stage = _m.group(1)
        _blk = _m.group(2)
        _d = _re.search(r'<span class="date">([\d]{4}-[\d]{2})', _blk)
        _t = _re.search(r'<(?:h3|h4)>([^<]+)</(?:h3|h4)>', _blk)
        if _d and _t:
            _cal_nodes.append({"stage": _stage, "date": _d.group(1), "title": _t.group(1)})
    if _cal_nodes:
        data_js += "\n\nvar CAL_NODES = " + json.dumps(_cal_nodes, ensure_ascii=False) + ";"
        built.append("CAL_NODES · %d 个节点" % len(_cal_nodes))
    # v1.10：图片尺寸表（CLS 修复 M3）
    try:
        from PIL import Image as _PILImage
        _pdirs = [os.path.join(ROOT, "assets", "photos"), os.path.join(ROOT, "assets", "photos", "schools")]
        _dims = {}
        for _pdir in _pdirs:
            if not os.path.isdir(_pdir):
                continue
            for _fn in sorted(os.listdir(_pdir)):
                if _fn.endswith(".webp"):
                    try:
                        _im = _PILImage.open(os.path.join(_pdir, _fn))
                        _rel = _fn if _pdir.endswith("photos") else "schools/" + _fn
                        _dims[_rel.replace(".webp", ".jpg")] = list(_im.size)
                    except Exception:
                        pass
        if _dims:
            data_js += "\n\nvar PHOTO_DIM = " + json.dumps(_dims) + ";"
            built.append("PHOTO_DIM · %d 张" % len(_dims))
    except Exception as _e:
        print("[build] PHOTO_DIM 跳过:", _e)
    with open(os.path.join(assets_dir, data_file), "w", encoding="utf-8") as f:
        f.write(data_js)
    # v1.10：daxue 数据独立分包（549KB 不再全站加载；daxue/me/search 三页按需）
    daxue_file = "data-daxue." + hashlib.sha256(daxue_js.encode()).hexdigest()[:8] + ".js"
    with open(os.path.join(assets_dir, daxue_file), "w", encoding="utf-8") as f:
        f.write(daxue_js)

    # 数据必须先于代码执行（两个 defer 按文档顺序）
    js_tags = f'<script src="assets/{data_file}" defer></script>\n<script src="assets/{js_file}" defer></script>'
    # 清理旧哈希产物，防 assets/ 膨胀
    for fn in os.listdir(assets_dir):
        if (fn.startswith("app.") and fn not in (css_file, js_file)) or \
           (fn.startswith("data.") and fn.endswith(".js") and fn != data_file):
            os.remove(os.path.join(assets_dir, fn))
    built.append(f"assets/{css_file} · {len(full_css)//1024} KB")
    built.append(f"assets/{js_file} · {len(js)//1024} KB")
    built.append(f"assets/{data_file} · {len(data_js)//1024} KB")

    # 404 兜底页（门户标配）
    demo_tag_m = re.search(r'<span class="demo-tag">[^<]*</span>', tpl)
    demo_tag = demo_tag_m.group(0) if demo_tag_m else '<span class="demo-tag">重庆升学信息平台</span>'
    nf = (
        '<!doctype html>\n<html lang="zh-CN">\n<head>\n'
        '<meta charset="utf-8" />\n<meta name="viewport" content="width=device-width, initial-scale=1" />\n'
        '<title>页面未找到 · 花期册</title>\n<meta name="theme-color" content="#24344D" />\n'
        '<link rel="stylesheet" href="assets/' + css_file + '" />\n</head>\n<body>\n'
        '<div class="top"><div class="wrap">'
        '<a class="logo" href="index.html" style="color:inherit;text-decoration:none"><span class="dot"></span>花期册<small>BLOOM ALMANAC - CHONGQING</small></a> '
        + demo_tag +
        '</div></div>\n'
        '<section><div class="wrap" style="text-align:center;padding:70px 20px">'
        '<div style="font-family:var(--mono);font-size:64px;color:var(--accent);font-weight:700">404</div>'
        '<h1 style="font-family:var(--serif);font-size:26px;color:var(--navy);margin:8px 0 10px">页面走丢了</h1>'
        '<p style="color:var(--ink2);font-size:14.5px;margin-bottom:22px">你要找的页面不存在或已迁移——多页改版后旧锚点会自动重定向，此处是兜底入口。</p>'
        '<p style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap">'
        '<a class="btn-main" href="index.html" style="text-decoration:none">回首页</a>'
        '<a class="mini-btn" href="search.html" style="text-decoration:none;padding:10px 18px">去搜索</a>'
        '<a class="mini-btn" href="faq.html" style="text-decoration:none;padding:10px 18px">看 FAQ</a>'
        '</p></div></section>'
        '<footer><div class="wrap"><p style="font-size:12px;color:var(--muted)">花期册 · 重庆家长升学信息与生活服务平台</p></div></footer>'
        '</body>\n</html>'
    )
    with open(os.path.join(OUT_DIR, "404.html"), "w", encoding="utf-8") as f:
        f.write(nf)

    # ---------- v1.19：今日小贴士（构建期注入，按日期确定性轮换，来源标词典） ----------
    def build_today_tip(tpl_src):
        import datetime as _tipdt
        pairs = re.findall(r'<dt data-tg="([^"]+)">([^<]+)</dt><dd>([^<]+)</dd>', tpl_src)
        if not pairs:
            return ''
        idx = _tipdt.date.today().toordinal() % len(pairs)
        cat, term, defi = pairs[idx]
        _esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        return ('<div class="tip-strip" role="note">'
                '<span class="tip-k">今日多懂一点</span>'
                '<span><b>' + _esc(term) + '</b> — ' + _esc(defi) + '</span>'
                '<a href="policy.html">词典全部 ' + str(len(pairs)) + ' 条 ↗</a>'
                '<span class="tip-k">每日轮换</span></div>')

    for pg in PAGES:
        if pg["file"] == "sitemap.html":
            # v0.82：分组目录式站点地图（替代遗留旧版）
            groups = [
                ("升学工具", "#0E7C66", [("quiz.html","入学自查"),("schools.html","学校档案"),("compare.html","择校对比"),("zy.html","志愿参考"),("daxue.html","大学与专业库"),("gaozhong.html","高中与联招库"),("calendar.html","升学日历"),("problems.html","问题速查"),("daohang.html","网址导航")]),
                ("学校档案库", "#0E7C66", [("schools.html","03.1 总览与筛选"),("schools-liangjiang.html","03.2 两江专题"),("schools-map.html","03.3 通勤地图"),("schools-tier.html","03.4 梯队与图谱"),("schools-koubei.html","03.5 口碑名单"),("schools-guide.html","03.6 报名指南")]),
                ("政策资料", "#24344D", [("policy.html","政策库与人话词典"),("wiki.html","升学百科"),("faq.html","家长 FAQ"),("data-sources.html","数据来源与核验")]),
                ("资讯与社区", "#C8342B", [("news.html","升学资讯"),("forum.html","家长论坛"),("community.html","家长社区"),("life.html","生活服务"),("beans.html","升学豆")]),
                ("会员与服务", "#B45309", [("plans.html","会员体系"),("biz.html","B 端合作"),("me.html","孩子档案"),("contact.html","联系留言")]),
                ("关于", "#6B7683", [("about.html","关于与联系"),("search.html","站内搜索"),("index.html","首页")]),
            ]
            import datetime as _dt
            _today = _dt.date.today().isoformat()
            ghtml = ""
            for gname, gcolor, links in groups:
                ghtml += '<div class="sm-group"><h3 style="border-left:4px solid %s;padding-left:10px">%s</h3><div class="sm-links">' % (gcolor, gname)
                for h, t in links:
                    ghtml += '<a href="%s">%s</a>' % (h, t)
                ghtml += '</div></div>'
            _art_n = len([f for f in os.listdir(os.path.join(ROOT, "articles")) if f.endswith(".html")]) if os.path.isdir(os.path.join(ROOT, "articles")) else 0
            import datetime as _dt2
            ghtml += ('<div class="sm-group"><h3 style="border-left:4px solid #8B95A0;padding-left:10px">文章库（自动生成）</h3>'
                      '<p class="cmp-note" style="margin-top:8px">资讯 / 政策 / 学校档案 / 学堂 / FAQ 详情页共 ' + str(_art_n) + ' 篇，由各列表页进入；'
                      '全量 URL 见 <a href="sitemap.xml">sitemap.xml</a>（最后更新 ' + _dt.date.today().isoformat() + '）。</p></div>')
            sm_head = '<title>站点地图 · 花期册</title><meta name="description" content="花期册全站页面分组导航：升学工具、政策资料、资讯社区、会员服务与文章库。" />'
            sm_body = ('<div class="wrap"><div class="sec-head"><span class="no">SITEMAP</span><h2>站点地图</h2></div>'
                       '<p class="sec-desc">全部页面按用途分组；各版块内的具体内容（每条政策、每所学校、每篇资讯）从对应列表页进入。</p>'
                       '<div class="sm-grid">' + ghtml + '</div></div>') if False else ('<div class="wrap"><div class="sec-head"><span class="no">SITEMAP</span><h2>站点地图</h2></div>'
                       '<p class="sec-desc">全部页面按用途分组；各版块内的具体内容（每条政策、每所学校、每篇资讯）从对应列表页进入。</p>'
                       '<div class="sm-grid">' + ghtml + '</div></div>')
            out = build_page(pg, tpl, secs, css, js)
            out = out.replace("<style>/*__BUILD_CSS__*/</style>", f'<link rel="stylesheet" href="assets/{css_file}" />\n<link rel="stylesheet" href="assets/enhance.css?v={ENHANCE_VER}" />')
            page_js_tags = js_tags
            if pg["file"] in ("daxue.html", "me.html", "search.html", "zhuanye.html"):
                page_js_tags = f'<script src="assets/{daxue_file}" defer></script>\n' + js_tags
            out = out.replace("<script>//__BUILD_JS__</script>", page_js_tags + f'<script src="assets/enhance.js?v={ENHANCE_VER}" defer></script>')
            # 替换主内容：定位 <main>…</main>
            import re as _re
            out = _re.sub(r'<main id="main">[\s\S]*?</main>', '<main id="main">' + sm_body + '</main>', out, count=1)
            out = _re.sub(r'<title>[\s\S]*?</title>', sm_head, out, count=1)
            if "/*__BUILD_CSS__*/" in out or "//__BUILD_JS__" in out:
                sys.exit(f"[build] 占位符未替换干净：{pg['file']}")
            path = os.path.join(OUT_DIR, pg["file"])
            with open(path, "w", encoding="utf-8") as f:
                f.write(out)
            h = hashlib.sha256(out.encode()).hexdigest()[:12]
            built.append(f"{pg['file']} · {len(out)//1024} KB · sha256:{h}")
            total += len(out)
            continue
        out = build_page(pg, tpl, secs, css, js)
        out = out.replace("<style>/*__BUILD_CSS__*/</style>", f'<link rel="stylesheet" href="assets/{css_file}" />\n<link rel="stylesheet" href="assets/enhance.css?v={ENHANCE_VER}" />')
        page_js_tags = js_tags
        if pg["file"] in ("daxue.html", "me.html", "search.html", "zhuanye.html"):
            page_js_tags = f'<script src="assets/{daxue_file}" defer></script>\n' + js_tags
        out = out.replace("<script>//__BUILD_JS__</script>", page_js_tags + f'<script src="assets/enhance.js?v={ENHANCE_VER}" defer></script>')
        if pg["file"] == "index.html":
            _tip = build_today_tip(tpl)
            if _tip:
                out = out.replace('<div id="today-tip" hidden></div>', '<div id="today-tip">' + _tip + '</div>')
        out = out.replace('<span id="page-ver" hidden></span>', f'页面版本 {PAGE_VER}')
        if "/*__BUILD_CSS__*/" in out or "//__BUILD_JS__" in out:
            sys.exit(f"[build] 占位符未替换干净：{pg['file']}")
        path = os.path.join(OUT_DIR, pg["file"])
        with open(path, "w", encoding="utf-8") as f:
            f.write(out)
        h = hashlib.sha256(out.encode()).hexdigest()[:12]
        built.append(f"{pg['file']} · {len(out)//1024} KB · sha256:{h}")
        total += len(out)
    # ---------- 文章详情页生成 ----------
    sys.path.insert(0, SRC)
    from article_gen import gen_articles
    art_css = css + """
  /* 文章详情页样式 */
  .crumb{font-size:12.5px;color:var(--muted);margin:18px 0 4px}
  .crumb a{color:var(--accent);text-decoration:none}
  .art{background:var(--paper);border:1px solid var(--line);border-radius:14px;padding:34px 36px;margin-top:10px}
  .art-kicker{font-family:var(--mono);font-size:11px;letter-spacing:.16em;color:var(--accent);text-transform:uppercase;margin-bottom:10px}
  .art h1{font-family:var(--serif);font-size:27px;color:var(--navy);line-height:1.35;margin:0 0 10px}
  .art-meta{display:flex;gap:14px;flex-wrap:wrap;font-family:var(--mono);font-size:11.5px;color:var(--muted);padding-bottom:16px;border-bottom:1px solid var(--line);margin-bottom:18px}
  .art-status{color:var(--acc);color:var(--accent)}
  .art-body{font-size:14.5px;color:var(--ink2);line-height:1.9}
  .art-body p{margin:0 0 14px}
  .art-body h3{font-family:var(--serif);font-size:17px;color:var(--navy);margin:18px 0 8px}
  .art-body a{color:var(--accent)}
  .art-table{width:100%;border-collapse:collapse;margin:12px 0}
  .art-table td{padding:9px 12px;border-bottom:1px solid var(--line);font-size:13.5px;vertical-align:top}
  .art-table td:first-child{width:110px;color:var(--ink);font-weight:500}
  .art-quote{background:var(--accent-soft);border-radius:8px;padding:10px 14px;font-size:13.5px;margin:8px 0;color:var(--ink2)}
  .badge-ok{font-family:var(--mono);font-size:10.5px;color:var(--accent);margin-right:6px}
  .verdict-big{display:inline-block;font-family:var(--mono);font-size:13px;font-weight:700;border-radius:6px;padding:4px 12px;margin-bottom:14px}
  .verdict-big.false{background:#F5E0DE;color:#B3261E}
  .verdict-big.warn{background:#F7EDD9;color:#8A6116}
  .verdict-big.ok{background:#E2F1EA;color:#0E7C66}
  .verdict-big.tag{background:var(--accent-soft);color:var(--accent)}
  .art-src{font-size:12.5px;color:var(--muted);border-left:3px solid var(--accent);padding:6px 12px;margin:12px 0}
  .art-tip{font-size:13px;color:var(--muted)}
  .art-link{color:var(--accent);text-decoration:none;border-bottom:1px dashed var(--accent)}
  .art-foot{margin-top:26px;padding-top:14px;border-top:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
  .art-back{font-size:13px;color:var(--accent);text-decoration:none;font-weight:600}
  .art-back:hover{text-decoration:underline}
  .art-note{font-size:12px;color:var(--muted)}
  html.theme-dark .art{background:var(--paper)}
  html.theme-dark .art-body{color:var(--ink2)}
  .art-photo{margin:2px 0 16px;border-radius:12px;overflow:hidden}
  .art-photo img{width:100%;display:block;aspect-ratio:21/9;object-fit:cover;object-position:center 42%}
  @media print{ .art-photo{display:none} }
  @media (max-width:720px){ .art{padding:22px 18px} .art h1{font-size:22px} }
  """
    # 文章页共享片段（与 build_page 同源重建）
    dlg = extract_dialogs(tpl)
    ann_m = re.search(r'<div class="ann-bar"[^>]*>[\s\S]*?</button>\s*</div>\s*</div>', tpl)
    ann_frag = (ann_m.group(0) if ann_m else "").replace('href="#news"', 'href="news.html"')
    search_m = re.search(r'<div class="searchbox">[\s\S]*?<div id="search-panel"[^>]*></div>\s*</div>', tpl)
    search_frag = search_m.group(0) if search_m else ""
    demo_m = re.search(r'<span class="demo-tag">[^<]*</span>', tpl)
    demo_frag = demo_m.group(0) if demo_m else '<span class="demo-tag">重庆升学信息平台</span>'
    # nav_html 在上方定义
    art_header = (
        '<div id="readBar" aria-hidden="true"></div>\n'
        '<a class="skip-link" href="index.html">回到首页</a>\n'
        + ann_frag + "\n" + nav_html("articles/x.html", demo_frag, search_frag) + "\n"
    )
    art_footer_raw = tpl[tpl.find("<footer>"): tpl.find('<dialog id="school-modal">')]
    art_footer_raw = art_footer_raw.replace('<script>//__BUILD_JS__</script>', '')  # 外链JS已单独注入
    art_footer = convert_links(art_footer_raw)
    art_dir = os.path.join(ROOT, "articles")
    articles = gen_articles(tpl, art_css, art_header, art_footer, dlg["dialogs"], "", art_dir, css_file=css_file, js_file=js_file)
    # v1.12：大学详情页（对标掌上高考院校详情；数据 100% DAXUE 真实采集）
    from article_gen import gen_daxue_pages, gen_qu_pages
    dx_made = gen_daxue_pages(daxue_js, art_css, art_header, art_footer, dlg["dialogs"], "", art_dir, css_file=css_file, js_file=js_file)
    built.append("articles/ · 大学详情页 %d 页" % len([x for x in dx_made if x.endswith(".html")]))
    # v1.13：区县专题页（对标本地宝「区县×学段」一页式；客户端渲染自全站数据包）
    qu_dir = os.path.join(ROOT, "qu")
    qu_made = gen_qu_pages(art_css, art_header, art_footer, dlg["dialogs"], "", qu_dir, css_file=css_file, js_file=js_file)
    built.append("qu/ · 区县专题页 %d 页" % len([x for x in qu_made if x.endswith(".html")]))
    qu_dir_post = os.path.join(ROOT, "qu")
    for _root_dir in (art_dir, qu_dir_post):
        for _fn in os.listdir(_root_dir):
            if _fn.endswith(".html"):
                _p = os.path.join(_root_dir, _fn)
                _h = open(_p, encoding="utf-8").read()
                _h2 = encode_hrefs(_h).replace(f'<script src="../assets/{js_file}" defer></script>',
                                               f'<script src="../assets/{data_file}" defer></script>\n<script src="../assets/{js_file}" defer></script>')
                if _h2 != _h:
                    open(_p, "w", encoding="utf-8").write(_h2)
    # sitemap 生成（GitHub Pages 域名，带 lastmod）
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    site = SITE_BASE + "/"
    lastmod = datetime.date.today().isoformat()
    for pg_ in PAGES:
        if pg_["file"] == "sitemap.html":
            continue  # sitemap.html 无实体页（站点地图由 footer 覆盖）
        sm.append(f"<url><loc>{site}{pg_['file']}</loc><lastmod>{lastmod}</lastmod></url>")
    for fn in sorted(os.listdir(os.path.join(ROOT, "qu"))):
        if fn.endswith(".html"):
            sm.append(f"<url><loc>{site}qu/{fn}</loc><lastmod>{lastmod}</lastmod></url>")
    for fn in sorted(os.listdir(art_dir)):
        if fn.endswith(".html"):
            content_head = open(os.path.join(art_dir, fn), encoding="utf-8").read()[:300]
            if "内容已更新" in content_head:
                continue
            sm.append(f"<url><loc>{site}articles/{fn}</loc><lastmod>{lastmod}</lastmod></url>")
    sm.append("</urlset>")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(sm))
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\nSitemap: " + site + "sitemap.xml\n")
    keep = set(articles) | {x for x in dx_made if x.endswith(".html")}
    stale = 0
    if os.path.isdir(art_dir):
        for fn in os.listdir(art_dir):
            if fn.endswith(".html") and fn not in keep:
                shell = (
                    '<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
                    '<meta name="robots" content="noindex"><title>内容已更新 · 花期册</title>'
                    '</head><body><p>该内容已更新合并，正在跳转…</p>'
                    '<script>location.replace("faq.html");</script></body></html>'
                )
                with open(os.path.join(art_dir, fn), "w", encoding="utf-8") as f:
                    f.write(shell)
                stale += 1
    if stale:
        built.append(f"articles/ · {len(articles)} 篇详情页（{stale} 个旧文件已转为跳转）")
    else:
        built.append(f"articles/ · {len(articles)} 篇详情页")


    # ---------- RSS 资讯订阅（v1.08）----------
    def _gen_rss():
        try:
            _items = []
            for _f in ("seed.json", "collected.json"):
                _p = os.path.join(SRC, "news", _f)
                if os.path.exists(_p):
                    _items.extend(json.load(open(_p, encoding="utf-8")))
            _deny = []
            _dp = os.path.join(SRC, "news", "url_deny.json")
            if os.path.exists(_dp):
                _deny = json.load(open(_dp, encoding="utf-8"))
            _items = [n for n in _items
                      if n.get("t") and n.get("url")
                      and not any(d in (n.get("url") or "") for d in _deny)]
            _items.sort(key=lambda n: n.get("date") or "", reverse=True)
            _items = _items[:30]
            from xml.sax.saxutils import escape as _xesc
            def _rfc822(d):
                try:
                    dt = datetime.datetime.strptime(d, "%Y-%m-%d").replace(
                        hour=8, tzinfo=datetime.timezone(datetime.timedelta(hours=8)))
                    return email.utils.format_datetime(dt)
                except Exception:
                    return ""
            now = email.utils.format_datetime(datetime.datetime.now(
                tz=datetime.timezone(datetime.timedelta(hours=8))))
            L = ['<?xml version="1.0" encoding="UTF-8"?>',
                 '<rss version="2.0"><channel>',
                 '<title>' + _xesc('花期册 · 重庆升学资讯') + '</title>',
                 '<link>' + SITE_BASE + '/</link>',
                 '<description>' + _xesc('重庆家长升学信息平台：政策、节点与学校信息，逐条标注来源与核验日期。') + '</description>',
                 '<language>zh-CN</language>',
                 '<lastBuildDate>' + now + '</lastBuildDate>']
            for n in _items:
                desc = re.sub(r"\s+", " ", (n.get("sum") or n.get("t") or ""))[:300]
                L.append('<item><title>' + _xesc(n["t"]) + '</title>'
                         + '<link>' + _xesc(n["url"]) + '</link>'
                         + '<description>' + _xesc('【' + (n.get("src") or '编辑部') + '·' + (n.get("date") or '') + '】' + desc) + '</description>'
                         + '<pubDate>' + _rfc822(n.get("date") or "") + '</pubDate>'
                         + '<guid>' + _xesc(n["url"]) + '</guid></item>')
            L.append('</channel></rss>')
            with open(os.path.join(ROOT, "rss.xml"), "w", encoding="utf-8") as f:
                f.write("\n".join(L) + "\n")
            built.append("rss.xml · %d 条资讯" % len(_items))
        except Exception as e:
            print("[build] RSS 生成失败（不影响页面）:", e)
    _gen_rss()

    print(f"[build] 多页构建 OK · {len(built)} 项 · 合计 {total//1024} KB")
    for b in built:
        print("  · " + b)

if __name__ == "__main__":
    main()
