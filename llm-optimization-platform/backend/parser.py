from bs4 import BeautifulSoup
import requests
from typing import Dict, List


class ContentParser:
    """Parse HTML content and extract semantic sections"""
    
    def parse_url(self, url: str) -> Dict:
        """Fetch and parse HTML from URL"""
        try:
            response = requests.get(url, timeout=10, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            response.raise_for_status()
            return self.parse_html(response.text, url)
        except requests.RequestException as e:
            return {
                "success": False,
                "error": f"Failed to fetch URL: {str(e)}",
                "sections": []
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Parse error: {str(e)}",
                "sections": []
            }
    
    def parse_html(self, html: str, source_url: str = None) -> Dict:
        """Extract semantic sections from HTML"""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            sections = []
            
            # Extract headings
            for heading in soup.find_all(['h1', 'h2', 'h3']):
                text = heading.get_text(strip=True)
                if len(text) > 3:  # Skip very short headings
                    sections.append({
                        "id": f"section_{len(sections)}",
                        "type": "heading",
                        "content": text,
                        "html": str(heading),
                        "source_url": source_url
                    })
            
            # Extract paragraphs
            for para in soup.find_all('p'):
                text = para.get_text(strip=True)
                if len(text) > 20:  # Skip short paragraphs
                    sections.append({
                        "id": f"section_{len(sections)}",
                        "type": "paragraph",
                        "content": text,
                        "html": str(para),
                        "source_url": source_url
                    })
            
            # Extract lists
            for ul in soup.find_all(['ul', 'ol']):
                items = [li.get_text(strip=True) for li in ul.find_all('li')]
                if items:
                    sections.append({
                        "id": f"section_{len(sections)}",
                        "type": "list",
                        "content": " | ".join(items),
                        "html": str(ul),
                        "source_url": source_url
                    })
            
            # Extract CTAs (buttons, links with specific classes)
            for cta in soup.find_all(['button', 'a'], class_=lambda x: x and ('btn' in x.lower() or 'cta' in x.lower())):
                text = cta.get_text(strip=True)
                if len(text) > 3:
                    sections.append({
                        "id": f"section_{len(sections)}",
                        "type": "cta",
                        "content": text,
                        "html": str(cta),
                        "source_url": source_url
                    })
            
            return {
                "success": True,
                "sections": sections,
                "error": None
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"HTML parsing error: {str(e)}",
                "sections": []
            }
