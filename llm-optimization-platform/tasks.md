# Implementation Plan: LLM Optimization Platform

## Overview

This implementation plan breaks down the LLM Optimization Platform into actionable coding tasks. The platform is a hackathon MVP with a Python/FastAPI backend, React frontend, and direct LLM API integrations. The focus is on delivering all 10 requirements in a working end-to-end demo.

## Tasks

- [x] 1. Set up project structure and dependencies
  - Create backend directory with FastAPI project structure
  - Create frontend directory with React app (using Vite or Create React App)
  - Set up Python virtual environment and install dependencies: fastapi, uvicorn, beautifulsoup4, requests, openai, anthropic, google-generativeai, pydantic
  - Set up React dependencies: axios, react, react-dom
  - Create .env file template for API keys (OPENAI_API_KEY, ANTHROPIC_API_KEY, GOOGLE_API_KEY)
  - Create basic README with setup instructions
  - _Requirements: 7.1, 7.2, 7.3_

- [x] 2. Implement HTML parser with BeautifulSoup
  - [x] 2.1 Create parser.py with ContentParser class
    - Implement parse_url() method to fetch HTML from URLs with error handling
    - Implement parse_html() method to extract sections (headings, paragraphs, lists)
    - Return structured section data with id, type, content, and html fields
    - Handle parse errors with descriptive error messages
    - _Requirements: 1.1, 7.1, 7.2, 7.3, 7.4, 7.5, 9.1, 9.2, 9.3_
  
  - [ ]* 2.2 Write unit tests for HTML parser
    - Test basic HTML parsing with headings and paragraphs
    - Test list extraction
    - Test error handling for invalid URLs
    - Test error handling for malformed HTML
    - _Requirements: 9.1, 9.2, 9.3_

- [x] 3. Implement LLM scoring engine
  - [x] 3.1 Create scorer.py with LLMScorer class
    - Initialize API clients for OpenAI, Anthropic, and Google AI
    - Implement score_section() method that calls all three LLM APIs in parallel
    - Create scoring prompt that evaluates relevance, clarity, completeness, authority, engagement
    - Parse JSON responses from LLMs with score (1-10) and factor breakdowns
    - Implement individual methods: _score_with_openai(), _score_with_anthropic(), _score_with_gemini()
    - Handle API errors (rate limits, timeouts, invalid responses) with user-friendly messages
    - _Requirements: 1.2, 1.3, 1.4, 1.5, 8.1, 8.2, 8.3, 10.1, 10.2, 10.3, 10.4, 10.5_
  
  - [ ]* 3.2 Write unit tests for LLM scorer
    - Test score range validation (1-10)
    - Test that all three LLM systems return scores
    - Test error handling with mocked API failures
    - _Requirements: 1.2, 8.2_

- [x] 4. Implement competitor analysis
  - [x] 4.1 Create competitor_analyzer.py with CompetitorAnalyzer class
    - Define hardcoded list of competitor URLs (3-5 major banks)
    - Implement find_competitors() method to fetch and parse competitor content
    - Implement score_competitors() method to score competitor sections using LLMScorer
    - Implement compare_scores() method to identify gaps where competitors score higher
    - Return structured comparison data with side-by-side scores
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_
  
  - [ ]* 4.2 Write unit tests for competitor analysis
    - Test competitor content extraction
    - Test score comparison logic
    - Test gap identification when competitor scores higher
    - _Requirements: 2.3, 2.4_

- [x] 5. Implement recommendation generator
  - [x] 5.1 Create recommendations.py with RecommendationGenerator class
    - Implement generate() method that analyzes low-scoring factors
    - For each factor below threshold, create recommendation with description
    - Implement _generate_improved_text() method using LLM API to create proposed text
    - Calculate estimated impact (current score, projected score, improvement)
    - Include affected_llms list for each recommendation
    - Set initial status to "pending"
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 8.3_
  
  - [ ]* 5.2 Write unit tests for recommendation generator
    - Test that recommendations are generated for scores below 10
    - Test that recommendations include original and proposed text
    - Test estimated impact calculation
    - _Requirements: 3.1, 3.2, 3.3_

- [x] 6. Implement production asset generator
  - [x] 6.1 Create assets.py with AssetGenerator class
    - Implement generate() method that filters approved recommendations
    - Generate HTML file with optimized content sections
    - Generate CSS file with styling for optimized sections
    - Generate JSON file with recommendation metadata and timestamps
    - Include implementation instructions in output
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 6.7_
  
  - [ ]* 6.2 Write unit tests for asset generator
    - Test that only approved recommendations are included
    - Test HTML, CSS, and JSON output format
    - Test that instructions are included
    - _Requirements: 6.5, 6.7_

