#!/usr/bin/env python3
"""Albert & Mochi website builder.

    python3 build.py            -> builds the static site into dist/
    python3 build.py --pdf      -> also renders the worksheet PDFs (needs playwright + Chrome)

Content lives in site.json (playlists + every episode card) and episodes/<slug>.py (full episode pages).
To add an episode page: copy episodes/hawaiian_pizza.py, edit the text, set "page": true in site.json, rebuild.
"""
import html, importlib.util, json, os, shutil, sys, glob, datetime
from info_pages import AUTHOR, PAGES

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
S = json.load(open(os.path.join(ROOT, "site.json"), encoding="utf-8"))
BASE = S["base_url"].rstrip("/"); PFX = S.get("path_prefix", "").rstrip("/")
YT = S["youtube_channel"]
LANGS = ("en", "zh")
HL = {"en": "en", "zh": "zh-Hant"}
E = html.escape

UI = {
 "en": {"home": "Home", "playlists": "Playlists", "watch": "Watch on YouTube", "subscribe": "Subscribe", "switch": "中文", "all": "See all",
        "latest": "Latest episode", "soon": "Page coming soon", "worksheet": "Free worksheet", "dl": "Download worksheet (PDF)",
        "dl_note": "Science quiz, true-or-false, sorting, think-like-a-scientist questions, a hands-on experiment and an answer key. Free for home and classroom use.",
        "quick": "Quick answer", "chapters": "Chapters", "vocab": "Key words", "word": "Word", "meaning": "Meaning",
        "talk": "Talk about it", "talk_note": "Questions for parents and teachers to discuss after watching.",
        "faq": "Frequently asked questions", "sources": "Sources", "related": "Watch next", "episodes": "episodes",
        "video_soon": "Video coming soon", "about": "Albert is a curious alien. Mochi is a pizza-loving cat. Together they explain big ideas in simple English for kids aged 6–12.",
        "made": "Made for curious kids, parents and teachers.", "ill": "Illustrations are cartoons; real people are shown as stick figures.",
        "ep_word": "Episode", "play": "Play video"},
 "zh": {"home": "首頁", "playlists": "播放清單", "watch": "在 YouTube 觀看", "subscribe": "訂閱", "switch": "English", "all": "查看全部",
        "latest": "最新一集", "soon": "頁面即將推出", "worksheet": "免費工作紙", "dl": "下載工作紙（PDF）",
        "dl_note": "包括科學小測、是非題、分類、科學思考題、動手實驗及答案頁，家庭及課堂均可免費使用。",
        "quick": "快速答案", "chapters": "章節", "vocab": "重點英文生字", "word": "英文", "meaning": "中文意思",
        "talk": "親子／課堂討論", "talk_note": "看完影片後，家長和老師可以和小朋友討論以下問題。",
        "faq": "常見問題", "sources": "資料來源", "related": "延伸觀看", "episodes": "集",
        "video_soon": "影片即將推出", "about": "Albert 是一個好奇的外星人，Mochi 是一隻愛吃披薩的貓。他們用簡單英語，為 6–12 歲小朋友講解科學與大道理。",
        "made": "為好奇的小朋友、家長和老師而設。", "ill": "插圖為卡通繪畫，真實人物以火柴人表示。",
        "ep_word": "集數", "play": "播放影片"},
}

CUR = [""]   # directory of the page being rendered, e.g. "zh/episodes/x/"
def _rel(target):
    return "../" * CUR[0].count("/") + target
def u(lang, path=""):
    """relative link to a page ('' = home); works from file:// and on any host."""
    return _rel(("zh/" if lang == "zh" else "") + path + ("index.html" if path == "" or path.endswith("/") else ""))
def absu(lang, path=""): return f"{BASE}{PFX}{'/zh' if lang == 'zh' else ''}/{path}"
def asset(p): return _rel("assets/" + p)
def aasset(p): return f"{BASE}{PFX}/assets/{p}"

def load_episodes():
    eps = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "episodes", "*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        eps[m.EP["slug"]] = m.EP
    return eps
EPS = load_episodes()
for _f in sorted(glob.glob(os.path.join(ROOT, "ws", "*.py"))):
    _sp = importlib.util.spec_from_file_location("ws_" + os.path.basename(_f)[:-3], _f); _m = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_m)
    if _m.WS["slug"] in EPS: EPS[_m.WS["slug"]]["ws"] = _m.WS
