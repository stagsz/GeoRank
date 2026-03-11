# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

GeoRank is a GEO (Generative Engine Optimization) toolkit that audits and improves AI search visibility across ChatGPT, Claude, Perplexity, Gemini, Google AI Overviews, and Bing Copilot.

Two layers:
1. **Python scripts** (`scripts/`) — 7 standalone CLI tools, all output JSON to stdout
2. **Claude Code skills + agents** (`geo/`, `skills/`, `agents/`) — SKILL.md definitions that power `/geo` commands

## Commands

```bash
# Setup
python -m venv .venv && source .venv/bin/activate  # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Scripts (all output JSON)
python scripts/citability_scorer.py <url>
python scripts/brand_scanner.py "<brand_name>" [domain]
python scripts/competitor_analyzer.py <target_url> <comp1> [comp2...]
python scripts/llmstxt_generator.py <url> [validate|generate]
python scripts/semantic_scorer.py <url> [anthropic_api_key]
python scripts/fetch_page.py <url> [page|robots|llms|sitemap|blocks|full]
python scripts/generate_pdf_report.py <audit_data.json> [output.pdf]

# Skill install/uninstall (copies into ~/.claude)
bash install.sh
bash uninstall.sh
```

## Repository Map

```
GeoRank/
├── scripts/           7 Python CLI tools (citability, brand, competitor, llmstxt, semantic, fetch, pdf)
├── geo/SKILL.md       Main skill entry point — routes all /geo subcommands
├── skills/            13 sub-skills, each a geo-*/SKILL.md
│   ├── geo-audit/         Full parallel audit orchestration
│   ├── geo-citability/    AI citation readiness scoring (5 dimensions)
│   ├── geo-brand-mentions/ Brand authority across AI-cited platforms
│   ├── geo-competitors/   8-dimension competitor benchmarking
│   ├── geo-content/       E-E-A-T content quality assessment
│   ├── geo-crawlers/      AI crawler access (35 crawlers, 3 tiers)
│   ├── geo-llmstxt/       llms.txt validation and generation
│   ├── geo-platform-optimizer/ Per-platform optimization (5 AI engines)
│   ├── geo-report/        Client-facing markdown report
│   ├── geo-report-pdf/    PDF report with charts (ReportLab)
│   ├── geo-schema/        Schema.org structured data audit
│   ├── geo-semantic/      Semantic keyword coverage analysis
│   └── geo-technical/     Technical SEO with SSR focus
├── agents/            6 subagents for parallel audit execution
│   ├── geo-ai-visibility.md    Citability + crawlers + llmstxt + brand
│   ├── geo-content.md          E-E-A-T + freshness + AI content detection
│   ├── geo-platform-analysis.md  Per-platform scoring (AIO, ChatGPT, Perplexity, Gemini, Copilot)
│   ├── geo-schema.md           JSON-LD detection, validation, generation
│   ├── geo-technical.md        SSR, meta, security, CWV, mobile
│   └── geo-competitor-analysis.md  Multi-site comparison across 8 dimensions
├── schema/            6 JSON-LD templates (organization, article, local-business, product, saas, website)
├── geo-audit-data/    Generated audit artifacts (gitignored)
├── assets/            Banner SVG
├── .claude/           Project rules and settings
├── .thoughts/         Internal notes
├── generate_client_guide.py  Client guide generator
├── llms.txt           Project llms.txt
├── install.sh         Skill installer
├── uninstall.sh       Skill uninstaller
└── requirements.txt   Python deps: bs4, requests, lxml, playwright, reportlab
```

## Scoring Weights

Composite GEO Score = Citability (25%) + Brand Authority (20%) + Content E-E-A-T (20%) + Technical (15%) + Schema (10%) + Platform (10%)

Score ranges: 80-100 Excellent, 60-79 Good, 40-59 Needs Work, 0-39 Critical

## Conventions

- Scripts output JSON to stdout, logs/errors to stderr
- All scores are 0-100
- Respect robots.txt; rate limit 1s between same-domain requests; 30s timeout
- `.gitignore` excludes generated reports (`GEO-*.md`, `*.pdf`, `audit-data*.json`)
- When adding a new skill: update `geo/SKILL.md` quick reference table and `install.sh`
- When adding a new agent: update `geo/SKILL.md` subagent list and `install.sh`
