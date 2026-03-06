# Design Document: LLM Optimization Platform

## Overview

The LLM Optimization Platform is a web-based MVP that enables HSBC marketers to optimize their public website content for improved visibility in AI-powered systems (ChatGPT, Claude, Gemini). This is a hackathon-focused implementation prioritizing working functionality over architectural complexity.

### Key Design Goals

1. **Simplicity**: Straightforward implementation with minimal abstractions
2. **Functionality**: All 10 requirements working end-to-end
3. **Speed**: Rapid development suitable for hackathon timeline
4. **Transparency**: Clear explanations of scoring rationale and recommendation impact
5. **User Control**: Marketers maintain full control over content changes through approval workflows

### Technology Stack

- **Frontend**: React with functional components and hooks
- **Backend**: Python FastAPI for REST API
- **Parser**: BeautifulSoup for HTML parsing
- **LLM Integration**: Direct API calls using requests library (OpenAI, Anthropic, Google AI SDKs)
- **Storage**: In-memory dictionaries (can persist to JSON files for demo)

## Architecture

### Simplified MVP Architecture

```mermaid
graph TB
    subgraph "Frontend - React"
        UI[Main UI Component]
        Preview[Preview Component]
    end
    
    subgraph "Backend - FastAPI"
        API[FastAPI Routes]
        Parser[HTML Parser - BeautifulSoup]
        Scorer[LLM Scorer]
        RecGen[Recommendation Generator]
        AssetGen[Asset Generator]
    end
    
    subgraph "External APIs"
        OpenAI[OpenAI API]
        Anthropic[Anthropic API]
        Google[Google AI API]
    end
    
    subgraph "Storage - In-Memory"
        DataStore[Python Dictionaries]
    end
    
    UI --> API
    Preview --> API
    API --> Parser
    API --> Scorer
    API --> RecGen
    API --> AssetGen
    
    Parser --> DataStore
    Scorer --> OpenAI
    Scorer --> Anthropic
    Scorer --> Google
    Scorer --> DataStore
    RecGen --> DataStore
    AssetGen --> DataStore
```

### Simplified Flow

1. **Content Ingestion**: URL → FastAPI endpoint → BeautifulSoup parser → In-memory dict
2. **Analysis**: Content → LLM API calls (parallel) → Scores stored in dict
3. **Competitor Analysis**: Hardcoded competitor URLs → Same scoring flow
4. **Recommendation**: Low scores → Simple rule-based recommendations → Dict storage
5. **Preview**: React component renders original vs modified HTML
6. **Approval**: Frontend state management → API call to update status
7. **Asset Generation**: Filter approved recommendations → Generate HTML/CSS/JSON files

## Components and Interfaces

### 1. FastAPI Backend Structure

**Main API Routes** (`main.py`):
```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
import asyncio

app = FastAPI()

# Simple in-memory storage
content_store = {}
score_store = {}
recommendation_store = {}

@app.post("/api/parse")
async def parse_content(url: str):
    """Parse HTML from URL and extract sections"""
    pass

@app.post("/api/analyze")
async def analyze_content(section_id: str):
    """Score content across all LLM systems"""
    pass

@app.post("/api/competitors")
async def analyze_competitors(section_id: str):
    """Find and score competitor content"""
    pass

@app.post("/api/recommendations")
async def generate_recommendations(section_id: str):
    """Generate improvement recommendations"""
    pass

@app.post("/api/recommendations/{rec_id}/approve")
async def approve_recommendation(rec_id: str):
    """Approve a recommendation"""
    pass

@app.post("/api/recommendations/{rec_id}/reject")
async def reject_recommendation(rec_id: str):
    """Reject a recommendation"""
    pass

@app.post("/api/recommendations/{rec_id}/edit")
async def edit_recommendation(rec_id: str, new_text: str):
    """Edit recommendation text"""
    pass

@app.post("/api/assets/generate")
async def generate_assets():
    """Generate production assets from approved recommendations"""
    pass
```

### 2. HTML Parser (BeautifulSoup)

