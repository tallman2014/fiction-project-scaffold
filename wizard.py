#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from init_project import available_profiles, initialize_project, load_profile, slugify

RESEARCH_MODES = ('off', 'light', 'standard', 'deep')
DEFAULT_RESEARCH_MODE_BY_PROFILE = {
    'base': 'off',
    'wuxia': 'light',
    'urban': 'light',
    'scifi': 'standard',
    'mystery': 'standard',
    'campus': 'light',
    'fantasy': 'light',
}


def ask(prompt: str, default: str = '') -> str:
    suffix = f' [{default}]' if default else ''
    value = input(f'{prompt}{suffix}: ').strip()
    return value or default


def resolve(value: str, prompt: str, default: str, interactive: bool) -> str:
    if value:
        return value
    return ask(prompt, default) if interactive else default


def choose_profile(base_dir: Path, initial: str = 'base') -> str:
    names = available_profiles(base_dir)
    print('可选 profile：')
    for idx, name in enumerate(names, start=1):
        profile = load_profile(base_dir, name)
        print(f'  {idx}. {name} - {profile.get("displayName", name)}')
    raw = ask('选择 profile（输入编号或名称）', initial)
    if raw.isdigit() and 1 <= int(raw) <= len(names):
        return names[int(raw) - 1]
    return raw if raw in names else initial


def split_list(text: str) -> list[str]:
    parts = [p.strip() for p in text.replace('；', ',').replace('，', ',').replace('、', ',').split(',')]
    return [p for p in parts if p]


def bullets(items: list[str], fallback: str = '（待补）') -> str:
    return '\n'.join(f'- {x}' for x in items) if items else f'- {fallback}'


def render_story_bible(ctx: dict[str, Any], profile: dict[str, Any]) -> str:
    return f"""# STORY_BIBLE

## 一句话故事
{ctx['premise']}

## 长线核心问题
{ctx['core_question']}

## 核心母题
{bullets(ctx['themes'])}

## 读者承诺
- 这本书主要提供：{ctx['reader_promise']}
- 主要情绪底色：{ctx['tone']}
- 不打算走的偷懒路线：{ctx['anti_pattern']}

## 故事引擎
- 主角：{ctx['protagonist_name']}（{ctx['protagonist_role']}）
- 他 / 她当前最想要的：{ctx['goal']}
- 主要阻碍：{ctx['opposition']}
- 核心冲突：{ctx['core_conflict']}
- 预估成长 / 异变方向：{ctx['arc']}

## 世界 / 场域
- 主要场域：{ctx['setting']}
- 类型 / profile：{profile.get('displayName', profile.get('name', 'base'))}

## 当前先想清楚的题材重点
{bullets(profile.get('storyBibleFocus', []))}

## 结构设想
- 卷数预估：{ctx['volumes']}
- 总章节数预估：{ctx['chapters']}
- 章节单位：{ctx['unit_label']}
- research mode：{ctx['research_mode']}
"""


def render_character_roster(ctx: dict[str, Any]) -> str:
    return f"""# CHARACTER_ROSTER

## 主角
- 姓名：{ctx['protagonist_name']}
- 身份 / 角色：{ctx['protagonist_role']}
- 一句话定位：{ctx['protagonist_hook']}
- 表层目标：{ctx['goal']}
- 深层缺口：{ctx['inner_lack']}
- 核心矛盾：{ctx['core_conflict']}
- 人物弧线：{ctx['arc']}
- 口风关键词：{ctx['voice_keywords']}

## 对位角色 / 主要对抗力量
- 名称：{ctx['antagonist_name']}
- 定位：{ctx['opposition']}
- 与主角关系：{ctx['antagonist_relation']}
- 长线功能：逼出主角最难面对的问题

## 重要配角

### 配角A
- 定位：
- 与主角关系：
- 登场功能：
- 长线功能：
- 口风关键词：

### 配角B
- 定位：
- 与主角关系：
- 登场功能：
- 长线功能：
- 口风关键词：
"""


