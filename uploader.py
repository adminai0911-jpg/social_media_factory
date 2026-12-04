import os
import time
import json
from linkedin_uploader import upload_to_linkedin
from pinterest_uploader import upload_to_pinterest

import requests
import logging
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO, format="%(asctime)s - UPLOADER - %(levelname)s - %(message)s")
logger = logging.getLogger("Uploader")

load_dotenv()

def with_retry(max_retries=3, base_delay=2):
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        logger.error(f"❌ Final attempt failed for {func.__name__}: {str(e)}")
                        raise e
                    wait_time = base_delay * (2 ** attempt)
                    logger.warning(f"⚠️ {func.__name__} failed (Attempt {attempt+1}/{max_retries}): {str(e)}. Retrying in {wait_time}s...")
                    time.sleep(wait_time)
        return wrapper
    return decorator

# Meta credentials
PAGE_ACCESS_TOKEN = os.environ.get("FACEBOOK_PAGE_ACCESS_TOKEN", "")
PAGE_ID = os.environ.get("FACEBOOK_PAGE_ID", "")
INSTAGRAM_ACCOUNT_ID = os.environ.get("INSTAGRAM_ACCOUNT_ID", "")

# YouTube credentials
YOUTUBE_CLIENT_ID = os.environ.get("YOUTUBE_CLIENT_ID", "")
YOUTUBE_CLIENT_SECRET = os.environ.get("YOUTUBE_CLIENT_SECRET", "")
YOUTUBE_REFRESH_TOKEN = os.environ.get("YOUTUBE_REFRESH_TOKEN", "")

# Telegram credentials
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

# ══════════════════════════════════════════════════════════════════════════════
# 💰 MONETIZATION-FIRST STRATEGY + ZERODHA EXTRA INCOME (V38)
# Core Goal: Grow Views, Watch Time, Shares & Subscribers for Platform Monetization.
# Secondary: Clean Zerodha referral link (NO Outlier.ai / spammy affiliate clutter).
# ══════════════════════════════════════════════════════════════════════════════
_raw_zerodha = os.environ.get("ZERODHA_LINK", "").strip()
_raw_affiliate = os.environ.get("AFFILIATE_LINK", "").strip()
if _raw_zerodha:
    ZERODHA_LINK = _raw_zerodha
elif _raw_affiliate and "groww" not in _raw_affiliate.lower() and "outlier" not in _raw_affiliate.lower():
    ZERODHA_LINK = _raw_affiliate
else:
    ZERODHA_LINK = "https://zerodha.com/open-account"

PLATFORM_NOTES = {}

def get_zerodha_cta():
    return {
        "yt_block": f"📈 Start Investing with Zerodha (Free Demat Opening Guide):\n{ZERODHA_LINK}",
        "link_caption": f"📈 Extra Income / Investing Start: {ZERODHA_LINK}",
        "social_clean": "💬 Comment your thoughts & Share with 1 friend! 📌"
    }

CURRENT_CTA = get_zerodha_cta()

HASHTAG_POOL = [
    "#WealthMindset", "#PersonalFinance", "#MoneyManagement", "#FinancialFreedom", "#Shorts",
    "#InvestingIndia", "#StockMarketIndia", "#SIP", "#MoneyTips", "#FinancialLiteracy",
    "#PassiveIncome", "#GrowthMindset", "#WealthBuilding", "#SmartMoney", "#FinanceTips"
]

def get_dynamic_hashtags():
    import random
    return " ".join(random.sample(HASHTAG_POOL, k=5))

# Fallback SEO titles (used ONLY if v32_script.json has no matched seo_title)
SEO_TITLE_TEMPLATES = [
    "₹5,000 SIP vs EMI — 10 Saal Ka Shocking Math #Shorts",
    "Middle Class Money Rules Jo School Nahi Sikhata #Shorts",
    "Salary Aate Hi Zero Kyun? 3 Simple Money Habits #Shorts",
    "Compounding Power Explained in 30 Seconds #Shorts",
    "Smart Money Psychology — 3 Habits To Start In Your 20s #Shorts",
]