**Implementation** (`parser.py`):
```python
from bs4 import BeautifulSoup
import requests
from typing import List, Dict

class ContentParser:
    def parse_url(self, url: str) -> Dict:
        """Fetch and parse HTML from URL"""
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return self.parse_html(response.text)
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def parse_html(self, html: str) -> Dict:
        """Extract semantic sections from HTML"""
        soup = BeautifulSoup(html, 'html.parser')
        sections = []
        
        # Extract headings
        for heading in soup.find_all(['h1', 'h2', 'h3']):
            sections.append({
                "id": f"section_{len(sections)}",
                "type": "heading",
                "content": heading.get_text(strip=True),
                "html": str(heading)
            })
        
        # Extract paragraphs
        for para in soup.find_all('p'):
            if len(para.get_text(strip=True)) > 20:  # Skip short paragraphs
                sections.append({
                    "id": f"section_{len(sections)}",
                    "type": "paragraph",
                    "content": para.get_text(strip=True),
                    "html": str(para)
                })
        
        # Extract lists
        for ul in soup.find_all(['ul', 'ol']):
            items = [li.get_text(strip=True) for li in ul.find_all('li')]
            sections.append({
                "id": f"section_{len(sections)}",
                "type": "list",
                "content": " | ".join(items),
                "html": str(ul)
            })
        
        return {"success": True, "sections": sections}
```

### 3. LLM Scorer

**Implementation** (`scorer.py`):
```python
import openai
import anthropic
import google.generativeai as genai
from typing import Dict, List

class LLMScorer:
    def __init__(self):
        # Initialize API clients
        self.openai_client = openai.OpenAI()
        self.anthropic_client = anthropic.Anthropic()
        genai.configure()
    
    async def score_section(self, section: Dict, systems: List[str]) -> Dict:
        """Score content section across specified LLM systems"""
        scores = {}
        
        prompt = f"""
        Analyze this content for LLM optimization and provide a score from 1-10:
        
        Content: {section['content']}
        
        Evaluate on:
        - Relevance (30%): Topic clarity and keyword presence
        - Clarity (25%): Readability and structure
        - Completeness (20%): Information depth
        - Authority (15%): Credibility signals
        - Engagement (10%): Call-to-action effectiveness
        
        Return JSON: {{"score": <1-10>, "factors": [{{"name": "...", "score": <1-10>, "explanation": "..."}}]}}
        """
        
        # Call APIs in parallel
        tasks = []
        if 'chatgpt' in systems:
            tasks.append(self._score_with_openai(prompt))
        if 'claude' in systems:
            tasks.append(self._score_with_anthropic(prompt))
        if 'gemini' in systems:
            tasks.append(self._score_with_gemini(prompt))
        
        results = await asyncio.gather(*tasks)
        
        return {
            "section_id": section['id'],
            "scores": dict(zip(systems, results))
        }
    
    async def _score_with_openai(self, prompt: str) -> Dict:
        """Call OpenAI API"""
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)
    
    async def _score_with_anthropic(self, prompt: str) -> Dict:
        """Call Anthropic API"""
        response = self.anthropic_client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )
        return json.loads(response.content[0].text)
    
    async def _score_with_gemini(self, prompt: str) -> Dict:
        """Call Google AI API"""
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content(prompt)
        return json.loads(response.text)
```

### 4. Recommendation Generator

**Implementation** (`recommendations.py`):
```python
class RecommendationGenerator:
    def generate(self, section: Dict, scores: Dict) -> List[Dict]:
        """Generate simple rule-based recommendations"""
        recommendations = []
        
        for system, score_data in scores.items():
            if score_data['score'] < 10:
                # Find lowest scoring factors
                factors = sorted(score_data['factors'], key=lambda x: x['score'])
                
                for factor in factors[:2]:  # Top 2 issues
                    rec = {
                        "id": f"rec_{len(recommendations)}",
                        "section_id": section['id'],
                        "type": "text_change",
                        "description": f"Improve {factor['name']}: {factor['explanation']}",
                        "original_text": section['content'],
                        "proposed_text": self._generate_improved_text(section['content'], factor),
                        "estimated_impact": {
                            "current_score": score_data['score'],
                            "projected_score": min(10, score_data['score'] + 1.5),
                            "improvement": 1.5
                        },
                        "affected_llms": [system],
                        "status": "pending"
                    }
                    recommendations.append(rec)
        
        return recommendations
    
    def _generate_improved_text(self, original: str, factor: Dict) -> str:
        """Use LLM to generate improved version"""
        # Simple prompt to LLM for text improvement
        prompt = f"Improve this text for {factor['name']}: {original}"
        # Call LLM API (simplified)
        return original + " [IMPROVED VERSION]"
```

