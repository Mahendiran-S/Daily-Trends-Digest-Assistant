"""
AI Summarizer Module for Daily Trends Digest Agent.

Uses the official Google GenAI SDK (`google-genai`) and a Gemini model to
generate a structured 5-bullet daily technology digest, short explanations,
original source links, and 3 creative social media post ideas.
"""

from __future__ import annotations

from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from pydantic import BaseModel, Field

from rss_fetcher import Article

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"


class DigestItem(BaseModel):
    """A single news item in the 5-bullet daily tech digest."""

    bullet_headline: str = Field(
        description="A concise, clear 1-line headline summarizing the news story."
    )
    explanation: str = Field(
        description="A short, beginner-friendly 2-3 sentence explanation of the news and why it matters."
    )
    source_url: str = Field(
        description="The exact original source URL from the provided article."
    )


class SocialMediaPost(BaseModel):
    """A creative social media post idea for a technology brand."""

    platform: str = Field(
        description="Target social media platform (e.g., LinkedIn, X/Twitter, Instagram)."
    )
    hook_and_copy: str = Field(
        description="Engaging post copy with a strong opening hook tailored for a tech brand."
    )
    hashtags: list[str] = Field(
        description="3 to 5 relevant hashtags (e.g., #TechNews, #AI)."
    )


class DailyTechDigest(BaseModel):
    """Structured output returned by Gemini for the daily tech digest."""

    digest_items: list[DigestItem] = Field(
        description="Exactly 5 bullet items covering the 5 provided news articles."
    )
    social_media_posts: list[SocialMediaPost] = Field(
        description="Exactly 3 creative social media post ideas for a technology brand."
    )


class GeminiDigestError(Exception):
    """Raised when the Gemini API fails to generate a valid digest."""


def _build_prompt(articles: list[Article]) -> str:
    """Build a grounded prompt from the real fetched RSS articles."""
    article_blocks: list[str] = []
    for idx, article in enumerate(articles, start=1):
        article_blocks.append(
            f"Article {idx}:\n"
            f"- Title: {article.title}\n"
            f"- Source: {article.source_name}\n"
            f"- Published Date: {article.published_date}\n"
            f"- Description: {article.description}\n"
            f"- Source URL: {article.source_url}"
        )

    joined_articles = "\n\n".join(article_blocks)

    return (
        "You are an expert technology news editor and social media strategist.\n"
        "Using ONLY the real technology news articles provided below, generate:\n"
        f"1. A simple {len(articles)}-bullet daily technology news digest, where each item has:\n"
        "   - A clear 1-line bullet headline.\n"
        "   - A short, beginner-friendly explanation (2-3 sentences) of what happened and why it matters.\n"
        "   - The EXACT original source_url copied verbatim from the article.\n"
        "2. 3 creative social media post ideas for a modern technology brand inspired by today's top stories.\n\n"
        "STRICT RULES:\n"
        "- Do NOT invent, fabricate, or hallucinate any news stories, facts, or URLs.\n"
        "- Every source_url MUST match one of the exact URLs provided below.\n"
        "- Keep the tone informative, clear, and engaging.\n\n"
        f"PROVIDED ARTICLES:\n\n{joined_articles}"
    )


def generate_tech_digest(
    articles: list[Article],
    api_key: str,
    model_name: str = DEFAULT_GEMINI_MODEL,
) -> DailyTechDigest:
    """
    Call the Google Gemini API to summarize the top articles and create
    social media post ideas.
    """
    if not articles:
        raise GeminiDigestError("No articles were provided to summarize.")

    if not api_key or api_key == "your_gemini_api_key_here":
        raise GeminiDigestError(
            "GEMINI_API_KEY is missing or still set to the placeholder value. "
            "Please add your real Google Gemini API key to the .env file."
        )

    prompt = _build_prompt(articles)

    try:
        # Initialize the modern Google GenAI client with the API key from .env.
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=DailyTechDigest,
            ),
        )
    except genai_errors.APIError as exc:
        status_code = getattr(exc, "code", None)
        if status_code in (401, 403):
            hint = "Check that your GEMINI_API_KEY in .env is valid and active."
        elif status_code == 429:
            hint = "API quota or rate limit exceeded. Wait a moment and try again."
        elif status_code == 404:
            hint = f"Model '{model_name}' was not found. Check GEMINI_MODEL in .env."
        elif status_code in (500, 503):
            hint = "Google Gemini service is temporarily unavailable. Try again shortly."
        else:
            hint = "Verify your API key, model name, and network connection."
        raise GeminiDigestError(
            f"Google Gemini API error ({status_code}): {exc.message} — {hint}"
        ) from exc
    except (ConnectionError, TimeoutError, OSError) as exc:
        raise GeminiDigestError(
            f"Network error while contacting Google Gemini API: {exc}. "
            "Please check your internet connection."
        ) from exc
    except Exception as exc:
        raise GeminiDigestError(
            f"Unexpected error while calling Google Gemini API: {exc}"
        ) from exc

    # Prefer SDK-parsed Pydantic model, with a JSON fallback.
    digest: DailyTechDigest | None = response.parsed
    if digest is None and response.text:
        try:
            digest = DailyTechDigest.model_validate_json(response.text)
        except Exception as exc:
            raise GeminiDigestError(
                f"Gemini returned an unexpected response format: {exc}"
            ) from exc

    if digest is None or not digest.digest_items:
        raise GeminiDigestError(
            "Gemini returned an empty response. Please try again."
        )

    # Enforce expected counts and verify every source_url matches a real fetched URL.
    digest.digest_items = digest.digest_items[: len(articles)]
    digest.social_media_posts = digest.social_media_posts[:3]

    valid_urls = {article.source_url for article in articles}
    for idx, item in enumerate(digest.digest_items):
        if item.source_url not in valid_urls:
            item.source_url = articles[idx].source_url

    return digest
