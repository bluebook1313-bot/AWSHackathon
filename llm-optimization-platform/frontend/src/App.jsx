import React, { useState } from 'react';
import axios from 'axios';
import URLInput from './components/URLInput';
import SectionsList from './components/SectionsList';
import ScoresDisplay from './components/ScoresDisplay';
import CompetitorComparison from './components/CompetitorComparison';
import RecommendationCard from './components/RecommendationCard';
import AssetGenerator from './components/AssetGenerator';

const api = axios.create({
  baseURL: '/api'
});

function App() {
  const [url, setUrl] = useState('');
  const [sections, setSections] = useState([]);
  const [selectedSection, setSelectedSection] = useState(null);
  const [scores, setScores] = useState(null);
  const [competitors, setCompetitors] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const parseContent = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.post('/parse', { url });
      setSections(response.data.sections);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to parse content');
    } finally {
      setLoading(false);
    }
  };

  const analyzeSection = async (section) => {
    setSelectedSection(section);
    setLoading(true);
    setError(null);
    try {
      // Analyze scores
      const scoreResponse = await api.post('/analyze', {
        section_id: section.id
      });
      setScores(scoreResponse.data);

      // Analyze competitors
      const compResponse = await api.post('/competitors', {
        section_id: section.id
      });
      setCompetitors(compResponse.data);

      // Generate recommendations
      const recResponse = await api.post('/recommendations', {
        section_id: section.id
      });
      setRecommendations(recResponse.data.recommendations);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to analyze section');
    } finally {
      setLoading(false);
    }
  };

  const approveRecommendation = async (recId) => {
    try {
      await api.post(`/recommendations/${recId}/approve`);
      setRecommendations(recs =>
        recs.map(r => r.id === recId ? { ...r, status: 'approved' } : r)
      );
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to approve recommendation');
    }
  };

  const rejectRecommendation = async (recId) => {
    try {
      await api.post(`/recommendations/${recId}/reject`);
      setRecommendations(recs =>
        recs.map(r => r.id === recId ? { ...r, status: 'rejected' } : r)
      );
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to reject recommendation');
    }
  };

  const editRecommendation = async (recId, newText) => {
    try {
      const response = await api.post(`/recommendations/${recId}/edit`, {
        new_text: newText
      });
      setRecommendations(recs =>
        recs.map(r => r.id === recId ? response.data : r)
      );
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to edit recommendation');
    }
  };

  return (
    <div className="app">
      <header className="header">
        <h1>LLM Optimization Platform</h1>
        <p>Optimize your content for ChatGPT, Claude, and Gemini</p>
      </header>

      {error && (
        <div className="error-banner">
          {error}
          <button onClick={() => setError(null)}>×</button>
        </div>
      )}

      <main className="main-content">
        <URLInput
          url={url}
          setUrl={setUrl}
          onParse={parseContent}
          loading={loading}
        />

        {sections.length > 0 && (
          <SectionsList
            sections={sections}
            selectedSection={selectedSection}
            onSelectSection={analyzeSection}
            loading={loading}
          />
        )}

        {scores && (
          <ScoresDisplay scores={scores} />
        )}

        {competitors && (
          <CompetitorComparison comparison={competitors} />
        )}

        {recommendations.length > 0 && (
          <div className="recommendations-section">
            <h2>Recommendations</h2>
            <div className="recommendations-grid">
              {recommendations.map(rec => (
                <RecommendationCard
                  key={rec.id}
                  recommendation={rec}
                  onApprove={approveRecommendation}
                  onReject={rejectRecommendation}
                  onEdit={editRecommendation}
                />
              ))}
            </div>
          </div>
        )}

        {recommendations.some(r => r.status === 'approved') && (
          <AssetGenerator />
        )}
      </main>
    </div>
  );
}

export default App;
