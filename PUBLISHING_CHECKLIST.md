# Publishing Checklist

Use this before pushing `fiction-project-scaffold` to a public Git repository.

## 1. Sensitive / local-only scan
- [ ] No absolute local paths remain
- [ ] No usernames / machine names remain
- [ ] No API keys / tokens / cookies / secrets remain
- [ ] No local-only profile names remain as defaults
- [ ] No `__pycache__/` or binary cache files remain

## 2. Repo hygiene
- [ ] `README.md` still matches actual behavior
- [ ] `fiction-project-scaffold/` runs on a clean machine with Python 3
- [ ] `wizard.py` and `init_project.py` help text still work
- [ ] `scaffold/tools/research_pass.py --help` works
- [ ] `scaffold/tools/research_team.py --help` works
- [ ] `.gitignore` excludes caches / exports / temp files

## 3. Open-source readiness
- [ ] Choose a license and add `LICENSE`
- [ ] Review `CONTRIBUTING.md`
- [ ] Review `SECURITY.md`
- [ ] Review issue / PR templates in `.github/`
- [ ] Confirm that the repo name and public description are the ones you want

## 4. Public-facing positioning
- [ ] README first paragraph clearly explains what the project is
- [ ] Supported fiction ranges are described correctly (mid-length to longform)
- [ ] Research mode is described as optional, not mandatory
- [ ] ClawTeam is described as an optional integration, not a hard dependency

## 5. Recommended final commands
```bash
python3 init_project.py --help
python3 wizard.py --help
python3 scaffold/tools/research_pass.py --help
python3 scaffold/tools/research_team.py --help
```

If all four commands work and the checklist is green, the repo is ready for a first public push.
