import { useState } from "react";
import { useYouTube } from "../data/ContextYoutube";
import { useNavigate } from "react-router-dom";

const SearchBar = () => {
  const [query, setQuery] = useState("michel choi");
  const { searchYouTube } = useYouTube();
  const navigate = useNavigate();

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!query) return;
    await searchYouTube(query);
   
  };

  return (
    <form onSubmit={handleSearch} className="flex gap-2 justify-center p-4 w-full">
      <input
        type="text"
        placeholder="Search a YouTuber or Topic..."
        className="border border-gray-300 p-2 rounded w-2/3"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
      />
      <button type="submit" className="bg-red-600 text-white px-4 py-2 rounded">
        Search
      </button>
    </form>
  );
};

export default SearchBar;
