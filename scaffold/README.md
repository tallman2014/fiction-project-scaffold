# {{PROJECT_TITLE}}

- **类型**：{{GENRE}}
- **笔名**：{{AUTHOR_PEN_NAME}}
- **章节单位**：{{UNIT_LABEL}}
- **项目短标签**：{{SHORT_TAG}}
- **profile**：{{PROFILE_NAME}}

这是一个基于长篇工程化写作方法搭起的项目。

## 你应该先读什么

1. `AGENTS.md`
2. `project.json`
3. `01-story-bible/GENRE_PROFILE.md`
4. `00-project-management/CURRENT_TRUTH.md`
5. `04-writing-engine/state-tracking/WRITING_STATE.md`
6. `01-story-bible/STORY_BIBLE.md`
7. 若开启了 research：先读 `01-story-bible/research/RESEARCH_QUESTIONS.md`，standard/deep 再看 `RESEARCH_BRIEF.md`

## 项目结构

- `00-project-management/`：运行态、真相源、决策、待办、检查清单
- `01-story-bible/`：世界观、人物、母题、承诺、题材 profile、research
- `02-chapter-cards/`：总纲与分章卡
- `03-dialogue-system/`：人物口风、关系张力、场景节拍
- `04-writing-engine/`：写作提示、心跳、状态跟踪
- `05-manuscripts/`：正文与摘要
- `06-exports/`：导出文件
- `tools/`：创建新章、导出纯文字等工具
- `tmp/`：临时文件

## 推荐流程

### 如果你是空白开书
- 先读 `GENRE_PROFILE.md`
- 再改 `STORY_BIBLE.md`
- 再改 `CHARACTER_ROSTER.md`
- 再改 `MASTER_OUTLINE.md`
- 如果开了 research，先看 `research/RESEARCH_QUESTIONS.md`
- 再拆前 5 章
- 再正式写正文

### 每次开写前
- 读 `CURRENT_TRUTH.md`
- 读 `WRITING_STATE.md`
- 看 `BACKLOG.md`
- 确认本轮只做一个明确动作

### 每次写完后
- 正文落盘
- 摘要落盘
- `WRITING_STATE.md` 更新
- `CURRENT_TRUTH.md` / `current-truth.json` 更新
- `BACKLOG.md` 收口

## 工具

### 创建新章
```bash
python3 tools/new_chapter.py --number 1 --title '第一章标题'
```

### 导出单章纯文字
```bash
python3 tools/export_plain_text.py --chapter 1
```

### 导出全书纯文字
```bash
python3 tools/export_plain_text.py --all
```

### 准备一轮 research pass
```bash
python3 tools/research_pass.py prepare --topic '你的研究主题'
```

### 收口一轮 research pass
```bash
python3 tools/research_pass.py close --payload tmp/research-pass-你的研究主题.payload.json
```

### 启动一支隔离的 research team（ClawTeam）
```bash
python3 tools/research_team.py launch --topic '你的研究主题'
```

### 查看一支 research team 的状态
```bash
python3 tools/research_team.py status --team-name <team-name>
```

### 清理一支 research team
```bash
python3 tools/research_team.py cleanup --team-name <team-name>
```

### 收集 team 产出并生成 payload 草稿
```bash
python3 tools/research_team.py collect --team-name <team-name> --wait 60
```

### 收集后直接回填 research 文件
```bash
python3 tools/research_team.py collect --team-name <team-name> --wait 60 --close
```
