#!/usr/bin/env python3
"""
Semantic Keyword Coverage Scorer -- Analyzes whether a page covers the full
semantic space of its primary topic.

AI models reward topical depth. Pages missing key related terms are less likely
to be cited. This script detects the page topic, generates expected semantic
terms (via Claude API or heuristic fallback), and scores coverage.

Usage:
    python semantic_scorer.py <url> [api_key]

If ANTHROPIC_API_KEY is set in the environment (or passed as the second arg),
the script calls Claude Haiku to generate expected terms. Otherwise it falls
back to heuristic noun-phrase extraction.
"""

import sys
import json
import os
import re
from collections import Counter
from typing import Optional

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("ERROR: Required packages not installed. Run: pip install requests beautifulsoup4")
    sys.exit(1)


# ---------------------------------------------------------------------------
# Topic detection
# ---------------------------------------------------------------------------

def detect_topic(soup: BeautifulSoup) -> dict:
    """Extract the primary topic from H1, title, and meta description."""
    h1 = ""
    h1_tag = soup.find("h1")
    if h1_tag:
        h1 = h1_tag.get_text(strip=True)

    title = ""
    title_tag = soup.find("title")
    if title_tag:
        title = title_tag.get_text(strip=True)

    meta_desc = ""
    meta_tag = soup.find("meta", attrs={"name": "description"})
    if meta_tag:
        meta_desc = meta_tag.get("content", "")

    # Primary topic: prefer H1, fall back to title, then URL slug
    primary_topic = h1 or title or ""
    # Strip common suffixes like " | Brand Name" or " - Brand Name"
    primary_topic = re.split(r"\s*[|\-\u2013\u2014]\s*", primary_topic)[0].strip()

    return {
        "h1": h1,
        "title": title,
        "meta_description": meta_desc,
        "primary_topic": primary_topic,
    }


# ---------------------------------------------------------------------------
# Content block extraction (mirrors citability_scorer.py pattern)
# ---------------------------------------------------------------------------

def extract_content_blocks(soup: BeautifulSoup) -> list[dict]:
    """Split page into heading-delimited content blocks."""
    # Remove non-content elements
    for element in soup.find_all(
        ["script", "style", "nav", "footer", "header", "aside", "form"]
    ):
        element.decompose()

    blocks = []
    current_heading = "Introduction"
    current_paragraphs = []

    for element in soup.find_all(["h1", "h2", "h3", "h4", "p", "ul", "ol", "table"]):
        if element.name.startswith("h"):
            if current_paragraphs:
                combined = " ".join(current_paragraphs)
                if len(combined.split()) >= 20:
                    blocks.append({"heading": current_heading, "content": combined})
            current_heading = element.get_text(strip=True)
            current_paragraphs = []
        else:
            text = element.get_text(strip=True)
            if text and len(text.split()) >= 5:
                current_paragraphs.append(text)

    # Last block
    if current_paragraphs:
        combined = " ".join(current_paragraphs)
        if len(combined.split()) >= 20:
            blocks.append({"heading": current_heading, "content": combined})

    return blocks


# ---------------------------------------------------------------------------
# Term generation — Claude API
# ---------------------------------------------------------------------------

def generate_expected_terms(
    topic: str, page_text: str, api_key: str
) -> list[str]:
    """Call Claude Haiku to generate 30-50 expected semantic terms for *topic*.

    Uses raw requests.post() to avoid adding the anthropic SDK as a dependency.
    """
    # Provide a snippet of the page so the model can tailor terms
    snippet = page_text[:1500]

    prompt = (
        f"You are an SEO and content analysis expert. Given the topic "
        f'"{topic}" and a content snippet from a web page, generate a JSON '
        f"array of 30-50 single words or short phrases (2-3 words max) that "
        f"a comprehensive, authoritative page on this topic SHOULD contain. "
        f"Include:\n"
        f"- Core concept terms\n"
        f"- Related subtopic terms\n"
        f"- Industry-standard terminology\n"
        f"- Common associated entities (tools, frameworks, standards)\n"
        f"- Action/process terms related to the topic\n\n"
        f"Return ONLY a JSON array of strings, no explanation.\n\n"
        f"Content snippet:\n{snippet}"
    )

    try:
        resp = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": "claude-haiku-4-5-20251001",
                "max_tokens": 1024,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        text_block = data.get("content", [{}])[0].get("text", "")
        # Extract JSON array from the response
        match = re.search(r"\[.*\]", text_block, re.DOTALL)
        if match:
            terms = json.loads(match.group())
            if isinstance(terms, list) and all(isinstance(t, str) for t in terms):
                return [t.lower().strip() for t in terms if t.strip()]
    except (requests.RequestException, json.JSONDecodeError, KeyError, IndexError):
        pass

    # If anything goes wrong, return empty to trigger heuristic fallback
    return []


