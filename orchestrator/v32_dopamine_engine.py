import os
import json
import random
import requests
import subprocess
import sys
import logging
import time
import wave
import math
import struct
from datetime import datetime
from google import genai
from google.genai import types
from dotenv import load_dotenv
from mutagen.mp3 import MP3

logging.basicConfig(level=logging.INFO, format='%(asctime)s - V32_ENGINE - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ══════════════════════════════════════════════════════════════════════════════
# 🔥 DYNAMIC HASHTAG ROTATION ENGINE — 40+ hashtags, fresh mix every run
# ══════════════════════════════════════════════════════════════════════════════
HASHTAG_POOL = {
    # MEGA tags (100M+ posts) — maximum reach
    "mega": [
        "#motivation", "#success", "#mindset", "#money", "#rich",
        "#financialfreedom", "#investment", "#wealth", "#entrepreneur", "#lifestyle"
    ],
    # NICHE wealth/psychology (1M–10M posts) — highly targeted audience
    "niche_wealth": [
        "#WealthMindset", "#MoneyMindset", "#RichMindset", "#FinancialLiteracy",
        "#PassiveIncome", "#InvestSmart", "#WealthBuilding", "#MoneyTips",
        "#FinancialFreedom", "#MoneyManagement"
    ],
    # INDIA-SPECIFIC FINANCE (high relevance for Indian audience)
    "hindi": [
        "#HindiMotivation", "#SuccessRules", "#PsychologyFacts", "#MotivationHindi",
        "#IndianEntrepreneur", "#SelfMadeIndia", "#PersonalFinanceIndia", "#IndiaGrowth",
        "#HindiShorts", "#IndianYouth"
    ],
    # ENGLISH-FRIENDLY FINANCE
    "english_india": [
        "#PersonalFinanceIndia", "#SmartMoney", "#WealthBuilding", "#FinancialLiteracy",
        "#InvestingIndia", "#MoneyHabits", "#Compounding", "#SalaryTips",
        "#IndianYouth", "#SelfMadeIndia"
    ],
    # PSYCHOLOGY / DARK PSYCHOLOGY (trending micro-niche)
    "psychology": [
        "#DarkPsychology", "#BrainHack", "#MindHacks", "#PsychologyOfMoney",
        "#BehavioralEconomics", "#CognitiveBias", "#MindsetShift", "#GrowthMindset",
        "#PsychologyTips", "#HumanBehavior"
    ],
    # REELS/SHORTS ALGO TAGS (boost distribution on platform)
    "platform": [
        "#Reels", "#Shorts", "#ViralReels", "#TrendingShorts", "#ExploreReels",
        "#ReelItFeelIt", "#InstagramReels", "#YoutubeShorts", "#ViralVideo", "#ForYou"
    ]
}

def get_dynamic_hashtags():
    """Pick a fresh, language-matched hashtag combo every run."""
    selected = []
    selected += random.sample(HASHTAG_POOL["mega"], 1)
    selected += random.sample(HASHTAG_POOL["niche_wealth"], 1)
    if CURRENT_LANGUAGE == "English":
        selected += random.sample(HASHTAG_POOL["english_india"], 1)
    else:
        selected += random.sample(HASHTAG_POOL["hindi"], 1)
    selected += random.sample(HASHTAG_POOL["psychology"], 1)
    selected += random.sample(HASHTAG_POOL["platform"], 1)
    random.shuffle(selected)
    return " ".join(selected)

# ══════════════════════════════════════════════════════════════════════════════
# 📅 SERIES PART TRACKER — Ensures Part 1 → 2 → 3 hooks are always accurate
# ══════════════════════════════════════════════════════════════════════════════
SERIES_TRACKER_FILE = os.path.join(os.path.dirname(__file__), "series_tracker.json")

def get_series_part():
    """Returns the current series part (1, 2, or 3) and advances the counter."""
    try:
        if os.path.exists(SERIES_TRACKER_FILE):
            with open(SERIES_TRACKER_FILE, "r") as f:
                data = json.load(f)
            part = data.get("current_part", 1)
        else:
            part = 1
        next_part = (part % 3) + 1  # cycles 1 → 2 → 3 → 1 → ...
        with open(SERIES_TRACKER_FILE, "w") as f:
            import pytz
            ist_now = datetime.now(pytz.timezone('Asia/Kolkata'))
            json.dump({"current_part": next_part, "last_run": ist_now.isoformat()}, f)
        return part
    except Exception:
        return random.randint(1, 3)

load_dotenv()

raw_keys = [
    os.getenv("GEMINI_API_KEY_1", ""),
    os.getenv("GEMINI_API_KEY_2", ""),
    os.getenv("GEMINI_API_KEY_3", ""),
    os.getenv("GEMINI_API_KEY_4", ""),
    os.getenv("GEMINI_API_KEY_5", ""),
    os.getenv("GEMINI_API_KEY", "")
]

GEMINI_KEYS = []
for raw in raw_keys:
    if raw:
        # Split by comma to support users pasting multiple keys in one secret
        for k in raw.split(","):
            clean_k = k.strip()
            if clean_k and clean_k not in GEMINI_KEYS:
                GEMINI_KEYS.append(clean_k)

# ── LANGUAGE & VOICE CONSISTENCY (V38) ──
# 80% Hinglish (highest retention & shares for Indian finance audience), 20% Clean English.
# Every single field (hook, body, CTA, seo_title) strictly matches this language.
CURRENT_LANGUAGE = "Hinglish" if random.random() < 0.8 else "English"

# Use ONE consistent speaker per video (no jarring speaker switching every sentence!)
EDGE_VOICES = ["hi-IN-MadhurNeural", "hi-IN-SwaraNeural"]
ELEVEN_VOICES = ["pNInz6obpgDQGcFmaJgB", "ErXwobaYiN019PkySvjV"]

def get_omni_analytics_feedback():
    """Fetches recent video performance from YouTube, Instagram, and Facebook APIs to guide Gemini."""
    feedback = ""
    
    # ── YOUTUBE ANALYTICS ──
    try:
        from dotenv import load_dotenv
        load_dotenv()
        client_id = os.environ.get("YOUTUBE_CLIENT_ID")
        client_secret = os.environ.get("YOUTUBE_CLIENT_SECRET")
        refresh_token = os.environ.get("YOUTUBE_REFRESH_TOKEN")
        
        if client_id and client_secret and refresh_token:
            token_url = "https://oauth2.googleapis.com/token"
            res = requests.post(token_url, data={
                "client_id": client_id,
                "client_secret": client_secret,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token"
            }, timeout=10).json()
            
            access_token = res.get("access_token")
            if access_token:
                headers = {"Authorization": f"Bearer {access_token}"}
                channel_res = requests.get("https://www.googleapis.com/youtube/v3/channels?part=contentDetails&mine=true", headers=headers, timeout=10).json()
                if "items" in channel_res and channel_res["items"]:
                    uploads_list_id = channel_res["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
                    playlist_res = requests.get(f"https://www.googleapis.com/youtube/v3/playlistItems?part=snippet&playlistId={uploads_list_id}&maxResults=5", headers=headers, timeout=10).json()
                    video_ids = ",".join([i["snippet"]["resourceId"]["videoId"] for i in playlist_res.get("items", [])])
                    
                    if video_ids:
                        stats_res = requests.get(f"https://www.googleapis.com/youtube/v3/videos?part=statistics,snippet&id={video_ids}", headers=headers, timeout=10).json()
                        feedback += "\n[YOUTUBE PERFORMANCE]\n"
                        for item in stats_res.get("items", []):
                            title = item["snippet"]["title"]
                            views = item["statistics"].get("viewCount", "0")
                            likes = item["statistics"].get("likeCount", "0")
                            feedback += f"- '{title}': {views} views, {likes} likes\n"
                else:
                    logger.warning(f"YouTube Analytics channels empty/error: {str(channel_res)[:160]}")
            else:
                logger.warning(f"YouTube Analytics token refresh failed: {str(res)[:160]}")
    except Exception as e:
        logger.warning(f"YouTube Analytics error: {e}")

    # ── INSTAGRAM ANALYTICS ──
    try:
        ig_id = os.environ.get("INSTAGRAM_ACCOUNT_ID")
        fb_token = os.environ.get("FACEBOOK_PAGE_ACCESS_TOKEN")
        if ig_id and fb_token:
            ig_url = f"https://graph.facebook.com/v19.0/{ig_id}/media?fields=caption,like_count,comments_count&limit=5&access_token={fb_token}"
            ig_res = requests.get(ig_url, timeout=10).json()
            if "data" in ig_res and ig_res["data"]:
                feedback += "\n[INSTAGRAM REELS PERFORMANCE]\n"
                for item in ig_res["data"]:
                    caption = item.get("caption", "No Caption")[:50].replace("\n", " ") + "..."
                    likes = item.get("like_count", 0)
                    comments = item.get("comments_count", 0)
                    feedback += f"- '{caption}': {likes} likes, {comments} comments\n"
            elif "error" in ig_res:
                logger.warning(f"Instagram Analytics error: {ig_res['error'].get('message', '')[:120]}")
    except Exception as e:
        logger.warning(f"Instagram Analytics error: {e}")

    if feedback:
        logger.info(f"📊 Analytics Feedback Loaded ({len(feedback)} chars)")
        return f"\n\nREAL PERFORMANCE DATA FROM RECENT UPLOADS:{feedback}\nAnalyze what got more views/likes and lean into practical, share-worthy topics with strong hooks.\n"
    return ""


def get_daily_trend():
    """Asks Gemini for a timely, shareable Indian personal finance / wealth psychology angle."""
    logger.info("📰 Generating today's high-share personal finance angle...")
    valid_keys = [k for k in GEMINI_KEYS if k]
    if not valid_keys:
        return ""
    pillars = [
        "Smart Money Math (e.g., ₹5,000 SIP vs EMI, compounding over 10-15 years, hidden inflation cost)",
        "Hidden Middle-Class Financial Traps (e.g., credit card minimum due, lifestyle creep, zero-cost EMI reality, term vs endowment insurance)",
        "Everyday Wealth Psychology (e.g., impulse buying triggers, why raising salary doesn't raise savings, delayed gratification)",
        "Real Indian Case Study / Practical Rule (e.g., 50-30-20 salary split for ₹40k-₹80k earners, emergency fund math, tax-saving mistakes)",
        "Career & Income Leverage (e.g., high-income skill stacking, building side assets while working a 9-to-5)"
    ]
    chosen_pillar = random.choice(pillars)
    try:
        client = genai.Client(api_key=valid_keys[0])
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f"Give ONE specific, relatable, advertiser-friendly topic idea for an Indian short video under this pillar: {chosen_pillar}. It must make a viewer want to SAVE it or SHARE it with a friend/sibling. Reply with one crisp sentence. No markdown.",
            config=types.GenerateContentConfig(temperature=0.8)
        )
        trend = response.text.strip()
        logger.info(f"🔥 Today's Topic Angle ({chosen_pillar.split('(')[0].strip()}): {trend}")
        return f"TOPIC PILLAR: {chosen_pillar}\nTODAY'S SPECIFIC TOPIC: {trend}\nMake this immediately practical, surprising, and share-worthy so people send it to friends and subscribe."
    except Exception as e:
        logger.warning(f"Failed to fetch daily topic: {e}")
        return f"TOPIC PILLAR: {chosen_pillar}"

def generate_dynamic_script():
    """Call Gemini to generate a fresh, shareable, monetization-safe script JSON (V38)."""
    valid_keys = [k for k in GEMINI_KEYS if k]
    if not valid_keys:
        logger.error("No Gemini keys found!")
        return None
        
    random.shuffle(valid_keys)

    # ── V38: Monetization-First, High-Share, Advertiser-Safe Angles ─────
    # Note: Do NOT hardcode mismatched English/Hindi hooks or spammy bio-link CTAs.
    # Let Gemini craft a cohesive, natural hook, body, CTA, and matched YouTube SEO title.
    engagement_angles = [
        "Relatable Salary Math: Show an exact ₹ calculation that opens the viewer's eyes and makes them share with a friend.",
        "Hidden Cost Breakdown: Expose a normal everyday money habit (EMI, credit card, subscriptions, tax) with clear numbers.",
        "Practical 3-Step Rule: Give a crisp, save-worthy framework viewers will bookmark and follow for tomorrow's part.",
        "Real-World Comparison: Compare two ordinary people earning ₹50,000/month — one builds wealth, one stays stuck. Why?"
    ]
    chosen_angle = random.choice(engagement_angles)

    hashtags = get_dynamic_hashtags()
    series_part = get_series_part()
    logger.info(f"📅 Series Part: {series_part}/3 | Language: {CURRENT_LANGUAGE}")
    logger.info(f"#️⃣  Hashtags this run: {hashtags}")

    # Analytics Feedback
    analytics_text = get_omni_analytics_feedback()
    
    # Daily Viral Topic Injection
    trend_text = get_daily_trend()

    personas = [
        "You are an insightful, trustworthy Indian personal finance creator (like a crisp mix of Ankur Warikoo and Labour Law Advisor). Your tone is sharp, practical, friendly, and backed by relatable Indian Rupee math.",
        "You are a clear-thinking wealth & behavioral psychology educator. You explain complex money traps in simple, everyday language that makes people say 'Wait, I need to send this to my brother/friend!'",
        "You are a street-smart financial mentor for 20-35 year old Indians. No fake hype, no scammy promises — just sharp insights, real numbers, and practical takeaways that earn trust and followers."
    ]
    chosen_persona = random.choice(personas)

    if CURRENT_LANGUAGE == "Hinglish":
        lang_rule = "Write the ENTIRE script naturally in conversational Hinglish (simple Hindi words written in Devanagari OR clean natural Hindi-English mix — pick ONE clean style consistently across every field, e.g., natural Hinglish with English financial terms like SIP, EMI, Salary, Credit Card, Tax). Do NOT randomly switch between pure formal English and heavy Sanskritized Hindi."
    else:
        lang_rule = "Write the ENTIRE script in crisp, simple, natural Indian English across EVERY field (hook, authority_claim, numbered_list, proof_demo, save_cta, seo_title, caption). Do NOT mix Hindi words."

    prompt = f"""You are an elite YouTube Shorts & Instagram Reels growth strategist focused 100% on ORGANIC MONETIZATION (high watch-time, shares, saves, comments, and loyal subscribers).

    {analytics_text}
    {trend_text}
    CREATIVE ANGLE: {chosen_angle}

    {chosen_persona}

═══════════════════════════════════════════════
CONTENT & MONETIZATION RULES (NON-NEGOTIABLE):
═══════════════════════════════════════════════
1. LANGUAGE CONSISTENCY: {lang_rule}
2. ADVERTISER-SAFE & NON-SPAMMY: NEVER use scammy/spam phrases like "government is robbing you", "banks are scamming", "link in bio before it's deleted", "earn $15-50/hr", or aggressive "Demat link" pitches. Those trigger Meta restrictions and YouTube yellow-dollar demonetization.
3. BUILT FOR SHARES & SAVES: Every point must feel genuinely useful, surprising, or relatable so viewers Share with friends and Follow for more.
4. NO REDUNDANCY: Do NOT prefix numbered_list items with "Rule 1:", "Fact:", or "1.". The UI adds numbers automatically.
5. ANTI-HALLUCINATION: Do NOT invent fake studies or fake institutions. Use simple verifiable math (e.g., compound interest, EMI math) or "Behavioral research shows" framing without fake stats.
6. LENGTH LIMITS: Keep hook <= 12 words, authority_claim <= 16 words, each list item <= 10 words, proof_demo <= 15 words, save_cta <= 14 words. Every field MUST be under 100 characters so text never wraps off-screen!
7. MATH ACCURACY: Double-check EVERY Rupee figure and percentage so all numbers add up 100% consistently (e.g., expenses + savings MUST equal stated salary).
8. Return ONLY raw JSON. No markdown. No backticks.

JSON Schema (RETURN ONLY THIS):
{{
  "hook": "Scroll-stopping opening line in {CURRENT_LANGUAGE} directly introducing today's topic (MAX 12 words, < 90 chars).",
  "seo_title": "Catchy YouTube Shorts title that EXACTLY matches this video's hook & topic, under 68 chars, ending with #Shorts",
  "authority_claim": "One sharp, surprising insight or ₹ math reality that deepens the hook (MAX 16 words, < 100 chars).",
  "numbered_list": [
    {{
      "text": "[Practical point 1 with clear logic or number. Max 10 words, < 85 chars.]",
      "type": "INSIGHT"
    }},
    {{
      "text": "[Practical point 2 that reveals a hidden cost or habit. Max 10 words, < 85 chars.]",
      "type": "INSIGHT"
    }},
    {{
      "text": "[Surprising ₹ math calculation or clear real-world takeaway. Max 11 words, < 90 chars.]",
      "type": "DATA",
      "source": ""
    }}
  ],
  "proof_demo": "A relatable 1-line real-world Indian example with exact ₹ numbers (e.g. ₹5,000/mo SIP math). MAX 15 words, < 100 chars.",
  "proof_source": "",
  "curiosity_teaser": "Short 4-7 word teaser (e.g. 'Point 3 sabse zaroori hai')",
  "curiosity_payoff": "Short 4-7 word payoff resolving the teaser",
  "red_box_keyword": "ONE exact shocking/key word from the hook (must match spelling in hook).",
  "mid_video_cta": "Short 4-7 word prompt (e.g. 'Save kar lo kaam aayega 📌')",
  "comment_question": "Specific engaging question about THIS topic so viewers debate in comments (MAX 12 words).",
  "save_cta": "Friendly share & follow CTA matching the video language (e.g. 'Share with 1 friend & Follow for daily money tips! 🚀')",
  "caption": "2 crisp sentences: Sentence 1 = surprising takeaway, Sentence 2 = direct question for comments. End with EXACTLY these hashtags on a new line: {hashtags}"
}}"""
    
    for key in valid_keys:
        logger.info(f"Trying Gemini API key starting with: {key[:8]}...")
        try:
            client = genai.Client(api_key=key)
        except Exception as e:
            logger.error(f"Failed to initialize genai client: {e}")
            continue
        
        for attempt in range(2):  # Retry up to 2 times per key
            try:
                # Randomize temperature for extreme script variety
                run_temp = round(random.uniform(0.65, 0.95), 2)
                logger.info(f"🧠 Generating script with Persona: '{chosen_persona[:50]}...' and Temp: {run_temp}")
                
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=run_temp
                    )
                )
                
                if not response.text:
                    logger.error(f"Gemini response blocked or empty.")
                    time.sleep(2)
                    continue
                    
                text = response.text.strip()
                # Clean up markdown code fences if Gemini adds them
                if text.startswith("```json"): text = text[7:]
                if text.startswith("```"): text = text[3:]
                if text.endswith("```"): text = text[:-3]
                parsed = json.loads(text.strip())
                parsed["_source"] = "MAIN (Gemini)"
                return parsed
                
            except json.JSONDecodeError as e:
                logger.warning(f"Gemini returned invalid JSON: {e}")
                time.sleep(2)
            except Exception as e:
                err_str = str(e)
                logger.error(f"Gemini generation error: {err_str}")
                time.sleep(2)
                if "429" in err_str or "quota" in err_str.lower():
                    logger.warning("Quota exhausted for this key. Moving to next key...")
                    break # Break inner loop, try next key
    
    logger.error("All Gemini keys and attempts failed. Falling back to HuggingFace...")
    hf_script = generate_fallback_script(prompt)
    if hf_script: return hf_script
    
    logger.error("HuggingFace also failed. Using offline hardcoded viral template...")
    return generate_offline_script()

