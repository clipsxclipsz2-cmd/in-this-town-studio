#!/usr/bin/env python3
"""
Social Media Video Uploader
Author: AI Assistant
Description: Upload video clips to multiple social media platforms
Dependencies: requests, google-auth, python-dotenv
"""

import os
import json
import time
import logging
import requests
import pickle
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass
import sys

# Windows command windows can't print symbols like the check mark; print them safely instead of crashing the log
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="replace")
    except Exception:
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
START_DIR = os.getcwd()  # paths you type are relative to where you ran the command
os.chdir(HERE)  # .env, youtube_token.pickle, tiktok_token.json and the log all live next to this script

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(HERE, ".env"))  # reads your keys from the .env file next to this script
except ImportError:
    pass

# ==========================================
# API CREDENTIALS & ACCOUNT SETTINGS - EDIT THESE
# ==========================================

# YOUTUBE API SETTINGS
YOUTUBE_CLIENT_ID = os.getenv("YOUTUBE_CLIENT_ID", "Put key here")
YOUTUBE_CLIENT_SECRET = os.getenv("YOUTUBE_CLIENT_SECRET", "Put key here")
YOUTUBE_REDIRECT_URI = os.getenv("YOUTUBE_REDIRECT_URI", "Put key here")  # For installed apps

# TIKTOK API SETTINGS
TIKTOK_CLIENT_KEY = os.getenv("TIKTOK_CLIENT_KEY", "Put key here")
TIKTOK_CLIENT_SECRET = os.getenv("TIKTOK_CLIENT_SECRET", "Put key here")
TIKTOK_REDIRECT_URI = os.getenv("TIKTOK_REDIRECT_URI", "Put key here")
TIKTOK_POST_MODE = os.getenv("TIKTOK_POST_MODE") or "draft"  # draft (to your TikTok inbox) or direct
TIKTOK_PRIVACY = os.getenv("TIKTOK_PRIVACY") or ""  # direct mode only: public / private (blank = the video's privacy)
TIKTOK_PKCE = os.getenv("TIKTOK_PKCE") or "hex"  # hex (TikTok desktop login), s256, or off (web login)
TIKTOK_API_BASE = os.getenv("TIKTOK_API_BASE") or "https://open.tiktokapis.com"

# INSTAGRAM API SETTINGS (Meta Business)
INSTAGRAM_ACCESS_TOKEN = os.getenv("INSTAGRAM_ACCESS_TOKEN", "your_instagram_long_lived_access_token_here")
INSTAGRAM_BUSINESS_ACCOUNT_ID = os.getenv("INSTAGRAM_BUSINESS_ACCOUNT_ID", "your_instagram_business_account_id_here")
INSTAGRAM_API_BASE = os.getenv("INSTAGRAM_API_BASE") or "https://graph.facebook.com"  # or https://graph.instagram.com
INSTAGRAM_API_VERSION = os.getenv("INSTAGRAM_API_VERSION") or "v23.0"

# LINKEDIN API SETTINGS
LINKEDIN_CLIENT_ID = os.getenv("LINKEDIN_CLIENT_ID", "your_linkedin_client_id_here")
LINKEDIN_CLIENT_SECRET = os.getenv("LINKEDIN_CLIENT_SECRET", "your_linkedin_client_secret_here")
LINKEDIN_REDIRECT_URI = os.getenv("LINKEDIN_REDIRECT_URI", "https://your-domain.com/callback")
LINKEDIN_PERSON_ID = os.getenv("LINKEDIN_PERSON_ID", "your_linkedin_person_id_here")  # Get from LinkedIn API

# TWITTER API SETTINGS (X)
TWITTER_API_KEY = os.getenv("TWITTER_API_KEY", "your_twitter_api_key_here")
TWITTER_API_SECRET = os.getenv("TWITTER_API_SECRET", "your_twitter_api_secret_here")
TWITTER_ACCESS_TOKEN = os.getenv("TWITTER_ACCESS_TOKEN", "your_twitter_access_token_here")
TWITTER_ACCESS_TOKEN_SECRET = os.getenv("TWITTER_ACCESS_TOKEN_SECRET", "your_twitter_access_token_secret_here")

# UPLOAD BEHAVIOR SETTINGS
PLATFORMS_TO_UPLOAD = [p.strip() for p in (os.getenv("PLATFORMS") or "youtube,tiktok,instagram").split(",") if p.strip()]
AUTO_PUBLISH = True  # Set to False for drafts only
STAGGER_UPLOADS = True  # Wait between uploads to avoid rate limits
STAGGER_MINUTES = 30  # Minutes to wait between uploads
MAX_RETRIES = 3  # Retry failed uploads

# DEFAULT VIDEO SETTINGS
DEFAULT_PRIVACY = os.getenv("DEFAULT_PRIVACY") or "public"  # public, unlisted, private
# YouTube asks every upload: is this video "made for kids"? Answer truthfully for your channel (YouTube/COPPA rules).
YOUTUBE_MADE_FOR_KIDS = (os.getenv("YOUTUBE_MADE_FOR_KIDS") or "false").strip().lower() in ("1", "true", "yes")
YOUTUBE_AS_SHORTS = True  # upload to YouTube as Shorts (vertical/square, 3 minutes or less) and add #Shorts
DEFAULT_TAGS = ["shorts", "viral", "video", "content"]
DEFAULT_DESCRIPTION_TEMPLATE = "Check out this amazing clip! 🎬\n\n#shorts #viral #video"