for _c in S["catalog"]: _c["page"] = _c["slug"] in EPS
CAT = {c["slug"]: c for c in S["catalog"]}
PL = {p["id"]: p for p in S["playlists"]}

# ------------------------------------------------------------------ layout
def layout(lang, title, desc, path, body, jsonld=(), og_img=None, og_type="website", extra_head=""):
    t = UI[lang]; other = "zh" if lang == "en" else "en"
    og_img = og_img or aasset("img/hero-banner.webp")
    alts = "".join(f'<link rel="alternate" hreflang="{HL[l]}" href="{absu(l, path)}">' for l in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{absu("en", path)}">'
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in jsonld)
    nav = "".join(f'<a href="{u(lang, "playlists/" + p["id"] + "/")}">{p["emoji"]} {E(p[lang]["name"])}</a>' for p in S["playlists"])
    font = "https://fonts.googleapis.com/css2?family=Noto+Sans+HK:wght@400;700;900&display=swap" if lang == "zh" else ""
    return f"""<!DOCTYPE html>
<html lang="{HL[lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google-site-verification" content="Hyfr9IAHyZ7yj-QbscYGizQPVhBKiuF5eELmPvBva_U" />
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{absu(lang, path)}">
{alts}
<meta property="og:type" content="{og_type}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{absu(lang, path)}"><meta property="og:image" content="{og_img}"><meta property="og:site_name" content="{E(S['name'])}">
{extra_head or '<meta name="twitter:card" content="summary_large_image">'}
<link rel="icon" href="{asset('img/favicon-32.png')}" sizes="32x32"><link rel="apple-touch-icon" href="{asset('img/apple-touch-icon.png')}">
<link rel="preload" href="{asset('fonts/LuckiestGuy.woff2')}" as="font" type="font/woff2" crossorigin>
{'<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="' + font + '">' if font else ''}
<link rel="stylesheet" href="{asset('style.css')}">
{ld}
</head>
<body class="lang-{lang}">
<header class="top">
  <div class="wrap top-in">
    <a class="logo" href="{u(lang)}"><img src="{asset('img/icon-192.png')}" alt="" width="40" height="40"><span>Albert <b>&amp;</b> Mochi</span></a>
    <nav class="nav">
      <details class="pl-menu"><summary>{t['playlists']}</summary><div class="pl-drop">{nav}</div></details>
      <a class="lang" href="{u(other, path)}" hreflang="{HL[other]}">{t['switch']}</a>
      <a class="btn yt" href="{YT}?sub_confirmation=1" rel="noopener" target="_blank">▶ {t['subscribe']}</a>
    </nav>
  </div>
</header>
<main>
{body}
</main>
<footer class="foot">
  <div class="wrap">
    <p class="foot-logo">Albert <b>&amp;</b> Mochi</p>
    <p>{E(t['about'])}</p>
    <p class="foot-pl">{nav}</p>
    <p class="foot-info"><a href="{u(lang, 'about/')}">{'About' if lang == 'en' else '關於我們'}</a> · <a href="{u(lang, 'how-we-make/')}">{'How we make our videos' if lang == 'en' else '我們如何製作影片'}</a> · <a href="{u(lang, 'privacy/')}">{'Privacy' if lang == 'en' else '私隱政策'}</a></p>
    <p class="small">{E(t['made'])} {E(t['ill'])} © {datetime.date.today().year} Albert &amp; Mochi</p>
  </div>
</footer>
<script>
document.querySelectorAll('.yt-lite[data-id]').forEach(function(el){{
  el.addEventListener('click',function(){{
    var f=document.createElement('iframe');
    f.src='https://www.youtube-nocookie.com/embed/'+el.dataset.id+'?autoplay=1&rel=0'+(el.dataset.start?'&start='+el.dataset.start:'');
    f.title=el.getAttribute('aria-label')||'YouTube video'; f.allow='accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture'; f.allowFullscreen=true;
    el.replaceWith(f);
  }});
}});
document.querySelectorAll('a.seek').forEach(function(a){{
  a.addEventListener('click',function(e){{
    var f=document.querySelector('.player iframe'); if(!f) return; e.preventDefault(); f.src=f.src.split('?')[0]+'?rel=0&autoplay=1&start='+a.dataset.t;
    document.querySelector('.player').scrollIntoView({{behavior:'smooth'}});
  }});
}});
</script>
</body>
</html>"""