def render_world_rules(ctx: dict[str, Any], profile: dict[str, Any]) -> str:
    return f"""# WORLD_RULES

## 世界边界
- 主要时空 / 场域：{ctx['setting']}
- 现实 / 架空程度：{ctx['reality_level']}
- 故事运行底色：{ctx['tone']}

## 题材专属规则
- 这类故事最重要的规则：{ctx['special_rule']}
- 代价机制：{ctx['cost_rule']}
- 什么能发生：{ctx['can_happen']}
- 什么不能胡来：{ctx['cannot_happen']}

## 当前优先澄清项
{bullets(profile.get('worldRulesFocus', []))}

## 不能碰的硬设定
- {ctx['hard_no']}
"""


def render_themes(ctx: dict[str, Any]) -> str:
    return f"""# THEMES_AND_PROMISE

## 核心母题
{bullets(ctx['themes'])}

## 读者承诺
- 这部作品会不断兑现什么：{ctx['reader_promise']}
- 最终后劲希望落在哪：{ctx['aftertaste']}
- 不会走的套路：{ctx['anti_pattern']}
"""


def render_outline(ctx: dict[str, Any], profile: dict[str, Any]) -> str:
    unit = ctx['unit_label']
    return f"""# MASTER_OUTLINE

## 总体设想
- 预计卷数：{ctx['volumes']}
- 预计总{unit}数：{ctx['chapters']}
- 开篇钩子：{ctx['opening_hook']}
- 第一阶段核心推进：{ctx['phase1']}
- 中段升级：{ctx['phase2']}
- 后段总爆发：{ctx['phase3']}
- 最终落点：{ctx['ending_vector']}

## 结构拆分时优先注意
{bullets(profile.get('outlineFocus', []))}

## 第一卷 / 第一幕
- 作用：立世界、立主角、立主冲突
- 当前设想：{ctx['phase1']}

## 第二卷 / 第二幕
- 作用：扩大战场、提高代价、逼主角犯错或失去
- 当前设想：{ctx['phase2']}

## 第三卷 / 第三幕
- 作用：收束主问题、完成最终选择
- 当前设想：{ctx['phase3']}
"""


def render_research_readme(ctx: dict[str, Any], profile: dict[str, Any]) -> str:
    return f"""# research

- **research mode**：{ctx['research_mode']}
- **profile**：{profile.get('displayName', profile.get('name', 'base'))}

这个目录不是为了囤百科，而是为了固定：

1. 这本书以后会反复用到的高风险知识
2. 不能乱改口的事实边界
3. 题材 / 领域术语与口风
4. 后续仍待补查的问题

## 当前使用策略
- off：只保留研究入口和问题清单，不主动展开收集
- light：先列问题，不做大规模资料收集
- standard：列问题，并预留 dossier / 边界 / 术语 / 风险骨架
- deep：在 standard 基础上，进一步记录研究过程与来源
"""


def render_research_questions(ctx: dict[str, Any], profile: dict[str, Any]) -> str:
    profile_questions = profile.get('worldRulesFocus', []) + profile.get('commonRisks', [])
    custom = [
        f"围绕『{ctx['setting']}』，哪些现实 / 制度 / 技术边界必须先定清楚？",
        f"主角『{ctx['protagonist_name']}』所在位置（{ctx['protagonist_role']}）在这个题材里最容易写假的细节是什么？",
        f"『{ctx['goal']}』这件事在现实 / 设定上，通常要经过哪些步骤？",
        f"阻碍『{ctx['opposition']}』具体靠什么机制成立，而不是一句抽象压迫？",
        f"开篇钩子『{ctx['opening_hook']}』里涉及的专业流程 / 事实边界有哪些？",
    ]
    return f"""# RESEARCH_QUESTIONS

## 研究模式
- 当前模式：{ctx['research_mode']}

## 题材高风险问题
{bullets(profile_questions, '待补')}

## 本项目优先研究问题
{bullets(custom, '待补')}

## 后续按需补查
- 哪些知识如果写错，会让整本书气口塌掉？
- 哪些知识会在后续 10+ 章里反复出现？
- 哪些地方不该靠模型临场猜，而要先定边界？
"""


