"""Printable A4 worksheets (HTML -> PDF with headless Chrome)."""
import os, random, html
E = html.escape
ROOT = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(ROOT, "src")
TASTES = ["sweet", "salty", "sour", "bitter", "umami"]
ZH = {"sweet": "甜", "salty": "鹹", "sour": "酸", "bitter": "苦", "umami": "鮮"}

def T(lang, en, zh):
    return E(en) if lang == "en" else f'{E(en)}<span class="zh">{E(zh)}</span>'

CSS = """
@font-face{font-family:LG;src:url(file://%(src)s/fonts/LuckiestGuy.woff2)}
@font-face{font-family:FR;src:url(file://%(src)s/fonts/Fredoka.woff2);font-weight:300 700}
@page{size:A4;margin:12mm 13mm}
*{box-sizing:border-box}
body{font:11.5pt/1.38 FR,"Noto Sans CJK HK",sans-serif;color:#22203a;margin:0}
.page{page-break-after:always;position:relative;height:271mm;overflow:hidden;display:flex;flex-direction:column}
.page:last-child{page-break-after:auto}
.hd{display:flex;align-items:center;gap:12px;border-bottom:4px solid #22203a;padding-bottom:8px;margin-bottom:10px}
.hd img.ic{width:48px;height:48px;border-radius:50%%;border:3px solid #ffd23f}
.hd h1{font:22pt LG,"Noto Sans CJK HK";margin:0;line-height:1.05}
.hd .sub{font-size:10pt;color:#6d6a85}
.nm{display:flex;gap:18px;margin:6px 0 12px;font-weight:600}.nm span{flex:1;border-bottom:2px solid #999;padding-bottom:2px}
h2{font:14pt LG,"Noto Sans CJK HK";margin:10px 0 4px;color:#22203a;display:flex;align-items:center;gap:8px}
h2 .n{background:#ff9a3c;color:#fff;border-radius:50%%;width:28px;height:28px;display:inline-grid;place-items:center;font-size:13pt;border:2px solid #22203a}
.ins{font-size:10.5pt;color:#555;margin:0 0 8px}
.zh{display:block;font-size:.86em;color:#6d6a85;font-family:"Noto Sans CJK HK",sans-serif}
.match{display:grid;grid-template-columns:1fr 70px 1.7fr;row-gap:8px;align-items:center}
.match .w{font-weight:700;border:2px solid #22203a;border-radius:10px;padding:4px 10px;background:#eafff3}
.match .d{border:2px dashed #999;border-radius:10px;padding:4px 10px}
.dot{width:10px;height:10px;border-radius:50%%;background:#22203a;display:inline-block}
.bank{display:flex;gap:10px;flex-wrap:wrap;border:2px solid #22203a;border-radius:10px;padding:6px 10px;background:#fff4c2;margin-bottom:8px;font-weight:700}
.bl li{margin:8px 0}
.line{display:inline-block;min-width:110px;border-bottom:2px solid #22203a}
.mc li{margin:0 0 6px}
.opts{display:grid;grid-template-columns:1fr 1fr;gap:2px 14px;margin-top:3px}
.opts span::before{content:"◯ ";font-size:11pt}
.tf td{padding:4px 8px;border-bottom:1px solid #ddd}
.tf .b{white-space:nowrap;font-weight:700}
table{border-collapse:collapse;width:100%%}
.ord td{padding:4px 8px;border-bottom:1px solid #ddd}.ord .box{width:38px;height:30px;border:2px solid #22203a;border-radius:8px}
.taste th,.taste td{border:2px solid #22203a;padding:3px;text-align:center}.taste th{background:#1d1b4b;color:#fff;font-weight:600}
.taste td:first-child{text-align:left;font-weight:700;padding-left:10px}
.draw{display:flex;gap:18px;align-items:flex-start}
.pz.box{border-radius:14px;border-color:#22203a;background:#fff;box-shadow:none}
.pz{width:80mm;height:80mm;border-radius:50%%;border:6px solid #d99a4e;background:#fff8e6;flex:none;box-shadow:inset 0 0 0 10px #ffe2a6}
.wl{flex:1}.wl .l{border-bottom:2px solid #999;height:26px}
.ft{margin-top:auto;font-size:8.5pt;color:#888;display:flex;justify-content:space-between;border-top:1px solid #ddd;padding-top:4px}
.hero{width:100%%;height:52mm;object-fit:cover;border-radius:12px;border:3px solid #22203a;margin-bottom:6px}
.key{columns:2;column-gap:24px;font-size:11.5pt}.key h3{font:13pt LG;margin:10px 0 4px;break-after:avoid}
.key p,.key li{margin:2px 0}
.stamp{position:absolute;right:0;top:64px;transform:rotate(6deg);background:#ffd23f;border:3px solid #22203a;border-radius:12px;padding:4px 12px;font:12pt LG}
"""