# ------------------------------------------------------------------ pieces
def card(lang, c, big=False):
    t = UI[lang]
    kq = kw_of(EPS[c["slug"]][lang]) if c["slug"] in EPS else ""
    alt = f"{kq} {'explained video' if lang == 'en' else '解說影片'}: {c[lang]}" if kq else c[lang]
    img = f'<img src="{asset("img/thumbs/" + c["thumb"] + ".webp")}" alt="{E(alt)}" width="640" height="360" loading="lazy">'
    tags = "".join(f'<span class="tag" style="--c:{PL[p]["color"]}">{PL[p]["emoji"]} {E(PL[p][lang]["name"])}</span>' for p in c["playlists"])
    if c.get("page"):
        return f'<a class="card{" big" if big else ""}" href="{u(lang, "episodes/" + c["slug"] + "/")}"><div class="th">{img}<span class="play">▶</span></div><div class="cb"><h3>{E(c[lang])}</h3><div class="tags">{tags}<span class="tag ws">📄 {t["worksheet"]}</span></div></div></a>'
    href = c.get("youtube") or YT
    return f'<a class="card soon" href="{href}" target="_blank" rel="noopener"><div class="th">{img}<span class="play">▶</span></div><div class="cb"><h3>{E(c[lang])}</h3><div class="tags">{tags}<span class="tag muted">{t["watch"]}</span></div></div></a>'

def shelf(lang, p, limit=None):
    t = UI[lang]; items = [c for c in S["catalog"] if p["id"] in c["playlists"]]
    cards = "".join(card(lang, c) for c in (items[:limit] if limit else items))
    return f"""<section class="shelf" id="{p['id']}" style="--c:{p['color']}">
  <div class="shelf-h"><h2><span class="em">{p['emoji']}</span> {E(p[lang]['name'])} <small>{len(items)} {t['episodes']}</small></h2>
  <a class="more" href="{u(lang, 'playlists/' + p['id'] + '/')}">{t['all']} →</a></div>
  <p class="shelf-d">{E(p[lang]['desc'])}</p>
  <div class="row">{cards}</div>
</section>"""

def person_ld(lang="en", full=False):
    p = {"@type": "Person", "@id": absu("en", "about/") + "#andy-suk", "name": AUTHOR["name"], "url": absu(lang, "about/")}
    if full:
        p.update({"jobTitle": AUTHOR[lang + "_job"], "knowsAbout": AUTHOR["knows"],
                  "hasCredential": {"@type": "EducationalOccupationalCredential", "credentialCategory": "degree", "name": AUTHOR["cred"]},
                  "description": PAGES["about"][lang]["desc"], "email": AUTHOR["email"], "sameAs": [YT]})
    return p

def org_ld():
    return {"@context": "https://schema.org", "@type": "Organization", "@id": BASE + PFX + "/#org", "name": S["name"], "url": BASE + PFX + "/",
            "logo": aasset("img/icon-512.png"), "sameAs": [YT], "founder": person_ld()}

def info_page(lang, key):
    t = UI[lang]; c = PAGES[key][lang]; path = key + "/"
    html_ = c["html"].replace("{icon}", asset("img/icon-192.png")).replace("{how}", u(lang, "how-we-make/")).replace("{yt}", YT).replace("{img}", asset("img/"))
    body = f'<div class="wrap info"><nav class="crumbs"><a href="{u(lang)}">{t["home"]}</a> › <span>{E(c["h1"])}</span></nav><article><h1>{E(c["h1"])}</h1>{html_}</article></div>'
    ld = [crumbs_ld(lang, [(t["home"], ""), (c["h1"], path)])]
    if key == "about":
        ld.append({"@context": "https://schema.org", "@type": "ProfilePage", "name": c["title"], "url": absu(lang, path), "inLanguage": HL[lang],
                   "mainEntity": person_ld(lang, full=True), "about": {"@id": BASE + PFX + "/#org"}})
        ld.append(org_ld())
    else:
        ld.append({"@context": "https://schema.org", "@type": "WebPage", "name": c["title"], "url": absu(lang, path), "inLanguage": HL[lang], "publisher": {"@id": BASE + PFX + "/#org"}})
    return layout(lang, c["title"], c["desc"], path, body, ld)

