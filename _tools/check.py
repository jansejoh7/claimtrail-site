# Quality gate for guides. Run after build: python3 _tools/check.py
# Exits non-zero (and prints why) if any published guide breaks a rule, so a bad guide is never pushed.
import json, re, sys, pathlib
SITE = pathlib.Path(__file__).resolve().parent.parent
data = json.load(open(SITE / '_tools/guides.json'))
slugs = {g['slug'] for g in data['guides']}
problems = []
for g in [g for g in data['guides'] if g.get('published')]:
    p = SITE / '_guides' / f"{g['slug']}.html"
    if not p.exists(): problems.append(f"{g['slug']}: missing _guides file"); continue
    h = p.read_text()
    text = re.sub(r'<[^>]+>', ' ', h)
    words = len(text.split())
    need = {
        'crumb line': 'class="crumb"' in h,
        'h1 matches title': f"<h1>{g['title']}</h1>" in h,
        'short answer box': 'class="answer"' in h and 'Short answer' in h,
        'at least 4 sections (h2)': h.count('<h2>') >= 4,
        'not-advice note': 'not legal or financial advice' in h,
        'check-your-policy wording': re.search(r'(your policy|your adjuster)', h, re.I) is not None,
        '550 to 1600 words': 550 <= words <= 1600,
        'no inline styles or scripts': '<script' not in h and 'style=' not in h,
    }
    for k, ok in need.items():
        if not ok: problems.append(f"{g['slug']}: {k} ({words} words)" if k.startswith('550') else f"{g['slug']}: {k}")
    rs = g.get('resources') or []
    if len(rs) < 2 or not all(r.get('title') and r.get('org') and str(r.get('url', '')).startswith('https://') for r in rs):
        problems.append(f"{g['slug']}: needs at least 2 official resources (title, org, https url) in guides.json")
    if re.search(r'\b(guarantee|guaranteed|always get|lawsuit|sue your insurer)\b', text, re.I): problems.append(f"{g['slug']}: risky wording (guarantee/always/sue)")
    if re.search(r'\d+\s?%\s+of\s+(people|homeowners|claims|policyholders)', text, re.I): problems.append(f"{g['slug']}: unsupported statistic")
    for href in re.findall(r'href="(/guides/[^"#]+\.html)"', h):
        if href.split('/')[-1][:-5] not in {x['slug'] for x in data['guides'] if x.get('published')}:
            problems.append(f"{g['slug']}: links to unpublished guide {href}")
    for href in re.findall(r'href="(/tools/[^"#]+)"', h):
        if not (SITE / href.lstrip('/')).exists(): problems.append(f"{g['slug']}: broken tool link {href}")
if problems:
    print('GUIDE CHECK FAILED'); print('\n'.join(problems)); sys.exit(1)
print('guide check passed')
