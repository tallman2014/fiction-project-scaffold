#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path


def clean_md(text: str) -> str:
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    lines = text.split('\n')
    title = lines[0].lstrip('#').strip() if lines else ''
    body = '\n'.join(lines[1:])
    body = re.sub(r'\*\*(.*?)\*\*', r'\1', body)
    body = re.sub(r'__(.*?)__', r'\1', body)
    body = re.sub(r'`([^`]*)`', r'\1', body)
    body = re.sub(r'(?m)^#{1,6}\s*', '', body)
    body = re.sub(r'(?m)^[-*+]\s+', '', body)
    body = re.sub(r'\n\s*\n+', '\n', body)
    body = '\n'.join(line.rstrip() for line in body.split('\n')).strip()
    return f'{title}\n{body}\n' if title else body + '\n'


def main() -> None:
    parser = argparse.ArgumentParser(description='Export chapter(s) into plain text without markdown markers.')
    parser.add_argument('--chapter', type=int, help='Export one chapter by number')
    parser.add_argument('--all', action='store_true', help='Export all chapters')
    args = parser.parse_args()

    if not args.chapter and not args.all:
        raise SystemExit('Use --chapter N or --all')

    project_root = Path(__file__).resolve().parents[1]
    config = json.loads((project_root / 'project.json').read_text(encoding='utf-8'))
    drafts_dir = project_root / config['draftDir']
    exports_dir = project_root / config['exportsDir']
    exports_dir.mkdir(parents=True, exist_ok=True)

    if args.chapter:
        hits = sorted(drafts_dir.glob(f'第{args.chapter:02d}*'))
        md_hits = [p for p in hits if p.suffix == '.md']
        if not md_hits:
            raise SystemExit(f'No chapter found for number {args.chapter}')
        src = md_hits[0]
        out = exports_dir / (src.stem + '_纯文字.txt')
        out.write_text(clean_md(src.read_text(encoding='utf-8', errors='ignore')), encoding='utf-8')
        print(out)
        return

    parts = []
    for src in sorted(drafts_dir.glob('*.md')):
        parts.append(clean_md(src.read_text(encoding='utf-8', errors='ignore')).strip())
    out = exports_dir / f"{config['projectTitle']}_全文_纯文字.txt"
    out.write_text('\n'.join(parts).strip() + '\n', encoding='utf-8')
    print(out)


if __name__ == '__main__':
    main()