# ---------------------------------------------------------------------------
# Heuristic term extraction (fallback)
# ---------------------------------------------------------------------------

def _heuristic_term_extraction(page_text: str) -> list[str]:
    """Extract likely semantic terms from the page itself using frequency analysis.

    This is the fallback when no API key is available. It finds frequently used
    capitalized phrases, content terms, and technical vocabulary.
    """
    # Normalise whitespace
    text = re.sub(r"\s+", " ", page_text.lower())
    words = text.split()

    if len(words) < 20:
        return []

    # Remove very common stop words
    stop_words = {
        "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
        "have", "has", "had", "do", "does", "did", "will", "would", "could",
        "should", "may", "might", "shall", "can", "need", "must", "ought",
        "i", "me", "my", "we", "our", "you", "your", "he", "she", "it",
        "they", "them", "their", "this", "that", "these", "those", "which",
        "who", "whom", "what", "where", "when", "how", "why", "if", "then",
        "than", "but", "and", "or", "not", "no", "nor", "so", "yet",
        "for", "of", "in", "on", "at", "to", "from", "by", "with", "about",
        "into", "through", "during", "before", "after", "above", "below",
        "between", "under", "over", "out", "up", "down", "off", "just",
        "also", "very", "more", "most", "much", "many", "some", "any",
        "each", "every", "all", "both", "few", "other", "such", "only",
        "own", "same", "too", "s", "t", "don", "didn", "doesn", "won",
        "isn", "aren", "wasn", "weren", "hasn", "haven", "hadn", "ll",
        "ve", "re", "d", "m", "here", "there", "its", "get", "got",
        "like", "make", "made", "use", "used", "using", "new", "one",
        "two", "first", "well", "way", "even", "back", "still", "us",
    }

    # Count word frequencies (excluding stop words and very short words)
    content_words = [w for w in words if w not in stop_words and len(w) > 3]
    freq = Counter(content_words)

    # Extract bigrams for multi-word terms
    bigrams = []
    for i in range(len(words) - 1):
        w1, w2 = words[i], words[i + 1]
        if w1 not in stop_words and w2 not in stop_words and len(w1) > 2 and len(w2) > 2:
            bigrams.append(f"{w1} {w2}")
    bigram_freq = Counter(bigrams)

    # Take the top terms by frequency
    top_words = [w for w, _ in freq.most_common(35)]
    top_bigrams = [b for b, c in bigram_freq.most_common(15) if c >= 2]

    combined = list(dict.fromkeys(top_bigrams + top_words))  # deduplicate, preserve order
    return combined[:45]


# ---------------------------------------------------------------------------
# Coverage analysis
# ---------------------------------------------------------------------------