PINNED_COMMENTS = [
    "Aapka is par kya view hai? Comment mein zaroor batao 👇",
    "Agar yeh calculation helpful lagi toh ek dost ko Share karo jo abhi job start kar raha hai! 📌",
    "Aap abhi SIP karte ho ya sirf savings account mein rakhte ho? Comment karo 💬",
    "Next topic kis par chahiye (SIP, Credit Card, Tax, ya Salary Plan)? Neeche likho 👇",
]

def send_telegram_alert(message):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": message, "parse_mode": "HTML"}
    try:
        requests.post(url, data=payload, timeout=10)
    except Exception as e:
        logger.error(f"Failed to send Telegram alert: {e}")

def send_telegram_video(video_path, caption=""):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendVideo"
    try:
        with open(video_path, 'rb') as video_file:
            files = {'video': video_file}
            data = {'chat_id': TELEGRAM_CHAT_ID, 'caption': caption, 'parse_mode': 'HTML'}
            requests.post(url, data=data, files=files, timeout=600)
    except Exception as e:
        logger.error(f"Failed to send Telegram video: {e}")

@with_retry(max_retries=3)
def upload_to_telegram_channel(video_path, caption):
    # Sends the video directly to the public Telegram channel
    # Requires TELEGRAM_BOT_TOKEN and the channel username @wealth_Matrix_Ai
    channel_username = "@wealth_Matrix_Ai"
    if not TELEGRAM_BOT_TOKEN:
        logger.warning("⏭️ Skipping Telegram Channel: Missing Bot Token")
        return False
        
    logger.info(f"📤 Uploading Video to Telegram Channel {channel_username}...")
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendVideo"
    
    try:
        with open(video_path, 'rb') as video_file:
            files = {'video': video_file}
            data = {'chat_id': channel_username, 'caption': caption, 'parse_mode': 'HTML'}
            res = requests.post(url, data=data, files=files, timeout=600)
            
        if res.status_code == 200:
            logger.info("✅ Telegram Channel Upload SUCCESS!")
            return True
        else:
            logger.error(f"❌ Telegram Channel Upload FAILED: {res.text}")
            return False
    except Exception as e:
        logger.error(f"❌ Telegram Channel Exception: {e}")
        return False

def get_facebook_page_token(user_token, page_id):
    if not user_token or not page_id:
        return user_token
    url = f"https://graph.facebook.com/v19.0/{page_id}"
    params = {"fields": "access_token", "access_token": user_token}
    try:
        res = requests.get(url, params=params, timeout=10).json()
        if "access_token" in res:
            logger.info("Successfully obtained Page Access Token dynamically.")
            return res["access_token"]
        else:
            logger.warning(f"Facebook Page Token exchange response: {res}. Using original token.")
    except Exception as e:
        logger.error(f"Error exchanging token: {e}. Using original token.")
    return user_token

def _verify_public_media_url(url):
    """Ensure the temporary URL actually serves binary media to Meta's crawler (not an HTML page)."""
    crawler_headers = {"User-Agent": "Mozilla/5.0 (compatible; facebookexternalhit/1.1)"}
    try:
        r = requests.head(url, headers=crawler_headers, allow_redirects=True, timeout=15)
        ctype = r.headers.get("Content-Type", "").lower()
        if r.status_code in (200, 206) and "text/html" not in ctype:
            return True
        rg = requests.get(url, headers={**crawler_headers, "Range": "bytes=0-1023"}, stream=True, allow_redirects=True, timeout=15)
        ctype_g = rg.headers.get("Content-Type", "").lower()
        first_chunk = next(rg.iter_content(512), b"")
        rg.close()
        return rg.status_code in (200, 206) and "text/html" not in ctype_g and not first_chunk.lstrip().startswith(b"<")
    except Exception as e:
        logger.warning(f"URL verification failed for {url}: {e}")
        return False

