# Builds every guide page, the /guides/ index, sitemap.xml and robots.txt for claimtrail.app.
# Guide bodies live in _guides/<slug>.html; the list and order live in _tools/guides.json.
# Folders starting with _ are not published by GitHub Pages. Run: python3 _tools/build.py
import re, os, json
import pathlib
SITE = str(pathlib.Path(__file__).resolve().parent.parent)
base = open(f'{SITE}/privacy.html').read()
CSS = base[base.index('<style>') + 7: base.index('</style>')]
HEADER = base[base.index('<header>'): base.index('</header>') + 9]
FOOTER = '<footer><div class="wrap"><span>© 2026 Jansen Labs LLC. ClaimTrail is not an insurance company.</span><nav><a href="/">Home</a><a href="/guides/">Guides</a><a href="/privacy.html">Privacy</a><a href="/terms.html">Terms</a><a href="mailto:support@claimtrail.app">support@claimtrail.app</a></nav></div></footer>'
HEADER = HEADER.replace('</a></div></header>', '</a><nav style="display:flex;gap:18px;font-size:16px;font-weight:600"><a href="/guides/" style="color:var(--ink);text-decoration:none">Guides</a><a href="/#signup" style="color:var(--accentText);text-decoration:none">Get notified</a></nav></div></header>')

EXTRA = '''
.crumb{font-size:15px;color:var(--muted);margin:0 0 10px}.crumb a{color:var(--muted)}
.answer{background:var(--card);border-radius:18px;padding:18px 20px;margin:0 0 8px}
.answer p{margin:0;color:var(--ink)}
table.ex{width:100%;border-collapse:collapse;margin:12px 0 4px;font-size:16px}
table.ex td{padding:10px 4px;border-bottom:1px solid var(--line);color:var(--soft)}
table.ex td:last-child{text-align:right;font-variant-numeric:tabular-nums;font-weight:600;color:var(--ink)}
table.ex tr.tot td{border-bottom:0;font-weight:700;color:var(--ink)}
.cta{background:var(--card);border-radius:22px;padding:22px 22px 18px;margin:36px 0 0}
.cta h2{margin-top:0}
.signup{display:flex;flex-wrap:wrap;gap:10px;margin-top:12px}
.signup input[type=email]{flex:1 1 220px;min-height:50px;padding:0 16px;border-radius:14px;border:1.5px solid var(--line);background:light-dark(#fff,#2E2722);color:var(--ink);font:inherit;font-size:16px}
.signup button,.btnlink{min-height:50px;padding:0 20px;border:0;border-radius:14px;background:var(--accent);color:#FFF8EE;font:inherit;font-weight:600;font-size:16px;cursor:pointer;display:inline-flex;align-items:center;text-decoration:none}
.signup button[disabled]{opacity:.6}
.msg{flex-basis:100%;margin:0;font-size:15px;min-height:1.4em;color:var(--muted)}.msg.ok{color:#4F6B4A;font-weight:600}.msg.err{color:#B5532E}
.trap{position:absolute;left:-9999px;width:1px;height:1px;opacity:0}
.note{font-size:15px;color:var(--muted)}
'''

def signup(source, title='Get ClaimTrail when it launches', text='ClaimTrail tracks what you’re owed, what’s held back and every photo, receipt and call, so you can get back home sooner. Coming soon to iPhone.'):
    return f'''<div class="cta" id="signup"><h2>{title}</h2><p>{text}</p>
<form class="signup" data-signup data-source="{source}" novalidate><input class="trap" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true"><label for="em-{source}" style="position:absolute;left:-9999px">Your email</label><input id="em-{source}" type="email" name="email" placeholder="Your email" autocomplete="email" required><button type="submit">Notify me</button><p class="msg" role="status"></p></form></div>'''