def render_research_brief(ctx: dict[str, Any], profile: dict[str, Any]) -> str:
    search_directions = [
        f"场域：{ctx['setting']} 的真实边界与运转方式",
        f"职业 / 位置：{ctx['protagonist_role']} 在该题材中的真实流程与常见误写",
        f"冲突机制：{ctx['opposition']} 具体如何成立",
        f"开篇钩子：{ctx['opening_hook']} 涉及的专业流程 / 制度约束",
    ]
    evidence = [
        '优先收真正会反复用到的高风险知识',
        '优先收能影响前后文一致性的边界',
        '优先收术语、流程、制度、技术约束',
        '不要为了显得专业而囤无关百科',
    ]
    return f"""# RESEARCH_BRIEF

## 项目
- 标题：{ctx['title']}
- profile：{profile.get('displayName', profile.get('name', 'base'))}
- research mode：{ctx['research_mode']}

## 本轮 research pass 目标
- 不是把题材知识收成百科
- 而是把这本书以后会反复用到、而且不能乱改口的知识先压成稳定底盘

## 优先研究方向
{bullets(search_directions)}

## 证据偏好
{bullets(evidence)}

## 回填目标文件
- `DOMAIN_DOSSIER.md`
- `FACT_BOUNDARIES.md`
- `TERMINOLOGY.md`
- `RISK_NOTES.md`
- `RESEARCH_SOURCES.md`
"""


def render_research_sources() -> str:
    return """# RESEARCH_SOURCES

| 日期 | 主题 | 来源标题 | URL | 采纳内容 | 是否采纳 | 备注 |
|------|------|----------|-----|----------|----------|------|

> 这里只记录真正进入项目底盘或明确被排除的来源。
"""


def render_domain_dossier(ctx: dict[str, Any], profile: dict[str, Any]) -> str:
    return f"""# DOMAIN_DOSSIER

## 项目
- 标题：{ctx['title']}
- profile：{profile.get('displayName', profile.get('name', 'base'))}
- research mode：{ctx['research_mode']}

## 领域底盘（待补）
- 这个题材 / 行业 / 领域最核心的真实约束是什么？
- 后续会反复调用的知识有哪些？
- 哪些知识必须被项目内固定，而不是每次临时搜？

## 当前建议先收
- 与场域『{ctx['setting']}』直接相关的高风险知识
- 与主角职业 / 身份『{ctx['protagonist_role']}』直接相关的流程知识
- 与主要冲突『{ctx['opposition']}』直接相关的制度 / 技术 / 关系链知识
"""


def render_fact_boundaries(ctx: dict[str, Any]) -> str:
    return f"""# FACT_BOUNDARIES

## 已知边界
- 什么能发生：{ctx['can_happen']}
- 什么不能胡来：{ctx['cannot_happen']}
- 最重要的一条规则：{ctx['special_rule']}
- 代价机制：{ctx['cost_rule']}
- 硬禁区：{ctx['hard_no']}

## 待补边界
- 哪些地方未来最容易被剧情方便感偷改？
- 哪些边界一旦改口，会污染前后文？
"""


def render_terminology(ctx: dict[str, Any]) -> str:
    return f"""# TERMINOLOGY

## 主角口风关键词
- {ctx['voice_keywords']}

## 待补术语
- 这个题材里，行内人会说什么词？
- 哪些词外行会说，内行反而不会说？
- 哪些词需要统一译法 / 统一说法？
"""


def render_risk_notes(profile: dict[str, Any]) -> str:
    return f"""# RISK_NOTES

## 该题材常见坑
{bullets(profile.get('commonRisks', []), '待补')}

## 写作时提醒
- 不要为了显得专业而堆知识
- 不要把研究材料原样塞进正文
- 研究只为稳定项目底盘，不是为了替代故事本身
"""


def render_research_log() -> str:
    return """# RESEARCH_LOG

## 用法
- 记录本项目后续真正做过的研究动作
- 记录来源、结论、是否采纳
- 记录哪些资料最后决定不用

## 日志模板
### YYYY-MM-DD 研究条目
- 主题：
- 来源：
- 结论：
- 是否写入项目边界：
- 备注：
"""


