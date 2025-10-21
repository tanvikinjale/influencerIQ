import React, { useEffect } from 'react';
import { motion } from 'framer-motion';

const LandingPage = () => {
  useEffect(() => {
    // Dynamically load the Spline viewer script
    const script = document.createElement('script');
    script.type = 'module';
    script.src = 'https://unpkg.com/@splinetool/viewer@1.9.82/build/spline-viewer.js';
    document.body.appendChild(script);

    return () => {
      document.body.removeChild(script);
    };
  }, []);

  return (
    <motion.div 
      className="min-h-screen text-white p-8 relative overflow-hidden"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.8 }}
    >
      {/* Global Styles */}
      <style jsx global>{`
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
        
        body {
          font-family: 'Inter', sans-serif;
          margin: 0;
          padding: 0;
          box-sizing: border-box;
        }
        
        .theme-gradient {
          background: linear-gradient(135deg, #1d3263 0%, #442063 35%, #1f2d51 65%, #342557 85%, #2b233c 100%);
        }
        
        .button-gradient {
          background: linear-gradient(90deg, #8B5CF6 0%, #3B82F6 100%);
        }
        
        .glow-effect {
          box-shadow: 0 0 15px rgba(139, 92, 246, 0.5);
        }

        /* Spline viewer customization */
        spline-viewer {
          width: 100%;
          height: 100%;
          border-radius: 24px;
          overflow: hidden;
          background: transparent !important;
        }
      `}</style>
      
      {/* Background Elements */}
      <motion.div 
        className="fixed inset-0 theme-gradient -z-10"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 1 }}
      ></motion.div>
      <motion.div 
        className="absolute top-1/4 -left-20 w-96 h-96 rounded-full bg-purple-900 opacity-20 blur-3xl -z-10"
        animate={{
          scale: [1, 1.1, 1],
          opacity: [0.2, 0.3, 0.2],
        }}
        transition={{
          duration: 4,
          repeat: Infinity,
          ease: "easeInOut"
        }}
      ></motion.div>
      <motion.div 
        className="absolute bottom-1/4 -right-20 w-96 h-96 rounded-full bg-blue-900 opacity-20 blur-3xl -z-10"
        animate={{
          scale: [1, 1.1, 1],
          opacity: [0.2, 0.3, 0.2],
        }}
        transition={{
          duration: 4,
          repeat: Infinity,
          ease: "easeInOut",
          delay: 2
        }}
      ></motion.div>

      {/* Navigation */}
      <motion.nav 
        className="flex items-center mb-16 max-w-7xl mx-auto"
        initial={{ y: -20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.5 }}
      >
        <div className="flex items-center space-x-3">
          <motion.div 
            className="w-10 h-10 bg-purple-800 rounded-full glow-effect flex items-center justify-center"
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.95 }}
          >
            <span className="text-xl font-bold">I</span>
          </motion.div>
          <span className="text-xl font-bold tracking-wider">INFLUENCERIO</span>
        </div>
      </motion.nav>
     
      {/* Main Content */}
      <div className="container mx-auto flex flex-col lg:flex-row items-center justify-between max-w-7xl">
        {/* Left Content */}
        <motion.div 
          className="max-w-3xl mb-16 lg:mb-0"
          initial={{ x: -50, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ duration: 0.8, delay: 0.2 }}
        >
          <motion.h1 
            className="text-4xl sm:text-5xl md:text-6xl font-bold mb-8 leading-tight tracking-tight"
            initial={{ y: 20, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.6, delay: 0.4 }}
          >
            UNLOCK THE SECRET TO <span className="text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-blue-400">VIRAL MARKETING</span>
          </motion.h1>
          <motion.p 
            className="text-lg md:text-xl mb-12 text-gray-200 leading-relaxed"
            initial={{ y: 20, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.6, delay: 0.6 }}
          >
            Find, analyze, and partner with the perfect influencers for your brand. Get real-time insights, competitor intel, and AI-powered recommendations—so you never waste a dollar on the wrong collab.
          </motion.p>
          <motion.div 
            className="flex flex-col sm:flex-row gap-4"
            initial={{ y: 20, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.6, delay: 0.8 }}
          >
            {/* <motion.button 
              className="button-gradient text-white px-8 py-4 rounded-full text-lg font-semibold hover:opacity-90 transition-opacity glow-effect transform hover:scale-105 transition-transform"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={() => window.location.href = '/influencers'}
            >
              INSTAGRAM
            </motion.button> */}
             <motion.button 
              className="button-gradient text-white px-8 py-4 rounded-full text-lg font-semibold hover:opacity-90 transition-opacity glow-effect transform hover:scale-105 transition-transform"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={() => window.location.href = '/home'}
            >
              YOUTUBE
            </motion.button>
            
           
          </motion.div>
          
          {/* Trust indicators */}
          <motion.div 
            className="mt-16 flex flex-wrap items-center gap-6 text-gray-300"
            initial={{ y: 20, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.6, delay: 1 }}
          >
            <div className="flex items-center">
              <div className="w-2 h-2 bg-green-400 rounded-full mr-2"></div>
              <span>500+ Brands Trust Us</span>
            </div>
            <div className="flex items-center">
              <div className="w-2 h-2 bg-green-400 rounded-full mr-2"></div>
              <span>AI-Powered Matching</span>
            </div>
          </motion.div>
        </motion.div>

        {/* Right Content - Spline 3D Model */}
        <motion.div 
          className="w-full lg:w-[500px] lg:h-[500px] relative"
          initial={{ x: 50, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ duration: 0.8, delay: 0.4 }}
        >
          <motion.div 
            className="absolute right-0 w-full h-full bg-gradient-to-br from-purple-600 to-blue-400 rounded-full blur-3xl opacity-30 -z-10"
            animate={{
              scale: [1, 1.1, 1],
              opacity: [0.3, 0.4, 0.3],
            }}
            transition={{
              duration: 4,
              repeat: Infinity,
              ease: "easeInOut"
            }}
          ></motion.div>
          {/* 3D Model Container */}
          <motion.div 
            className="w-full h-80 lg:h-full rounded-3xl overflow-hidden border border-white/10 glow-effect"
            whileHover={{ scale: 1.02 }}
            transition={{ duration: 0.3 }}
          >
            <spline-viewer 
              url="https://prod.spline.design/PZp0YViSTtYDOR5X/scene.splinecode"
              loading="eager"
              class="spline-container"
            ></spline-viewer>
          </motion.div>
        </motion.div>
      </div>
      
      {/* Floating particles for decoration */}
      <div className="absolute top-0 left-0 w-full h-full overflow-hidden -z-20">
        {[...Array(20)].map((_, i) => (
          <motion.div 
            key={i}
            className="absolute rounded-full bg-white/10"
            style={{
              width: `${Math.random() * 10 + 5}px`,
              height: `${Math.random() * 10 + 5}px`,
              top: `${Math.random() * 100}%`,
              left: `${Math.random() * 100}%`,
            }}
            animate={{
              y: [0, -1000],
              x: [0, Math.random() * 100 - 50],
              opacity: [0, 1, 0],
            }}
            transition={{
              duration: Math.random() * 10 + 10,
              repeat: Infinity,
              delay: Math.random() * 5,
            }}
          />
        ))}
      </div>
      
      {/* Animation styles */}
      <style jsx>{`
        @keyframes float {
          0% {
            transform: translateY(0) translateX(0);
            opacity: 1;
          }
          100% {
            transform: translateY(-100vh) translateX(20px);
            opacity: 0;
          }
        }
      `}</style>
    </motion.div>
  );
};

export default LandingPage;