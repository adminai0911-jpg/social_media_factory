import os
import requests
import json
import logging
import time
from dotenv import load_dotenv
from google import genai

logging.basicConfig(level=logging.INFO, format='%(asctime)s - OMNI_ENGAGEMENT_BOT - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

load_dotenv()

# Configuration
YOUTUBE_CLIENT_ID = os.environ.get("YOUTUBE_CLIENT_ID")
YOUTUBE_CLIENT_SECRET = os.environ.get("YOUTUBE_CLIENT_SECRET")
YOUTUBE_REFRESH_TOKEN = os.environ.get("YOUTUBE_REFRESH_TOKEN")

FB_PAGE_ID = os.environ.get("FACEBOOK_PAGE_ID")
IG_ACCOUNT_ID = os.environ.get("INSTAGRAM_ACCOUNT_ID")
META_ACCESS_TOKEN = os.environ.get("FACEBOOK_PAGE_ACCESS_TOKEN") or os.environ.get("META_USER_ACCESS_TOKEN")

GEMINI_KEY = (
    os.environ.get("GEMINI_API_KEY")
    or os.environ.get("GEMINI_API_KEY_1")
    or os.environ.get("GEMINI_API_KEY_2")
)

def get_fb_page_token():
    if not META_ACCESS_TOKEN or not FB_PAGE_ID:
        return META_ACCESS_TOKEN
    try:
        res = requests.get(
            f"https://graph.facebook.com/v19.0/{FB_PAGE_ID}",
            params={"fields": "access_token", "access_token": META_ACCESS_TOKEN},
            timeout=10
        ).json()
        return res.get("access_token", META_ACCESS_TOKEN)
    except Exception:
        return META_ACCESS_TOKEN

def generate_reply(comment_text, platform):
    try:
        client = genai.Client(api_key=GEMINI_KEY)
        prompt = f'''
        You are a helpful, friendly Indian personal finance creator ("Wealth Matrix AI").
        A viewer left this comment on your {platform} short video:
        "{comment_text}"
        
        Write a short, warm, human reply (under 140 characters) in the same language (Hinglish or English) as the comment.
        End with a light follow-up question to spark conversation.
        NEVER spam links or promotions. ONLY mention "Zerodha" as an option if they specifically ask which app/broker to use for investing.
        '''
        response = client.models.generate_content(model='gemini-2.5-flash', contents=prompt)
        return response.text.strip()
    except Exception as e:
        logger.error(f"Gemini reply generation failed: {e}")
        return "Thank you! 🙏 Aap abhi kaunsa money rule follow kar rahe ho?"

# ==========================================
# YOUTUBE (scan latest 5 Shorts)
# ==========================================
def get_yt_access_token():
    res = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": YOUTUBE_CLIENT_ID,
        "client_secret": YOUTUBE_CLIENT_SECRET,
        "refresh_token": YOUTUBE_REFRESH_TOKEN,
        "grant_type": "refresh_token"
    }, timeout=10).json()
    return res.get("access_token")

