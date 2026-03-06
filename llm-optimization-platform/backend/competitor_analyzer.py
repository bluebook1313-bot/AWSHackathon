from typing import Dict, List
from parser import ContentParser
from scorer import LLMScorer


class CompetitorAnalyzer:
    """Analyze competitor content and compare scores"""
    
    # Hardcoded competitor URLs for major banks
    COMPETITOR_URLS = {
        "Barclays": "https://www.barclays.co.uk/",
        "Lloyds": "https://www.lloydsbank.com/",
        "NatWest": "https://www.natwest.com/",
        "Santander": "https://www.santander.co.uk/",
        "Chase": "https://www.chase.co.uk/"
    }
    
    def __init__(self):
        self.parser = ContentParser()
        self.scorer = LLMScorer()
    
    async def find_competitors(self, section: Dict, count: int = 3) -> List[Dict]:
        """Find and parse competitor content"""
        competitors = []
        
        for org_name, url in list(self.COMPETITOR_URLS.items())[:count]:
            try:
                # Parse competitor URL
                result = self.parser.parse_url(url)
                if result['success'] and result['sections']:
                    # Take first relevant section (simplified for MVP)
                    comp_section = result['sections'][0] if result['sections'] else None
                    if comp_section:
                        competitors.append({
                            "id": f"comp_{len(competitors)}",
                            "organization": org_name,
                            "url": url,
                            "section": comp_section,
                            "scores": {}
                        })
            except Exception as e:
                print(f"Error fetching competitor {org_name}: {e}")
                continue
        
        return competitors
    
    async def score_competitors(self, competitors: List[Dict], systems: List[str] = None) -> List[Dict]:
        """Score competitor sections"""
        for competitor in competitors:
            try:
                score_result = await self.scorer.score_section(
                    competitor['section'],
                    systems
                )
                competitor['scores'] = score_result['scores']
            except Exception as e:
                print(f"Error scoring competitor {competitor['organization']}: {e}")
                competitor['scores'] = {}
        
        return competitors
    
    def compare_scores(self, hsbc_section: Dict, hsbc_scores: Dict, competitors: List[Dict]) -> Dict:
        """Compare HSBC scores with competitor scores"""
        gaps = []
        strengths = []
        
        # Calculate average competitor scores per system
        for system in hsbc_scores.keys():
            hsbc_score = hsbc_scores[system].get('score', 0)
            
            comp_scores = []
            for comp in competitors:
                if system in comp['scores'] and 'score' in comp['scores'][system]:
                    comp_scores.append(comp['scores'][system]['score'])
            
            if comp_scores:
                comp_avg = sum(comp_scores) / len(comp_scores)
                delta = hsbc_score - comp_avg
                
                if delta < 0:
                    gaps.append({
                        "system": system,
                        "factor": "overall",
                        "hsbc_score": hsbc_score,
                        "competitor_average": comp_avg,
                        "delta": delta
                    })
                elif delta > 1.0:
                    strengths.append(f"{system}: HSBC scores {delta:.1f} points higher")
        
        return {
            "hsbc_section": hsbc_section,
            "hsbc_scores": hsbc_scores,
            "competitors": competitors,
            "gaps": gaps,
            "strengths": strengths
        }
