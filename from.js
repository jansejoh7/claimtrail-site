// Remembers where a visitor first came from (TikTok, YouTube, Google…), so each waitlist
// sign-up records its channel. Links we post add ?ref=<channel>; otherwise the referrer is used.
(() => {
  const KEY = 'ct_from';
  const MAP = [['tiktok', 'tiktok'], ['instagram', 'instagram'], ['facebook', 'facebook'], ['youtube', 'youtube'], ['youtu.be', 'youtube'],
    ['pinterest', 'pinterest'], ['pin.it', 'pinterest'], ['google', 'google'], ['bing', 'bing'], ['duckduckgo', 'duckduckgo'],
    ['yahoo', 'yahoo'], ['reddit', 'reddit'], ['t.co', 'x'], ['twitter', 'x'], ['x.com', 'x'], ['linkedin', 'linkedin']];
  let saved = null;
  try { saved = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) {}
  if (!saved) {
    const q = new URLSearchParams(location.search);
    let ch = (q.get('ref') || q.get('utm_source') || '').toLowerCase().replace(/[^a-z0-9_-]/g, '').slice(0, 30);
    if (!ch) {
      let host = '';
      try { host = document.referrer ? new URL(document.referrer).hostname.replace(/^www\./, '') : ''; } catch (e) {}
      if (host && host !== location.hostname) {
        const hit = MAP.find(([k]) => host.includes(k));
        ch = hit ? hit[1] : host.slice(0, 40);
      }
    }
    saved = { ch: ch || 'direct', page: location.pathname.slice(0, 80) };
    try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch (e) {}
  }
  window.ctFrom = () => saved;
})();