def upload_to_temp_host(file_path):
    browser_headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

    # 1. Primary: catbox.moe (direct CDN URL, works cleanly for Meta crawler)
    logger.info("Uploading media to temporary public host (catbox.moe)...")
    try:
        with open(file_path, 'rb') as f:
            res = requests.post("https://catbox.moe/user/api.php", data={"reqtype": "fileupload"}, files={"fileToUpload": f}, headers=browser_headers, timeout=120)
            url = res.text.strip()
            if res.status_code == 200 and url.startswith("https://") and _verify_public_media_url(url):
                logger.info(f"✅ Media uploaded to public URL (catbox): {url}")
                return url
            logger.warning(f"catbox.moe returned unusable response ({res.status_code}): {url[:120]}")
    except Exception as e:
        logger.warning(f"catbox.moe upload failed: {e}")

    # 2. Fallback 1: qu.ax (direct binary link without HTML interstitial)
    logger.info("Fallback 1: Uploading to qu.ax...")
    try:
        with open(file_path, 'rb') as f:
            res = requests.post("https://qu.ax/upload.php", files={'files[]': f}, headers=browser_headers, timeout=120)
            if res.status_code == 200:
                data = res.json()
                if data.get('success') and data.get('files'):
                    url = data['files'][0]['url']
                    if _verify_public_media_url(url):
                        logger.info(f"✅ Media uploaded to public URL (qu.ax): {url}")
                        return url
                    logger.warning(f"qu.ax URL failed verification: {url}")
    except Exception as e:
        logger.warning(f"qu.ax upload failed: {e}")

    # 3. Fallback 2: uguu.se
    logger.info("Fallback 2: Uploading to uguu.se...")
    try:
        with open(file_path, 'rb') as f:
            res = requests.post("https://uguu.se/upload", files={'files[]': f}, headers=browser_headers, timeout=120)
            if res.status_code == 200:
                data = res.json()
                if data.get('success'):
                    url = data['files'][0]['url']
                    if _verify_public_media_url(url):
                        logger.info(f"✅ Media uploaded to public URL (uguu): {url}")
                        return url
    except Exception as e:
        logger.warning(f"uguu.se upload failed: {e}")

    # 4. Fallback 3: tmpfiles.org (only if direct binary works)
    logger.info("Fallback 3: Uploading to tmpfiles.org...")
    try:
        with open(file_path, 'rb') as f:
            res = requests.post('https://tmpfiles.org/api/v1/upload', files={'file': f}, headers=browser_headers, timeout=120)
            if res.status_code == 200:
                data = res.json()
                if data.get('status') == 'success':
                    url = data['data']['url']
                    direct_url = url.replace('http://tmpfiles.org/', 'https://tmpfiles.org/dl/').replace('https://tmpfiles.org/', 'https://tmpfiles.org/dl/')
                    if _verify_public_media_url(direct_url):
                        logger.info(f"✅ Media uploaded to public URL (tmpfiles): {direct_url}")
                        return direct_url
                    logger.warning(f"tmpfiles direct URL failed verification: {direct_url}")
    except Exception as e:
        logger.warning(f"tmpfiles.org failed: {e}")

    # 5. Fallback 4: 0x0.st
    logger.info("Fallback 4: Uploading to 0x0.st...")
    try:
        with open(file_path, 'rb') as f:
            res = requests.post("https://0x0.st", files={'file': f}, headers={"User-Agent": "curl/8.0"}, timeout=120)
            url = res.text.strip()
            if res.status_code == 200 and url.startswith("https://") and _verify_public_media_url(url):
                logger.info(f"✅ Media uploaded to public URL (0x0.st): {url}")
                return url
    except Exception as e:
        logger.warning(f"0x0.st upload failed: {e}")
        
    return None

