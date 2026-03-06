import React from 'react';

function SectionsList({ sections, selectedSection, onSelectSection, loading }) {
  return (
    <div className="sections-list">
      <h2>Content Sections ({sections.length})</h2>
      <div className="sections-grid">
        {sections.map(section => (
          <div
            key={section.id}
            className={`section-card ${selectedSection?.id === section.id ? 'selected' : ''}`}
            onClick={() => !loading && onSelectSection(section)}
          >
            <div className="section-type">{section.type}</div>
            <div className="section-content">
              {section.content.substring(0, 150)}
              {section.content.length > 150 && '...'}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default SectionsList;