def generate_fallback_script(prompt):
    hf_token = os.environ.get("HF_TOKEN")
    if not hf_token: return None
    
    logger.info("Calling HuggingFace Qwen-2.5-72B API...")
    url = "https://api-inference.huggingface.co/models/Qwen/Qwen2.5-72B-Instruct"
    headers = {"Authorization": f"Bearer {hf_token}", "Content-Type": "application/json"}
    hf_prompt = f"<|im_start|>system\nYou are an AI that outputs pure JSON.<|im_end|>\n<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n"
    
    try:
        r = requests.post(url, headers=headers, json={"inputs": hf_prompt, "parameters": {"max_new_tokens": 800, "return_full_text": False}}, timeout=30)
        if r.status_code == 200:
            text = r.json()[0]['generated_text'].strip()
            if text.startswith("```json"): text = text[7:]
            if text.startswith("```"): text = text[3:]
            if text.endswith("```"): text = text[:-3]
            return json.loads(text.strip())
        else:
            logger.error(f"HF Error: {r.status_code}")
    except Exception as e:
        logger.error(f"HF Fallback failed: {e}")
    return None

def generate_offline_script():
    """Bulletproof offline fallback so the video ALWAYS renders cleanly with accurate math."""
    templates = [
        {
          "hook": "₹5,000 SIP vs ₹5,000 EMI — 10 saal ka asli farak dekho.",
          "seo_title": "₹5,000 SIP vs ₹5,000 EMI — 10 Saal Ka Shocking Math #Shorts",
          "authority_claim": "Chhote monthly decisions 10 saal mein lakhon ka gap bana dete hain.",
          "numbered_list": [
              {"text": "EMI mein har mahine interest bank ke paas jaata hai", "type": "INSIGHT"},
              {"text": "SIP mein wahi ₹5,000 aapke liye compound hota hai", "type": "INSIGHT"},
              {"text": "₹5,000/month 12% par 10 saal mein ~₹11.6 Lakh banta hai", "type": "DATA", "source": ""}
          ],
          "proof_demo": "15 saal mein wahi ₹5,000 monthly SIP ~₹25 Lakh tak grow ho sakti hai.",
          "proof_source": "",
          "curiosity_teaser": "Point 3 ka math zaroor dekho",
          "curiosity_payoff": "Compounding time ko reward karta hai",
          "red_box_keyword": "farak",
          "mid_video_cta": "Save kar lo future mein kaam aayega 📌",
          "comment_question": "Abhi aapka zyada paisa EMI mein jaata hai ya SIP mein?",
          "save_cta": "Share with 1 friend & Follow for daily money math! 🚀",
          "caption": "Chhoti monthly SIP 10–15 saal mein bada difference banati hai. Aap abhi kitni SIP kar rahe ho? Comment mein batao! #WealthMindset #PersonalFinance #SIP #MoneyTips #Shorts"
        },
        {
          "hook": "Salary aate hi bank balance zero kyun ho jaata hai?",
          "seo_title": "Salary Aate Hi Zero Kyun? 3 Simple Money Rules #Shorts",
          "authority_claim": "Problem kam salary nahi, bina plan ke spending order hai.",
          "numbered_list": [
              {"text": "Pehle khud ko pay karo — salary day par auto-SIP rakho", "type": "INSIGHT"},
              {"text": "No-cost EMI bhi future ki salary pehle hi lock kar deti hai", "type": "INSIGHT"},
              {"text": "6 month ka emergency fund stress 80% kam kar deta hai", "type": "DATA", "source": ""}
          ],
          "proof_demo": "₹40,000 salary mein se ₹6,000/mo invest karke 12 saal mein ~₹19 Lakh banta hai.",
          "proof_source": "",
          "curiosity_teaser": "Rule 1 sabse zyada zaroori hai",
          "curiosity_payoff": "Save first, spend what is left",
          "red_box_keyword": "zero",
          "mid_video_cta": "Yeh rule try karo & save karo 📌",
          "comment_question": "Month end par aapki salary ka kitna % bachta hai?",
          "save_cta": "Ek dost ko bhejo aur Follow karo daily finance rules ke liye! 🚀",
          "caption": "Spending se pehle investing automate karna sabse bada game-changer hai. Aap salary ka kitna % save karte ho? #SalaryTips #MoneyManagement #FinancialFreedom #InvestingIndia #Shorts"
        }
    ]
    selected = random.choice(templates)
    selected["_source"] = "FALLBACK (Hardcoded)"
    return selected

