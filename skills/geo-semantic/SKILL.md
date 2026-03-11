---
name: geo-semantic
description: Semantic keyword coverage and topical gap analysis. Evaluates whether a page covers the full semantic space of its topic by identifying expected terms and measuring coverage, distribution, and depth. Scores 0-100 with gap analysis and priority recommendations.
allowed-tools:
  - Read
  - Grep
  - Glob
  - Bash
  - WebFetch
  - Write
---

# Semantic Keyword Coverage Analysis Skill

## Core Insight

AI models reward **topical depth**. A page that mentions its primary topic but misses key related terms, subtopics, and industry vocabulary signals shallow coverage. Research shows that pages covering 70%+ of expected semantic terms for their topic are significantly more likely to be cited by AI systems. This skill measures how thoroughly a page covers the semantic space of its subject.

This is different from keyword stuffing. Semantic coverage measures whether the page discusses the full breadth and depth of a topic — related concepts, associated terminology, subtopics, comparisons, and classifications that an authoritative source would naturally include.

---

## How to Use This Skill

### Option 1: Run the Python Script (Preferred)

The automated scorer handles everything:

```bash
python scripts/semantic_scorer.py <url> [api_key]
```

- If `ANTHROPIC_API_KEY` is set in the environment or passed as the second argument, the script calls Claude Haiku to generate expected semantic terms for the detected topic.
- Without an API key, it falls back to heuristic term extraction (frequency-based noun-phrase analysis).
- Output is JSON to stdout matching the schema below.

### Option 2: Manual Analysis

If the script is unavailable, perform the analysis manually:

1. **Fetch the page** using WebFetch
2. **Detect the primary topic** from H1, title, and meta description
3. **Generate 30-50 expected terms** that an authoritative page on this topic should contain:
   - Core concept terms
   - Related subtopic terms
   - Industry-standard terminology
   - Common tools, frameworks, or standards associated with the topic
   - Action/process terms
4. **Check which terms appear** on the page (case-insensitive word boundary matching)
5. **Score coverage** using the formula below
6. **Identify gaps** — which high-priority terms are missing?

---

## Scoring Formula (0-100)

| Component | Weight | What It Measures |
|-----------|--------|-----------------|
| Term Coverage Rate | 60% | `found / expected * 100` — what percentage of expected terms appear |
| Term Distribution | 25% | Fraction of content blocks containing at least one semantic term |
| Semantic Depth Signals | 15% | Elaboration, comparison, and taxonomy patterns near terms |

### Score Interpretation

| Score | Grade | Label | Meaning |
|-------|-------|-------|---------|
| 80-100 | A | Excellent Semantic Coverage | Comprehensive topic authority; strong AI citation candidate |
| 65-79 | B | Good Semantic Coverage | Solid coverage with minor gaps to fill |
| 50-64 | C | Moderate Semantic Coverage | Noticeable gaps; several key terms missing |
| 35-49 | D | Weak Semantic Coverage | Major topical gaps; AI systems may view as shallow |
| 0-34 | F | Poor Semantic Coverage | Fundamental coverage issues; topic barely addressed |

### Special Cases

- **Very short pages (<100 words):** Score capped at 30 regardless of term presence
- **No detectable topic:** Falls back to URL slug as topic identifier
- **Heuristic mode:** Uses page's own vocabulary, so scores tend to be higher; note `mode: "heuristic"` in output

---

## Semantic Depth Signals

Beyond just mentioning terms, the scorer checks for three depth patterns:

1. **Elaboration** — Does the page define and explain terms? (e.g., "X is defined as...", "also known as...", "for example...")
2. **Comparison** — Does the page compare and contrast concepts? (e.g., "compared to...", "unlike...", "advantages vs disadvantages...")
3. **Taxonomy** — Does the page classify and categorize? (e.g., "types of...", "categories include...", "divided into...")

Pages that exhibit all three patterns demonstrate genuine topical authority.

---

## Output Schema

```json
{
  "url": "https://example.com/page",
  "topic": {
    "h1": "Understanding Content Delivery Networks",
    "title": "CDN Guide | Example",
    "meta_description": "...",
    "primary_topic": "Understanding Content Delivery Networks"
  },
  "semantic_coverage_score": 72,
  "grade": "B",
  "label": "Good Semantic Coverage",
  "score_breakdown": {
    "coverage_rate_score": 45.0,
    "distribution_score": 18.0,
    "depth_score": 9.0
  },
  "term_analysis": {
    "expected_count": 40,
    "found_count": 28,
    "coverage_rate": 0.70,
    "found_terms": ["cdn", "latency", "edge server", "cache", "..."],
    "missing_terms": ["origin server", "ttl", "purge", "..."],
    "high_priority_missing": ["origin server", "ttl"]
  },
  "mode": "claude_api",
  "blocks_analyzed": 12,
  "blocks_with_semantic_terms": 9
}
```

---

## Output File

Generate **GEO-SEMANTIC-ANALYSIS.md** with the following structure:

```markdown
# GEO Semantic Keyword Coverage Analysis — [Domain]
Date: [Date]

## Semantic Coverage Score: XX/100 (Grade X — [Label])

## Topic Detected
- **H1:** [H1 text]
- **Title:** [Title text]
- **Primary Topic:** [Detected topic]

## Score Breakdown
| Component | Score | Max | Description |
|-----------|-------|-----|-------------|
| Term Coverage Rate | XX | 60 | XX/XX expected terms found (XX%) |
| Term Distribution | XX | 25 | XX/XX content blocks contain semantic terms |
| Semantic Depth | XX | 15 | X/3 depth signals detected |

## Term Analysis

### Found Terms (XX)
[Comma-separated list of terms found on page]

### Missing Terms (XX)
[Comma-separated list of expected terms NOT found on page]

### High-Priority Missing Terms
These are fundamental terms for the topic that should be added first:
1. **[term]** — [why it matters for this topic]
2. **[term]** — [why it matters]
3. ...

## Semantic Depth Assessment
- Elaboration patterns: [Present/Absent] — [examples if present]
- Comparison patterns: [Present/Absent] — [examples if present]
- Taxonomy patterns: [Present/Absent] — [examples if present]

## Recommendations

### Quick Wins
1. Add missing high-priority terms naturally into existing content sections
2. [Specific recommendation based on gaps found]

### Content Expansion Opportunities
1. Add a section covering [missing subtopic cluster]
2. Include comparison with [related concept]
3. Add a "Types of [topic]" or classification section

### Depth Improvements
1. Add definitions for key terms when first introduced
2. Include comparisons with alternatives or related approaches
3. Classify or categorize subtopics to demonstrate taxonomy knowledge
```