# ==========================================
# END OF SETTINGS
# ==========================================

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('uploader.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

@dataclass
class VideoClip:
    """Data class to represent a video clip for upload"""
    file_path: str
    title: str
    description: str
    tags: List[str]
    privacy: str = "public"
    thumbnail_path: Optional[str] = None
    upload_urls: Dict[str, str] = None
    publish_at: Optional[datetime] = None

    def __post_init__(self):
        if self.upload_urls is None:
            self.upload_urls = {}

class PlatformUploader:
    """Base class for platform-specific uploaders"""
    
    def __init__(self, platform_name: str):
        self.platform_name = platform_name
        self.rate_limit = {'calls': 0, 'reset_time': time.time() + 3600}
    
    def check_rate_limit(self, max_calls: int = 50):
        """Check and enforce rate limits"""
        current_time = time.time()
        if current_time > self.rate_limit['reset_time']:
            self.rate_limit['calls'] = 0
            self.rate_limit['reset_time'] = current_time + 3600
        
        if self.rate_limit['calls'] >= max_calls:
            sleep_time = self.rate_limit['reset_time'] - current_time
            logging.info(f"Rate limit reached for {self.platform_name}, sleeping for {sleep_time:.0f} seconds")
            time.sleep(sleep_time)
            self.rate_limit['calls'] = 0
        
        self.rate_limit['calls'] += 1
    
    def upload(self, clip: VideoClip) -> Optional[str]:
        """Override in subclasses"""
        raise NotImplementedError

class YouTubeUploader(PlatformUploader):
    """Upload videos to YouTube using YouTube Data API v3"""
    
    def __init__(self):
        super().__init__("YouTube")
        self.credentials = None
        self.service = None
    
    def configured(self):
        bad = ("", "Put key here", "your_youtube_client_id_here", "your_youtube_client_secret_here")
        return os.path.exists('youtube_token.pickle') or (YOUTUBE_CLIENT_ID not in bad and YOUTUBE_CLIENT_SECRET not in bad)

    def authenticate(self):
        """Authenticate with YouTube API"""
        try:
            from google.auth.transport.requests import Request
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from googleapiclient.discovery import build
            
            SCOPES = ['https://www.googleapis.com/auth/youtube.upload']
            
            # Load existing credentials
            if os.path.exists('youtube_token.pickle'):
                with open('youtube_token.pickle', 'rb') as token:
                    self.credentials = pickle.load(token)
            
            # If no valid credentials, authenticate
            if not self.credentials or not self.credentials.valid:
                if self.credentials and self.credentials.expired and self.credentials.refresh_token:
                    self.credentials.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_config({
                        "installed": {
                            "client_id": YOUTUBE_CLIENT_ID,
                            "client_secret": YOUTUBE_CLIENT_SECRET,
                            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                            "token_uri": "https://oauth2.googleapis.com/token",
                            "redirect_uris": [YOUTUBE_REDIRECT_URI]
                        }
                    }, SCOPES)
                    self.credentials = flow.run_local_server(port=0)
                
                # Save credentials
                with open('youtube_token.pickle', 'wb') as token:
                    pickle.dump(self.credentials, token)
            
            self.service = build('youtube', 'v3', credentials=self.credentials)
            logging.info("YouTube authentication successful")
            return True
            
        except Exception as e:
            logging.error(f"YouTube authentication failed: {e}")
            return False
    
    @staticmethod
    def _video_shape(path):
        """(width, height, seconds) of a video, or None if it can't be read."""
        import shutil, subprocess
        if shutil.which("ffprobe"):
            try:
                out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                      "stream=width,height:stream_side_data=rotation:format=duration",
                                      "-of", "json", path], capture_output=True, text=True, timeout=60).stdout
                info = json.loads(out)
                st = info["streams"][0]
                w, h = int(st["width"]), int(st["height"])
                rot = [abs(int(float(d.get("rotation", 0)))) for d in st.get("side_data_list", [])]
                if 90 in rot or 270 in rot:
                    w, h = h, w
                return w, h, float(info["format"]["duration"])
            except Exception:
                pass
        try:
            import cv2
            cap = cv2.VideoCapture(path)
            w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps, frames = cap.get(cv2.CAP_PROP_FPS), cap.get(cv2.CAP_PROP_FRAME_COUNT)
            cap.release()
            if w and h and fps:
                return w, h, frames / fps
        except Exception:
            pass
        return None

    def _as_short(self, path, title, description):
        """Make sure YouTube treats the upload as a Short and tag it #Shorts."""
        shape = self._video_shape(path)
        if shape:
            w, h, secs = shape
            if w > h:
                logging.warning(f"YouTube: {w}x{h} is horizontal, so YouTube will make it a normal video, not a Short. "
                                "Shorts must be vertical (9:16) or square.")
            if secs > 180:
                logging.warning(f"YouTube: {secs:.0f} s is longer than 3 minutes, so it will be a normal video, "
                                "not a Short.")
            if w <= h and secs <= 180:
                logging.info(f"YouTube: {w}x{h}, {secs:.0f} s - this will be a Short")
        else:
            logging.info("YouTube: couldn't read the video size (install FFmpeg to check); "
                         "it will be a Short if it's vertical and 3 minutes or less")
        if "#shorts" not in title.lower() and "#shorts" not in description.lower():
            if len(title) + len(" #Shorts") <= 100:
                title = f"{title} #Shorts"
            description = f"{description}\n\n#Shorts".strip()
        return title, description

    def upload(self, clip: VideoClip) -> Optional[str]:
        """Upload video to YouTube"""
        try:
            if not self.service and not self.authenticate():
                return None
            
            self.check_rate_limit(100)  # YouTube allows 100 requests per hour
            
            from googleapiclient.http import MediaFileUpload
            
            title, description = clip.title, clip.description or ""
            if YOUTUBE_AS_SHORTS:
                title, description = self._as_short(clip.file_path, title, description)

            body = {
                'snippet': {
                    'title': title[:100],  # YouTube title limit
                    'description': description[:5000],  # YouTube description limit
                    'tags': clip.tags[:30],  # Max 30 tags
                    'categoryId': '24',  # Entertainment category
                    'defaultLanguage': 'en'
                },
                'status': {
                    'privacyStatus': clip.privacy,
                    'selfDeclaredMadeForKids': YOUTUBE_MADE_FOR_KIDS
                }
            }
            
            media = MediaFileUpload(
                clip.file_path,
                chunksize=-1,
                resumable=True,
                mimetype='video/*'
            )
            
            request = self.service.videos().insert(
                part=','.join(body.keys()),
                body=body,
                media_body=media
            )
            
            if clip.publish_at:   # YouTube holds it as private and publishes it by itself at that time
                body['status']['privacyStatus'] = 'private'
                body['status']['publishAt'] = clip.publish_at.astimezone().isoformat()
                request = self.service.videos().insert(part=','.join(body.keys()), body=body, media_body=media)
                logging.info(f"YouTube: scheduled to go public at {body['status']['publishAt']}")
            response = request.execute()
            video_id = response['id']
            if clip.thumbnail_path and os.path.isfile(clip.thumbnail_path):
                try:
                    self.service.thumbnails().set(videoId=video_id, media_body=MediaFileUpload(clip.thumbnail_path)).execute()
                except Exception as e:  # custom thumbnails need a verified channel
                    logging.warning(f"YouTube: thumbnail not set ({e})")
            video_url = f"https://youtube.com/shorts/{video_id}"
            
            logging.info(f"Successfully uploaded to YouTube: {video_url}")
            return video_url
            
        except Exception as e:
            logging.error(f"YouTube upload failed: {e}")
            return None

