# Output Artifacts Rules

- Audit JSON data goes to `geo-audit-data/` with format: `{client-slug}-audit-data.json`
- Markdown reports go to `geo-audit-data/` with format: `GEO-AUDIT-REPORT-{client}.md`
- PDF reports go to `geo-audit-data/` with format: `GEO-REPORT-{client}.pdf`
- Competitor analysis output: `geo-audit-data/{client}-competitor-analysis.json`
- All generated reports are gitignored (see root `.gitignore`)
- JSON output must be valid, parseable JSON — test with `python -m json.tool`
- PDF generation uses ReportLab with navy (#1B2A4A) / blue (#2E86AB) / coral (#E8505B) palette
- When saving to Obsidian vault, use `C:/Users/staff/ObsidianVaults/WET knowledgebase/6-Projects/`
