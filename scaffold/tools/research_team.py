#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path


DEFAULT_TEMPLATE_BY_MODE = {
    'light': 'strategy-room',
    'standard': 'strategy-room',
    'deep': 'research-paper',
}


def project_root_from_here() -> Path:
    return Path(__file__).resolve().parents[1]


def read_text(path: Path, default: str = '') -> str:
    return path.read_text(encoding='utf-8') if path.exists() else default


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


def slugify(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r'[^a-z0-9\u4e00-\u9fff]+', '-', text)
    text = re.sub(r'-+', '-', text).strip('-')
    return text or 'research-team'


def run(cmd: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd) if cwd else None, text=True, capture_output=True, check=check)


def ensure_cmd(name: str) -> None:
    from shutil import which
    if not which(name):
        raise SystemExit(f"Missing required command: {name}")


def resolve_profile(explicit: str) -> str:
    if explicit:
        return explicit

    env_name = os.environ.get('CLAWTEAM_PROFILE', '').strip()
    if env_name:
        return env_name

    try:
        proc = run(['clawteam', '--json', 'profile', 'list'], check=True)
        data = json.loads(proc.stdout or '{}')
        if isinstance(data, dict) and data:
            if 'local-agent' in data:
                return 'local-agent'
            return next(iter(data.keys()))
    except Exception:
        pass

    raise SystemExit(
        'No ClawTeam profile configured. Create one first (for example with `clawteam profile set <name> ...`) '
        'or set CLAWTEAM_PROFILE to the profile you want to use.'
    )


def prepare_repo(temp_repo: Path, context_files: list[Path], topic: str, goal: str) -> None:
    if temp_repo.exists():
        shutil.rmtree(temp_repo)
    temp_repo.mkdir(parents=True, exist_ok=True)
    run(['git', 'init', '-b', 'main'], cwd=temp_repo)

    manifest = [
        '# ClawTeam Research Workspace',
        '',
        f'- topic: {topic}',
        f'- goal: {goal}',
        '',
        'This repo is an isolated temporary workspace for a ClawTeam research run.',
        'Source project files are copied here for context only.',
    ]
    write_text(temp_repo / 'README.md', '\n'.join(manifest) + '\n')

    ctx_dir = temp_repo / 'context'
    ctx_dir.mkdir(parents=True, exist_ok=True)
    copied = []
    for src in context_files:
        if src.exists() and src.is_file():
            dst = ctx_dir / src.name
            shutil.copy2(src, dst)
            copied.append(src.name)
    write_text(temp_repo / 'CONTEXT_INDEX.md', '# Context Files\n\n' + '\n'.join(f'- {x}' for x in copied) + '\n')

    run(['git', 'add', '.'], cwd=temp_repo)
    run(['git', 'commit', '-m', 'init clawteam research workspace'], cwd=temp_repo)


def build_context_files(project_root: Path, mode: str) -> list[Path]:
    files = [
        project_root / 'project.json',
        project_root / '00-project-management' / 'CURRENT_TRUTH.md',
        project_root / '00-project-management' / 'current-truth.json',
        project_root / '04-writing-engine' / 'state-tracking' / 'WRITING_STATE.md',
        project_root / '01-story-bible' / 'STORY_BIBLE.md',
        project_root / '01-story-bible' / 'CHARACTER_ROSTER.md',
        project_root / '01-story-bible' / 'WORLD_RULES.md',
        project_root / '02-chapter-cards' / 'MASTER_OUTLINE.md',
        project_root / '01-story-bible' / 'research' / 'README.md',
        project_root / '01-story-bible' / 'research' / 'RESEARCH_QUESTIONS.md',
    ]
    if mode in ('standard', 'deep'):
        files += [
            project_root / '01-story-bible' / 'research' / 'RESEARCH_BRIEF.md',
            project_root / '01-story-bible' / 'research' / 'DOMAIN_DOSSIER.md',
            project_root / '01-story-bible' / 'research' / 'FACT_BOUNDARIES.md',
            project_root / '01-story-bible' / 'research' / 'TERMINOLOGY.md',
            project_root / '01-story-bible' / 'research' / 'RISK_NOTES.md',
            project_root / '01-story-bible' / 'research' / 'RESEARCH_SOURCES.md',
        ]
    if mode == 'deep':
        files.append(project_root / '01-story-bible' / 'research' / 'RESEARCH_LOG.md')
    return files


def load_manifest(project_root: Path, team_name: str) -> dict:
    manifest = project_root / 'tmp' / 'clawteam' / f'{team_name}.json'
    if not manifest.exists():
        raise SystemExit(f'Manifest not found for team: {team_name}')
    return json.loads(manifest.read_text(encoding='utf-8'))


