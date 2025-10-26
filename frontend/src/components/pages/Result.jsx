import React, { useEffect, useState } from "react";
import { motion } from "framer-motion";
import axios from "axios";
import { useYouTube } from "../data/ContextYoutube";

const Results = () => {
  const { selectedYoutuber } = useYouTube();
  const [data, setData] = useState(null);
  const [categoryData, setCategoryData] = useState(null);
  const [sentimentChart, setSentimentChart] = useState(null);



  useEffect(() => {
    if (!selectedYoutuber) return;

    const fetchData = async () => {
      try {
        const res = await axios.get(`http://localhost:8000/influencers/analyze/${selectedYoutuber.channelId}`);
        setData(res.data);

        const categoryRes = await axios.post(
          `http://localhost:8000/category/analyze_category`,
          { channel_id: selectedYoutuber.channelId }
        );
        setCategoryData(categoryRes.data);

         // Fetch sentiment distribution
        const sentimentRes = await axios.post(
          "http://localhost:8000/comments/analyze_sentiment",
          { channel_id: selectedYoutuber.channelId }
        );
        setSentimentChart(
          `data:image/png;base64,${sentimentRes.data.sentiment_distribution_chart}`
        );

      } catch (error) {
        console.error("Error fetching channel data:", error);
      }
    };

    fetchData();
  }, [selectedYoutuber]);

  if (!selectedYoutuber)
    return <p className="text-center text-gray-400">No YouTuber selected</p>;

  if (!data || !categoryData)
    return <p className="text-center text-gray-400">Loading channel details...</p>;

  const { channel_info, videos, engagement_rate, base_rating,sponsorship_penalty,toxicity_penalty,final_rating } = data;
  const { category_distribution_chart } = categoryData;


  return (
    <motion.div
      className="max-w mx-auto p-6 rounded-3xl bg-white/5 backdrop-blur-md border border-white/10 shadow-2xl text-white"
      initial={{ opacity: 0, y: 30 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.8 }}
    >
      <div className="flex items-center gap-4 mb-6">
        <img
          src={channel_info.thumbnail}
          alt={channel_info.title}
          className="w-14 h-14 rounded-full"
        />
        <div>
          <h3 className="text-xl font-semibold">{channel_info.title}</h3>
          <p className="text-sm text-gray-300">
            {channel_info.subscribers.toLocaleString()} Subscribers
          </p>
        </div>
      </div>

      <p className="text-gray-300 mb-6">{channel_info.description}</p>

      <div className="flex flex-col sm:flex-row gap-4 mb-8">
        <div className="flex-1 bg-gradient-to-br from-white/5 to-white/3 p-4 rounded-2xl border border-white/10 shadow-lg">
          <p className="text-sm text-gray-300">Engagement Rate</p>
          <p className="text-xl font-bold text-white mt-2">
            {engagement_rate}%
          </p>
        </div>
        <div className="flex-1 bg-gradient-to-br from-white/5 to-white/3 p-4 rounded-2xl border border-white/10 shadow-lg">
          <p className="text-sm text-blue-200">Base Rating</p>
          <p className="text-2xl font-extrabold text-blue-100 mt-2">
            {base_rating}
          </p>
        </div>
        <div className="flex-1 bg-gradient-to-br from-white/5 to-white/3 p-4 rounded-2xl border border-white/10 shadow-lg">
          <p className="text-sm text-blue-200">Sponsorship Penalty</p>
          <p className="text-2xl font-extrabold text-blue-100 mt-2">
            {sponsorship_penalty}
          </p>
        </div>
        <div className="flex-1 bg-gradient-to-br from-white/5 to-white/3 p-4 rounded-2xl border border-white/10 shadow-lg">
          <p className="text-sm text-blue-200">Toxicity Penalty</p>
          <p className="text-2xl font-extrabold text-blue-100 mt-2">
            {toxicity_penalty}
          </p>
        </div>
         <div className="flex-1 bg-gradient-to-br from-white/5 to-white/3 p-4 rounded-2xl border border-white/10 shadow-lg">
          <p className="text-sm text-blue-200">Final Rating</p>
          <p className="text-2xl font-extrabold text-blue-100 mt-2">
            {final_rating}
          </p>
        </div>
      </div>
      {/* --- Category Distribution Chart (from /analyze_category) --- */}
      <div className="flex flex-col md:flex-row gap-6 mb-8">
        {categoryData && (
          <div className="flex-1 bg-white/5 p-4 rounded-2xl border border-white/10 shadow-lg">
            <h4 className="text-sm text-gray-300 mb-2">Category Distribution</h4>
            <img
                src={`data:image/png;base64,${categoryData.category_distribution_chart}`}
                alt="Category Distribution"
                className="rounded-xl"
              />
          </div>
        )}
        {sentimentChart && (
          <div className="flex-1 bg-white/5 p-4 rounded-2xl border border-white/10 shadow-lg">
            <h4 className="text-sm text-gray-300 mb-2">Sentiment Distribution</h4>
            <img src={sentimentChart} alt="Sentiment Distribution" className="rounded-xl" />
          </div>  
        )}
      </div>
      
      <h3 className="text-lg font-semibold mb-4">Latest Videos:</h3>
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6">
        {videos.map((video) => (
          <motion.div
            key={video.id}
            className="bg-white/10 p-4 rounded-2xl shadow-inner hover:shadow-lg transition duration-300"
            whileHover={{ scale: 1.02 }}
          >
            <img
              src={video.thumbnail}
              alt={video.title}
              className="w-full h-40 object-cover rounded-xl mb-2"
            />
            <p className="text-sm font-medium mb-1">{video.title}</p>
            <p className="text-xs text-gray-300">
              👍 {video.likes} &nbsp;&nbsp; 💬 {video.comments} &nbsp;&nbsp; 👁 {video.views}
            </p>
            <p className="text-xs text-gray-400">
              {new Date(video.publishedAt).toDateString()}
            </p>
          </motion.div>
        ))}
      </div>
    </motion.div>
  );
};

export default Results;
