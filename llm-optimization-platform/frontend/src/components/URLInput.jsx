import React from 'react';

function URLInput({ url, setUrl, onParse, loading }) {
  return (
    <div className="url-input-section">
      <h2>Enter Website URL</h2>
      <div className="input-group">
        <input
          type="text"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          placeholder="https://www.hsbc.com/..."
          className="url-input"
          disabled={loading}
        />
        <button
          onClick={onParse}
          disabled={loading || !url}
          className="btn btn-primary"
        >
          {loading ? 'Parsing...' : 'Parse Content'}
        </button>
      </div>
    </div>
  );
}

export default URLInput;
