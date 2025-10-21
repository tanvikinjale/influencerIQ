import React, { useState, useEffect } from 'react';

const TopInfluencersPage = () => {
  const [influencers, setInfluencers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    // Simulate API call with timeout
    const fetchTopInfluencers = async () => {
      try {
        // Simulate network delay
        await new Promise(resolve => setTimeout(resolve, 800));
        
        // Dummy data that matches your component's expected structure
        const dummyData = [
          {
            rank: 1,
            username: "cristiano",
            followers: 475800000,
            engagement_rate: 1.39,
            country: "Spain",
            photo_url: "https://unavatar.io/instagram/cristiano",
            id: 1
          },
          {
            rank: 2,
            username: "kyliejenner",
            followers: 366200000,
            engagement_rate: 1.62,
            country: "United States",
            photo_url: "https://unavatar.io/instagram/kyliejenner",
            id: 2
          },
          {
            rank: 3,
            username: "leomessi",
            followers: 357300000,
            engagement_rate: 1.24,
            country: "Argentina",
            photo_url: "https://unavatar.io/instagram/leomessi",
            id: 3
          },
          {
            rank: 4,
            username: "selenagomez",
            followers: 342700000,
            engagement_rate: 0.97,
            country: "United States",
            photo_url: "https://unavatar.io/instagram/selenagomez",
            id: 4
          }
        ];

        setInfluencers(dummyData);
        setLoading(false);
      } catch (err) {
        setError(err.message);
        setLoading(false);
      }
    };

    fetchTopInfluencers();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen text-white p-8 relative overflow-hidden theme-gradient flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-purple-500 mx-auto"></div>
          <p className="mt-4 text-gray-300">Loading top influencers...</p>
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
            onClick={() => window.location.reload()}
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
      <nav className="flex items-center mb-16 max-w-7xl mx-auto">
        <div className="flex items-center space-x-3">
          <div className="w-8 h-8 bg-purple-800 rounded-full flex items-center justify-center opacity-80">
            <span className="text-lg">I</span>
          </div>
          <span className="text-lg tracking-wider opacity-90">INFLUENCERIO</span>
        </div>
      </nav>
 
      {/* Page Header */}
      <div className="max-w-7xl mx-auto text-center mb-20">
        <h1 className="text-3xl md:text-4xl font-light mb-3 tracking-wide opacity-95">TOP INFLUENCERS</h1>
        <div className="w-24 h-0.5 bg-purple-500 mx-auto mb-4 opacity-60"></div>
        <p className="text-lg text-gray-300 max-w-2xl mx-auto opacity-80">
          The most influential voices ranked by our algorithm
        </p>
      </div>

      {/* Influencers Grid */}
      <div className="max-w-6xl mx-auto grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 px-4">
        {influencers.map((influencer) => (
          <div 
            key={influencer.rank}
            className="influencer-card rounded-xl p-5 border border-white/5 hover:border-white/10 transition-all"
          >
            {/* Rank Badge */}
            <div className="absolute top-4 left-4 bg-gradient-to-r from-purple-600 to-blue-600 text-white w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold">
              {influencer.followers >= 10000000 ? 'A+' : 
                influencer.followers >= 5000000 ? 'A' :
                influencer.followers >= 1000000 ? 'B' :
                influencer.followers >= 500000 ? 'C' :
                influencer.followers >= 100000 ? 'D' : 'E'}
            </div>
            
            {/* Profile Image Placeholder */}
            <div className="w-32 h-32 mx-auto mb-5 bg-gradient-to-br from-purple-500/20 to-blue-500/20 rounded-full flex items-center justify-center overflow-hidden border border-white/10">
              {influencer.photo_url ? (
                <img 
                  src={influencer.photo_url} 
                  alt={influencer.username}
                  className="w-full h-full object-cover"
                  onError={(e) => {
                    e.target.src = `https://unavatar.io/instagram/${influencer.username}`;
                  }}
                />
              ) : (
                <span className="text-2xl font-light">
                  {influencer.username.split(' ').map(n => n[0]).join('')}
                </span>
              )}
            </div>
            
            {/* Username */}
            <h3 className="text-xl text-center mb-1 font-medium tracking-wide">
              @{influencer.username}
            </h3>
            
            {/* Stats */}
            <div className="mt-4 space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-gray-400">Followers:</span>
                <span className="font-medium">
                  {(influencer.followers / 1000000).toFixed(1)}M
                </span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-400">Engagement:</span>
                <span className="font-medium">
                  {influencer.engagement_rate}%
                </span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-400">Country:</span>
                <span className="font-medium">
                  {influencer.country}
                </span>
              </div>
            </div>
            
            {/* View Button */}
            <button 
              onClick={() => {
                localStorage.setItem('selectedInfluencerId', influencer.id);
                window.location.href = `/analytics?id=${influencer.id}`;
              }} 
              className="mt-6 w-full py-2 bg-gradient-to-r from-purple-600/30 to-blue-600/30 rounded-lg text-sm hover:from-purple-600/40 hover:to-blue-600/40 transition"
            >
              View Profile
            </button>
          </div>
        ))}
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
        
        .influencer-card {
          background: rgba(255, 255, 255, 0.03);
          backdrop-filter: blur(12px);
          position: relative;
        }
      `}</style>
    </div>
  );
};

export default TopInfluencersPage;