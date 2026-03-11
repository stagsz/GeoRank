---
paths:
  - "skills/**"
  - "agents/**"
  - "geo/**"
---

# Skills and Agents Rules

- Every skill directory must contain a `SKILL.md` with YAML frontmatter (name, description, allowed-tools)
- Agent definitions are single `.md` files in `agents/` with YAML frontmatter
- `geo/SKILL.md` is the master entry point — all `/geo` subcommands are routed here
- Sub-skills in `skills/geo-*/SKILL.md` each handle one GEO dimension
- Scoring rubrics must be explicit — define weights, dimensions, and 0-100 scale
- When adding a new skill: update `geo/SKILL.md` quick reference table and `install.sh`
- When adding a new agent: update `geo/SKILL.md` subagent list and `install.sh`
- All skills must reference their Python script counterpart in `scripts/` if one exists
- Schema templates in `schema/` are JSON-LD — validate against schema.org vocabulary
