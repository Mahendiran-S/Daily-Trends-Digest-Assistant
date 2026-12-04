"""
RSS Fetcher Module for Daily Trends Digest Agent.

Fetches technology news from multiple RSS feeds using `requests` and `feedparser`,
cleans HTML descriptions, removes duplicate articles, and selects the 5 most
recent and relevant technology news stories.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import datetime, timezone
from html import unescape
import re
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

import feedparser
import requests

# At least 5 reliable technology RSS feeds (6 included for resilience).
DEFAULT_RSS_FEEDS: dict[str, str] = {
    "TechCrunch": "https://techcrunch.com/feed/",
    "Ars Technica": "https://feeds.arstechnica.com/arstechnica/index",
    "The Verge": "https://www.theverge.com/rss/index.xml",
    "Wired": "https://www.wired.com/feed/rss",
    "MIT Technology Review": "https://www.technologyreview.com/feed/",
    "Hacker News": "https://hnrss.org/frontpage",
}

# Keywords used to boost relevance for core technology topics.
TECH_RELEVANCE_KEYWORDS: tuple[str, ...] = (
    "ai",
    "artificial intelligence",
    "machine learning",
    "llm",
    "model",
    "software",
    "developer",
    "programming",
    "open source",
    "cybersecurity",
    "security",
    "cloud",
    "chip",
    "semiconductor",
    "quantum",
    "robotics",
    "startup",
    "api",
    "data",
    "linux",
    "google",
    "openai",
    "anthropic",
    "microsoft",
    "apple",
    "nvidia",
    "meta",
)

# Query parameters commonly used for tracking that should be ignored when deduplicating URLs.
_TRACKING_PARAMS: frozenset[str] = frozenset(
    {
        "utm_source",
        "utm_medium",
        "utm_campaign",
        "utm_term",
        "utm_content",
        "ref",
        "source",
        "fbclid",
        "gclid",
    }
)


@dataclass
class Article:
    """Represents a single cleaned news article extracted from an RSS feed."""

    title: str
    description: str
    published_date: str
    published_timestamp: float
    source_url: str
    source_name: str
    relevance_score: float = 0.0


def _clean_html(raw_text: str, max_length: int = 400) -> str:
    """Strip HTML tags, decode HTML entities, and normalize whitespace."""
    if not raw_text:
        return "No description available."

    # Remove HTML tags and unescape HTML entities (e.g., &amp; -> &).
    no_tags = re.sub(r"<[^>]+>", " ", raw_text)
    decoded = unescape(no_tags)
    cleaned = re.sub(r"\s+", " ", decoded).strip()

    if not cleaned:
        return "No description available."

    # Truncate gracefully at a word boundary if the description is very long.
    if len(cleaned) > max_length:
        truncated = cleaned[:max_length].rsplit(" ", 1)[0]
        return f"{truncated}..."

    return cleaned


def _normalize_url(url: str) -> str:
    """Normalize a URL by removing tracking query params and trailing slashes."""
    parsed = urlparse(url.strip())
    filtered_query = [
        (k, v)
        for k, v in parse_qsl(parsed.query, keep_blank_values=True)
        if k.lower() not in _TRACKING_PARAMS
    ]
    normalized_path = parsed.path.rstrip("/") or "/"
    return urlunparse(
        (
            parsed.scheme.lower(),
            parsed.netloc.lower(),
            normalized_path,
            "",
            urlencode(filtered_query),
            "",
        )
    )


def _normalize_title(title: str) -> str:
    """Normalize an article title for duplicate comparison."""
    lowered = title.lower().strip()
    alnum_only = re.sub(r"[^a-z0-9\s]", "", lowered)
    return re.sub(r"\s+", " ", alnum_only).strip()


def _parse_published_date(entry: dict) -> tuple[str, float]:
    """Extract a UTC formatted date string and epoch timestamp from a feed entry."""
    time_struct = entry.get("published_parsed") or entry.get("updated_parsed")
    if time_struct is None:
        return "Unknown date", 0.0

    try:
        timestamp = float(calendar.timegm(time_struct))
        dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
        return dt.strftime("%Y-%m-%d %H:%M UTC"), timestamp
    except (TypeError, ValueError, OverflowError):
        return "Unknown date", 0.0


def fetch_feed(
    source_name: str,
    feed_url: str,
    timeout: int = 10,
) -> tuple[list[Article], str | None]:
    """
    Fetch and parse a single RSS feed.

    Returns:
        A tuple of (list_of_articles, error_message_or_none).
    """
    headers = {
        "User-Agent": "DailyTrendsDigestAgent/1.0 (+https://github.com/nexlevr)"
    }

    try:
        response = requests.get(feed_url, headers=headers, timeout=timeout)
        response.raise_for_status()
    except requests.Timeout:
        return [], f"{source_name}: Request timed out after {timeout}s."
    except requests.ConnectionError:
        return [], f"{source_name}: Network connection error (check internet)."
    except requests.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        return [], f"{source_name}: HTTP error {status}."
    except requests.RequestException as exc:
        return [], f"{source_name}: Failed to fetch feed ({exc})."

    try:
        parsed_feed = feedparser.parse(response.content)
    except Exception as exc:
        return [], f"{source_name}: Failed to parse RSS XML ({exc})."

    # Check if the feed returned any entries at all.
    entries = parsed_feed.get("entries", [])
    if not entries:
        return [], f"{source_name}: RSS feed is empty or has no readable entries."

    articles: list[Article] = []
    for entry in entries:
        title = _clean_html(entry.get("title", ""), max_length=200)
        source_url = (entry.get("link") or "").strip()

        # Skip malformed entries that lack a title or source link.
        if not title or title == "No description available." or not source_url:
            continue

        raw_description = (
            entry.get("summary")
            or entry.get("description")
            or (entry.get("content", [{}])[0].get("value") if entry.get("content") else "")
            or ""
        )
        description = _clean_html(raw_description)
        published_date, published_timestamp = _parse_published_date(entry)

        articles.append(
            Article(
                title=title,
                description=description,
                published_date=published_date,
                published_timestamp=published_timestamp,
                source_url=source_url,
                source_name=source_name,
            )
        )

    if not articles:
        return [], f"{source_name}: No valid articles found in feed."

    return articles, None


def remove_duplicates(articles: list[Article]) -> tuple[list[Article], int]:
    """
    Remove duplicate articles based on normalized URLs and normalized titles.

    Returns:
        A tuple of (unique_articles, number_of_duplicates_removed).
    """
    seen_urls: set[str] = set()
    seen_titles: set[str] = set()
    unique_articles: list[Article] = []
    duplicates_removed = 0

    for article in articles:
        norm_url = _normalize_url(article.source_url)
        norm_title = _normalize_title(article.title)

        if norm_url in seen_urls or (norm_title and norm_title in seen_titles):
            duplicates_removed += 1
            continue

        seen_urls.add(norm_url)
        if norm_title:
            seen_titles.add(norm_title)
        unique_articles.append(article)

    return unique_articles, duplicates_removed


def _score_article(article: Article, now_timestamp: float) -> float:
    """
    Score an article by recency and technology keyword relevance.

    Newer articles receive higher base scores (up to 100 points for brand-new
    stories, decaying by 1 point per hour), plus up to 25 bonus points for
    matching core technology keywords.
    """
    if article.published_timestamp > 0:
        age_hours = max(0.0, (now_timestamp - article.published_timestamp) / 3600.0)
        recency_score = max(0.0, 100.0 - age_hours)
    else:
        recency_score = 0.0

    combined_text = f"{article.title} {article.description}".lower()
    keyword_hits = sum(
        1
        for kw in TECH_RELEVANCE_KEYWORDS
        if re.search(rf"\b{re.escape(kw)}\b", combined_text)
    )
    relevance_bonus = min(25.0, keyword_hits * 5.0)

    return round(recency_score + relevance_bonus, 2)


def select_top_articles(articles: list[Article], count: int = 5) -> list[Article]:
    """Select the top `count` most recent and relevant technology news articles."""
    now_timestamp = datetime.now(tz=timezone.utc).timestamp()

    for article in articles:
        article.relevance_score = _score_article(article, now_timestamp)

    ranked = sorted(
        articles,
        key=lambda item: (item.relevance_score, item.published_timestamp),
        reverse=True,
    )
    return ranked[:count]


def collect_top_tech_news(
    feeds: dict[str, str] | None = None,
    top_n: int = 5,
) -> dict:
    """
    Collect articles from all configured RSS feeds, deduplicate them,
    and return the top `top_n` articles along with fetch statistics.
    """
    target_feeds = feeds or DEFAULT_RSS_FEEDS
    all_articles: list[Article] = []
    warnings: list[str] = []
    feeds_succeeded = 0

    for source_name, feed_url in target_feeds.items():
        fetched, error_msg = fetch_feed(source_name, feed_url)
        if error_msg:
            warnings.append(error_msg)
        if fetched:
            feeds_succeeded += 1
            all_articles.extend(fetched)

    total_fetched = len(all_articles)
    unique_articles, duplicates_removed = remove_duplicates(all_articles)
    top_articles = select_top_articles(unique_articles, count=top_n)

    return {
        "articles": top_articles,
        "total_feeds": len(target_feeds),
        "feeds_succeeded": feeds_succeeded,
        "total_fetched": total_fetched,
        "unique_count": len(unique_articles),
        "duplicates_removed": duplicates_removed,
        "warnings": warnings,
    }