SIGNUP_JS = '''<script>
(() => {
  const SB = 'https://wrkvzyhsiwlsbztqenyc.supabase.co', KEY = 'sb_publishable_QGAe4n0Z69iGs4bGpqNgGA_g8E2VCe-';
  const withFrom = (s) => { const w = window.ctFrom && window.ctFrom(); return w ? `${s} · from ${w.ch} · landed ${w.page}`.slice(0, 200) : s; };
  const EMAIL = /^[^\\s@]+@[^\\s@]+\\.[^\\s@]{2,}$/;
  document.querySelectorAll('[data-signup]').forEach((f) => {
    const input = f.querySelector('input[type=email]'), trap = f.querySelector('input[name=website]'), btn = f.querySelector('button'), msg = f.querySelector('.msg');
    const say = (t, c) => { msg.textContent = t; msg.className = 'msg' + (c ? ' ' + c : ''); };
    f.addEventListener('submit', async (e) => {
      e.preventDefault();
      const ok = 'You’re on the list. We’ll email you when ClaimTrail launches.';
      if ((trap && trap.value) || performance.now() < 2000) { say(ok, 'ok'); input.value = ''; return; }
      const email = input.value.trim().toLowerCase();
      if (!EMAIL.test(email)) { say('Please enter a valid email address.', 'err'); input.focus(); return; }
      btn.disabled = true; say('Adding you…');
      try {
        let res = await fetch(SB + '/rest/v1/waitlist', { method: 'POST', headers: { apikey: KEY, 'Content-Type': 'application/json', Prefer: 'return=minimal' }, body: JSON.stringify({ email, source: withFrom(f.dataset.source || 'website') }) });
        if (!res.ok && res.status !== 409) res = await fetch(SB + '/rest/v1/waitlist', { method: 'POST', headers: { apikey: KEY, 'Content-Type': 'application/json', Prefer: 'return=minimal' }, body: JSON.stringify({ email, source: f.dataset.source || 'website' }) });
        if (res.ok || res.status === 409) { say(ok, 'ok'); input.value = ''; } else say('That didn’t go through. Please try again in a moment.', 'err');
      } catch (err) { say('Couldn’t connect. Please check your connection and try again.', 'err'); } finally { btn.disabled = false; }
    });
  });
})();
</script>'''

