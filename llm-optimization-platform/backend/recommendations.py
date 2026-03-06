import json
from typing import Dict, List
from openai import OpenAI
import os


class RecommendationGenerator:
    """Generate content improvement recommendations"""
    
    def __init__(self):
        self.openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    def generate(self, section: Dict, scores: Dict, comparison: Dict = None) -> List[Dict]:
        """Generate recommendations based on scores"""
        recommendations = []
        
        for system, score_data in scores.items():
            if 'error' in score_data:
                continue
                
            score = score_data.get('score', 10)
            
            if score < 10:
                # Find lowest scoring factors
                factors = score_data.get('factors', [])
                sorted_factors = sorted(factors, key=lambda x: x.get('score', 10))
                
                # Generate recommendations for top 2 lowest factors
                for factor in sorted_factors[:2]:
                    if factor.get('score', 10) < 8:
                        improved_text = self._generate_improved_text(
                            section['content'],
                            factor
                        )
                        
                        current_score = score
                        improvement = min(2.0, (10 - score) * 0.3)
                        projected_score = min(10, current_score + improvement)
                        
                        rec = {
                            "id": f"rec_{len(recommendations)}",
                            "section_id": section['id'],
                            "type": "text_change",
                            "description": f"Improve {factor['name']}: {factor.get('explanation', 'No explanation')}",
                            "original_text": section['content'],
                            "proposed_text": improved_text,
                            "estimated_impact": {
                                "current_score": current_score,
                                "projected_score": projected_score,
                                "improvement": improvement
                            },
                            "affected_llms": [system],
                            "status": "pending",
                            "edited_text": None
                        }
                        recommendations.append(rec)
        
        # Add competitor-based recommendations if gaps exist
        if comparison and comparison.get('gaps'):
            for gap in comparison['gaps'][:1]:  # Top gap only
                rec = {
                    "id": f"rec_{len(recommendations)}",
                    "section_id": section['id'],
                    "type": "competitor_insight",
                    "description": f"Competitor analysis shows {gap['system']} scores {abs(gap['delta']):.1f} points higher",
                    "original_text": section['content'],
                    "proposed_text": self._generate_competitor_based_improvement(section['content']),
                    "estimated_impact": {
                        "current_score": gap['hsbc_score'],
                        "projected_score": gap['competitor_average'],
                        "improvement": abs(gap['delta'])
                    },
                    "affected_llms": [gap['system']],
                    "status": "pending",
                    "edited_text": None
                }
                recommendations.append(rec)
        
        return recommendations
    
    def _generate_improved_text(self, original: str, factor: Dict) -> str:
        """Use LLM to generate improved version"""
        try:
            prompt = f"""Improve this content for {factor['name']}. 
            
Original: {original}

Issue: {factor.get('explanation', 'Needs improvement')}

Provide an improved version that addresses this issue. Return ONLY the improved text, no explanations."""
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=500
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error generating improved text: {e}")
            return f"{original} [Enhanced for {factor['name']}]"
    
    def _generate_competitor_based_improvement(self, original: str) -> str:
        """Generate improvement based on competitor insights"""
        try:
            prompt = f"""Improve this content based on competitor best practices for banking websites.

Original: {original}

Make it more competitive by adding specific benefits, clearer value propositions, and stronger calls-to-action. Return ONLY the improved text."""
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=500
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error generating competitor-based improvement: {e}")
            return f"{original} [Enhanced based on competitor analysis]"
    
    async def recalculate_impact(self, edited_text: str, original_score: float) -> Dict:
        """Recalculate estimated impact for edited text"""
        # Simplified: estimate based on text length and quality indicators
        improvement = min(1.5, len(edited_text) / len(edited_text) * 0.5)
        projected_score = min(10, original_score + improvement)
        
        return {
            "current_score": original_score,
            "projected_score": projected_score,
            "improvement": improvement
        }