- [x] 7. Implement FastAPI backend routes
  - [x] 7.1 Create main.py with FastAPI app and in-memory storage
    - Initialize FastAPI app with CORS middleware for frontend
    - Create global dictionaries: content_store, score_store, recommendation_store, competitor_store
    - Define Pydantic models for request/response validation
    - _Requirements: 1.1, 7.1_
  
  - [x] 7.2 Implement /api/parse endpoint
    - Accept URL or raw HTML in request body
    - Call ContentParser.parse_url() or parse_html()
    - Store parsed sections in content_store
    - Return sections list with success/error status
    - _Requirements: 1.1, 7.1, 7.2, 7.3, 7.4, 7.5, 9.1_
  
  - [x] 7.3 Implement /api/analyze endpoint
    - Accept section_id and optional systems list (default: all three)
    - Retrieve section from content_store
    - Call LLMScorer.score_section() with specified systems
    - Store scores in score_store
    - Return scores with factor breakdowns
    - _Requirements: 1.2, 1.3, 1.4, 1.5, 8.1, 8.2, 8.4, 10.1, 10.2_
  
  - [x] 7.4 Implement /api/competitors endpoint
    - Accept section_id
    - Call CompetitorAnalyzer.find_competitors() and score_competitors()
    - Store competitor data in competitor_store
    - Return competitor content with comparison data
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_
  
  - [x] 7.5 Implement /api/recommendations endpoint
    - Accept section_id
    - Retrieve scores from score_store
    - Call RecommendationGenerator.generate()
    - Store recommendations in recommendation_store
    - Return recommendations list with estimated impacts
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_
  
  - [x] 7.6 Implement /api/recommendations/{rec_id}/approve endpoint
    - Accept rec_id in path
    - Update recommendation status to "approved" in recommendation_store
    - Return updated recommendation
    - _Requirements: 5.1, 5.2, 5.6_
  
  - [x] 7.7 Implement /api/recommendations/{rec_id}/reject endpoint
    - Accept rec_id in path
    - Update recommendation status to "rejected" in recommendation_store
    - Return updated recommendation
    - _Requirements: 5.1, 5.3, 5.6_
  
  - [x] 7.8 Implement /api/recommendations/{rec_id}/edit endpoint
    - Accept rec_id in path and new_text in request body
    - Update recommendation with edited_text field
    - Recalculate estimated impact using LLMScorer
    - Return updated recommendation with new projected score
    - _Requirements: 5.4, 5.5_
  
  - [x] 7.9 Implement /api/assets/generate endpoint
    - Filter recommendations for status="approved"
    - Call AssetGenerator.generate() with approved recommendations
    - Return HTML, CSS, JSON files as downloadable response
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 6.7_

- [ ] 8. Checkpoint - Backend functionality complete
  - Test all API endpoints manually using curl or Postman
  - Verify in-memory storage works correctly
  - Verify error handling returns appropriate messages
  - Ensure all tests pass, ask the user if questions arise.

- [x] 9. Implement React frontend components
  - [x] 9.1 Create App.jsx with main application structure
    - Set up state management with useState hooks for url, sections, scores, recommendations
    - Create axios instance for API calls
    - Implement basic layout with header and main content area
    - _Requirements: 1.1, 7.1_
  
  - [x] 9.2 Create URLInput component
    - Input field for URL entry
    - Button to trigger parseContent() API call
    - Display loading state during parsing
    - Display error messages if parsing fails
    - _Requirements: 7.1, 7.4_
  
  - [x] 9.3 Create SectionsList component
    - Display parsed sections in a list or grid
    - Show section type (heading, paragraph, list) and preview of content
    - Make sections clickable to trigger analysis
    - Highlight selected section
    - _Requirements: 1.1, 1.5, 9.1, 9.2_
  
  - [x] 9.4 Create ScoresDisplay component
    - Display scores for ChatGPT, Claude, and Gemini in separate cards
    - Show overall score (1-10) prominently
    - Display factor breakdown with individual scores and explanations
    - Highlight low-scoring factors in red or warning color
    - Use progress bars or visual indicators for scores
    - _Requirements: 1.2, 1.3, 1.4, 8.1, 8.2, 10.1, 10.2, 10.3, 10.4, 10.5_
  
  - [x] 9.5 Create CompetitorComparison component
    - Display competitor content side-by-side with HSBC content
    - Show competitor scores next to HSBC scores
    - Highlight areas where competitors score higher
    - Display at least 3 competitor sources
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_
  
  - [x] 9.6 Create RecommendationCard component
    - Display recommendation description and affected LLMs
    - Show original text and proposed text side-by-side (preview)
    - Display estimated impact (current score → projected score)
    - Include Approve, Reject, and Edit buttons
    - Show status badge (pending, approved, rejected)
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 4.1, 4.2, 4.3, 5.1, 5.2, 5.3_
  
  - [x] 9.7 Create RecommendationEditor component
    - Textarea for editing proposed text
    - Save button to call /api/recommendations/{rec_id}/edit
    - Display recalculated estimated impact after edit
    - Cancel button to discard changes
    - _Requirements: 5.4, 5.5_
  
  - [x] 9.8 Create AssetGenerator component
    - Button to generate production assets (enabled when at least one recommendation approved)
    - Display generated HTML, CSS, and JSON in separate tabs or sections
    - Provide download buttons for each file type
    - Display implementation instructions
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 6.7_
  
  - [x] 9.9 Create LLMSystemSelector component
    - Checkboxes or toggle buttons for ChatGPT, Claude, Gemini
    - Allow user to select which systems to prioritize
    - Update recommendation rankings based on selection
    - _Requirements: 8.1, 8.4, 8.5_