def page(path, title, desc, body, extra_css='', script='', jsonld=None, image=None):
    og_img = f'<meta property="og:image" content="https://claimtrail.app{image}">\n<meta name="twitter:card" content="summary_large_image">' if image else ''
    ld = f'<script type="application/ld+json">{json.dumps(jsonld)}</script>' if jsonld else ''
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://claimtrail.app{path}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://claimtrail.app{path}">
<meta property="og:type" content="article">
{og_img}
{ld}
<style>{CSS}{EXTRA}{extra_css}</style>
<script src="/from.js"></script>
</head>
<body>
{HEADER}
<main><div class="wrap">
{body}
</div></main>
{FOOTER}
{SIGNUP_JS}
{script}
</body>
</html>
'''
    out = SITE + (path + 'index.html' if path.endswith('/') else path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write(html)
    return out


def related(g, published, n=3):
    # Other published guides: same section first, then the newest.
    others = sorted([x for x in published if x['slug'] != g['slug']], key=lambda x: x['published'], reverse=True)
    others.sort(key=lambda x: x['section'] != g['section'])
    if not others: return ''
    return '<h2>Related guides</h2>\n<ul>\n' + ''.join(f'<li><a href="/guides/{x["slug"]}.html">{x["title"]}</a></li>\n' for x in others[:n]) + '</ul>\n'

def resources(g):
    rs = g.get('resources') or []
    if not rs: return ''
    return '<h2>Official resources</h2>\n<ul>\n' + ''.join(f'<li><a href="{r["url"]}">{r["title"]}</a> ({r["org"]})</li>\n' for r in rs) + '</ul>\n'

data = json.load(open(f'{SITE}/_tools/guides.json'))
published = [g for g in data['guides'] if g.get('published')]
DEFAULT_CTA = ('Get ClaimTrail when it launches', 'ClaimTrail tracks what you’re owed, what’s held back and every photo, receipt and call, so you can get back home sooner. Coming soon to iPhone.')

for g in published:
    body = open(f"{SITE}/_guides/{g['slug']}.html").read()
    path = f"/guides/{g['slug']}.html"
    cta = signup('guide-' + g['slug'][:40], g.get('cta_title') or DEFAULT_CTA[0], g.get('cta_text') or DEFAULT_CTA[1])
    pin_img = f"/pins/{g['slug']}.png" if os.path.exists(f"{SITE}/pins/{g['slug']}.png") else None
    page(path, f"{g['title']} | ClaimTrail", g.get('description', g['title']), body + cta + '\n' + related(g, published) + resources(g), image=pin_img,
         jsonld={"@context": "https://schema.org", "@type": "Article", "headline": g['title'], "datePublished": g['published'],
                 "dateModified": g.get('updated', g['published']), "author": {"@type": "Organization", "name": "ClaimTrail"},
                 "publisher": {"@type": "Organization", "name": "Jansen Labs LLC"}})

# Index, grouped by section in the order sections first appear
sections = []
for g in published:
    if g['section'] not in sections: sections.append(g['section'])
idx = '<h1>Insurance claim guides</h1>\n<p style="font-size:18px;color:var(--soft)">Plain-language help for homeowners and renters in the middle of a claim. Free, no sign-up needed.</p>\n'
for s in sections:
    idx += f'<h2>{s}</h2>\n<ul>\n' + ''.join(f'<li><a href="/guides/{g["slug"]}.html">{g["title"]}</a></li>\n' for g in published if g['section'] == s) + '</ul>\n'
idx += '<h2>Free tools</h2>\n<ul>\n' + ''.join(f'<li><a href="{t["path"]}">{t["title"]}</a>: {t["blurb"]}</li>\n' for t in data['tools']) + '</ul>\n'
idx += '<p class="note">New guides are added every Tuesday and Friday. These guides are general information, not legal or financial advice.</p>\n' + signup('guides-index')
page('/guides/', 'Insurance claim guides for homeowners and renters | ClaimTrail',
     'Plain-language guides and free tools for homeowners and renters in the middle of an insurance claim.', idx)

HOME_UPDATED = '2026-12-21'  # change when index.html changes
urls = [('/', HOME_UPDATED), ('/guides/', None)] + [(f"/guides/{g['slug']}.html", g.get('updated', g['published'])) for g in published] + [(t['path'], None) for t in data['tools']] + [('/privacy.html', None), ('/terms.html', None), ('/feedback.html', None), ('/support.html', None)]
last = max([g.get('updated', g['published']) for g in published])
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>https://claimtrail.app{u}</loc><lastmod>{d or last}</lastmod></url>\n' for u, d in urls) + '</urlset>\n'
open(f'{SITE}/sitemap.xml', 'w').write(sm)
open(f'{SITE}/robots.txt', 'w').write('User-agent: *\nAllow: /\nDisallow: /confirmed.html\n\nSitemap: https://claimtrail.app/sitemap.xml\n')

# RSS feed of guides, newest first. Pinterest's "Auto-publish" reads it and makes a Pin from each
# new guide using its Pin image (pins/<slug>.png). Also works in any feed reader.
from email.utils import format_datetime
from datetime import datetime, timezone
from xml.sax.saxutils import escape as xesc
items = ''
for g in sorted(published, key=lambda x: x['published'], reverse=True):
    url = f"https://claimtrail.app/guides/{g['slug']}.html"
    pub = format_datetime(datetime.strptime(g['published'], '%Y-%m-%d').replace(hour=18, tzinfo=timezone.utc))
    img = f"https://claimtrail.app/pins/{g['slug']}.png"
    has_img = os.path.exists(f"{SITE}/pins/{g['slug']}.png")
    media = f'<media:content url="{img}" medium="image" type="image/png" width="1000" height="1500"/><enclosure url="{img}" type="image/png" length="0"/>' if has_img else ''
    items += f"""  <item><title>{xesc(g['title'])}</title><link>{url}?ref=pinterest</link><guid isPermaLink="true">{url}</guid><pubDate>{pub}</pubDate><description>{xesc(g.get('description', g['title']) + ' Track your claim with the ClaimTrail app at claimtrail.app')}</description>{media}</item>\n"""
feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>ClaimTrail insurance claim guides</title>
  <link>https://claimtrail.app/guides/</link>
  <atom:link href="https://claimtrail.app/guides/feed.xml" rel="self" type="application/rss+xml"/>
  <description>Plain-language help for homeowners and renters in the middle of an insurance claim.</description>
  <language>en-us</language>
{items}</channel>
</rss>
"""
open(f'{SITE}/guides/feed.xml', 'w').write(feed)
print(f'built {len(published)} guides and the feed')