def build_html(ep, lang):
    w = ep["worksheet"]; slug = ep["slug"]
    vocab = dict(ep["en"]["vocab"]); vzh = dict(ep["zh"]["vocab"])
    rnd = random.Random(slug); defs = w["match"][:]; rnd.shuffle(defs)
    ic = f"file://{SRC}/img/icon-192.png"
    title = E(w["title"]) + (f'<span class="zh" style="font-size:11pt">{E(w["zh_title"])}</span>' if lang == "zh" else "")
    foot = f'<div class="ft"><span>Albert &amp; Mochi · {E(w["title"])}</span><span>Free for home &amp; classroom use · szewang2805.github.io/albertmochi</span></div>'
    head = f'<div class="hd"><img class="ic" src="{ic}"><div><h1>{title}</h1><div class="sub">Albert &amp; Mochi Worksheet · Ages 6–12</div></div></div>'
    p1 = f"""<div class="page">{head}
<div class="nm"><span>Name{'／姓名' if lang == 'zh' else ''}:</span><span>Date{'／日期' if lang == 'zh' else ''}:</span></div>
<img class="hero" src="file://{SRC}/img/{w.get('hero', 'hp-s4.webp')}">
<h2><span class="n">A</span> {T(lang, "Word match", "生字配對")}</h2>
<p class="ins">{T(lang, "Draw a line from each word to its meaning.", "把每個英文生字連到正確的意思。")}</p>
<div class="match">""" + "".join(
        f'<div class="w">{E(a)} <span class="dot" style="float:right;margin-top:7px"></span></div><div></div><div class="d"><span class="dot"></span> {E(vocab[b])}{("<span class=zh>" + E(vzh[b]) + "</span>") if lang == "zh" else ""}</div>'
        for a, b in zip(w["match"], defs)) + f"""</div>
{foot}</div><div class="page">{head}<h2><span class="n">B</span> {T(lang, "Fill in the blanks", "填充")}</h2>
<p class="ins">{T(lang, "Use the words in the box.", "從方框中選出正確的字。")}</p>
<div class="bank">{''.join('<span>' + E(b) + '</span>' for b in w['bank'])}</div>
<ol class="bl">""" + "".join(f'<li>{E(s).replace("____", "<span class=line></span>")}</li>' for s, _ in w["blanks"]) + "</ol>"
    L = "ABCD"
    p2 = f"""
<h2><span class="n">C</span> {T(lang, "Choose the best answer", "選擇題")}</h2>
<p class="ins">{T(lang, "Colour in the circle next to the correct answer.", "把正確答案旁的圓圈填滿。")}</p>
<ol class="mc">""" + "".join(f'<li><b>{E(q)}</b><div class="opts">{"".join("<span>" + E(o) + "</span>" for o in opts)}</div></li>' for q, opts, _ in w["mc"]) + f"""</ol>{foot}</div><div class="page">{head}
<h2><span class="n">D</span> {T(lang, "True or false?", "是非題")}</h2>
<p class="ins">{T(lang, "Circle T (true) or F (false).", "圈出 T（對）或 F（錯）。")}</p>
<table class="tf">""" + "".join(f'<tr><td>{i + 1}. {E(s)}</td><td class="b">T &nbsp; / &nbsp; F</td></tr>' for i, (s, _) in enumerate(w["tf"])) + f"""</table>
<h2><span class="n">E</span> {T(lang, "Put the story in order", "故事排序")}</h2>
<p class="ins">{T(lang, "Write 1 to 5 in the boxes.", "在方框內寫上 1 至 5。")}</p>
<table class="ord">""" + "".join(f'<tr><td style="width:50px"><div class="box"></div></td><td>{E(w["order"][k][0])}</td></tr>' for k in w["order_show"]) + "</table>"
    so = w["sort"]; cr = w["create"]; op = w["opinion"]
    th = "".join(f"<th>{E(c[0])}{('<br>' + E(c[1])) if lang == 'zh' else ''}</th>" for c in so["cols"])
    shape = "pz" if cr.get("shape", "circle") == "circle" else "pz box"
    labels = "".join(f'<p><b>{T(lang, a, b)}</b></p><div class="l"></div>' for a, b in cr["labels"])
    stem = E(op["stem"]).replace("____", '<span class="line" style="min-width:200px"></span>', 1).replace("____", '<span class="line" style="min-width:300px"></span>')
    p3 = f"""
<h2><span class="n">F</span> {T(lang, *so["title"])}</h2>
<p class="ins">{T(lang, *so["ins"])}</p>
<table class="taste"><tr><th>{T(lang, *so.get("corner", ("Item", "項目")))}</th>{th}</tr>""" + "".join(f'<tr><td>{E(r)}</td>{"<td></td>" * len(so["cols"])}</tr>' for r in so["rows"]) + f"""</table>
{foot}</div><div class="page">{head}<h2><span class="n">G</span> {T(lang, *cr["title"])}</h2>
<p class="ins">{T(lang, *cr["ins"])}</p>
<div class="draw"><div class="{shape}"></div><div class="wl">{labels}</div></div>
<h2><span class="n">H</span> {T(lang, "Your opinion", "你的意見")}</h2>
<p class="ins">{T(lang, *op["ins"])}</p>
<p>{stem}</p>
<div class="wl"><div class="l"></div><div class="l"></div></div>
{foot}</div>"""
    ans_m = "".join(f"<li>{E(a)} – {E(vocab[a])}</li>" for a in w["match"])
    ans_b = "".join(f"<li>{E(a)}</li>" for _, a in w["blanks"])
    ans_c = "".join(f"<li>{L[k]}. {E(opts[k])}</li>" for _, opts, k in w["mc"])
    ans_d = "".join(f"<li>{'T' if v else 'F'}</li>" for _, v in w["tf"])
    ans_e = "".join(f"<li>{w['order'][k][1]}</li>" for k in w["order_show"])
    ans_f = "".join(f"<li>{E(r)}: {', '.join(so['key'][r])}</li>" for r in so["rows"]) if so.get("key") else "<li>Open answers</li>"
    p4 = f"""<div class="page">{head}<div class="stamp">ANSWER KEY</div>
<p class="ins">{T(lang, "For parents and teachers. Parts G and H are open answers.", "給家長及老師參考。G 和 H 部分沒有標準答案。")}</p>
<div class="key"><h3>A. Word match</h3><ol>{ans_m}</ol><h3>B. Fill in the blanks</h3><ol>{ans_b}</ol>
<h3>C. Multiple choice</h3><ol>{ans_c}</ol><h3>D. True or false</h3><ol>{ans_d}</ol>
<h3>E. Story order (top to bottom)</h3><ol>{ans_e}</ol><h3>F. {E(so["title"][0])} (suggested)</h3><ul>{ans_f}</ul></div>
<p class="ins" style="margin-top:14px">{T(lang, f"Watch the video: search “Albert & Mochi {w['search']}” on YouTube.", f"觀看影片：在 YouTube 搜尋「Albert & Mochi {w['search']}」。")}</p>
{foot}</div>"""
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS % {"src": SRC}}</style></head><body>{p1}{p2}{p3}{p4}</body></html>'

def render_all(eps, outdir):
    from playwright.sync_api import sync_playwright
    os.makedirs(outdir, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
        pg = b.new_page()
        for slug, ep in eps.items():
            if "worksheet" not in ep: continue
            for lang in ("en", "zh"):
                h = os.path.join("/tmp", f"ws_{slug}_{lang}.html"); open(h, "w", encoding="utf-8").write(build_html(ep, lang))
                pg.goto("file://" + h); pg.wait_for_timeout(400)
                pg.emulate_media(media="print")
                over = pg.evaluate("Array.from(document.querySelectorAll('.page')).map((p,i)=>p.scrollHeight>p.clientHeight+2?i+1:0).filter(x=>x)")
                if over: print("  OVERFLOW", slug, lang, "pages", over)
                pg.pdf(path=os.path.join(outdir, f"{slug}-{lang}.pdf"), format="A4", print_background=True, prefer_css_page_size=True)
                print("worksheet", slug, lang)
        b.close()
