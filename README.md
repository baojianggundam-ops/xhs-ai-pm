# xhs-ai-pm

`xhs-ai-pm` 是一个自媒体创业与职业增长项目，用来运营“AI 产品经理成长记录”方向的小红书账号。

项目目标不是做 AI 资讯号或泛工具教程号，而是把真实工作、学习和 AI Agent 项目沉淀为内容资产，帮助积累作品集、面试案例、兼职机会和行业连接。

## 核心定位

一个成长中的 AI 产品经理实战者，用 Codex、Python 和 AI 工具解决真实问题，并公开记录转型过程、项目复盘和踩坑经验。

## 第一阶段策略

- 周期：8 周验证期。
- 主阵地：小红书。
- 内容形态：图文笔记优先。
- 内容来源：真实项目、工作观察、学习记录和生活时间管理。
- 发布节奏：每周 2 篇主内容 + 1 篇轻随笔。
- 成功指标：机会信号、收藏评论质量、稳定产出，而不是只看粉丝量。

## 目录结构

```text
xhs-ai-pm/
├── AGENTS.md
├── PROJECT_CONTEXT.md
├── README.md
├── TODO.md
├── data/
├── docs/
├── src/
└── templates/
```

`drafts/`、`assets/`、`archive/` 按需创建，不保留空目录。空结构模板放在 `templates/`，已经开始写正文的半成品才放入 `drafts/`。

## 数据文件

- `data/topics.csv`：选题池。
- `data/posts.csv`：发布记录和数据复盘。

`topics.csv` 使用中文业务字段维护。选题按 `P0/P1/P2` 排序，并用“优先级理由”说明为什么先写。

## CLI 使用

本项目首版 CLI 只依赖 Python 标准库。

生成本周内容计划：

```bash
python3 src/xhs_ai_pm.py plan-week
```

根据小红书模板创建草稿：

```bash
python3 src/xhs_ai_pm.py new-draft --title "我用 Codex 初始化了一个职业增长项目"
```

根据选题编号创建草稿：

```bash
python3 src/xhs_ai_pm.py new-draft --topic-id T001
```

`new-draft` 会按需创建 `drafts/`。只在确实准备开始写正文时使用，避免生成空壳草稿。

根据项目复盘模板创建草稿：

```bash
python3 src/xhs_ai_pm.py new-draft --template project_retrospective --title "ETF Agent 项目复盘"
```

汇总发布记录：

```bash
python3 src/xhs_ai_pm.py review-posts
```

## 后续升级方向

- 当选题和发布记录稳定后，再考虑 SQLite。
- 当手工维护成本变高后，再考虑 Streamlit。
- 当项目案例变多后，再考虑自动扫描其他项目目录生成复盘草稿。
