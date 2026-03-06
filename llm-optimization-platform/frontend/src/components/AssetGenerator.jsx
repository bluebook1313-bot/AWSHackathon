import React, { useState } from 'react';
import axios from 'axios';

function AssetGenerator() {
  const [assets, setAssets] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const generateAssets = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.post('/api/assets/generate');
      setAssets(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to generate assets');
    } finally {
      setLoading(false);
    }
  };

  const downloadFile = (content, filename) => {
    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="asset-generator">
      <h2>Generate Production Assets</h2>
      
      {!assets ? (
        <button
          onClick={generateAssets}
          disabled={loading}
          className="btn btn-primary btn-large"
        >
          {loading ? 'Generating...' : 'Generate Assets'}
        </button>
      ) : (
        <div className="assets-result">
          <div className="assets-header">
            <h3>Assets Generated Successfully!</h3>
          </div>

          <div className="assets-actions">
            <button
              onClick={() => downloadFile(assets.html, 'index.html')}
              className="btn btn-success"
            >
              Download HTML
            </button>
            <button
              onClick={() => downloadFile(assets.css, 'styles.css')}
              className="btn btn-success"
            >
              Download CSS
            </button>
            <button
              onClick={() => downloadFile(assets.json, 'content.json')}
              className="btn btn-success"
            >
              Download JSON
            </button>
          </div>

          <div className="assets-preview">
            <div className="preview-tab">
              <h4>Instructions</h4>
              <pre className="instructions-text">{assets.instructions}</pre>
            </div>
          </div>
        </div>
      )}

      {error && <div className="error-message">{error}</div>}
    </div>
  );
}

export default AssetGenerator;
