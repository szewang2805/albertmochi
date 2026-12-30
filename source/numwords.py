import re
U = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
T = "twenty thirty forty fifty sixty seventy eighty ninety".split()
UN = {w: i for i, w in enumerate(U)}; TN = {w: (i + 2) * 10 for i, w in enumerate(T)}
SC = {"hundred": 100, "thousand": 1000, "million": 10**6, "billion": 10**9, "trillion": 10**12}
W = "|".join(sorted(list(UN) + list(TN) + list(SC) + ["oh"], key=len, reverse=True))
RUN = re.compile(rf"\b(?:{W})(?:(?:[- ]|(?<=hundred) and |(?<=thousand) and )(?:{W}))*\b", re.I)
def small(ws):  # up to 99
    v = 0
    for w in ws:
        if w in TN: v += TN[w]
        elif w in UN: v += UN[w]
        else: return None
    return v
def value(ws):
    total = cur = 0
    for w in ws:
        if w in UN: cur += UN[w]
        elif w in TN: cur += TN[w]
        elif w == "hundred": cur = (cur or 1) * 100
        elif w in SC: total += (cur or 1) * SC[w]; cur = 0
        elif w == "a": cur += 0
        else: return None
    return total + cur
DEC = {"twenties": 20, "thirties": 30, "forties": 40, "fifties": 50, "sixties": 60, "seventies": 70, "eighties": 80, "nineties": 90}
class _M:
    def __init__(self, s): self.s = s
    def group(self, i): return self.s
def conv(m):
    s = m.group(0)
    if s.lower().count("thousand") > 1 and " and " in s:
        return " and ".join(conv(_M(p)) for p in s.split(" and "))
    ws = [w.lower() for w in re.split(r"[- ]+", s) if w.lower() != "and"]
    if ws and ws[0] == "a" and len(ws) == 1: return s
    if ws == ["a"]: return s
    # years: 18xx/19xx/20xx like "nineteen seventy-two", "twenty twenty-six", "eighteen oh nine", "twenty thirty"
    if len(ws) >= 2 and ws[0] in ("seventeen", "eighteen", "nineteen", "twenty") and not any(w in SC for w in ws):
        rest = ws[1:]
        if rest[0] == "oh" and len(rest) == 2 and rest[1] in UN: return f"{UN[ws[0]] if ws[0] in UN else 20}0{UN[rest[1]]}"
        r = small(rest)
        if r is not None and 10 <= r <= 99: return f"{UN.get(ws[0], 20)}{r:02d}"
    if "oh" in ws: return s
    if len(ws) == 1 and ws[0] in SC: return s
    v = value([w for w in ws if w != "a"] if ws[0] == "a" else ws)
    if v is None: return s
    if ws[-1] in ("million", "billion", "trillion") and len(ws) >= 2:
        n = value(ws[:-1]) if ws[0] != "a" else 1
        return f"{n:,} {ws[-1]}" if n is not None else s
    if 2000 < v < 2100 and ws[:2] == ["two", "thousand"]: return str(v)
    if v <= 10 and len(ws) == 1: return s
    if len(ws) == 1 and ws[0] in UN and s[0].isupper() and v < 20: return s
    if ws[0] == "a" and len(ws) == 2: return s  # "a hundred", "a thousand"
    return f"{v:,}"
ORD = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9}
def fix_numbers(t):
    t = re.sub(r"\b(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)-(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth)\b", lambda m: f"{TN[m.group(1).lower()] + ORD[m.group(2).lower()]}{'st' if m.group(2).lower() == 'first' else 'nd' if m.group(2).lower() == 'second' else 'rd' if m.group(2).lower() == 'third' else 'th'}", t, flags=re.I)
    DIGW = "zero|one|two|three|four|five|six|seven|eight|nine"
    t = re.sub(rf"\b(\w+) point ((?:{DIGW})(?: (?:{DIGW}))*)\b", lambda m: (f"{UN[m.group(1).lower()]}." + "".join(str(UN[w.lower()]) for w in m.group(2).split())) if m.group(1).lower() in UN else m.group(0), t, flags=re.I)
    def _two(w):
        w = w.lower(); p = w.split("-")
        if len(p) == 2 and p[0] in TN and p[1] in UN: return TN[p[0]] + UN[p[1]]
        if w in TN: return TN[w]
        if w in UN and UN[w] >= 10: return UN[w]
        return None
    t = re.sub(r"\b(twenty-(?:one|two|three)) ((?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:-(?:one|two|three|four|five|six|seven|eight|nine))?|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen)\b",
               lambda m: f"{_two(m.group(1))}{_two(m.group(2)):02d}" if _two(m.group(1)) and _two(m.group(2)) is not None else m.group(0), t, flags=re.I)
    out = RUN.sub(conv, t)
    out = re.sub(r"(\d) point (\d)", r"\1.\2", out)
    out = re.sub(r"\b(1[789]|20) (twenties|thirties|forties|fifties|sixties|seventies|eighties|nineties)\b", lambda m: f"{m.group(1)}{DEC[m.group(2)]}s", out)
    out = re.sub(r"(\d+(?:\.\d+)?) percent", r"\1%", out)
    out = re.sub(r"(\d+(?:\.\d+)?) (?:point )?(\w+) percent", r"\1 \2%", out)
    return out
if __name__ == "__main__":
    for s in ["Between nineteen sixty-eight and nineteen seventy-two, twenty-four astronauts flew", "about four hundred and seven thousand kilometers", "In early twenty twenty-six, more than one million young people",
              "about one hundred and seventy million new jobs, and ninety-two million lost", "In eighteen oh nine, a writer", "two point four billion children", "about two hundred and fifty years ago", "Apollo Thirteen, in nineteen seventy", "by twenty thirty, about", "a hundred years ago", "one key", "forty-eight percent", "nine thousand kilometers every second", "December the sixth", "twenty-one million bitcoin"]:
        print(fix_numbers(s))
