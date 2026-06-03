# src/opportunity.py
import os
import logging
import json
from datetime import datetime
from ddgs import DDGS
import google.generativeai as genai
from config import TECH_ROLES, SCHOLARSHIP_COUNTRIES

logger = logging.getLogger(__name__)


def perform_web_searches(roles_str: str, countries_str: str) -> str:
    """
    Performs DuckDuckGo searches for remote jobs, scholarships, hackathons, and AI tools.
    Returns a formatted string containing all search results.
    """
    queries = {
        "jobs": [
            f"remote entry level software engineer AI ML developer jobs hiring globally Pakistan evenings 2026",
            f"remote tech internships apprentice graduate program hiring internationally 2026"
        ],
        "scholarships": [
            f"fully funded European scholarships Master exchange program Pakistani students 2026 2027",
            f"Erasmus Mundus scholarship Germany Netherlands Sweden Finland open applications 2026"
        ],
        "hackathons": [
            f"upcoming tech hackathons coding competitions fellowship events 2026"
        ],
        "ai_tools": [
            f"new AI tools frameworks emerging technologies 2026"
        ],
        "learning_resources": [
            f"best free learning resources tutorials courses AI ML full stack software engineering 2026"
        ]
    }

    search_data = []
    
    try:
        with DDGS() as ddgs:
            for category, query_list in queries.items():
                category_results = []
                for query in query_list:
                    logger.info(f"Performing DDG search for query: '{query}'")
                    try:
                        results = ddgs.text(query, max_results=5)
                        if results:
                            for r in results:
                                title = r.get('title', 'No Title')
                                link = r.get('href', 'No Link')
                                snippet = r.get('body', 'No Snippet')
                                category_results.append(
                                    f"Title: {title}\nLink: {link}\nSnippet: {snippet}\n"
                                )
                    except Exception as se:
                        logger.error(f"Search failed for query '{query}': {se}")
                
                if category_results:
                    search_data.append(f"=== CATEGORY: {category.upper()} ===\n" + "\n".join(category_results))
    except Exception as e:
        logger.error(f"Error initializing DDGS: {e}")

    return "\n\n".join(search_data)


def fetch_career_digest_data() -> dict | None:
    """
    Queries Gemini API after performing local web searches to aggregate
    remote jobs, European scholarships, tech events, and learning resources.
    Returns a dict with the structured data or None on failure.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        logger.error("GEMINI_API_KEY not found in environment variables.")
        return None

    genai.configure(api_key=api_key)

    # Use gemini-2.5-flash or gemini-3.5-flash depending on availability
    # gemini-2.5-flash is stable and widely accessible on AI Studio free tier
    model_name = "gemini-2.5-flash"
    current_date = datetime.now().strftime("%Y-%m-%d")
    
    roles_str = ", ".join(TECH_ROLES)
    countries_str = ", ".join(SCHOLARSHIP_COUNTRIES)

    logger.info("Starting web searches for career and scholarship info...")
    search_context = perform_web_searches(roles_str, countries_str)
    
    if not search_context:
        logger.warning("No search results gathered. Proceeding with empty context.")
        search_context = "No live web search context available."

    prompt = f"""
You are an expert career and scholarship advisor specializing in helping students, fresh graduates, and self-taught developers from Pakistan build international careers in technology and pursue higher education in Europe.

Your task is to process the following live web search context collected today ({current_date}) and extract, compile, and format a highly curated list of active, legitimate opportunities.

Search Context (Live Web Results):
\"\"\"
{search_context}
\"\"\"

Requirements:
1. **Remote Jobs**: Extract 2-3 remote tech jobs or internships from the search context in: {roles_str}.
   - Emphasize roles that allow working from Pakistan (GMT+5) during evening/night hours or international remote roles hiring globally.
