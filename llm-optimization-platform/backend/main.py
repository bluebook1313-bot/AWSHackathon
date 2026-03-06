from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
from dotenv import load_dotenv
import os

from parser import ContentParser
from scorer import LLMScorer
from competitor_analyzer import CompetitorAnalyzer
from recommendations import RecommendationGenerator
from assets import AssetGenerator

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(title="LLM Optimization Platform")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage
content_store = {}
score_store = {}
recommendation_store = {}
competitor_store = {}

# Initialize components
parser = ContentParser()
scorer = LLMScorer()
competitor_analyzer = CompetitorAnalyzer()
rec_generator = RecommendationGenerator()
asset_generator = AssetGenerator()


# Pydantic models
class ParseRequest(BaseModel):
    url: Optional[str] = None
    html: Optional[str] = None


class AnalyzeRequest(BaseModel):
    section_id: str
    systems: Optional[List[str]] = None


class EditRequest(BaseModel):
    new_text: str


# API Routes
@app.get("/")
async def root():
    return {"message": "LLM Optimization Platform API"}


@app.post("/api/parse")
async def parse_content(request: ParseRequest):
    """Parse HTML from URL or raw HTML"""
    try:
        if request.url:
            result = parser.parse_url(request.url)
        elif request.html:
            result = parser.parse_html(request.html)
        else:
            raise HTTPException(status_code=400, detail="Either url or html must be provided")
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result.get('error', 'Parse failed'))
        
        # Store sections
        for section in result['sections']:
            content_store[section['id']] = section
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analyze")
async def analyze_content(request: AnalyzeRequest):
    """Score content section across LLM systems"""
    try:
        if request.section_id not in content_store:
            raise HTTPException(status_code=404, detail="Section not found")
        
        section = content_store[request.section_id]
        systems = request.systems or ['chatgpt', 'claude', 'gemini']
        
        result = await scorer.score_section(section, systems)
        
        # Store scores
        score_store[request.section_id] = result['scores']
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/competitors")
async def analyze_competitors(request: AnalyzeRequest):
    """Find and score competitor content"""
    try:
        if request.section_id not in content_store:
            raise HTTPException(status_code=404, detail="Section not found")
        
        section = content_store[request.section_id]
        systems = request.systems or ['chatgpt', 'claude', 'gemini']
        
        # Find competitors
        competitors = await competitor_analyzer.find_competitors(section, count=3)
        
        # Score competitors
        competitors = await competitor_analyzer.score_competitors(competitors, systems)
        
        # Compare scores
        hsbc_scores = score_store.get(request.section_id, {})
        comparison = competitor_analyzer.compare_scores(section, hsbc_scores, competitors)
        
        # Store competitor data
        competitor_store[request.section_id] = comparison
        
        return comparison
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/recommendations")
async def generate_recommendations(request: AnalyzeRequest):
    """Generate improvement recommendations"""
    try:
        if request.section_id not in content_store:
            raise HTTPException(status_code=404, detail="Section not found")
        
        section = content_store[request.section_id]
        scores = score_store.get(request.section_id, {})
        comparison = competitor_store.get(request.section_id)
        
        if not scores:
            raise HTTPException(status_code=400, detail="Section must be analyzed first")
        
        recommendations = rec_generator.generate(section, scores, comparison)
        
        # Store recommendations
        for rec in recommendations:
            recommendation_store[rec['id']] = rec
        
        return {"recommendations": recommendations}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/recommendations/{rec_id}/approve")
async def approve_recommendation(rec_id: str):
    """Approve a recommendation"""
    try:
        if rec_id not in recommendation_store:
            raise HTTPException(status_code=404, detail="Recommendation not found")
        
        recommendation_store[rec_id]['status'] = 'approved'
        
        return recommendation_store[rec_id]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/recommendations/{rec_id}/reject")
async def reject_recommendation(rec_id: str):
    """Reject a recommendation"""
    try:
        if rec_id not in recommendation_store:
            raise HTTPException(status_code=404, detail="Recommendation not found")
        
        recommendation_store[rec_id]['status'] = 'rejected'
        
        return recommendation_store[rec_id]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/recommendations/{rec_id}/edit")
async def edit_recommendation(rec_id: str, request: EditRequest):
    """Edit recommendation text"""
    try:
        if rec_id not in recommendation_store:
            raise HTTPException(status_code=404, detail="Recommendation not found")
        
        rec = recommendation_store[rec_id]
        rec['edited_text'] = request.new_text
        
        # Recalculate impact
        original_score = rec['estimated_impact']['current_score']
        new_impact = await rec_generator.recalculate_impact(request.new_text, original_score)
        rec['estimated_impact'] = new_impact
        
        return rec
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/assets/generate")
async def generate_assets():
    """Generate production assets from approved recommendations"""
    try:
        recommendations = list(recommendation_store.values())
        
        result = asset_generator.generate(recommendations, content_store)
        
        if not result.get('success'):
            raise HTTPException(status_code=400, detail=result.get('error', 'Asset generation failed'))
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/recommendations")
async def get_all_recommendations():
    """Get all recommendations"""
    return {"recommendations": list(recommendation_store.values())}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
