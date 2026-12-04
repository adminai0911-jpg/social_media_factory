# 🏭 Omni-Channel Social Media Factory: Master Architecture Document

**Version:** V38 Engine (Monetization-First + Clean Zerodha Extra Income)
**Location:** GitHub Actions (`.github/workflows/autopilot_server.yml` & `.github/workflows/engagement_server.yml`)

This document serves as the absolute source of truth for the entire architecture of your Viral Autopilot Factory.

---

## 1. The Core Pipeline (How It Works)
The factory is a fully automated, headless video generation and distribution system running on GitHub Actions. Its **#1 priority is organic platform monetization** (YouTube Shorts YPP, Instagram/Facebook reach & retention, shares, saves, comments) with **Zerodha** integrated cleanly as secondary referral income.

### Step-by-Step Flow:
1. **The External Trigger:** GitHub Actions wakes up (`autopilot_server.yml`) daily via `repository_dispatch` (`factory-wakeup`) or manual `workflow_dispatch`.
2. **The Jitter Delay:** A random sleep timer (5 to 60 minutes) executes on scheduled dispatches to look human.
3. **The Dopamine Engine (`orchestrator/v32_dopamine_engine.py`):**
   * Uses consistent language per video (`80% Hinglish`, `20% English`) and **one consistent speaker voice** throughout the video.
   * Generates a share-worthy, advertiser-safe personal finance script + topic-matched `seo_title` + warm ambient chord pad (`hypno.wav`).
   * Downloads 4 portrait aesthetic background videos from Pexels (with Pixabay/Mixkit fallbacks).
   * Enforces LLM QA Gate (checks grammar, math consistency, advertiser safety) + Pillow brightness check.
4. **The Remotion Studio (`remotion-studio/`):**
   * Renders 1080×1920 HD `FINAL_V35_HD.mp4` with continuous background footage across all phases, high-contrast typography, Save & Share card, and `cover.jpg`.
5. **The Omni-Uploader (`uploader.py`):**
   * **YouTube Shorts:** Publishes with matched `seo_title`, clean description + **Zerodha referral link**, and posts a topic-specific engagement comment.
   * **Instagram & Facebook:** Keeps captions clean and link-free (no spammy URLs or `$15-50/hr` copy). Uses verified temporary CDN hosting (`catbox.moe` → `qu.ax` → `uguu.se`) for IG Reels/Stories and automatically backs off on Meta Code 368 cooldowns.
   * **Telegram (`@wealth_Matrix_Ai`), LinkedIn (`linkedin_uploader.py`), Pinterest (`pinterest_uploader.py`):** Publishes video + clean Zerodha referral link (`ZERODHA_LINK`).
6. **The Omni-Engagement Bot (`engagement_bot.py`):**
   * Scans the latest 5 posts/videos on YouTube, Facebook, and Instagram and posts warm follow-up questions to grow comment threads naturally.

---

## 2. The Cloud Environment (GitHub Secrets)

Configure these in **GitHub Repository → Settings → Secrets and variables → Actions**:

| Platform | Required Secrets | Notes |
| :--- | :--- | :--- |
| **Google/Gemini** | `GEMINI_API_KEY`, `GEMINI_API_KEY_2`, `GEMINI_API_KEY_3` | Rotated keys for script generation & QA. |
| **Pexels** | `PEXELS_API_KEY` | Fetches HD portrait background videos. |
| **Zerodha (Extra Income)** | `ZERODHA_LINK` (or `AFFILIATE_LINK`) | Your personal `https://zerodha.com/open-account?c=...` referral link. Legacy Groww/Outlier URLs are ignored. |
| **Meta (FB/IG)** | `META_USER_ACCESS_TOKEN`, `FACEBOOK_PAGE_ID`, `INSTAGRAM_BUSINESS_ACCOUNT_ID` | Used by both `autopilot_server.yml` and `engagement_server.yml`. |
| **YouTube** | `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN` | Uploads Shorts & replies to comments. |
| **LinkedIn** | `LINKEDIN_ACCESS_TOKEN`, `LINKEDIN_AUTHOR_URN` | Note: LinkedIn OAuth tokens expire every 60 days and must be refreshed when expired (HTTP 401). |
| **Pinterest** | `PINTEREST_ACCESS_TOKEN`, `PINTEREST_BOARD_ID` | Both token and board ID are required for Pin creation. |
| **Telegram** | `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | Posts videos to `@wealth_Matrix_Ai` & sends run status alerts. |

---

## 3. Core Files (Do Not Delete)

* **`.github/workflows/autopilot_server.yml`**: The master server file that orchestrates everything.
* **`orchestrator/v32_dopamine_engine.py`**: The brain of the operation. Handles AI generation, asset downloading, and Remotion orchestration.
* **`remotion-studio/`**: The React-based video editing engine. 
* **`uploader.py`**: The master distribution script.
* **`linkedin_uploader.py` / `pinterest_uploader.py`**: Sub-modules for specific platform APIs.
* **`engagement_bot.py`**: The community manager AI.
* **`cover.jpg`**: Fallback thumbnail image.

---

## 4. Maintenance & Troubleshooting

1. **"The factory didn't post today"**
   * Go to GitHub -> Actions tab. Check the latest run log.
   * If an API Key expired (e.g., Meta Access Token), you must regenerate it in the Developer Portal and paste it back into GitHub Secrets.
2. **"The videos are too similar"**
   * Modify the `AI_PERSONAS` or the `pexel_queries` list inside `orchestrator/v32_dopamine_engine.py`.
3. **"I want to change the posting time"**
   * Edit the `cron:` schedule in `.github/workflows/autopilot_server.yml`. Remember that cron is in UTC time (IST minus 5.5 hours).

> [!IMPORTANT]
> This repository is now entirely cloud-native. Do not attempt to run it locally using `.bat` files. To trigger a test run, go to **GitHub > Actions > Run workflow**.
