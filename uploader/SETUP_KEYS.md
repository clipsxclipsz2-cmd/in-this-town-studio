# Connecting your accounts (one time)

The uploader posts each finished video to **YouTube Shorts, TikTok and Instagram Reels**. Each platform needs its
own free developer keys. Put them in `uploader/.env` (copy `.env.example` to `.env` first). That file stays on your
computer: never paste keys into a chat. Platforms you leave empty are simply skipped.

Check what's connected:  `python uploader/AutomaticVideoUploader.py --check-credentials`

## YouTube (easiest; do this first)
1. https://console.cloud.google.com → create a project → "APIs & Services" → Library → enable **YouTube Data API v3**.
2. "OAuth consent screen": External, add your own Google account as a **test user**.
3. Credentials → Create credentials → **OAuth client ID** → type **Desktop app**.
4. Copy the client ID and secret into `.env` (`YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`). Leave `YOUTUBE_REDIRECT_URI` empty.
5. The first upload opens your browser to sign in once; after that it's automatic (`youtube_token.pickle`).
- Limits: a new project gets ~6 uploads a day (quota 10,000 units; one upload = 1,600).
- Until Google verifies your app, videos uploaded by an unverified app may be locked to **private**. Ask Google
  for an audit in the console if that happens.
- Scheduling works natively: `--schedule "2026-12-20 17:00"` uploads now and YouTube makes it public then.

## TikTok
1. https://developers.tiktok.com → create an app → add the **Content Posting API** product and **Login Kit**.
2. Scopes: `video.upload` (draft mode) — and `video.publish` if you want direct posting.
3. Redirect URI: `http://localhost:8080/callback/` (already in `.env.example`).
4. Put the client key/secret in `.env`. First upload opens a browser to log in.
- `TIKTOK_POST_MODE=draft` (default): the video lands in your TikTok inbox; tap to post (lets you add a trending sound).
- `direct`: posts straight away, but until TikTok audits your app it can only post **private** videos.

## Instagram Reels
1. Your Instagram must be a **Professional** account (Creator or Business).
2. https://developers.facebook.com → create an app → add **Instagram** → "API setup with Instagram login".
3. Generate a long-lived token with `instagram_business_content_publish`; copy it and your Instagram account ID
   into `.env`, and set `INSTAGRAM_API_BASE=https://graph.instagram.com`.
- Long-lived tokens expire after 60 days: refresh them in the same dashboard.
- Limit: 50 posts per day.

## Not supported
LinkedIn and X/Twitter: the original code only *pretended* to upload (it printed a fake link). They are switched
off so you never get a fake "success".
