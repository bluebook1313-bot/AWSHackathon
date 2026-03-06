import os
import json
import asyncio
from typing import Dict, List
from openai import OpenAI
from anthropic import Anthropic
import google.generativeai as genai


class LLMScorer:
    """Score content sections using multiple LLM systems"""
    
    def __init__(self):
        """Initialize API clients"""
        self.openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.anthropic_client = Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
        genai.configure(api_key=os.getenv('GOOGLE_API_KEY'))
    
    async def score_section(self, section: Dict, systems: List[str] = None) -> Dict:
        """Score content section across specified LLM systems"""
        if systems is None:
            systems = ['chatgpt', 'claude', 'gemini']
        
        prompt = self._create_scoring_prompt(section['content'])
        
        # Call APIs in parallel
        tasks = []
        system_names = []
        
        if 'chatgpt' in systems:
            tasks.append(self._score_with_openai(prompt))
            system_names.append('chatgpt')
        if 'claude' in systems:
            tasks.append(self._score_with_anthropic(prompt))
            system_names.append('claude')
        if 'gemini' in systems:
            tasks.append(self._score_with_gemini(prompt))
            system_names.append('gemini')
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Build scores dict, handling errors
        scores = {}
        for system_name, result in zip(system_names, results):
            if isinstance(result, Exception):
                scores[system_name] = {
                    "score": 5.0,
                    "factors": [],
                    "error": str(result)
                }
            else:
                scores[system_name] = result
        
        return {
            "section_id": section['id'],
            "scores": scores
        }
    
    def _create_scoring_prompt(self, content: str) -> str:
        """Create scoring prompt for LLMs"""
        return f"""Analyze this content for LLM optimization and provide a score from 1-10.

Content: {content}

Evaluate on these factors:
- Relevance (30%): Topic clarity and keyword presence
- Clarity (25%): Readability and structure  
- Completeness (20%): Information depth
- Authority (15%): Credibility signals
- Engagement (10%): Call-to-action effectiveness

Return ONLY valid JSON in this exact format:
{{
  "score": 7.5,
  "factors": [
    {{"name": "relevance", "score": 8.0, "explanation": "Strong keyword presence", "impact": "positive"}},
    {{"name": "clarity", "score": 7.0, "explanation": "Good structure but could be clearer", "impact": "neutral"}},
    {{"name": "completeness", "score": 7.5, "explanation": "Adequate information depth", "impact": "positive"}},
    {{"name": "authority", "score": 7.0, "explanation": "Some credibility signals present", "impact": "neutral"}},
    {{"name": "engagement", "score": 8.0, "explanation": "Clear call-to-action", "impact": "positive"}}
  ]
}}"""
    
    async def _score_with_openai(self, prompt: str) -> Dict:
        """Call OpenAI API"""
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                temperature=0.3
            )
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
    
    async def _score_with_anthropic(self, prompt: str) -> Dict:
        """Call Anthropic API"""
        try:
            response = self.anthropic_client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            # Extract JSON from response
            content = response.content[0].text
            # Find JSON in response
            start = content.find('{')
            end = content.rfind('}') + 1
            if start >= 0 and end > start:
                return json.loads(content[start:end])
            return json.loads(content)
        except Exception as e:
            raise Exception(f"Anthropic API error: {str(e)}")
    
    async def _score_with_gemini(self, prompt: str) -> Dict:
        """Call Google AI API"""
        try:
            model = genai.GenerativeModel('gemini-pro')
            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                )
            )
            # Extract JSON from response
            content = response.text
            start = content.find('{')
            end = content.rfind('}') + 1
            if start >= 0 and end > start:
                return json.loads(content[start:end])
            return json.loads(content)
        except Exception as e:
            raise Exception(f"Google AI API error: {str(e)}")