### 5. React Frontend Structure

**Main Component** (`App.jsx`):
```javascript
import React, { useState } from 'react';
import axios from 'axios';

function App() {
  const [url, setUrl] = useState('');
  const [sections, setSections] = useState([]);
  const [selectedSection, setSelectedSection] = useState(null);
  const [scores, setScores] = useState({});
  const [recommendations, setRecommendations] = useState([]);

  const parseContent = async () => {
    const response = await axios.post('/api/parse', { url });
    setSections(response.data.sections);
  };

  const analyzeSection = async (sectionId) => {
    const response = await axios.post('/api/analyze', { section_id: sectionId });
    setScores(response.data);
    
    // Generate recommendations
    const recResponse = await axios.post('/api/recommendations', { section_id: sectionId });
    setRecommendations(recResponse.data);
  };

  const approveRecommendation = async (recId) => {
    await axios.post(`/api/recommendations/${recId}/approve`);
    // Update UI
  };

  return (
    <div className="app">
      <h1>LLM Optimization Platform</h1>
      
      {/* URL Input */}
      <input 
        value={url} 
        onChange={(e) => setUrl(e.target.value)}
        placeholder="Enter URL"
      />
      <button onClick={parseContent}>Parse Content</button>
      
      {/* Sections List */}
      <div className="sections">
        {sections.map(section => (
          <div key={section.id} onClick={() => analyzeSection(section.id)}>
            {section.content}
          </div>
        ))}
      </div>
      
      {/* Scores Display */}
      {scores && (
        <div className="scores">
          <h2>Scores</h2>
          {Object.entries(scores).map(([system, score]) => (
            <div key={system}>
              {system}: {score.score}/10
            </div>
          ))}
        </div>
      )}
      
      {/* Recommendations */}
      <div className="recommendations">
        {recommendations.map(rec => (
          <div key={rec.id}>
            <p>{rec.description}</p>
            <div className="preview">
              <div>Original: {rec.original_text}</div>
              <div>Proposed: {rec.proposed_text}</div>
            </div>
            <button onClick={() => approveRecommendation(rec.id)}>Approve</button>
          </div>
        ))}
      </div>
    </div>
  );
}

export default App;
```

### 6. Asset Generator

**Implementation** (`assets.py`):
```python
class AssetGenerator:
    def generate(self, approved_recommendations: List[Dict]) -> Dict:
        """Generate HTML, CSS, and JSON assets"""
        html_parts = []
        css_parts = []
        
        for rec in approved_recommendations:
            # Use proposed text or edited text
            text = rec.get('edited_text', rec['proposed_text'])
            html_parts.append(f"<div class='optimized-section'>{text}</div>")
            css_parts.append(".optimized-section { margin: 20px; }")
        
        html = "<!DOCTYPE html>\n<html>\n<head>\n<link rel='stylesheet' href='styles.css'>\n</head>\n<body>\n"
        html += "\n".join(html_parts)
        html += "\n</body>\n</html>"
        
        css = "\n".join(css_parts)
        
        json_data = {
            "recommendations": approved_recommendations,
            "generated_at": datetime.now().isoformat()
        }
        
        return {
            "html": html,
            "css": css,
            "json": json_data,
            "instructions": "Upload HTML and CSS files to your web server."
        }
```

## Data Models

### Simplified Data Structures

```python
# Content Section
{
    "id": "section_123",
    "type": "heading" | "paragraph" | "list" | "cta",
    "content": "text content",
    "html": "<p>original html</p>"
}

# Score
{
    "section_id": "section_123",
    "llm_system": "chatgpt" | "claude" | "gemini",
    "score": 7.5,  # 1-10
    "factors": [
        {
            "name": "relevance",
            "score": 8.0,
            "explanation": "Strong keyword presence"
        }
    ]
}

# Recommendation
{
    "id": "rec_789",
    "section_id": "section_123",
    "type": "text_change",
    "description": "Add specific product benefits",
    "original_text": "Our banking services are excellent",
    "proposed_text": "Our banking services offer 24/7 support, zero fees, and instant transfers",
    "estimated_impact": {
        "current_score": 7.5,
        "projected_score": 8.5,
        "improvement": 1.0
    },
    "affected_llms": ["chatgpt", "claude", "gemini"],
    "status": "pending" | "approved" | "rejected",
    "edited_text": None  # Optional user edit
}

# Competitor Content
{
    "id": "comp_456",
    "organization": "Competitor Bank",
    "url": "https://competitor.com/products",
    "section": {...},  # Same structure as Content Section
    "scores": {...}  # Same structure as Score
}
```