def wait_for_ig_media_ready(creation_id, access_token):
    url = f"https://graph.facebook.com/v19.0/{creation_id}?fields=status_code,status&access_token={access_token}"
    for _ in range(18):
        res = requests.get(url, timeout=15).json()
        status = res.get("status_code", "ERROR")
        if status == "FINISHED":
            return True
        elif status in ("ERROR", "EXPIRED"):
            logger.error(f"IG container failed: {status} | detail={res}")
            PLATFORM_NOTES["instagram"] = f"IG container {status}"
            return False
        time.sleep(10)
    PLATFORM_NOTES["instagram"] = "IG container timeout"
    return False

@with_retry(max_retries=3)
def upload_to_facebook_reels(video_path, description):
    if not PAGE_ACCESS_TOKEN or not PAGE_ID:
        logger.warning("⏭️ Skipping Facebook Reels (Missing Credentials)")
        return False
        
    page_token = get_facebook_page_token(PAGE_ACCESS_TOKEN, PAGE_ID)
    
    logger.info(f"📤 Starting Facebook Reel upload for {video_path}")
    init_url = f"https://graph.facebook.com/v19.0/{PAGE_ID}/video_reels"
    init_payload = {"upload_phase": "start", "access_token": page_token}
    
    try:
        init_res = requests.post(init_url, data=init_payload, timeout=30).json()
        if "video_id" not in init_res:
            err = init_res.get("error", {})
            if err.get("code") == 368:
                PLATFORM_NOTES["facebook"] = "Meta Code 368 (Account temporarily limited)"
                logger.warning("⏸️ Facebook temporarily restricted by Meta (Code 368). Skipping FB Story to avoid extending cooldown.")
                return False
            PLATFORM_NOTES["facebook"] = f"Meta Error {err.get('code', 'unknown')}"
            logger.error(f"Failed to initialize FB upload: {init_res}")
            return False
            
        video_id = init_res["video_id"]
        upload_url = init_res["upload_url"]
        
        headers = {"Authorization": f"OAuth {page_token}", "offset": "0", "file_size": str(os.path.getsize(video_path))}
        with open(video_path, "rb") as f:
            up_res = requests.post(upload_url, headers=headers, data=f, timeout=180)
        if up_res.status_code not in (200, 201):
            logger.error(f"FB Reel binary upload failed: {up_res.status_code} {up_res.text}")
            return False
            
        publish_payload = {
            "upload_phase": "finish", "access_token": page_token,
            "video_id": video_id, "video_state": "PUBLISHED", "description": description
        }
        publish_res = requests.post(init_url, data=publish_payload, timeout=30).json()
        if "success" in publish_res and publish_res["success"]:
            logger.info("✅ Successfully published to Facebook Reels!")
            return True
        else:
            logger.error(f"Failed to publish FB Reel: {publish_res}")
    except Exception as e:
        logger.error(f"FB Upload Exception: {e}")
    return False

@with_retry(max_retries=3)
def upload_to_facebook_story(video_path):
    if not PAGE_ACCESS_TOKEN or not PAGE_ID: return False
    page_token = get_facebook_page_token(PAGE_ACCESS_TOKEN, PAGE_ID)
    
    logger.info("Posting Facebook Story...")
    init_url = f"https://graph.facebook.com/v19.0/{PAGE_ID}/video_stories"
    init_payload = {"upload_phase": "start", "access_token": page_token}
    
    try:
        init_res = requests.post(init_url, data=init_payload, timeout=30).json()
        if "video_id" not in init_res:
            logger.error(f"Failed to initialize FB Story upload: {init_res}")
            return False
            
        video_id = init_res["video_id"]
        upload_url = init_res["upload_url"]
        
        headers = {"Authorization": f"OAuth {page_token}", "offset": "0", "file_size": str(os.path.getsize(video_path))}
        with open(video_path, "rb") as f:
            requests.post(upload_url, headers=headers, data=f, timeout=120).json()
            
        publish_payload = {
            "upload_phase": "finish", "access_token": page_token,
            "video_id": video_id
        }
        publish_res = requests.post(init_url, data=publish_payload, timeout=30).json()
        if "success" in publish_res and publish_res["success"]:
            logger.info("✅ Facebook Story posted!")
            return True
        else:
            logger.error(f"❌ Facebook Story API error: {publish_res}")
    except Exception as e:
        logger.error(f"❌ Facebook Story failed: {e}")
    return False

