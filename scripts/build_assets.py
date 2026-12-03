"""Builds the static animated SVGs in assets/ (roles, stack marquee, demo cards)."""
import pathlib
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"
BG = '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#06183a"/><stop offset="1" stop-color="#0a2f6b"/></linearGradient>'
CSS = "text{font-family:Segoe UI,Helvetica,Arial,sans-serif}.m{font-family:Consolas,Menlo,monospace}"

import re
def _fix(m):
    v, k = m.group(1), m.group(2)
    return f'values="{v};{v.split(";")[-1]}" keyTimes="{k};1"'
def save(name, w, h, body, defs="", extra_css="", label=""):
    body = re.sub(r'values="([^"]*)" keyTimes="([^"]*\.97)"', _fix, body)
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" role="img" aria-label="{label}"><defs>{BG}{defs}</defs><style>{CSS}{extra_css}</style>{body}</svg>'
    (OUT / name).write_text(s, encoding="utf-8")

def seq(n, i, dur_frac=None):
    """keyTimes/values for an element visible from step i of n until the end of the loop."""
    a, b = i / n, min(1, (i + 0.25) / n)
    return a, b

# ---------- roles: rotating headline ----------
roles = ["AI Engineer", "Data Scientist", "Forward Deployed Engineer"]
n = len(roles); body = '<rect width="760" height="56" rx="12" fill="url(#bg)"/><text class="m" x="22" y="35" font-size="18" fill="#7fa8e8">&gt;</text>'
for i, r in enumerate(roles):
    a = i / n; b = (i + 1) / n; f = 0.04
    kt = f"0;{a:.3f};{a+f:.3f};{b-f:.3f};{b:.3f};1" if i else f"0;{f:.3f};{b-f:.3f};{b:.3f};1"
    vals = "0;0;1;1;0;0" if i else "1;1;1;0;0"
    if i == 0: kt = f"0;{b-f:.3f};{b:.3f};1"; vals = "1;1;0;0"
    body += f'<text x="48" y="36" font-size="24" font-weight="700" fill="#eaf2ff" opacity="0"><animate attributeName="opacity" values="{vals}" keyTimes="{kt}" dur="9s" repeatCount="indefinite"/>{r}</text>'
body += '<rect x="48" y="14" width="3" height="30" fill="#8fbcff" opacity="0"><animate attributeName="opacity" values="1;0;1" dur="1s" calcMode="discrete" repeatCount="indefinite"/></rect>'
# cursor sits at start; hidden for simplicity of widths
body = body.replace('<rect x="48" y="14" width="3" height="30" fill="#8fbcff" opacity="0"><animate attributeName="opacity" values="1;0;1" dur="1s" calcMode="discrete" repeatCount="indefinite"/></rect>', '')
save("roles.svg", 760, 56, body, label="AI Engineer, Data Scientist, Forward Deployed Engineer")

# ---------- stack marquee ----------
tech = ["Python", "FastAPI", "Next.js", "PostgreSQL", "pgvector", "FAISS", "LangGraph", "RAG", "scikit-learn", "PyTorch", "Streamlit", "Flask", "Docker", "SQL", "Java"]
x = 0; pills = ""
for t in tech:
    w = 28 + 9.2 * len(t)
    pills += f'<g transform="translate({x:.0f},9)"><rect width="{w:.0f}" height="34" rx="17" fill="#0e2a5c" stroke="#3a6fc4" stroke-opacity=".6"/><text x="{w/2:.0f}" y="22" text-anchor="middle" font-size="14" font-weight="600" fill="#cfe2ff">{t}</text></g>'
    x += w + 12
