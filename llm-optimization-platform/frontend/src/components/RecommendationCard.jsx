import React, { useState } from 'react';

function RecommendationCard({ recommendation, onApprove, onReject, onEdit }) {
  const [isEditing, setIsEditing] = useState(false);
  const [editedText, setEditedText] = useState(recommendation.proposed_text);

  const handleSaveEdit = () => {
    onEdit(recommendation.id, editedText);
    setIsEditing(false);
  };

  const getStatusBadge = (status) => {
    const badges = {
      pending: { text: 'Pending', class: 'badge-pending' },
      approved: { text: 'Approved', class: 'badge-approved' },
      rejected: { text: 'Rejected', class: 'badge-rejected' }
    };
    const badge = badges[status] || badges.pending;
    return <span className={`status-badge ${badge.class}`}>{badge.text}</span>;
  };

  return (
    <div className={`recommendation-card status-${recommendation.status}`}>
      <div className="rec-header">
        <h3>{recommendation.description}</h3>
        {getStatusBadge(recommendation.status)}
      </div>

      <div className="rec-impact">
        <span className="impact-label">Estimated Impact:</span>
        <span className="impact-value">
          {recommendation.estimated_impact.current_score.toFixed(1)} → {recommendation.estimated_impact.projected_score.toFixed(1)}
          <span className="impact-improvement">
            (+{recommendation.estimated_impact.improvement.toFixed(1)})
          </span>
        </span>
      </div>

      <div className="rec-systems">
        <span className="systems-label">Affects:</span>
        {recommendation.affected_llms.map(system => (
          <span key={system} className="system-tag">{system}</span>
        ))}
      </div>

      <div className="rec-preview">
        <div className="preview-section">
          <h4>Original</h4>
          <div className="preview-text original">
            {recommendation.original_text}
          </div>
        </div>

        <div className="preview-section">
          <h4>Proposed</h4>
          {isEditing ? (
            <textarea
              value={editedText}
              onChange={(e) => setEditedText(e.target.value)}
              className="edit-textarea"
              rows={6}
            />
          ) : (
            <div className="preview-text proposed">
              {recommendation.edited_text || recommendation.proposed_text}
            </div>
          )}
        </div>
      </div>

      <div className="rec-actions">
        {recommendation.status === 'pending' && (
          <>
            {isEditing ? (
              <>
                <button onClick={handleSaveEdit} className="btn btn-success">
                  Save Edit
                </button>
                <button onClick={() => setIsEditing(false)} className="btn btn-secondary">
                  Cancel
                </button>
              </>
            ) : (
              <>
                <button
                  onClick={() => onApprove(recommendation.id)}
                  className="btn btn-success"
                >
                  Approve
                </button>
                <button
                  onClick={() => setIsEditing(true)}
                  className="btn btn-secondary"
                >
                  Edit
                </button>
                <button
                  onClick={() => onReject(recommendation.id)}
                  className="btn btn-danger"
                >
                  Reject
                </button>
              </>
            )}
          </>
        )}
      </div>
    </div>
  );
}

export default RecommendationCard;