import re

@with_retry(max_retries=3)
def upload_to_instagram_reels(video_url, description, cover_url=None):
    if not PAGE_ACCESS_TOKEN or not INSTAGRAM_ACCOUNT_ID or not PAGE_ID:
        logger.warning("⏭️ Skipping Instagram Reels (Missing Credentials)")
        return False
    
    # ANTI-SPAM: Remove raw URLs and replace with 'Link in Bio'
    safe_description = re.sub(r'https?://[^\s]+', '🔗 Link in Bio!', description)
    
    page_token = get_facebook_page_token(PAGE_ACCESS_TOKEN, PAGE_ID)
    logger.info(f"📤 Starting Instagram Reel upload with URL")
    
    container_url = f"https://graph.facebook.com/v19.0/{INSTAGRAM_ACCOUNT_ID}/media"
    container_payload = {"media_type": "REELS", "video_url": video_url, "caption": safe_description, "access_token": page_token}
    if cover_url:
        container_payload["cover_url"] = cover_url
    
    try:
        container_res = requests.post(container_url, data=container_payload, timeout=30).json()
        if "id" not in container_res:
            logger.error(f"Failed to create IG Media Container: {container_res}")
            return False
            
        creation_id = container_res["id"]
        logger.info(f"✅ Created IG container: {creation_id}")
        
        if not wait_for_ig_media_ready(creation_id, page_token):
            return False
            
        publish_url = f"https://graph.facebook.com/v19.0/{INSTAGRAM_ACCOUNT_ID}/media_publish"
        publish_payload = {"creation_id": creation_id, "access_token": page_token}
        publish_res = requests.post(publish_url, data=publish_payload, timeout=30).json()
        
        if "id" in publish_res:
            logger.info("✅ Successfully published to Instagram Reels!")
            return True
        else:
            logger.error(f"Failed to publish IG Reel: {publish_res}")
    except Exception as e:
        logger.error(f"IG Upload Exception: {e}")
    return False

@with_retry(max_retries=3)
def upload_to_instagram_story(video_url):
    if not PAGE_ACCESS_TOKEN or not INSTAGRAM_ACCOUNT_ID or not PAGE_ID: return False
    page_token = get_facebook_page_token(PAGE_ACCESS_TOKEN, PAGE_ID)
    logger.info("Posting Instagram Story...")
    url = f"https://graph.facebook.com/v19.0/{INSTAGRAM_ACCOUNT_ID}/media"
    payload = {"media_type": "STORIES", "video_url": video_url, "access_token": page_token}
    try:
        res = requests.post(url, data=payload).json()
        creation_id = res.get("id")
        if not creation_id:
            logger.error(f"❌ Failed to create IG story container: {res}")
            return False
        if not wait_for_ig_media_ready(creation_id, page_token):
            return False
        pub_url = f"https://graph.facebook.com/v19.0/{INSTAGRAM_ACCOUNT_ID}/media_publish"
        pub_res = requests.post(pub_url, data={"creation_id": creation_id, "access_token": page_token}).json()
        if "id" in pub_res:
            logger.info("✅ Instagram Story posted!")
            return True
        else:
            logger.error(f"❌ Failed to publish IG Story: {pub_res}")
    except Exception as e:
        logger.error(f"❌ Instagram Story failed: {e}")
    return False

