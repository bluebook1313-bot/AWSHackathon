import json
from datetime import datetime
from typing import Dict, List


class AssetGenerator:
    """Generate production-ready assets from approved recommendations"""
    
    def generate(self, recommendations: List[Dict], sections: Dict) -> Dict:
        """Generate HTML, CSS, and JSON assets"""
        # Filter for approved recommendations only
        approved = [r for r in recommendations if r.get('status') == 'approved']
        
        if not approved:
            return {
                "success": False,
                "error": "No approved recommendations to generate assets from"
            }
        
        html_parts = []
        css_parts = []
        
        for rec in approved:
            # Use edited text if available, otherwise proposed text
            text = rec.get('edited_text') or rec.get('proposed_text', '')
            section_id = rec.get('section_id', 'unknown')
            
            # Generate HTML
            html_parts.append(f'''
    <section id="{section_id}" class="optimized-section">
        <div class="content">
            {text}
        </div>
        <div class="metadata">
            <span class="improvement">+{rec['estimated_impact']['improvement']:.1f} score improvement</span>
        </div>
    </section>''')
            
            # Generate CSS
            css_parts.append(f'''
.optimized-section {{
    margin: 20px 0;
    padding: 20px;
    background: #f8f9fa;
    border-left: 4px solid #0066cc;
    border-radius: 4px;
}}

.optimized-section .content {{
    font-size: 16px;
    line-height: 1.6;
    color: #333;
}}

.optimized-section .metadata {{
    margin-top: 10px;
    font-size: 12px;
    color: #666;
}}

.optimized-section .improvement {{
    background: #28a745;
    color: white;
    padding: 2px 8px;
    border-radius: 3px;
}}''')
        
        # Build complete HTML
        html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LLM Optimized Content - Generated {datetime.now().strftime("%Y-%m-%d")}</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <header>
        <h1>LLM Optimized Content</h1>
        <p>Generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
    </header>
    <main>
{''.join(html_parts)}
    </main>
    <footer>
        <p>Optimized for ChatGPT, Claude, and Gemini</p>
    </footer>
</body>
</html>'''
        
        # Build complete CSS
        css = f'''/* LLM Optimization Platform - Generated Styles */
/* Generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} */

* {{
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}}

body {{
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
    line-height: 1.6;
    color: #333;
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px;
}}

header {{
    background: #0066cc;
    color: white;
    padding: 30px;
    border-radius: 8px;
    margin-bottom: 30px;
}}

header h1 {{
    font-size: 32px;
    margin-bottom: 10px;
}}

header p {{
    font-size: 14px;
    opacity: 0.9;
}}

main {{
    background: white;
    padding: 20px;
}}

footer {{
    margin-top: 40px;
    padding: 20px;
    text-align: center;
    color: #666;
    border-top: 1px solid #ddd;
}}

{''.join(css_parts)}'''
        
        # Build JSON metadata
        json_data = {
            "generated_at": datetime.now().isoformat(),
            "total_recommendations": len(approved),
            "recommendations": approved,
            "estimated_total_improvement": sum(r['estimated_impact']['improvement'] for r in approved),
            "affected_systems": list(set(
                system for r in approved for system in r.get('affected_llms', [])
            ))
        }
        
        # Build instructions
        instructions = f"""# Implementation Instructions

## Files Generated
- index.html: Optimized content structure
- styles.css: Styling for optimized content
- content.json: Metadata and recommendation details

## Deployment Steps

1. Review the generated HTML and CSS files
2. Test the content in a staging environment
3. Backup your current website content
4. Upload index.html and styles.css to your web server
5. Update your website to use the optimized content
6. Monitor LLM system responses to verify improvements

## Recommendations Applied
Total: {len(approved)} recommendations
Estimated improvement: +{sum(r['estimated_impact']['improvement'] for r in approved):.1f} points

## Affected LLM Systems
{', '.join(json_data['affected_systems'])}

## Generated on
{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""
        
        return {
            "success": True,
            "html": html,
            "css": css,
            "json": json.dumps(json_data, indent=2),
            "instructions": instructions
        }
