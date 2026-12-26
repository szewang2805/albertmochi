"""Science worksheets (A4, 5 pages) -> PDF with headless Chrome.

Each episode module defines EP["ws"] = {"hero": "img.webp", "search": "...", "en": {...}, "zh": {...}}.
Per language:
  title, mc: [(question, [4 options], answer_index)], tf: [(statement, True/False, correction_or_None)],
  sort: {"title","ins","corner","cols":[...],"rows":[...],"key":[[col indexes] per row]},
  think: [(question, model_answer)], draw: {"title","ins","labels":[...]},
  exp: {"title","goal","safety","materials":[...],"steps":[...],"predict","observe","explain","result"}
"""
import os, html
E = html.escape
ROOT = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(ROOT, "src")

L = {
 "en": {"name": "Name", "date": "Date", "sheet": "Albert & Mochi Science Worksheet", "A": "Science check", "Ai": "Choose the best answer. Colour in the circle.",
        "B": "True or false? Fix it!", "Bi": "Circle T or F. If it's false, write the correct fact on the line.", "D": "Think like a scientist",
        "Di": "Explain in your own words. Use what you learned in the video.", "F": "Hands-on experiment", "goal": "Question",
        "safety": "Safety", "mat": "You need", "steps": "What to do", "pred": "1. Predict", "obs": "2. Observe", "expl": "3. Explain", "key": "ANSWER KEY",
        "keyi": "For parents and teachers. Accept any answer that shows good scientific thinking.", "result": "What should happen", "free": "Free for home & classroom use",
        "watch": "Watch the video: search “Albert & Mochi {s}” on YouTube."},
 "zh": {"name": "姓名", "date": "日期", "sheet": "Albert & Mochi 科學工作紙", "A": "科學小測", "Ai": "選出最適當的答案，把圓圈填滿。",
        "B": "是非題：改正錯處！", "Bi": "圈出「對」或「錯」。如果是錯的，在橫線上寫出正確的事實。", "D": "像科學家一樣思考",
        "Di": "用自己的話解釋，運用影片中學到的知識。", "F": "動手實驗", "goal": "探究問題",
        "safety": "安全提示", "mat": "需要材料", "steps": "步驟", "pred": "1. 預測", "obs": "2. 觀察", "expl": "3. 解釋", "key": "答案",
        "keyi": "給家長及老師參考。只要答案顯示合理的科學思考，均可接受。", "result": "預期結果", "free": "家庭及課堂免費使用",
        "watch": "觀看影片：在 YouTube 搜尋「Albert & Mochi {s}」。"},
}
TF = {"en": ("T", "F"), "zh": ("對", "錯")}

