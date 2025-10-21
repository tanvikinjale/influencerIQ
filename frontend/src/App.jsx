import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import LandingPage from './components/pages/LandingPage';
import ServicesPage from './components/pages/ServicesPage';
import TopInfluencerPage from './components/pages/TopInfluencerPage';
import InfluencerAnalytics from './components/pages/InfluencerAnalytics';
import { InfluencerProvider } from './components/data/Context';
import InflucencersList from './components/pages/InflucencersList';
import Home from './components/pages/Home';
import Results from './components/pages/Result';
import { YouTubeProvider } from './components/data/ContextYoutube';
import './App.css';

function App() {
  return (
    <InfluencerProvider>
      <YouTubeProvider> {/* ✅ Wrap whole app or relevant parts here */}
        <Router>
          <Routes>
            <Route
              path="/"
              element={
                <>
                  <LandingPage />
                  <ServicesPage />
                  <TopInfluencerPage />
                </>
              }
            />
            <Route path="/analytics" element={<InfluencerAnalytics />} />
            <Route path="/influencers" element={<InflucencersList />} />
            <Route path="/analytics/:id" element={<InfluencerAnalytics />} />
            <Route path="/home" element={<Home />} />
            <Route path="/results" element={<Results />} />
          </Routes>
        </Router>
      </YouTubeProvider>
    </InfluencerProvider>
  );
}

export default App;