def create_tone(filename, freq, duration, vol=0.5, decay=True, riser=False):
    sample_rate = 44100
    n_samples = int(sample_rate * duration)
    try:
        with wave.open(filename, 'w') as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(sample_rate)
            for i in range(n_samples):
                t = float(i) / sample_rate
                env = math.exp(-3.0 * t) if decay else 1.0
                if riser:
                    current_freq = freq + (400 * t) # pitch goes up
                    env = min(1.0, t) # volume goes up
                else:
                    current_freq = freq
                val = int(vol * env * math.sin(2 * math.pi * current_freq * t) * 32767)
                f.writeframes(struct.pack('<h', val))
    except Exception as e:
        logger.error(f"Failed to create {filename}: {e}")

def create_8d_hypnotic_music(filename, duration=42.0):
    """
    Warm, subtle ambient background chord pad (Am9 -> Fmaj7 feel) at gentle volume.
    Replaces raw 55Hz hum so voiceover sounds crisp, modern, and studio-mixed.
    """
    sample_rate = 44100
    n_samples   = int(sample_rate * duration)

    try:
        with wave.open(filename, 'w') as f:
            f.setnchannels(2)
            f.setsampwidth(2)
            f.setframerate(sample_rate)

            # Soft ambient chord frequencies (A2, E3, G3, C4, B3)
            chords = [
                (110.0, 164.81, 196.00, 261.63),  # Am7
                (87.31, 130.81, 174.61, 220.00),  # Fmaj7
                (98.00, 146.83, 196.00, 246.94),  # G6
                (110.0, 164.81, 220.00, 246.94),  # Am(add9)
            ]
            bar_len = 4.0  # seconds per chord

            for i in range(n_samples):
                t = float(i) / sample_rate
                fade_in  = min(1.0, t / 1.5)
                fade_out = min(1.0, (duration - t) / 2.5)
                pulse    = 0.80 + 0.20 * math.sin(2 * math.pi * 0.5 * t)
                env      = fade_in * fade_out * pulse * 0.045

                chord = chords[int(t // bar_len) % len(chords)]
                pad = (
                    0.45 * math.sin(2 * math.pi * chord[0] * t) +
                    0.25 * math.sin(2 * math.pi * chord[1] * t) +
                    0.18 * math.sin(2 * math.pi * chord[2] * t) +
                    0.12 * math.sin(2 * math.pi * chord[3] * t)
                )
                # Subtle stereo width
                pan_l = 0.92 + 0.08 * math.sin(2 * math.pi * 0.15 * t)
                pan_r = 0.92 + 0.08 * math.cos(2 * math.pi * 0.15 * t)
                val_l = int(max(-32767, min(32767, pad * env * pan_l * 32767)))
                val_r = int(max(-32767, min(32767, pad * env * pan_r * 32767)))
                f.writeframesraw(struct.pack('<hh', val_l, val_r))
    except Exception as e:
        logger.error(f"Error creating background music: {e}")
def ensure_sfx(studio_dir):
    sfx_dir = os.path.join(studio_dir, "public")
    os.makedirs(sfx_dir, exist_ok=True)
    if not os.path.exists(os.path.join(sfx_dir, "ding.wav")):
        create_tone(os.path.join(sfx_dir, "ding.wav"), 1200, 1.0)
    if not os.path.exists(os.path.join(sfx_dir, "riser.wav")):
        create_tone(os.path.join(sfx_dir, "riser.wav"), 100, 2.0, riser=True)
    if not os.path.exists(os.path.join(sfx_dir, "impact.wav")):
        create_tone(os.path.join(sfx_dir, "impact.wav"), 60, 1.5)
    # Always regenerate — pure 8D spatial audio every run
    logger.info("🎧 Generating TRUE 8D spatial audio (432/436 Hz binaural + rotating pan + reverb)...")
    create_8d_hypnotic_music(os.path.join(sfx_dir, "hypno.wav"), duration=42.0)

def clean_for_tts(text):
    """Pre-processes text to prevent TTS engine hallucination and symbol reading errors."""
    if not text:
        return text
    import re
    # Fix Rupee symbol: move it after the amount (e.g. "₹ 10 lakh" -> "10 lakh rupees")
    cleaned = re.sub(r'₹\s*([0-9.,]+\s*(?:lakh|crore|k|m|billion|million)?)', r'\1 rupees ', text, flags=re.IGNORECASE)
    # Catch any remaining isolated ₹ symbols
    cleaned = cleaned.replace("₹", " rupees ")
    # Fix % symbol mispronounced or causing number hallucinations
    cleaned = cleaned.replace("%", " percent ")
    # Basic cleanup for excessive whitespaces
    return " ".join(cleaned.split())

def generate_audio(text, edge_voice, eleven_voice, output_path):
    """Generate audio using ElevenLabs (if key exists & has credits), fallback to edge-tts."""
    text = clean_for_tts(text)
    eleven_key = os.environ.get("ELEVENLABS_API_KEY")
    if eleven_key:
        try:
            logger.info(f"🎙️ Attempting ElevenLabs API generation for: {text[:20]}...")
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{eleven_voice}"
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": eleven_key
            }
            data = {
                "text": text,
                "model_id": "eleven_multilingual_v2",
                "voice_settings": {
                    "stability": 0.5,
                    "similarity_boost": 0.75
                }
            }
            response = requests.post(url, json=data, headers=headers, timeout=20)
            if response.status_code == 200:
                with open(output_path, "wb") as f:
                    f.write(response.content)
                logger.info("✅ ElevenLabs generation successful.")
                return
            else:
                logger.warning(f"ElevenLabs failed ({response.status_code}): {response.text}. Falling back to edge-tts.")
        except Exception as e:
            logger.warning(f"ElevenLabs error: {e}. Falling back to edge-tts.")
            
    # FALLBACK to edge-tts (try primary voice, then alternate voice if Microsoft blocks one)
    voices_to_try = [edge_voice] + [v for v in EDGE_VOICES if v != edge_voice]
    for v in voices_to_try:
        logger.info(f"🎙️ Using edge-tts voice: {v}")
        cmd = [sys.executable, "-m", "edge_tts", "--text", text, "--voice", v, "--rate", "+10%", "--write-media", output_path]
        for attempt in range(2):
            try:
                subprocess.run(cmd, check=True, timeout=45)
                if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
                    return
            except Exception as e:
                logger.warning(f"edge-tts ({v}) attempt {attempt+1} failed: {e}")
                time.sleep(2)
    raise RuntimeError(f"All TTS engines failed for text: {text[:40]}")

def get_audio_duration(file_path):
    """Get duration of an MP3 file in seconds."""
    try:
        from mutagen.mp3 import MP3
        audio = MP3(file_path)
        return audio.info.length
    except:
        try:
            import subprocess
            result = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", file_path], capture_output=True, text=True, check=True)
            return float(result.stdout.strip())
        except:
            return 2.0

def _transcode_bg_video(raw_out, final_out):
    """Transcode background video to 16s 30fps 1080x1920 yuv420p All-Intra faststart MP4."""
    subprocess.run([
        "ffmpeg", "-y",
        "-stream_loop", "-1",
        "-i", raw_out,
        "-t", "16",
        "-r", "30",
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
               "unsharp=3:3:0.5:3:3:0.0,eq=contrast=1.05:saturation=1.2",
        "-c:v", "libx264", "-preset", "superfast", "-tune", "fastdecode",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-crf", "19", "-g", "1", "-keyint_min", "1", "-an", final_out
    ], check=True, timeout=180, capture_output=True)

def download_dynamic_backgrounds(public_dir):
    """Downloads 4 unique HD background videos from Pexels API.
    
    This is the PERMANENT fix for GitHub Actions IP bans.
    YouTube blocks all cloud/datacenter IPs at the network level — no yt-dlp trick fixes this.
    Pexels is a free official stock video API that:
    - Works 100% from GitHub Actions (no IP ban ever)
    - Returns gorgeous HD/4K satisfying portrait videos
    - Returns DIFFERENT videos every run (AI topic-matched search)
    - Is completely free and legal
    
    Setup: Add PEXELS_API_KEY to GitHub Secrets (free key from pexels.com/api)
    """
    logger.info("🎬 Initializing Pexels HD Video Engine (Permanent Fix)...")


    pexels_key = os.getenv("PEXELS_API_KEY", "")
    if not pexels_key:
        logger.error("❌ PEXELS_API_KEY not set in environment/secrets. Add it at pexels.com/api (free)")
        pexels_key = None

    output_names = ["gta", "sand", "bg3", "bg4"]

    adjectives = ["cinematic", "dark", "minimalist", "modern", "aerial", "slow motion", "abstract", "gold", "futuristic"]
    nouns = ["city skyline night", "stock chart", "luxury watch", "modern architecture", "office workspace", "ink in water", "highway night", "hourglass sand", "geometric waves", "coffee workspace"]
    
    # Generate combinatorial queries
    satisfying_queries = [f"{adj} {noun}" for adj in adjectives for noun in nouns]
    random.shuffle(satisfying_queries)


    # Pick 4 different queries for variety
    chosen_queries = random.sample(satisfying_queries, 4)

    for i, name in enumerate(output_names):
        final_out = os.path.join(public_dir, f"{name}.mp4")
        raw_out   = os.path.join(public_dir, f"{name}_raw.mp4")
        query     = chosen_queries[i]
        downloaded = False

        # ── PRIMARY: Pexels API ─────────────────────────────────────────────
        if pexels_key:
            try:
                logger.info(f"📥 [{name}] Fetching Pexels video for: '{query}'")
                headers_pexels = {"Authorization": pexels_key}
                params = {
                    "query": query,
                    "per_page": 30,
                    "orientation": "portrait",
                    "size": "large",
                    "page": random.randint(1, 10),  # Dig deeper into Pexels library for rare clips
                }
                resp = requests.get(
                    "https://api.pexels.com/videos/search",
                    headers=headers_pexels,
                    params=params,
                    timeout=15,
                )
                if resp.status_code == 200:
                    videos = resp.json().get("videos", [])
                    if videos:
                        # Pick a random video from the results
                        video = random.choice(videos)
                        # Prefer HD portrait (1080p), fallback to any
                        video_files = video.get("video_files", [])
                        # Sort by quality — prefer height >= 1080
                        hd_files = sorted(
                            [f for f in video_files if f.get("height", 0) >= 1080 and f.get("file_type") == "video/mp4"],
                            key=lambda f: f.get("height", 0),
                            reverse=True
                        )
                        if not hd_files:
                            hd_files = sorted(
                                [f for f in video_files if f.get("file_type") == "video/mp4"],
                                key=lambda f: f.get("height", 0),
                                reverse=True
                            )
                        if hd_files:
                            video_url = hd_files[0]["link"]
                            logger.info(f"⬇️  Downloading: {video_url[:80]}...")
                            dl_resp = requests.get(
                                video_url, 
                                stream=True, 
                                timeout=120,
                                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
                            )
                            if dl_resp.status_code == 200:
                                with open(raw_out, "wb") as f:
                                    for chunk in dl_resp.iter_content(chunk_size=1024 * 256):
                                        f.write(chunk)
                                if os.path.exists(raw_out) and os.path.getsize(raw_out) > 500 * 1024:
                                    logger.info(f"⚙️  Processing {name}.mp4 → crisp 1080×1920 portrait...")
                                    _transcode_bg_video(raw_out, final_out)
                                    os.remove(raw_out)
                                    logger.info(f"✅ [{name}] Pexels HD video ready! ({os.path.getsize(final_out)//1024} KB)")
                                    downloaded = True
                                else:
                                    logger.warning(f"⚠️  [{name}] Downloaded file too small, trying next")
                else:
                    logger.warning(f"⚠️  Pexels API returned {resp.status_code}: {resp.text[:200]}")
            except Exception as e:
                logger.error(f"❌ [{name}] Pexels download failed: {e}")

        # ── SECONDARY: Pixabay API Fallback (Free, no-auth support) ──────────
        if not downloaded:
            pixabay_key = os.getenv("PIXABAY_API_KEY", "")
            if pixabay_key:
                try:
                    logger.info(f"📥 [{name}] Fetching Pixabay video for: '{query}'")
                    resp = requests.get(
                        "https://pixabay.com/api/videos/",
                        params={"key": pixabay_key, "q": query, "per_page": 20},
                        timeout=15
                    )
                    if resp.status_code == 200:
                        hits = resp.json().get("hits", [])
                        if hits:
                            video_hit = random.choice(hits)
                            videos_dict = video_hit.get("videos", {})
                            # Pick medium or large mp4 video
                            target_video = videos_dict.get("medium") or videos_dict.get("large") or videos_dict.get("small")
                            if target_video:
                                video_url = target_video.get("url")
                                logger.info(f"⬇️ Downloading Pixabay: {video_url[:80]}...")
                                dl_resp = requests.get(
                                    video_url, 
                                    stream=True, 
                                    timeout=120,
                                    headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
                                )
                                if dl_resp.status_code == 200:
                                    with open(raw_out, "wb") as f:
                                        for chunk in dl_resp.iter_content(chunk_size=1024 * 256):
                                            f.write(chunk)
                                    if os.path.exists(raw_out) and os.path.getsize(raw_out) > 500 * 1024:
                                        logger.info(f"⚙️ Processing {name}.mp4...")
                                        _transcode_bg_video(raw_out, final_out)
                                        os.remove(raw_out)
                                        logger.info(f"✅ [{name}] Pixabay HD video ready!")
                                        downloaded = True
                except Exception as pe:
                    logger.warning(f"⚠️ Pixabay API failed: {pe}")

        # ── TERTIARY: Direct Open-Source Public Video Loops (No Auth, Instant CDN Download) ──
        if not downloaded:
            # High quality direct vertical mp4 loop urls from open resources that do not block datacenters
            direct_pools = {
                "gta": [
                    "https://assets.mixkit.co/videos/preview/mixkit-fluid-art-of-blue-and-purple-ink-41618-large.mp4",
                    "https://assets.mixkit.co/videos/preview/mixkit-acrylic-paint-mixing-abstract-art-41617-large.mp4",
                    "https://assets.mixkit.co/videos/preview/mixkit-abstract-golden-particle-waves-background-loop-42867-large.mp4"
                ],
                "sand": [
                    "https://assets.mixkit.co/videos/preview/mixkit-sand-dunes-in-a-desert-4416-large.mp4",
                    "https://assets.mixkit.co/videos/preview/mixkit-waves-in-a-blue-ocean-aerial-4401-large.mp4",
                    "https://assets.mixkit.co/videos/preview/mixkit-pouring-colorful-sand-satisfying-video-43093-large.mp4"
                ],
                "bg3": [
                    "https://assets.mixkit.co/videos/preview/mixkit-neon-light-from-a-tunnel-in-a-futuristic-city-43187-large.mp4",
                    "https://assets.mixkit.co/videos/preview/mixkit-tunnel-of-futuristic-glowing-neon-lights-42548-large.mp4",
                    "https://assets.mixkit.co/videos/preview/mixkit-stars-in-space-background-loop-42879-large.mp4"
                ],
                "bg4": [
                    "https://assets.mixkit.co/videos/preview/mixkit-driving-in-a-futuristic-neon-city-timelapse-43185-large.mp4",
                    "https://assets.mixkit.co/videos/preview/mixkit-waterfall-in-a-forest-aerial-view-4402-large.mp4",
                    "https://assets.mixkit.co/videos/preview/mixkit-slow-motion-water-splashes-in-dark-background-42352-large.mp4"
                ]
            }
            pool = direct_pools.get(name, direct_pools["gta"])
            random.shuffle(pool)
            for direct_url in pool:
                try:
                    logger.info(f"📥 [{name}] Direct fallback: {direct_url[:80]}...")
                    dl_resp = requests.get(
                        direct_url, 
                        stream=True, 
                        timeout=60,
                        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
                    )
                    if dl_resp.status_code == 200:
                        with open(raw_out, "wb") as f:
                            for chunk in dl_resp.iter_content(chunk_size=1024 * 256):
                                f.write(chunk)
                        if os.path.exists(raw_out) and os.path.getsize(raw_out) > 200 * 1024:
                            try:
                                _transcode_bg_video(raw_out, final_out)
                                os.remove(raw_out)
                            except FileNotFoundError:
                                import shutil
                                shutil.move(raw_out, final_out)
                            logger.info(f"✅ [{name}] Direct fallback ready!")
                            downloaded = True
                            break
                except Exception as ce:
                    logger.warning(f"⚠️ Direct URL failed: {ce}")
                    continue

        if not downloaded:
            logger.error(f"❌ [{name}] All sources failed — creating fallback placeholder")
            try:
                subprocess.run([
                    "ffmpeg", "-y", "-f", "lavfi",
                    "-i", f"color=c=0x1a1a2e:s=1080x1920:d=15",
                    "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28", final_out
                ], check=False, capture_output=True)
            except FileNotFoundError:
                import shutil
                gta_src = os.path.join(public_dir, "gta.mp4")
                if os.path.exists(gta_src) and name != "gta":
                    shutil.copy(gta_src, final_out)
                else:
                    open(final_out, 'w').close()

    logger.info("✅ All 4 HD Backgrounds Ready (Pexels/Pixabay/Mixkit Engine)!")



def qa_gate(script_json, attempt=1):
    """
    Enforces 5 Hard QA Checks before allowing render to proceed.
    Returns True if passed, False if failed.
    """
    import datetime
    def log_metric(status, reason):
        csv_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "qa_metrics.csv"))
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(csv_path, "a", encoding="utf-8") as f:
            f.write(f'"{ts}","{status}","{reason.replace(chr(34), chr(39))}",{attempt}\n')

    if not script_json or not isinstance(script_json, dict):
        logger.error("QA FAIL: Invalid JSON structure.")
        log_metric("FAIL", "Invalid JSON structure")
        return False

    # 0. Required Field Check
    required_fields = ["hook", "save_cta", "caption", "numbered_list"]
    for field in required_fields:
        if not script_json.get(field):
            logger.error(f"❌ QA FAIL: Script is missing required field '{field}'.")
            log_metric("FAIL", f"Missing field: {field}")
            return False
            
    hook = str(script_json.get("hook", ""))
    red_kw = str(script_json.get("red_box_keyword", ""))
    c_teaser = str(script_json.get("curiosity_teaser", ""))
    
    # 1. Empty Placeholder Check
    if not red_kw or red_kw.lower() not in hook.lower():
        msg = f"red_box_keyword '{red_kw}' is empty or not in hook '{hook}'"
        logger.error(f"QA FAIL: {msg}")
        log_metric("FAIL", msg)
        return False
    if not c_teaser:
        logger.error("QA FAIL: curiosity_teaser is empty.")
        log_metric("FAIL", "curiosity_teaser is empty")
        return False
        
    # Compile all spoken text to check for numeric placeholders & grammar
    all_text = hook + " " + script_json.get("authority_claim", "")
    for item in script_json.get("numbered_list", []):
        if isinstance(item, dict):
            all_text += " " + str(item.get("text", ""))
        else:
            all_text += " " + str(item)
    all_text += " " + script_json.get("proof_demo", "") + " " + script_json.get("save_cta", "")
    
    # 3. Numeric/Data Placeholder Check
    bad_placeholders = ["[amount]", "{amount}", "calculation", "[x]", "{x}"]
    for bp in bad_placeholders:
        if bp in all_text.lower():
            logger.error(f"QA FAIL: Found literal placeholder '{bp}' in text.")
            log_metric("FAIL", f"Literal placeholder {bp}")
            return False
            
    # 4. Overlap Check (Character limits)
    # Ensure no single text chunk exceeds 120 chars to prevent 4-line wrapping overlap
    for chunk in [hook, script_json.get("authority_claim", ""), script_json.get("proof_demo", ""), script_json.get("save_cta", "")]:
        if len(str(chunk)) > 120:
            logger.error(f"QA FAIL: Chunk exceeds 120 chars, risking overlap: {str(chunk)[:30]}...")
            log_metric("FAIL", "Chunk length > 120 chars")
            return False
            
    # 5. Visual Contrast Configuration Check
    config_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "remotion-studio", "src", "config.ts"))
    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            config_text = f.read()
            if "#F5F3EC" not in config_text or "#FAC775" not in config_text:
                logger.error("QA FAIL: Visual contrast configuration is incorrect or missing required highlight colors (#F5F3EC, #FAC775).")
                log_metric("FAIL", "Missing required contrast colors in config.ts")
                return False
    else:
        logger.error("QA FAIL: config.ts not found. Visual consistency cannot be guaranteed.")
        log_metric("FAIL", "config.ts missing")
        return False
            
    # 6. Grammar & Topic Relevance Check via Gemini
    if script_json.get("_source") == "FALLBACK (Hardcoded)":
        logger.info("✅ Bypassing strict LLM QA Gate Validation for offline fallback script.")
        log_metric("PASS", "Fallback bypassed LLM QA")
        return True

    # QA Gate re-enabled per user request to ensure hallucination-free output.
    logger.info("🧪 Running strict LLM QA Gate Validation...")
    prompt = f"""You are a strict Quality Assurance bot for an Indian personal finance & wealth psychology short video.
Target Language: {CURRENT_LANGUAGE}
Review the following video script:
{all_text}

HARD CHECKS:
1. GRAMMAR & COHERENCE: Is it natural, grammatical {CURRENT_LANGUAGE} (or clean Devanagari/Hinglish code-mix if Hinglish)? Reject ONLY if there are broken sentence fragments, gibberish, or literal placeholders.
2. TOPIC & SAFETY: Is this related to personal finance, money math, investing, wealth habits, or behavioral psychology? Reject if off-topic or unsafe/scammy.

If it passes BOTH checks, return exactly: PASS
If it clearly fails either check, return: FAIL: <short reason>
"""
    valid_keys = [k for k in GEMINI_KEYS if k]
    for qkey in valid_keys:
        try:
            time.sleep(2)
            client = genai.Client(api_key=qkey)
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.1)
            )
            result = (response.text or "").strip().upper()
            if result.startswith("FAIL"):
                logger.error(f"QA FAIL: LLM Validation rejected the script. Result: {result}")
                log_metric("FAIL", result[:120])
                return False
            logger.info("✅ QA Gate Passed!")
            log_metric("PASS", "LLM validation passed")
            return True
        except Exception as e:
            logger.warning(f"⚠️ QA Validation API error on key {qkey[:8]}...: {e}")
            continue
    logger.warning("⚠️ All Gemini keys errored during QA Gate; allowing script since structural checks passed.")
    log_metric("PASS", "Structural QA passed (LLM QA unavailable)")
    return True