def generate_research_files(project_root: Path, ctx: dict[str, Any], profile: dict[str, Any]) -> None:
    research_dir = project_root / '01-story-bible' / 'research'
    research_dir.mkdir(parents=True, exist_ok=True)
    (research_dir / 'README.md').write_text(render_research_readme(ctx, profile), encoding='utf-8')
    (research_dir / 'RESEARCH_QUESTIONS.md').write_text(render_research_questions(ctx, profile), encoding='utf-8')

    mode = ctx['research_mode']
    if mode in ('standard', 'deep'):
        (research_dir / 'RESEARCH_BRIEF.md').write_text(render_research_brief(ctx, profile), encoding='utf-8')
        (research_dir / 'DOMAIN_DOSSIER.md').write_text(render_domain_dossier(ctx, profile), encoding='utf-8')
        (research_dir / 'FACT_BOUNDARIES.md').write_text(render_fact_boundaries(ctx), encoding='utf-8')
        (research_dir / 'TERMINOLOGY.md').write_text(render_terminology(ctx), encoding='utf-8')
        (research_dir / 'RISK_NOTES.md').write_text(render_risk_notes(profile), encoding='utf-8')
        (research_dir / 'RESEARCH_SOURCES.md').write_text(render_research_sources(), encoding='utf-8')
    if mode == 'deep':
        (research_dir / 'RESEARCH_LOG.md').write_text(render_research_log(), encoding='utf-8')


