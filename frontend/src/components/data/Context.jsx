import { createContext, useContext, useEffect, useState } from 'react';

const InfluencerContext = createContext();

export const InfluencerProvider = ({ children }) => {
  const [influencers, setInfluencers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [pagination, setPagination] = useState({
    page: 1,
    limit: 20,
    total: 0,
    totalPages: 1
  });
  const [searchTerm, setSearchTerm] = useState('');

  const fetchInfluencers = async (page = 1, limit = 20, search = '') => {
  try {
    setLoading(true);
    
    const query = new URLSearchParams({
      page,
      limit,
      ...(search ? { country: search } : {})  // Or change to username if your API supports it
    }).toString();

    const res = await fetch(`http://127.0.0.1:8000/influencers/?${query}`);
    if (!res.ok) throw new Error('Failed to fetch influencers');

    const data = await res.json();

    setInfluencers(data.data);
    setPagination({
      page: data.page,
      limit: data.limit || limit,
      total: data.total,
      totalPages: data.total_pages
    });
  } catch (err) {
    setError(err.message);
    console.error('API error:', err);
    setInfluencers([]);
  } finally {
    setLoading(false);
  }
};
  // Debounced search
  useEffect(() => {
    const timer = setTimeout(() => {
      fetchInfluencers(1, pagination.limit, searchTerm);
    }, 500);

    return () => clearTimeout(timer);
  }, [searchTerm]);

  // Initial load
  useEffect(() => {
    fetchInfluencers();
  }, []);

  const value = {
    influencers,
    loading,
    error,
    pagination,
    searchTerm,
    setSearchTerm,
    fetchInfluencers,
    refetch: () => fetchInfluencers(pagination.page, pagination.limit, searchTerm),
    goToPage: (page) => fetchInfluencers(page, pagination.limit, searchTerm)
  };

  return (
    <InfluencerContext.Provider value={value}>
      {children}
    </InfluencerContext.Provider>
  );
};

export const useInfluencers = () => {
  const context = useContext(InfluencerContext);
  if (!context) {
    throw new Error('useInfluencers must be used within an InfluencerProvider');
  }
  return context;
};