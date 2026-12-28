# How to make this week's 3 ClaimTrail videos

**The goal is to sell the ClaimTrail app, not to give advice.** The tip is the hook; every video, caption and comment ends by sending people to the app at claimtrail.app. The app is not out yet: always say it is coming soon to the App Store, and never promise results (no "get every dollar you're owed").

This runs automatically once a week. Each run makes 3 short tip videos (vertical, about 20 to 25 seconds, no sound) for John to post on TikTok, Instagram Reels and YouTube Shorts.

## Steps

1. Read `_tools/guides.json` and `_marketing/videos.json`. Pick the 3 most recently published guides whose slug is not in `videos.json` "made". If fewer than 3 are left, reuse the oldest guides that have the fewest videos, choosing a different angle than before.
2. For each guide, read `_guides/<slug>.html` and write a spec file (JSON) for `_marketing/video/tipvideo.py`:
   - `hook1` and `hook2`: a two-line hook a stressed homeowner would stop scrolling for, each under about 28 characters (for example "If your insurance check" / "is less than the estimate…").
   - `steps`: exactly 3 steps, each with a `title` under about 40 characters and a `detail` under about 110 characters.
   - `why`: optional, one short "good to know" line, often "check your policy" for anything that varies.
   - `guide`: the guide's exact title.
   Everything must match what the guide says. No new facts, no statistics, no promises, no legal advice.
3. Render each: `python3 _marketing/video/tipvideo.py spec.json <slug>-tip.mp4`. Open the `-cover.png` it writes next to the video and check that no text runs off the screen or overlaps. If it does, shorten the text and render again.
4. Send John each video file and its cover image (use file sending if available). For each, also give:
   - A caption: 2 to 3 sentences in plain language, then "ClaimTrail, an app to track your whole claim, is coming soon to the App Store. Get launch news: claimtrail.app", then 5 to 7 hashtags such as #insuranceclaim #homeinsurance #homeowner #renters #claimtips plus 1 or 2 topic tags.
   - A pinned comment: "ClaimTrail is coming soon to the App Store. Get launch news: claimtrail.app" (no https, so TikTok doesn't hide it).
   - Posting steps for each platform, written out every time (John wants them each week): TikTok (upload, paste caption, cover, post, then pin the comment), Instagram Reels (upload, caption, cover, share to feed on, share, then pin the comment), YouTube Shorts on a computer (switch to the ClaimTrail channel, Create › Upload, title under 100 characters ending in #Shorts, description with the app link https://claimtrail.app/?ref=youtube (the ?ref= part tells us which channel sign-ups came from), not made for kids, category Howto & Style, Public, then pin the comment and upload the cover as the thumbnail in Studio › Content › Shorts).
5. Add the 3 slugs with today's date to `_marketing/videos.json` "made" (for example {"slug": "...", "date": "2026-12-14"}), commit "Videos: <date>" and push to `main`. Do not commit the video files and do not change any other file.