def check_term_coverage(page_text: str, expected_terms: list[str]) -> dict:
    """Check which expected terms appear on the page using word-boundary regex."""
    text_lower = page_text.lower()
    found = []
    missing = []

    for term in expected_terms:
        # Use word-boundary matching for accuracy
        pattern = r"\b" + re.escape(term.lower()) + r"\b"
        if re.search(pattern, text_lower):
            found.append(term)
        else:
            missing.append(term)

    coverage_rate = len(found) / len(expected_terms) if expected_terms else 0

    # High-priority missing: first third of the expected list (most fundamental)
    cutoff = max(1, len(expected_terms) // 3)
    high_priority_missing = [t for t in missing if t in expected_terms[:cutoff]]

    return {
        "found": found,
        "missing": missing,
        "high_priority_missing": high_priority_missing,
        "coverage_rate": round(coverage_rate, 4),
    }


def score_term_distribution(
    content_blocks: list[dict], found_terms: list[str]
) -> dict:
    """Measure what fraction of content blocks contain at least one semantic term."""
    if not content_blocks or not found_terms:
        return {"blocks_total": len(content_blocks), "blocks_with_terms": 0, "ratio": 0.0}

    blocks_with_terms = 0
    for block in content_blocks:
        block_lower = block["content"].lower()
        for term in found_terms:
            pattern = r"\b" + re.escape(term.lower()) + r"\b"
            if re.search(pattern, block_lower):
                blocks_with_terms += 1
                break

    ratio = blocks_with_terms / len(content_blocks) if content_blocks else 0
    return {
        "blocks_total": len(content_blocks),
        "blocks_with_terms": blocks_with_terms,
        "ratio": round(ratio, 4),
    }


def score_semantic_depth(page_text: str, found_terms: list[str]) -> dict:
    """Detect elaboration, comparison, and taxonomy patterns near found terms.

    Semantic depth signals indicate the page doesn't just mention terms but
    actually explains, compares, or classifies them.
    """
    if not found_terms:
        return {"depth_signals": 0, "max_possible": 3, "ratio": 0.0}

    text_lower = page_text.lower()
    signals_found = 0

    # 1. Elaboration patterns: definitions and explanations near terms
    elaboration_patterns = [
        r"\b(?:is defined as|refers to|means|is a|is an|is the|also known as|i\.e\.|that is)\b",
        r"\b(?:in other words|specifically|namely|for example|for instance|such as)\b",
    ]
    for pattern in elaboration_patterns:
        if re.search(pattern, text_lower):
            signals_found += 1
            break

    # 2. Comparison patterns: contrasting or relating terms
    comparison_patterns = [
        r"\b(?:compared to|in contrast|differs from|unlike|whereas|while|on the other hand)\b",
        r"\b(?:better than|worse than|similar to|as opposed to|vs\.?|versus)\b",
        r"\b(?:advantage|disadvantage|pro|con|benefit|drawback|trade-?off)\b",
    ]
    for pattern in comparison_patterns:
        if re.search(pattern, text_lower):
            signals_found += 1
            break

    # 3. Taxonomy / classification patterns
    taxonomy_patterns = [
        r"\b(?:types? of|categories? of|kinds? of|classes? of|forms? of)\b",
        r"\b(?:classified as|categorized as|grouped into|divided into)\b",
        r"\b(?:include|includes|including|consist of|consists of|comprising)\b",
    ]
    for pattern in taxonomy_patterns:
        if re.search(pattern, text_lower):
            signals_found += 1
            break

    ratio = signals_found / 3
    return {
        "depth_signals": signals_found,
        "max_possible": 3,
        "ratio": round(ratio, 4),
    }


# ---------------------------------------------------------------------------
# Main orchestrator
# ---------------------------------------------------------------------------

def analyze_semantic_coverage(url: str, api_key: Optional[str] = None) -> dict:
    """Analyze semantic keyword coverage for a URL.

    Returns a canonical JSON dict with score, breakdown, and term analysis.
    """
    # Fetch page
    try:
        response = requests.get(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            },
            timeout=30,
        )
        response.raise_for_status()
    except Exception as e:
        return {"error": f"Failed to fetch page: {str(e)}"}

    soup = BeautifulSoup(response.text, "lxml")

    # Detect topic
    topic_info = detect_topic(soup)
    primary_topic = topic_info["primary_topic"]

    if not primary_topic:
        # Last resort: derive from URL path
        from urllib.parse import urlparse
        path = urlparse(url).path.strip("/").split("/")[-1] if "/" in url else ""
        primary_topic = path.replace("-", " ").replace("_", " ").title() or "Unknown Topic"
        topic_info["primary_topic"] = primary_topic

    # Extract content blocks and full text
    content_blocks = extract_content_blocks(soup)
    page_text = " ".join(b["content"] for b in content_blocks)
    word_count = len(page_text.split())

    # Very short page guard
    short_page = word_count < 100

    # Generate expected terms
    mode = "heuristic"
    expected_terms: list[str] = []

    if api_key:
        expected_terms = generate_expected_terms(primary_topic, page_text, api_key)
        if expected_terms:
            mode = "claude_api"

    # Fallback to heuristic if API didn't return terms
    if not expected_terms:
        expected_terms = _heuristic_term_extraction(page_text)
        mode = "heuristic"

    if not expected_terms:
        return {
            "url": url,
            "topic": topic_info,
            "semantic_coverage_score": 0,
            "grade": "F",
            "label": "Insufficient Content",
            "score_breakdown": {
                "coverage_rate_score": 0,
                "distribution_score": 0,
                "depth_score": 0,
            },
            "term_analysis": {
                "expected_count": 0,
                "found_count": 0,
                "coverage_rate": 0,
                "found_terms": [],
                "missing_terms": [],
                "high_priority_missing": [],
            },
            "mode": mode,
            "blocks_analyzed": len(content_blocks),
            "blocks_with_semantic_terms": 0,
        }

    # Check term coverage
    coverage = check_term_coverage(page_text, expected_terms)

    # Score term distribution across blocks
    distribution = score_term_distribution(content_blocks, coverage["found"])

    # Score semantic depth
    depth = score_semantic_depth(page_text, coverage["found"])

    # --- Compute component scores ---
    # Coverage rate (60% weight, max 60 points)
    coverage_rate_score = round(coverage["coverage_rate"] * 60, 1)

    # Distribution (25% weight, max 25 points)
    distribution_score = round(distribution["ratio"] * 25, 1)

    # Depth signals (15% weight, max 15 points)
    depth_score = round(depth["ratio"] * 15, 1)

    total_score = round(coverage_rate_score + distribution_score + depth_score, 1)

    # Cap score at 30 for very short pages
    if short_page:
        total_score = min(total_score, 30)

    # Clamp to 0-100
    total_score = max(0, min(100, total_score))
    total_score_int = int(round(total_score))

    # Grade
    if total_score_int >= 80:
        grade, label = "A", "Excellent Semantic Coverage"
    elif total_score_int >= 65:
        grade, label = "B", "Good Semantic Coverage"
    elif total_score_int >= 50:
        grade, label = "C", "Moderate Semantic Coverage"
    elif total_score_int >= 35:
        grade, label = "D", "Weak Semantic Coverage"
    else:
        grade, label = "F", "Poor Semantic Coverage"

    return {
        "url": url,
        "topic": topic_info,
        "semantic_coverage_score": total_score_int,
        "grade": grade,
        "label": label,
        "score_breakdown": {
            "coverage_rate_score": coverage_rate_score,
            "distribution_score": distribution_score,
            "depth_score": depth_score,
        },
        "term_analysis": {
            "expected_count": len(expected_terms),
            "found_count": len(coverage["found"]),
            "coverage_rate": coverage["coverage_rate"],
            "found_terms": coverage["found"],
            "missing_terms": coverage["missing"],
            "high_priority_missing": coverage["high_priority_missing"],
        },
        "mode": mode,
        "blocks_analyzed": distribution["blocks_total"],
        "blocks_with_semantic_terms": distribution["blocks_with_terms"],
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python semantic_scorer.py <url> [api_key]")
        print("Returns JSON with semantic keyword coverage analysis.")
        print("Set ANTHROPIC_API_KEY env var or pass as second argument for AI-powered analysis.")
        sys.exit(1)

    target_url = sys.argv[1]
    key = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("ANTHROPIC_API_KEY")
    result = analyze_semantic_coverage(target_url, key)
    print(json.dumps(result, indent=2, default=str))
