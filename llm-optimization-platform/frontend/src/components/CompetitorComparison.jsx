import React from 'react';

function CompetitorComparison({ comparison }) {
  if (!comparison || !comparison.competitors) return null;

  return (
    <div className="competitor-comparison">
      <h2>Competitor Analysis</h2>
      
      {comparison.gaps && comparison.gaps.length > 0 && (
        <div className="gaps-section">
          <h3>Areas for Improvement</h3>
          {comparison.gaps.map((gap, idx) => (
            <div key={idx} className="gap-item">
              <span className="gap-system">{gap.system}</span>
              <span className="gap-delta">
                Competitors score {Math.abs(gap.delta).toFixed(1)} points higher
              </span>
            </div>
          ))}
        </div>
      )}

      {comparison.strengths && comparison.strengths.length > 0 && (
        <div className="strengths-section">
          <h3>Your Strengths</h3>
          {comparison.strengths.map((strength, idx) => (
            <div key={idx} className="strength-item">
              {strength}
            </div>
          ))}
        </div>
      )}

      <div className="competitors-grid">
        {comparison.competitors.map((comp, idx) => (
          <div key={idx} className="competitor-card">
            <h4>{comp.organization}</h4>
            <div className="competitor-scores">
              {Object.entries(comp.scores).map(([system, scoreData]) => (
                <div key={system} className="competitor-score">
                  <span>{system}:</span>
                  <span className="score-value">
                    {scoreData.score ? scoreData.score.toFixed(1) : 'N/A'}
                  </span>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default CompetitorComparison;
