"""Generates assets/stats.svg from the public GitHub API (original, non-fork repos only)."""
import json, os, pathlib, urllib.request, html
from collections import Counter
USER = os.environ.get("GH_USER", "enoGuarana")
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "stats.svg"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-stats", "Accept": "application/vnd.github+json"})
    if os.environ.get("GITHUB_TOKEN"): req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    return json.load(urllib.request.urlopen(req, timeout=30))

repos = [r for r in get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner") if not r["fork"] and r["name"].lower() != USER.lower() and not r["name"].endswith(".github.io")]
langs = Counter(r["language"] for r in repos if r["language"])
top = langs.most_common(5); mx = top[0][1] if top else 1
recent = sorted(repos, key=lambda r: r["pushed_at"], reverse=True)[:5]
import datetime
now = datetime.datetime.now(datetime.timezone.utc)
active = sum(1 for r in repos if (now - datetime.datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00"))).days <= 30)
E = html.escape
COL = ["#4b8cf0", "#6aa6f7", "#8fbcff", "#a9cdff", "#c4dcff"]
b = '<rect width="1200" height="330" rx="16" fill="url(#bg)"/>'
b += '<text x="40" y="44" font-size="13" letter-spacing="2" fill="#7fa8e8" class="m">// LIVE FROM THE GITHUB API · UPDATED DAILY</text>'
for i, (n, label) in enumerate([(len(repos), "original repositories"), (len(langs), "languages"), (active, "active in the last 30 days")]):
    x = 40 + i * 150
    b += f'<text x="{x}" y="120" font-size="48" font-weight="700" fill="#eaf2ff">{n}</text><text x="{x}" y="146" font-size="13" fill="#8fbcff">{label}</text>'
b += '<text x="40" y="196" font-size="12" fill="#7fa8e8" class="m">repositories by language</text>'
for i, (l, c) in enumerate(top):
    y = 214 + i * 20; w = 300 * c / mx
    b += f'<text x="40" y="{y+12}" font-size="13" fill="#eaf2ff">{E(l)}</text><rect x="170" y="{y}" width="0" height="13" rx="4" fill="{COL[i]}"><animate attributeName="width" from="0" to="{w:.0f}" dur="1.1s" begin="{0.15*i:.2f}s" fill="freeze"/></rect><text x="{170+w+8:.0f}" y="{y+12}" font-size="12" fill="#8fbcff" class="m">{c}</text>'
b += '<text x="620" y="196" font-size="12" fill="#7fa8e8" class="m">recently active</text>'
for i, r in enumerate(recent):
    y = 224 + i * 20
    b += f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".5s" begin="{0.2*i+.3:.2f}s" fill="freeze"/><circle cx="626" cy="{y-4}" r="3.5" fill="#4b8cf0"/><text x="640" y="{y}" font-size="13" fill="#eaf2ff">{E(r["name"])}</text><text x="1160" y="{y}" text-anchor="end" font-size="12" fill="#8fbcff" class="m">{r["pushed_at"][:10]}</text></g>'
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 330" width="1200" role="img" aria-label="{len(repos)} original public repositories in {len(langs)} languages, top language {E(top[0][0]) if top else "n/a"}"><defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#06183a"/><stop offset="1" stop-color="#0a2f6b"/></linearGradient></defs><style>text{{font-family:Segoe UI,Helvetica,Arial,sans-serif}}.m{{font-family:Consolas,Menlo,monospace}}</style>{b}</svg>'
OUT.write_text(svg, encoding="utf-8"); print(len(repos), "repos,", dict(top))
