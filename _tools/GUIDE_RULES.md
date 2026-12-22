# How to write and publish the next ClaimTrail guide

**The goal is to sell the ClaimTrail app, not to give advice.** Each guide earns trust, then shows how the app handles that exact problem and ends with the app/waitlist call to action. Pin descriptions end with "Track your claim with the ClaimTrail app at claimtrail.app".

This runs automatically every Tuesday and Friday. Each run publishes exactly one guide.

## Steps

1. Open `_tools/guides.json`. Pick the first guide whose `published` is `null`. If none are left, stop and report that the topic list is used up.
2. Research the topic with web search before writing. Use reputable sources: state insurance departments, NAIC (content.naic.org), United Policyholders (uphelp.org), insurer help pages and major consumer finance publications. Never copy text; write everything in your own words.
3. Write the guide body to `_guides/<slug>.html`, following the format below.
4. In `_tools/guides.json`, fill in for that guide: `published` (today, YYYY-MM-DD), `description` (one sentence, under 160 characters, for Google), `cta_title` and `cta_text` (a waitlist pitch tied to the topic, like the recoverable-depreciation entry). Keep `title`, `slug` and `section` as they are. Also add `resources`: 2 or 3 pages that support what the guide says, each `{"org": …, "title": …, "url": "https://…"}`. Use only state insurance departments, other government sites, NAIC or United Policyholders (uphelp.org). Open each page first to confirm it loads and covers the topic; never add an address you haven't opened. build.py prints them under "Official resources" and adds "Related guides" by itself, so don't write either section in the guide body.
5. Make the Pinterest Pin image: `python3 _marketing/pin.py <slug>` (writes `pins/<slug>.png`). Open the image and check the text is fully readable and not covered by the cabin scene.
6. Run `python3 _tools/build.py`, then `python3 _tools/check.py`. If the check fails, fix the guide and run both again. Never push a guide that fails the check.
7. Commit with the message `Guide: <title>` and push to `main`. GitHub Pages publishes it within a few minutes.
8. Pinterest posts the Pin automatically from `guides/feed.xml` (rebuilt by build.py) within about a day. Report back: the guide title, the guide link (https://claimtrail.app/guides/<slug>.html), the Pin image link (https://claimtrail.app/pins/<slug>.png), a Pin title (under 100 characters) and a Pin description (2 sentences ending with "Track your claim with the ClaimTrail app at claimtrail.app"). If file sending is available, also send the Pin image file. If Pinterest auto-publish is not connected yet, also give John the step-by-step to post the Pin by hand (Create › Pin, upload image, title, description, link to the guide with ?ref=pinterest on the end, board, Publish).

## Format (copy the structure of `_guides/recoverable-depreciation.html`)

- `<p class="crumb"><a href="/guides/">Guides</a> › <section></p>`
- `<h1>` exactly equal to the title in guides.json
- `<p class="date">Updated <Month D, YYYY> · <N> minute read</p>`
- `<div class="answer"><p><strong>Short answer:</strong> …</p></div>`: the answer in 2 to 3 sentences.
- 4 to 7 `<h2>` sections with short paragraphs (3 sentences at most), `<ul>`/`<ol>` lists for steps, and a `table class="ex"` for any worked example with numbers.
- Link to the guide or tool in `links_to` once, naturally in the text. Only link to guides that are already published (the check enforces this).
- End with: `<p class="note">This guide is general information, not legal or financial advice. …</p>`
- Use only the HTML tags already used in the example. No inline styles, no scripts, no images.
- Length: about 700 to 1,200 words.

## Writing rules

- Plain, warm, calm language. The reader is stressed and usually has never filed a claim.
- Be accurate. Where rules differ by policy, insurer or state, say so and tell the reader to check their policy or ask their adjuster. Never state a specific legal deadline as if it applies everywhere.
- No invented statistics, no made-up quotes, no named insurers or companies being criticized, no promises ("guaranteed", "you will get").
- Do not tell people to sue, and do not give legal or tax advice. For disputes, mention options like asking for a written explanation, the state insurance department, or a licensed professional.
- Mention ClaimTrail at most once in the body, only where it genuinely helps; the signup box at the end is added automatically.
- Use American English and dollar amounts like $1,250.