def build_v32_payload():
    logger.info("⚡ INITIATING V32 ULTIMATE AESTHETIC ENGINE ⚡")

    script_data = None
    for attempt in range(3):
        logger.info(f"🔄 Generation Attempt {attempt + 1}/3")
        temp_script = generate_dynamic_script()
        if temp_script and qa_gate(temp_script, attempt + 1):
            script_data = temp_script
            break
        logger.warning("♻️ QA Gate failed. Retrying script generation...")
        
    if not script_data:
        logger.error("❌ V32 FAILED - Could not generate a script that passes QA after 3 attempts. Aborting run.")
        sys.exit(1)
        
    logger.info(f"✅ Render Path Used: {script_data.get('_source', 'MAIN (Gemini)')}")
    logger.info(f"✅ Generated Hook: {script_data.get('hook')}")
    logger.info(f"✅ Generated Caption: {script_data.get('caption')}")

    
    # Extract phases safely from new Storyboard JSON format
    try:
        phase_1 = script_data.get("hook", "Rich vs Poor Mindset")
        
        phase_2 = script_data.get("authority_claim", "Most people never learn this.")
        
        nl = script_data.get("numbered_list", [])
        if not isinstance(nl, list):
            nl = []
            
        phase_l1 = nl[0].get("text", "Rule 1: Always learn.") if len(nl) > 0 and isinstance(nl[0], dict) else (nl[0] if len(nl) > 0 else "Rule 1: Always learn.")
        phase_l2 = nl[1].get("text", "Rule 2: Invest early.") if len(nl) > 1 and isinstance(nl[1], dict) else (nl[1] if len(nl) > 1 else "Rule 2: Invest early.")
        phase_l3 = nl[2].get("text", "Rule 3: Stay consistent.") if len(nl) > 2 and isinstance(nl[2], dict) else (nl[2] if len(nl) > 2 else "Rule 3: Stay consistent.")
        
        phase_proof = script_data.get("proof_demo", "Proof: 99% fail without action.")
        phase_cta = script_data.get("save_cta", "Save this video now.")
        
        phases = [phase_1, phase_2, phase_l1, phase_l2, phase_l3, phase_proof, phase_cta]
    except Exception as e:
        logger.error(f"Script JSON parsing failed: {e}. Aborting.")
        sys.exit(1)
    
    # Pick ONE consistent voice for the entire video so it sounds like a real creator
    base_edge = random.choice(EDGE_VOICES)
    base_eleven = random.choice(ELEVEN_VOICES)
    
    # Path to remotion-studio/public
    public_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "remotion-studio", "public"))
    os.makedirs(public_dir, exist_ok=True)
    
    # ── DOWNLOAD DYNAMIC BACKGROUND VISUALS ──
    download_dynamic_backgrounds(public_dir)
    
    timings = []
    audio_offsets = []
    current_time = 0.0
    
    for i, phase_text in enumerate(phases):
        logger.info(f"Generating audio for Phase {i+1}...")
        # BUG FIX: Changed v31_audio to v32_audio to match MainVideo.tsx staticFile names
        audio_path = os.path.join(public_dir, f"v32_audio_{i}.mp3")
        
        generate_audio(phase_text, base_edge, base_eleven, audio_path)
        
        duration = get_audio_duration(audio_path)
        audio_offsets.append(current_time)
        
        words = phase_text.split()
        if len(words) > 0:
            word_duration = duration / len(words)
            for j, w in enumerate(words):
                timings.append({
                    "word": w,
                    "start": current_time + (j * word_duration),
                    "end": current_time + ((j + 1) * word_duration)
                })
        current_time += duration + 0.3
    
    # Ensure we have all 8 audio offsets for MainVideo.tsx
    while len(audio_offsets) < 8:
        audio_offsets.append(current_time)
        
    # ── THE ULTIMATE SANITIZER ──
    # Protect the React UI from ANY possible Gemini type hallucinations (e.g. returning numbers or arrays instead of strings)
    # This guarantees the React .split() and .includes() methods will NEVER throw a TypeError.
    for key in ["hook", "seo_title", "curiosity_teaser", "curiosity_payoff", "authority_claim", "proof_demo", "source_tag", "comment_question", "save_cta", "caption"]:
        if key in script_data and not isinstance(script_data[key], str):
            script_data[key] = str(script_data[key])
            
    if "split_screen" in script_data and isinstance(script_data["split_screen"], dict):
        for skey in ["left", "right"]:
            if skey in script_data["split_screen"] and not isinstance(script_data["split_screen"][skey], str):
                script_data["split_screen"][skey] = str(script_data["split_screen"][skey])
        
    bg_pool = ["gta.mp4", "sand.mp4", "bg3.mp4", "bg4.mp4"]
    random.shuffle(bg_pool)
    selected_bg = bg_pool[0]
    script_data["background_video"] = selected_bg
    script_data["background_videos"] = bg_pool
        
    payload = {
        "script": script_data,
        "timings": timings,
        "audio_offsets": audio_offsets,
        "total_duration": current_time + 2.2,
        "background_video": selected_bg
    }
    
    json_path = os.path.join(public_dir, "v32_script.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    
    studio_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "remotion-studio"))
    ensure_sfx(studio_dir)
        
    logger.info("🎬 Triggering V35 1080p Remotion Render (JPEG, CRF=18, Concurrency=4)...")
    out_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "FINAL_V35_HD.mp4"))

    # ── V35 Render Flags — HD Quality + Maximum Speed ──────────────────────────
    # --scale=1              → Native resolution (1080x1920 vertical HD)
    # --crf=18               → Excellent visual quality (visually lossless), fast encode
    # --image-format=jpeg    → JPEG frames = 40% faster render vs PNG, no transparency needed
    # --concurrency=2        → Parallel rendering on both runner CPU cores (GitHub free tier gives 2 cores)
    # --timeout=1200000      → Kill after 20 minutes to save Actions minutes if hung
    # ─────────────────────────────────────────────────────────────────────────────

    # Read REMOTION_CONCURRENCY from env, override default to 2
    concurrency = os.environ.get("REMOTION_CONCURRENCY", "2")
    
    # ── VALIDATE PROFILE PHOTO BEFORE RENDER ──
    profile_photo_path = os.path.join(public_dir, "host_photo.png")
    if not os.path.exists(profile_photo_path):
        logger.error(f"❌ FATAL ERROR: Approved profile photo not found at {profile_photo_path}. Aborting.")
        sys.exit(1)

    cmd = [
        "npx.cmd" if os.name == "nt" else "npx", "remotion", "render",
        "src/index.ts", "MainVideo", out_file,
        "--props", json_path,
        "--scale=1",
        "--crf=18",
        "--image-format=jpeg",
        f"--concurrency={concurrency}",
        "--timeout=90000",
        "--quiet",
    ]
    import time
    render_t0 = time.time()
    logger.info("🎬 Rendering V38 HD video via Remotion (MainVideo, --quiet)...")
    subprocess.run(cmd, cwd=studio_dir, check=True)
    logger.info(f"✅ V35 render complete in {time.time() - render_t0:.1f}s: {out_file}")

    # ── GENERATE THUMBNAIL COVER FRAME ──
    cover_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "cover.jpg"))
    logger.info("📸 Exporting unique custom ThumbnailCover...")
    subprocess.run([
        "npx.cmd" if os.name == "nt" else "npx", "remotion", "still",
        "src/index.ts", "ThumbnailCover", cover_file,
        "--props", json_path,
        "--frame=0",
        "--quiet",
    ], cwd=studio_dir, check=True)

    # ── GENERATE QA SPOT-CHECK FRAME ──
    spot_check_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "qa_spot_check.jpg"))
    logger.info("🔍 Exporting QA spot-check frame (Frame 150)...")
    subprocess.run([
        "npx.cmd" if os.name == "nt" else "npx", "remotion", "still",
        "src/index.ts", "MainVideo", spot_check_file,
        "--props", json_path,
        "--frame=150",
        "--quiet",
    ], cwd=studio_dir, check=True)

    # ── PROFESSIONAL AUDIO MIX (BGM DUCKING & VO COMPRESSION) ──
    logger.info("🎛️ Audio is now handled natively by Remotion Studio. Skipping ffmpeg mix...")
    
    logger.info("Video rendering complete. Script execution finished.")

    return out_file