# ------------------------------------------------------------------ pages
def home(lang):
    t = UI[lang]
    latest = next(c for c in S["catalog"] if c.get("page"))
    chips = "".join(f'<a class="chip" style="--c:{p["color"]}" href="#{p["id"]}">{p["emoji"]} {E(p[lang]["name"])}</a>' for p in S["playlists"])
    h1 = "Fun science videos for curious kids" if lang == "en" else "給好奇小朋友的科學動畫"
    body = f"""
<section class="hero">
  <div class="wrap hero-in">
    <div class="hero-txt">
      <h1>{h1}</h1>
      <p>{E(S['tagline'][lang])}</p>
      <div class="chips">{chips}</div>
    </div>
    <img class="hero-img" src="{asset('img/hero-banner.webp')}" alt="Albert the alien and Mochi the cat" width="1200" height="520">
  </div>
</section>
<div class="wrap">
  <section class="latest"><h2>⭐ {t['latest']}</h2>{card(lang, latest, big=True)}</section>
  {''.join(shelf(lang, p, 8) for p in S['playlists'])}
</div>"""
    title = f"{S['name']} | " + ("Science Videos & Free Worksheets for Kids" if lang == "en" else "兒童科學動畫與免費工作紙")
    ld = [org_ld(), {"@context": "https://schema.org", "@type": "WebSite", "name": S["name"], "url": absu(lang), "inLanguage": HL[lang]}]
    return layout(lang, title, S["tagline"][lang], "", body, ld)

def playlist_page(lang, p):
    t = UI[lang]; items = [c for c in S["catalog"] if p["id"] in c["playlists"]]
    body = f"""<div class="wrap">
<nav class="crumbs"><a href="{u(lang)}">{t['home']}</a> › <span>{E(p[lang]['name'])}</span></nav>
<header class="pl-head" style="--c:{p['color']}"><h1><span class="em">{p['emoji']}</span> {E(p[lang]['name'])}</h1><p>{E(p[lang]['desc'])}</p></header>
<div class="grid">{''.join(card(lang, c) for c in items)}</div></div>"""
    path = f"playlists/{p['id']}/"
    title = f"{p[lang]['name']} | " + ("Kids Videos & Worksheets" if lang == "en" else "兒童動畫與工作紙") + f" | {S['name']}"
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": p[lang]["name"], "description": p[lang]["desc"], "url": absu(lang, path), "inLanguage": HL[lang],
           "hasPart": [{"@type": "CreativeWork", "name": c[lang], "url": absu(lang, "episodes/" + c["slug"] + "/")} for c in items if c.get("page")]},
          crumbs_ld(lang, [(t["home"], ""), (p[lang]["name"], path)])]
    return layout(lang, title, p[lang]["desc"], path, body, ld)

