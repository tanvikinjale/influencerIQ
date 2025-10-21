import { createContext, useContext, useState } from "react";
import axios from "axios";

// Create Context
const YouTubeContext = createContext();

// Hook
export const useYouTube = () => useContext(YouTubeContext);

// API Key
const YOUTUBE_API_KEY = "AIzaSyAObHeyLH8-1wdfXcf35bmvQ5AsLyRf3xw";

export const YouTubeProvider = ({ children }) => {
  const [channels, setChannels] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedYoutuber, setSelectedYoutuber] = useState(null);

  // Search + auto-set selectedYoutuber
  const searchYouTube = async (query) => {
    if (!query) return;
    setLoading(true);

    try {
      const response = await axios.get("https://www.googleapis.com/youtube/v3/search", {
        params: {
          part: "snippet",
          q: query,
          key: YOUTUBE_API_KEY,
          maxResults: 10,
          type: "channel",
        },
      });

      const fetchedChannels = response.data.items.map((item) => ({
        channelId: item.id.channelId,
        title: item.snippet.title,
        description: item.snippet.description,
        image: item.snippet.thumbnails.high.url,
        tags: [],
        rating: 0,
        price: "100",
        subscribers: 0,
        frequency: "Weekly",
      }));

      setChannels(fetchedChannels);

      // ✅ Automatically set the first channel as selected
      if (fetchedChannels.length > 0) {
        setSelectedYoutuber(fetchedChannels[0]);
      }

    } catch (error) {
      console.error("Error fetching YouTube channel data:", error);
      setChannels([]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <YouTubeContext.Provider
      value={{
        channels,
        loading,
        searchYouTube,
        selectedYoutuber,
        setSelectedYoutuber,
      }}
    >
      {children}
    </YouTubeContext.Provider>
  );
};