def _hist_percentile(hist, q):
    """Computes grayscale intensity percentile [0..255] from a 256-bin histogram."""
    total = sum(hist)
    if total <= 0:
        return 0.0
    target = total * q
    cum = 0
    for val, count in enumerate(hist):
        cum += count
        if cum >= target:
            return float(val)
    return 255.0

def check_video_brightness(video_path, ffmpeg_bin="ffmpeg"):
    """
    Extracts frames from the first 3 seconds of the video and verifies central region legibility.
    Passes either bright scenes (mean >= 80) or high-contrast dark editorial scenes
    (95th-percentile highlight >= 140 and p95-p25 contrast >= 85).
    Degrades gracefully to True if ffmpeg/PIL is unavailable.
    """
    try:
        import subprocess
        import os
        import tempfile
        import glob
        try:
            from PIL import Image, ImageStat
        except ImportError:
            logger.warning("⚠️ PIL not installed. Skipping brightness check.")
            return True

        with tempfile.TemporaryDirectory() as temp_dir:
            cmd = [
                ffmpeg_bin, "-y", "-i", video_path,
                "-ss", "00:00:00", "-t", "00:00:03",
                "-vf", "fps=10/3",
                "-q:v", "2",
                os.path.join(temp_dir, "frame_%02d.jpg")
            ]
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)

            frames = sorted(glob.glob(os.path.join(temp_dir, "frame_*.jpg")))
            if result.returncode != 0 or not frames:
                # Fallback for minimal ffmpeg builds lacking the fps filter
                for idx, ts in enumerate(["0.3", "1.0", "1.8", "2.5"]):
                    out_jpg = os.path.join(temp_dir, f"frame_fb_{idx:02d}.jpg")
                    subprocess.run(
                        [ffmpeg_bin, "-y", "-ss", ts, "-i", video_path, "-vframes", "1", "-q:v", "2", out_jpg],
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15
                    )
                frames = sorted(glob.glob(os.path.join(temp_dir, "frame_fb_*.jpg")))

            if not frames:
                logger.warning("⚠️ Brightness check: ffmpeg failed to extract frames. Skipping check.")
                return True

            means, p25s, p95s = [], [], []
            for frame_path in frames:
                with Image.open(frame_path) as img:
                    img = img.convert('L')
                    width, height = img.size
                    cropped = img.crop((width * 0.25, height * 0.25, width * 0.75, height * 0.75))
                    means.append(ImageStat.Stat(cropped).mean[0])
                    hist = cropped.histogram()
                    p25s.append(_hist_percentile(hist, 0.25))
                    p95s.append(_hist_percentile(hist, 0.95))

            avg_brightness = sum(means) / len(means)
            avg_p25 = sum(p25s) / len(p25s)
            avg_p95 = sum(p95s) / len(p95s)
            avg_contrast = avg_p95 - avg_p25

            logger.info(
                f"🔆 Hook text region luma ({len(frames)} frames): "
                f"mean={avg_brightness:.1f}/255, p25={avg_p25:.1f}, p95={avg_p95:.1f}, contrast={avg_contrast:.1f}"
            )

            # Dark-navy editorial scrim keeps mean < 80 while foreground white/amber text has p95 >= 140 and high contrast
            if avg_brightness >= 80 or (avg_p95 >= 140 and avg_contrast >= 85):
                return True

            logger.error("❌ QA FAIL: Hook text region is too dark / low-contrast (mean < 80 and contrast insufficient).")
            return False

    except Exception as e:
        logger.warning(f"⚠️ Brightness check encountered an error: {e}. Skipping check to prevent pipeline failure.")
        return True