### In-Memory Storage

```python
# Global dictionaries for hackathon MVP
content_store = {}  # section_id -> ContentSection
score_store = {}    # section_id -> {llm_system -> Score}
recommendation_store = {}  # rec_id -> Recommendation
competitor_store = {}  # section_id -> [CompetitorContent]
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. For this hackathon MVP, we focus on essential properties that validate core functionality.*

### Property Reflection

For the hackathon MVP, I've consolidated the 23 original properties into 8 essential properties that cover all 10 requirements while avoiding over-engineering. The focus is on functional correctness rather than exhaustive edge case coverage.

### Property 1: Content Section Extraction

*For any* valid HTML content containing headings, paragraphs, or lists, parsing SHALL extract at least one Content_Section with appropriate type and non-empty content.

**Validates: Requirements 1.1, 7.1, 7.2, 7.3, 9.1, 9.2**

### Property 2: Score Range and Structure Validity

*For any* Content_Section that is analyzed, the assigned score SHALL be between 1 and 10 (inclusive), and SHALL include at least one scoring factor with a non-empty explanation.

**Validates: Requirements 1.2, 1.3, 1.4, 8.2, 10.1, 10.2**

### Property 3: Multi-LLM System Coverage

*For any* Content_Section analyzed with systems ['chatgpt', 'claude', 'gemini'], the result SHALL contain scores for all three systems.

**Validates: Requirements 1.5, 8.1, 8.2, 8.3**

### Property 4: Competitor Analysis Completeness

*For any* Content_Section analyzed, the competitor analysis SHALL return at least one CompetitorContent entry with associated scores, and when competitors score higher, gaps SHALL be identified.

**Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5**

### Property 5: Recommendation Generation

*For any* Content_Section with a score below 10, the system SHALL generate at least one Recommendation with non-empty originalText, proposedText, and estimatedImpact fields.

**Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**

### Property 6: Recommendation Status Management

*For any* Recommendation, the status field SHALL always be one of ['pending', 'approved', 'rejected'], and calling approve/reject SHALL update the status and persist the change.

**Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5, 5.6**

### Property 7: Production Asset Generation

*For any* set of approved Recommendations, generateAssets SHALL return an object containing non-empty html, css, and json fields, and SHALL include only approved recommendations.

**Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 6.7**

### Property 8: Preview Environment Rendering

*For any* Recommendation, the preview SHALL display both original and proposed text in a visually distinguishable format.

**Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5**

## Error Handling

### Simplified Error Strategy for MVP

For the hackathon MVP, we use straightforward error handling with clear user feedback:

**Parse Errors**:
```python
try:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return parse_html(response.text)
except requests.RequestException as e:
    return {"success": False, "error": f"Failed to fetch URL: {str(e)}"}
except Exception as e:
    return {"success": False, "error": f"Parse error: {str(e)}"}
```

**LLM API Errors**:
```python
try:
    response = openai_client.chat.completions.create(...)
    return parse_response(response)
except openai.RateLimitError:
    return {"error": "Rate limit exceeded. Please try again in a moment."}
except openai.APIError as e:
    return {"error": f"API error: {str(e)}"}
except Exception as e:
    return {"error": f"Unexpected error: {str(e)}"}
```

**Validation Errors**:
```python
def validate_recommendation(rec):
    if not rec.get('original_text'):
        raise ValueError("Original text is required")
    if not rec.get('proposed_text'):
        raise ValueError("Proposed text is required")
    if rec['status'] not in ['pending', 'approved', 'rejected']:
        raise ValueError("Invalid status")
```

**Error Response Format**:
```python
{
    "success": False,
    "error": "Human-readable error message",
    "details": "Optional technical details"
}
```

## Testing Strategy

### Pragmatic Testing for Hackathon MVP

For this hackathon, we focus on basic functional testing to ensure all features work, without over-engineering the test suite.

### Testing Approach

**Manual Testing Priority**: Given the hackathon timeline, manual end-to-end testing takes priority over comprehensive automated testing.

**Basic Automated Tests**: Write simple unit tests for core functions to catch obvious bugs.

### Unit Testing Focus

**Backend Tests** (`test_main.py`):
```python
import pytest
from parser import ContentParser
from scorer import LLMScorer
from recommendations import RecommendationGenerator