class TikTokUploader(PlatformUploader):
    """Upload videos to TikTok with the Content Posting API (v2).

    Two modes (TIKTOK_POST_MODE in .env):
      draft  - (default) the video lands in your TikTok app inbox; you add sounds/caption and post it there.
               Needs the video.upload scope. Works without TikTok's app audit.
      direct - posts straight to your profile. Needs the video.publish scope. Until TikTok audits your app,
               direct posts can only be private (SELF_ONLY).
    The first run opens a browser to log in to TikTok; the login is saved in tiktok_token.json and refreshed
    automatically (access lasts 24 h, the refresh token about a year).
    """

    TOKEN_FILE = "tiktok_token.json"
    CHUNK = 10 * 1024 * 1024          # 10 MB chunks for big files (TikTok allows 5-64 MB)
    SINGLE_CHUNK_MAX = 64 * 1024 * 1024

    def __init__(self):
        super().__init__("TikTok")
        self.api = TIKTOK_API_BASE.rstrip("/")
        self.mode = (TIKTOK_POST_MODE or "draft").strip().lower()
        self.token = None

    # ---------- login ----------
    def configured(self):
        return self._configured()

    def _configured(self):
        bad = ("", "Put key here", "your_tiktok_client_key_here", "your_tiktok_client_secret_here")
        return TIKTOK_CLIENT_KEY not in bad and TIKTOK_CLIENT_SECRET not in bad

    def _redirect_uri(self):
        uri = TIKTOK_REDIRECT_URI
        if not uri or uri == "Put key here":
            uri = "http://localhost:8080/callback/"
        return uri

    def _save_token(self, data):
        data = dict(data)
        now = time.time()
        data["expires_at"] = now + int(data.get("expires_in", 86400)) - 60
        data["refresh_expires_at"] = now + int(data.get("refresh_expires_in", 31536000)) - 60
        with open(self.TOKEN_FILE, "w") as f:
            json.dump(data, f)
        self.token = data

    def _token_request(self, form):
        form = dict(form, client_key=TIKTOK_CLIENT_KEY, client_secret=TIKTOK_CLIENT_SECRET)
        r = requests.post(f"{self.api}/v2/oauth/token/", data=form,
                          headers={"Content-Type": "application/x-www-form-urlencoded"}, timeout=30)
        data = r.json() if r.content else {}
        if r.status_code != 200 or "access_token" not in data:
            raise RuntimeError(f"TikTok login failed: {data.get('error_description') or data.get('error') or r.text}")
        return data

    def _browser_login(self):
        import base64, hashlib, secrets, threading, webbrowser
        from urllib.parse import urlencode, urlparse, parse_qs
        from http.server import BaseHTTPRequestHandler, HTTPServer

        redirect = self._redirect_uri()
        state = secrets.token_urlsafe(16)
        verifier = secrets.token_urlsafe(48)
        params = {
            "client_key": TIKTOK_CLIENT_KEY,
            "response_type": "code",
            "scope": "user.info.basic,video.upload" + (",video.publish" if self.mode == "direct" else ""),
            "redirect_uri": redirect,
            "state": state,
        }
        pkce = (TIKTOK_PKCE or "hex").lower()
        if pkce == "hex":      # what TikTok's desktop login expects
            params.update(code_challenge=hashlib.sha256(verifier.encode()).hexdigest(), code_challenge_method="S256")
        elif pkce == "s256":   # standard OAuth PKCE
            digest = hashlib.sha256(verifier.encode()).digest()
            params.update(code_challenge=base64.urlsafe_b64encode(digest).rstrip(b"=").decode(),
                          code_challenge_method="S256")
        url = "https://www.tiktok.com/v2/auth/authorize/?" + urlencode(params)

        got = {}
        u = urlparse(redirect)
        server = None
        if u.hostname in ("localhost", "127.0.0.1"):
            class Handler(BaseHTTPRequestHandler):
                def do_GET(h):
                    q = parse_qs(urlparse(h.path).query)
                    if "code" in q or "error" in q:
                        got.update({k: v[0] for k, v in q.items()})
                    h.send_response(200)
                    h.send_header("Content-Type", "text/html")
                    h.end_headers()
                    h.wfile.write(b"<h2>TikTok login done. You can close this tab.</h2>")
                def log_message(h, *a):
                    pass
            try:
                server = HTTPServer((u.hostname, u.port or 80), Handler)
                server.timeout = 1
            except OSError as e:
                logging.warning(f"Could not listen on {redirect} ({e}); you'll paste the address instead")
                server = None

        print("\nLog in to TikTok in your browser. If it doesn't open, copy this address into it:\n" + url + "\n")
        try:
            webbrowser.open(url)
        except Exception:
            pass

        if server:
            deadline = time.time() + 300
            while not got and time.time() < deadline:
                server.handle_request()
            server.server_close()
        if not got:
            pasted = input("After logging in, paste the full address your browser ended up on: ").strip()
            got = {k: v[0] for k, v in parse_qs(urlparse(pasted).query).items()}

        if got.get("error"):
            raise RuntimeError(f"TikTok login was refused: {got.get('error_description') or got['error']}")
        if got.get("state") != state:
            raise RuntimeError("TikTok login answer did not match this request (state mismatch); try again")
        form = {"code": got["code"], "grant_type": "authorization_code", "redirect_uri": redirect}
        if pkce in ("hex", "s256"):
            form["code_verifier"] = verifier
        self._save_token(self._token_request(form))
        logging.info("TikTok login saved")

    def authenticate(self):
        if not self._configured():
            logging.error("TikTok client key/secret are not set in .env")
            return False
        try:
            if self.token is None and os.path.exists(self.TOKEN_FILE):
                with open(self.TOKEN_FILE) as f:
                    self.token = json.load(f)
            now = time.time()
            if self.token and self.token.get("expires_at", 0) > now:
                return True
            if self.token and self.token.get("refresh_expires_at", 0) > now:
                try:
                    self._save_token(self._token_request({"grant_type": "refresh_token",
                                                          "refresh_token": self.token["refresh_token"]}))
                    return True
                except Exception as e:
                    logging.warning(f"TikTok refresh failed ({e}); logging in again")
            self._browser_login()
            return True
        except Exception as e:
            logging.error(f"TikTok authentication failed: {e}")
            return False

    # ---------- API ----------
    def _post(self, path, body):
        r = requests.post(f"{self.api}{path}", json=body, timeout=60, headers={
            "Authorization": f"Bearer {self.token['access_token']}",
            "Content-Type": "application/json; charset=UTF-8"})
        data = r.json() if r.content else {}
        err = data.get("error") or {}
        if r.status_code != 200 or err.get("code", "ok") != "ok":
            raise RuntimeError(f"{path} -> {err.get('code') or r.status_code}: {err.get('message') or r.text}")
        return data.get("data") or {}

    def _caption(self, clip):
        tags = " ".join("#" + t.lstrip("#").replace(" ", "") for t in (clip.tags or []) if t)
        text = clip.title if tags == "" else f"{clip.title} {tags}"
        return text[:2200]

    def upload(self, clip: VideoClip) -> Optional[str]:
        try:
            if not os.path.isfile(clip.file_path):
                logging.error(f"TikTok: file not found: {clip.file_path}")
                return None
            if not self.authenticate():
                return None
            self.check_rate_limit(6)  # TikTok allows about 6 upload starts per minute per user

            size = os.path.getsize(clip.file_path)
            if size <= self.SINGLE_CHUNK_MAX:
                chunk, count = size, 1
            else:
                chunk, count = self.CHUNK, size // self.CHUNK   # the last chunk takes the remainder
            source = {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": chunk, "total_chunk_count": count}

            if self.mode == "direct":
                info = self._post("/v2/post/publish/creator_info/query/", {})
                options = info.get("privacy_level_options") or []
                wanted = {"public": "PUBLIC_TO_EVERYONE", "unlisted": "MUTUAL_FOLLOW_FRIENDS",
                          "private": "SELF_ONLY"}.get((TIKTOK_PRIVACY or clip.privacy or "private").lower(),
                                                      (TIKTOK_PRIVACY or "SELF_ONLY").upper())
                privacy = wanted if wanted in options else ("SELF_ONLY" if "SELF_ONLY" in options else options[0])
                if privacy != wanted:
                    logging.warning(f"TikTok won't allow {wanted} for this app yet; posting as {privacy}")
                init = self._post("/v2/post/publish/video/init/", {
                    "post_info": {"title": self._caption(clip), "privacy_level": privacy,
                                  "disable_duet": False, "disable_comment": False, "disable_stitch": False,
                                  "video_cover_timestamp_ms": 1000},
                    "source_info": source})
            else:
                init = self._post("/v2/post/publish/inbox/video/init/", {"source_info": source})

            publish_id, upload_url = init["publish_id"], init["upload_url"]
            with open(clip.file_path, "rb") as f:
                for i in range(count):
                    start = i * chunk
                    end = size - 1 if i == count - 1 else start + chunk - 1
                    f.seek(start)
                    part = f.read(end - start + 1)
                    r = requests.put(upload_url, data=part, timeout=600, headers={
                        "Content-Type": "video/mp4", "Content-Length": str(len(part)),
                        "Content-Range": f"bytes {start}-{end}/{size}"})
                    if r.status_code not in (200, 201, 206):
                        raise RuntimeError(f"chunk {i + 1}/{count} upload failed: {r.status_code} {r.text}")
                    logging.info(f"TikTok: sent chunk {i + 1}/{count}")

            done = {"SEND_TO_USER_INBOX", "PUBLISH_COMPLETE"}
            status = {}
            for _ in range(120):               # up to ~10 minutes
                status = self._post("/v2/post/publish/status/fetch/", {"publish_id": publish_id})
                st = status.get("status")
                if st in done:
                    break
                if st == "FAILED":
                    raise RuntimeError(f"TikTok processing failed: {status.get('fail_reason')}")
                time.sleep(5)
            else:
                logging.warning("TikTok is still processing; check the app in a few minutes")

            if status.get("status") == "SEND_TO_USER_INBOX" or self.mode != "direct":
                logging.info("TikTok: video is in your TikTok inbox - open the app to finish posting it")
                return f"tiktok-inbox:{publish_id}"
            ids = status.get("publicaly_available_post_id") or status.get("publicly_available_post_id") or []
            open_id = (self.token or {}).get("open_id", "")
            return f"https://www.tiktok.com/video/{ids[0]}" if ids else f"tiktok-post:{publish_id} ({open_id})"
        except Exception as e:
            logging.error(f"TikTok upload failed: {e}")
            return None

class InstagramUploader(PlatformUploader):
    """Upload videos to Instagram as Reels with the Graph API's resumable upload.

    The video file is sent straight from this computer (no web hosting needed).
    Needs an Instagram Professional (Business or Creator) account and a long-lived access token with
    instagram_content_publish (Facebook Login) or instagram_business_content_publish (Instagram Login).
    Using a token from "Instagram API with Instagram Login"? Set INSTAGRAM_API_BASE=https://graph.instagram.com
    """

    def __init__(self):
        super().__init__("Instagram")
        self.access_token = INSTAGRAM_ACCESS_TOKEN
        self.account_id = INSTAGRAM_BUSINESS_ACCOUNT_ID
        self.base = f"{INSTAGRAM_API_BASE.rstrip('/')}/{INSTAGRAM_API_VERSION}"

    def configured(self):
        bad = ("", "your_instagram_long_lived_access_token_here", "your_instagram_business_account_id_here")
        return self.access_token not in bad and self.account_id not in bad

    def _check(self, r, what):
        data = r.json() if r.content else {}
        if r.status_code != 200 or "error" in data:
            err = data.get("error") or {}
            raise RuntimeError(f"{what} failed: {err.get('message') or r.text}")
        return data

    def upload(self, clip: VideoClip) -> Optional[str]:
        try:
            bad = ("", "your_instagram_long_lived_access_token_here", "your_instagram_business_account_id_here")
            if self.access_token in bad or self.account_id in bad:
                logging.error("Instagram access token / account ID are not set in .env")
                return None
            if not os.path.isfile(clip.file_path):
                logging.error(f"Instagram: file not found: {clip.file_path}")
                return None
            self.check_rate_limit(25)  # Instagram allows 50 API posts per 24 h

            tags = " ".join("#" + t.lstrip("#").replace(" ", "") for t in (clip.tags or [])[:30] if t)
            caption = "\n\n".join(x for x in (clip.title, clip.description, tags) if x)[:2200]

            # 1. make a Reels container that expects a file upload
            data = self._check(requests.post(f"{self.base}/{self.account_id}/media", timeout=60, data={
                "media_type": "REELS", "upload_type": "resumable", "caption": caption,
                "share_to_feed": "true", "access_token": self.access_token}), "Creating the Reel")
            container_id = data["id"]
            upload_uri = data.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{INSTAGRAM_API_VERSION}/{container_id}"

            # 2. send the video file itself
            size = os.path.getsize(clip.file_path)
            with open(clip.file_path, "rb") as f:
                self._check(requests.post(upload_uri, data=f, timeout=900, headers={
                    "Authorization": f"OAuth {self.access_token}", "offset": "0", "file_size": str(size)}),
                    "Sending the video")
            logging.info("Instagram: video sent, waiting for Instagram to process it")

            # 3. wait until Instagram has processed it
            for _ in range(120):               # up to ~10 minutes
                st = self._check(requests.get(f"{self.base}/{container_id}", timeout=30, params={
                    "fields": "status_code,status", "access_token": self.access_token}), "Checking the Reel")
                code = st.get("status_code")
                if code == "FINISHED":
                    break
                if code in ("ERROR", "EXPIRED"):
                    raise RuntimeError(f"Instagram could not process the video: {st.get('status')}")
                time.sleep(5)
            else:
                raise RuntimeError("Instagram took too long to process the video")

            if not AUTO_PUBLISH:
                logging.info(f"Instagram Reel ready but not published (AUTO_PUBLISH=False). "
                             f"Container {container_id} expires in 24 hours.")
                return f"instagram-unpublished:{container_id}"

            # 4. publish
            media_id = self._check(requests.post(f"{self.base}/{self.account_id}/media_publish", timeout=60, data={
                "creation_id": container_id, "access_token": self.access_token}), "Publishing the Reel")["id"]
            try:
                link = self._check(requests.get(f"{self.base}/{media_id}", timeout=30, params={
                    "fields": "permalink", "access_token": self.access_token}), "Getting the link").get("permalink")
            except Exception:
                link = None
            link = link or f"instagram-media:{media_id}"
            logging.info(f"Successfully uploaded to Instagram: {link}")
            return link
        except Exception as e:
            logging.error(f"Instagram upload failed: {e}")
            return None

class NotSupportedUploader(PlatformUploader):
    """LinkedIn and X/Twitter uploads are not built (the old code only pretended and printed a fake link)."""

    def configured(self):
        return False

    def upload(self, clip: VideoClip) -> Optional[str]:
        logging.error(f"{self.platform_name} uploading is not built yet; skipped (no fake success link).")
        return None


class SocialMediaUploader:
    """Main uploader class that orchestrates uploads to multiple platforms"""
    
    def __init__(self):
        self.uploaders = {
            'youtube': YouTubeUploader(),
            'tiktok': TikTokUploader(),
            'instagram': InstagramUploader(),
            'linkedin': NotSupportedUploader("LinkedIn"),
            'twitter': NotSupportedUploader("Twitter/X")
        }
        
        self.analytics = {
            'total_uploads': 0,
            'successful_uploads': {},
            'failed_uploads': {},
            'upload_history': []
        }
        
        logging.info("Social Media Uploader initialized")
    
    def upload_clips(self, clips: List[VideoClip], platforms: List[str] = None, dry_run: bool = False) -> Dict:
        """Upload clips to every chosen platform that has its keys set (others are skipped, not retried)"""
        wanted = platforms or PLATFORMS_TO_UPLOAD
        ready, skipped = [], []
        for p in wanted:
            up = self.uploaders.get(p)
            (ready if up is not None and up.configured() else skipped).append(p)
        for p in skipped:
            logging.warning(f"Skipping {p}: its keys are not set in uploader/.env (see uploader/SETUP_KEYS.md)")
        logging.info(f"Starting upload of {len(clips)} clips to platforms: {ready}")
        results = {platform: [] for platform in ready}
        failed_uploads = []
        if dry_run:
            for clip in clips:
                logging.info(f"[dry run] {clip.file_path}")
                logging.info(f"[dry run] title: {clip.title}")
                logging.info(f"[dry run] description: {clip.description!r}")
                logging.info(f"[dry run] tags: {clip.tags}  privacy: {clip.privacy or DEFAULT_PRIVACY}  "
                             f"schedule: {clip.publish_at or 'now'}")
                for p in ready:
                    logging.info(f"[dry run] would upload to {p}")
            return {'status': 'dry-run', 'results': results, 'skipped': skipped, 'failed': []}
        PLATFORMS = ready
        
        for i, clip in enumerate(clips):
            logging.info(f"Processing clip {i+1}/{len(clips)}: {clip.title}")
            
            # Add default values if missing
            if not clip.description:
                clip.description = DEFAULT_DESCRIPTION_TEMPLATE
            if not clip.tags:
                clip.tags = DEFAULT_TAGS.copy()
            if not clip.privacy:
                clip.privacy = DEFAULT_PRIVACY
            
            # Upload to each platform
            for platform in PLATFORMS:
                if platform not in self.uploaders:
                    logging.error(f"Unknown platform: {platform}")
                    continue
                
                uploader = self.uploaders[platform]
                
                # Retry logic
                for attempt in range(MAX_RETRIES):
                    try:
                        url = uploader.upload(clip)
                        if url:
                            clip.upload_urls[platform] = url
                            results[platform].append(url)
                            self.analytics['total_uploads'] += 1
                            
                            if platform not in self.analytics['successful_uploads']:
                                self.analytics['successful_uploads'][platform] = 0
                            self.analytics['successful_uploads'][platform] += 1
                            
                            logging.info(f"✓ Successfully uploaded to {platform}: {url}")
                            break
                        else:
                            if attempt < MAX_RETRIES - 1:
                                logging.warning(f"Upload to {platform} failed, retrying... ({attempt + 1}/{MAX_RETRIES})")
                                time.sleep(5)  # Wait before retry
                            else:
                                failed_uploads.append(f"{clip.title} -> {platform}")
                                if platform not in self.analytics['failed_uploads']:
                                    self.analytics['failed_uploads'][platform] = 0
                                self.analytics['failed_uploads'][platform] += 1
                                
                    except Exception as e:
                        logging.error(f"Exception uploading to {platform}: {e}")
                        if attempt == MAX_RETRIES - 1:
                            failed_uploads.append(f"{clip.title} -> {platform}: {str(e)}")
            
            # Stagger uploads if enabled
            if STAGGER_UPLOADS and i < len(clips) - 1:
                logging.info(f"Waiting {STAGGER_MINUTES} minutes before next clip...")
                time.sleep(STAGGER_MINUTES * 60)
        
        # Record upload batch
        batch_record = {
            'timestamp': datetime.now().isoformat(),
            'clips_count': len(clips),
            'platforms': list(PLATFORMS),
            'results': results,
            'failed': failed_uploads
        }
        self.analytics['upload_history'].append(batch_record)
        
        # Save analytics
        self.save_analytics()
        
        logging.info(f"Upload batch completed!")
        logging.info(f"Successful uploads: {sum(len(urls) for urls in results.values())}")
        logging.info(f"Failed uploads: {len(failed_uploads)}")
        
        return {
            'status': 'completed',
            'results': results,
            'skipped': skipped,
            'failed': failed_uploads,
            'analytics': self.analytics
        }
    
    def upload_single_clip(self, clip_path: str, title: str = None, description: str = None, tags: List[str] = None) -> Dict:
        """Upload a single video clip"""
        if not os.path.exists(clip_path):
            return {'status': 'error', 'error': f'File not found: {clip_path}'}
        
        # Create VideoClip object
        clip = VideoClip(
            file_path=clip_path,
            title=title or f"Video {datetime.now().strftime('%Y%m%d_%H%M%S')}",
            description=description or DEFAULT_DESCRIPTION_TEMPLATE,
            tags=tags or DEFAULT_TAGS.copy(),
            privacy=DEFAULT_PRIVACY
        )
        
        return self.upload_clips([clip])
    
    def get_analytics(self) -> Dict:
        """Get upload analytics"""
        return self.analytics.copy()
    
    def save_analytics(self):
        """Save analytics to file"""
        with open('upload_analytics.json', 'w') as f:
            json.dump(self.analytics, f, indent=4, default=str)
    
    def load_analytics(self):
        """Load analytics from file"""
        try:
            if os.path.exists('upload_analytics.json'):
                with open('upload_analytics.json', 'r') as f:
                    self.analytics = json.load(f)
                logging.info("Loaded existing analytics")
        except Exception as e:
            logging.error(f"Error loading analytics: {e}")

def validate_credentials() -> List[str]:
    """Check if API credentials are properly configured"""
    missing = []
    
    if "youtube" in PLATFORMS_TO_UPLOAD:
        if not YOUTUBE_CLIENT_ID or YOUTUBE_CLIENT_ID == "your_youtube_client_id_here":
            missing.append("YouTube Client ID")
        if not YOUTUBE_CLIENT_SECRET or YOUTUBE_CLIENT_SECRET == "your_youtube_client_secret_here":
            missing.append("YouTube Client Secret")
    
    if "instagram" in PLATFORMS_TO_UPLOAD:
        if not INSTAGRAM_ACCESS_TOKEN or INSTAGRAM_ACCESS_TOKEN == "your_instagram_long_lived_access_token_here":
            missing.append("Instagram Access Token")
        if not INSTAGRAM_BUSINESS_ACCOUNT_ID or INSTAGRAM_BUSINESS_ACCOUNT_ID == "your_instagram_business_account_id_here":
            missing.append("Instagram Business Account ID")
    
    if "tiktok" in PLATFORMS_TO_UPLOAD:
        if not TIKTOK_CLIENT_KEY or TIKTOK_CLIENT_KEY == "Put key here":
            missing.append("TikTok Client Key")
        if not TIKTOK_CLIENT_SECRET or TIKTOK_CLIENT_SECRET == "Put key here":
            missing.append("TikTok Client Secret")

    if "twitter" in PLATFORMS_TO_UPLOAD:
        if not TWITTER_API_KEY or TWITTER_API_KEY == "your_twitter_api_key_here":
            missing.append("Twitter API Key")
    
    return missing

def upload_from_folder(folder_path: str, file_pattern: str = "*.mp4") -> Dict:
    """Upload all video files from a folder"""
    from glob import glob
    
    if not os.path.exists(folder_path):
        return {'status': 'error', 'error': f'Folder not found: {folder_path}'}
    
    # Find video files
    video_files = glob(os.path.join(folder_path, file_pattern))
    
    if not video_files:
        return {'status': 'error', 'error': f'No video files found in {folder_path}'}
    
    # Create clips
    clips = []
    for i, video_file in enumerate(video_files):
        filename = os.path.basename(video_file)
        title = filename.replace('.mp4', '').replace('_', ' ').title()
        
        clip = VideoClip(
            file_path=video_file,
            title=title,
            description=DEFAULT_DESCRIPTION_TEMPLATE,
            tags=DEFAULT_TAGS.copy(),
            privacy=DEFAULT_PRIVACY
        )
        clips.append(clip)
    
    # Upload all clips
    uploader = SocialMediaUploader()
    return uploader.upload_clips(clips)

def is_notebook_environment():
    """Check if running in Jupyter notebook"""
    try:
        get_ipython
        return True
    except NameError:
        return False

def _parse_when(text):
    """'2026-12-20 17:00' (your computer's time zone) -> aware datetime"""
    return datetime.strptime(text.strip(), "%Y-%m-%d %H:%M").astimezone()


def upload_with_meta(file, meta=None, platforms=None, privacy=None, schedule=None, dry_run=False, thumbnail=None):
    """Upload one video. meta: dict with title, description, tags (what make_video.py writes to meta.json)."""
    meta = meta or {}
    when = _parse_when(schedule) if schedule else None
    if when and not dry_run:
        others = [p for p in (platforms or PLATFORMS_TO_UPLOAD) if p != "youtube"]
        wait = (when - datetime.now().astimezone()).total_seconds()
        if others and wait > 0:
            # YouTube schedules by itself; TikTok/Instagram have no schedule in their APIs, so upload YouTube
            # now (held until `when`) and wait here for the others. Leave the computer on.
            up = SocialMediaUploader()
            r1 = upload_with_meta(file, meta, ["youtube"], privacy, schedule, False, thumbnail) \
                if "youtube" in (platforms or PLATFORMS_TO_UPLOAD) else {"results": {}, "skipped": [], "failed": []}
            logging.info(f"Waiting until {when:%Y-%m-%d %H:%M} to post to {others} (leave this window open)...")
            time.sleep(wait)
            r2 = upload_with_meta(file, meta, others, privacy, None, False, thumbnail)
            return {"status": "completed", "results": {**r1.get("results", {}), **r2.get("results", {})},
                    "skipped": r1.get("skipped", []) + r2.get("skipped", []),
                    "failed": r1.get("failed", []) + r2.get("failed", [])}
    clip = VideoClip(file_path=os.path.abspath(file), title=meta.get("title") or Path(file).stem.replace("_", " ").title(),
                     description=meta.get("description") or DEFAULT_DESCRIPTION_TEMPLATE,
                     tags=list(meta.get("tags") or DEFAULT_TAGS), privacy=privacy or meta.get("privacy") or DEFAULT_PRIVACY,
                     thumbnail_path=thumbnail, publish_at=when)
    up = SocialMediaUploader()
    up.load_analytics()
    return up.upload_clips([clip], platforms=platforms, dry_run=dry_run)


def main():
    """Main entry point"""

    if is_notebook_environment():
        print("Social Media Uploader detected Jupyter environment")
        print("result = upload_with_meta('video.mp4', {'title': 'My title', 'tags': ['roblox']})")
        return

    import argparse

    parser = argparse.ArgumentParser(description='Social Media Video Uploader')
    parser.add_argument('--file', help='Single video file to upload')
    parser.add_argument('--folder', help='Upload every .mp4 in this folder')
    parser.add_argument('--title', help='Video title')
    parser.add_argument('--description', help='Description / caption')
    parser.add_argument('--tags', help='Comma separated tags, e.g. roblox,shorts,story')
    parser.add_argument('--meta', help='meta.json with title, description, tags (made by make_video.py)')
    parser.add_argument('--thumbnail', help='Thumbnail image (YouTube)')
    parser.add_argument('--platforms', help='Comma separated: youtube,tiktok,instagram (default: PLATFORMS in .env)')
    parser.add_argument('--privacy', choices=['public', 'unlisted', 'private'])
    parser.add_argument('--schedule', help='Post at "YYYY-MM-DD HH:MM" (your time zone)')
    parser.add_argument('--dry-run', action='store_true', help='Show what would be uploaded, upload nothing')
    parser.add_argument('--json-out', help='Write the result (links) to this JSON file')
    parser.add_argument('--check-credentials', action='store_true', help='Check API credentials')
    parser.add_argument('--analytics', action='store_true', help='Show upload analytics')

    args = parser.parse_args()
    for k in ("file", "folder", "meta", "thumbnail", "json_out"):
        if getattr(args, k):
            setattr(args, k, os.path.join(START_DIR, getattr(args, k)))

    if args.check_credentials:
        up = SocialMediaUploader()
        for name in ("youtube", "tiktok", "instagram"):
            print(f"  {name:10s} {'READY' if up.uploaders[name].configured() else 'no keys yet (see SETUP_KEYS.md)'}")
        print("  linkedin / twitter: not supported")
        return

    if args.analytics:
        up = SocialMediaUploader()
        up.load_analytics()
        analytics = up.get_analytics()
        print("Upload Analytics:")
        print(f"Total uploads: {analytics['total_uploads']}")
        for platform, count in analytics['successful_uploads'].items():
            print(f"  {platform}: {count}")
        return

    platforms = [p.strip() for p in args.platforms.split(",")] if args.platforms else None
    if args.file:
        meta = json.load(open(args.meta, encoding="utf8")) if args.meta else {}
        if args.title:
            meta["title"] = args.title
        if args.description:
            meta["description"] = args.description
        if args.tags:
            meta["tags"] = [t.strip() for t in args.tags.split(",") if t.strip()]
        result = upload_with_meta(args.file, meta, platforms, args.privacy, args.schedule, args.dry_run, args.thumbnail)
    else:
        result = upload_from_folder(args.folder or "clips")

    print(f"Upload finished with status: {result['status']}")
    for platform, urls in (result.get('results') or {}).items():
        for u in urls:
            print(f"  {platform}: {u}")
    for p in result.get('skipped') or []:
        print(f"  {p}: skipped (no keys)")
    for fail in result.get('failed') or []:
        print(f"  FAILED: {fail}")
    if args.json_out:
        json.dump({k: result.get(k) for k in ("status", "results", "skipped", "failed")},
                  open(args.json_out, "w", encoding="utf8"), indent=2)
    if result.get('failed'):
        sys.exit(1)


if __name__ == "__main__":
    main()