@with_retry(max_retries=3)
def upload_to_youtube_shorts(video_path, description, seo_title=None, comment_question=None):
    if not YOUTUBE_CLIENT_ID or not YOUTUBE_CLIENT_SECRET or not YOUTUBE_REFRESH_TOKEN:
        logger.warning("⏭️ Skipping YouTube Shorts (Missing Credentials)")
        return False
        
    logger.info("📤 Starting YouTube Shorts upload...")
    try:
        # Step 1: Refresh Access Token
        token_url = "https://oauth2.googleapis.com/token"
        token_payload = {
            "client_id": YOUTUBE_CLIENT_ID,
            "client_secret": YOUTUBE_CLIENT_SECRET,
            "refresh_token": YOUTUBE_REFRESH_TOKEN,
            "grant_type": "refresh_token"
        }
        token_res = requests.post(token_url, data=token_payload, timeout=30).json()
        access_token = token_res.get("access_token")
        if not access_token:
            logger.error(f"Failed to refresh YouTube access token: {token_res}")
            return False
            
        # Step 2: Initialize Resumable Upload Session
        upload_init_url = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Length": str(os.path.getsize(video_path)),
            "X-Upload-Content-Type": "video/mp4"
        }
        
        # 🔍 MATCHED SEO TITLE: use video's actual topic title so viewers don't swipe away!
        import random as _rand
        final_title = (seo_title or "").strip()
        if not final_title:
            final_title = _rand.choice(SEO_TITLE_TEMPLATES)
        if "#shorts" not in final_title.lower():
            final_title = f"{final_title[:88]} #Shorts"
        if len(final_title) > 98:
            final_title = final_title[:95] + "..."

        # Build clean, advertiser-friendly YouTube description + Zerodha extra income link
        clean_body = description.split("#")[0].strip()
        full_description = f"""{clean_body}

🔔 Subscribe karo daily personal finance & money math Shorts ke liye!

══════════════════════════════
{CURRENT_CTA['yt_block']}
══════════════════════════════

{get_dynamic_hashtags()}"""

        metadata = {
            "snippet": {
                "title": final_title,
                "description": full_description,
                "categoryId": "27"  # Education
            },
            "status": {
                "privacyStatus": "public",
                "selfDeclaredMadeForKids": False
            }
        }
        
        init_res = requests.post(upload_init_url, headers=headers, json=metadata, timeout=30)
        if init_res.status_code != 200:
            logger.error(f"Failed to initialize YouTube upload: {init_res.status_code} - {init_res.text}")
            return False
            
        upload_url = init_res.headers.get("Location")
        if not upload_url:
            logger.error("No Location header returned from YouTube upload initialization.")
            return False
            
        # Step 3: Upload Video File
        file_size = os.path.getsize(video_path)
        put_headers = {
            "Content-Length": str(file_size),
            "Content-Type": "video/mp4"
        }
        
        with open(video_path, "rb") as f:
            put_res = requests.put(upload_url, headers=put_headers, data=f, timeout=180)
            
        if put_res.status_code in [200, 201]:
            video_data = put_res.json() if put_res.text else {}
            video_id = video_data.get("id", "")
            logger.info(f"✅ Successfully published to YouTube Shorts! Title: {final_title}")
            if video_id:
                youtube_pin_comment(video_id, access_token, comment_question)
            return True
        else:
            logger.error(f"YouTube file upload failed: {put_res.status_code} - {put_res.text}")
    except Exception as e:
        logger.error(f"YouTube Upload Exception: {e}")
    return False

def youtube_pin_comment(video_id, access_token, comment_question=None):
    """Posts a clean, topic-relevant engagement question comment on every YouTube upload."""
    import random as _rand
    comment_text = (comment_question or "").strip() or _rand.choice(PINNED_COMMENTS)
    
    try:
        comment_url = "https://www.googleapis.com/youtube/v3/commentThreads?part=snippet"
        comment_headers = {"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"}
        comment_body = {
            "snippet": {
                "videoId": video_id,
                "topLevelComment": {
                    "snippet": {"textOriginal": comment_text}
                }
            }
        }
        comment_res = requests.post(comment_url, headers=comment_headers, json=comment_body, timeout=30).json()
        comment_id = comment_res.get("id", "")
        if not comment_id:
            logger.warning(f"Could not post engagement comment: {comment_res}")
            return
        logger.info(f"💬 Posted engagement comment on video {video_id}: {comment_text[:60]}...")
    except Exception as e:
        logger.warning(f"Post engagement comment failed (non-critical): {e}")