def run_youtube_bot():
    if not all([YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN]):
        logger.warning("Missing YouTube credentials. Skipping YT.")
        return
    access_token = get_yt_access_token()
    if not access_token: return
    headers = {"Authorization": f"Bearer {access_token}", "Accept": "application/json"}
    
    channel_res = requests.get("https://www.googleapis.com/youtube/v3/channels?part=contentDetails,id&mine=true", headers=headers, timeout=10).json()
    if not channel_res.get("items"): return
    channel_id = channel_res["items"][0]["id"]
    uploads_list_id = channel_res["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    
    playlist_res = requests.get(f"https://www.googleapis.com/youtube/v3/playlistItems?part=snippet&playlistId={uploads_list_id}&maxResults=5", headers=headers, timeout=10).json()
    if not playlist_res.get("items"): return

    replied_count = 0
    for v_item in playlist_res["items"]:
        if replied_count >= 5: break
        video_id = v_item["snippet"]["resourceId"]["videoId"]
        comments_url = f"https://www.googleapis.com/youtube/v3/commentThreads?part=snippet,replies&videoId={video_id}&maxResults=20"
        comments_res = requests.get(comments_url, headers=headers, timeout=10).json()
        if "items" not in comments_res: continue
            
        for item in comments_res["items"]:
            if replied_count >= 5: break
            top_comment = item["snippet"]["topLevelComment"]["snippet"]
            comment_id = item["snippet"]["topLevelComment"]["id"]
            author_channel_id = top_comment.get("authorChannelId", {}).get("value", "")
            comment_text = top_comment.get("textOriginal", "")
            if author_channel_id == channel_id: continue
                
            already_replied = False
            if item["snippet"]["totalReplyCount"] > 0 and "replies" in item:
                for reply in item["replies"]["comments"]:
                    if reply["snippet"].get("authorChannelId", {}).get("value", "") == channel_id:
                        already_replied = True
                        break
            if already_replied: continue
                
            reply_text = generate_reply(comment_text, "YouTube Shorts")
            reply_payload = {"snippet": {"parentId": comment_id, "textOriginal": reply_text}}
            post_url = "https://www.googleapis.com/youtube/v3/comments?part=snippet"
            post_res = requests.post(post_url, headers=headers, json=reply_payload, timeout=10)
            if post_res.status_code in [200, 201]:
                logger.info(f"✅ YT Reply posted to '{comment_text[:25]}'")
                replied_count += 1
                time.sleep(2)

# ==========================================
# FACEBOOK (scan latest 5 posts, handle Code 368 safely)
# ==========================================
def run_facebook_bot():
    if not all([FB_PAGE_ID, META_ACCESS_TOKEN]):
        logger.warning("Missing Facebook credentials. Skipping FB.")
        return
    page_token = get_fb_page_token()
    url = f"https://graph.facebook.com/v19.0/{FB_PAGE_ID}/published_posts?fields=id,comments{{id,message,from,comments}}&limit=5&access_token={page_token}"
    res = requests.get(url, timeout=10).json()
    if "data" not in res or not res["data"]: return
    
    replied_count = 0
    for post in res["data"]:
        if replied_count >= 3: break
        comments = post.get("comments", {}).get("data", [])
        for comment in comments:
            if replied_count >= 3: break
            if comment.get("from", {}).get("id") == FB_PAGE_ID: continue
            
            already_replied = False
            if "comments" in comment:
                for sub in comment["comments"]["data"]:
                    if sub.get("from", {}).get("id") == FB_PAGE_ID:
                        already_replied = True
                        break
            if already_replied: continue
            
            reply_text = generate_reply(comment.get("message", ""), "Facebook Reels")
            post_url = f"https://graph.facebook.com/v19.0/{comment['id']}/comments"
            post_res = requests.post(post_url, data={"message": reply_text, "access_token": page_token}, timeout=10)
            if post_res.status_code == 200:
                logger.info(f"✅ FB Reply posted to '{comment.get('message', '')[:25]}'")
                replied_count += 1
                time.sleep(2)
            else:
                err_code = post_res.json().get("error", {}).get("code")
                if err_code == 368:
                    logger.warning("⏸️ Facebook temporarily restricted (Code 368). Stopping FB replies.")
                    return

# ==========================================
# INSTAGRAM (scan latest 5 Reels)
# ==========================================
def run_instagram_bot():
    if not all([IG_ACCOUNT_ID, META_ACCESS_TOKEN]):
        logger.warning("Missing Instagram credentials. Skipping IG.")
        return
    url = f"https://graph.facebook.com/v19.0/{IG_ACCOUNT_ID}/media?fields=id,comments{{id,text,username,replies}}&limit=5&access_token={META_ACCESS_TOKEN}"
    res = requests.get(url, timeout=10).json()
    if "data" not in res or not res["data"]: return
    
    replied_count = 0
    for media in res["data"]:
        if replied_count >= 5: break
        comments = media.get("comments", {}).get("data", [])
        for comment in comments:
            if replied_count >= 5: break
            already_replied = False
            if "replies" in comment and len(comment["replies"]["data"]) > 0:
                already_replied = True
            if already_replied: continue
            
            reply_text = generate_reply(comment.get("text", ""), "Instagram Reels")
            post_url = f"https://graph.facebook.com/v19.0/{comment['id']}/replies"
            post_res = requests.post(post_url, data={"message": reply_text, "access_token": META_ACCESS_TOKEN}, timeout=10)
            if post_res.status_code == 200:
                logger.info(f"✅ IG Reply posted to '{comment.get('text', '')[:25]}'")
                replied_count += 1
                time.sleep(2)

if __name__ == "__main__":
    logger.info("Starting OMNI-CHANNEL Engagement Bot...")
    if not GEMINI_KEY:
        logger.error("Missing GEMINI_API_KEY. Exiting.")
        exit(1)
        
    try:
        run_youtube_bot()
    except Exception as e: logger.error(f"YT error: {e}")
    
    try:
        run_facebook_bot()
    except Exception as e: logger.error(f"FB error: {e}")
    
    try:
        run_instagram_bot()
    except Exception as e: logger.error(f"IG error: {e}")
    
    logger.info("Engagement Bot run complete.")