def launch_mode(project_root: Path, topic: str, template: str, profile: str, wait: bool, timeout: float) -> None:
    ensure_cmd('clawteam')
    ensure_cmd('git')
    ensure_cmd('tmux')

    profile = resolve_profile(profile)

    project = json.loads(read_text(project_root / 'project.json', '{}') or '{}')
    mode = project.get('researchMode', 'off')
    slug = slugify(topic)
    timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    team_name = f"rf-{slug}-{timestamp}"[:60]
    temp_repo = project_root / 'tmp' / 'clawteam' / team_name
    goal = (
        f"Run a bounded fiction research pass for topic '{topic}'. "
        f"Work only from the copied context, prefer a small number of high-yield facts, "
        f"and produce decision-ready findings on boundaries, terminology, recurring risks, and safe next steps."
    )

    context_files = build_context_files(project_root, mode)
    prepare_repo(temp_repo, context_files, topic, goal)

    manifest = {
        'teamName': team_name,
        'topic': topic,
        'template': template,
        'profile': profile,
        'mode': mode,
        'tempRepo': str(temp_repo),
        'createdAt': datetime.now().isoformat(),
    }
    manifest_path = project_root / 'tmp' / 'clawteam' / f'{team_name}.json'
    write_text(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')

    cmd = [
        'clawteam', 'launch', template,
        '--team-name', team_name,
        '--profile', profile,
        '--workspace',
        '--repo', str(temp_repo),
        '--goal', goal,
    ]
    proc = run(cmd, check=True)
    if proc.stdout.strip():
        print(proc.stdout.strip())
    if proc.stderr.strip():
        print(proc.stderr.strip(), file=sys.stderr)
    print(f'TEAM_NAME={team_name}')
    print(f'TEMP_REPO={temp_repo}')
    print(f'MANIFEST={manifest_path}')
    print(f'STATUS_CMD=python3 tools/research_team.py status --team-name {team_name}')
    print(f'COLLECT_CMD=python3 tools/research_team.py collect --team-name {team_name}')
    print(f'ATTACH_CMD=clawteam board attach {team_name}')
    print(f'CLEANUP_CMD=python3 tools/research_team.py cleanup --team-name {team_name}')

    if wait:
        wait_cmd = ['clawteam', 'task', 'wait', team_name, '--timeout', str(timeout)] if timeout > 0 else ['clawteam', 'task', 'wait', team_name]
        waited = run(wait_cmd, check=False)
        if waited.stdout.strip():
            print(waited.stdout.strip())
        if waited.stderr.strip():
            print(waited.stderr.strip(), file=sys.stderr)


def status_mode(team_name: str) -> None:
    ensure_cmd('clawteam')
    for cmd in (
        ['clawteam', 'team', 'status', team_name],
        ['clawteam', 'board', 'show', team_name],
        ['clawteam', 'task', 'stats', team_name],
    ):
        proc = run(cmd, check=False)
        if proc.stdout.strip():
            print(proc.stdout.strip())
            print('\n---')
        if proc.stderr.strip():
            print(proc.stderr.strip(), file=sys.stderr)


def cleanup_mode(project_root: Path, team_name: str) -> None:
    ensure_cmd('clawteam')
    run(['clawteam', 'team', 'cleanup', '-f', team_name], check=False)
    tmp_dir = project_root / 'tmp' / 'clawteam'
    manifest = tmp_dir / f'{team_name}.json'
    if manifest.exists():
        try:
            data = json.loads(manifest.read_text(encoding='utf-8'))
            temp_repo = Path(data.get('tempRepo', ''))
            if temp_repo.exists() and str(temp_repo).startswith(str(tmp_dir)):
                shutil.rmtree(temp_repo, ignore_errors=True)
        except Exception:
            pass
        manifest.unlink(missing_ok=True)
    print(f'cleaned team: {team_name}')


def extract_bullets(text: str) -> list[str]:
    parts = []
    text = re.sub(r'^[A-Z]+:\s*', '', text.strip())
    numbered = re.split(r'\s+(?=\d+\)\s*)', text)
    if len(numbered) > 1:
        for item in numbered:
            item = re.sub(r'^\d+\)\s*', '', item).strip()
            if item:
                parts.append(item)
    else:
        semi = re.split(r'；|;|\.\s+(?=[A-Z一-龥])', text)
        for item in semi:
            item = item.strip()
            if item:
                parts.append(item)
    clean = []
    for p in parts:
        p = p.replace('\n', ' ').strip(' -')
        if p and p not in clean:
            clean.append(p)
    return clean


def collect_messages(team_name: str, limit: int) -> list[dict]:
    ensure_cmd('clawteam')
    proc = run(['clawteam', '--json', 'inbox', 'log', team_name, '-l', str(limit)], check=True)
    data = json.loads(proc.stdout)
    return data.get('messages', [])


def collect_mode(project_root: Path, team_name: str, close_after: bool, limit: int, wait_seconds: float) -> None:
    manifest = load_manifest(project_root, team_name)
    topic = manifest.get('topic', team_name)
    tmp_dir = project_root / 'tmp'
    slug = slugify(topic)
    payload_path = tmp_dir / f'research-pass-{slug}.team.payload.json'
    report_path = tmp_dir / f'research-pass-{slug}.team-report.md'

    if wait_seconds > 0:
        run(['clawteam', 'task', 'wait', team_name, '--timeout', str(wait_seconds)], check=False)
    messages = collect_messages(team_name, limit)
    specialist = [m for m in messages if m.get('to') == 'decision-editor']
    if not specialist:
        specialist = [m for m in messages if m.get('from') in {'systems-analyst','delivery-planner','risk-mapper','decision-editor'}]
    summary_bullets: list[str] = []
    boundary_bullets: list[str] = []
    terminology_bullets: list[str] = []
    risk_bullets: list[str] = []
    sources: list[dict] = []

    for idx, m in enumerate(specialist, start=1):
        content = m.get('content', '').strip()
        sender = m.get('from', '')
        bullets = extract_bullets(content)
        upper = content.upper()
        if sender == 'systems-analyst' or upper.startswith('SYSTEMS:'):
            summary_bullets.extend(bullets[:4])
            for b in bullets:
                if any(k in b for k in ['权限', 'authority', 'must', '不能', 'cannot', 'requires', 'sequence', '边界']):
                    boundary_bullets.append(b)
                if any(k in b.lower() for k in ['term', 'terminology']) or '术语' in b or '权限' in b:
                    terminology_bullets.append(b)
        elif sender == 'risk-mapper' or upper.startswith('RISK:'):
            risk_bullets.extend(bullets[:6])
            for b in bullets:
                if '阻塞' in b or '不宜' in b or '假设' in b or '误写' in b:
                    risk_bullets.append(b)
        elif sender == 'delivery-planner' or upper.startswith('PLAN:'):
            summary_bullets.extend(bullets[:4])
        sources.append({
            'date': datetime.now().strftime('%Y-%m-%d'),
            'topic': topic,
            'title': f'ClawTeam message from {sender}',
            'url': f'clawteam://{team_name}/message/{idx}',
            'adopted': '；'.join(bullets[:2]),
            'accepted': 'yes',
            'note': 'Derived from team synthesis message log.',
        })

    def dedupe(seq: list[str]) -> list[str]:
        out = []
        for item in seq:
            item = item.strip()
            if item and item not in out:
                out.append(item)
        return out

    payload = {
        'topic': topic,
        'summary_bullets': dedupe(summary_bullets)[:8],
        'boundary_bullets': dedupe(boundary_bullets)[:8],
        'terminology_bullets': dedupe(terminology_bullets)[:8],
        'risk_bullets': dedupe(risk_bullets)[:8],
        'sources': sources,
        'decision_note': f'由 ClawTeam team {team_name} 的 specialist -> decision-editor 消息自动汇总生成。',
    }
    write_text(payload_path, json.dumps(payload, ensure_ascii=False, indent=2) + '\n')

    report_lines = [
        '# ClawTeam Research Team Report',
        '',
        f'- team: {team_name}',
        f'- topic: {topic}',
        '',
        '## Collected specialist messages',
        '',
    ]
    for m in specialist:
        report_lines.append(f"### {m.get('from','unknown')} -> decision-editor")
        report_lines.append(m.get('content', '').strip())
        report_lines.append('')
    write_text(report_path, '\n'.join(report_lines).rstrip() + '\n')

    print(f'PAYLOAD={payload_path}')
    print(f'REPORT={report_path}')
    print(f'CLOSE_CMD=python3 tools/research_pass.py close --payload {payload_path}')

    has_content = any(payload[k] for k in ['summary_bullets','boundary_bullets','terminology_bullets','risk_bullets','sources'])
    if close_after and not has_content:
        print('No usable team outputs collected yet; payload draft saved, but close was skipped.', file=sys.stderr)
        return

    if close_after:
        proc = run([sys.executable, str(project_root / 'tools' / 'research_pass.py'), 'close', '--payload', str(payload_path)], check=True)
        if proc.stdout.strip():
            print(proc.stdout.strip())
        if proc.stderr.strip():
            print(proc.stderr.strip(), file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(description='Launch and manage isolated ClawTeam research teams for fiction projects.')
    sub = parser.add_subparsers(dest='cmd', required=True)

    p_launch = sub.add_parser('launch')
    p_launch.add_argument('--topic', required=True)
    p_launch.add_argument('--template', default='strategy-room')
    p_launch.add_argument('--profile', default='')
    p_launch.add_argument('--wait', action='store_true')
    p_launch.add_argument('--timeout', type=float, default=0)

    p_status = sub.add_parser('status')
    p_status.add_argument('--team-name', required=True)

    p_collect = sub.add_parser('collect')
    p_collect.add_argument('--team-name', required=True)
    p_collect.add_argument('--limit', type=int, default=50)
    p_collect.add_argument('--wait', type=float, default=0)
    p_collect.add_argument('--close', action='store_true')

    p_cleanup = sub.add_parser('cleanup')
    p_cleanup.add_argument('--team-name', required=True)

    args = parser.parse_args()
    project_root = project_root_from_here()

    if args.cmd == 'launch':
        launch_mode(project_root, args.topic, args.template, args.profile, args.wait, args.timeout)
    elif args.cmd == 'status':
        status_mode(args.team_name)
    elif args.cmd == 'collect':
        collect_mode(project_root, args.team_name, args.close, args.limit, args.wait)
    else:
        cleanup_mode(project_root, args.team_name)


if __name__ == '__main__':
    main()
