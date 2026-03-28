#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
import re
import shutil
from pathlib import Path
from typing import Any

TEXT_EXTS = {'.md', '.txt', '.json', '.py', '.gitignore'}
PLACEHOLDERS = {
    '{{PROJECT_TITLE}}': '未命名长篇',
    '{{AUTHOR_PEN_NAME}}': '待定',
    '{{GENRE}}': '长篇小说',
    '{{UNIT_LABEL}}': '章',
    '{{SHORT_TAG}}': 'novel-project',
    '{{PROFILE_NAME}}': 'base',
}


def slugify(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r'[^a-z0-9\u4e00-\u9fff]+', '-', text)
    text = re.sub(r'-+', '-', text).strip('-')
    return text or 'novel-project'


def replace_placeholders(text: str, mapping: dict[str, str]) -> str:
    for k, v in mapping.items():
        text = text.replace(k, v)
    return text


def available_profiles(base_dir: Path) -> list[str]:
    profiles_dir = base_dir / 'profiles'
    return sorted(p.stem for p in profiles_dir.glob('*.json'))


def load_profile(base_dir: Path, name: str) -> dict[str, Any]:
    profile_path = base_dir / 'profiles' / f'{name}.json'
    if not profile_path.exists():
        raise SystemExit(f'Profile not found: {name}')
    return json.loads(profile_path.read_text(encoding='utf-8'))


def render_genre_profile_md(profile: dict[str, Any]) -> str:
    def bullets(items: list[str]) -> str:
        return '\n'.join(f'- {item}' for item in items) if items else '- （待补）'

    return (
        f"# GENRE_PROFILE\n\n"
        f"- **profile**：{profile.get('name', 'base')}\n"
        f"- **显示名称**：{profile.get('displayName', '')}\n"
        f"- **适用题材**：{profile.get('genreHint', '')}\n\n"
        f"## 这个 profile 主要提醒你先想什么\n\n"
        f"{bullets(profile.get('storyBibleFocus', []))}\n\n"
        f"## 世界规则优先项\n\n"
        f"{bullets(profile.get('worldRulesFocus', []))}\n\n"
        f"## 口风 / 场景提醒\n\n"
        f"{bullets(profile.get('voiceFocus', []))}\n\n"
        f"## 常见坑\n\n"
        f"{bullets(profile.get('commonRisks', []))}\n"
    )


def initialize_project(
    *,
    base_dir: Path,
    target: Path,
    title: str,
    pen_name: str,
    genre: str,
    unit_label: str | None,
    short_tag: str,
    profile_name: str,
    force: bool = False,
    metadata: dict[str, Any] | None = None,
) -> tuple[Path, dict[str, Any]]:
    src = base_dir / 'scaffold'
    target = target.expanduser().resolve()
    profile = load_profile(base_dir, profile_name)
    actual_unit_label = unit_label or profile.get('defaultUnitLabel') or '章'

    if target.exists() and any(target.iterdir()) and not force:
        raise SystemExit(f'Target exists and is not empty: {target}\nUse --force if you really want to overwrite.')
    if target.exists() and force:
        shutil.rmtree(target)

    shutil.copytree(src, target)

    mapping = dict(PLACEHOLDERS)
    mapping['{{PROJECT_TITLE}}'] = title
    mapping['{{AUTHOR_PEN_NAME}}'] = pen_name
    mapping['{{GENRE}}'] = genre
    mapping['{{UNIT_LABEL}}'] = actual_unit_label
    mapping['{{SHORT_TAG}}'] = short_tag or slugify(title)
    mapping['{{PROFILE_NAME}}'] = profile_name

    for path in sorted(target.rglob('*')):
        if path.is_file() and (path.suffix in TEXT_EXTS or path.name in {'.gitignore'}):
            try:
                raw = path.read_text(encoding='utf-8')
            except Exception:
                continue
            path.write_text(replace_placeholders(raw, mapping), encoding='utf-8')

    project_json = target / 'project.json'
    if project_json.exists():
        data = json.loads(project_json.read_text(encoding='utf-8'))
        data['profile'] = profile_name
        data['profileDisplayName'] = profile.get('displayName', profile_name)
        data['profileDescription'] = profile.get('description', '')
        data['unitLabel'] = actual_unit_label
        if metadata:
            data.update(metadata)
        project_json.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    genre_profile = target / '01-story-bible' / 'GENRE_PROFILE.md'
    genre_profile.write_text(render_genre_profile_md(profile), encoding='utf-8')

    return target, profile


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description='Initialize a reusable longform fiction project from scaffold.')
    parser.add_argument('--target', required=True, help='Target directory for the new project')
    parser.add_argument('--title', required=True, help='Project title')
    parser.add_argument('--pen-name', default='待定', help='Author pen name')
    parser.add_argument('--genre', default='长篇小说', help='Genre label')
    parser.add_argument('--unit-label', default='', help='章 / 回 / 幕 / 节；留空则使用 profile 默认值')
    parser.add_argument('--profile', default='base', choices=available_profiles(base_dir), help='Genre profile preset')
    parser.add_argument('--short-tag', default='', help='Optional short tag; defaults to slugified title')
    parser.add_argument('--force', action='store_true', help='Overwrite target if it exists')
    args = parser.parse_args()

    target, profile = initialize_project(
        base_dir=base_dir,
        target=Path(args.target),
        title=args.title,
        pen_name=args.pen_name,
        genre=args.genre,
        unit_label=args.unit_label or None,
        short_tag=args.short_tag,
        profile_name=args.profile,
        force=args.force,
    )

    print(f'Initialized longform fiction project at: {target}')
    print(f'Profile: {profile.get("displayName", args.profile)}')
    print('Next steps:')
    print('  1. Read README.md')
    print('  2. Read 01-story-bible/GENRE_PROFILE.md')
    print('  3. Fill story bible and character roster')
    print('  4. Create your first chapter with: python3 tools/new_chapter.py --number 1 --title "你的章名"')


if __name__ == '__main__':
    main()