def trigger_make_webhook(video_url, caption):
    webhook_url = os.environ.get("MAKE_WEBHOOK_URL")
    if not webhook_url:
        logger.warning("MAKE_WEBHOOK_URL not found in .env. Skipping Buffer Bridge distribution (X/Pinterest/LinkedIn).")
        return False
        
    logger.info("🌐 Triggering Make.com Webhook for Buffer Bridge (X, Pinterest, LinkedIn)...")
    
    # Generate a Twitter-safe caption (< 280 characters)
    # This strips all hashtags and truncates to 250 chars safely
    twitter_cap = caption.split("#")[0].strip()
    if not twitter_cap:
        import re
        twitter_cap = re.sub(r'#\w+', '', caption).strip()
    if not twitter_cap:
        twitter_cap = "Must watch! 🚀"
        
    if len(twitter_cap) > 250:
        twitter_cap = twitter_cap[:247] + "..."
        
    try:
        payload = {
            "video_url": video_url,
            "caption": caption,
            "twitter_caption": twitter_cap
        }
        res = requests.post(webhook_url, json=payload, timeout=60)
        if res.status_code in [200, 201, 202]:
            logger.info("✅ Successfully triggered Make.com Webhook!")
            return True
        else:
            logger.error(f"❌ Make.com Webhook failed with status {res.status_code}: {res.text}")
            return False
    except Exception as e:
        logger.error(f"❌ Make.com Webhook exception: {e}")
        return False


