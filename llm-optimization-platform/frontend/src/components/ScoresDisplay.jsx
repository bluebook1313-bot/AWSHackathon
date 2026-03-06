import React from 'react';

function ScoresDisplay({ scores }) {
  if (!scores || !scores.scores) return null;

  return (
    <div className="scores-display">
      <h2>LLM Optimization Scores</h2>
      <div className="scores-grid">
        {Object.entries(scores.scores).map(([system, scoreData]) => (
          <div key={system} className="score-card">
            <div className="score-header">
              <h3>{system.toUpperCase()}</h3>
              <div className={`score-value ${getScoreClass(scoreData.score)}`}>
                {scoreData.score ? scoreData.score.toFixed(1) : 'N/A'}/10
              </div>
            </div>
            
            {scoreData.error && (
              <div className="score-error">{scoreData.error}</div>
            )}
            
            {scoreData.factors && scoreData.factors.length > 0 && (
              <div className="factors-list">
                {scoreData.factors.map((factor, idx) => (
                  <div key={idx} className="factor-item">
                    <div className="factor-header">
                      <span className="factor-name">{factor.name}</span>
                      <span className={`factor-score ${getScoreClass(factor.score)}`}>
                        {factor.score.toFixed(1)}
                      </span>
                    </div>
                    <div className="factor-explanation">{factor.explanation}</div>
                    <div className="factor-progress">
                      <div
                        className="factor-progress-bar"
                        style={{ width: `${(factor.score / 10) * 100}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

function getScoreClass(score) {
  if (score >= 8) return 'score-high';
  if (score >= 6) return 'score-medium';
  return 'score-low';
}

export default ScoresDisplay;
