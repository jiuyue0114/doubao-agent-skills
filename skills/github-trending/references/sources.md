# GitHub 热度信息源

## 官方

- `https://github.com/trending` —— 唯一官方热榜，按日/周/月，可按 `?language=` 与 `&spoken_language_code=zh` 筛选。
- `https://github.com/explore` —— 官方推荐与 Topics，偏"编辑精选"，不含增速数据。
- `https://github.com/topics/<topic>` —— 按领域找，如 `ai-agent`、`cli-tools`。

## 第三方（补 Trending 看不到的角度）

- **OSSInsight** `https://ossinsight.io` —— 可查"最近 N 天新增 star 最多"，支持按语言、地区、时间段；还能看 fork/PR 热度。
- **star-history** `https://star-history.com/#<owner>/<repo>` —— star 增长曲线，判断是否刷榜的第一工具；也支持对比多个仓库。
- **RSSHub** `https://rsshub.app/github/trending/daily/any` —— 把热榜变成 RSS，可接入任意阅读器。

## 中文策展（省时间，但有滞后）

- **HelloGitHub 月刊** —— 每月精选，偏"能直接用的工具"；
- **GitHub Daily** —— B站/微博日更，商业合作较多，注意区分广告；
- **阮一峰《科技爱好者周刊》** —— 每周五，偏"有意思的项目"而非"最热的项目"。

## 检索语法（自己查特定范围）

```
https://api.github.com/search/repositories?q=created:>2026-12-10&sort=stars&order=desc
https://api.github.com/search/repositories?q=topic:ai-agent+stars:>1000&sort=updated
```

匿名调用有速率限制（约 60 次/小时），被限流时换回 Trending 页面。

## 判断真火的三个信号

1. star 曲线平滑爬升，非单日垂直拉升；
2. issues/PR 有近期真实讨论，contributors 多于一人；
3. 有可运行的 release 与安装说明，README 能照着跑通。

反面信号：只有 README 的空壳、纯 awesome 合集、作者一人自嗨、release 始终 0.0.1。
