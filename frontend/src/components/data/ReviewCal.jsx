import React, { useEffect, useState } from "react";
import { useYouTube } from "./YouTubeContext";
import { calculateFinalRating } from "./Ratingcal";

const ReviewCard = () => {
  const { selectedYoutuber } = useYouTube();
  const [videos, setVideos] = useState([]);
  const [comments, setComments] = useState([]);
  const [finalRating, setFinalRating] = useState(null);
  const [subscriberCount, setSubscriberCount] = useState(null);

  useEffect(() => {
    if (!selectedYoutuber) return;

    const fetchVideos = async () => {
      try {
        const API_URL = `https://www.googleapis.com/youtube/v3/search?part=snippet&channelId=${selectedYoutuber.channelId}&maxResults=10&order=date&type=video&key=AIzaSyD_-S9IdvetvvaVBi09Ycgv50vwgnFp9Kc`;
        const response = await fetch(API_URL);
        if (!response.ok) throw new Error("Failed to fetch videos");
        const data = await response.json();

        const videoIds = data.items.map((video) => video.id.videoId).join(",");

        if (!videoIds) return;

        const VIDEO_DETAILS_URL = `https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics&id=${videoIds}&key=AIzaSyD_-S9IdvetvvaVBi09Ycgv50vwgnFp9Kc`;
        const videoDetailsResponse = await fetch(VIDEO_DETAILS_URL);
        if (!videoDetailsResponse.ok) throw new Error("Failed to fetch video details");
        const videoData = await videoDetailsResponse.json();

        setVideos(videoData.items || []);
        fetchComments(videoData.items);
      } catch (error) {
        console.error("Error fetching videos:", error);
      }
    };

    const fetchComments = async (videoList) => {
      const commentsData = [];
      for (const video of videoList) {
        try {
          const COMMENT_API_URL = `https://www.googleapis.com/youtube/v3/commentThreads?part=snippet&videoId=${video.id}&maxResults=10&key=AIzaSyD_-S9IdvetvvaVBi09Ycgv50vwgnFp9Kc`;
          const response = await fetch(COMMENT_API_URL);
          if (!response.ok) throw new Error("Failed to fetch comments");
          const data = await response.json();
          commentsData.push({ videoId: video.id, comments: data.items || [] });
        } catch (error) {
          console.error("Error fetching comments for video:", video.id, error);
        }
      }
      setComments(commentsData);
    };

    fetchVideos();
  }, [selectedYoutuber]);

  useEffect(() => {
    if (!selectedYoutuber) return;
    const fetchSubscriberCount = async () => {
      try {
        const CHANNEL_API_URL = `https://www.googleapis.com/youtube/v3/channels?part=statistics&id=${selectedYoutuber.channelId}&key=AIzaSyD_-S9IdvetvvaVBi09Ycgv50vwgnFp9Kc`;
        const response = await fetch(CHANNEL_API_URL);
        if (!response.ok) throw new Error("Failed to fetch channel data");
        const data = await response.json();
        const subscribers = data.items?.[0]?.statistics?.subscriberCount;
        setSubscriberCount(subscribers);
      } catch (error) {
        console.error("Error fetching subscriber count:", error);
      }
    };
    fetchSubscriberCount();
  }, [selectedYoutuber]);

  useEffect(() => {
    if (videos.length > 0 && comments.length > 0 && subscriberCount) {
      const videoData = videos.map((video) => ({
        id: video.id,
        description: video.snippet.description,
        likes: parseInt(video.statistics?.likeCount || "0", 10),
        dislikes: parseInt(video.statistics?.dislikeCount || "0", 10),
        comments:
          comments.find((c) => c.videoId === video.id)?.comments.map(
            (comment) => comment.snippet.topLevelComment.snippet.textDisplay
          ) || [],
        uploadDate: video.snippet.publishedAt,
      }));

      calculateFinalRating(videoData, parseInt(subscriberCount, 10)).then(setFinalRating);
    }
  }, [videos, comments, subscriberCount]);

  if (!selectedYoutuber) {
    return <p className="text-center text-gray-500">No YouTuber selected</p>;
  }

  return (
    <div className="bg-white shadow-lg rounded-2xl p-4 w-[1200px] mx-[10%] my-8">
      <div className="flex items-center space-x-3">
        <img
          src={selectedYoutuber.image}
          alt={selectedYoutuber.title}
          className="w-12 h-12 rounded-full"
        />
        <div className="flex-1">
          <h3 className="font-semibold text-lg">{selectedYoutuber.title}</h3>
        </div>
        <div className="text-gray-500 text-sm">
          <span>{subscriberCount || selectedYoutuber.subscribers} Subscribers</span>
        </div>
      </div>
      <p className="font-semibold mt-2">{selectedYoutuber.description}</p>

      {finalRating && (
        <div className="mt-4">
          <h3 className="text-lg font-semibold">Final Rating:</h3>
          <p>Base Rating: {finalRating.baseRating}</p>
          <p>Sponsorship: {finalRating.sponsorshipPenalty}</p>
          <p>Toxicity Penalty: {finalRating.toxicityPenalty}</p>
          <p className="text-blue-700 font-bold">Final Rating: {finalRating.finalRating}</p>
        </div>
      )}

      <h3 className="text-lg font-semibold mt-4">Latest Videos:</h3>
      <div className="grid grid-cols-2 gap-4">
        {videos.length > 0 ? (
          videos.map((video) => (
            <div key={video.id} className="bg-gray-100 p-2 rounded-lg">
              <img
                src={video.snippet.thumbnails?.medium?.url || "https://via.placeholder.com/150"}
                alt={video.snippet.title}
                className="w-full h-32 object-cover rounded-lg"
              />
              <p className="text-sm font-medium mt-2">{video.snippet.title}</p>
              <p className="text-sm text-gray-600">
                👍 {video.statistics?.likeCount || 0} 👎 {video.statistics?.dislikeCount || 0}
              </p>
              <p className="text-sm text-gray-600">
                📅 {new Date(video.snippet.publishedAt).toDateString()}
              </p>
            </div>
          ))
        ) : (
          <p className="text-sm text-gray-500">No videos available</p>
        )}
      </div>
    </div>
  );
};

export default ReviewCard;
