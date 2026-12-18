# 一手发布源清单

按厂商查更新日志，不要用"AI news today"泛搜索代替。下列入口在 2026-12 实测可访问。

## 海外

| 厂商 | 入口 | 说明 |
|---|---|---|
| OpenAI | platform.openai.com/docs/changelog 、help.openai.com 的 Release Notes | 模型上线、下线、价格变动 |
| Google DeepMind | deepmind.google/models 、ai.google.dev/gemini-api/docs/changelog | Gemini 系列、Veo/Imagen/Lyria |
| Anthropic | docs.anthropic.com 的 release notes | Claude 版本与上下文、工具能力 |
| Meta | ai.meta.com/blog | Llama 权重发布与许可 |
| Mistral / Cohere | 各自 docs 的 changelog | 欧洲厂商，常被漏 |

## 国内

| 厂商 | 入口 | 说明 |
|---|---|---|
| 阿里云百炼 | help.aliyun.com/zh/model-studio/newly-released-models | 最全的国内"今日上线了哪些模型"流水账，含第三方模型托管 |
| 智谱 | docs.bigmodel.cn 的"模型与产品发布记录" | GLM 系列版本与能力说明 |
| DeepSeek | api-docs.deepseek.com 的 news | 版本号与上下文长度 |
| 月之暗面 / MiniMax / 阶跃 | 各自开放平台 changelog | 常先发 API 再发公告 |
| 字节火山方舟 | volcengine.com/docs 的模型列表更新 | 豆包系列 |

## 聚合站（只作线索，不作依据）

- `llmgateway.io/timeline`：按日列出新模型，含厂商与日期，适合快速扫"这周上了什么"。
- `theaiengineering.com/releases`：带参数、上下文、模态的结构化卡片，适合补技术细节。
- HN（`news.ycombinator.com`）与 `github.com/trending`：社区侧热度，用来判断"是不是真有人用"。

聚合站的信息**必须回到厂商页确认**再用；它们的发布日期常是"收录日"而非"发布日"。

## 判读提醒

- 同一天多家厂商发模型是常态，别把"某一家发布"写成"行业集体发布"。
- 版本号后缀（flash / mini / pro / preview / 1214）代表不同档位或快照，写法要与原文一致。
- 参数规模、上下文长度、价格三项最容易在二手报道里走样，一律回原页核对。
