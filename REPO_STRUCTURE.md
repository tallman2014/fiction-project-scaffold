# Repository Structure

## Top level

- `init_project.py` — initialize a new fiction project from the scaffold
- `wizard.py` — guided startup wizard
- `profiles/` — genre presets
- `scaffold/` — actual project skeleton copied into a new fiction project

## `scaffold/`

### Project management
- `00-project-management/` — current truth, backlog, decisions, checklists

### Story design
- `01-story-bible/` — story bible, character roster, world rules, themes, research
- `02-chapter-cards/` — outline and chapter-card templates
- `03-dialogue-system/` — voice, relationships, scene beat templates

### Writing runtime
- `04-writing-engine/` — prompts, context strategy, heartbeat, state tracking
- `05-manuscripts/` — drafts, summaries, manuscript templates
- `06-exports/` — exports

### Tools
- `tools/new_chapter.py` — create draft + summary + prep pack
- `tools/export_plain_text.py` — export plain text
- `tools/research_pass.py` — local research prepare / close flow
- `tools/research_team.py` — isolated ClawTeam research team adapter

## Design intention

This repository is not tied to one genre or one book.
It is a reusable fiction project system for roughly 100k-700k word works, with optional research and optional multi-agent support.
