import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const InfluencerAnalytics = () => {
  const urlParams = new URLSearchParams(window.location.search);
  const id = urlParams.get('id');
  const [influencer, setInfluencer] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [predictions, setPredictions] = useState({
    engagement: null,
    followers: null,
    likes: null,
    quality: null
  });
  useEffect(() => {
    const fetchPredictions = async () => {
      const response = await fetch('http://127.0.0.1:8000/prediction/predict_followers');
      await fetch('http://127.0.0.1:8000/newfollowers/predict?influencer_name=Influencer_3&months=6&output=forecast_animation.gif');
      const data = await response.json();
      setPredictions(prev => ({
        ...prev,
        followers: data
      }));
    };
  
    fetchPredictions();
  }, []);
  
  useEffect(() => {
    const fetchInfluencerData = async () => {
      try {
        setLoading(true);
        const response = await fetch(`http://127.0.0.1:8000/influencers/${id}`);
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data = await response.json();
        if (data.success && data.data) {
          setInfluencer(data.data);
          if (data.data.channel_info) {
            await fetchTrendData(data.data.channel_info);
          }
        } else {
          setError('Invalid data format received from API');
        }
      } catch (err) {
        setError(`Error fetching influencer data: ${err.message}`);
      } finally {
        setLoading(false);
      }
    };

    const fetchTrendData = async (username) => {
      if (!username) return;
      try {
        const trendResponse = await fetch(`http://127.0.0.1:8000/trends/${username}`);
        if (!trendResponse.ok) {
          throw new Error(`Failed to fetch trend data: ${trendResponse.status}`);
        }
        const trendData = await trendResponse.json();
        const metrics = ['engagement', 'followers', 'likes', 'quality_score'];
        for (const metric of metrics) {
          const regressionResponse = await fetch(`http://127.0.0.1:8000/analyze/regression/${metric}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(trendData),
          });
          if (regressionResponse.ok) {
            const regressionData = await regressionResponse.json();
            setPredictions(prev => ({
              ...prev,
              [metric === 'quality_score' ? 'quality' : metric]: regressionData
            }));
          }
        }
      } catch (err) {
        console.error('Error fetching trend data:', err);
      }
    };

    if (id) {
      fetchInfluencerData();
    } else {
      setError('No influencer ID provided');
      setLoading(false);
    }
  }, [id]);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center text-white theme-gradient">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-purple-500 mx-auto"></div>
          <p className="mt-4 text-gray-300">Loading influencer data...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center text-white theme-gradient">
        <div className="text-center">
          <p className="text-red-400">Error: {error}</p>
        </div>
      </div>
    );
  }

  if (!influencer) return null;

  const formatNumber = (value) => typeof value === 'number' ? value.toFixed(2) : value || 'N/A';

  return (
    <div className="min-h-screen text-white p-8 relative overflow-hidden theme-gradient">
      {/* Backgrounds */}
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

      {/* Main Content */}
      <div className="max-w-7xl mx-auto">
        {/* Profile Header */}
        <div className="flex flex-col md:flex-row items-start md:items-center gap-8 mb-12">
          <div className="w-32 h-32 rounded-full overflow-hidden border-4 border-purple-500/30">
            <img
              src={influencer.photo_url}
              alt={influencer.channel_info}
              className="w-full h-full object-cover"
              
            />
          </div>
          <div>
            <h1 className="text-4xl font-light mb-2">@{influencer.username}</h1>
            <p className="text-gray-400 mb-4">{influencer.country}</p>
            <div className="flex flex-wrap gap-4">
              {/* Basic Stats */}
              {[
                { label: 'Followers', value: influencer.followers },
                { label: 'Posts', value: influencer.posts },
                { label: 'Engagement Rate', value: influencer.engagement_rate }
              ].map((stat, idx) => (
                <div key={idx} className="bg-white/5 backdrop-blur-lg rounded-xl p-4 min-w-[200px]">
                  <p className="text-gray-400 text-sm">{stat.label}</p>
                  <p className="text-2xl font-medium">{stat.value}</p>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Analytics Section */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-12">
          {/* Influence Metrics */}
          <MetricCard title="Influence Metrics" items={[
            { label: 'Influence Score', value: formatNumber(influencer.influence_score) },
            { label: 'InfluenceIQ Score', value: formatNumber(influencer.influenceiq_score) },
            { label: 'Credibility Score', value: formatNumber(influencer.credibility_score) }
          ]} />
          {/* Engagement Metrics */}
          <MetricCard title="Engagement Metrics" items={[
            { label: 'Average Likes', value: influencer.avg_likes },
            { label: 'New Post Average Likes', value: influencer.new_post_avg_like },
            { label: 'Total Likes', value: influencer.total_likes }
          ]} />
          {/* Quality Metrics */}
          <MetricCard title="Quality Metrics" items={[
            { label: 'Engagement Quality Score', value: formatNumber(influencer.engagement_quality_score) },
            { label: 'Longevity Score', value: formatNumber(influencer.longevity_score) }
          ]} />
        </div>

        {/* Performance Charts */}
        <div className="bg-white/5 backdrop-blur-lg rounded-xl p-6 mb-12">
          <h3 className="text-lg font-medium mb-4">Performance Overview</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">

            {/* Followers Growth Chart */}
            <div className="bg-white/5 rounded-lg p-4">
              <h4 className="text-gray-400 text-sm mb-2">Followers Growth</h4>
              {predictions.followers ? (
                <img src="http://localhost:8000/static/forecast_animation_influencer_3.gif" alt="Forecast" />
              ) : (
                <p className="text-gray-400">Loading followers trend...</p>
              )}
            </div>

            {/* Other Metrics (you can similarly add charts for likes, engagement, quality) */}
          </div>
        </div>
      </div>

      {/* Floating Particles */}
      <FloatingParticles />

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

// Sub-components
const MetricCard = ({ title, items }) => (
  <div className="bg-white/5 backdrop-blur-lg rounded-xl p-6">
    <h3 className="text-lg font-medium mb-4">{title}</h3>
    <div className="space-y-4">
      {items.map((item, idx) => (
        <div key={idx}>
          <p className="text-gray-400 text-sm">{item.label}</p>
          <p className="text-xl font-medium">{item.value}</p>
        </div>
      ))}
    </div>
  </div>
);

const FloatingParticles = () => (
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
);

export default InfluencerAnalytics;
