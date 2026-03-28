#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any


def slugify(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r'[^a-z0-9\u4e00-\u9fff]+', '-', text)
    text = re.sub(r'-+', '-', text).strip('-')
    return text or 'research-pass'


def project_root_from_here() -> Path:
    return Path(__file__).resolve().parents[1]


def read_text(path: Path, default: str = '') -> str:
    return path.read_text(encoding='utf-8') if path.exists() else default


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


def append_section(path: Path, heading: str, bullets: list[str]) -> None:
    if not bullets:
        return
    body = read_text(path, '')
    section = '\n\n' + heading + '\n\n' + '\n'.join(f'- {b}' for b in bullets) + '\n'
    if not body.strip():
        body = heading + '\n\n' + '\n'.join(f'- {b}' for b in bullets) + '\n'
    else:
        body = body.rstrip() + section
    write_text(path, body)


def ensure_research_file(path: Path, title: str, intro: str = '') -> None:
    if path.exists():
        return
    content = f'# {title}\n\n{intro}'.rstrip() + '\n'
    write_text(path, content)


def append_sources_table(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    if not path.exists():
        ensure_research_file(
            path,
            'RESEARCH_SOURCES',
            '| 日期 | 主题 | 来源标题 | URL | 采纳内容 | 是否采纳 | 备注 |\n|------|------|----------|-----|----------|----------|------|\n'
        )
    body = read_text(path)
    if '| 日期 | 主题 | 来源标题 | URL | 采纳内容 | 是否采纳 | 备注 |' not in body:
        body = body.rstrip() + '\n\n| 日期 | 主题 | 来源标题 | URL | 采纳内容 | 是否采纳 | 备注 |\n|------|------|----------|-----|----------|----------|------|\n'
    lines = [body.rstrip()]
    for row in rows:
        lines.append(
            f"| {row.get('date','')} | {row.get('topic','')} | {row.get('title','')} | {row.get('url','')} | {row.get('adopted','')} | {row.get('accepted','yes')} | {row.get('note','')} |"
        )
    write_text(path, '\n'.join(lines) + '\n')


def update_current_truth_md(path: Path, topic: str, date: str) -> None:
    text = read_text(path)
    marker = '## 最近研究更新'
    line = f'- {date}：已完成 research pass《{topic}》，高风险知识已回填到 research 文件。'
    if marker in text:
        text = text.rstrip() + '\n' + line + '\n'
    else:
        text = text.rstrip() + f'\n\n{marker}\n\n{line}\n'
    write_text(path, text)


def update_current_truth_json(path: Path, topic: str, date: str) -> None:
    data = json.loads(read_text(path, '{}') or '{}')
    data['lastResearchTopic'] = topic
    data['lastResearchAt'] = date
    write_text(path, json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def update_backlog(path: Path) -> None:
    text = read_text(path)
    text = text.replace('- [ ] 人工复核 research questions / 事实边界骨架', '- [x] 人工复核 research questions / 事实边界骨架')
    if '按需继续补研究问题 / 研究来源' not in text:
        text = text.rstrip() + '\n- [ ] 按需继续补研究问题 / 研究来源\n'
    write_text(path, text)


def update_writing_state(path: Path, topic: str, summary_bullets: list[str], date: str) -> None:
    text = read_text(path)
    if '| 上次写作时间 |' in text:
        text = re.sub(r'\| 上次写作时间 \| .*? \|', f'| 上次写作时间 | {date} |', text)
    if '| 上次写作内容摘要 |' in text:
        text = re.sub(r'\| 上次写作内容摘要 \| .*? \|', f'| 上次写作内容摘要 | 已完成 research pass《{topic}》，并将结论回填到 research 文件与运行态。 |', text)
    summary = '；'.join(summary_bullets[:3]) if summary_bullets else '已完成研究回填'
    log_block = (
        f"\n### {date} Research pass：{topic}\n"
        f"- **完成内容**：{summary}\n"
        f"- **同步文件**：research 目录、CURRENT_TRUTH、current-truth.json、WRITING_STATE、BACKLOG、DECISION_LOG\n"
        f"- **下一动作**：人工复核回填结果，决定是否继续做下一轮 research 或进入章节拆分。\n"
    )
    if '## 近期写作日志' in text:
        text = text.replace('## 近期写作日志\n', '## 近期写作日志\n' + log_block + '\n', 1)
    else:
        text = text.rstrip() + '\n\n## 近期写作日志\n' + log_block + '\n'
    write_text(path, text)


def append_decision_log(path: Path, topic: str, note: str, date: str) -> None:
    body = read_text(path)
    block = (
        f"\n### {date} Research pass 收口：{topic}\n"
        f"- **背景**：项目需要把高风险知识稳定进 research 底盘。\n"
        f"- **决策**：完成一轮 research pass，并将有效结论回填到 research 文件。\n"
        f"- **原因**：减少后续章节写作时的知识漂移与临场乱搜。\n"
        f"- **影响**：research 文件现已具备更稳定的事实边界、术语与风险提示。\n"
        f"- **后续动作**：人工复核回填内容，再决定是否继续下一轮研究。\n"
    )
    if note:
        block = block.rstrip() + f'- **备注**：{note}\n'
    write_text(path, body.rstrip() + block)


def prepare_mode(project_root: Path, topic: str, max_queries: int) -> None:
    project = json.loads(read_text(project_root / 'project.json', '{}') or '{}')
    research_dir = project_root / '01-story-bible' / 'research'
    tmp_dir = project_root / 'tmp'
    tmp_dir.mkdir(parents=True, exist_ok=True)
    slug = slugify(topic)
    brief_md = tmp_dir / f'research-pass-{slug}.md'
    payload_json = tmp_dir / f'research-pass-{slug}.payload.json'

    questions = read_text(research_dir / 'RESEARCH_QUESTIONS.md', '（无问题清单）')
    brief = f'''# Research Pass Brief

- 项目：{project.get("projectTitle", "未命名项目")}
- profile：{project.get("profile", "base")}
- topic：{topic}
- 建议查询上限：{max_queries}

## 当前问题清单

{questions}

## 建议执行
- 先把 topic 拆成 3-6 个高精度查询
- 搜最强约束，而不是搜最大百科
- 最后把稳定结论写回 payload，再执行 close

## 下一步
1. 编辑 payload JSON
2. 运行：python3 tools/research_pass.py close --payload {payload_json}
'''
    payload = {
        'topic': topic,
        'summary_bullets': [],
        'boundary_bullets': [],
        'terminology_bullets': [],
        'risk_bullets': [],
        'sources': [
            {
                'date': datetime.now().strftime('%Y-%m-%d'),
                'topic': topic,
                'title': '',
                'url': '',
                'adopted': '',
                'accepted': 'yes',
                'note': ''
            }
        ],
        'decision_note': ''
    }
    write_text(brief_md, brief)
    write_text(payload_json, json.dumps(payload, ensure_ascii=False, indent=2) + '\n')
    print(brief_md)
    print(payload_json)


def close_mode(project_root: Path, payload_path: Path) -> None:
    payload = json.loads(read_text(payload_path, '{}') or '{}')
    topic = payload.get('topic', '未命名研究主题').strip() or '未命名研究主题'
    date = datetime.now().strftime('%Y-%m-%d')
    heading = f'## {date} {topic}'
    research_dir = project_root / '01-story-bible' / 'research'
    ensure_research_file(research_dir / 'DOMAIN_DOSSIER.md', 'DOMAIN_DOSSIER')
    ensure_research_file(research_dir / 'FACT_BOUNDARIES.md', 'FACT_BOUNDARIES')
    ensure_research_file(research_dir / 'TERMINOLOGY.md', 'TERMINOLOGY')
    ensure_research_file(research_dir / 'RISK_NOTES.md', 'RISK_NOTES')
    ensure_research_file(
        research_dir / 'RESEARCH_SOURCES.md',
        'RESEARCH_SOURCES',
        '| 日期 | 主题 | 来源标题 | URL | 采纳内容 | 是否采纳 | 备注 |\n|------|------|----------|-----|----------|----------|------|\n'
    )

    append_section(research_dir / 'DOMAIN_DOSSIER.md', heading, payload.get('summary_bullets', []))
    append_section(research_dir / 'FACT_BOUNDARIES.md', heading, payload.get('boundary_bullets', []))
    append_section(research_dir / 'TERMINOLOGY.md', heading, payload.get('terminology_bullets', []))
    append_section(research_dir / 'RISK_NOTES.md', heading, payload.get('risk_bullets', []))
    append_sources_table(research_dir / 'RESEARCH_SOURCES.md', payload.get('sources', []))

    update_current_truth_md(project_root / '00-project-management' / 'CURRENT_TRUTH.md', topic, date)
    update_current_truth_json(project_root / '00-project-management' / 'current-truth.json', topic, date)
    update_backlog(project_root / '00-project-management' / 'BACKLOG.md')
    update_writing_state(project_root / '04-writing-engine' / 'state-tracking' / 'WRITING_STATE.md', topic, payload.get('summary_bullets', []), date)
    append_decision_log(project_root / '00-project-management' / 'DECISION_LOG.md', topic, payload.get('decision_note', ''), date)
    print(f'closed research pass: {topic}')


def main() -> None:
    parser = argparse.ArgumentParser(description='Prepare and close a bounded research pass for a fiction project.')
    sub = parser.add_subparsers(dest='cmd', required=True)

    p_prepare = sub.add_parser('prepare')
    p_prepare.add_argument('--topic', required=True)
    p_prepare.add_argument('--max-queries', type=int, default=5)

    p_close = sub.add_parser('close')
    p_close.add_argument('--payload', required=True)

    args = parser.parse_args()
    project_root = project_root_from_here()

    if args.cmd == 'prepare':
        prepare_mode(project_root, args.topic, args.max_queries)
    else:
        close_mode(project_root, Path(args.payload).expanduser().resolve())


if __name__ == '__main__':
    main()