total = round(x)
body = f'<rect width="1200" height="52" rx="12" fill="url(#bg)"/><clipPath id="c"><rect width="1200" height="52" rx="12"/></clipPath><g clip-path="url(#c)"><g><animateTransform attributeName="transform" type="translate" from="0 0" to="-{total} 0" dur="{total//45}s" repeatCount="indefinite"/><g>{pills}</g><g transform="translate({total},0)">{pills}</g><g transform="translate({2*total},0)">{pills}</g></g><rect width="70" height="52" fill="url(#fl)"/><rect x="1130" width="70" height="52" fill="url(#fr)"/></g>'
defs = '<linearGradient id="fl"><stop offset="0" stop-color="#06183a"/><stop offset="1" stop-color="#06183a" stop-opacity="0"/></linearGradient><linearGradient id="fr"><stop offset="0" stop-color="#0a2f6b" stop-opacity="0"/><stop offset="1" stop-color="#0a2f6b"/></linearGradient>'
save("stack.svg", 1200, 52, body, defs, label="Stack: " + ", ".join(tech))

# ---------- demo card: Wumpus World ----------
D = 12  # seconds
path = [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2)]
ox, oy, cs = 28, 62, 48
cx = lambda c: ox + c * cs + cs / 2
cy = lambda r: oy + r * cs + cs / 2
g = '<rect width="600" height="300" rx="16" fill="url(#bg)"/>'
g += '<text x="28" y="40" font-size="13" letter-spacing="2" fill="#7fa8e8" class="m">// DEMO · WUMPUS WORLD</text>'
for r in range(4):
    for c in range(4):
        g += f'<rect x="{ox+c*cs}" y="{oy+r*cs}" width="{cs-4}" height="{cs-4}" rx="6" fill="#0e2a5c" stroke="#3a6fc4" stroke-opacity=".4"/>'
steps = len(path) + 3
t = lambda k: k / (steps + 2)   # fraction of loop
# visited cells light up
for k, (c, r) in enumerate(path):
    a = t(k + 1)
    g += f'<rect x="{ox+c*cs}" y="{oy+r*cs}" width="{cs-4}" height="{cs-4}" rx="6" fill="#1d63d8" opacity="0"><animate attributeName="opacity" values="0;0;.55;.55;0" keyTimes="0;{a:.3f};{a+.01:.3f};.93;.97" dur="{D}s" repeatCount="indefinite"/></rect>'
# gold at (3,2)
g += f'<text x="{cx(3)}" y="{cy(2)+6}" text-anchor="middle" font-size="18">★<animate attributeName="fill" values="#ffd166;#fff3c4;#ffd166" dur="1.6s" repeatCount="indefinite"/></text>'.replace('>★<', ' fill="#ffd166">★<')
# breeze hint at (3,2)
g += f'<text x="{ox+3*cs+8}" y="{oy+2*cs+16}" font-size="11" fill="#8fbcff" class="m" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{t(len(path)):.3f};{t(len(path))+.01:.3f};.93;.97" dur="{D}s" repeatCount="indefinite"/>~</text>'
# unknown cell markers
g += f'<text x="{cx(2)}" y="{cy(2)+5}" text-anchor="middle" font-size="14" fill="#5b87cf" class="m">?</text>'
g += f'<text x="{cx(3)}" y="{cy(3)+5}" text-anchor="middle" font-size="14" fill="#5b87cf" class="m">?</text>'
# agent
kt = [0] + [t(k + 1) for k in range(len(path))] + [1]
xs = [cx(path[0][0])] + [cx(c) for c, r in path] + [cx(path[0][0])]
ys = [cy(path[0][1])] + [cy(r) for c, r in path] + [cy(path[0][1])]
kt[-2] = max(kt[-2], t(steps)); 
kts = ";".join(f"{k:.3f}" for k in sorted(set(kt)))
def vals(v):
    return ";".join(f"{x:.0f}" for x in v)
