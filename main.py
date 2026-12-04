"""
Daily Trends Digest Agent - Main Entry Point.

Collects technology news from multiple RSS feeds, removes duplicates,
selects the 5 most recent and relevant articles, and uses Google Gemini
to generate a readable daily digest and social media post ideas.
"""

from __future__ import annotations

from datetime import datetime
import os
import sys

from dotenv import load_dotenv

from ai_summarizer import (
    DEFAULT_GEMINI_MODEL,
    DailyTechDigest,
    GeminiDigestError,
    generate_tech_digest,
)
from rss_fetcher import collect_top_tech_news


def _configure_windows_console() -> None:
    """Ensure UTF-8 output works cleanly on Windows PowerShell / CMD."""
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass


def _print_divider(char: str = "=", width: int = 72) -> None:
    """Print a horizontal divider line."""
    print(char * width)


def _display_digest(digest: DailyTechDigest, stats: dict, model_name: str) -> None:
    """Print the generated digest and social media ideas in a clean format."""
    today_str = datetime.now().strftime("%B %d, %Y")

    print()
    _print_divider("=")
    print(f"  DAILY TRENDS DIGEST AGENT  |  {today_str}")
    _print_divider("=")
    print(
        f"  Feeds succeeded : {stats['feeds_succeeded']}/{stats['total_feeds']}\n"
        f"  Articles fetched: {stats['total_fetched']} "
        f"(Duplicates removed: {stats['duplicates_removed']})\n"
        f"  Selected top    : {len(stats['articles'])} articles\n"
        f"  AI Model        : {model_name}"
    )
    _print_divider("=")

    print("\n5-BULLET DAILY TECHNOLOGY NEWS DIGEST")
    _print_divider("-")
    for idx, item in enumerate(digest.digest_items, start=1):
        print(f"\n{idx}. {item.bullet_headline}")
        print(f"   {item.explanation}")
        print(f"   Source: {item.source_url}")

    print("\n\n3 CREATIVE SOCIAL MEDIA POST IDEAS (FOR A TECH BRAND)")
    _print_divider("-")
    for idx, post in enumerate(digest.social_media_posts, start=1):
        hashtags_str = " ".join(
            tag if tag.startswith("#") else f"#{tag}" for tag in post.hashtags
        )
        print(f"\nIdea {idx} [{post.platform}]")
        print(f"   {post.hook_and_copy}")
        if hashtags_str:
            print(f"   {hashtags_str}")

    print()
    _print_divider("=")
    print("  Digest generated successfully!")
    _print_divider("=")


def main() -> int:
    """Run the Daily Trends Digest Agent workflow."""
    _configure_windows_console()

    # Load environment variables securely from .env (if present).
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model_name = os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL

    if not api_key or api_key == "your_gemini_api_key_here":
        print(
            "\n[Error] GEMINI_API_KEY is not configured.\n"
            "1. Copy '.env.example' to '.env'.\n"
            "2. Add your Google Gemini API key from https://aistudio.google.com/apikey\n"
            "3. Run 'python main.py' again.\n"
        )
        return 1

    print("\n[1/3] Fetching technology news from RSS feeds...")
    stats = collect_top_tech_news(top_n=5)

    for warning in stats["warnings"]:
        print(f"  [Warning] {warning}")

    top_articles = stats["articles"]
    if not top_articles:
        print(
            "\n[Error] Could not retrieve any news articles from the RSS feeds.\n"
            "Please check your internet connection and try again.\n"
        )
        return 1

    print(
        f"[2/3] Collected {stats['total_fetched']} articles, "
        f"removed {stats['duplicates_removed']} duplicates, "
        f"selected top {len(top_articles)} stories."
    )
    print(f"[3/3] Generating AI digest with Google Gemini ({model_name})...")

    try:
        digest = generate_tech_digest(
            articles=top_articles,
            api_key=api_key,
            model_name=model_name,
        )
    except GeminiDigestError as exc:
        print(f"\n[AI Error] {exc}\n")
        return 1

    _display_digest(digest, stats, model_name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
