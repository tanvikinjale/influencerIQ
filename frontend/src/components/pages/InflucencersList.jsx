import React, { useState } from 'react';
import { useInfluencers } from '../data/Context';
import { useNavigate } from 'react-router-dom';

const InfluencersListPage = () => {
  const { influencers, loading, error, pagination, fetchInfluencers } = useInfluencers();
  const [searchTerm, setSearchTerm] = useState('');
  const [localPage, setLocalPage] = useState(1);
  const navigate = useNavigate();
  console.log(influencers);

  // Filter influencers based on search term
  const filteredInfluencers = influencers.filter(influencer =>
    influencer.photo_url.toLowerCase().includes(searchTerm.toLowerCase()) ||
    (influencer.country && influencer.country.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  // Calculate total pages for client-side pagination
  const totalPages = Math.ceil(filteredInfluencers.length / pagination.limit);
  
  // Get current page items
  const getCurrentPageItems = () => {
    const startIndex = (localPage - 1) * pagination.limit;
    const endIndex = startIndex + pagination.limit;
    return filteredInfluencers.slice(startIndex, endIndex);
  };

  const handlePageChange = (newPage) => {
    if (newPage < 1 || newPage > totalPages) return;
    setLocalPage(newPage);
  };

  const handleServerPageChange = (newPage) => {
    fetchInfluencers(newPage, pagination.limit);
  };

  if (loading && pagination.page === 1) {
    return (
      <div className="min-h-screen text-white p-8 relative overflow-hidden theme-gradient flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-purple-500 mx-auto"></div>
          <p className="mt-4 text-gray-300">Loading influencers...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen text-white p-8 relative overflow-hidden theme-gradient flex items-center justify-center">
        <div className="text-center">
          <p className="text-red-400">Error: {error}</p>
          <button 
            onClick={() => fetchInfluencers(pagination.page, pagination.limit)}
            className="mt-4 px-4 py-2 bg-purple-600 rounded-lg hover:bg-purple-700 transition"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen text-white p-8 relative overflow-hidden theme-gradient">
      {/* Background Elements */}
      <div className="fixed inset-0 theme-gradient -z-10"></div>
      <div className="absolute top-1/4 -left-20 w-96 h-96 rounded-full bg-purple-900 opacity-10 blur-3xl -z-10"></div>
      <div className="absolute bottom-1/4 -right-20 w-96 h-96 rounded-full bg-blue-900 opacity-10 blur-3xl -z-10"></div>

      {/* Navigation */}
      <nav className="flex items-center justify-between mb-16 max-w-7xl mx-auto">
        <div className="flex items-center space-x-3">
          <div className="w-8 h-8 bg-purple-800 rounded-full flex items-center justify-center opacity-80">
            <span className="text-lg">I</span>
          </div>
          <span className="text-lg tracking-wider opacity-90">INFLUENCERIO</span>
        </div>
      </nav>

      {/* Page Header */}
      <div className="max-w-7xl mx-auto mb-8">
        <h1 className="text-3xl md:text-4xl font-light mb-3 tracking-wide opacity-95">INFLUENCERS LIST</h1>
        <div className="w-24 h-0.5 bg-purple-500 mb-4 opacity-60"></div>
        <p className="text-lg text-gray-300 max-w-2xl opacity-80">
          Showing {getCurrentPageItems().length} of {filteredInfluencers.length} influencers
          {searchTerm && ` matching "${searchTerm}"`}
        </p>
        
        {/* Search and Pagination Controls */}
        <div className="mt-6 flex flex-col sm:flex-row gap-4">
          <input
            type="text"
            placeholder="Search by name or country..."
            className="px-4 py-2 bg-white/5 rounded-lg border border-white/10 focus:outline-none focus:ring-2 focus:ring-purple-500 w-full max-w-md"
            value={searchTerm}
            onChange={(e) => {
              setSearchTerm(e.target.value);
              setLocalPage(1);
            }}
          />
          <div className="flex items-center gap-2">
            <span className="text-sm text-gray-400">Items per page:</span>
            <select 
              className="bg-white/5 border border-white/10 rounded px-2 py-1 text-sm"
              value={pagination.limit}
              onChange={(e) => {
                fetchInfluencers(1, parseInt(e.target.value));
                setLocalPage(1);
              }}
            >
              <option value="10">10</option>
              <option value="20">20</option>
              <option value="50">50</option>
              <option value="100">100</option>
              <option value="200">200</option>
            </select>
          </div>
        </div>
      </div>

      {/* Influencers Table */}
      <div className="max-w-7xl mx-auto overflow-x-auto">
        <div className="bg-white/5 backdrop-blur-lg rounded-xl border border-white/10 overflow-hidden">
          <table className="min-w-full divide-y divide-white/10">
            <thead className="bg-white/5">
              <tr>  {/*  here the css style can be defined in one single div and not to repeat in every th */}
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Rank</th>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Influencer</th>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Country</th>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Followers</th>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Posts</th>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Avg. Likes</th>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Engagement</th>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/10">
              {getCurrentPageItems().map((influencer) => (
                <tr key={influencer.rank || influencer.id} className="hover:bg-white/5 transition">
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-white">{influencer.rank}</td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex items-center">
                      <div className="flex-shrink-0 h-10 w-10 rounded-full overflow-hidden border border-white/10">
                        <img
                          className="h-full w-full object-cover"
                          src={influencer.photo_url || `https://unavatar.io/instagram/${influencer.channel_info}`}
                          alt={influencer.channel_info}
                      
                        />
                      </div>
                      <div className="ml-4">
                        <div className="text-sm font-medium text-white">@{influencer.username}</div>
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">{influencer.country || 'N/A'}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                    {influencer.followers >= 1000000 
                      ? `${(influencer.followers / 1000000).toFixed(1)}m` 
                      : influencer.followers >= 1000 
                        ? `${(influencer.followers / 1000).toFixed(1)}k` 
                        : influencer.followers}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">{influencer.posts}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                    {influencer.avg_likes >= 1000000 
                      ? `${(influencer.avg_likes / 1000000).toFixed(1)}m` 
                      : influencer.avg_likes >= 1000 
                        ? `${(influencer.avg_likes / 1000).toFixed(1)}k` 
                        : influencer.avg_likes}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                    {influencer.engagement_rate ? `${influencer.engagement_rate}%` : 'N/A'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                    <button
                      onClick={() => {
                        console.log('View Details clicked for influencer:', influencer);
                        console.log('Navigating to index:', influencer.index);
                        navigate(`/analytics/?id=${influencer.index}`);
                      }}
                      className="text-purple-400 hover:text-purple-300 transition"
                    >
                      View Details
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Pagination Controls */}
        <div className="flex flex-col sm:flex-row justify-between items-center mt-6 gap-4">
          <div className="text-sm text-gray-400">
            Showing {((localPage - 1) * pagination.limit) + 1} to{' '}
            {Math.min(localPage * pagination.limit, filteredInfluencers.length)} of{' '}
            {filteredInfluencers.length} results
          </div>
          
          <div className="flex gap-2">
            <button
              onClick={() => handlePageChange(localPage - 1)}
              disabled={localPage === 1}
              className="px-4 py-2 bg-purple-600/30 rounded-lg border border-purple-500/30 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Previous
            </button>
            
            <div className="flex items-center gap-1">
              {Array.from({ length: Math.min(5, totalPages) }).map((_, i) => {
                let pageNum;
                if (totalPages <= 5) {
                  pageNum = i + 1;
                } else if (localPage <= 3) {
                  pageNum = i + 1;
                } else if (localPage >= totalPages - 2) {
                  pageNum = totalPages - 4 + i;
                } else {
                  pageNum = localPage - 2 + i;
                }
                
                return (
                  <button
                    key={pageNum}
                    onClick={() => handlePageChange(pageNum)}
                    className={`w-10 h-10 rounded-full flex items-center justify-center ${
                      localPage === pageNum 
                        ? 'bg-purple-600 text-white' 
                        : 'bg-white/5 hover:bg-white/10'
                    }`}
                  >
                    {pageNum}
                  </button>
                );
              })}
              
              {totalPages > 5 && localPage < totalPages - 2 && (
                <span className="px-2">...</span>
              )}
              
              {totalPages > 5 && localPage < totalPages - 2 && (
                <button
                  onClick={() => handlePageChange(totalPages)}
                  className={`w-10 h-10 rounded-full flex items-center justify-center ${
                    localPage === totalPages 
                      ? 'bg-purple-600 text-white' 
                      : 'bg-white/5 hover:bg-white/10'
                  }`}
                >
                  {totalPages}
                </button>
              )}
            </div>
            
            <button
              onClick={() => handlePageChange(localPage + 1)}
              disabled={localPage === totalPages}
              className="px-4 py-2 bg-purple-600/30 rounded-lg border border-purple-500/30 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Next
            </button>
          </div>
        </div>
      </div>

      {/* Floating particles */}
      <div className="absolute top-0 left-0 w-full h-full overflow-hidden -z-20">
        {[...Array(15)].map((_, i) => (
          <div 
            key={i}
            className="absolute rounded-full bg-white/5"
            style={{
              width: `${Math.random() * 6 + 3}px`,
              height: `${Math.random() * 6 + 3}px`,
              top: `${Math.random() * 100}%`,
              left: `${Math.random() * 100}%`,
              animation: `float ${Math.random() * 15 + 15}s linear infinite`,
              animationDelay: `${Math.random() * 5}s`
            }}
          />
        ))}
      </div>

      {/* Global Styles */}
      <style jsx global>{`
        @keyframes float {
          0% { transform: translateY(0) translateX(0); opacity: 0.8; }
          100% { transform: translateY(-100vh) translateX(20px); opacity: 0; }
        }
        
        .theme-gradient {
          background: linear-gradient(135deg, #1a2a4f 0%, #3a1a5a 35%, #1a243f 65%, #2d1d47 85%, #221a33 100%);
        }
      `}</style>
    </div>
  );
};

export default InfluencersListPage;