# agent keyframes: smooth moves, jump back at end
K = [0] + [t(k + 1) for k in range(len(path))] + [0.97, 1]
X = [xs[0]] + [cx(c) for c, r in path] + [cx(path[-1][0]), xs[0]]
Y = [ys[0]] + [cy(r) for c, r in path] + [cy(path[-1][1]), ys[0]]
g += f'<circle r="11" fill="#eaf2ff"><animate attributeName="cx" values="{vals(X)}" keyTimes="{";".join(f"{k:.3f}" for k in K)}" dur="{D}s" repeatCount="indefinite"/><animate attributeName="cy" values="{vals(Y)}" keyTimes="{";".join(f"{k:.3f}" for k in K)}" dur="{D}s" repeatCount="indefinite"/></circle>'
# inference log
log = ["(1,0) no breeze, no stench → safe", "(2,0) safe · frontier grows", "(3,1) safe · moving down", "(3,2) breeze → pit in (2,2) or (3,3)", "glitter at (3,2) → grab gold, climb out"]
when = [2, 3, 5, 6, 7]
g += '<text x="290" y="82" font-size="12" fill="#7fa8e8" class="m">inference log</text><line x1="290" y1="92" x2="572" y2="92" stroke="#3a6fc4" stroke-opacity=".5"/>'
for i, (l, w) in enumerate(zip(log, when)):
    a = t(w)
    g += f'<text x="290" y="{116+i*28}" font-size="13" fill="#eaf2ff" class="m" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{a:.3f};{a+.02:.3f};.93;.97" dur="{D}s" repeatCount="indefinite"/>{l}</text>'
g += '<text x="28" y="288" font-size="14" font-weight="600" fill="#8fbcff">Play it against the logic agent →</text>'
save("demo-wumpus.svg", 600, 300, g, label="Wumpus World demo: a propositional logic agent exploring a grid and logging each inference")

# ---------- demo card: Ask my portfolio ----------
q = "which project uses pgvector?"
res = [("MLKD AI Portal", 0.82), ("Wumpus RAG Agent", 0.34), ("SQL → Python pipeline", 0.19)]
D2 = 10
g = '<rect width="600" height="300" rx="16" fill="url(#bg)"/><text x="28" y="40" font-size="13" letter-spacing="2" fill="#7fa8e8" class="m">// DEMO · ASK MY PORTFOLIO</text>'
g += '<rect x="28" y="62" width="544" height="44" rx="10" fill="#0e2a5c" stroke="#3a6fc4"/>'
g += f'<clipPath id="q"><rect x="44" y="70" width="0" height="28"><animate attributeName="width" values="0;0;{9.0*len(q):.0f};{9.0*len(q):.0f};0" keyTimes="0;.05;.35;.93;.97" dur="{D2}s" repeatCount="indefinite"/></rect></clipPath>'
g += f'<text x="44" y="90" font-size="16" fill="#eaf2ff" class="m" clip-path="url(#q)">{q}</text>'
g += '<text x="28" y="140" font-size="12" fill="#7fa8e8" class="m">TF-IDF ranking · runs in your browser</text>'
for i, (name, sc) in enumerate(res):
    y = 156 + i * 38; a = 0.42 + i * 0.07; w = 330 * sc
    g += f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{a:.3f};{a+.03:.3f};.93;.97" dur="{D2}s" repeatCount="indefinite"/>'
    g += f'<text x="28" y="{y+16}" font-size="14" fill="#eaf2ff">{name}</text>'
    g += f'<rect x="230" y="{y+3}" width="0" height="16" rx="5" fill="#4b8cf0"><animate attributeName="width" values="0;0;{w:.0f};{w:.0f};0" keyTimes="0;{a:.3f};{a+.12:.3f};.93;.97" dur="{D2}s" repeatCount="indefinite"/></rect>'
    g += f'<text x="{230+w+8:.0f}" y="{y+16}" font-size="12" fill="#8fbcff" class="m">{sc:.2f}</text></g>'
g += '<text x="28" y="282" font-size="14" font-weight="600" fill="#8fbcff">Try your own question →</text>'
g += '<text x="572" y="282" text-anchor="end" font-size="11" fill="#5b87cf" class="m">illustration of the live demo</text>'
save("demo-ask.svg", 600, 300, g, label="Ask my portfolio demo: a question is typed and matching projects are ranked by relevance")
print("ok")
