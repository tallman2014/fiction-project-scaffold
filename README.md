# Fiction Project Scaffold

A reusable scaffold for **mid-length to longform fiction projects** that need real structure, stable context, and reusable workflows.

`fiction-project-scaffold` 面向大约 **10万—70万字** 的中长篇 / 长篇小说项目：当一部作品已经长到需要项目初始化、人物与世界规则管理、研究回填、以及持续收口时，这套 scaffold 就开始有价值。

It is designed for fiction projects that are too large for ad-hoc note-taking, but still flexible enough to work across many genres.

## Supported fiction types

You can use it for:

- wuxia / 武侠
- urban / 都市
- sci-fi / 科幻
- mystery / 悬疑
- campus youth / 校园青春
- fantasy / 奇幻
- historical fiction / 历史
- ensemble / commercial longform fiction / 多线群像与商业长篇

## What problem it solves

很多小说项目不是死在“不会写”，而是死在：

- 开坑时没有稳定底盘
- 写到中段设定开始漂
- 人物口风、伏笔、摘要、研究材料彼此脱节
- 想用 agent / research，又怕把项目目录弄脏

In other words, the problem is often not writing itself — it is losing structure, consistency, and a safe workflow as the project grows.

这套 scaffold 的目标，就是把这些问题变成一个可复用的项目系统。

## Why this exists

Most writing setups give you documents, not a durable project system.

This repository is built for the awkward middle ground where a fiction project is:

- too large for ad-hoc notes
- too alive for rigid production software
- and too valuable to let research, prompts, and context drift apart

The scaffold is meant to give you a reusable center of gravity for the whole project.

## Core capabilities

- **Project initialization** — start a new fiction project with a clean structure
- **Startup wizard** — generate a first-pass story bible, character roster, world rules, and outline
- **Genre profiles** — built-in presets for `wuxia`, `urban`, `scifi`, `mystery`, `campus`, `fantasy`, and `base`
- **Research modes** — decide when to keep research off, light, standard, or deep
- **Local research close flow** — write research findings back into project files instead of leaving them in chat
- **Isolated ClawTeam integration** — launch research teams in temporary repos rather than touching the live project directly
- **MIT License** — easy to reuse, adapt, and extend

## Highlights

- works across multiple genres instead of locking you into one story shape
- supports both lightweight and research-heavy projects
- keeps research and agent work isolated from the live manuscript when needed
- turns project continuity into a first-class part of the workflow

## Quick start

### 1）快速起一个新项目

```bash
python3 init_project.py \
  --target /path/to/my-book \
  --title '新小说标题' \
  --pen-name '你的笔名' \
  --genre '都市' \
  --profile urban
```

### 2）用向导把项目立起来

```bash
python3 wizard.py
```

如果你不想从空白开始，推荐优先用向导。

## 现在有三层能力

### 第一层：项目初始化器
把模板复制成一个新项目：

```bash
python3 init_project.py \
  --target /path/to/my-book \
  --title '新小说标题' \
  --pen-name '你的笔名' \
  --genre '都市' \
  --profile urban
```

### 第二层：开书初始化向导
不仅创建目录，还会按你的输入**预填故事圣经、人物表、总纲、世界规则、主题承诺**：

```bash
python3 wizard.py
```

### 第三层：可选 research mode（A 版）
向导现在支持：

- `off`
- `light`
- `standard`
- `deep`

用法示例：

```bash
python3 wizard.py \
  --target /path/to/my-book \
  --title '土星港没有春天' \
  --profile scifi \
  --genre '科幻' \
  --research-mode standard
```

它会自动生成：

- `01-story-bible/research/README.md`
- `01-story-bible/research/RESEARCH_QUESTIONS.md`

并且在 `standard / deep` 下额外生成：

- `RESEARCH_BRIEF.md`
- `DOMAIN_DOSSIER.md`
- `FACT_BOUNDARIES.md`
- `TERMINOLOGY.md`
- `RISK_NOTES.md`
- `RESEARCH_SOURCES.md`

在 `deep` 下再加：

- `RESEARCH_LOG.md`

## profile（题材预设）

当前内置：

- `base`：通用长篇
- `wuxia`：武侠 / 江湖 / 历史武侠
- `urban`：都市 / 职场 / 现实情感
- `scifi`：科幻 / 近未来 / 太空 / 反乌托邦
- `mystery`：悬疑 / 推理 / 犯罪 / 秘密链
- `campus`：校园青春 / 成长 / 群像关系
- `fantasy`：奇幻 / 玄幻 / 架空冒险

## research mode 什么时候该开

- `off`：轻题材、关系驱动、先立人再说
- `light`：先列问题，不急着做资料包
- `standard`：适合科幻 / 悬疑 / 重行业都市 / 重历史边界题材
- `deep`：适合你明确知道后续会长期依赖专业知识底盘的项目

## 目录

- `init_project.py`：基础初始化器
- `wizard.py`：开书初始化向导（含 research mode）
- `profiles/`：题材预设
- `scaffold/`：实际复制出去的项目骨架

## 初始化后优先看

1. `README.md`
2. `AGENTS.md`
3. `project.json`
4. `01-story-bible/GENRE_PROFILE.md`
5. `00-project-management/CURRENT_TRUTH.md`
6. `04-writing-engine/state-tracking/WRITING_STATE.md`
7. 如果开启了 research：`01-story-bible/research/RESEARCH_QUESTIONS.md`

## 本地 research 回填工具

初始化后的项目现在自带：

```bash
python3 tools/research_pass.py prepare --topic '你的研究主题'
python3 tools/research_pass.py close --payload tmp/research-pass-你的研究主题.payload.json
```

这两个命令用于把一轮 research 从“问题清单”推进到“结论与来源正式写回项目”。

## ClawTeam 隔离 research team 适配层

初始化后的项目现在还支持：

```bash
python3 tools/research_team.py launch --topic '你的研究主题'
python3 tools/research_team.py status --team-name <team-name>
python3 tools/research_team.py cleanup --team-name <team-name>
```

它会自动：
- 复制最小上下文到临时隔离 repo
- 用 ClawTeam 起一支 research team
- 不直接碰主项目工作区

进一步地，team 研究结果现在还能自动整理成 payload 草稿并回填：

```bash
python3 tools/research_team.py collect --team-name <team-name> --wait 60
python3 tools/research_team.py collect --team-name <team-name> --wait 60 --close
```


If you do not pass `--profile`, the adapter will try `CLAWTEAM_PROFILE` first, then fall back to the first configured local ClawTeam profile.
