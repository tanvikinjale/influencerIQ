from fastapi import APIRouter, HTTPException
from typing import List
import requests
import math
import re
import os
from dotenv import load_dotenv
load_dotenv()

router = APIRouter()

# ✅ YouTube API config
BASE_URL = "https://www.googleapis.com/youtube/v3"
# YOUTUBE_API_KEY = "AIzaSyAccFIbljOf4LP0gE47NJCyxxzTH7WgGEQ"
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")


# ✅ Sponsorship detection keywords
SPONSOR_KEYWORDS = [
    "sponsored by", "coupon code", "discount code", "use code", "affiliate link",
    "partnered with", "brought to you by", "promotion", "check out our sponsor",
    "exclusive deal", "Use code", "10%", "20%", "15%", "supported by", "15% off",
    "#ad", "sponsored", "partner", "#affiliate", "#brandambassador"
]


# ✅ Function: detect sponsorship in description
def check_sponsorship(description: str) -> bool:
    return any(re.search(rf"\b{k}\b", description, re.IGNORECASE) for k in SPONSOR_KEYWORDS)


# ✅ Function: compute base rating (based on likes, dislikes, engagement, subscribers)
def calculate_base_rating(likes: int, dislikes: int, views: int, subscribers: int) -> float:
    maxSubs = 10_000_000
    S = math.log(subscribers + 1) / math.log(maxSubs)  # Subscriber score (0–1)
    E = (likes + dislikes) / views if views > 0 else 0  # Engagement score
    L = likes / (likes + dislikes + 1)  # Like ratio
    baseRating = (0.1 * S + 0.1 * E + 0.1 * L) * 5  # Scale to 1–5
    return baseRating


# ✅ Function: analyze toxicity (calls /comments/analyze_sentiment with channel_id)
def analyze_toxicity(channel_id: str):
    """
    Sends the channel_id to local sentiment analysis API,
    which handles fetching and analyzing comments internally.
    """
    try:
        res = requests.post(
            "http://localhost:8000/comments/analyze_sentiment",
            json={"channel_id": channel_id},   # ✅ Send channel_id, not comments
            timeout=30
        )

        if res.status_code == 200:
            data = res.json()
            return data.get("sentiment_counts", {"negative": 0, "neutral": 0, "positive": 0})

        print(f"⚠ Sentiment service error: {res.status_code} - {res.text}")
        return {"negative": 0, "neutral": 0, "positive": 0}

    except requests.exceptions.Timeout:
        print("⚠ Sentiment analysis request timed out.")
    except requests.exceptions.ConnectionError:
        print("⚠ Could not connect to sentiment analysis service at localhost:8000.")
    except Exception as e:
        print("⚠ Sentiment analysis failed:", e)

    # Fallback if anything fails
    return {"negative": 0, "neutral": 0, "positive": 0}


# ✅ Main route: fetch channel data, calculate all ratings
@router.get("/analyze/{channel_id}")
def analyze_channel(channel_id: str):
    """Fetch channel data + videos + sponsorship + toxicity + final rating."""
    
    # Step 1️⃣ - Channel Info
    channel_url = f"{BASE_URL}/channels?part=snippet,statistics&id={channel_id}&key={YOUTUBE_API_KEY}"
    channel_res = requests.get(channel_url).json()

    if "items" not in channel_res or len(channel_res["items"]) == 0:
        raise HTTPException(status_code=404, detail="Channel not found")

    channel_data = channel_res["items"][0]
    snippet = channel_data["snippet"]
    stats = channel_data["statistics"]

    subscribers = int(stats.get("subscriberCount", 0))
    channel_info = {
        "title": snippet["title"],
        "description": snippet.get("description", ""),
        "subscribers": subscribers,
        "views": int(stats.get("viewCount", 0)),
        "videos": int(stats.get("videoCount", 0)),
        "thumbnail": snippet["thumbnails"]["default"]["url"],
    }

    # Step 2️⃣ - Latest videos
    search_url = f"{BASE_URL}/search?key={YOUTUBE_API_KEY}&channelId={channel_id}&part=id&order=date&maxResults=10"
    search_res = requests.get(search_url).json()
    video_ids = [item["id"]["videoId"] for item in search_res.get("items", []) if "videoId" in item["id"]]

    if not video_ids:
        raise HTTPException(status_code=404, detail="No videos found")

    videos_url = f"{BASE_URL}/videos?part=snippet,statistics&id={','.join(video_ids)}&key={YOUTUBE_API_KEY}"
    videos_res = requests.get(videos_url).json()

    videos_list = []
    total_likes = total_dislikes = total_views = total_comments = 0
    has_sponsorship = False

    # Step 3️⃣ - Process each video
    for v in videos_res.get("items", []):
        vid_stats = v["statistics"]
        snippet = v["snippet"]
        likes = int(vid_stats.get("likeCount", 0))
        dislikes = 0
        views = int(vid_stats.get("viewCount", 1))
        comments = int(vid_stats.get("commentCount", 0)) if "commentCount" in vid_stats else 0

        description = snippet.get("description", "")
        if check_sponsorship(description):
            has_sponsorship = True

        total_likes += likes
        total_dislikes += dislikes
        total_views += views
        total_comments += comments

        videos_list.append({
            "id": v["id"],
            "title": snippet["title"],
            "thumbnail": snippet["thumbnails"]["medium"]["url"],
            "likes": likes,
            "views": views,
            "comments": comments,
            "publishedAt": snippet["publishedAt"],
            "sponsored": check_sponsorship(description)
        })

    # Step 4️⃣ - Calculate Ratings
    base_rating = calculate_base_rating(total_likes, total_dislikes, total_views, subscribers)
    toxicity_data = analyze_toxicity(channel_id)  # ✅ Uses internal comment fetcher

    # ✅ Engagement rate (%): (likes + comments) / views * 100
    engagement_rate = ((total_likes + total_comments) / total_views * 100) if total_views > 0 else 0
    engagement_rate = round(engagement_rate, 2)

    # Toxicity penalty = negative comment percentage
    total_comments_toxic = sum(toxicity_data.values()) or 1
    toxicity_penalty = toxicity_data.get("negative", 0) / total_comments_toxic
    sponsorship_penalty = 1 if has_sponsorship else 0

    # Final rating (1–5)
    raw_final_rating = base_rating + sponsorship_penalty - toxicity_penalty
    final_rating = max(1, min(5, round(raw_final_rating)))

    return {
        "success": True,
        "channel_info": channel_info,
        "videos": videos_list,
        "engagement_rate": engagement_rate,  # ✅ Added correctly
        "base_rating": round(base_rating, 2),
        "sponsorship_penalty": sponsorship_penalty,
        "toxicity_penalty": round(toxicity_penalty * 10, 2),
        "final_rating": final_rating
    }
