---
paths:
  - "scripts/**"
---

# Python Scripts Rules

- All scripts in `scripts/` are standalone CLI tools that output JSON to stdout
- Never print non-JSON text to stdout — use stderr for logging/progress
- Every script must accept URL or brand name as positional argument
- Use `argparse` for argument parsing
- Handle network errors gracefully with meaningful error JSON: `{"error": "...", "url": "..."}`
- Respect robots.txt — check before crawling
- Rate limit: minimum 1-second delay between requests to the same domain
- Timeout: 30 seconds per HTTP request
- Dependencies are in root `requirements.txt` — do not add backend-specific deps here
- Use `beautifulsoup4` + `lxml` for HTML parsing, never regex on raw HTML
- All scoring functions must return values 0-100