def crumbs_ld(lang, items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": absu(lang, p)} for i, (n, p) in enumerate(items)]}

def secs(ts):
    p = [int(x) for x in ts.split(":")]; return p[0] * 60 + p[1]

import re
def seo_desc(c):
    """SEO description = the question + the quick answer (plain text)."""
    a = re.sub(r"<[^>]+>", "", c["quick_a"]).strip()
    return f"{c['quick_q']} {a}" if lang_space(c) else f"{c['quick_q']}{a}"
def lang_space(c):
    return not any("\u4e00" <= ch <= "\u9fff" for ch in c["quick_q"])

def transcript(ep, lang, c, vid):
    """Full transcript grouped by chapter. English from lines.txt; Chinese from transcripts/<slug>.zh.json."""
    f = os.path.join(ROOT, "transcripts", ep["slug"] + ".json")
    if not os.path.exists(f): return "", ""
    groups = json.load(open(f, encoding="utf-8"))
    zh = {}
    if lang == "zh":
        fz = os.path.join(ROOT, "transcripts", ep["slug"] + ".zh.json")
        if not os.path.exists(fz): return "", ""
        zh = json.load(open(fz, encoding="utf-8"))
    times = {k: ts for ts, k in ep["chapters"]}
    names = {"en": {"Albert": "Albert", "Mochi": "Mochi", "Narrator": "Narrator"}, "zh": {"Albert": "Albert", "Mochi": "Mochi", "Narrator": "旁白"}}[lang]
    endt = "Ending" if lang == "en" else "結尾"
    kw = kw_of(c); out = []; plain = []
    for g in groups:
        k = g["ch"]; title = c["chapters"].get(k, endt) if k != "end" else endt
        ts = times.get(k)
        tlink = (f'<a class="seek" href="{"https://www.youtube.com/watch?v=" + vid + "&t=" + str(secs(ts)) + "s" if vid else "#"}" data-t="{secs(ts)}">{ts}</a> ' if ts else "")
        out.append(f"<h3>{tlink}{E(title)}</h3>")
        for i, sp, tx in g["lines"]:
            tx = zh.get(i, tx) if lang == "zh" else tx
            out.append(f'<p class="tl"><b class="sp-{sp.lower()}">{E(names[sp])}:</b> {E(tx)}</p>' if lang == "en" else f'<p class="tl"><b class="sp-{sp.lower()}">{E(names[sp])}：</b>{E(tx)}</p>')
            plain.append(f"{names[sp]}: {tx}")
    h2 = f"📜 Full transcript: {E(kw)} explained video" if lang == "en" else f"📜 完整文字稿：{E(kw)}解說影片"
    summ = "Read the full transcript ▾" if lang == "en" else "閱讀完整文字稿 ▾"
    note = "" if lang == "en" else '<p class="small">（影片為英文，以下為中文翻譯。）</p>'
    html_ = f'<section class="tx"><h2>{h2}</h2>{note}<details><summary>{summ}</summary>{"".join(out)}</details></section>'
    return html_, "\n".join(plain)

def kw_of(c):
    return c["quick_q"].rstrip("?？ ")

def episode_page(lang, ep):
    t = UI[lang]; c = dict(ep[lang]); c["description"] = seo_desc(c)
    c["title"] = f"{c['quick_q']} Explained Video" if lang == "en" else f"{c['quick_q']}解說影片"
    kw = kw_of(c); KW = E(kw)
    ud = ep.get("updated", ep["upload_date"]); y, mo, d = (int(x) for x in ud.split("-"))
    MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    upd = (f'<p class="updated">✅ Last updated &amp; fact-checked: <time datetime="{ud}">{d} {MON[mo-1]} {y}</time> · checked against the sources listed below</p>' if lang == "en"
           else f'<p class="updated">✅ 最後更新及查證：<time datetime="{ud}">{y} 年 {mo} 月 {d} 日</time> · 已根據下方資料來源查證</p>')
    upd += (f'<p class="byline">✍️ By <a href="{u(lang, "about/")}" rel="author">Andy Suk</a> · 💭 A real question from a curious kid · 🤖 Drafted with AI, then reviewed &amp; fact-checked by a human · <a href="{u(lang, "how-we-make/")}">How we make our videos</a></p>' if lang == "en"
            else f'<p class="byline">✍️ 作者：<a href="{u(lang, "about/")}" rel="author">Andy Suk</a> · 💭 題目來自小朋友的真實提問 · 🤖 AI 協助起草，再經真人審閱及查證 · <a href="{u(lang, "how-we-make/")}">我們如何製作影片</a></p>')
    kwq = E(c["quick_q"])
    intro = (f"<p class=\"kw-intro\"><strong>{kwq}</strong> In this explained video for kids, Albert and Mochi answer the question “{KW}” step by step. Below you'll find the full answer, key words, discussion questions, FAQs and a free worksheet for “{KW}”.</p>"
             if lang == "en" else
             f"<p class=\"kw-intro\"><strong>{kwq}</strong>在這部解說影片中，Albert 和 Mochi 一步一步解答「{KW}」這個問題。下面有完整答案、重點生字、討論問題、常見問題，以及關於「{KW}」的免費工作紙。</p>")
    faq_items = [(c["quick_q"], re.sub(r"<[^>]+>", "", c["quick_a"]).strip())] + list(c["faq"])
    if ep.get("ws"): faq_items += [(q, a) for q, a in ep["ws"][lang]["think"]]   # science "why" questions from the worksheet
    _seen = set(); faq_items = [x for x in faq_items if not (x[0] in _seen or _seen.add(x[0]))]; slug = ep["slug"]; path = f"episodes/{slug}/"; p0 = PL[ep["playlists"][0]]
    vid = ep.get("youtube_id")
    thumb = asset("img/" + ep["thumb"]); athumb = aasset("img/" + ep["thumb"])
    if vid:
        player = (f'<iframe src="https://www.youtube.com/embed/{vid}?rel=0" title="{KW} {"explained video" if lang == "en" else "解說影片"}" loading="lazy" '
                  f'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>')
    else:
        player = f'<div class="yt-lite soon" style="background-image:url({thumb})"><span class="soon-badge">{t["video_soon"]}</span></div>'
    chap = "".join(f'<li><a class="seek" href="{"https://www.youtube.com/watch?v=" + vid + "&t=" + str(secs(ts)) + "s" if vid else "#" + k}" data-t="{secs(ts)}"><b>{ts}</b> {E(c["chapters"][k])}</a></li>' for ts, k in ep["chapters"])
    ws = f"""<aside class="ws-box">
  <div class="ws-ic">📄</div>
  <div><h2>{t['worksheet']}: {KW}</h2><p>{E(t['dl_note'])}</p>
  <a class="btn dl" href="{asset('worksheets/' + slug + '-' + lang + '.pdf')}" download>⬇ {t['dl']}</a>
  {f'<a class="btn ghost" href="{asset("worksheets/" + slug + "-" + ("zh" if lang == "en" else "en") + ".pdf")}" download>{"中文版" if lang == "en" else "English version"}</a>'}</div>
</aside>"""
    art = ""
    for i, s in enumerate(c["sections"]):
        fig = f'<figure><img src="{asset("img/" + s["img"])}" alt="{KW}: {E(s["alt"])}" width="1200" height="675" loading="lazy"></figure>' if s.get("img") else ""
        extra = f'<figure class="diag"><img src="{asset("img/" + s["fig"][0])}" alt="{KW}: {E(s["fig"][1])}" width="1200" height="675" loading="lazy"><figcaption>{E(s["fig"][1])}</figcaption></figure>' if s.get("fig") else ""
        art += f'<section class="art-s"><h2>{E(s["h2"])}</h2>{fig}{"".join("<p>" + p + "</p>" for p in s["p"])}{extra}</section>'
        if i == 2: art += ws.replace('class="ws-box"', 'class="ws-box mid"')
    vocab = "".join(f"<tr><td><b>{E(w)}</b></td><td>{E(m)}</td></tr>" for w, m in c["vocab"])
    tx_html, tx_text = transcript(ep, lang, c, vid)
    talk = "".join(f"<li>{E(q)}</li>" for q in c["talk"])
    faq = "".join(f'<div class="qa"><h3>{E(q)}</h3><p>{E(a)}</p></div>' for q, a in faq_items)
    srcs = ep["en"]["sources"]
    src = "".join((f'<li><a href="{E(h)}" rel="noopener" target="_blank">{E(n)}</a></li>' if h else f"<li>{E(n)}</li>") for n, h in srcs)
    rel = "".join(card(lang, CAT[r]) for r in ep.get("related", []) if r in CAT)
    tags = "".join(f'<a class="tag" style="--c:{PL[p]["color"]}" href="{u(lang, "playlists/" + p + "/")}">{PL[p]["emoji"]} {E(PL[p][lang]["name"])}</a>' for p in ep["playlists"])
    body = f"""<div class="wrap ep">
<nav class="crumbs"><a href="{u(lang)}">{t['home']}</a> › <a href="{u(lang, 'playlists/' + p0['id'] + '/')}">{E(p0[lang]['name'])}</a> › <span>{E(c['h1'])}</span></nav>
<article>
<header class="ep-head"><div class="tags">{tags}<span class="tag age">👧 {E(c['age'])}</span></div><h1>{kwq} <span class="h1-sub">{E(c['h1'])}</span></h1>{upd}<p class="lede">{E(c['lede'])}</p>{intro}</header>
<div class="player">{player}</div>
<div class="ep-grid">
  <div class="ep-main">
    <section class="quick"><h2>💡 {t['quick']}: {E(c['quick_q'])}</h2><p>{c['quick_a']}</p></section>
    {art}
    <section class="vocab"><h2>📚 {t['vocab']}: {KW}</h2><table><thead><tr><th>{t['word']}</th><th>{t['meaning']}</th></tr></thead><tbody>{vocab}</tbody></table></section>
    <section class="talk"><h2>💬 {t['talk']}: {KW}</h2><p>{E(t['talk_note'])}</p><ol>{talk}</ol></section>
    {ws}
    <section class="faq"><h2>❓ {t['faq']}: {KW}</h2>{faq}</section>
    {tx_html}
    <section class="src"><h2>{t['sources']}</h2><ul>{src}</ul><p class="small">{E(t['ill'])}</p></section>
  </div>
  <aside class="ep-side">
    <div class="side-box"><h2>⏱ {t['chapters']}: {KW} {"explained video" if lang == "en" else "解說影片"}</h2><ol class="chap">{chap}</ol></div>
    <a class="btn yt wide" href="{('https://www.youtube.com/watch?v=' + vid) if vid else YT}" target="_blank" rel="noopener">▶ {t['watch']}</a>
    <a class="btn dl wide" href="{asset('worksheets/' + slug + '-' + lang + '.pdf')}" download>⬇ {t['dl']}</a>
  </aside>
</div>
</article>
<section class="related"><h2>🍿 {t['related']}</h2><div class="grid">{rel}</div></section>
</div>"""
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": c["h1"], "description": c["description"], "inLanguage": HL[lang],
           "image": athumb, "datePublished": ep["upload_date"], "dateModified": ep.get("updated", ep["upload_date"]), "author": person_ld(lang),
           "publisher": org_ld(), "mainEntityOfPage": absu(lang, path),
           "educationalLevel": "Primary school", "audience": {"@type": "EducationalAudience", "educationalRole": "student"}},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq_items]},
          crumbs_ld(lang, [(t["home"], ""), (p0[lang]["name"], f"playlists/{p0['id']}/"), (c["h1"], path)]),
          {"@context": "https://schema.org", "@type": "WebPage", "url": absu(lang, path), "name": c["title"], "inLanguage": HL[lang],
           "reviewedBy": person_ld(lang), "lastReviewed": ep.get("updated", ep["upload_date"]), "author": person_ld(lang), "publisher": {"@id": BASE + PFX + "/#org"}}]
    if vid:
        ld.append({"@context": "https://schema.org", "@type": "VideoObject", "name": c["h1"], "description": c["description"],
                   "thumbnailUrl": [athumb, f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"], "uploadDate": ep["upload_date"], "duration": ep["duration"],
                   "embedUrl": f"https://www.youtube.com/embed/{vid}", "contentUrl": f"https://www.youtube.com/watch?v={vid}", "inLanguage": "en", "isFamilyFriendly": True,
                   "publisher": org_ld(), "keywords": kw, **({"transcript": tx_text} if tx_text else {}), "potentialAction": {"@type": "SeekToAction", "target": f"https://www.youtube.com/watch?v={vid}&t={{seek_to_second_number}}", "startOffset-input": "required name=seek_to_second_number"},
                   "hasPart": [{"@type": "Clip", "name": c["chapters"][k], "startOffset": secs(ts), "url": f"https://www.youtube.com/watch?v={vid}&t={secs(ts)}s"} for ts, k in ep["chapters"]]})
    xh = ""
    if vid:
        xh = (f'<meta property="og:video" content="https://www.youtube.com/embed/{vid}"><meta property="og:video:secure_url" content="https://www.youtube.com/embed/{vid}">'
              f'<meta property="og:video:type" content="text/html"><meta property="og:video:width" content="1280"><meta property="og:video:height" content="720">'
              f'<meta name="twitter:card" content="player"><meta name="twitter:player" content="https://www.youtube.com/embed/{vid}"><meta name="twitter:player:width" content="1280"><meta name="twitter:player:height" content="720">'
              f'<link rel="preconnect" href="https://www.youtube.com"><link rel="preconnect" href="https://i.ytimg.com">')
    return layout(lang, c["title"], c["description"], path, body, ld, og_img=athumb, og_type="video.other" if vid else "article", extra_head=xh)

def page404():
    body = f'<div class="wrap nf"><h1>404</h1><p>Mochi ate this page! 🍕 / 這一頁被 Mochi 吃掉了！</p><p><a class="btn dl" href="{u("en")}">Home</a> <a class="btn ghost" href="{u("zh")}">首頁</a></p></div>'
    return layout("en", "Page not found | " + S["name"], "Page not found", "404.html", body)

# ------------------------------------------------------------------ build
def write(path, txt):
    p = os.path.join(DIST, path.lstrip("/")); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(txt)

def main():
    if os.path.exists(DIST): shutil.rmtree(DIST)
    os.makedirs(DIST)
    shutil.copytree(os.path.join(ROOT, "src"), os.path.join(DIST, "assets"))
    pages = []
    for lang in LANGS:
        pre = "zh/" if lang == "zh" else ""
        CUR[0] = pre; write(pre + "index.html", home(lang)); pages.append("")
        for p in S["playlists"]:
            CUR[0] = f"{pre}playlists/{p['id']}/"; write(f"{pre}playlists/{p['id']}/index.html", playlist_page(lang, p)); pages.append(f"playlists/{p['id']}/")
        for slug, ep in EPS.items():
            if CAT.get(slug, {}).get("page"):
                CUR[0] = f"{pre}episodes/{slug}/"; write(f"{pre}episodes/{slug}/index.html", episode_page(lang, ep)); pages.append(f"episodes/{slug}/")
        for key in PAGES:
            CUR[0] = f"{pre}{key}/"; write(f"{pre}{key}/index.html", info_page(lang, key)); pages.append(f"{key}/")
    CUR[0] = ""; write("404.html", page404().replace('href="zh/404.html"', 'href="zh/index.html"').replace('<meta name="description"', '<meta name="robots" content="noindex"><meta name="description"'))
    today = datetime.date.today().isoformat()
    urls = ""
    for path in dict.fromkeys(pages):
        for lang in LANGS:
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{HL[l]}" href="{absu(l, path)}"/>' for l in LANGS)
            lm = today
            if path.startswith("episodes/"):
                _ep = EPS.get(path.split("/")[1]); lm = _ep.get("updated", _ep["upload_date"]) if _ep else today
            urls += f"<url><loc>{absu(lang, path)}</loc><lastmod>{lm}</lastmod>{alts}</url>\n"
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{urls}</urlset>\n')
    vids = ""
    for slug, ep in EPS.items():
        vid = ep.get("youtube_id")
        if not (vid and CAT.get(slug, {}).get("page")): continue
        for lang in LANGS:
            c = ep[lang]; d = seo_desc(c)
            ttl = f"{c['quick_q']} Explained Video" if lang == "en" else f"{c['quick_q']}解說影片"
            m = re.match(r"PT(?:(\d+)M)?(?:(\d+)S)?", ep["duration"]); dur = int(m.group(1) or 0) * 60 + int(m.group(2) or 0)
            vids += (f"<url><loc>{absu(lang, 'episodes/' + slug + '/')}</loc><video:video>"
                     f"<video:thumbnail_loc>{aasset('img/' + ep['thumb'])}</video:thumbnail_loc><video:title>{E(ttl)}</video:title>"
                     f"<video:description>{E(d[:2000])}</video:description><video:player_loc>https://www.youtube.com/embed/{vid}</video:player_loc>"
                     f"<video:duration>{dur}</video:duration><video:publication_date>{ep['upload_date']}</video:publication_date>"
                     f"<video:family_friendly>yes</video:family_friendly></video:video></url>\n")
    write("video-sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">\n{vids}</urlset>\n')
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}{PFX}/sitemap.xml\nSitemap: {BASE}{PFX}/video-sitemap.xml\n")
    write(".nojekyll", "")
    if "--pdf" in sys.argv:
        import worksheet; worksheet.render_all(EPS, os.path.join(DIST, "assets", "worksheets"))
        os.makedirs(os.path.join(ROOT, "src", "worksheets"), exist_ok=True)
        for f in glob.glob(os.path.join(DIST, "assets", "worksheets", "*.pdf")): shutil.copy(f, os.path.join(ROOT, "src", "worksheets"))
    print("built", len(pages) * 1, "pages ->", DIST)

if __name__ == "__main__":
    main()