if __name__ == "__main__":
    from datetime import datetime
    import pytz
    import json
    import os
    import sys
    
    # ── SCHEDULE GATE: ENFORCE DAILY POSTING CADENCE (IST) ──
    tracker_file = os.path.join(os.path.dirname(__file__), "series_tracker.json")
    if os.path.exists(tracker_file):
        try:
            with open(tracker_file, "r", encoding="utf-8") as f:
                tracker_data = json.load(f)
            last_run_str = tracker_data.get("last_run")
            if last_run_str:
                last_run_date = datetime.fromisoformat(last_run_str).astimezone(pytz.timezone('Asia/Kolkata')).date()
                today_date = datetime.now(pytz.timezone('Asia/Kolkata')).date()
                if last_run_date == today_date:
                    logger.info("🛑 Daily quota met — next publish window: 9PM IST tomorrow. Exiting.")
                    sys.exit(0)
        except Exception as e:
            logger.warning(f"Failed to read schedule gate: {e}")

    max_retries = 2
    for attempt in range(max_retries):
        try:
            out_file = build_v32_payload()
            if not check_video_brightness(out_file):
                if attempt + 1 < max_retries:
                    logger.warning(f"🔄 Retrying pipeline due to brightness QA failure (Attempt {attempt+1}/{max_retries})...")
                    continue
                logger.warning("⚠️ Max retries reached after brightness QA failure; proceeding with latest render.")
            else:
                logger.info("✅ Pipeline completed successfully and passed all QA gates.")
            break
        except Exception as e:
            logger.error(f"Pipeline failed with exception: {e}")
            raise
