import os
import requests
import json
import logging
import time
import urllib.parse

logger = logging.getLogger("LinkedInUploader")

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

@with_retry(max_retries=3)
def upload_to_linkedin(video_path, caption):
    """
    Uploads a video to LinkedIn using the REST Videos + Posts API.
    Requires LINKEDIN_ACCESS_TOKEN and LINKEDIN_AUTHOR_URN.
    """
    access_token = os.environ.get("LINKEDIN_ACCESS_TOKEN", "").strip()
    author_urn = os.environ.get("LINKEDIN_AUTHOR_URN", "").strip()
    
    if not access_token or not author_urn:
        logger.error("Missing LINKEDIN_ACCESS_TOKEN or LINKEDIN_AUTHOR_URN")
        return False
        
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "X-Restli-Protocol-Version": "2.0.0",
        "LinkedIn-Version": "202606"
    }
    
    # 1. Initialize Upload
    logger.info("Initializing LinkedIn video upload...")
    init_url = "https://api.linkedin.com/rest/videos?action=initializeUpload"
    init_payload = {
        "initializeUploadRequest": {
            "owner": author_urn,
            "fileSizeBytes": os.path.getsize(video_path),
            "uploadCaptions": False,
            "uploadThumbnail": False
        }
    }
    
    res = requests.post(init_url, headers=headers, json=init_payload, timeout=20)
    if res.status_code == 401:
        logger.error(f"❌ LinkedIn token expired (401). Update LINKEDIN_ACCESS_TOKEN in GitHub Secrets: {res.text}")
        return False
    if res.status_code != 200:
        logger.error(f"Failed to initialize LinkedIn upload: {res.status_code} {res.text}")
        return False
        
    data = res.json()
    value = data.get("value", {})
    video_urn = value["video"]
    upload_token = value.get("uploadToken", "")
    
    # 2. Upload Video Chunks & collect ETags
    logger.info(f"Uploading video to LinkedIn ({video_urn})...")
    with open(video_path, "rb") as f:
        video_data = f.read()
        
    uploaded_part_ids = []
    for instruction in value.get("uploadInstructions", []):
        upload_url = instruction["uploadUrl"]
        first_byte = instruction["firstByte"]
        last_byte = instruction["lastByte"]
        chunk = video_data[first_byte:last_byte + 1]
        
        upload_headers = {
            "Content-Type": "application/octet-stream",
            "Content-Length": str(len(chunk))
        }
        upload_res = requests.put(upload_url, headers=upload_headers, data=chunk, timeout=300)
        if upload_res.status_code not in (200, 201):
            logger.error(f"Failed to upload video chunk to LinkedIn: {upload_res.status_code} {upload_res.text}")
            return False
        etag = upload_res.headers.get("ETag") or upload_res.headers.get("etag")
        if etag:
            uploaded_part_ids.append(etag.strip('"'))
            
    # 2b. Finalize Upload (REQUIRED by LinkedIn REST Videos API)
    logger.info("Finalizing LinkedIn video upload...")
    finalize_url = "https://api.linkedin.com/rest/videos?action=finalizeUpload"
    finalize_payload = {
        "finalizeUploadRequest": {
            "video": video_urn,
            "uploadToken": upload_token,
            "uploadedPartIds": uploaded_part_ids
        }
    }
    fin_res = requests.post(finalize_url, headers=headers, json=finalize_payload, timeout=20)
    if fin_res.status_code not in (200, 201):
        logger.error(f"Failed to finalize LinkedIn video upload: {fin_res.status_code} {fin_res.text}")
        return False

    # Wait briefly for LinkedIn video processing
    encoded_urn = urllib.parse.quote(video_urn, safe="")
    for _ in range(8):
        time.sleep(5)
        try:
            st_res = requests.get(f"https://api.linkedin.com/rest/videos/{encoded_urn}", headers=headers, timeout=15)
            if st_res.status_code == 200 and st_res.json().get("status") == "AVAILABLE":
                break
        except Exception:
            pass
    
    # 3. Create Post
    post_url = "https://api.linkedin.com/rest/posts"
    post_payload = {
        "author": author_urn,
        "commentary": caption,
        "visibility": "PUBLIC",
        "distribution": {
            "feedDistribution": "MAIN_FEED",
            "targetEntities": [],
            "thirdPartyDistributionChannels": []
        },
        "content": {
            "media": {
                "id": video_urn
            }
        },
        "lifecycleState": "PUBLISHED",
        "isReshareDisabledByAuthor": False
    }
    
    post_res = requests.post(post_url, headers=headers, json=post_payload, timeout=20)
    if post_res.status_code == 201:
        post_id = post_res.headers.get("x-linkedin-id", "Unknown")
        logger.info(f"✅ Successfully posted to LinkedIn! Post ID: {post_id}")
        return True
    else:
        logger.error(f"❌ Failed to create LinkedIn post: {post_res.status_code} {post_res.text}")
        return False
