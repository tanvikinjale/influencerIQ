from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
import json
import os
from pathlib import Path
import requests


router = APIRouter()


BASE_URL = "https://www.googleapis.com/youtube/v3"
# YOUTUBE_API_KEY = "AIzaSyCSkkbam5DCCq2aOIfoWxGWtvPgsUPuDmU"
YOUTUBE_API_KEY = "AIzaSyAGzED9S1a-M8lqUEaqqlIedyDWorAjT8g"




@router.get("/analyze/{channel_id}")
def analyze_channel(channel_id: str):
    """Fetch channel data, calculate engagement rate, and return base rating."""
    # 1️⃣ Get basic channel statistics
    channel_url = f"{BASE_URL}/channels?part=snippet,statistics&id={channel_id}&key={YOUTUBE_API_KEY}"
    channel_res = requests.get(channel_url).json()

    if "items" not in channel_res or len(channel_res["items"]) == 0:
        raise HTTPException(status_code=404, detail="Channel not found")

    channel_data = channel_res["items"][0]
    snippet = channel_data["snippet"]
    stats = channel_data["statistics"]

    channel_info = {
        "title": snippet["title"],
        "description": snippet.get("description", ""),
        "subscribers": int(stats.get("subscriberCount", 0)),
        "views": int(stats.get("viewCount", 0)),
        "videos": int(stats.get("videoCount", 0)),
        "thumbnail": snippet["thumbnails"]["default"]["url"],
    }

    # 2️⃣ Fetch latest videos
    search_url = f"{BASE_URL}/search?key={YOUTUBE_API_KEY}&channelId={channel_id}&part=id&order=date&maxResults=10"
    search_res = requests.get(search_url).json()
    video_ids = [item["id"]["videoId"] for item in search_res.get("items", []) if "videoId" in item["id"]]

    if not video_ids:
        raise HTTPException(status_code=404, detail="No videos found")

    videos_url = f"{BASE_URL}/videos?part=snippet,statistics&id={','.join(video_ids)}&key={YOUTUBE_API_KEY}"
    videos_res = requests.get(videos_url).json()

    total_likes = total_comments = total_views = 0
    videos_list = []

    for v in videos_res.get("items", []):
        stats = v["statistics"]
        likes = int(stats.get("likeCount", 0))
        comments = int(stats.get("commentCount", 0))
        views = int(stats.get("viewCount", 1))
        total_likes += likes
        total_comments += comments
        total_views += views

        videos_list.append({
            "id": v["id"],
            "title": v["snippet"]["title"],
            "thumbnail": v["snippet"]["thumbnails"]["medium"]["url"],
            "likes": likes,
            "comments": comments,
            "views": views,
            "publishedAt": v["snippet"]["publishedAt"],
        })

    # 3️⃣ Calculate engagement rate
    engagement_rate = ((total_likes + total_comments) / total_views) * 100 if total_views else 0

    # 4️⃣ Determine base rating
    if engagement_rate > 6:
        base_rating = "Excellent"
    elif engagement_rate > 4:
        base_rating = "Good"
    elif engagement_rate > 2:
        base_rating = "Average"
    else:
        base_rating = "Low"

    return {
        "success": True,
        "channel_info": channel_info,
        "videos": videos_list,
        "engagement_rate": round(engagement_rate, 2),
        "base_rating": base_rating
    }
