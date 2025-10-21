// src/pages/Home.jsx
import SearchBar from "../data/Serach";
import Results from "./Result";
import { motion } from "framer-motion";

const Home = () => {
  return (
    <motion.div
      className="min-h-screen px-6 py-10 text-white relative overflow-hidden"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.8 }}
    >
      {/* Background Gradient */}
      <motion.div
        className="fixed inset-0 bg-gradient-to-r from-[#1d3263] via-[#442063] to-[#2b233c] -z-10"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 1 }}
      ></motion.div>

      {/* Glow Blobs */}
      <motion.div
        className="absolute top-1/4 -left-20 w-96 h-96 rounded-full bg-purple-900 opacity-20 blur-3xl -z-10"
        animate={{ scale: [1, 1.1, 1], opacity: [0.2, 0.3, 0.2] }}
        transition={{ duration: 5, repeat: Infinity }}
      ></motion.div>
      <motion.div
        className="absolute bottom-1/4 -right-20 w-96 h-96 rounded-full bg-blue-900 opacity-20 blur-3xl -z-10"
        animate={{ scale: [1, 1.1, 1], opacity: [0.2, 0.3, 0.2] }}
        transition={{ duration: 5, repeat: Infinity, delay: 2 }}
      ></motion.div>

      {/* Header */}
      <motion.h1
        className="text-4xl md:text-5xl font-bold text-center mb-8 tracking-wider"
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.6 }}
      >
        YOUTUBE INFLUENCER SEARCH
      </motion.h1>

      {/* Search */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.2 }}
      >
        <SearchBar />
      </motion.div>

      {/* Results */}
      <motion.div
        className="mt-10"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.8, delay: 0.4 }}
      >
        <Results />
      </motion.div>

      {/* Floating Particles */}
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
    </motion.div>
  );
};

export default Home;