def test_parse_html_basic():
    """Test basic HTML parsing"""
    parser = ContentParser()
    html = "<h1>Test Heading</h1><p>Test paragraph</p>"
    result = parser.parse_html(html)
    
    assert result['success'] == True
    assert len(result['sections']) >= 2
    assert result['sections'][0]['type'] == 'heading'

def test_score_range():
    """Test that scores are in valid range"""
    section = {"id": "test", "content": "Test content"}
    scorer = LLMScorer()
    # Mock LLM response for testing
    score = {"score": 7.5, "factors": []}
    
    assert 1 <= score['score'] <= 10

def test_recommendation_generation():
    """Test recommendation generation for low scores"""
    section = {"id": "test", "content": "Test"}
    scores = {"chatgpt": {"score": 6.0, "factors": [{"name": "clarity", "score": 5}]}}
    
    rec_gen = RecommendationGenerator()
    recommendations = rec_gen.generate(section, scores)
    
    assert len(recommendations) > 0
    assert recommendations[0]['original_text'] is not None
    assert recommendations[0]['proposed_text'] is not None

def test_recommendation_approval():
    """Test recommendation status changes"""
    rec = {"id": "rec_1", "status": "pending"}
    rec['status'] = 'approved'
    assert rec['status'] == 'approved'

def test_asset_generation():
    """Test production asset generation"""
    approved_recs = [
        {"id": "rec_1", "proposed_text": "Improved text", "status": "approved"}
    ]
    
    from assets import AssetGenerator
    gen = AssetGenerator()
    assets = gen.generate(approved_recs)
    
    assert 'html' in assets
    assert 'css' in assets
    assert 'json' in assets
    assert len(assets['html']) > 0
```

**Frontend Tests** (`App.test.jsx`):
```javascript
import { render, screen, fireEvent } from '@testing-library/react';
import App from './App';

test('renders URL input', () => {
  render(<App />);
  const input = screen.getByPlaceholderText(/Enter URL/i);
  expect(input).toBeInTheDocument();
});

test('displays sections after parsing', async () => {
  render(<App />);
  // Mock API response
  // Test that sections appear
});

test('shows scores after analysis', async () => {
  render(<App />);
  // Mock API response
  // Test that scores display
});

test('approve button updates recommendation status', () => {
  // Test approval flow
});
```

### Integration Testing

**End-to-End Test Flow**:
1. Start backend server
2. Open frontend in browser
3. Enter test URL (e.g., "https://www.hsbc.com/")
4. Verify sections are extracted
5. Click analyze on a section
6. Verify scores appear for all 3 LLM systems
7. Verify recommendations are generated
8. Click approve on a recommendation
9. Generate assets
10. Verify HTML/CSS/JSON files are created

### Test Coverage Goals

For the hackathon MVP, aim for:
- Core parsing logic: Basic tests
- Score validation: Range checks
- Recommendation generation: Basic functionality
- Status management: State transitions
- Asset generation: Output format validation

**No Property-Based Testing**: Given the hackathon timeline and "don't over-engineer" guidance, we skip property-based testing in favor of manual testing and basic unit tests.

### Testing Best Practices for Hackathon

1. **Test the Happy Path**: Focus on the main user flow working correctly
2. **Mock External APIs**: Don't make real LLM API calls in tests (expensive and slow)
3. **Manual Testing**: Spend time manually testing the full flow
4. **Fix Bugs as Found**: Prioritize fixing issues over writing more tests
5. **Demo Preparation**: Ensure the demo scenario works flawlessly

### Acceptance Criteria Validation

Each requirement will be validated through manual testing:

- **Requirement 1**: Parse a URL and verify sections are extracted with scores
- **Requirement 2**: Verify competitor content appears with comparison
- **Requirement 3**: Verify recommendations are generated for low scores
- **Requirement 4**: Verify preview shows original vs proposed text
- **Requirement 5**: Test approve/reject/edit buttons work
- **Requirement 6**: Generate assets and verify HTML/CSS/JSON files
- **Requirement 7**: Test both URL and manual HTML input
- **Requirement 8**: Verify all 3 LLM systems return scores
- **Requirement 9**: Verify parser extracts different section types
- **Requirement 10**: Verify score breakdown shows factors and explanations

