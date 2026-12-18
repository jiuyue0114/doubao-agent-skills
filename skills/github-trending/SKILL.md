---
name: github-trending
display_name: "开源热榜速览"
description: 抓取并解读 GitHub 热榜。用户问"GitHub 上最近什么项目火了""有什么新开源工具""今天有什么值得看的仓库""帮我盯一下热榜""某个项目是真火还是刷榜"时使用；也用于生成每日/每周开源趋势简报。覆盖今日/本周/本月榜单、按语言与中文项目筛选、最近新建高星仓库，以及真假热度的判断方法。
---

# 开源热榜速览

## 用途

把 GitHub 热度信息一次取全，并给出中文解读——不是把英文描述原样贴出来，而是告诉用户「这个项目是干什么的、值不值得看」。

## 取数

脚本 `scripts/trending.py` 已覆盖全部取数场景，直接跑，不要自己重写解析逻辑：

```bash
python3 scripts/trending.py                     # 今日全语言
python3 scripts/trending.py --since weekly -n 8 # 本周前 8
python3 scripts/trending.py --language rust     # 指定语言
python3 scripts/trending.py --spoken zh         # 中文项目
python3 scripts/trending.py --new --days 7      # 最近 7 天新建的高星仓库
python3 scripts/trending.py --inspect owner/repo # 单仓库热度体检
python3 scripts/trending.py --format json       # 需要结构化处理时
```

参数：`--since daily|weekly|monthly`、`--language <lang>`、`--spoken <code>`、`-n <条数>`、`--new --days <N>`、`--inspect <owner/repo>`、`--format md|json`。

失败处理：脚本已内置两次退避重试；命中 API 限流（403 rate limit）会立刻报错而不是空转，此时改用默认 Trending 榜单，不要反复重试。拿到 HTML 但解析出 0 条，说明页面结构变了，先手动打开 `https://github.com/trending` 确认，再改 `parse_trending` 的正则。

## 输出

1. 先给一句结论：今天/本周的热点集中在哪个方向（例如「agent 技能生态占了一半」）。
2. 每条控制在一行标题 + 一句说明：**用中文讲它能干什么**，不要直译英文 description，也不要只写仓库名。
3. 默认给 3~6 条，用户要「全部」时才列满。
4. 结尾可补一句风险提示：抖音/公众号里的「爆火项目」多为投放，热度不等于质量。

## 判断真假热度

用户问「这个项目是不是真的火」时，先跑体检拿硬指标，再补曲线：

```bash
python3 scripts/trending.py --inspect owner/repo
```

它会给出 star 与日均增速、fork/issue、最近提交距今、许可证、有无 release，并直接列出风险点（归档、半年无提交、无 release、新建不足月却 5k star、issue 比例异常）。**这些是机器能判的部分，不能替代人看曲线。**

三条同时成立才算真火：

1. **曲线平滑**：打开 `https://star-history.com/#<owner>/<repo>`，一天垂直拉升的多为投放或刷榜；
2. **有真实讨论**：issues / PR 有近期活动，contributors 不止作者一人；
3. **有可运行产物**：体检里 `latest_release` 不为空，README 能照着跑起来。空壳仓库或纯 awesome 列表不算。

体检里的 flag 要翻译成人话讲给用户，不要只贴表格。更多渠道（订阅源、OSSInsight、RSSHub 等）见 `references/sources.md`，需要扩展信息源时再读。

## 边界

- 只读公开榜单，不需要登录 GitHub 账号；
- 不替用户判断项目安全性；涉及安装包、破解、绕过平台限制的项目，明确指出风险，不代为下载。
