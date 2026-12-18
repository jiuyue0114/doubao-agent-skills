# 豆包技能库

个人自建的豆包 Agent 技能集合，共 6 个。每个 `skills/<name>/` 都是一个可独立导入的技能包，包含：

- `SKILL.md`：技能说明与触发条件（frontmatter 里的 `description` 决定什么时候被调用）
- `agents/doubao.yaml`、`agents/openai.yaml`：面板显示名与默认提示词
- `scripts/`：可执行脚本（可选）
- `references/`：按需加载的参考文档（可选）
- `assets/`：模板等产出资源（可选）

## 技能清单

| 技能目录 | 面板显示名 | 用途 |
|---|---|---|
| `skills/github-trending` | 开源热榜速览 | 抓 GitHub 每日/每周/每月榜单，并对单个仓库做真假热度体检 |
| `skills/market-daily-brief` | 股市行情速览 | A 股与美股三大指数复盘，先判交易时段再取数，不做个股建议 |
| `skills/android-apk-builder` | 安卓打包流水线 | 在无图形 Linux 环境从零装好工具链并编译出可安装 APK |
| `skills/ai-news-brief` | AI资讯简报 | 一手源核验的 AI 新闻简报，固定表格模板 |
| `skills/humanize-writing` | 去AI味改写 | 用脚本量化“机器感”（连接词密度、套话、段长均匀度），再逐项改写 |
| `skills/username-osint-recon` | 用户名溯源 | Sherlock 批量检索 + 命中复核，输出可访问账号清单与处置建议 |

## 导入方式

1. 克隆本仓库或下载 zip；
2. 把需要的 `skills/<name>` 整个目录导入豆包客户端的技能目录；
3. 目录名必须与 `SKILL.md` 中的 `name` 字段完全一致，否则调用会失败；
4. 导入后确认面板标题为中文显示名，而不是英文 slug。

## 脚本与依赖

| 脚本 | 依赖 |
|---|---|
| `github-trending/scripts/trending.py` | Python 3.9+，仅标准库 |
| `market-daily-brief/scripts/market_clock.py` | Python 3.9+（`zoneinfo`） |
| `android-apk-builder/scripts/*.sh` | bash、curl、unzip、openssl、keytool；首次运行下载约 1.1 GB 工具链 |
| `humanize-writing/scripts/style_check.py` | Python 3.9+，仅标准库 |
| `username-osint-recon/scripts/*.sh` | bash、curl；需 `pip install sherlock-project` |

## 约定

- 技能名一律小写连字符，与目录同名；
- 中文显示名 4~10 字，需与 `SKILL.md` 一级标题、两份 agents 配置四处一致；
- 不在技能里放 README、CHANGELOG 之类的辅助文档，说明都写进 `SKILL.md`。

## 许可

除特别注明外，本仓库内容为本人原创，采用 MIT License。技能内调用的第三方工具（Sherlock 等）遵循其各自许可。