def distribute_to_all_platforms(video_path, description, cover_path=None, seo_title=None, comment_question=None):
    logger.info("🌐 Initiating Multi-Platform Distribution Pipeline (V38 Monetization-First)...")

    raw_description = description
    if "#" in description:
        idx = description.find("#")
        base_text = description[:idx].strip()
        tags_text = description[idx:].strip()
        social_description = f"{base_text}\n\n{CURRENT_CTA['social_clean']}\n\n{tags_text}"
        link_description = f"{base_text}\n\n{CURRENT_CTA['link_caption']}\n\n{tags_text}"
    else:
        social_description = f"{description}\n\n{CURRENT_CTA['social_clean']}"
        link_description = f"{description}\n\n{CURRENT_CTA['link_caption']}"

    logger.info(f"📝 Social Caption (IG/FB - Clean): {social_description}")
    logger.info(f"🔗 Zerodha Link Used (YT/TG/LI/PIN): {ZERODHA_LINK}")
    
    yt = upload_to_youtube_shorts(video_path, raw_description, seo_title=seo_title, comment_question=comment_question)
    time.sleep(5)
    
    fb = upload_to_facebook_reels(video_path, social_description)
    time.sleep(5)
    
    video_url = upload_to_temp_host(video_path)
    cover_url = upload_to_temp_host(cover_path) if cover_path and os.path.exists(cover_path) else None
    ig, ig_story, fb_story = False, False, False
    li, pin = False, False
    
    # Direct API integrations for LinkedIn and Pinterest (always pass local video_path!)
    li = upload_to_linkedin(video_path, link_description)
    if not li and "linkedin" not in PLATFORM_NOTES:
        PLATFORM_NOTES["linkedin"] = "Check LINKEDIN_ACCESS_TOKEN (401/expired)"
    time.sleep(5)

    pin = upload_to_pinterest(video_path, link_description, link_url=ZERODHA_LINK, title=seo_title)
    if not pin and "pinterest" not in PLATFORM_NOTES:
        PLATFORM_NOTES["pinterest"] = "Check PINTEREST_ACCESS_TOKEN / PINTEREST_BOARD_ID"
    time.sleep(5)
    
    if video_url:
        ig = upload_to_instagram_reels(video_url, social_description, cover_url)
        time.sleep(5)
        ig_story = upload_to_instagram_story(video_url)
        time.sleep(5)
    else:
        PLATFORM_NOTES["instagram"] = "Temp host upload failed"
        logger.error("❌ Skipping Instagram Reels/Stories because public video URL generation failed.")

    # Do NOT hammer Facebook Story if Facebook Reels already returned Code 368 restriction
    if PLATFORM_NOTES.get("facebook", "").startswith("Meta Code 368"):
        logger.warning("⏸️ Skipping Facebook Story because Facebook account has temporary Code 368 cooldown.")
    else:
        fb_story = upload_to_facebook_story(video_path)
        time.sleep(5)
        
    # Send to Telegram Channel (always runs, doesn't need public URL)
    tg_channel = upload_to_telegram_channel(video_path, link_description)
    
    logger.info("🚀 Distribution Complete!")

    def fmt_status(ok, key=None):
        if ok:
            return "✅"
        note = PLATFORM_NOTES.get(key, "") if key else ""
        return f"❌ ({note})" if note else "❌"
    
    status_msg = f"""
✅ <b>V38 Monetization Factory Complete</b>
<i>Core Goal: Organic Views, Shares & Ad Monetization + Zerodha Extra Income.</i>

<b>Primary Channels:</b>
🟥 YouTube Shorts: {fmt_status(yt)}
🟦 Facebook Reels: {fmt_status(fb, 'facebook')}
🟪 Instagram Reels: {fmt_status(ig, 'instagram')}
✈️ Telegram Channel: {fmt_status(tg_channel)}

<b>Secondary Channels:</b>
📘 Facebook Story: {fmt_status(fb_story, 'facebook')}
📸 Instagram Story: {fmt_status(ig_story, 'instagram')}
💼 LinkedIn Profile: {fmt_status(li, 'linkedin')}
📌 Pinterest Board: {fmt_status(pin, 'pinterest')}

<b>Zerodha Link:</b> {__import__('html').escape(ZERODHA_LINK)}

<b>Caption Used:</b>
{__import__('html').escape(social_description)}
"""
    send_telegram_alert(status_msg)
    
    # Send a second, completely isolated message just for easy copy-pasting
    copy_paste_text = raw_description.split("#")[0].strip() + "\n\n" + get_dynamic_hashtags()
    send_telegram_alert(copy_paste_text)
    
    # Send the actual MP4 file so the user can easily share it manually if any platform was restricted
    send_telegram_video(video_path, "📱 Finalized V38 MP4 ready!")
    
    return {
        "facebook": fb,
        "instagram": ig,
        "youtube": yt,
        "fb_story": fb_story,
        "ig_story": ig_story,
        "linkedin": li,
        "pinterest": pin
    }

if __name__ == "__main__":
    video_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "FINAL_V35_HD.mp4"))
    json_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "remotion-studio", "public", "v32_script.json"))
    
    if not os.path.exists(video_path):
        logger.error(f"Rendered video not found at {video_path}")
        raise FileNotFoundError(f"Video file missing: {video_path}")
        
    caption = "Chhoti daily habits bada difference banati hain. #WealthMindset #PersonalFinance #SIP #MoneyTips #Shorts"
    seo_title = None
    comment_question = None
    if os.path.exists(json_path):
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                script_obj = data.get("script", {})
                caption = script_obj.get("caption", caption)
                seo_title = script_obj.get("seo_title")
                comment_question = script_obj.get("comment_question")
        except Exception as e:
            logger.error(f"Failed to read metadata from JSON: {e}")
            
    cover_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "cover.jpg"))
    distribute_to_all_platforms(video_path, caption, cover_path, seo_title=seo_title, comment_question=comment_question)