2. **European Scholarships**: Extract 1-2 fully or partially funded European scholarships or exchange programs open to Pakistani/international applicants (targeting countries like: {countries_str}).
   - Provide comprehensive details (tuition, living allowance, etc.).
   - Include a step-by-step application process, tips to improve selection, common mistakes, IELTS/TOEFL requirements (and alternatives like English Proficiency Certificates), and a preparation timeline.
3. **Hackathons & Tech Events**: Extract 1-2 upcoming hackathons, competitions, or technology events.
4. **AI Tools**: Extract 2 new AI tools, frameworks, or technologies from the search results that are gaining industry adoption.
5. **Learning Resources**: Extract 2 high-quality learning resources (tutorials, courses, or guides) from the search results.
6. **Career Alignment Checklist**: Provide 3 questions the user should ask themselves before applying to these opportunities to determine if they align with their long-term goals.

You MUST respond strictly in JSON format matching the following schema. Do not include markdown code block formatting (like ```json ... ```) in your output, just the raw JSON text.

JSON Schema:
{{
  "jobs": [
    {{
      "title": "Job Title",
      "company": "Company Name",
      "remote_type": "Remote (Worldwide / Pakistan evenings)",
      "skills": ["Skill 1", "Skill 2"],
      "experience_level": "Beginner / Intermediate / Internship / Freelance",
      "salary": "Salary rate if available, otherwise 'Not specified'",
      "deadline": "YYYY-MM-DD or 'Not specified'",
      "application_link": "Official application URL"
    }}
  ],
  "scholarships": [
    {{
      "name": "Scholarship Name",
      "country": "Country name",
      "university_or_organization": "University or Organization name",
      "funding_coverage": "Tuition, living allowance, travel, insurance description",
      "eligibility_criteria": ["Criteria 1", "Criteria 2"],
      "required_documents": ["Document 1", "Document 2"],
      "deadline": "YYYY-MM-DD or 'Not specified'",
      "application_link": "Official application URL",
      "step_by_step_process": ["Step 1...", "Step 2..."],
      "tips": ["Tip 1", "Tip 2"],
      "common_mistakes": ["Mistake 1", "Mistake 2"],
      "preparation_timeline": "Preparation timeline summary (e.g. Start 6 months before)",
      "ielts_requirement_and_alternatives": "IELTS requirement status and possible alternatives (e.g. English Proficiency Certificate from university)"
    }}
  ],
  "hackathons_and_events": [
    {{
      "name": "Event/Hackathon Name",
      "description": "Short description of the event, eligibility, and prizes if any",
      "date": "Event date or deadline YYYY-MM-DD",
      "link": "Official link"
    }}
  ],
  "ai_news_and_tools": [
    {{
      "title": "Tool/Technology Name",
      "description": "Short summary of what it is and how it is gaining adoption",
      "link": "Official link or reference"
    }}
  ],
  "learning_resources": [
    {{
      "title": "Resource Name",
      "category": "AI/ML or Software Engineering or Career Growth",
      "description": "Short summary of the resource and why it is useful",
      "link": "URL link"
    }}
  ],
  "reflection_questions": [
    "Question 1",
    "Question 2",
    "Question 3"
  ]
}}

Ensure that all links are complete, official, and direct URLs extracted from the search results. Double check that the opportunities are currently open and valid. Do not return placeholders.
"""

    try:
        logger.info(f"Querying Gemini API ({model_name}) to parse and format opportunity data...")
        model = genai.GenerativeModel(
            model_name=model_name,
            generation_config={"response_mime_type": "application/json"}
        )
        response = model.generate_content(prompt)
        
        if not response.text:
            logger.error("Gemini API returned empty response.")
            return None
            
        data = json.loads(response.text)
        logger.info("Successfully fetched and parsed opportunity data.")
        return data

    except json.JSONDecodeError as je:
        logger.error(f"Failed to parse JSON from Gemini response: {je}\nResponse content: {response.text if 'response' in locals() else 'None'}")
        return None
    except Exception as e:
        logger.error(f"Error fetching opportunities from Gemini: {e}")
        return None
