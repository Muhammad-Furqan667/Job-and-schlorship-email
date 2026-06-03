# src/digest.py
import logging
from datetime import datetime
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from src.opportunity import fetch_career_digest_data

logger = logging.getLogger(__name__)


def build_digest() -> str | None:
    """
    Fetch opportunity and scholarship data, render HTML digest.
    Returns rendered HTML string, or None if critical data missing.
    """
    logger.info("Fetching career and scholarship opportunity data...")
    data = fetch_career_digest_data()

    if not data:
        logger.error("No opportunity data was retrieved from the aggregator. Aborting digest build.")
        return None

    context = {
        "generated_at": datetime.now().strftime("%A, %B %d %Y at %I:%M %p"),
        "date_title": datetime.now().strftime("%A, %B %d"),
        "jobs": data.get("jobs", []),
        "scholarships": data.get("scholarships", []),
        "hackathons_and_events": data.get("hackathons_and_events", []),
        "ai_news_and_tools": data.get("ai_news_and_tools", []),
        "learning_resources": data.get("learning_resources", []),
        "reflection_questions": data.get("reflection_questions", []),
    }

    env = Environment(loader=FileSystemLoader("templates"))
    template = env.get_template("digest.html")
    rendered = template.render(**context)

    # Save preview for debugging — open in browser to check layout
    preview_path = Path("digest_preview.html")
    preview_path.write_text(rendered, encoding="utf-8")
    logger.info(f"Digest preview saved: {preview_path}")

    return rendered