CSS = """
@font-face{font-family:LG;src:url(file://%(src)s/fonts/LuckiestGuy.woff2)}
@font-face{font-family:FR;src:url(file://%(src)s/fonts/Fredoka.woff2);font-weight:300 700}
@page{size:A4;margin:12mm 13mm}
*{box-sizing:border-box}
body{font:11.5pt/1.4 FR,"Noto Sans CJK HK",sans-serif;color:#22203a;margin:0}
.page{page-break-after:always;position:relative;height:271mm;overflow:hidden;display:flex;flex-direction:column}
.page:last-child{page-break-after:auto}
.hd{display:flex;align-items:center;gap:12px;border-bottom:4px solid #22203a;padding-bottom:8px;margin-bottom:10px}
.hd img.ic{width:46px;height:46px;border-radius:50%%;border:3px solid #ffd23f}
.hd h1{font:20pt LG,"Noto Sans CJK HK";margin:0;line-height:1.1}
.zh .hd h1{font-weight:900}
.hd .sub{font-size:9.5pt;color:#6d6a85}
.nm{display:flex;gap:18px;margin:4px 0 10px;font-weight:600}.nm span{flex:1;border-bottom:2px solid #999;padding-bottom:2px}
h2{font:14pt LG,"Noto Sans CJK HK";margin:10px 0 4px;display:flex;align-items:center;gap:8px}
.zh h2{font-weight:900}
h2 .n{background:#18b28a;color:#fff;border-radius:50%%;width:27px;height:27px;display:inline-grid;place-items:center;font-size:12.5pt;border:2px solid #22203a;font-family:LG;flex:none}
.ins{font-size:10.5pt;color:#555;margin:0 0 8px}
.hero{width:100%%;height:50mm;object-fit:cover;border-radius:12px;border:3px solid #22203a;margin-bottom:4px}
.mc li{margin:0 0 9px}
.opts{display:grid;grid-template-columns:1fr 1fr;gap:3px 14px;margin-top:3px}
.opts span::before{content:"◯ ";font-size:11pt}
.tf li{margin:0 0 10px}.tf .row{display:flex;justify-content:space-between;gap:10px}.tf .b{white-space:nowrap;font-weight:700}
.line{border-bottom:2px solid #bbb;height:24px}
table{border-collapse:collapse;width:100%%}
.sort th,.sort td{border:2px solid #22203a;padding:5px;text-align:center}.sort th{background:#1d1b4b;color:#fff;font-weight:600}
.sort td:first-child{text-align:left;font-weight:600;padding-left:10px}
.think li{margin:0 0 6px}.think .line{height:26px}
.box{border:3px solid #22203a;border-radius:14px;background:#fff;flex:1;min-height:60mm}
.draw{display:flex;gap:16px;align-items:stretch;flex:1;margin-bottom:8px}
.lbl{width:62mm}.lbl p{margin:6px 0 0;font-weight:700}.lbl .line{height:22px}
.exp{background:#eafff3;border:2px solid #18b28a;border-radius:12px;padding:8px 12px;margin-bottom:8px}
.exp b{color:#0d7a5d}
.cols{display:grid;grid-template-columns:1fr 1.5fr;gap:14px}
.exp ul,.exp ol{margin:4px 0;padding-left:20px}
.pob{border:2px dashed #888;border-radius:12px;padding:8px 12px;margin-bottom:8px}
.pob h3{margin:0 0 4px;font:13pt LG,"Noto Sans CJK HK"}
.zh .pob h3{font-weight:900}
.safety{background:#fff4c2;border:2px solid #e0b100;border-radius:10px;padding:5px 10px;font-size:10pt;margin-bottom:8px}
.ft{margin-top:auto;font-size:8.5pt;color:#888;display:flex;justify-content:space-between;border-top:1px solid #ddd;padding-top:4px}
.key{columns:2;column-gap:22px;font-size:10.5pt}.key h3{font:12pt LG,"Noto Sans CJK HK";margin:8px 0 3px;break-after:avoid}
.zh .key h3{font-weight:900}
.key p,.key li{margin:2px 0}.key ol,.key ul{padding-left:18px;margin:2px 0}
.stamp{position:absolute;right:0;top:64px;transform:rotate(6deg);background:#ffd23f;border:3px solid #22203a;border-radius:12px;padding:4px 12px;font:12pt LG,"Noto Sans CJK HK"}
"""

def lines(n): return '<div class="line"></div>' * n

def shuffle_mc(mc, seed):
    import random
    out = []
    for i, (q, opts, k) in enumerate(mc):
        idx = list(range(len(opts))); random.Random(f"{seed}-{i}").shuffle(idx)
        out.append((q, [opts[j] for j in idx], idx.index(k)))
    return out

