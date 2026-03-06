# LLM Optimization Platform

A hackathon MVP for optimizing HSBC website content for AI systems (ChatGPT, Claude, Gemini).

## Features

✅ Parse and analyze website content  
✅ Score content across ChatGPT, Claude, and Gemini  
✅ Compare against competitor websites  
✅ Generate AI-powered recommendations  
✅ Visual preview of proposed changes  
✅ Approve/reject/edit recommendations  
✅ Generate production-ready HTML/CSS/JSON assets  

## Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- API Keys for:
  - OpenAI (ChatGPT)
  - Anthropic (Claude)
  - Google AI (Gemini)

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create .env file from template:
```bash
cp .env.example .env
```

5. Edit .env and add your API keys:
```
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=...
```

6. Run the backend:
```bash
python main.py
```

Backend will be available at http://localhost:8000

### Frontend Setup

1. Open a new terminal and navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the frontend:
```bash
npm run dev
```

4. Open browser to http://localhost:5173

## Usage Guide

### Step 1: Parse Content
- Enter an HSBC URL (e.g., https://www.hsbc.com/)
- Click "Parse Content"
- Wait for content sections to be extracted

### Step 2: Analyze Section
- Click on any content section to analyze it
- The system will:
  - Score the content across all 3 LLM systems
  - Fetch and score competitor content
  - Generate improvement recommendations

### Step 3: Review Scores
- View scores (1-10) for each LLM system
- See detailed factor breakdowns:
  - Relevance (30%)
  - Clarity (25%)
  - Completeness (20%)
  - Authority (15%)
  - Engagement (10%)

### Step 4: Compare Competitors
- See how your content compares to competitors
- Identify gaps where competitors score higher
- Leverage competitor insights

### Step 5: Manage Recommendations
- Review AI-generated recommendations
- See original vs proposed text side-by-side
- View estimated score improvements
- Actions available:
  - **Approve**: Accept the recommendation
  - **Edit**: Modify the proposed text
  - **Reject**: Decline the recommendation

### Step 6: Generate Assets
- Once you've approved recommendations, click "Generate Assets"
- Download production-ready files:
  - **index.html**: Optimized content structure
  - **styles.css**: Styling for optimized content
  - **content.json**: Metadata and details
- Follow the implementation instructions provided

## Project Structure

```
llm-optimization-platform/
├── backend/
│   ├── main.py                 # FastAPI app and routes
│   ├── parser.py               # HTML content parser
│   ├── scorer.py               # LLM scoring engine
│   ├── competitor_analyzer.py  # Competitor analysis
│   ├── recommendations.py      # Recommendation generator
│   ├── assets.py               # Asset generator
│   ├── requirements.txt        # Python dependencies
│   └── .env.example           # Environment variables template
├── frontend/
│   ├── src/
│   │   ├── App.jsx            # Main application
│   │   ├── App.css            # Styles
│   │   └── components/        # React components
│   ├── package.json           # Node dependencies
│   └── vite.config.js         # Vite configuration
└── README.md
```

## Tech Stack

- **Frontend**: React + Vite
- **Backend**: Python FastAPI
- **Parser**: BeautifulSoup
- **LLM APIs**: OpenAI, Anthropic, Google AI
- **Storage**: In-memory (suitable for demo)

## API Endpoints

- `POST /api/parse` - Parse HTML from URL
- `POST /api/analyze` - Score content section
- `POST /api/competitors` - Analyze competitors
- `POST /api/recommendations` - Generate recommendations
- `POST /api/recommendations/{id}/approve` - Approve recommendation
- `POST /api/recommendations/{id}/reject` - Reject recommendation
- `POST /api/recommendations/{id}/edit` - Edit recommendation
- `POST /api/assets/generate` - Generate production assets

## Troubleshooting

### Backend Issues

**Import errors**: Make sure virtual environment is activated
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
```

**API key errors**: Verify .env file has correct API keys

**Port already in use**: Change port in main.py or kill existing process

### Frontend Issues

**Module not found**: Run `npm install` again

**API connection failed**: Ensure backend is running on port 8000

**CORS errors**: Backend has CORS middleware configured, restart both servers

## Demo Tips

1. **Use real URLs**: Test with actual HSBC pages for best results
2. **API rate limits**: Be mindful of LLM API rate limits during demo
3. **Loading times**: LLM API calls can take 5-10 seconds
4. **Competitor URLs**: Hardcoded to major UK banks (Barclays, Lloyds, NatWest, etc.)

## Future Enhancements

- Database persistence
- User authentication
- Batch processing
- A/B testing integration
- Analytics dashboard
- More competitor sources
- Custom scoring weights
- Export to CMS platforms

## License

MIT License - Built for AWS Hackathon
