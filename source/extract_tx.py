"""Build transcripts/<slug>.json from each episode's lines.txt + sections.py (chapter boundaries)."""
import json, re, os, sys, importlib.util
sys.path.insert(0, "/home/claude/site")
from numwords import fix_numbers
U = "/mnt/user-data/uploads/AI News/"
SRC = {  # slug: (lines file, code dir)
 "hawaiian-pizza": ("/home/claude/pine/lines.txt", "pine"), "carrots-night-vision": (U + "carrots/lines.txt", "carrots"),
 "brain-10-percent": (U + "brain10/lines.txt", "brain10"), "ai-jobs": (U + "aijobs/lines.txt", "aijobs"), "ubi-free-money": (U + "ubi/lines.txt", "ubi"),
 "artemis-ii": (U + "artemis2/lines.txt", "artemis2"), "starship": (U + "starship/lines.txt", "starship"), "mars-city": (U + "mars/lines.txt", "mars"),
 "big-bang": (U + "bigbang/lines.txt", "bigbang"), "life-of-a-star": (U + "star_life/lines.txt", "star"), "roman-telescope": (U + "telescopes/lines.txt", "tele"),
 "where-are-the-aliens": (U + "aliens_fermi/lines.txt", "fermi"), "quantum-bitcoin": (U + "bitcoin_quantum/lines.txt", "btc"),
 "epic-income": (U + "epic_income/lines.txt", "epic"), "kardashev-scale": (U + "kardashev/lines.txt", "kard"), "who-invented-santa": (U + "santa_history/lines.txt", "santa"), "santa-one-night": (U + "christmas/lines.txt", "xmas"),
}
FIX = [("A I", "AI"), ("U B I", "UBI"), ("U K", "UK"), ("U S", "US"), ("I B M", "IBM"), ("U.B.I.", "UBI."), ("N A S A", "NASA"), ("S L S", "SLS")]
DROP = re.compile(r"scan that for you|subscribe|SCANNING|Let me scan", re.I)
def section_firsts(code):
    s = open(f"/home/claude/{code}/sections.py").read()
    out = []
    for m in re.finditer(r'(\w+)\s*=\s*Sec\(\s*"(\w+)"', s):
        rest = s[m.end():]; f = re.search(r'\(\s*"(n\d+\w?)"', rest)
        if f and re.fullmatch(r"[A-Z]", m.group(2)): out.append((m.group(2), f.group(1)))
    return sorted(out, key=lambda x: int(re.sub(r"\D", "", x[1])))
import glob
eps = {}
for f in glob.glob("/home/claude/site/episodes/*.py"):
    sp = importlib.util.spec_from_file_location("e", f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); eps[m.EP["slug"]] = m.EP
for slug, (lf, code) in SRC.items():
    ep = eps[slug]; chaps = [k for _, k in ep["chapters"]]
    lines = []
    for ln in open(lf, encoding="utf-8"):
        p = ln.rstrip("\n").split("|")
        if len(p) < 3: continue
        if len(p) == 4: i, sp_, emo, t = p
        else: i, sp_, t = p[0], p[1], p[-1]
        for a, b in FIX: t = t.replace(a, b)
        t = fix_numbers(t)
        if DROP.search(t): continue
        lines.append((i, "Albert" if sp_ == "Z" else "Mochi", t.strip()))
    firsts = [n for _, n in section_firsts(code) if n.startswith("n")] if slug != "epic-income" else ["n01", "n05", "n07", "n13", "n19"]
    pk = [k for k in chaps if k.startswith("p")]
    bound = {}
    if pk: bound[firsts[0] if firsts else None] = pk[0]
    for k, n in zip(pk, firsts): bound[n] = k
    if len(pk) > len(firsts): print("WARN", slug, "chapters", len(pk), "sections", len(firsts))
    cur = "intro"; groups = []; 
    for i, s_, t in lines:
        if i in bound: cur = bound[i]
        if i.startswith("f") and "ff" in chaps: cur = "ff"
        if re.fullmatch(r"e\d+\w?", i): cur = "end"
        if not groups or groups[-1]["ch"] != cur: groups.append({"ch": cur, "lines": []})
        groups[-1]["lines"].append([i, s_, t])
    ends = [g for g in groups if g["ch"] == "end"]; groups = [g for g in groups if g["ch"] != "end"] + ends
    json.dump(groups, open(f"/home/claude/site/transcripts/{slug}.json", "w"), ensure_ascii=False, indent=0)
    print(slug, len(lines), [g["ch"] for g in groups])
# simulation: narration only
sim = [ln.strip().split("=", 1) for ln in open(U + "simulation_story/script.txt", encoding="utf-8") if "=" in ln]
chm = {"s1": "intro", "s2": "p1", "s3": "p1", "s4": "p2", "s5": "p2", "s6": "p2", "s7": "p3", "s8": "p4", "s9": "p5"}
groups = []
for i, t in sim:
    c = chm.get(i, "p5")
    if not groups or groups[-1]["ch"] != c: groups.append({"ch": c, "lines": []})
    groups[-1]["lines"].append([i, "Narrator", fix_numbers(t)])
json.dump(groups, open("/home/claude/site/transcripts/simulation.json", "w"), ensure_ascii=False, indent=0)
print("simulation", len(sim))