def build_html(ep, lang):
    W = ep["ws"]; w = dict(W[lang]); t = L[lang]; a, b = TF[lang]
    w["mc"] = shuffle_mc(w["mc"], W["slug"])
    ic = f"file://{SRC}/img/icon-192.png"
    head = f'<div class="hd"><img class="ic" src="{ic}"><div><h1>{E(w["title"])}</h1><div class="sub">{t["sheet"]} · {E(ep[lang]["age"])}</div></div></div>'
    foot = f'<div class="ft"><span>Albert &amp; Mochi · {E(w["title"])}</span><span>{t["free"]} · szewang2805.github.io/albertmochi</span></div>'
    def sec(n, title, ins=""): return f'<h2><span class="n">{n}</span> {E(title)}</h2>' + (f'<p class="ins">{E(ins)}</p>' if ins else "")
    p1 = (f'<div class="page">{head}<div class="nm"><span>{t["name"]}:</span><span>{t["date"]}:</span></div>'
          f'<img class="hero" src="file://{SRC}/img/{W["hero"]}">{sec("A", t["A"], t["Ai"])}<ol class="mc">'
          + "".join(f'<li><b>{E(q)}</b><div class="opts">{"".join("<span>" + E(o) + "</span>" for o in opts)}</div></li>' for q, opts, _ in w["mc"])
          + f"</ol>{foot}</div>")
    so = w["sort"]; th = "".join(f"<th>{E(c)}</th>" for c in so["cols"])
    p2 = (f'<div class="page">{head}{sec("B", t["B"], t["Bi"])}<ol class="tf">'
          + "".join(f'<li><div class="row"><span>{E(s)}</span><span class="b">{a} / {b}</span></div>{lines(1)}</li>' for s, _, _ in w["tf"])
          + f'</ol>{sec("C", so["title"], so["ins"])}<table class="sort"><tr><th>{E(so["corner"])}</th>{th}</tr>'
          + "".join(f'<tr><td>{E(r)}</td>{"<td></td>" * len(so["cols"])}</tr>' for r in so["rows"]) + f"</table>{foot}</div>")
    dr = w["draw"]
    p3 = (f'<div class="page">{head}{sec("D", t["D"], t["Di"])}<ol class="think">'
          + "".join(f'<li><b>{E(q)}</b>{lines(3)}</li>' for q, _ in w["think"])
          + f'</ol>{sec("E", dr["title"], dr["ins"])}<div class="draw"><div class="box"></div><div class="lbl">'
          + "".join(f"<p>{E(x)}</p>{lines(1)}" for x in dr["labels"]) + f"</div></div>{foot}</div>")
    ex = w["exp"]
    p4 = (f'<div class="page">{head}{sec("F", t["F"] + ": " + ex["title"])}'
          f'<div class="exp"><p style="margin:0 0 4px"><b>{t["goal"]}:</b> {E(ex["goal"])}</p><div class="cols">'
          f'<div><b>{t["mat"]}:</b><ul>{"".join("<li>" + E(m) + "</li>" for m in ex["materials"])}</ul></div>'
          f'<div><b>{t["steps"]}:</b><ol>{"".join("<li>" + E(s) + "</li>" for s in ex["steps"])}</ol></div></div></div>'
          f'<div class="safety">⚠️ <b>{t["safety"]}:</b> {E(ex["safety"])}</div>'
          f'<div class="pob"><h3>{t["pred"]}</h3><p class="ins">{E(ex["predict"])}</p>{lines(2)}</div>'
          f'<div class="pob"><h3>{t["obs"]}</h3><p class="ins">{E(ex["observe"])}</p>{lines(3)}</div>'
          f'<div class="pob"><h3>{t["expl"]}</h3><p class="ins">{E(ex["explain"])}</p>{lines(2)}</div>{foot}</div>')
    LET = "ABCD"
    k_mc = "".join(f"<li>{LET[k]}. {E(opts[k])}</li>" for _, opts, k in w["mc"])
    k_tf = "".join(f"<li>{a if v else b}{(' – ' + E(fix)) if (fix and not v) else ''}</li>" for _, v, fix in w["tf"])
    k_so = "".join(f"<li>{E(r)}: {', '.join(E(so['cols'][i]) for i in ks)}</li>" for r, ks in zip(so["rows"], so["key"]))
    k_th = "".join(f"<li>{E(ans)}</li>" for _, ans in w["think"])
    p5 = (f'<div class="page">{head}<div class="stamp">{t["key"]}</div><p class="ins">{E(t["keyi"])}</p>'
          f'<div class="key"><h3>A. {E(t["A"])}</h3><ol>{k_mc}</ol><h3>B. {E(t["B"])}</h3><ol>{k_tf}</ol>'
          f'<h3>C. {E(so["title"])}</h3><ul>{k_so}</ul><h3>D. {E(t["D"])}</h3><ol>{k_th}</ol>'
          f'<h3>F. {E(t["result"])}</h3><p>{E(ex["result"])}</p></div>'
          f'<p class="ins" style="margin-top:12px">{E(t["watch"].format(s=W["search"]))}</p>{foot}</div>')
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS % {"src": SRC}}</style></head><body class="{lang}">{p1}{p2}{p3}{p4}{p5}</body></html>'

def render_all(eps, outdir):
    from playwright.sync_api import sync_playwright
    os.makedirs(outdir, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
        pg = b.new_page()
        for slug, ep in eps.items():
            if "ws" not in ep: continue
            for lang in ("en", "zh"):
                h = os.path.join("/tmp", f"ws_{slug}_{lang}.html"); open(h, "w", encoding="utf-8").write(build_html(ep, lang))
                pg.goto("file://" + h); pg.wait_for_timeout(400); pg.emulate_media(media="print")
                over = pg.evaluate("Array.from(document.querySelectorAll('.page')).map((p,i)=>p.scrollHeight>p.clientHeight+2?i+1:0).filter(x=>x)")
                if over: print("  OVERFLOW", slug, lang, "pages", over)
                pg.pdf(path=os.path.join(outdir, f"{slug}-{lang}.pdf"), format="A4", print_background=True, prefer_css_page_size=True)
                print("worksheet", slug, lang)
        b.close()