- [x] 10. Implement frontend styling and UX
  - [x] 10.1 Create App.css with responsive layout
    - Use CSS Grid or Flexbox for responsive layout
    - Style all components with consistent color scheme
    - Add hover effects and transitions for interactive elements
    - Ensure mobile-friendly responsive design
    - _Requirements: 4.1, 4.2, 4.3_
  
  - [x] 10.2 Add loading states and error handling
    - Show spinners during API calls
    - Display error messages in user-friendly format
    - Add toast notifications for success/error actions
    - _Requirements: 7.4_
  
  - [x] 10.3 Implement real-time preview updates
    - Update preview immediately when recommendation is edited
    - Highlight changes between original and proposed text
    - Use diff-style visualization for text changes
    - _Requirements: 4.4, 4.5_

- [x] 11. Integration and wiring
  - [x] 11.1 Connect frontend to backend API
    - Configure axios baseURL to point to FastAPI backend
    - Implement error handling for network failures
    - Add request/response interceptors for debugging
    - _Requirements: 1.1, 7.1_
  
  - [x] 11.2 Implement end-to-end user flow
    - Wire URL input → parse → sections display
    - Wire section click → analyze → scores display
    - Wire scores → competitor analysis → comparison display
    - Wire scores → recommendations → recommendation cards
    - Wire approve/reject/edit → status updates
    - Wire generate assets → download files
    - _Requirements: 1.1, 1.2, 2.1, 3.1, 4.1, 5.1, 6.1_
  
  - [ ]* 11.3 Write integration tests
    - Test complete flow from URL input to asset generation
    - Test error handling at each step
    - Test state management across components
    - _Requirements: 1.1, 6.1_

- [ ] 12. Checkpoint - Full application working
  - Test complete user flow manually in browser
  - Verify all 10 requirements are met
  - Test with real HSBC URLs
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 13. Demo preparation and polish
  - [ ] 13.1 Create demo data and test scenarios
    - Prepare 2-3 HSBC URLs for demo
    - Test with competitor URLs to ensure comparison works
    - Verify LLM API calls work with all three systems
    - _Requirements: 2.1, 8.1_
  
  - [ ] 13.2 Add demo-friendly features
    - Add sample data loading for offline demo
    - Add "Skip Analysis" button to use cached results
    - Improve error messages for demo environment
    - _Requirements: 7.4_
  
  - [ ] 13.3 Performance optimization
    - Add caching for repeated API calls
    - Optimize frontend rendering for large section lists
    - Add pagination if needed for many sections
    - _Requirements: 1.5_
  
  - [ ] 13.4 Documentation and deployment
    - Update README with demo instructions
    - Add environment variable setup guide
    - Create deployment script for hackathon presentation
    - Document known limitations and future enhancements
    - _Requirements: 6.7_

- [ ] 14. Final checkpoint - Demo ready
  - Run through complete demo scenario
  - Verify all features work smoothly
  - Prepare talking points for hackathon presentation
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP delivery
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation at key milestones
- Focus on getting the happy path working first, then add error handling
- LLM API calls may be slow - consider adding loading indicators early
- In-memory storage is sufficient for hackathon demo - no database needed
- Manual testing is prioritized over comprehensive automated testing given hackathon timeline