def update_runtime_files(project_root: Path, research_mode: str) -> None:
    today = datetime.now().strftime('%Y-%m-%d')

    current_truth = project_root / '00-project-management' / 'CURRENT_TRUTH.md'
    text = current_truth.read_text(encoding='utf-8')
    if research_mode == 'off':
        main_task = '## 当前主任务\n\n- 人工复核初始化向导生成的故事圣经 / 人物表 / 总纲\n- 补齐前 5 章章节卡\n- 明确第一章正式落笔口径\n'
        next_step = '## 当前下一步\n\n- 先人工复核 `01-story-bible/STORY_BIBLE.md` 与 `02-chapter-cards/MASTER_OUTLINE.md`\n'
    else:
        main_task = '## 当前主任务\n\n- 人工复核初始化向导生成的故事圣经 / 人物表 / 总纲\n- 人工复核 `01-story-bible/research/RESEARCH_QUESTIONS.md`\n- 视需要补齐 research 骨架中的高风险知识\n- 再拆前 5 章章节卡\n'
        next_step = '## 当前下一步\n\n- 先人工复核 `01-story-bible/STORY_BIBLE.md`、`02-chapter-cards/MASTER_OUTLINE.md` 与 `01-story-bible/research/RESEARCH_QUESTIONS.md`\n'
    text = text.replace(
        '## 当前主任务\n\n- 搭建项目基础信息\n- 完成故事圣经初稿\n- 完成人物表\n- 完成总大纲\n',
        main_task
    )
    text = text.replace('## 当前下一步\n\n- 先完成 `01-story-bible/STORY_BIBLE.md`\n', next_step)
    current_truth.write_text(text, encoding='utf-8')

    ct_json = project_root / '00-project-management' / 'current-truth.json'
    data = json.loads(ct_json.read_text(encoding='utf-8'))
    data['phase'] = 'S0'
    data['phaseLabel'] = f'筹备中（向导已初始化 / research={research_mode}）'
    if research_mode == 'off':
        data['currentMainTask'] = '人工复核初始化向导生成的故事圣经 / 人物表 / 总纲'
        data['nextWritingTask'] = '补齐前5章章节卡并明确第一章落笔口径'
    else:
        data['currentMainTask'] = '人工复核项目初稿，并先看 research questions / 边界骨架'
        data['nextWritingTask'] = '补高风险知识底盘，再拆前5章章节卡'
    data['researchMode'] = research_mode
    ct_json.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    ws = project_root / '04-writing-engine' / 'state-tracking' / 'WRITING_STATE.md'
    text = ws.read_text(encoding='utf-8')
    text = text.replace('| 当前阶段 | S0 筹备中 |', f'| 当前阶段 | S0 筹备中 / 初始化向导已完成 / research={research_mode} |')
    if research_mode == 'off':
        progress_line = '| 当前章进度 | 已生成项目初稿文档，待人工复核并拆前5章章节卡 |'
        p1_line = '| P1（应该） | 补齐前5章章节卡并明确第一章落笔口径 |'
        p2_line = '| P2（可选） | 细化文风禁区、视角策略与伏笔表第一版 |'
        log_tail = '- 当前不直接进入正文，先人工复核设定与结构，再拆前5章章节卡。\n'
    else:
        progress_line = f'| 当前章进度 | 已生成项目初稿文档与 research 骨架（mode={research_mode}），待人工复核并拆前5章章节卡 |'
        p1_line = '| P1（应该） | 人工复核 research questions / 边界骨架，再拆前5章章节卡 |'
        p2_line = '| P2（可选） | 细化文风禁区、视角策略、术语表与伏笔表第一版 |'
        log_tail = f'- 已同步生成 research 骨架（mode={research_mode}）；先看 research questions 与事实边界，再决定是否补深资料。\n'
    text = text.replace('| 当前章进度 | 先完成筹备材料 |', progress_line)
    text = text.replace('| 上次写作时间 | 未开始 |', f'| 上次写作时间 | {today} |')
    text = text.replace('| 上次写作内容摘要 | 暂无 |', f'| 上次写作内容摘要 | 已由初始化向导生成故事圣经、人物表、世界规则、主题承诺、总纲初稿与 research={research_mode} 骨架。 |')
    text = text.replace('| P0（必须） | 完成故事圣经初稿 |', '| P0（必须） | 人工复核故事圣经 / 人物表 / 总纲初稿 |')
    text = text.replace('| P1（应该） | 完成人物表与总大纲 |', p1_line)
    text = text.replace('| P2（可选） | 设计前 5 章章节卡 |', p2_line)
    text = text.replace(
        '### 初始化\n- 项目已建立，等待填充故事圣经与人物表。\n',
        f'### {today} 初始化向导完成\n- 已根据用户输入生成故事圣经、人物表、世界规则、主题承诺与总纲初稿。\n{log_tail}'
    )
    ws.write_text(text, encoding='utf-8')

    backlog = project_root / '00-project-management' / 'BACKLOG.md'
    text = backlog.read_text(encoding='utf-8')
    text = text.replace('- [ ] 完成故事圣经初稿', '- [x] 完成故事圣经初稿（由初始化向导生成，待人工复核）')
    text = text.replace('- [ ] 完成人物表初稿', '- [x] 完成人物表初稿（由初始化向导生成，待人工复核）')
    text = text.replace('- [ ] 完成世界规则初稿', '- [x] 完成世界规则初稿（由初始化向导生成，待人工复核）')
    text = text.replace('- [ ] 完成总大纲初稿', '- [x] 完成总大纲初稿（由初始化向导生成，待人工复核）')
    if research_mode != 'off' and '- [ ] 人工复核 research questions / 事实边界骨架' not in text:
        text = text.replace('## P1\n', '## P1\n- [ ] 人工复核 research questions / 事实边界骨架\n')
    backlog.write_text(text, encoding='utf-8')

    decision = project_root / '00-project-management' / 'DECISION_LOG.md'
    append = f"""
### {today} 初始化向导生成首轮项目底盘（research={research_mode}）
- **背景**：新开长篇，需要快速建立可复核的项目底盘，而不是空模板。
- **决策**：使用初始化向导一次性生成故事圣经、人物表、世界规则、主题承诺与总纲初稿，并按 research mode 生成研究入口或骨架。
- **原因**：先把项目的核心约束与主问题显形；若题材有高风险知识，再给出稳定研究落点，而不是每次临场乱搜。
- **影响**：项目已具备从“空骨架”切到“可复核初稿”的能力。
- **后续动作**：先人工复核，再拆前5章章节卡，不直接盲目进入正文。
"""
    decision.write_text(decision.read_text(encoding='utf-8') + append, encoding='utf-8')


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description='Interactive novel project startup wizard.')
    parser.add_argument('--target', default='')
    parser.add_argument('--title', default='')
    parser.add_argument('--pen-name', default='')
    parser.add_argument('--genre', default='')
    parser.add_argument('--profile', default='')
    parser.add_argument('--unit-label', default='')
    parser.add_argument('--research-mode', default='', choices=['', *RESEARCH_MODES])
    parser.add_argument('--premise', default='')
    parser.add_argument('--protagonist-name', default='')
    parser.add_argument('--protagonist-role', default='')
    parser.add_argument('--goal', default='')
    parser.add_argument('--opposition', default='')
    parser.add_argument('--setting', default='')
    parser.add_argument('--themes', default='')
    parser.add_argument('--tone', default='')
    parser.add_argument('--volumes', type=int, default=0)
    parser.add_argument('--chapters', type=int, default=0)
    parser.add_argument('--force', action='store_true')
    parser.add_argument('--protagonist-hook', default='')
    parser.add_argument('--inner-lack', default='')
    parser.add_argument('--core-conflict', default='')
    parser.add_argument('--arc', default='')
    parser.add_argument('--voice-keywords', default='')
    parser.add_argument('--antagonist-name', default='')
    parser.add_argument('--antagonist-relation', default='')
    parser.add_argument('--reader-promise', default='')
    parser.add_argument('--anti-pattern', default='')
    parser.add_argument('--aftertaste', default='')
    parser.add_argument('--core-question', default='')
    parser.add_argument('--reality-level', default='')
    parser.add_argument('--special-rule', default='')
    parser.add_argument('--cost-rule', default='')
    parser.add_argument('--can-happen', default='')
    parser.add_argument('--cannot-happen', default='')
    parser.add_argument('--hard-no', default='')
    parser.add_argument('--opening-hook', default='')
    parser.add_argument('--phase1', default='')
    parser.add_argument('--phase2', default='')
    parser.add_argument('--phase3', default='')
    parser.add_argument('--ending-vector', default='')
    args = parser.parse_args()

    interactive = sys.stdin.isatty()
    profile_name = args.profile or (choose_profile(base_dir, 'base') if interactive else 'base')
    profile = load_profile(base_dir, profile_name)
    default_research_mode = DEFAULT_RESEARCH_MODE_BY_PROFILE.get(profile_name, 'off')

    title = resolve(args.title, '项目标题', '未命名长篇', interactive)
    pen_name = resolve(args.pen_name, '笔名', '待定', interactive)
    genre = resolve(args.genre, '类型', profile.get('genreHint', '长篇小说'), interactive)
    unit_label = resolve(args.unit_label, '章节单位', profile.get('defaultUnitLabel', '章'), interactive)
    target = resolve(args.target, '项目目录', str((base_dir.parent / slugify(title)).resolve()), interactive)
    research_mode = resolve(args.research_mode, 'research mode（off/light/standard/deep）', default_research_mode, interactive)
    if research_mode not in RESEARCH_MODES:
        research_mode = default_research_mode

    premise = resolve(args.premise, '一句话故事 / premise', '待补', interactive)
    protagonist_name = resolve(args.protagonist_name, '主角名字', '待定', interactive)
    protagonist_role = resolve(args.protagonist_role, '主角身份 / 角色', '待定', interactive)
    goal = resolve(args.goal, '主角最想要什么', '待补', interactive)
    opposition = resolve(args.opposition, '主要阻碍 / 对抗力量', '待补', interactive)
    setting = resolve(args.setting, '主要场域 / 世界背景', '待补', interactive)
    themes_text = resolve(args.themes, '核心母题（可逗号分隔）', '待补', interactive)
    tone = resolve(args.tone, '整体气质 / tone', profile.get('defaultTone', ''), interactive)

    volumes = args.volumes or int(resolve('', '预估卷数', str(profile.get('defaultVolumes', 3)), interactive))
    chapters = args.chapters or int(resolve('', '预估总章节数', str(profile.get('defaultChapters', 36)), interactive))

    ctx = {
        'title': title,
        'genre': genre,
        'profile': profile_name,
        'unit_label': unit_label,
        'research_mode': research_mode,
        'premise': premise,
        'protagonist_name': protagonist_name,
        'protagonist_role': protagonist_role,
        'goal': goal,
        'opposition': opposition,
        'setting': setting,
        'themes': split_list(themes_text),
        'tone': tone,
        'volumes': volumes,
        'chapters': chapters,
        'protagonist_hook': resolve(args.protagonist_hook, '主角一句话定位', f'{protagonist_role}，却被迫卷入更大的事', interactive),
        'inner_lack': resolve(args.inner_lack, '主角深层缺口', '表面会做，内里缺一块真正不敢碰的东西', interactive),
        'core_conflict': resolve(args.core_conflict, '核心矛盾', f'{protagonist_name}想要{goal}，却必须先面对{opposition}', interactive),
        'arc': resolve(args.arc, '人物弧线', '从只顾眼前，到被迫作出真正选择', interactive),
        'voice_keywords': resolve(args.voice_keywords, '主角口风关键词', '克制、警觉、必要时锋利', interactive),
        'antagonist_name': resolve(args.antagonist_name, '主要对位人物 / 对抗体名字', '待定', interactive),
        'antagonist_relation': resolve(args.antagonist_relation, '他 / 它与主角的关系', '利益冲突 / 镜像对位 / 旧关系反面', interactive),
        'reader_promise': resolve(args.reader_promise, '给读者的主要承诺', '每一阶段都会逼人物作出更难的选择', interactive),
        'anti_pattern': resolve(args.anti_pattern, '明确不想写成什么', '不靠空洞反转和口头升华撑场', interactive),
        'aftertaste': resolve(args.aftertaste, '最后希望留下什么后劲', '事情结束后，人物真正变了', interactive),
        'core_question': resolve(args.core_question, '长线核心问题', '这本书最终到底要回答什么', interactive),
        'reality_level': resolve(args.reality_level, '现实 / 架空程度', profile.get('realityLevelHint', '半现实 / 架空 / 近未来'), interactive),
        'special_rule': resolve(args.special_rule, '题材最重要的一条规则', profile.get('specialRuleHint', ''), interactive),
        'cost_rule': resolve(args.cost_rule, '代价机制', '任何关键选择都必须付出真实代价', interactive),
        'can_happen': resolve(args.can_happen, '什么能发生', '符合这个题材与世界边界内的事件', interactive),
        'cannot_happen': resolve(args.cannot_happen, '什么不能胡来', '不能为了剧情方便临时改规则', interactive),
        'hard_no': resolve(args.hard_no, '一个绝不能碰的硬设定', '世界底层规则不能反复改口', interactive),
        'opening_hook': resolve(args.opening_hook, '开篇钩子', '第一章就让主问题露出一角', interactive),
        'phase1': resolve(args.phase1, '第一阶段推进', '人物先被卷入，再以为自己看懂了局面', interactive),
        'phase2': resolve(args.phase2, '第二阶段推进', '旧问题升级，错误道路看起来更有诱惑', interactive),
        'phase3': resolve(args.phase3, '第三阶段推进', '所有代价回头咬人，逼最终选择', interactive),
        'ending_vector': resolve(args.ending_vector, '最终落点', '主问题被回答，但代价仍留在人身上', interactive),
    }

    metadata = {
        'profile': profile_name,
        'setting': ctx['setting'],
        'tone': ctx['tone'],
        'premise': ctx['premise'],
        'protagonist': ctx['protagonist_name'],
        'targetVolumeCount': ctx['volumes'],
        'targetChapterCount': ctx['chapters'],
        'researchMode': research_mode,
    }

    project_root, _ = initialize_project(
        base_dir=base_dir,
        target=Path(target),
        title=title,
        pen_name=pen_name,
        genre=genre,
        unit_label=unit_label,
        short_tag='',
        profile_name=profile_name,
        force=args.force,
        metadata=metadata,
    )

    (project_root / '01-story-bible' / 'STORY_BIBLE.md').write_text(render_story_bible(ctx, profile), encoding='utf-8')
    (project_root / '01-story-bible' / 'CHARACTER_ROSTER.md').write_text(render_character_roster(ctx), encoding='utf-8')
    (project_root / '01-story-bible' / 'WORLD_RULES.md').write_text(render_world_rules(ctx, profile), encoding='utf-8')
    (project_root / '01-story-bible' / 'THEMES_AND_PROMISE.md').write_text(render_themes(ctx), encoding='utf-8')
    (project_root / '02-chapter-cards' / 'MASTER_OUTLINE.md').write_text(render_outline(ctx, profile), encoding='utf-8')
    generate_research_files(project_root, ctx, profile)
    update_runtime_files(project_root, research_mode)

    print(f'\n已完成初始化向导：{project_root}')
    print(f'research mode: {research_mode}')
    print('建议下一步：')
    print('  1. 先人工复核 01-story-bible 下的核心文件')
    if research_mode != 'off':
        print('  2. 先看 research/RESEARCH_QUESTIONS.md 与研究骨架，再决定补深到哪一层')
        print('  3. 再拆前 5 章 / 回章节卡')
        print('  4. 再用 tools/new_chapter.py 正式起第一章')
    else:
        print('  2. 再拆前 5 章 / 回章节卡')
        print('  3. 再用 tools/new_chapter.py 正式起第一章')


if __name__ == '__main__':
    main()
