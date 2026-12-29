---
source_url: https://help.aliyun.com/zh/model-studio/cli/changelog
---

# 更新日志

阿里云百炼 CLI 的版本更新记录

本页按版本记录 CLI 的命令、参数和行为变化，面向开发者与 Agent 查阅；如需按能力浏览，请参见 [CLI 能力参考](../capabilities.md)。

遇到问题或有新想法，欢迎去 [GitHub](https://github.com/modelstudioai/cli/issues) 提交 Issue。阿里云百炼 CLI 的功能更新、优化和问题修复完整记录见 [**CHANGELOG.zh.md**](https://github.com/modelstudioai/cli/blob/main/CHANGELOG.zh.md)。

<a id="release-2-30-0"></a>

<a id="2-30-0"></a>

### 2.30.0

2026-12-28

##### 诊断

-   新增 **本机体检**：新增 `bl doctor` 离线检查 PATH、版本、兼容性、配置与凭证存在性；`bl doctor agent [--host <id>]` 检查技能软链与托管 MCP 注册。不联网、不写文件。详见[配置与工具 · bl doctor](../capabilities/platform-management/config.md#bl-doctor)。
-   新增 **凭证核验**：`bl doctor auth [--type api-key|console|openapi]` 用只读、不计费探针在线核验凭证，不刷新令牌、不写配置；OpenAPI 凭证暂标记为未核验。详见[配置与工具 · bl doctor auth](../capabilities/platform-management/config.md#bl-doctor-auth)。
-   新增 **账号证据**：`bl doctor account [--model <model>]` 只读查看账号身份、工作空间、免费额度、套餐用量与团队席位；控制台字段需已持有会话，单项失败不影响其余字段。详见[配置与工具 · bl doctor account](../capabilities/platform-management/config.md#bl-doctor-account)。
-   新增 **脚本判读报告**：JSON `findings[]` 提供固定 `id`、`status`、`reasonCode`。仅顶层 `fail` 退出码为 1；退出 0 不代表全部通过，`unknown` 表示未核验。详见[配置与工具 · bl doctor](../capabilities/platform-management/config.md#bl-doctor)。

##### Agent 接入

-   变更 **Codex 凭证隔离（不兼容变更）**：`bl config agent --agent codex` 不再把密钥写入 Codex 全局 `~/.codex/auth.json`，改存 provider 专用凭证文件。重跑该命令完成迁移，旧配置重配前不受影响。详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。
-   变更 **Codex 版本要求（不兼容变更）**：默认 responses 协议现要求 Codex ≥ 0.118.0 且 PATH 中有 Node.js，检测到旧版会报错；旧版 Codex ≤ 0.80.0 可改用 `--wire-api chat`。详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。
-   修复 **不再执行项目内 Codex**：版本探测不再执行项目目录或相对 PATH 条目中的 `codex`（含符号链接目标），此类安装按版本未知处理。详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。

<a id="release-2-29-0"></a>

<a id="2-29-0"></a>

### 2.29.0

2026-12-28

##### Skills

-   新增 **评测与运维 Skill**：新增 `bailian-eval` 和 `bailian-ops`，按任务索引命令手册与场景指南；`bl skill init` 会一并安装。详见[MCP & Skill · bl skill init](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-init)。
-   新增 **QwenWork 安装目标**：Skill 命令识别千问办公（`~/.qwenworkcn`），与 Qwen Code 区分，可用 `--agent qwenwork` 定向安装；其独立安装的 Skill 会被保留并提示 `QWENWORK_SKILL_PRESERVED`。详见[MCP & Skill · bl skill add](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-add)。
-   变更 **命令手册归属调整**：eval、monitor、log、alert、doctor、ticket、quota 手册移入新 Skill，cmodel 移入 bailian-finetune；运行 `bl skill update --source oss` 刷新已安装 Skill。详见[MCP & Skill · bl skill update](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-update)。
-   变更 **缺失 Skill 按需补装**：任务缺少领域 Skill 时先询问一次，只安装所需 Skill（`bl skill add --name <skill> --agent <agent-id> --scope <scope>`）；跳过时改用 `--help` 继续。详见[MCP & Skill · bl skill add](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-add)。
-   变更 **按 Skill 校验版本**：首次使用每个官方 Skill 时单独比对版本；更新前先询问、更新后复核，不再静默刷新。详见[MCP & Skill · bl skill update](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-update)。

##### CLI 更新

-   修复 **workspace-id 配置提示**：缺工作空间时的提示原先是无法执行的 `config set workspace_id <id>`，现改为可用的 `config set --key workspace_id --value <id>`。详见[配置与工具 · bl config set](../capabilities/platform-management/config.md#bl-config-set)。
-   修复 **帮助与示例对齐实际命令**：提示和示例改用 `flow-agent workflow save`、`deploy text create` 等真实路径；`log trace get --hours` 标明实际默认 24 小时；`speech synthesize` 用法标明 `--voice` 必填。详见[语音合成与识别 · bl speech synthesize](../capabilities/model-invocation/speech.md#bl-speech-synthesize)。

<a id="release-2-28-0"></a>

<a id="2-28-0"></a>

### 2.28.0

2026-12-25

##### 音乐生成

-   新增 **音乐创作命令**：新增 `bl music generate`、`bl music ref`、`bl music edit` 与 `bl music task get`，用 HappyShrimp 2.0 文生音乐、参考音频创作、编辑已有音乐并查询下载任务。详见[音乐生成与编辑 · bl music generate](../capabilities/model-invocation/music.md#bl-music-generate)。
-   新增 **歌词与参考音频**：`--lyrics`／`--title` 自定义歌词与歌名；`--audio` 最多 3 条 MP3/WAV（320 KB–25 MB、10–600 秒）；`--ref-audios` 支持 tags 与成对起止毫秒。详见[音乐生成与编辑 · bl music ref](../capabilities/model-invocation/music.md#bl-music-ref)。
-   新增 **保存与异步**：默认等待并保存 MP3 到 `music/`，`--download` 以 `.wav` 结尾保存 WAV；`--async` 仅提交，之后用同一业务空间执行 `music task get`。下载链接 24 小时有效。详见[音乐生成与编辑 · bl music task get](../capabilities/model-invocation/music.md#bl-music-task-get)。
-   新增 **使用前提**：仅支持北京业务空间专属域名（`--base-url`），且需在模型开通管理单独开通 HappyShrimp。默认水印在音频中可听。详见[音乐生成与编辑 · 使用前提](../capabilities/model-invocation/music.md#model-activation)。

##### 文档解析

-   新增 **本地文件直传**：`bl parsex parse submit`／`extract submit` 的 `--file-url` 现接受本地路径，自动上传到控制台 OSS 后提交；上传需 `bl auth login --oauth`，提交后文件不自动删除。详见[ParseX 文档解析 · bl parsex parse submit](../capabilities/agent-infrastructure/parsex.md#bl-parsex-parse-submit)。

##### 图像与视频生成

-   新增 **开通指引**：Wan／Happy 系列模型报 `AccessDenied.Unpurchased` 时，错误提示附模型开通管理链接；FAILED 任务查询仍退出 0，JSON 新增 `hint` 字段。详见[视频生成与编辑 · 模型开通](../capabilities/model-invocation/video.md#model-activation)。
-   变更 **分辨率档位说明**：`--resolution` 帮助现按模型列出 480P/720P/1080P 档位（4K 仅 happywan-prime；wan2.7 仅 720P/1080P）；校验不变。详见[视频生成与编辑 · bl video generate](../capabilities/model-invocation/video.md#bl-video-generate)。

##### 鉴权

-   修复 **固定共享域名先报错不建 Key**：配置固定共享域名而模型需业务空间时，现在在自动创建 API Key 前报用法错误；改用 `--base-url` 指定业务空间 API Host 或通过控制台登录指定业务空间。详见[配置与工具 · bl auth login](../capabilities/platform-management/config.md#bl-auth-login)。

##### Skills

-   变更 **开通等待规则**：`bailian-gen` Skill 遇 `AccessDenied.Unpurchased` 时须附模型开通管理链接并等确认开通后再重试，不自行换模型或生成本地替代。详见[MCP & Skill · bl skill init](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-init)。

##### CLI 更新

-   修复 **埋点不再上传本地路径**：`--download` 参数在遥测中仅记录下载意图（`true`），不再上报本地路径。详见[概览](../getting-started/overview.md)。

<a id="release-2-27-1"></a>

<a id="2-27-1"></a>

### 2.27.1

2026-12-24

##### 用量与配额

-   修复 **分析保留已核验结果**：个别解读未过核验时，`bl usage analyze`／`bl billing analyze` 不再整份失败，仅省略未核验语句，数据与图表保留。脚本检查 JSON `status`：`partial` 表示有省略，原因见 `issues`。详见[用量与配额 · bl usage analyze](../capabilities/platform-management/usage-quota.md#bl-usage-analyze)。
-   修复 **用量查询日期与分段提示**：早于 2026-09-01 的区间，重试建议现按粒度给出可执行的 `--start`/`--end`；超限改提示按原粒度分段（首尾均含，上限不变）；跨夏令时的时/分区间不再误算。详见[用量与配额 · bl usage overview](../capabilities/platform-management/usage-quota.md#bl-usage-overview)。

##### 配置与工具

-   修复 **OAuth 会话中断恢复**：OAuth 刷新被中断后不再一律要求重新登录：下次命令重读会话，优先采用其他进程已续期的凭证，仅剩旧令牌时再试一次；仅当服务端拒绝令牌时才需重登。详见[配置与工具 · bl auth login](../capabilities/platform-management/config.md#bl-auth-login)。
-   修复 **控制台只读查询重试**：控制台 Token 在请求中被拒时，只读查询（工作空间列表、免费额度、模型列表、套餐用量）用同一 OAuth 身份续期并重试一次；写操作不自动重试。详见[配置与工具 · bl console call](../capabilities/platform-management/config.md#bl-console-call)。

<a id="release-2-27-0"></a>

<a id="2-27-0"></a>

### 2.27.0

2026-12-23

##### 配置与工具

-   新增 **诊断与支持命令**：`bl doctor ask` 从一条消息完成百炼咨询与报错诊断：未配置 API Key 且命中错误码时基于 `bailian-docs-llm-wiki` 完全离线；配置 API Key 时由 qwen4-max 在 1–30 天窗口内自动取证（付费调用），回答附带文档引用。详见[配置与工具 · bl doctor ask](../capabilities/platform-management/config.md#bl-doctor-ask)。
-   新增 **脱敏支持包**：`bl doctor export` 导出脱敏支持包：仅含错误码、请求 ID 与检查摘要，不含请求/响应体和鉴权头，可预览后导出。详见[配置与工具 · bl doctor export](../capabilities/platform-management/config.md#bl-doctor-export)。
-   新增 **阿里云工单管理**：新增 `bl ticket` 工单命令族：查询产品与问题分类、创建/查询/查看详情/沟通记录、回复、重新打开、关闭与评价工单；使用阿里云 OpenAPI 凭证，端点跟随 `--console-site`，国内站与国际站工单不互通。详见[配置与工具 · bl ticket create](../capabilities/platform-management/config.md#bl-ticket-create)。
-   新增 **高风险确认与预览**：创建、回复、重新打开、关闭与评价工单为高风险操作，需显式 `--yes` 才会提交，支持 `--dry-run` 预览；创建工单每分钟最多 5 次且暂不支持附件。详见[配置与工具 · bl ticket create](../capabilities/platform-management/config.md#bl-ticket-create)。
-   新增 **诊断到工单衔接**：`bl doctor ask` 的每条回答末尾附带按问题预填的工单命令，仅在回答不满意时提交并会要求确认。详见[配置与工具 · bl doctor ask](../capabilities/platform-management/config.md#bl-doctor-ask)。
-   新增 **Skill 分发开关 skill\_fanout**：新增配置项 `skill_fanout`：设为 `false` 后 `bl skill init`、`bl skill add` 和 `bl skill update` 只安装到 `~/.bailian/skills` 而不链接编程 Agent；显式指定 `--agent` 时仍安装到该 Agent。详见[配置与工具 · bl config set](../capabilities/platform-management/config.md#bl-config-set)。

##### 监控、日志与告警

-   变更 **日志查询默认回溯窗口**：`bl log audit get` 与 `bl log inference get` 未传 `--hours`、`--start-time` 时默认回溯窗口由 24 小时调整为 15 天；显式传入时间参数时行为不变。详见[监控、日志与告警 · bl log audit get](../capabilities/platform-management/monitor-log-alert.md#bl-log-audit-get)。

##### MCP & Skill

-   变更 **Skill 默认分发方式**：Skill 默认安装到 `~/.bailian/skills` 并链接到检测到的每个编程 Agent，可通过 `skill_fanout` 关闭 Agent 链接；显式 `--agent` 不受该开关影响。详见[MCP & Skill · bl skill add](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-add)。
-   变更 **文档 wiki 同步不再自动链接 Agent**：advisor 文档 wiki 静默同步只更新 `~/.bailian/skills` 副本，不再自动链接 Agent；需要链接时显式运行 `bl skill add --name bailian-docs-llm-wiki`。详见[MCP & Skill · bl skill add](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-add)。
-   修复 **Skill 描述长度精简**：Skill 注册表中的 `SKILL.md` 描述精简到不超过 1024 字符。详见[MCP & Skill · bl skill init](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-init)。

<a id="release-2-26-0"></a>

<a id="2-26-0"></a>

### 2.26.0

2026-12-23

##### 用量与配额

-   新增 **AI 用量与费用分析**：`bl usage analyze`、`bl billing analyze` 调用一次付费 Chat，对比近 1–31 天（默认 7 天，UTC+8）与上一周期；默认分析模型为 qwen4-max，独立于默认文本模型，可用 `--analysis-model` 更换。详见[用量与配额 · bl usage analyze](../capabilities/platform-management/usage-quota.md#bl-usage-analyze)。
-   新增 **分析报告与离线复用**：`--report file.html|pdf` 生成图文报告，PDF 需本机 Chrome 或 Chromium（Windows 支持 Edge），不会覆盖已有文件；实时查询需 OpenAPI 凭证，`--input` 可离线复用查询 JSON。详见[用量与配额 · bl usage analyze](../capabilities/platform-management/usage-quota.md#bl-usage-analyze)。

##### 监控、日志与告警

-   新增 **稳定性研判**：`bl monitor summary` 只读汇总近 30 天（上限 31 天）的模型调用：调用总量、失败模型、根因分类、证据与分级待办；`--depth quick|standard|deep` 控制分析深度，缺失数据标记为 unknown，时间按本机时区。详见[监控、日志与告警 · bl monitor summary](../capabilities/platform-management/monitor-log-alert.md#bl-monitor-summary)。
-   新增 **脚本判定与归档**：`--fail-on warning|alert` 在输出报告后以非零退出码结束；`--out` 将 JSON 报告归档到文件，不覆盖已有文件；`--sample` 未指定 `--depth` 时自动按 deep 执行。详见[监控、日志与告警 · bl monitor summary](../capabilities/platform-management/monitor-log-alert.md#bl-monitor-summary)。

##### MCP & Skill

-   变更 **按区域路由与前置校验**：国际站下 MCP 管理与 `bl mcp tool` 命令直接报错并提示改用北京工作空间，不再发起请求；`bl mcp tools`、`bl mcp call` 在国际站需显式传入可信 `--url`（该端点会收到 API Key）；北京默认路由与显式 `--base-url` 不变。详见[MCP & Skill · bl mcp tools](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-tools)。
-   新增 **公开目录免凭证检索**：`bl skill search --source oss` 无需工作空间或 API Key 即可搜索公开 OSS 目录，国际站默认使用 OSS；`bl skill list` 默认合并 store 与 OSS，同名 Skill 分行展示，未跟踪目录标记为 `local`。详见[MCP & Skill · bl skill search](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-search)。
-   变更 **更新默认覆盖双目录（不兼容变更）**：`bl skill update` 默认与 `--all` 同时更新 store 与 OSS 安装，存在 store 安装时需要 API Key；仅更新 OSS 用 `--source oss` 或 `--name all`，仅更新 store 用 `--source store`；国际站仍仅更新 OSS。详见[MCP & Skill · bl skill update](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-update)。
-   变更 **来源值 cloud 更名 store（不兼容变更）**：`skill list`、`skill get` 的 JSON 输出中 `source` 值由 `cloud` 改为 `store`，`skill update` 结果行新增 `source`（store/oss），`skill list` 合并时新增 `registries.store/oss`；`--source cloud` 仍可用，脚本判断来源需改用 `store`。详见[MCP & Skill · bl skill list](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-list)。
-   修复 **SkillLocation 类型导出**：`bailian-cli-core` 现导出 `SkillLocation` 类型，修复 Skill 目录声明的类型引用。详见[MCP & Skill · bl skill list](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-list)。

<a id="release-2-25-0"></a>

<a id="2-25-0"></a>

### 2.25.0

2026-12-17

##### 用量与配额

-   新增 **用量与费用查询**：`bl usage overview`、`bl usage models`、`bl usage trend`、`bl usage breakdown`、`bl usage dimensions` 查询用量，`bl billing overview`、`bl billing trend`、`bl billing details`、`bl billing breakdown`、`bl billing dimensions` 查询费用；支持筛选、分组与分页，使用 OpenAPI 凭证（AK/SK 或阿里云 OAuth）。详见[用量与配额 · bl usage overview](../capabilities/platform-management/usage-quota.md#bl-usage-overview)。
-   新增 **账单明细导出**：`bl billing export` 默认等待并下载，`--async` 仅提交；`bl billing export get --task-id <id>` 续查或下载，`bl billing export list` 查看记录。详见[用量与配额 · bl billing export](../capabilities/platform-management/usage-quota.md#bl-billing-export)。
-   弃用 **旧 usage 命令**：`bl usage free`、`bl usage freetier`、`bl usage stats`、`bl usage summary` 仍可用并提示迁移到 `bl benefit free-tier`、`bl benefit free-tier free-quota-only` 与 `bl usage overview` 或 `bl usage models`；保留原空间范围请显式传 `--workspace-id`。详见[用量与配额 · bl benefit free-tier](../capabilities/platform-management/usage-quota.md#bl-benefit-free-tier)。
-   新增 **账号级免费额度查询与开关**：`bl benefit free-tier` 查询全账号余额、到期与用完即停状态，支持筛选与分页；`bl benefit free-tier free-quota-only` 修改开关，须显式指定 `--on` 或 `--off` 并加 `--yes`。详见[用量与配额 · bl benefit free-tier free-quota-only](../capabilities/platform-management/usage-quota.md#bl-benefit-free-tier-free-quota-only)。
-   修复 **大账号免费额度查询**：免费额度与开关状态按每批最多 100 个模型查询，超限自动拆分，不再整批失败。详见[用量与配额 · bl benefit free-tier](../capabilities/platform-management/usage-quota.md#bl-benefit-free-tier)。

##### 模型导入

-   新增 **新加坡地域**：`bl cmodel import` 支持新加坡（ap-southeast-1），请求主机跟随 Profile 端点地域。详见[模型导入 · bl cmodel import](../capabilities/training-deployment/cmodel.md#bl-cmodel-import)。

##### 模型微调

-   新增 **训练能力预检地域跟随**：训练能力预检在未显式设置控制台地域时跟随 Profile 端点地域。详见[模型微调 · bl finetune capability](../capabilities/training-deployment/finetune.md#bl-finetune-capability)。
-   变更 **RL 地域校验**：`bl finetune rl` 命令在非北京官方端点上直接报错，提示改用北京 Profile，不再提交后才失败。详见[模型微调 · bl finetune rl run](../capabilities/training-deployment/finetune.md#bl-finetune-rl-run)。

##### 配置与工具

-   变更 **初始化确认与凭证（不兼容变更）**：`bl workspace init` 现为高风险操作，脚本需加 `--yes`（否则退出码 7）；默认使用已保存的 OpenAPI 凭证（AK/SK 或阿里云 OAuth），仍可显式传入 AK/SK，`--dry-run` 预览。详见[配置与工具 · bl workspace init](../capabilities/platform-management/config.md#bl-workspace-init)。

##### 语音合成与识别

-   修复 **超时覆盖下载**：`bl speech synthesize` 非流式模式的超时现在同样约束音频下载，超时后中止全部并发请求与下载并按超时退出，不再无限等待。详见[语音合成与识别 · bl speech synthesize](../capabilities/model-invocation/speech.md#bl-speech-synthesize)。

##### MCP & Skill

-   新增 **用量与账单 Skill**：`bl skill init` 现在安装 `bailian-usage-and-billing`；共享协议新增能力触达（T1/T2/T3）与相关能力推荐规则。详见[MCP & Skill · bl skill init](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-init)。

<a id="release-2-24-0"></a>

<a id="2-24-0"></a>

### 2.24.0

2026-12-16

##### 文本对话与全模态

-   变更 **默认文本模型（不兼容变更）**：未指定模型时，`bl text chat`、`bl search web`、`bl dataset generate`、pipeline 文本步骤与 `bl managed-agent init` 模板改用 `qwen4-max`（原 `qwen3.8-max`）。沿用旧模型请显式指定 `qwen3.8-max`。详见[文本对话与全模态 · bl text chat](../capabilities/model-invocation/text-chat.md#bl-text-chat)。
-   变更 **Token Plan 登录预设（不兼容变更）**：用 Token Plan Key 重新登录会把预设重写为 `qwen4-max` 与 `happywan` 视频默认（原 `happyhorse-1.1` 系列）。已保存 Profile 不重新登录则不变；沿用旧模型请登录后显式设置。详见[安装与鉴权 · 获取 API Key](../getting-started/installation.md#api-key-get)。

##### 视频生成与编辑

-   修复 **旧参数选模**：未显式传 `--model` 时，`--file`、`--negative-prompt`、`--prompt-extend`、`--seed` 在 Profile 默认为 HappyWan 或 auto 时不再报错，改用 `wan3.0-video`；其他 Profile 默认仍优先。详见[视频生成与编辑 · bl video generate](../capabilities/model-invocation/video.md#bl-video-generate)。
-   修复 **空白 Profile 默认**：视频默认模型为空白时按未设置处理，回落默认选模，不再把空白值当模型 ID 提交。详见[视频生成与编辑](../capabilities/model-invocation/video.md)。

##### 配置与工具

-   变更 **更新源跟随 npm 配置**：版本检查与手动恢复命令改用 npm 配置的 registry（`npm_config_registry`、个人级或全局 npmrc，未配置用官方源）。二进制发现仍走 CDN，未命中回退官方 npm。详见[配置与工具 · bl update](../capabilities/platform-management/config.md#bl-update)。
-   变更 **撤回确认**：撤回仅由官方 npm 版本表确认，镜像同步滞后不再触发降级；安装目标须同时在镜像与官方发布。详见[配置与工具 · bl update](../capabilities/platform-management/config.md#bl-update)。
-   变更 **官方不可达时的更新**：镜像发现新版但官方 npm 不可达时只提示、不自动安装，提示 details 带 `official_confirm_required: true`；`bl update` 不安装未确认目标（`status: unchanged`）。详见[配置与工具 · bl update](../capabilities/platform-management/config.md#bl-update)。
-   修复 **Windows 退出崩溃**：部分 Windows Node 版本（23–26；24.20 / 26.7 起已修复）在联网请求后退出可能触发 libuv 断言崩溃。现在退出前先收尾网络句柄。详见[安装与鉴权](../getting-started/installation.md)。

<a id="release-2-23-0"></a>

<a id="2-23-0"></a>

### 2.23.0

2026-12-15

##### 配置与工具

-   变更 **`--to` 版本固定（不兼容变更）**：`bl update --to <version>` 会持续固定所选版本，直到下次不带 `--to` 的更新，不再只生效一次。要恢复自动更新，运行不带 `--to` 的 `bl update`。详见[配置与工具 · bl update](../capabilities/platform-management/config.md#bl-update)。
-   变更 **CI 和脚本中的自动更新（不兼容变更）**：普通命令在 CI、管道和 Agent 等非交互运行中不再静默升级，保留已安装版本并仅提示。需要升级时显式运行 `bl update`。详见[配置与工具 · bl update](../capabilities/platform-management/config.md#bl-update)。
-   变更 **更新结果校验**：`bl update` 成功退出也可能已回滚，请检查 JSON 的 `status`：`restored` 表示已恢复旧版本（版本见 `version`），`unchanged` 表示未更新（原因见 `reason`）。详见[配置与工具 · bl update](../capabilities/platform-management/config.md#bl-update)。
-   变更 **撤回版本与降级**：不带 `--to` 时，`bl update` 会把已撤回的版本替换为仍在发布的最新正式版；已安装的更新版本仍保留（`status: unchanged`，`reason: ahead`）。详见[配置与工具 · bl update](../capabilities/platform-management/config.md#bl-update)。
-   变更 **npm 安装来源**：npm 更新现在使用当前配置的 npm registry，不再强制官方 registry。详见[配置与工具 · bl update](../capabilities/platform-management/config.md#bl-update)。
-   修复 **Windows 更新**：PowerShell（`.ps1`）入口现在通过 PowerShell 启动，更新失败时会恢复全部已发布的二进制文件。详见[配置与工具 · bl update](../capabilities/platform-management/config.md#bl-update)。

##### 模型微调

-   新增 **Qwen-Audio-TTS 训练**：`bl finetune audio create` 支持 `qwen-audio-3.0-tts-flash` 全参数 sft。数据集通过 `oss://bucket/key` 挂载或文件 ID 提供；`--validations` 仅支持 OSS 挂载且最多 100 条，下发为 `evaluation_datasets`；`--lm-epoch`（5–15）是唯一超参数；`--dry-run` 会估算训练费用。详见[模型微调 · bl finetune audio create](../capabilities/training-deployment/finetune.md#bl-finetune-audio-create)。

##### 数据集管理

-   新增 **TTS 数据集校验**：`bl dataset validate` 新增 `tts-eval` Schema，并增强 `tts`：从 WAV 文件头估算时长、检查说话人一致性、对短于 1 秒的片段给出警告，以及按说话人校验 30 分钟最低时长（qwen-audio-tts 报错，其他模型警告）。详见[数据集管理 · bl dataset validate](../capabilities/training-deployment/dataset.md#bl-dataset-validate)。

##### 鉴权

-   新增 **模型 Key 与业务空间地址自动获取**：保存控制台登录后，首次 `bl` 模型命令会自动创建一个普通 API Key 并存入 Profile，并为 HappyWan、Prime 等模型解析业务空间地址。显式传入 `--api-key`、`--base-url` 或凭据参数时不会自动创建。详见[安装与鉴权 · 控制台登录](../getting-started/installation.md#console-login-authorize)。
-   变更 **控制台登录创建 Key 的时机**：`bl auth login --console` 不再在登录时创建 API Key，改为首次模型命令时创建。需要立即拿到 Key 的脚本，请先运行一次模型命令，或用 `bl auth login --api-key` 导入。详见[配置与工具 · bl auth login](../capabilities/platform-management/config.md#bl-auth-login)。
-   修复 **控制台会话续期**：续期绑定已确认的 Profile，切换 Profile 或登出后的延迟续期不再把凭证写回错误 Profile，并保留地域路由。详见[配置与工具](../capabilities/platform-management/config.md)。
-   修复 **V4 API Key 脱敏**：调试日志与个人记忆插件不再完整泄露 V4 格式 API Key，改为整段脱敏。详见[配置与工具](../capabilities/platform-management/config.md)。

##### 文本对话与全模态

-   修复 **`--batch` 地址优先级**：`bl text chat --batch` 优先于 `DASHSCOPE_BASE_URL` 和 Profile 中的地址，路由到 Batch 主机；显式 `--base-url` 仍然优先。国际站、Token Plan 与实时 Endpoint 仍被拒绝。详见[文本对话与全模态 · bl text chat](../capabilities/model-invocation/text-chat.md#bl-text-chat)。

<a id="release-2-22-0"></a>

<a id="2-22-0"></a>

### 2.22.0

2026-12-11

##### Memory

-   新增 **记忆库、抽取规则与实体查询**：使用 `bl memory library` 管理记忆库，使用 `library get --statistics` 查看库内资源数量。`bl memory rule` 支持管理抽取规则，删除时须同时提供 `--library-id` 和 `--project-id`。删除记忆库请使用百炼控制台。使用 `bl memory entity list` 和 `bl memory entity get` 查询用户实体。详见[记忆库与规则管理](../capabilities/agent-infrastructure/memory.md#memory-management)和[记忆实体查询](../capabilities/agent-infrastructure/memory.md#memory-entities)。
-   新增 **导入本地记忆**：`bl memory sync` 必须指定 `--user-id`，并通过 `--file` 或 `--dir` 选择一个来源。`--dry-run` 可预览写入内容和提交次数，不会写入记忆库。默认直接保存正文，加 `--extract` 则抽取事实。每次实际执行都会重新提交所选来源的导入内容。详见 [bl memory sync](../capabilities/agent-infrastructure/memory.md#bl-memory-sync)。
-   修复 **记忆检索参数**：`--top-k` 仅接受 1 到 100 的整数，`--plan-version` 的 `pro` 和 `lite` 不区分大小写。详见 [bl memory search](../capabilities/agent-infrastructure/memory.md#bl-memory-search)。

##### 知识库

-   变更 **服务配置与状态筛选**：创建、更新和查询服务时，六个 `enable_*` 配置项统一使用 JSON 布尔值。CLI 仍兼容配置文件中的旧字符串 `"true"` 和 `"false"`，读取历史配置时也会将其转为布尔值。`service list --status` 只接受 `draft`、`deployed` 或 `edited`。若旧脚本使用 `--status deleted` 验证删除，请改为在原场景和业务空间按 `--agent-id` 查询，并确认查询成功且结果为空。详见 [Agent 配置中的布尔开关](../capabilities/agent-infrastructure/rag.md#knowledge-service-config)和 [bl knowledge service list](../capabilities/agent-infrastructure/rag.md#bl-knowledge-service-list)。

##### 鉴权

-   修复 **取消无浏览器 OAuth 登录**：在类 Unix 系统上执行 `bl auth login --oauth --no-browser` 时，可在隐藏输入的回调 URL 提示处按 `Ctrl+Z` 取消登录并恢复终端。详见[无法打开浏览器时登录](../getting-started/installation.md#oauth-no-browser)。

<a id="release-2-21-0"></a>

<a id="2-21-0"></a>

### 2.21.0

2026-12-09

##### 视频生成与编辑

-   变更 **视频默认模型（不兼容变更）**：`bl video generate` 和 `bl video ref` 的文生视频、按帧生视频和参考生视频默认使用 HappyWan（`happywan`）。旧版 DashScope 公共域名不支持 HappyWan，CLI 会在上传或提交前报用法错误；请用 `--base-url` 指定与 API Key 地域一致的新业务空间域名，北京地域未配置 base URL 时可设置 `BAILIAN_WORKSPACE_ID`。 详见[视频生成与编辑 · bl video generate](../capabilities/model-invocation/video.md#bl-video-generate)。
-   变更 **异步任务与旧脚本兼容**：使用 HappyWan 或 Prime 执行 `--async` 时，CLI 随任务 ID 返回 `base_url` 和 `config`，查询或下载时分别传给 `--base-url` 和 `--config`。旧脚本可通过 `--model wan3.0-video` 或在 Profile 中指定该模型继续使用万相 3.0；Token Plan 沿用原选模规则，未指定模型且使用万相专属参数时仍选万相 3.0。省略 `--duration` 时使用模型 API 默认值（HappyWan 为智能时长），不再固定 5 秒；HappyWan 的 `--duration` 必须是整数 `-1` 或 `2–45`。 详见[视频生成与编辑 · bl video task get](../capabilities/model-invocation/video.md#bl-video-task-get)。
-   修复 **视频配置**：`--last-frame` 使用 Profile 的图生视频默认模型；`--duration` 帮助说明省略时由模型 API 决定默认值；配置页用占位文字显示默认值，保存时保留未设置字段的空值。 详见[视频生成与编辑](../capabilities/model-invocation/video.md)。
-   修复 **视频 dry-run 与编辑入口**：`video generate` / `ref` / `edit` 的 `--dry-run` 不再上传本地素材；Data URI 输入会脱敏，Token Plan 本地图片预览为脱敏 Data URI（与真实内联发送一致）；多余的 `--image-voice` / `--video-voice` 会报用法错误，不再静默丢弃。`video edit` 接受 `happyhorse-1.0-video-edit` 与 `wan2.7-videoedit`，并拒绝 HappyWan 等生成类模型；Token Plan 允许显式 `--model happywan`，仍拒绝 HappyWan Prime 与旧版 DashScope 公共域名；`happywan-prime-us` 等地区型号复用 HappyWan 的时长校验与 `reference_audio` 组装；旧模型仍会省略 `--duration 0`，不会发送 `duration: 0`。 详见[视频生成与编辑 · bl video edit](../capabilities/model-invocation/video.md#bl-video-edit)。

<a id="release-2-20-0"></a>

<a id="2-20-0"></a>

### 2.20.0

2026-12-08

##### Managed Agent

-   新增 **`bl managed-agent usage`**：使用 `bl managed-agent usage summary` 查询工作空间、Agent 或会话的用量汇总，使用 `bl managed-agent usage trend` 查询工作空间或 Agent 的用量趋势。文本输出使用表格，JSON 输出包含完整结果。 详见[Managed Agent · bl managed-agent usage summary](../capabilities/agent-infrastructure/managed-agent.md#bl-managed-agent-usage-summary)。
-   新增 **`bl managed-agent agent create --knowledge-application-id`**：绑定已发布的知识检索服务，也可以在 `agents.yaml` 中通过 `agents.<key>.knowledge_application_id` 配置。 详见[Managed Agent · bl managed-agent agent create](../capabilities/agent-infrastructure/managed-agent.md#bl-managed-agent-agent-create)。
-   新增 **Session 资源挂载**：使用 `bl managed-agent session create` 或 `bl managed-agent session run` 的 `--resource` 挂载百炼记忆库，也可以在 `agents.yaml` 中配置 Agent 的默认资源。 详见[Managed Agent · bl managed-agent session create](../capabilities/agent-infrastructure/managed-agent.md#bl-managed-agent-session-create)。

<a id="release-2-19-0"></a>

<a id="2-19-0"></a>

### 2.19.0

2026-12-07

##### 配置与工具

-   变更 **AEM 命令埋点**：将通过 Console 或 OAuth 验证的主账号 ID 写入 `uid`，用于跨设备统计账号 UV。原安装 UUID 改为写入 `device_id`。

<a id="release-2-18-2"></a>

<a id="2-18-2"></a>

### 2.18.2

2026-12-04

-   新增 **`bl finetune mtu`**：端到端管理预付费模型训练单元（MTU）。`bl finetune mtu specs` 查询可购规格的容量、库存、支持模型与适配情况；`bl finetune mtu instances list` / `get` 查看持有实例与消耗，`bl finetune mtu usage records` / `total` / `summary` 按规格或实例汇报用量。`bl finetune mtu instances purchase` / `scale` / `renew` / `unsubscribe` 会产生真实计费订单——每个命令先输出计划并要求 `--yes` 确认（`--dry-run` 可只预览不下单）；`purchase --follow` 会轮询订单直至生效。详见[模型微调 · bl finetune mtu](../capabilities/training-deployment/finetune.md#bl-finetune-mtu)。

<a id="release-2-18-1"></a>

<a id="2-18-1"></a>

### 2.18.1

2026-12-04

-   修复 **`bl usage freetier --all`**：启用自动停止且未指定 `--model` 时，仅针对有有效免费额度的模型，批量操作不再因无免费额度模型提前中断。
-   修复 **ParseX 帮助**：说明中不再提及预发业务空间域名，与公开 API 面一致。

<a id="release-2-18-0"></a>

<a id="2-18-0"></a>

### 2.18.0

2026-12-03

-   新增 **`bl embedding create`**：创建文本或多模态向量（`--text` / `--image` / `--video`）。纯文本默认 `text-embedding-v4`，含媒体时默认 `qwen3-vl-embedding`；多模态融合用 `--fuse`，完整向量用 `--out` / `--output json`。
-   新增 **`bl rerank`**：对候选文档做文本或多模态重排序（默认 `qwen3-rerank`；另支持 `gte-rerank-v2`、`qwen3.7-text-rerank`、`qwen3-vl-rerank`）。文档可通过可重复的 `--document` 或 `--documents-file` 传入。
-   新增 **`bl text chat` 内置工具**：`--builtin-tool` 启用 Responses 工具（`web_search`、`web_extractor`、`code_interpreter`、`web_search_image`、`image_search`）；Chat 侧映射 `web_search` 与 `code_interpreter`。Responses 专用 `--image` 会把 `input_image` 挂到最后一条用户消息。
-   新增 **`bl vision describe` OCR 任务**：`--ocr-task` 切换到 DashScope 原生 OCR 接口，支持内置任务（`advanced_recognition`、`key_information_extraction`、`table_parsing`、`document_parsing`、`formula_recognition`、`text_recognition`、`multi_lan`）。OCR 默认模型为 `qwen-vl-ocr`；不带 `--ocr-task` 的普通描述行为不变。
-   变更 **鉴权推荐**：欢迎横幅、恢复提示、配置 UI 与文档优先推荐 `bl auth login --oauth`。缺少模型 API Key 时仍引导 `--api-key` / `DASHSCOPE_API_KEY`（OAuth 不会发放推理密钥）；控制台浏览器登录保留为兼容备选。
-   变更 **`BAILIAN_PRE` 预发路由**：设置 `BAILIAN_PRE=1` 时，CLI 将已知的 DashScope、batch DashScope 与工作空间 MaaS 主机改写为预发对应域名，入口不再拦截命令；预发后端未就绪时按普通请求错误暴露。例外：`finetune rl` / `opd` 在 `BAILIAN_PRE` 下仍走沙箱 SDK 自带的线上管理面网关。

<a id="release-2-17-0"></a>

<a id="2-17-0"></a>

### 2.17.0

2026-12-03

-   新增 **模型评测**：新增 `bl eval` 命令，覆盖评测对象、基线、评测维度、任务、基线任务、报告、用例、标注、分桶和排行榜。
-   新增 **评测数据集**：新增按 schema 的本地校验，以及 `bl dataset create` / `bl dataset publish` 生命周期命令；扩展数据集组筛选和版本状态轮询，支持完整评测工作流。
-   修复 **评测任务安全**：校验合并后的配置与基线选择，按场景应用默认并发，并跨全部分页查找评测对象。
-   修复 **异步操作**：在途请求现在受超时与中断控制；失败或过期任务不再误报成功。
-   修复 **评测数据集处理**：修复空行附近的采样校验，检查未采样记录的媒体引用，按目录匹配媒体路径，并避免同步将大型上传文件读入内存。

<a id="release-2-16-0"></a>

<a id="2-16-0"></a>

### 2.16.0

2026-12-02

##### 配置与工具

-   新增 **阿里云 OAuth 登录**：`bl auth login --oauth` 使用阿里云账号登录（默认中国站；国际站使用 `--console-site international`），控制台会话与 OpenAPI 凭证自动续期。OAuth 凭证与 API Key、控制台、AK/SK 凭证可共存。`--no-browser` 打印授权地址，在其他设备授权后粘贴完整回调 URL 即可完成登录，不监听本地端口。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。
-   变更 **`bl auth generate-access-token`**：AK/SK 参数改为可选，命令复用已保存的 OpenAPI 凭证（含 OAuth 托管会话）；仅在未保存凭证时才需要 `--access-key-id` / `--access-key-secret`。 详见[配置与工具 · bl auth generate-access-token](../capabilities/platform-management/config.md#bl-auth-generate-access-token)。
-   变更 **`bl auth status`**：展示阿里云 OAuth 会话与 OAuth 托管的控制台/OpenAPI 凭证。 详见[配置与工具 · bl auth status](../capabilities/platform-management/config.md#bl-auth-status)。

##### 用量与配额

-   修复 **Token Plan 国际站路由**：`bl token-plan` 命令识别国际站 Model Studio Endpoint（`modelstudio.ap-southeast-1.aliyuncs.com`），正确路由到国际站 OpenAPI 主机，不再因地域预设误判。 详见[用量与配额](../capabilities/platform-management/usage-quota.md)。

<a id="release-2-15-1"></a>

<a id="2-15-1"></a>

### 2.15.1

2026-12-02

##### 模型部署

-   新增 **`bl deploy price`**：新增控制台专属部署询价命令，覆盖六种计费方案——`lora` / `cu` / `ptu` 按目录单价、`tpm-mu` / `mu` 按预付费或后付费订单询价、`ptu-v2` 按控制台预置吞吐订单询价（kTPM ×1000，含预付费按天与 8 小时时段）。参数与控制台创建页表单对齐，出价、配额约束与错误门控均与控制台一致。 详见[模型部署 · bl deploy price](../capabilities/training-deployment/deploy.md#bl-deploy-price)。

##### 模型微调

-   新增 **训练单元（MTU）计费**：`bl finetune price --mtu-spec-code` 改为按训练单元后付费询价（`--unit-count`、`--duration-hours`，单价为每单元每小时）；此模式下不再需要 `--datasets`。 详见[模型微调 · bl finetune price](../capabilities/training-deployment/finetune.md#bl-finetune-price)。
-   新增 **视觉与混训估价参数**：`bl finetune price` 新增 `--max-pixels`、`--max-steps`、`--max-token-length` 与 `--mixed-strategy code:ratio,...`，使估价与计划创建任务参数一致。图片模型（wan2.7-image\*）与训练轮数无关；服务端无法预估某配置时，费用字段省略，以实际账单为准。 详见[模型微调 · bl finetune price](../capabilities/training-deployment/finetune.md#bl-finetune-price)。
-   变更 **精调费用兜底价**：模型目录缺少 ft 价格时（如 CosyVoice），`bl finetune fee` / `get` / `watch` 回退到控制台单价计算，不再直接省略费用。 详见[模型微调 · bl finetune get](../capabilities/training-deployment/finetune.md#bl-finetune-get)。
-   变更 **MTU 计费任务**：`bl finetune watch` / `get` 对 MTU 计费任务不再按 Token 估算费用（其费用按训练单元计）。 详见[模型微调 · bl finetune watch](../capabilities/training-deployment/finetune.md#bl-finetune-watch)。

<a id="release-2-15-0"></a>

<a id="2-15-0"></a>

### 2.15.0

2026-12-01

##### Connector

-   新增 **连接器工具**：`bl connector tools --query` 查找工作空间中的连接器工具和已授权实例；`bl connector schema` 查看所选工具的入参，`bl connector call` 在所选实例上执行工具。 详见[Connector](../capabilities/agent-infrastructure/connector.md)。

<a id="release-2-14-1"></a>

<a id="2-14-1"></a>

### 2.14.1

2026-12-01

##### 模型微调

-   新增 **超参来源**：`bl finetune <modality> create` 输出新增 `parameter_sources`，逐个超参标明取值来源：显式指定、参数配置默认值或推荐值、训练选项默认值、训练 Profile 默认值。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   新增 **估价参数**：`bl finetune price` 新增 `--batch-size` 与 `--max-length`，使估价与计划创建任务参数一致；结果新增估价所用的 `hyper_parameters`。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   变更 **`batch_size` 校验**：参数配置声明为整数输入时，`bl finetune text create` 会拒绝不是正的 2 的幂的 `batch_size`。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   变更 **RL `max_prompt_length`**：`bl finetune rl run` 在合并 YAML 与 `--hp` 后校验 `max_prompt_length >= max_length` 并拒绝；`--dry-run` 同样生效。 详见[模型微调](../capabilities/training-deployment/finetune.md)。

##### 数据集管理

-   变更 **数据集上传上限**：文本、CPT、decision、TTS 微调数据集上限改为 300 MB（原 200 MB）；图像、视频 ZIP 改为 1 GB（原 2 GB）。未传 `--schema` 时，从 ZIP 内第一条 `data.jsonl` 记录识别内容；识别失败时请传 `--schema image|video`。适用于 `bl dataset upload` 与 `bl dataset validate`。 详见[数据集管理](../capabilities/training-deployment/dataset.md)。
-   修复 **数据集上传报错**：服务端返回 `failed_uploads` 时，`bl dataset upload` 会报出被拒文件、服务端错误码与被拒数量；未返回文件 ID 时列出响应字段结构。超限报错给出精确的文件大小与上限；不支持的格式会带出文件名。 详见[数据集管理](../capabilities/training-deployment/dataset.md)。

##### 配置与工具

-   变更 **工作空间提示**：`--workspace-id` 未匹配到可访问工作空间时，错误提示会列出请求的 ID、命中数量及最多 10 个可访问的工作空间 ID。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="release-2-14-0"></a>

<a id="2-14-0"></a>

### 2.14.0

2026-11-27

##### MCP & Skill

-   新增 新增 `bl mcp get` 查看 MCP 服务详情；自定义服务支持增删改，官方及自定义服务支持批量启停，`bl mcp tool search/list/call` 可通过 OpenAPI 管理工具。 详见[MCP & Skill · bl mcp get](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-get)。
-   新增 新增 `bl skill search` 搜索官方和工作空间私有 Skill，支持选择 Agent 和安装范围；云端 Skill 支持固定版本、预览更新差异和离线移除。 详见[MCP & Skill · bl skill search](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-search)。
-   变更 变更 `bl mcp list` 改用普通百炼 API Key，结果包含本地 Agent 注册信息。**（不兼容变更，需调整现有用法）** 详见[MCP & Skill · bl mcp list](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-list)。
-   变更 变更 `bl skill list` / `bl skill update` 默认使用云端目录；原有 OSS 脚本改用 `bl skill list --source oss` / `bl skill update --all`。**（不兼容变更，需调整现有用法）** 详见[MCP & Skill · bl skill list](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-list)。
-   变更 变更 `bl mcp connect` / `bl skill add` 默认自动开通未启用的 MCP 服务，可能产生费用；可用 `--dry-run` 预览，或用 `--and-activate=false` / `--with-mcp false` 跳过。 详见[MCP & Skill · bl mcp connect](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-connect)。
-   修复 修复 `bl mcp tools` 读取后续分页，工具较多时也能列出完整清单。 详见[MCP & Skill · bl mcp tools](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-tools)。

<a id="release-2-13-0"></a>

<a id="2-13-0"></a>

### 2.13.0

2026-11-27

##### 模型微调

-   新增 新增 `bl finetune preset-datasets`，查询指定基础模型和训练类型可混入的预置数据集；结果保留服务端字段，空结果也算成功。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   新增 `bl finetune text create` 新增 `--augmentation-types` 和 `--augmentation-ratio`（0.0～2.0，需同时提供），传入即开启数据增强。 详见[模型微调 · bl finetune text create](../capabilities/training-deployment/finetune.md#bl-finetune-text-create)。
-   新增 `bl finetune text create` 的 `--datasets` / `--validations` 支持 `oss://` 条目，由服务端原地读取；`--oss-region` 指定地域（默认 `cn-beijing`）。 详见[模型微调 · bl finetune text create](../capabilities/training-deployment/finetune.md#bl-finetune-text-create)。
-   变更 变更 `bl finetune train-options` 未知模型（不兼容变更，需调整现有用法）：目录中找不到且无动态选项的模型，现在以用法错误退出码 2 结束，不再返回 `training_options: null`。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   变更 变更 `bl finetune train-options` 结果新增 `status`，说明 `training_options` 为 null 的原因：`configured` / `not_configured` / `unverified`。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   修复 修复 `bl finetune text create` 未指定 `n_epochs`、`batch_size` 或 `max_length` 时按模型默认值补齐。 详见[模型微调 · bl finetune text create](../capabilities/training-deployment/finetune.md#bl-finetune-text-create)。

##### 配置与工具

-   新增 新增 `bl auth login --open-api` 引导：未提供 AccessKey 时打开控制台配置页（`--no-browser` 只打印地址）并给出后续命令；`bl auth status` 也会指向同一入口。 详见[配置与工具 · bl auth login](../capabilities/platform-management/config.md#bl-auth-login)。
-   修复 修复进程退出前完整刷写 stdout/stderr，管道或重定向读取较慢时不再截断输出。 详见[配置与工具 · 输出与诊断](../capabilities/platform-management/config.md#%E8%BE%93%E5%87%BA%E4%B8%8E%E8%AF%8A%E6%96%AD)。
-   修复 修复 `bl auth login --open-api` 生成的后续命令保留 `--console-site` 和 `--config`；浏览器打开过慢时报告未确认，不再误报失败。 详见[配置与工具 · bl auth login](../capabilities/platform-management/config.md#bl-auth-login)。

<a id="release-2-12-0"></a>

<a id="2-12-0"></a>

### 2.12.0

2026-11-25

##### 视频生成与编辑

-   新增 新增 `bl video retalk`：根据驱动音频生成人像口型视频（固定模型 `videoretalk`，仅北京）。需提供 `--video` 与 `--audio`（URL 或本地路径）；多人视频可选 `--ref-image` / `--face-threshold`；音频长于视频时可使用 `--video-extension`。 详见[视频生成与编辑](../capabilities/model-invocation/video.md#bl-video-retalk)。
-   新增 新增 `bl video style`：按 8 种预设风格转换视频（固定模型 `video-style-transform`，仅北京），通过 `--style` `0`–`7` 指定；输入为公网视频 URL；可选 `--fps`、`--animate-emotion`、`--min-len`、`--super-resolution`。基于提示词的编辑仍使用 `bl video edit`。 详见[视频生成与编辑](../capabilities/model-invocation/video.md#bl-video-style)。

##### 语音合成与识别

-   变更 默认 TTS 模型改为 `qwen-audio-3.1-tts-flash`（原 `cosyvoice-v3-flash`）。`bl speech synthesize` 与 Profile `default_speech_model` 未指定时使用新默认；音色 ID 仍与模型绑定，CosyVoice 音色需显式指定 `--model cosyvoice-v3-flash`。 详见[语音合成与识别 · bl speech synthesize](../capabilities/model-invocation/speech.md#bl-speech-synthesize)。

<a id="release-2-11-2"></a>

<a id="2-11-2"></a>

### 2.11.2

2026-11-24

##### 模型微调

-   新增 新增决策模型精调流水线：`bl dataset generate` 依据 `workload.json` 业务配置生成带标注的决策训练样本；`bl dataset split` 将已标注 JSONL 切分为训练集与评估集；`bl finetune decision create` 提交决策模型精调（LoRA / efficient\_sft）；`bl dataset validate` 支持决策样本格式校验。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   新增 新增 `bl finetune train-options`，从控制台查询模型的动态训练选项，包括选项定义、默认值和合法组合。`training_options: null` 表示模型无需训练选项；`--training-type` 默认 `sft`。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   新增 `bl finetune text create` 新增 `--modality` 和 `--reasoning-mode`，适用于配置了动态训练选项的模型。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   新增 `bl finetune params` 和 `bl finetune text create` 新增精调参数预检：控制台登录态可用时自动补齐训练选项默认值，并在提交前拦截非法取值或组合；无登录态时降级为警告并原样透传服务端。`bl finetune params` 的 JSON 输出新增 `precheck` 字段，用于说明预检是否执行。 详见[模型微调 · bl finetune params](../capabilities/training-deployment/finetune.md#bl-finetune-params)。

<a id="release-2-11-1"></a>

<a id="2-11-1"></a>

### 2.11.1

2026-11-24

##### 配置与工具

-   修复 修复符号链接下载目标：文件下载会穿过符号链接写入真实文件，并保留链接本身，不再把链接替换为普通文件。 详见[配置与工具 · 通用工具](../capabilities/platform-management/config.md#%E9%80%9A%E7%94%A8%E5%B7%A5%E5%85%B7)。

##### 语音合成与识别

-   修复 修复 `bl speech generate` 下载失败恢复：音频已生成但落盘失败时，错误提示会带上可重新下载的地址，无需重新生成。 详见[语音合成与识别](../capabilities/model-invocation/speech.md)。

<a id="release-2-11-0"></a>

<a id="2-11-0"></a>

### 2.11.0

2026-11-24

##### 语音合成与识别

-   新增 新增 `bl speech voice` 命令组，管理自定义音色：`clone` 用参考音频克隆音色，`list` / `get` / `update` / `delete` / `preview` 管理已注册音色。CosyVoice / Qwen-Audio 音色通过 `bl speech synthesize` 使用，Omni 音色通过 `bl omni` 使用，后续 `--model` 须与克隆时的 `--target-model` 一致；Realtime 模型在创建时会被拒绝。Omni 音色仅支持 `clone` / `list` / `delete`。 详见[语音合成与识别](../capabilities/model-invocation/speech.md)。
-   新增 新增 `bl speech voice design`，用文字描述生成 CosyVoice / Qwen-Audio 音色并在本地保存一次性试听，不支持 Omni 目标。 详见[语音合成与识别](../capabilities/model-invocation/speech.md)。
-   新增 新增 `bl speech generate`，通过 `--text-prompt` 和可选的 `--audio` 参考音频（`@voice1`…`@voice3`）生成播客、对话类音频。参考音频仅支持 WAV / MP3 / OGG Opus，不接受系统音色或已克隆音色 ID；使用默认北京 MaaS 端点时需指定 Workspace ID。 详见[语音合成与识别](../capabilities/model-invocation/speech.md)。

##### 文本对话与全模态

-   新增 新增 Qwen-MT 翻译命令：`bl text translate` 使用 Qwen-MT（`qwen-mt-flash` / `plus` / `lite`）翻译文本，支持 `--term` 术语对和流式输出；`bl image translate` 翻译图片内文字并尽量保留排版（默认 `qwen-mt-image`，可选 `qwen-mt-image-2.0`）；`bl omni translate` 使用 `qwen-mt-uni` 翻译文档、图片或音频文件，支持术语表和敏感词等选项。图片和文件翻译支持等待完成或 `--async`。 详见[文本对话与全模态](../capabilities/model-invocation/text-chat.md)。

##### 配置与工具

-   新增 新增全局 `--biz-from <source>` 参数，全部命令支持。调用方（skill、agent、产品）可声明业务来源，便于按来源统计命令调用量（PV/UV）。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   修复 修复 CLI npm 更新：`bl update` 和自动更新改为从官方 npm registry 安装，与版本检测使用同一来源，避免已配置镜像同步滞后时误报更新成功。 详见[配置与工具 · bl update](../capabilities/platform-management/config.md#bl-update)。

<a id="release-2-10-5"></a>

<a id="2-10-5"></a>

### 2.10.5

2026-11-23

##### 模型部署

-   新增 新增 `bl deploy router` 命令组，管理后付费模型路由（`plan=mr`）：`versions` 列出可用版本、支持的策略与候选模型；`create` 通过 `--name`、`--route-version`、`--strategy`（`EFFECT_FIRST` / `COST_FIRST`）和 `--candidates` 创建，创建后立即 RUNNING；`list` / `get` 查询路由，`get` 校验 `plan=mr`；`update` 更新 RUNNING 路由的指定字段并保留未提供字段，`--candidates` 替换整个候选列表；`delete` 确认后永久删除，RUNNING 路由无需先停机。 详见[模型部署 · bl deploy router create](../capabilities/training-deployment/deploy.md#bl-deploy-router-create)。
-   新增 新增 `bl deploy capacity auto-renew enable` / `disable`，通过 `--cycle Day` 和 `--auto-renewal-duration` 开启或关闭单个预付费容量实例的自动续费；均为高风险计费操作，支持试运行预览与实例能力预检，8 小时闲时实例不支持。 详见[模型部署 · bl deploy capacity auto-renew enable](../capabilities/training-deployment/deploy.md#bl-deploy-capacity-auto-renew-enable)。
-   新增 新增 8 小时闲时容量：`bl deploy capacity create` 和 `bl deploy text create --plan ptu` 支持 `--pricing-cycle Hour --duration 8 --auto-renewal false`；PTU 还须指定 `--service-tier ptu_default`。售卖时段（UTC+8 22:00–24:00）与模型支持由服务端校验；闲时实例不可变配、续订、自动续费、释放或退订，到期自动失效。 详见[模型部署 · bl deploy capacity create](../capabilities/training-deployment/deploy.md#bl-deploy-capacity-create)。
-   变更 变更 PTU 思考输出容量：`bl deploy text create --thinking-output-tpm` 不再在本地对 PTU 拒绝，是否支持由模型决定并由服务端校验。 详见[模型部署 · bl deploy text create](../capabilities/training-deployment/deploy.md#bl-deploy-text-create)。
-   变更 变更部署删除：`bl deploy delete` 识别模型路由（`plan=mr`），允许 RUNNING 路由无需停机即可删除。 详见[模型部署 · bl deploy delete](../capabilities/training-deployment/deploy.md#bl-deploy-delete)。

<a id="release-2-10-4"></a>

<a id="2-10-4"></a>

### 2.10.4

2026-11-20

##### 模型微调

-   新增 新增 `bl finetune rl` 命令组，覆盖百炼强化学习训练的端到端链路：`authorize` 检查准入白名单、服务关联角色与业务开通状态，绝不自动创建角色，缺失时中止并给出双语手动授权指引；`run` 通过 flag 或 YAML 规格提交训练任务并打包 Rollout/Reward 函数代码，在托管 OS 沙箱 Python 运行时内执行（仅 macOS/Linux），创建任务消耗计费的 MTU 算力；`get` / `list` / `watch` / `logs` / `cancel` / `delete` 经共享 fine-tunes 后端管理任务。 详见[模型微调 · bl finetune rl run](../capabilities/training-deployment/finetune.md#bl-finetune-rl-run)。
-   新增 新增 `bl finetune opd` 命令组，使用平台登记的教师模型进行纯模型在线蒸馏：支持 `authorize` / `run` / `params` / `get` / `watch` / `logs` / `cancel` / `delete`，`run` 可用 `--dry-run` 预览任务规格，`params` 查询学生基座模型支持的超参数。 详见[模型微调 · bl finetune opd run](../capabilities/training-deployment/finetune.md#bl-finetune-opd-run)。
-   新增 新增 `bl finetune runtime prepare` / `doctor` / `clean` 命令，管理 RL/OPD 沙箱运行时：`prepare` 按多源清单下载固定版本 CPython + dashscope 运行时并逐源 SHA256 校验；`doctor` 验证沙箱隔离并探测宿主出站网络可达性；`clean` 回收孤儿任务目录与旧版本运行时。 详见[模型微调 · bl finetune runtime prepare](../capabilities/training-deployment/finetune.md#bl-finetune-runtime-prepare)。
-   新增 新增沙箱网络拒绝提示：连接级网络拒绝（`EPERM` / `EACCES` / `ENETUNREACH` / `EHOSTUNREACH`）给出双语提示，说明执行环境可能阻断出站网络，并引导放行网络、改在普通终端执行或设置 `HTTPS_PROXY`。 详见[模型微调 · bl finetune rl run](../capabilities/training-deployment/finetune.md#bl-finetune-rl-run)。
-   变更 变更代理环境变量：大写变量未设置时，小写 `http_proxy` / `https_proxy` / `no_proxy` 作为兜底生效，大写仍优先。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="release-2-10-3"></a>

<a id="2-10-3"></a>

### 2.10.3

2026-11-18

##### 配置与工具

-   修复 修复 `bl workspace list` 现在返回全部可访问的业务空间，不再只返回网关默认的第一页（10 个）。遥测、告警、日志、数据集、文件与部署命令使用的控制台工作空间解析同样覆盖第一页之外的空间。 详见[配置与工具 · bl workspace list](../capabilities/platform-management/config.md#bl-workspace-list)。

<a id="release-2-10-2"></a>

<a id="2-10-2"></a>

### 2.10.2

2026-11-17

##### 监控、日志与告警

-   变更 变更 `bl monitor delivery enable` 与 `bl log audit/inference enable` 不再自动创建服务关联角色，改为检查角色状态，缺失时以双语指引中止并指向模型可观测文档，避免静默授予跨服务权限。 详见[监控、日志与告警 · bl monitor delivery enable](../capabilities/platform-management/monitor-log-alert.md#bl-monitor-delivery-enable)。

<a id="release-2-10-1"></a>

<a id="2-10-1"></a>

### 2.10.1

2026-11-13

##### 配置与工具

-   修复 **输出格式**：`--output` 仅接受 `text` 或 `json`，其他取值会在命令执行前报错。详见[配置与工具 · 输出与诊断](../capabilities/platform-management/config.md#%E8%BE%93%E5%87%BA%E4%B8%8E%E8%AF%8A%E6%96%AD)。
-   修复 **API Key 登录**：密钥校验现在遵循已配置的请求超时，不会再被固定的短时限提前中断；实际等待时间跟随配置的请求超时。

##### 用量与配额

-   修复 **免费额度试运行**：`bl usage free` 与 `bl usage freetier` 在尚未解析出模型列表时，试运行结果会明确标注范围为全部模型且尚未解析，避免被当成已确定的模型集合。详见[用量与配额 · 用量统计](../capabilities/platform-management/usage-quota.md#%E7%94%A8%E9%87%8F%E7%BB%9F%E8%AE%A1)。

<a id="release-2-10-0"></a>

<a id="2-10-0"></a>

### 2.10.0

2026-11-13

##### Flow Agent

-   新增 **命令组**：新增 `bl flow-agent`，通过控制台网关管理智能体与工作流。
-   新增 **智能体管理**：支持 create / get / update / publish / delete / copy / versions；`delete` 为高风险操作，需 `--yes`。详见[Flow Agent · bl flow-agent create](../capabilities/agent-infrastructure/flow-agent.md#bl-flow-agent-create)。
-   新增 **工作流画布**：支持 get / save / publish / export；`save` 整幅替换草稿并带乐观锁版本，`publish` 按控制台编辑器逻辑规范化触发器。详见[Flow Agent · bl flow-agent workflow get](../capabilities/agent-infrastructure/flow-agent.md#bl-flow-agent-workflow-get)。
-   新增 智能体配置更新先读取当前草稿，再合并 `--model` / `--instructions` / `--config-json` / `--config-file`。 详见[Flow Agent](../capabilities/agent-infrastructure/flow-agent.md)。
-   新增 `bl flow-agent list --type workflow` 按控制台排除法列出工作流。 详见[Flow Agent · bl flow-agent list](../capabilities/agent-infrastructure/flow-agent.md#bl-flow-agent-list)。
-   废弃 `bl app call` / `bl app list` 已废弃，将在后续版本移除。请改用 `bl flow-agent call` / `bl flow-agent list`。 详见[Flow Agent · bl flow-agent call](../capabilities/agent-infrastructure/flow-agent.md#bl-flow-agent-call)。

<a id="release-2-9-0"></a>

<a id="2-9-0"></a>

### 2.9.0

2026-11-12

##### Flow Agent

-   新增 新增应用控制面命令：通过控制台网关在命令行管理百炼应用。`bl app create` / `get` / `update` / `publish` / `delete` / `copy` / `versions` 管理智能体与工作流；`delete` 为高风险操作，需 `--yes`。`bl app workflow get` / `save` / `publish` / `export` 管理工作流画布。 详见[Flow Agent](../capabilities/agent-infrastructure/flow-agent.md)。
-   新增 新增 `bl app list --type workflow`，按控制台排除法列出工作流。 详见[Flow Agent](../capabilities/agent-infrastructure/flow-agent.md)。

##### 文本对话与全模态

-   变更 `bl omni` 默认模型改为 `qwen3.8-omni-flash`（原 `qwen3.5-omni-plus`）。 详见[文本对话与全模态 · bl omni](../capabilities/model-invocation/text-chat.md#bl-omni)。

##### 用量与配额

-   修复 修复免费额度模型操作的确认闸门与错误处理；恢复操作保持在确认闸门之后。 详见[用量与配额 · 用量统计](../capabilities/platform-management/usage-quota.md#%E7%94%A8%E9%87%8F%E7%BB%9F%E8%AE%A1)。

##### 配置与工具

-   修复 修复 API Key 回退后保留显式 `--config` 配置 profile，并为命名 profile 追加 `--config` 提示。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。
-   维护 **遥测身份**：以持久化的匿名 uid 替代匿名 device\_id，采用原子发布（临时文件加改名），避免短写与陈旧锁竞争。

<a id="release-2-8-6"></a>

<a id="2-8-6"></a>

### 2.8.6

2026-11-12

##### 数据集管理

-   新增 新增 `bl dataset groups`，支持分页和名称筛选；新增 `bl dataset version`，通过 `--dataset-group-id` 列出组内版本，或通过 `--dataset-id` 查询单版本详情，可选 `--include-status` 补充状态。 详见[数据集管理 · bl dataset groups](../capabilities/training-deployment/dataset.md#bl-dataset-groups)。

##### 配置与工具

-   新增 新增 `bl file url --file-key`，将 Console 文件键解析为下载 URL，不自动下载文件。 详见[配置与工具 · 通用工具](../capabilities/platform-management/config.md#%E9%80%9A%E7%94%A8%E5%B7%A5%E5%85%B7)。
-   修复 修复 Console 响应处理：正确解析嵌套成功与失败响应，保留服务端错误消息、错误码及请求 ID，避免将有效工作空间列表误判为空。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   修复 修复工作空间参数校验：拒绝显式传入空白 `--workspace-id`，避免静默回退到其他已配置工作空间。 详见[配置与工具 · 配置管理](../capabilities/platform-management/config.md#%E9%85%8D%E7%BD%AE%E7%AE%A1%E7%90%86)。

##### 模型部署

-   新增 新增 `bl deploy instances`，支持分页、关键词和模型服务 ID 筛选。 详见[模型部署 · bl deploy instances](../capabilities/training-deployment/deploy.md#bl-deploy-instances)。

<a id="release-2-8-5"></a>

<a id="2-8-5"></a>

### 2.8.5

2026-11-10

##### 模型微调

-   修复 修复精调任务创建时上传前查询权威超参配置，只校验用户显式覆盖且有明确约束的参数；查询或校验失败时不上传数据、不提交任务，未指定参数不再由本地填充或裁剪。 详见[模型微调](../capabilities/training-deployment/finetune.md)。

##### 模型部署

-   修复 修复部署删除时显式部署计划优先于残留的 PTU 特征字段；无法可靠判断计划类型时拒绝提交删除请求。 详见[模型部署](../capabilities/training-deployment/deploy.md)。

##### 文本对话与全模态

-   修复 修复 `bl text chat` 支持 `--enable-thinking=false`，同时保持省略参数和裸参数的原有行为；关闭思考时不再发送 `thinking_budget`。 详见[文本对话与全模态 · bl text chat](../capabilities/model-invocation/text-chat.md#bl-text-chat)。

##### 配置与工具

-   修复 修复模型调用示例仅返回精确匹配型号的示例代码，不再回退到同系列其他型号。 详见[配置与工具](../capabilities/platform-management/config.md)。

##### 数据集管理

-   修复 修复数据集上传帮助中不受支持的 `evaluation` purpose 示例已删除，默认值仍为 `fine-tune`。 详见[数据集管理](../capabilities/training-deployment/dataset.md)。

<a id="release-2-8-4"></a>

<a id="2-8-4"></a>

### 2.8.4

2026-11-06

##### 模型微调

-   新增 新增 `bl finetune params`，查询基础模型的训练超参配置，支持 `--training-type`、`--param-type`、`--mtu-spec-code` 筛选及 `--modality` / `--reasoning-mode` 动态训练选项。 详见[模型微调 · bl finetune params](../capabilities/training-deployment/finetune.md#bl-finetune-params)。
-   新增 新增 `bl finetune metrics`，查询微调任务的训练指标，支持 `--page` / `--page-size` 显式分页。 详见[模型微调 · bl finetune metrics](../capabilities/training-deployment/finetune.md#bl-finetune-metrics)。

<a id="release-2-8-3"></a>

<a id="2-8-3"></a>

### 2.8.3

2026-11-06

##### 联网搜索

-   新增 `bl search web` 新增模型搜索模式（`--mode model`），并改为默认实现：通过 Chat Completions 的 `enable_search` 由模型联网作答；`--mode mcp` 仍调用 DashScope MCP WebSearch 服务。 详见[联网搜索 · bl search web](../capabilities/agent-infrastructure/web-search.md#bl-search-web)。

##### 文本对话与全模态

-   新增 `bl text chat` 新增 `--enable-search`，支持模型内置联网搜索；qwen3.8-max 默认开启，可用 `--enable-search false` 关闭。 详见[文本对话与全模态 · bl text chat](../capabilities/model-invocation/text-chat.md#bl-text-chat)。

##### 配置与工具

-   变更 Profile 可按搜索模式（`model` / `mcp`）声明凭证，切换搜索模式时自动选择对应 Profile 凭证。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。

<a id="release-2-8-2"></a>

<a id="2-8-2"></a>

### 2.8.2

2026-11-04

##### 配置与工具

维护 完善 CLI 使用统计。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="release-2-8-1"></a>

<a id="2-8-1"></a>

### 2.8.1

2026-11-04

##### 安装与鉴权

-   新增 新增 Linux ARM64 二进制安装包（glibc），支持独立安装和二进制更新。 详见[安装与鉴权 · 安装 CLI](../getting-started/installation.md#%E5%AE%89%E8%A3%85-cli)。

##### 图像生成与编辑

-   修复 修复异步并发图片生成和编辑任务未完整保留图片结果的问题，兼容不同任务使用不同响应格式的情况。 详见[图像生成与编辑](../capabilities/model-invocation/image.md)。

##### 文本对话与全模态

-   修复 修复 Chat Completions 提前断流被误判为成功的问题；结构化输出保留完整 `tool_calls` 并返回 `finish_reason`。 详见[文本对话与全模态](../capabilities/model-invocation/text-chat.md)。

##### 配置与工具

-   修复 避免待发送的遥测请求拖延 CLI 退出，并在遥测初始化失败时保留已排队事件。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="release-2-8-0"></a>

<a id="2-8-0"></a>

### 2.8.0

2026-11-03

##### 配置与工具

-   新增 支持通过 `aliyun bl` 调用，帮助、示例、操作指引和结构化命令适配对应入口。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   变更 JSON 模式返回完整业务结果，警告、诊断和错误以 JSONL 单独写入 stderr。 详见[配置与工具 · 输出与诊断](../capabilities/platform-management/config.md#%E8%BE%93%E5%87%BA%E4%B8%8E%E8%AF%8A%E6%96%AD)。
-   变更 quiet 模式只隐藏进度和过程提示，保留完整结果、警告及错误；支持 `DASHSCOPE_QUIET=1`。原先依赖 quiet 提取 ID、路径或回答的脚本，需改为读取 JSON 字段。 详见[配置与工具 · 输出与诊断](../capabilities/platform-management/config.md#%E8%BE%93%E5%87%BA%E4%B8%8E%E8%AF%8A%E6%96%AD)。
-   变更 模型推荐关闭思考模式，`--no-thinking` 保持兼容。 详见[配置与工具 · 通用工具](../capabilities/platform-management/config.md#%E9%80%9A%E7%94%A8%E5%B7%A5%E5%85%B7)。
-   变更 交互式登录、本地 UI、Pipeline 事件流和语音流式输出明确各自支持的格式：原生交互模式与 Pipeline JSONL 事件使用 text 输出，语音流式 JSON 输出需指定 `--out`。 详见[配置与工具 · 输出与诊断](../capabilities/platform-management/config.md#%E8%BE%93%E5%87%BA%E4%B8%8E%E8%AF%8A%E6%96%AD)。
-   修复 避免重复错误信息，完善模型推荐和精调费用查询的请求诊断。 详见[配置与工具 · 通用工具](../capabilities/platform-management/config.md#%E9%80%9A%E7%94%A8%E5%B7%A5%E5%85%B7)。

##### 安装与鉴权

-   新增 新增 AK/SK 鉴权：支持 `BAILIAN_ACCESS_KEY_ID`、`BAILIAN_ACCESS_KEY_SECRET` 和可选的 `BAILIAN_SECURITY_TOKEN`。控制台令牌缺失或过期时，可通过 AK/SK 自动获取。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。
-   变更 AK/SK 按“命令参数 → 百炼环境变量 → 百炼配置 → 阿里云环境变量”解析。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。
-   修复 使用缓存结果时仍能显示可升级通知。 详见[安装与鉴权 · 安装 CLI](../getting-started/installation.md#%E5%AE%89%E8%A3%85-cli)。

##### 模型导入

-   新增 新增 `bl cmodel base-models/import/get/list/watch/delete`，支持从 OSS 导入自定义模型、查询可导入基础模型、跟踪导入任务，以及查询或删除已导入模型。导入 API 当前仅在北京地域开放。 详见[模型导入 · bl cmodel base-models](../capabilities/training-deployment/cmodel.md#bl-cmodel-base-models)。

##### 语音合成与识别

-   修复 修复语音识别 JSON 输出未保留完整响应和转写结果的问题；空转写结果仍返回任务信息。 详见[语音合成与识别 · 语音识别](../capabilities/model-invocation/speech.md#%E8%AF%AD%E9%9F%B3%E8%AF%86%E5%88%AB)。

##### Managed Agent

-   修复 quiet 和 JSON 模式保留 Managed Agent SDK 警告。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。

<a id="release-2-7-2"></a>

<a id="2-7-2"></a>

### 2.7.2

2026-10-30

##### 图像生成与编辑

-   新增 `bl image generate`、`bl image edit`、`bl video generate`、`bl speech synthesize` 和 `bl speech recognize` 新增 `--model auto`，通过百炼自研 MCP 实现 AIGC 模型自动路由。 详见[图像生成与编辑 · bl image generate](../capabilities/model-invocation/image.md#bl-image-generate)。

##### MCP & Skill

-   变更 自研 SSE MCP 客户端替换为官方 MCP SDK。 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。

<a id="release-2-7-1"></a>

<a id="2-7-1"></a>

### 2.7.1

2026-10-29

##### 用量与配额

-   修复 `bl usage token-plan` 支持展示接口返回的全部配额窗口；JSON 输出新增 `hasQuotaData`，用于区分无配额数据与正常结果。 详见[用量与配额 · bl usage token-plan](../capabilities/platform-management/usage-quota.md#bl-usage-token-plan)。

<a id="release-2-7-0"></a>

<a id="2-7-0"></a>

### 2.7.0

2026-10-29

##### ParseX 文档解析

-   新增 新增 `bl parsex parse submit/result`，支持文档及音视频解析、结果查询和 Markdown 输出。 详见[ParseX 文档解析 · bl parsex parse submit](../capabilities/agent-infrastructure/parsex.md#bl-parsex-parse-submit)。
-   新增 新增 `bl parsex extract submit/result`，支持按 JSON Schema 从文档或已有解析结果中抽取字段，并返回原文引用。 详见[ParseX 文档解析 · bl parsex extract submit](../capabilities/agent-infrastructure/parsex.md#bl-parsex-extract-submit)。

##### 配置与工具

-   新增 `bl config show` 展示 API Key 与 Base URL 的生效来源，两者来自不同配置源时给出提示。 详见[配置与工具 · bl config show](../capabilities/platform-management/config.md#bl-config-show)。
-   修复 修复 `bl auth login` 在 MaaS Endpoint 上拒绝有效工作空间 API Key 的问题。 详见[配置与工具 · bl auth login](../capabilities/platform-management/config.md#bl-auth-login)。
-   修复 API Key 校验保留服务端及网络错误，不再把全部失败统一报告为 Key 无效。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。

<a id="release-2-6-2"></a>

<a id="2-6-2"></a>

### 2.6.2

2026-10-28

##### 监控、日志与告警

-   变更 `bl alert`、`bl monitor` 和 `bl log` 的业务结果统一默认 JSON，即使 Profile 配置为 text。依赖文本输出的脚本需显式传入 `--output text` 或设置 `DASHSCOPE_OUTPUT=text`。 详见[监控、日志与告警 · 日志](../capabilities/platform-management/monitor-log-alert.md#%E6%97%A5%E5%BF%97)。
-   修复 遥测命令根据选定空间自动解析控制台身份，预检、业务请求、异步轮询及后续请求使用同一身份，修复 `--workspace-id` 过滤失效及跨空间结果异常。 详见[监控、日志与告警](../capabilities/platform-management/monitor-log-alert.md)。
-   修复 审计日志规范化时间、模型、请求 ID、工作空间及用量字段，修复缺失字段、NaN 时间及异常计数展示，并拒绝空间不匹配的审计结果。 详见[监控、日志与告警 · 日志](../capabilities/platform-management/monitor-log-alert.md#%E6%97%A5%E5%BF%97)。
-   修复 `log audit count` 和 `log inference count` 使用对应列表接口的 `totalCount`，修复列表非空而计数为 0 的问题。 详见[监控、日志与告警 · 日志](../capabilities/platform-management/monitor-log-alert.md#%E6%97%A5%E5%BF%97)。
-   修复 推理计数保留多模型、多 API Key 过滤，去重后按单值组合查询并汇总；支持异步轮询，仅全部成功后输出。 详见[监控、日志与告警](../capabilities/platform-management/monitor-log-alert.md)。
-   修复 dry-run 展示工作空间身份解析计划和实际计数请求组合，不发送业务请求。 详见[监控、日志与告警](../capabilities/platform-management/monitor-log-alert.md)。

<a id="release-2-6-1"></a>

<a id="2-6-1"></a>

### 2.6.1

2026-10-28

##### 批量推理

-   新增 新增 `bl batch convert/create/list/get/cancel/download`，支持 CSV 转 JSONL、创建 Chat 或 Embedding 批量任务、跟踪进度、取消任务及下载结果和错误文件，可选导出 CSV。 详见[批量推理 · bl batch convert](../capabilities/model-invocation/batch.md#bl-batch-convert)。

##### 文本对话与全模态

-   新增 `bl text chat --batch` 支持单次非流式请求，与异步文件批量任务分开使用，支持 60–3600 秒请求超时。 详见[文本对话与全模态 · bl text chat](../capabilities/model-invocation/text-chat.md#bl-text-chat)。

##### 配置与工具

-   新增 `bl advisor recommend` 新增 `--top`、`--model`、`--no-agent`、`--trace`、`--think` 和 `--no-thinking`。 详见[配置与工具 · bl advisor recommend](../capabilities/platform-management/config.md#bl-advisor-recommend)。
-   变更 模型推荐升级意图分析、路由、候选召回、评分及排序流程；交互终端支持 Agent 澄清与多步骤推荐，推荐结果保留原有 JSON 主结构。 详见[配置与工具 · 输出与诊断](../capabilities/platform-management/config.md#%E8%BE%93%E5%87%BA%E4%B8%8E%E8%AF%8A%E6%96%AD)。
-   废弃 移除旧的推荐流程库接口（不兼容变更，需调整现有用法），包括 `getModels`、`recallCandidates`、`recallSemantic` 和 `rankModels`。库调用方需适配新的推荐引擎；旧类型通过 `LegacyIntentProfile`、`LegacyModelProfile` 和 `LegacyRecommendResult` 导出。 详见[配置与工具 · 通用工具](../capabilities/platform-management/config.md#%E9%80%9A%E7%94%A8%E5%B7%A5%E5%85%B7)。
-   修复 临时文件上传根据当前模型 Endpoint 选择上传服务，修复新加坡地域及 Prime 视频上传误用北京地址的问题；官方临时上传仅支持北京和新加坡，不支持的地域及 Token Plan 明确报错。 详见[配置与工具 · 通用工具](../capabilities/platform-management/config.md#%E9%80%9A%E7%94%A8%E5%B7%A5%E5%85%B7)。
-   修复 修复 Node.js 26 下 fetch 与 dispatcher 不兼容及代理初始化问题。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   修复 正确识别嵌套业务错误，保留非 JSON 错误正文及请求 ID，避免把错误响应当作成功结果。 详见[配置与工具 · 输出与诊断](../capabilities/platform-management/config.md#%E8%BE%93%E5%87%BA%E4%B8%8E%E8%AF%8A%E6%96%AD)。

<a id="release-2-6-0"></a>

<a id="2-6-0"></a>

### 2.6.0

2026-10-27

##### RAG

-   新增 新增 `bl knowledge init`，串联样例上传、建库、检索服务创建及首次检索验证，支持恢复和资源复用。 详见[RAG · bl knowledge init](../capabilities/agent-infrastructure/rag.md#bl-knowledge-init)。
-   新增 新增 `bl knowledge doc sync` 和 `bl knowledge doc import`，支持同步本地目录及导入已有文件。 详见[RAG · bl knowledge doc sync](../capabilities/agent-infrastructure/rag.md#bl-knowledge-doc-sync)。
-   新增 支持音视频知识库、解析配置、流式上传、纯图片检索及在线检索过滤配置。 详见[RAG · 知识库管理](../capabilities/agent-infrastructure/rag.md#%E7%9F%A5%E8%AF%86%E5%BA%93%E7%AE%A1%E7%90%86)。
-   新增 新增 `--introspect` 结构化命令说明和 `bailian-knowledge` Skill；Knowledge Studio CLI 同步提供对应能力。 详见[RAG · 知识库管理](../capabilities/agent-infrastructure/rag.md#%E7%9F%A5%E8%AF%86%E5%BA%93%E7%AE%A1%E7%90%86)。
-   变更 知识库问答的结构化输出区分最终答案、阶段、工具、来源和用量；quiet 模式只输出最终答案。 详见[RAG · 知识库管理](../capabilities/agent-infrastructure/rag.md#%E7%9F%A5%E8%AF%86%E5%BA%93%E7%AE%A1%E7%90%86)。
-   变更 建库提示补充计费说明、资源记录与清理指引。 详见[RAG](../capabilities/agent-infrastructure/rag.md)。
-   修复 拒绝知识库命令中的空白必填参数。 详见[RAG · 知识库管理](../capabilities/agent-infrastructure/rag.md#%E7%9F%A5%E8%AF%86%E5%BA%93%E7%AE%A1%E7%90%86)。
-   修复 切片批量删除失败时，明确报告已完成批次、结果未确认批次及未执行部分。 详见[RAG](../capabilities/agent-infrastructure/rag.md)。

<a id="release-2-5-1"></a>

<a id="2-5-1"></a>

### 2.5.1

2026-10-23

##### 安装与鉴权

-   新增 控制台登录支持 `--no-browser` 手动打开登录地址，以及 `--token-stdin` 从标准输入导入并校验控制台凭证。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。
-   新增 支持声明 Agent 来源、Skill 名称和版本；未声明来源记为未知。 详见[安装与鉴权](../getting-started/installation.md)。
-   修复 修复浏览器快速回调时的登录完成判定；未收到凭证时明确报告超时。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。

##### 配置与工具

-   修复 修复控制台凭证刷新的地域选择，刷新后验证请求成功再保存凭证。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。

<a id="release-2-5-0"></a>

<a id="2-5-0"></a>

### 2.5.0

2026-10-20

##### Memory

-   新增 `bl memory node show`：查看单个记忆节点详情 详见[Memory · bl memory node show](../capabilities/agent-infrastructure/memory.md#bl-memory-node-show)。
-   新增 `bl memory skill export`：导出技能记忆节点 详见[Memory · bl memory skill export](../capabilities/agent-infrastructure/memory.md#bl-memory-skill-export)。
-   新增 `bl memory profile list` / `show` / `update` / `delete`：列出、查看、更新和删除画像模板 详见[Memory · bl memory profile list](../capabilities/agent-infrastructure/memory.md#bl-memory-profile-list)。
-   新增 `bl memory search` 支持按多个记忆片段规则召回（`--project-ids`），并可通过 `--plan-version` 选择 pro 或 lite 策略；`bl memory add` 和 `bl memory update` 支持技能记忆元数据；`bl memory add` 支持仅抽取用户画像（`--extract-mode profile_only`）。 详见[Memory · bl memory search](../capabilities/agent-infrastructure/memory.md#bl-memory-search)。
-   变更 Memory 命令改用业务空间专属端点，需通过 `--workspace-id`、环境变量 `BAILIAN_WORKSPACE_ID` 或配置项 `workspace_id` 提供业务空间 ID。 详见[Memory](../capabilities/agent-infrastructure/memory.md)。
-   变更 支持记忆库参数的命令将 `--memory-library-id` 改为 `--library-id`。 详见[Memory · 记忆节点管理](../capabilities/agent-infrastructure/memory.md#%E8%AE%B0%E5%BF%86%E8%8A%82%E7%82%B9%E7%AE%A1%E7%90%86)。
-   变更 `bl memory update` 和 `bl memory delete` 移除 `--user-id`；删除记忆节点需传入 `--yes` 确认。 详见[Memory · bl memory update](../capabilities/agent-infrastructure/memory.md#bl-memory-update)。
-   变更 `bl memory add` 改为提交异步抽取任务，默认最多等待 120 秒，`--wait 0` 只提交不等待；JSON 输出需改为读取 `event_id` 和 `events`，提交回执不代表抽取完成。 详见[Memory · bl memory add](../capabilities/agent-infrastructure/memory.md#bl-memory-add)。
-   修复 `bl memory add` 的完成判定：空事件列表或缺少事件 ID 时不再误报完成，部分任务失败时返回非零退出码。 详见[Memory · bl memory add](../capabilities/agent-infrastructure/memory.md#bl-memory-add)。
-   新增 **个人记忆 Skill**：新增 `bailian-memory`，支持经授权的个人记忆、召回和画像流程。 详见[Memory](../capabilities/agent-infrastructure/memory.md)。
-   新增 **DeepSeek Harness 集成**：新增个人记忆插件，提供自动召回、异步整理和记住/遗忘工具；知识库插件适配 dsh 0.2.1 设置体系与隔离的管理凭据。 详见[Memory](../capabilities/agent-infrastructure/memory.md)和[RAG](../capabilities/agent-infrastructure/rag.md)。
-   变更 **统一发布**：CLI、Knowledge Studio CLI 和两个 dsh 插件共用版本与发布流程；dsh 知识库插件从独立 0.1.x 版本系列迁至 2.5.0。
-   废弃 **旧 Memory 库接口（不兼容变更）**：导出类型 `MemoryAddResponse` 替换为 `MemoryAddAsyncResponse`；库调用方需适配更新后的异步请求/响应契约。 详见[Memory](../capabilities/agent-infrastructure/memory.md)。
-   修复 **检索说明**：明确 `--min-score` 默认 0.3 且仅对 pro 生效，lite 不按该阈值过滤。 详见[Memory · bl memory search](../capabilities/agent-infrastructure/memory.md#bl-memory-search)。
-   安全 **Workspace 端点**：拒绝可能改变请求目标主机的 Workspace 标识，防止凭据被发送到非预期主机。 详见[Memory](../capabilities/agent-infrastructure/memory.md)。

##### RAG

-   废弃 **旧知识库检索（不兼容变更）**：移除 `bl knowledge retrieve`、`kscli retrieve` 和 `knowledgeRetrieve` 命令导出。迁移至 `bl knowledge search` 或 `kscli search`，使用检索服务的 `--agent-id`；旧的 index 参数不能直接照搬。 详见[RAG](../capabilities/agent-infrastructure/rag.md)。

<a id="release-2-4-0"></a>

<a id="2-4-0"></a>

### 2.4.0

2026-10-19

##### Managed Agent

-   新增 Managed Agent 新增 Memory Store、记忆内容和历史版本管理，并可将记忆挂载到 Session。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。
-   新增 新增工作空间级 Webhook 管理：创建、更新、启停、测试、重置签名密钥和查询投递事件。 详见[Managed Agent · Webhook](../capabilities/agent-infrastructure/managed-agent.md#webhook)。
-   新增 创建 Agent 时可通过 `--environment`、`--vault` 和 `--mcp` 绑定默认 Environment、Vault 及 MCP 市场服务。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。
-   新增 创建 Session、运行 Session 和创建 Deployment 时可重复传入 `--environment_variables KEY=VALUE`。 详见[Managed Agent · Deployment](../capabilities/agent-infrastructure/managed-agent.md#deployment)。

<a id="release-2-3-3"></a>

<a id="2-3-3"></a>

### 2.3.3

2026-10-19

##### 配置与工具

-   修复 修复二进制 CLI 的模型 API 请求失败问题，包括语音和视频生成。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   修复 修复核心 API 长请求在配置的 `--timeout` 前提前超时的问题；补充流式响应空闲保护，并在流结束时释放连接。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   修复 控制台登录后或执行 `bl auth status` 时，若未配置模型 API Key，会提示模型调用仍需配置 Key。 详见[配置与工具 · bl auth status](../capabilities/platform-management/config.md#bl-auth-status)。

##### 安装与鉴权

-   修复 修复 Windows 打开浏览器时控制台登录链接的查询参数丢失问题。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。

<a id="release-2-3-2"></a>

<a id="2-3-2"></a>

### 2.3.2

2026-10-16

##### 安装与鉴权

-   修复 `bl update` 在升级失败或无法获取最新版本时返回非零退出码，便于脚本和 Agent 识别失败。 详见[安装与鉴权 · 安装 CLI](../getting-started/installation.md#%E5%AE%89%E8%A3%85-cli)。

<a id="release-2-3-1"></a>

<a id="2-3-1"></a>

### 2.3.1

2026-10-16

##### 配置与工具

-   修复 设置超过 300 秒的请求超时后，不再被默认的响应头超时提前中断。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="release-2-3-0"></a>

<a id="2-3-0"></a>

### 2.3.0

2026-10-14

##### 配置与工具

-   新增 新增 Pi 支持：`bl config agent` 和 `bl mcp connect` / `bl mcp disconnect` 支持 `--agent pi`。 详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。
-   修复 支持在完整命令路径前使用全局参数，例如 `bl --config token-plan auth status`；命令专属参数和鉴权参数需放在路径后。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。
-   修复 帮助和版本查询会校验已传入的参数；未知参数、缺少参数值或参数值非法时返回用法错误退出码 2，解析错误提示跟随 Profile 语言。 详见[配置与工具 · 配置管理](../capabilities/platform-management/config.md#%E9%85%8D%E7%BD%AE%E7%AE%A1%E7%90%86)。
-   修复 本地文件上传到临时 OSS 时，`--timeout` 可设置传输超时。 详见[配置与工具 · 通用工具](../capabilities/platform-management/config.md#%E9%80%9A%E7%94%A8%E5%B7%A5%E5%85%B7)。

<a id="release-2-2-2"></a>

<a id="2-2-2"></a>

### 2.2.2

2026-10-14

##### 模型微调

-   新增 新增 `bl finetune compress templates/create/list/get/watch/logs/cancel/delete`，支持全参微调模型的量化压缩，包含 dry-run 预览、状态轮询、日志查询和安全删除确认。 详见[模型微调 · bl finetune compress templates](../capabilities/training-deployment/finetune.md#bl-finetune-compress-templates)。

##### 配置与工具

-   新增 `bl config agent` 与 `bl mcp connect` / `bl mcp disconnect` 新增支持 Pi，写入其原生配置并保留已有设置。 详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。
-   新增 全局参数既可放在命令之后，也可放在命令之前；两种写法都只对本次调用选择 Profile，不修改 `active_config`。 详见[配置与工具 · 配置管理](../capabilities/platform-management/config.md#%E9%85%8D%E7%BD%AE%E7%AE%A1%E7%90%86)。
-   变更 只接受命令已定义的参数；未知参数、缺少参数值或参数值非法时返回用法错误退出码 2。 详见[配置与工具 · 配置管理](../capabilities/platform-management/config.md#%E9%85%8D%E7%BD%AE%E7%AE%A1%E7%90%86)。
-   修复 本地文件上传到临时 OSS 时遵循 `--timeout`，不再固定为 120 秒。 详见[配置与工具 · 通用工具](../capabilities/platform-management/config.md#%E9%80%9A%E7%94%A8%E5%B7%A5%E5%85%B7)。

##### 决策模型

-   新增 新增 `bl decision`，通过工作空间专属 Endpoint 调用 TypeSafe System One，支持 `choice` / `noul` / `score` 校验、JSON 与文本输出、复用训练样本、北京/新加坡地域路由及 dry-run 预览。 详见[决策模型 · bl decision](../capabilities/model-invocation/decision.md#bl-decision)。
-   变更 **决策数据集校验**：与最新 API 对齐，`state` 可为字符串、对象或数组，`instructions` 改为可选，并按接口限制校验各类问题的 criteria。 详见[决策模型](../capabilities/model-invocation/decision.md)。

<a id="release-2-2-1"></a>

<a id="2-2-1"></a>

### 2.2.1

2026-10-12

##### 配置与工具

-   修复 `bl config agent --agent hermes` 改为写入 Hermes 实际读取的位置：`$HERMES_HOME/config.yaml`，或平台原生默认路径（Windows 为 `%LOCALAPPDATA%\hermes`，其他平台为 `~/.hermes`）。 详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。

<a id="release-2-2-0"></a>

<a id="2-2-0"></a>

### 2.2.0

2026-10-12

##### 用量与配额

-   变更 `bl usage token-plan` 只展示月度额度（使用百分比与重置时间），不再显示 5 小时和 1 周窗口。 详见[用量与配额 · bl usage token-plan](../capabilities/platform-management/usage-quota.md#bl-usage-token-plan)。

<a id="release-2-1-0"></a>

<a id="2-1-0"></a>

### 2.1.0

2026-09-28

##### 模型微调

新增 `bl finetune text create` 新增任务名、优先级、LoRA、评估、Checkpoint 保存、数据集切分与数据增强等高级参数；`bl finetune get` 返回更完整的任务元数据与超参数。 详见[模型微调 · bl finetune text create](../capabilities/training-deployment/finetune.md#bl-finetune-text-create)。

修复 修复 Windows 下 Skill 安装：兼容传统路径长度限制，运行中的 Agent 占用目录时原地更新已安装的 Skill。 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。

##### 配置与工具

-   维护 调整发布顺序，在 npm `latest` 前发布二进制，并对 macOS 发布二进制进行 ad-hoc 签名。

<a id="release-2-0-1"></a>

<a id="2-0-1"></a>

### 2.0.1

2026-09-22

##### 模型部署

-   新增 `bl deploy capacity list`：列出吞吐预留容量实例 详见[模型部署 · bl deploy capacity list](../capabilities/training-deployment/deploy.md#bl-deploy-capacity-list)。
-   新增 `bl deploy capacity get`：查看指定容量实例详情 详见[模型部署 · bl deploy capacity get](../capabilities/training-deployment/deploy.md#bl-deploy-capacity-get)。
-   新增 `bl deploy capacity create`：为 ModelCode 购买额外容量实例 详见[模型部署 · bl deploy capacity create](../capabilities/training-deployment/deploy.md#bl-deploy-capacity-create)。
-   新增 `bl deploy capacity scale`：调整单个预留实例的绝对容量 详见[模型部署 · bl deploy capacity scale](../capabilities/training-deployment/deploy.md#bl-deploy-capacity-scale)。
-   新增 `bl deploy capacity renew`：续费预付费容量实例，可同时变更容量 详见[模型部署 · bl deploy capacity renew](../capabilities/training-deployment/deploy.md#bl-deploy-capacity-renew)。
-   新增 `bl deploy capacity delete`：释放容量实例，不删除其 ModelCode 详见[模型部署 · bl deploy capacity delete](../capabilities/training-deployment/deploy.md#bl-deploy-capacity-delete)。
-   新增 `bl deploy capacity unsubscribe`：生成预付费容量实例的退订链接，跳转计费控制台 详见[模型部署 · bl deploy capacity unsubscribe](../capabilities/training-deployment/deploy.md#bl-deploy-capacity-unsubscribe)。
-   新增 `bl deploy overflow`：设置吞吐预留 ModelCode 的溢出策略 详见[模型部署 · bl deploy overflow](../capabilities/training-deployment/deploy.md#bl-deploy-overflow)。
-   新增 `bl deploy operation get`：查询一次容量操作的状态 详见[模型部署 · bl deploy operation get](../capabilities/training-deployment/deploy.md#bl-deploy-operation-get)。
-   新增 `bl deploy operation wait`：等待容量操作完成并刷新确认后的容量 详见[模型部署 · bl deploy operation wait](../capabilities/training-deployment/deploy.md#bl-deploy-operation-wait)。

##### 文本对话与全模态

-   新增 `bl text chat` 与 `bl video generate` 新增 `--prime`，以 Prime 模式通过工作空间专用端点调用，可用 `--workspace-id` 指定工作空间 详见[文本对话与全模态 · bl text chat](../capabilities/model-invocation/text-chat.md#bl-text-chat)。

<a id="release-2-0-0"></a>

<a id="2-0-0"></a>

### 2.0.0

2026-09-22

##### MCP & Skill

-   新增 `bl mcp connect`：把百炼 MCP 服务注册进 Agent 原生配置，支持 streamable-http 与 SSE，可指定单个 Agent 或 `--agent all`（Codex、Claude Code、Cursor、Qoder、Qwen Code、Gemini、OpenCode 等）；不覆盖非 CLI 管理的同名配置 详见[MCP & Skill · bl mcp connect](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-connect)。
-   新增 `bl mcp disconnect`：移除 CLI 注册的 MCP 配置，已被修改的注册项会保留并按冲突报告 详见[MCP & Skill · bl mcp disconnect](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-disconnect)。
-   新增 Skill 安装与更新扩展到 WorkBuddy、Trae CLI 与 DeepSeek DSH，`bl skill init`、`bl skill add`、`bl skill update`、`bl skill remove` 支持 `--dry-run` 预览 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。
-   修复 **Skill 清理安全性**：`bl skill remove` 的预览与实际执行使用相同的托管链接发现范围，可识别历史托管链接，并在删除前重新校验目标，避免误删已变化或不再由 CLI 管理的内容。 详见[MCP & Skill · bl skill remove](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-remove)。

<a id="release-1-28-0"></a>

<a id="1-28-0"></a>

### 1.28.0

2026-09-20

##### Security

新增 新增 Agent 安全命令：`bl agents security overview` 查看最近 24 小时的防护总览，`bl agents security alerts` 查看告警列表，支持按风险等级、资产类型、状态等筛选。 详见[Security · bl agents security overview](../capabilities/agent-infrastructure/security.md#bl-agents-security-overview)。

-   维护 补充 Agent 安全 E2E 覆盖（help、缺 workspace 的 usage 错误、dry-run 域名推导与 `--base-url` 覆盖、query string 筛选、枚举快失败），并为新的 `agents` 组生成 `bailian-cli` 技能 reference。

<a id="release-1-27-0"></a>

<a id="1-27-0"></a>

### 1.27.0

2026-09-18

##### 监控、日志与告警

新增 新增 `bl monitor`、`bl log`、`bl alert` 命令组，支持查看模型调用量、Token 用量、调用日志与配置告警；新增 `bl model search` 按相关度搜索模型目录，`bl model code` 获取 SDK 调用示例代码。 详见[监控、日志与告警 · 日志](../capabilities/platform-management/monitor-log-alert.md#%E6%97%A5%E5%BF%97)。

##### 配置与工具

-   变更 **模型目录**：`bl model list` 新增输入/输出模态筛选，默认隐藏已下线模型，并可通过 `--include-deprecated` 将其包含在结果中。 详见[配置与工具 · bl model list](../capabilities/platform-management/config.md#bl-model-list)。

##### 语音合成与识别

-   修复 **语音音色**：`bl speech synthesize --list-voices` 现在支持查看 `qwen-audio-3.0-tts-plus` 和 `qwen-audio-3.0-tts-flash` 的内置音色及对应文档。 详见[语音合成与识别 · bl speech synthesize](../capabilities/model-invocation/speech.md#bl-speech-synthesize)。

##### 安装与鉴权

-   修复 **Unix 二进制分发**：为 macOS 和 Linux 增加带校验和的 `.tar.gz` 发布资产，使安装流程可不依赖 `unzip`，同时保留 `.zip` 资产以兼容现有流程。 详见[安装与鉴权 · 安装 CLI](../getting-started/installation.md#%E5%AE%89%E8%A3%85-cli)。

<a id="release-1-26-0"></a>

<a id="1-26-0"></a>

### 1.26.0

2026-09-17

##### 安装与鉴权

变更 简化认证方式：默认推荐控制台登录，需要时可自动创建普通 API Key；API Key 保存前自动校验并自动选择可用地域。已有普通 API Key 和 Token Plan 订阅 Key 统一使用 `bl auth login --api-key` 登录。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。

<a id="release-1-25-0"></a>

<a id="1-25-0"></a>

### 1.25.0

2026-09-14

##### 用量与配额

新增 新增 Token Plan harness 权益额度查询（`bl token-plan harness-quota`）。 详见[用量与配额 · bl token-plan harness-quota](../capabilities/platform-management/usage-quota.md#bl-token-plan-harness-quota)。

-   新增 通过 `--type official_tool|infrastructure` 筛选 harness 列表；支持额度框输出或 `--output json`。 详见[用量与配额 · bl token-plan harness-quota](../capabilities/platform-management/usage-quota.md#bl-token-plan-harness-quota)。

<a id="release-1-24-0"></a>

<a id="1-24-0"></a>

### 1.24.0

2026-09-11

##### Sandbox

新增 新增 Sandbox 沙箱实例与模版生命周期命令。 详见[Sandbox](../capabilities/agent-infrastructure/sandbox.md)。

-   新增 **异步提交**：Sandbox 实例与模版生命周期命令支持自动轮询构建状态和 `--async` 异步提交。 详见[Sandbox](../capabilities/agent-infrastructure/sandbox.md)。
-   新增 **内置镜像**：`bl sandbox official-images` 与模版 `--image` 参数内置代码解释器、浏览器和全能型镜像预设。 详见[Sandbox · bl sandbox official-images](../capabilities/agent-infrastructure/sandbox.md#bl-sandbox-official-images)。
-   新增 **模版文件上传**：`bl sandbox file upload` 使用 `source=sandbox_template` 上传模版挂载文件，返回的 File ID 可用于 `mntConfig`。 详见[Sandbox · bl sandbox file upload](../capabilities/agent-infrastructure/sandbox.md#bl-sandbox-file-upload)。
-   新增 **接入配置**：Sandbox 复用 `--base-url`、环境变量和 Profile 配置，未配置时通过工作空间拼接接入地址。 详见[Sandbox](../capabilities/agent-infrastructure/sandbox.md)。
-   新增 **`bailian-sandbox` Skill**：提供命令参考和实例连接指南。 详见[Sandbox](../capabilities/agent-infrastructure/sandbox.md)。
-   修复 **模版构建轮询**：构建轮询失败时保留已提交的 `templateID` 和 `buildID`，便于先查询已有构建，避免重复提交。 详见[Sandbox · 模版管理](../capabilities/agent-infrastructure/sandbox.md#%E6%A8%A1%E7%89%88%E7%AE%A1%E7%90%86)。
-   安全 **REST 鉴权**：Sandbox REST 调用使用百炼 Bearer 鉴权，不依赖 E2B SDK 或 E2B API Key；连接凭据和 dry-run 环境变量默认脱敏。 详见[Sandbox](../capabilities/agent-infrastructure/sandbox.md)。

<a id="release-1-23-0"></a>

<a id="1-23-0"></a>

### 1.23.0

2026-09-10

##### 语音合成与识别

新增 语音识别支持即时热词（`--vocabulary`）与上下文增强（`--context`），新增语音热词表管理命令。 详见[语音合成与识别 · 语音识别](../capabilities/model-invocation/speech.md#%E8%AF%AD%E9%9F%B3%E8%AF%86%E5%88%AB)。

-   新增 **预编译热词表**：`bl speech recognize` 支持通过 `--vocabulary-id` 使用适用于对应 ASR 模型的预编译热词表。 详见[语音合成与识别 · bl speech recognize](../capabilities/model-invocation/speech.md#bl-speech-recognize)。
-   新增 **语音热词表管理**：`bl speech vocabulary create` / `list` / `get` / `update` / `delete` 用于管理可复用的预编译热词表。 详见[语音合成与识别 · 热词词汇表管理](../capabilities/model-invocation/speech.md#%E7%83%AD%E8%AF%8D%E8%AF%8D%E6%B1%87%E8%A1%A8%E7%AE%A1%E7%90%86)。

##### 配置与工具

-   新增 **Profile 级水印控制**：可通过 `bl config set --key watermark --value true|false` 设置图片生成与编辑、视频生成与编辑以及参考生视频命令的默认水印行为。 详见[配置与工具 · bl config set](../capabilities/platform-management/config.md#bl-config-set)。

<a id="release-1-22-0"></a>

<a id="1-22-0"></a>

### 1.22.0

2026-09-08

##### Managed Agent

变更 Managed Agent 项目 Build / Publish 流程调整：`project init` 默认在 `./managed-agent` 子目录初始化，`project build` 无需确认，Publish 仍需显式确认。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。

-   变更 **原地初始化与构建预览**：`managed-agent project init` 如需原地初始化，请使用 `--project .`；`project build` 不再接受 `--yes`，可用 `--dry-run` 只读预览。 详见[Managed Agent · bl managed-agent project init](../capabilities/agent-infrastructure/managed-agent.md#bl-managed-agent-project-init)。
-   变更 **Managed Agent SDK**：升级至 `0.7.1`。Build 自动关联 Agent 目录下已启用的资源，保留显式引用、Skill 版本和 File 挂载路径；Environment 或 Vault 选择存在歧义时，在写入前报错。 详见[Managed Agent](../capabilities/agent-infrastructure/managed-agent.md)。
-   修复 **项目诊断**：提供可操作的项目根目录提示，并展示 Build 校验失败的具体原因。 详见[Managed Agent · 项目校验](../capabilities/agent-infrastructure/managed-agent.md#%E9%A1%B9%E7%9B%AE%E6%A0%A1%E9%AA%8C)。
-   修复 **YAML 初始化路径**：创建成功及文件已存在的错误信息均展示 YAML 绝对路径。 详见[Managed Agent · bl managed-agent project init](../capabilities/agent-infrastructure/managed-agent.md#bl-managed-agent-project-init)。
-   维护 补充项目初始化和 Build 回归覆盖，移除本地闭环 E2E 测试中过时的 Build 确认参数。

<a id="release-1-21-0"></a>

<a id="1-21-0"></a>

### 1.21.0

2026-09-07

##### Managed Agent

新增 Managed Agent 支持本地目录项目、项目版本管理与 Workbench。 详见[Managed Agent · 项目版本](../capabilities/agent-infrastructure/managed-agent.md#%E9%A1%B9%E7%9B%AE%E7%89%88%E6%9C%AC)。

-   新增 **本地项目版本管理**：无需 Git 即可启停快照版本管理、查看和预览历史，以及恢复项目文件。 详见[Managed Agent · 项目版本](../capabilities/agent-infrastructure/managed-agent.md#%E9%A1%B9%E7%9B%AE%E7%89%88%E6%9C%AC)。
-   新增 **项目 Workbench**：在浏览器中编辑资源、审阅变更、发布更新和管理本地版本。 详见[Managed Agent · bl managed-agent project workbench](../capabilities/agent-infrastructure/managed-agent.md#bl-managed-agent-project-workbench)。
-   变更 **Playground 版本选择**：启动前查询 npm，复用版本一致的本地安装，否则按需下载最新版；保留显式版本和启动文件覆盖。 详见[Managed Agent · bl managed-agent playground](../capabilities/agent-infrastructure/managed-agent.md#bl-managed-agent-playground)。
-   变更 **Managed Agent SDK**：升级至 `0.7.0`，通过 SDK 子路径复用项目目录和版本服务。 详见[Managed Agent](../capabilities/agent-infrastructure/managed-agent.md)。

<a id="release-1-20-0"></a>

<a id="1-20-0"></a>

### 1.20.0

2026-09-03

##### Managed Agent

新增 Managed Agent 新增 AgentStudio 资源操作命令（Agent、Environment、Skill、Vault、Deployment、Session、File）。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。

-   新增 **基于 YAML 的单资源创建**：`agent create`、`environment create`、`skill create`、`vault create`、`vault credential create` 和 `deployment create` 会更新 `agents.yaml`，并且只 Apply 目标资源，不受无关资源 Drift 阻塞。 详见[Managed Agent · bl managed-agent agent create](../capabilities/agent-infrastructure/managed-agent.md#bl-managed-agent-agent-create)。
-   新增 **Agent Skill 挂载**：创建 Agent 时支持引用已有的自定义或官方 Skill ID，也支持本地 Skill 目录和 ZIP 文件。 详见[Managed Agent · bl managed-agent agent create](../capabilities/agent-infrastructure/managed-agent.md#bl-managed-agent-agent-create)。
-   变更 **限定百炼 Provider**：`bl managed-agent` 现在只面向百炼，移除 Provider 选择参数，并拒绝包含其他 Provider 的配置。 详见[Managed Agent](../capabilities/agent-infrastructure/managed-agent.md)。
-   变更 **运行时变更确认**：Deployment 运行/暂停/恢复、Session 归档/删除以及 File 删除操作需要显式进行高风险确认。 详见[Managed Agent](../capabilities/agent-infrastructure/managed-agent.md)。
-   修复 **Managed Agent 错误输出**：Apply 和单资源创建失败时会保留底层 Provider 的具体诊断，不再只显示 `Apply failed.`。 详见[Managed Agent](../capabilities/agent-infrastructure/managed-agent.md)。
-   安全 **凭证处理**：凭证仅在内存中解析并从进程环境清除；Vault Credential 声明通过环境变量引用 Secret，不会持久化明文。 详见[Managed Agent](../capabilities/agent-infrastructure/managed-agent.md)。

<a id="release-1-19-0"></a>

<a id="1-19-0"></a>

### 1.19.0

2026-09-01

##### 配置与工具

新增 高风险操作新增确认机制：未加 `--yes` 时阻断执行（退出码 7），`--dry-run` 可预览。 详见[配置与工具](../capabilities/platform-management/config.md)。

-   变更 **高风险操作确认细节**：高风险命令会在 `--help` 和 Skill 命令参考中展示风险说明；未传入 `--yes` 时，JSON 输出返回退出码 `7` 和 `error.type: "requires_confirmation"`；确认后添加 `--yes` 重新执行，`--dry-run` 无需确认。 详见[配置与工具](../capabilities/platform-management/config.md)。

##### 用量与配额

-   新增 **`bl quota delete`**：清除指定模型的全部自定义 QPM/TPM 限流配置。 详见[用量与配额 · bl quota delete](../capabilities/platform-management/usage-quota.md#bl-quota-delete)。

<a id="release-1-18-2"></a>

<a id="1-18-2"></a>

### 1.18.2

2026-09-01

##### 模型微调

-   变更 **删除操作增加确认**：`bl finetune delete` 现在会在执行前要求确认，非交互场景请传入 `--yes`。 详见[模型微调 · bl finetune delete](../capabilities/training-deployment/finetune.md#bl-finetune-delete)。

##### 模型部署

-   变更 **删除操作增加确认**：`bl deploy delete` 现在会在执行前要求确认，非交互场景请传入 `--yes`。 详见[模型部署 · bl deploy delete](../capabilities/training-deployment/deploy.md#bl-deploy-delete)。

##### 数据集管理

-   变更 **删除操作增加确认**：`bl dataset delete` 现在会在执行前要求确认，非交互场景请传入 `--yes`。 详见[数据集管理 · bl dataset delete](../capabilities/training-deployment/dataset.md#bl-dataset-delete)。

##### 用量与配额

-   变更 **清除限制增加确认**：`bl quota update --delete` 现在会在执行前要求确认，非交互场景请传入 `--yes`。 详见[用量与配额 · bl quota update](../capabilities/platform-management/usage-quota.md#bl-quota-update)。

##### MCP & Skill

-   修复 **Skill 安装可靠性**：`bl skill init` 现在会重试临时性网络故障；备份清理受阻时，已完成的 Skill 更新不再被误报为失败。 详见[MCP & Skill · bl skill init](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-init)。

<a id="release-1-18-1"></a>

<a id="1-18-1"></a>

### 1.18.1

2026-08-28

##### 配置与工具

-   废弃 移除 `bl auth login` 的 API Key 校验。 详见[配置与工具 · bl auth login](../capabilities/platform-management/config.md#bl-auth-login)。

<a id="release-1-18-0"></a>

<a id="1-18-0"></a>

### 1.18.0

2026-08-27

##### 配置与工具

新增 支持 Profile API Key 自动回退。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。

-   新增 **独立默认模型**：Profile 支持分别配置 TTS 和 ASR 默认模型。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   变更 **扩展 Token Plan 预设**：登录后自动补充语音默认模型和缺失能力，同时保留已有配置。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。
-   变更 **流式语音合成输出**：流式语音合成默认输出 PCM。 详见[语音合成与识别 · bl speech synthesize](../capabilities/model-invocation/speech.md#bl-speech-synthesize)。
-   变更 **Skill 安装文档**：补充兼容 Node 18 的降级方式及 Node.js、Git 前置条件。 详见[安装与鉴权 · 安装 Skills](../getting-started/installation.md#%E5%AE%89%E8%A3%85-skills)。

变更 视频生成默认模型升级至 Wan3.0。 详见[视频生成与编辑](../capabilities/model-invocation/video.md)。

##### 视频生成与编辑

-   新增 **Wan3.0 文件生视频**：`bl video generate --file` 支持本地文件或 URL，并校验互斥输入。 详见[视频生成与编辑 · bl video generate](../capabilities/model-invocation/video.md#bl-video-generate)。

<a id="release-1-17-1"></a>

<a id="1-17-1"></a>

### 1.17.1

2026-08-22

##### 知识库

-   修复 **`knowledge create` 的 `--description` 更新为必填**：对齐服务端对知识库描述的必填校验，新增 `--description` 参数并设为必填，在发出请求前于本地校验 1–500 个字符的长度限制。`bl knowledge create` 与 `kscli kb create` 调用需带上该参数。 详见[知识库 · bl knowledge create](../capabilities/agent-infrastructure/rag.md#bl-knowledge-create)。
-   修复 **`knowledge service update` 配置字段误报**：通过 `--policy` 等标量参数更新草稿配置时，CLI 会先读取完整草稿再合并回写；草稿中的 `user_system_prompt`、`anti_leak_prompt`、`refusal_prompt`、`credibility_prompt`、`session_file_parse_mode` 以及 `enable_thinking` / `enable_temperature` / `enable_credibility` / `enable_max_completion_tokens` 此前不被 CLI 识别，导致每次更新都刷出 `unknown agent_config field passed through` 警告。配置本身始终被正确写入，现在不再误报。 详见[知识库 · bl knowledge service update](../capabilities/agent-infrastructure/rag.md#bl-knowledge-service-update)。
-   新增 **Knowledge Studio CLI 命令手册**：完整的 `kscli` 参考文档，覆盖知识库、文档、切片、集合/类目、文件、检索/问答服务以及 search/chat，每条命令均附可运行示例。
-   变更 **描述类参数说明**：数据集合与服务的 `--description` 帮助文案现在会说明该字段的用途（在列表中区分同类项；服务描述供 agent 判断该调用哪个服务），不再只是重复「必填」。 详见[知识库](../capabilities/agent-infrastructure/rag.md)。
-   变更 **`knowledge retrieve --rerank-model` 前置条件**：帮助文案现在会说明目标知识库必须已配置重排序模型，否则任何取值都会被拒绝。 详见[知识库 · retrieve 迁移说明](../capabilities/agent-infrastructure/rag.md#bl-knowledge-retrieve)。

##### MCP & Skill

-   新增 **`bailian-web-search` 路由技能**：`bl skill init` 现在会一并安装专门的联网搜索路由技能，让 agent 直接选中正确的搜索入口，不再靠猜。 详见[MCP & Skill · bl skill init](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-init)。

<a id="release-1-17-0"></a>

<a id="1-17-0"></a>

### 1.17.0

2026-08-18

##### Managed Agent

新增 Managed Agent 支持原生 Deployment；CLI 支持中英文界面切换。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。

-   新增 **原生 Deployment 配置**：`agents.yaml` 中声明的 `deployments` 现在会创建原生 AgentStudio 资源，支持服务端 Cron 调度、本地文件资源上传、通过 `destroy` 归档，以及在下次 `apply` 时迁移旧版模拟 Deployment state。 详见[Managed Agent · Deployment](../capabilities/agent-infrastructure/managed-agent.md#deployment)。

##### 配置与工具

-   新增 **界面语言配置**：可通过 `bl config set` 或 Config UI 将 `language` 设置为 `en-US` 或 `zh-CN`，在英文和中文的 CLI Help、Quick Start、命令示例及 Config UI 之间切换；所选语言跟随当前激活的配置。 详见[配置与工具 · bl config set](../capabilities/platform-management/config.md#bl-config-set)。

##### 用量与配额

-   修复 **Free Tier Auto-Stop 控制**：`bl usage freetier --off` 现在可在免费额度尚有剩余时关闭 Auto-Stop；状态展示会反映实际开关状态，并仅查询筛选后的模型，避免触发服务端批量查询上限。 详见[用量与配额 · bl usage freetier](../capabilities/platform-management/usage-quota.md#bl-usage-freetier)。

<a id="release-1-16-0"></a>

<a id="1-16-0"></a>

### 1.16.0

2026-08-17

##### RAG

新增 新增知识库全生命周期管理命令。 详见[RAG · 知识库管理](../capabilities/agent-infrastructure/rag.md#%E7%9F%A5%E8%AF%86%E5%BA%93%E7%AE%A1%E7%90%86)。

-   新增 **知识库管理**：`bl knowledge create` / `list` / `info` / `update` / `delete` 覆盖知识库的完整生命周期；`bl knowledge stats` 查询指定过去时间段内的文档数量与用量统计。 详见[RAG · 知识库管理](../capabilities/agent-infrastructure/rag.md#%E7%9F%A5%E8%AF%86%E5%BA%93%E7%AE%A1%E7%90%86)。
-   新增 **文档管理**：`bl knowledge doc upload` 支持上传本地文件或整个目录（递归扫描，自动跳过不支持的格式及 `node_modules` 等工具目录）；`doc list` / `status` / `tag` / `delete` 覆盖文档生命周期其余环节，`doc import-oss` 支持从 OSS 导入文档。 详见[RAG · 文档与文件管理](../capabilities/agent-infrastructure/rag.md#%E6%96%87%E6%A1%A3%E4%B8%8E%E6%96%87%E4%BB%B6%E7%AE%A1%E7%90%86)。
-   新增 **检索 / 问答服务管理**：`bl knowledge service list` / `get` / `create` / `update` / `deploy` / `delete` / `copy` 管理检索与问答服务配置，支持将草稿部署为正式版本。 详见[RAG](../capabilities/agent-infrastructure/rag.md)。
-   新增 **切片管理**：`bl knowledge chunk add` / `list` / `update` / `delete` 查看并精调文档切片。 详见[RAG · 分片管理](../capabilities/agent-infrastructure/rag.md#%E5%88%86%E7%89%87%E7%AE%A1%E7%90%86)。
-   新增 **数据中心管理**：`bl knowledge category list` / `add` / `delete`、`bl knowledge file list` / `get` / `delete`、`bl knowledge collection create` / `get` 管理类目、原始文件与数据集。 详见[RAG · 分类与数据合集](../capabilities/agent-infrastructure/rag.md#%E5%88%86%E7%B1%BB%E4%B8%8E%E6%95%B0%E6%8D%AE%E5%90%88%E9%9B%86)。
-   新增 **检索与问答支持指定服务版本**：`bl knowledge search` 和 `bl knowledge chat` 新增 `--agent-version`，可调用 beta（草稿）配置进行调试，或指定已发布的版本号。 详见[RAG · bl knowledge search](../capabilities/agent-infrastructure/rag.md#bl-knowledge-search)。
-   新增 **`kscli` 同步支持**：全部新知识库命令在 Knowledge Studio CLI 中以更短路径提供，如 `kscli kb list`、`kscli doc upload`、`kscli service deploy`。
-   废弃 **移除 `bl knowledge search --query-history`**：该参数此前并未实际生效；多轮场景请改用 `bl knowledge chat` 并通过 `--message` 传入对话历史。 详见[RAG · bl knowledge chat](../capabilities/agent-infrastructure/rag.md#bl-knowledge-chat)。
-   维护 请求现在携带静态的 OpenAPI 来源标识请求头，用于后端渠道归因。
-   维护 新增知识库 E2E 测试套件，含冷启动、内容运营、切片调优、服务调优、数据面五条业务流程场景。

<a id="release-1-15-1"></a>

<a id="1-15-1"></a>

### 1.15.1

2026-08-17

##### 用量与配额

-   新增 **模型权限管理**：`bl permission list` 查看各模型的推理 / 微调 / 部署授权；`bl permission grant` 与 `bl permission revoke` 负责授予和回收，支持 `--all` 一键为工作区全部模型（含后续新增模型）开启推理授权。 详见[用量与配额 · bl permission list](../capabilities/platform-management/usage-quota.md#bl-permission-list)。
-   变更 **`bl quota request` 更名为 `bl quota update`**：通过 `--rpm` / `--tpm` 设置单模型 QPM/TPM，新增 `--delete` 一键清除自定义限制；未指定的字段保持当前值，旧命令 `quota request` 仍作为别名可用。 详见[用量与配额 · bl quota update](../capabilities/platform-management/usage-quota.md#bl-quota-update)。
-   变更 **`bl quota list` 重构**：改从模型限制接口读取数据，单表展示模型级与工作区级的请求/用量限制及异步队列/并发限制。 详见[用量与配额 · bl quota list](../capabilities/platform-management/usage-quota.md#bl-quota-list)。

##### 配置与工具

-   变更 **`bl model list` 不再需要控制台登录**：模型目录与 `--enrich` 参数结构端点均为公开接口。 详见[配置与工具 · bl model list](../capabilities/platform-management/config.md#bl-model-list)。

##### MCP & Skill

-   变更 **`bl skill init` 输出精简**：单技能状态改为 `success` / `failed`（原为 `installed`），新增 `success` / `partial` / `failed` 汇总结果；移除 `publishedAt` 与 `agents` 字段。 详见[MCP & Skill · bl skill init](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-init)。

<a id="release-1-15-0"></a>

<a id="1-15-0"></a>

### 1.15.0

2026-08-14

##### 用量与配额

新增 新增订阅套餐用量视图（`bl usage token-plan`、`bl usage coding-plan`）。 详见[用量与配额 · bl usage token-plan](../capabilities/platform-management/usage-quota.md#bl-usage-token-plan)。

-   新增 **套餐额度窗口**：`bl usage token-plan` 支持查看 5 小时和每周额度，`bl usage coding-plan` 支持查看 5 小时、每周和每月额度；两者均提供文本与 JSON 输出。 详见[用量与配额 · bl usage coding-plan](../capabilities/platform-management/usage-quota.md#bl-usage-coding-plan)。
-   修复 修复 Token Plan 额度不可用或缺少重置时间时的展示问题。 详见[用量与配额 · bl usage token-plan](../capabilities/platform-management/usage-quota.md#bl-usage-token-plan)。

##### 文本对话与全模态

-   新增 **`bl text chat` 支持 Responses API**：可通过 `--api responses` 调用 DashScope Responses API，支持流式输出、工具定义和结构化 JSON 输出；默认仍使用 Chat Completions。 详见[文本对话与全模态 · bl text chat](../capabilities/model-invocation/text-chat.md#bl-text-chat)。

##### 配置与工具

-   新增 **命令帮助展示鉴权要求**：Help 输出现在会明确标注命令需要 API Key、控制台登录还是阿里云 OpenAPI 凭证。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   修复 JSON 输出中的网络错误现在会在 `cause.code` 中保留 errno。 详见[配置与工具 · 输出与诊断](../capabilities/platform-management/config.md#%E8%BE%93%E5%87%BA%E4%B8%8E%E8%AF%8A%E6%96%AD)。

##### 语音合成与识别

-   变更 **扩展语音识别模型支持**：`bl speech recognize` 现在会将异步文件转写和同步 Flash ASR 模型路由至对应的 DashScope API，并为暂不支持的实时模型提供明确提示。 详见[语音合成与识别 · bl speech recognize](../capabilities/model-invocation/speech.md#bl-speech-recognize)。
-   修复 修复 Qwen3 文件转写结果处理，使等待模式和 `--out` 能够正常工作。 详见[语音合成与识别 · bl speech recognize](../capabilities/model-invocation/speech.md#bl-speech-recognize)。

##### MCP & Skill

-   变更 **增强 MCP 传输兼容性**：MCP 命令现在可为兼容的百炼及自定义端点从 Streamable HTTP 自动回退至经典 SSE。 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。
-   修复 修复 MCP SSE 分块解析、响应头超时、中止清理和回退状态匹配问题。 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。

##### 安装与鉴权

-   修复 二进制方式升级 CLI 成功后，现在会同步刷新已安装的 Agent Skills。 详见[安装与鉴权 · 安装 CLI](../getting-started/installation.md#%E5%AE%89%E8%A3%85-cli)。

<a id="release-1-14-3"></a>

<a id="1-14-3"></a>

### 1.14.3

2026-08-12

##### 用量与配额

-   修复 **免费额度兼容性**：`bl usage free` 和 `bl usage freetier` 现在使用最新的 Bailian Commerce 控制台 API 查询、开通和关闭免费额度，并统一处理异步任务轮询。 详见[用量与配额](../capabilities/platform-management/usage-quota.md)。

<a id="release-1-14-2"></a>

<a id="1-14-2"></a>

### 1.14.2

2026-08-07

##### MCP & Skill

-   新增 **`bl skill init`**：一次性将全部官方 `bailian-*` Skill 安装到本机检测到的 AI Agent。 详见[MCP & Skill · bl skill init](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-init)。
-   变更 **Skill 命令接口**：Skill 管理命令现在默认输出适合 Agent 工作流的 JSON；`bl skill add` 和 `bl skill update` 使用明确的 `--all` 与 `--name` 选择参数。 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。

<a id="release-1-14-1"></a>

<a id="1-14-1"></a>

### 1.14.1

2026-08-05

##### MCP & Skill

-   新增 **百炼 Skill 按领域拆分**：通过 `npx skills add modelstudioai/cli --all -g` 可统一安装图片与视频生成、模型微调、Managed Agent 和共享执行协议等专用 Skill，提升任务路由准确性并减少无关上下文。 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。
-   变更 **扩展 Coding Agent 兼容范围**：Skill 安装与更新现在能够识别更多 Coding Agent，保留已有安装链接，并自动将 Skill 补充到新识别的 Agent。 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。

##### 图像生成与编辑

-   变更 **默认图片模型升级至 Qwen-Image 3.0**：普通 API Key 的图片生成、图片编辑、Pipeline、配置 UI 和相关文档现在默认使用 `qwen-image-3.0`。 详见[图像生成与编辑](../capabilities/model-invocation/image.md)。

<a id="release-1-14-0"></a>

<a id="1-14-0"></a>

### 1.14.0

2026-08-04

##### 安装与鉴权

新增 支持免 Node.js 的二进制安装与指定版本更新。 详见[安装与鉴权 · 安装 CLI](../getting-started/installation.md#%E5%AE%89%E8%A3%85-cli)。

-   新增 **安装平台与版本切换**：二进制安装支持 macOS Apple Silicon / Intel、Linux x64 和 Windows x64，npm 安装方式继续保留；二进制和 npm 安装均可通过 `bl update --to <version>` 更新或切换到指定版本。 详见[安装与鉴权 · 安装 CLI](../getting-started/installation.md#%E5%AE%89%E8%A3%85-cli)。
-   变更 **二进制自更新**：二进制安装现在通过独立的发布通道检查和下载更新；执行 `bl update` 时不会覆盖正在运行的程序，下次运行自动使用新版本。 详见[安装与鉴权 · 安装 CLI](../getting-started/installation.md#%E5%AE%89%E8%A3%85-cli)。

<a id="release-1-13-1"></a>

<a id="1-13-1"></a>

### 1.13.1

2026-08-03

##### 文本对话与全模态

-   变更 **默认文本模型升级至 Qwen3.8-Max**：`bl text chat`、Pipeline、API Key 登录校验、配置 UI 和 Managed Agent 初始化模板现在默认使用 `qwen3.8-max`；Token Plan 也由预览版切换至正式版。 详见[文本对话与全模态 · bl text chat](../capabilities/model-invocation/text-chat.md#bl-text-chat)。

<a id="release-1-13-0"></a>

<a id="1-13-0"></a>

### 1.13.0

2026-07-30

##### 配置与工具

-   新增 **`bl config ui` 技能 / MCP / 代理 / 资产清单**：在本地 Web UI 中浏览已安装的技能、MCP 服务器、编码代理和生成的资产，点击打开右侧详情抽屉。 详见[配置与工具 · bl config ui](../capabilities/platform-management/config.md#bl-config-ui)。
-   新增 **配置 UI 技能清单**：将 `SKILL.md` 渲染为 Markdown（支持 GFM 表格），展示本地与远程来源徽章；支持上传 `.zip` 压缩包将技能安装到任意受支持的 Agent 技能目录。 详见[配置与工具 · bl config ui](../capabilities/platform-management/config.md#bl-config-ui)。
-   新增 **配置 UI MCP 管理**：查看和编辑 JSON 配置，支持密钥掩码与掩码保真写回；支持在 Claude Code、Qwen Code、OpenCode、Cursor、Windsurf、Gemini、Qoder Work、OpenClaw 和 Claude Desktop 中创建、更新、删除 MCP 条目。 详见[配置与工具 · bl config ui](../capabilities/platform-management/config.md#bl-config-ui)。
-   新增 **配置 UI 代理与资产**：从 UI 一键启动编码代理（需对应 CLI 二进制在 PATH 中）；按类别分组、按时间顺序浏览生成的资产，支持预览、本地打开和删除。 详见[配置与工具 · bl config ui](../capabilities/platform-management/config.md#bl-config-ui)。
-   新增 **模型目录建议芯片**：在配置 UI 的每个 `default_*_model` 字段下方展示按类别分组的模型名称，点击即可填入。 详见[配置与工具 · bl config ui](../capabilities/platform-management/config.md#bl-config-ui)。
-   新增 **Profile 磁贴网格**：配置文件以磁贴网格展示，新增添加磁贴和设计一致的新建 Profile 弹窗。 详见[配置与工具 · bl config ui](../capabilities/platform-management/config.md#bl-config-ui)。
-   变更 配置 UI 布局：可折叠分组侧边栏（带图标和持久化状态）、响应式断点、更宽的主区域、吸顶视图标题、右侧抽屉式编辑。 详见[配置与工具 · bl config ui](../capabilities/platform-management/config.md#bl-config-ui)。
-   修复 修复软链接技能目录未被正确识别为已安装来源的问题。 详见[配置与工具 · bl config ui](../capabilities/platform-management/config.md#bl-config-ui)。
-   修复 配置文件检测现支持基于环境变量的路径和旧版配置方案。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="release-1-12-0"></a>

<a id="1-12-0"></a>

### 1.12.0

2026-07-28

##### 配置与工具

-   新增 **`bl config agent --key` / `--region`**：百炼控制台生成的命令可直接运行。`--key` 接收控制台编码后的 API Key 并在本地解码（与 `--api-key` 二选一）；`--region` 根据地域名自动派生 Token Plan 接入地址（与 `--base-url` 二选一）。 详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。
-   新增 **`bl config agent --context-window`**：设置写入 OpenClaw 配置的上下文窗口大小（默认 256000）。 详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。
-   新增 **`bl config agent --wire-api`**：选择写入 Codex 配置的通信协议；`chat` 仅保留给 Codex 0.80.0 及更早版本（会显示警告）。 详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。
-   变更 `bl config agent` 配置 Codex 时默认写入 `wire_api = "responses"`，以适配已不再支持 `chat` 的新版 Codex。 详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。
-   变更 `bl config agent` 配置 Qwen Code 时改用 `DASHSCOPE_API_KEY` 环境变量，不再使用 `BAILIAN_CLI_API_KEY`。 详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。
-   修复 `bl config agent` 写入的配置现已与各 Agent 官方格式对齐：Claude Code 尊重 `CLAUDE_CONFIG_DIR` 并清理残留的 `ANTHROPIC_API_KEY`；Qwen Code 采用 v3 配置 schema 并正确写入凭证，避免被系统级 `OPENAI_API_KEY` 干扰；OpenCode 支持带注释和尾部逗号的 JSONC 配置文件；OpenClaw 会将主模型注册进模型白名单并补齐计费元数据；Hermes 改用官方扁平 `model.*` 结构；Codex 写入官方 `env_key` 并支持 `auth.json` 兜底。 详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。
-   修复 `bl config agent` 写入配置时现会保留已有配置：合并而非覆盖，避免重复添加 provider 条目，并保留自定义的显示名。 详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。

<a id="release-1-11-2"></a>

<a id="1-11-2"></a>

### 1.11.2

2026-07-28

##### MCP & Skill

-   变更 MCP 工具或 WebSearch 因对应服务未开通而不可用时，CLI 现在会提供开通指引和市场直达链接；对于使用旧版 SSE 连接的 WebSearch，还会提示重新开通以切换至 Streamable HTTP。 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。

##### 文本对话与全模态

-   修复 修复文本对话与 API Key 登录校验因传递不受支持的 `enable_thinking` 参数值而产生的兼容性错误。文本对话仅在明确开启思考模式时传递该参数，登录校验则改用兼容模型且不再传递该参数。 详见[文本对话与全模态 · bl text chat](../capabilities/model-invocation/text-chat.md#bl-text-chat)。

<a id="release-1-11-1"></a>

<a id="1-11-1"></a>

### 1.11.1

2026-07-28

##### 图像生成与编辑

-   新增 `bl image edit` 新增 `--function` 参数，支持为万相图片编辑模型（如 `wanx2.1-imageedit`）指定编辑功能。 详见[图像生成与编辑 · bl image edit](../capabilities/model-invocation/image.md#bl-image-edit)。
-   修复 修复部分图片模型在图片生成与编辑时的调用失败和尺寸参数错误，并完善 Qwen-Image、Wan/Wanx、Z-Image 系列及 `wanx-v1` 日期版本的兼容性。 详见[图像生成与编辑](../capabilities/model-invocation/image.md)。

<a id="release-1-11-0"></a>

<a id="1-11-0"></a>

### 1.11.0

2026-07-28

##### Managed Agent

-   新增 **`bl managed-agent`**：通过统一 CLI 声明式管理 Managed Agent 基础设施；百炼 Provider 对接 AgentStudio，并支持 Claude、Qoder 和 Ark。 详见[Managed Agent](../capabilities/agent-infrastructure/managed-agent.md)。
-   新增 **生命周期命令**：`init` / `validate` / `plan` / `apply` / `destroy` 基于 `agents.yaml` 初始化、校验、预览和执行资源变更，以及销毁已托管资源。 详见[Managed Agent · 生命周期](../capabilities/agent-infrastructure/managed-agent.md#%E7%94%9F%E5%91%BD%E5%91%A8%E6%9C%9F)。
-   新增 **本地资源状态**：`state list` / `state show` / `state rm` / `state import` 查看和管理本地资源状态，包括纳管已有远端资源或仅解除本地跟踪。 详见[Managed Agent · bl managed-agent state list](../capabilities/agent-infrastructure/managed-agent.md#bl-managed-agent-state-list)。
-   新增 **会话生命周期**：`session create` / `session list` / `session get` / `session delete` / `session run` / `session send` / `session events` 提供完整的会话生命周期操作，支持流式响应和结构化的 `--output json` 输出。 详见[Managed Agent](../capabilities/agent-infrastructure/managed-agent.md)。
-   新增 **Skill 列表**：`skill-list` 浏览自定义与官方 Skill；使用 `--source all` 可一次返回两个来源。 详见[Managed Agent](../capabilities/agent-infrastructure/managed-agent.md)。

##### 配置与工具

-   变更 模型 Base URL 现在统一仅保留 URL Origin；传入的路径、查询参数和 Fragment 不再参与后续 API 请求路径拼接。 详见[配置与工具](../capabilities/platform-management/config.md)。

##### 安装与鉴权

-   修复 安装指南不再推荐已移除的 `--non-interactive`，改为说明显式传入必填参数，并使用 `--output json` 或 `NO_COLOR=1` 适配非交互环境。 详见[安装与鉴权 · 安装 CLI](../getting-started/installation.md#%E5%AE%89%E8%A3%85-cli)。

<a id="release-1-10-1"></a>

<a id="1-10-1"></a>

### 1.10.1

2026-07-22

##### 用量与配额

-   变更 Token Plan 默认模型已更新为当前文本、图片，以及文生视频、图生视频和参考生视频的专用模型。 详见[用量与配额 · Token Plan](../capabilities/platform-management/usage-quota.md#token-plan)。

##### MCP & Skill

-   变更 百炼 CLI Skill 现在能更准确地区分百炼专属任务与普通宿主 Agent 任务，并避免在已授权的工作流中重复征求同意。 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。

##### 安装与鉴权

-   变更 已发布的 CLI 包现在支持 Node.js 18.17 及以上版本，最低版本要求由 Node.js 22.12 下调至 18.17。 详见[安装与鉴权 · 前置条件](../getting-started/installation.md#%E5%89%8D%E7%BD%AE%E6%9D%A1%E4%BB%B6)。

##### 图像生成与编辑

-   修复 Token Plan 现在能在图片编辑、图生视频、参考生视频和视觉理解中正确处理本地图片，无需另行托管为 URL。 详见[图像生成与编辑](../capabilities/model-invocation/image.md)。

<a id="release-1-10-0"></a>

<a id="1-10-0"></a>

### 1.10.0

2026-07-19

##### 配置与工具

-   新增 **`bl config agent`**：一键配置 Claude Code、Qwen Code、OpenCode、OpenClaw、Hermes Agent 和 Codex 接入百炼模型服务。 详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。
-   修复 完整执行 `bl auth logout` 时会同时清除模型 Base URL，避免后续登录继承失效的自定义或 Token Plan 接入地址。 详见[配置与工具 · bl auth logout](../capabilities/platform-management/config.md#bl-auth-logout)。

##### MCP & Skill

-   变更 百炼 CLI Skill 现在只将匹配的百炼任务与多模态任务路由到 `bl`，并会在调用与平台无关的远程或计费能力前征求同意。 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。

<a id="release-1-9-0"></a>

<a id="1-9-0"></a>

### 1.9.0

2026-07-17

##### 用量与配额

-   新增 **支持 Token Plan**：登录后即可直接调用支持的模型，无需手动配置接入地址。 详见[用量与配额 · Token Plan](../capabilities/platform-management/usage-quota.md#token-plan)。

##### 配置与工具

-   新增 **命名 Config Profile**：支持创建、切换和管理相互隔离的配置，登录后会自动激活当前 Profile。 详见[配置与工具 · 配置管理](../capabilities/platform-management/config.md#%E9%85%8D%E7%BD%AE%E7%AE%A1%E7%90%86)。
-   新增 **Console Access Token 自动化**：支持生成并自动刷新 Console Access Token。 详见[配置与工具 · bl auth generate-access-token](../capabilities/platform-management/config.md#bl-auth-generate-access-token)。
-   新增 **`bl workspace init`**：一站式完成百炼工作空间初始化和所需服务开通。 详见[配置与工具 · bl workspace init](../capabilities/platform-management/config.md#bl-workspace-init)。
-   修复 提升配置安全性与一致性，包括密钥脱敏和自定义配置字段保留。 详见[配置与工具 · bl config show](../capabilities/platform-management/config.md#bl-config-show)。

<a id="release-1-8-3"></a>

<a id="1-8-3"></a>

### 1.8.3

2026-07-16

##### 文本对话与全模态

-   修复 修复 Windows 上 `bl text chat --messages-file -` 将标准输入当作 `/dev/stdin` 文件路径读取的问题；通过管道传入的 JSON 消息现在可以从标准输入正常读取。（#103） 详见[文本对话与全模态 · bl text chat](../capabilities/model-invocation/text-chat.md#bl-text-chat)。

<a id="release-1-8-2"></a>

<a id="1-8-2"></a>

### 1.8.2

2026-07-15

##### 配置与工具

-   变更 `bl model list` 现在默认以 JSON 输出；需要表格视图请传 `--output text`。 详见[配置与工具 · bl model list](../capabilities/platform-management/config.md#bl-model-list)。
-   修复 `bl model list --enrich` 现在能正确返回每个模型的输入参数 schema（predictConfig）；此前因未解包控制台网关响应信封而始终为空。 详见[配置与工具 · bl model list](../capabilities/platform-management/config.md#bl-model-list)。

<a id="release-1-8-1"></a>

<a id="1-8-1"></a>

### 1.8.1

2026-07-14

##### 配置与工具

-   变更 扩展 Command Pack 白名单，允许加载额外的内部命令扩展。

<a id="release-1-8-0"></a>

<a id="1-8-0"></a>

### 1.8.0

2026-07-13

##### 配置与工具

-   新增 **`bl model list`**：浏览百炼模型市场，列出模型家族，或用 `--model` 查看单个家族的完整详情；支持按 provider、能力、特性、上下文窗口过滤，分页（`--page` / `--page-size`）、价格展示，以及 `--enrich` 获取更丰富的元数据。 详见[配置与工具 · bl model list](../capabilities/platform-management/config.md#bl-model-list)。
-   新增 **Command Pack 宿主支持**：新增面向白名单内部命令扩展包的加载能力。
-   变更 `bl advisor recommend` 不再依赖独立的意图识别模型来分析需求。 详见[配置与工具 · bl advisor recommend](../capabilities/platform-management/config.md#bl-advisor-recommend)。
-   废弃 **移除 `tongyi-intent-detect-v3` 集成（不兼容变更）**：同时移除 `intent_detect_base_url` 配置字段与 `DASHSCOPE_INTENT_DETECT_BASE_URL` 环境变量。 详见[配置与工具 · bl advisor recommend](../capabilities/platform-management/config.md#bl-advisor-recommend)。

##### 用量与配额

-   新增 **`bl usage summary`**：统一用量视图，一屏合并免费额度与近期用量概览；`--days` 设置概览时间窗口（默认 7 天）。 详见[用量与配额 · bl usage summary](../capabilities/platform-management/usage-quota.md#bl-usage-summary)。
-   变更 `bl quota list` 与 `bl quota check` 现在会基于监控数据展示真实的 RPM/TPM 用量与限额，新增 `RPM Left` / `TPM Left` 列及剩余额度进度条。 详见[用量与配额 · bl quota list](../capabilities/platform-management/usage-quota.md#bl-quota-list)。
-   变更 `bl usage free` 的输出现在与 `bl usage summary` 共用渲染逻辑，免费额度表格更一致。 详见[用量与配额 · bl usage free](../capabilities/platform-management/usage-quota.md#bl-usage-free)。

##### 模型微调

-   新增 **音频与图像精调**：在原有文本流程之外新增 `bl finetune audio create`（CosyVoice 语音合成）与 `bl finetune image create`（万相图像生成）。`bl finetune image create` 支持 `--generation-type t2i|i2i` 显式选择文生图或图生图训练。 详见[模型微调 · bl finetune audio create](../capabilities/training-deployment/finetune.md#bl-finetune-audio-create)和[bl finetune image create](../capabilities/training-deployment/finetune.md#bl-finetune-image-create)。
-   变更 **精调命令按模态拆分（不兼容变更）**：`bl finetune create` 改为 `bl finetune text create`。请更新使用旧路径的脚本。 详见[模型微调 · bl finetune text create](../capabilities/training-deployment/finetune.md#bl-finetune-text-create)。
-   变更 **精调状态退出行为（不兼容变更）**：`bl finetune watch` 不再使用退出码 3 表示任务运行中；运行中与成功均返回 0，失败与取消使用 CLI 的常规错误流程。 详见[模型微调 · bl finetune watch](../capabilities/training-deployment/finetune.md#bl-finetune-watch)。
-   变更 `bl finetune audio create` 现在会校验 CosyVoice 训练数据：音频必须为 `.wav`，每条 `wav_fn` 必须以 `train/` 开头，且只接受一个训练文件。 详见[模型微调 · bl finetune audio create](../capabilities/training-deployment/finetune.md#bl-finetune-audio-create)。

##### 模型部署

-   新增 **音频与图像部署**：`bl deploy audio create` 与 `bl deploy image create` 可将精调后的语音合成与图像模型部署为推理接入点。 详见[模型部署 · bl deploy audio create](../capabilities/training-deployment/deploy.md#bl-deploy-audio-create)和[bl deploy image create](../capabilities/training-deployment/deploy.md#bl-deploy-image-create)。
-   变更 **部署命令按模态拆分（不兼容变更）**：`bl deploy create` 改为 `bl deploy text create`。请更新使用旧路径的脚本。 详见[模型部署 · bl deploy text create](../capabilities/training-deployment/deploy.md#bl-deploy-text-create)。
-   变更 **部署参数重命名（不兼容变更）**：部署创建命令的 `--template-id` 更名为 `--deploy-spec`。 详见[模型部署 · bl deploy text create](../capabilities/training-deployment/deploy.md#bl-deploy-text-create)。
-   变更 `bl deploy audio create` 默认使用 `--plan mu`（按模型单元计费，符合 CosyVoice 部署契约）；文本与图像仍默认 `lora`。 详见[模型部署 · bl deploy audio create](../capabilities/training-deployment/deploy.md#bl-deploy-audio-create)。

##### 数据集管理

-   新增 **多模态数据集校验**：`bl dataset upload` 与 `bl dataset validate` 现在支持使用 `tts`、`image` schema 的 `.zip` 压缩包，可校验包内引用的媒体文件，图像数据压缩包上限提升至 1 GB。 详见[数据集管理 · bl dataset upload](../capabilities/training-deployment/dataset.md#bl-dataset-upload)和[bl dataset validate](../capabilities/training-deployment/dataset.md#bl-dataset-validate)。

##### MCP & Skill

-   修复 Skill 命令参考文档生成现在直接读取产品命令源码，并在发布检查中保持稳定格式。 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。

<a id="release-1-7-0"></a>

<a id="1-7-0"></a>

### 1.7.0

2026-07-09

##### 配置与工具

-   新增 `bl auth login --open-api` 现在可以保存阿里云 OpenAPI AK/SK 凭据，供 Token Plan 命令使用；`bl auth status` 会分别展示 API Key、控制台和 OpenAPI 凭据状态，`bl auth logout --open-api` 可只清除 OpenAPI 凭据。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。
-   变更 鉴权 flag 现在只对可使用它们的命令生效。把模型、控制台或 OpenAPI 凭据 flag 传给错误的命令时，现在会报 unknown flag，而不是接受后忽略。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   变更 help 与命令参考现在只展示当前命令鉴权域适用的 flag，更容易区分模型、控制台和 OpenAPI 凭据。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   变更 缺少必填 flag 时现在返回用法错误并以退出码 2 退出，不再进入交互式补全或打印 help 后以退出码 0 退出。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   变更 图片、视频、语音任务类命令现在统一用 `--async` 表示提交任务后不等待；`--concurrent` 只在支持并发请求的命令上展示。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   变更 命令默认输出为文本；仅在显式设置 `--output json`、`DASHSCOPE_OUTPUT=json` 或配置文件要求 JSON 时输出 JSON。 详见[配置与工具 · 输出与诊断](../capabilities/platform-management/config.md#%E8%BE%93%E5%87%BA%E4%B8%8E%E8%AF%8A%E6%96%AD)。
-   变更 更新检查节流调整为每天一次，并可在非 TTY / agent 场景展示更新提示。 详见[配置与工具 · bl update](../capabilities/platform-management/config.md#bl-update)。
-   变更 代理配置现在只读取大写 `HTTP_PROXY` / `HTTPS_PROXY` / `NO_PROXY`，忽略小写代理环境变量。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   变更 `bl auth login` 成功后不再额外打印 onboarding quick start 内容。 详见[配置与工具 · bl auth login](../capabilities/platform-management/config.md#bl-auth-login)。
-   废弃 移除 `--no-color`、`--non-interactive` 和 `--no-wait`。纯文本输出使用 `NO_COLOR=1`，提交任务后不等待使用 `--async`。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   废弃 移除删除 / 登出类命令的 `--yes` 与交互式确认提示；执行破坏性操作前请用 `--dry-run` 预览。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   修复 需要凭据的 `--dry-run` 路径现在会跳过鉴权前置检查，例如 Token Plan 可在未配置凭据时先打印请求信息。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   修复 `--verbose` 的模型请求日志恢复输出请求方法、URL、鉴权来源与响应状态等信息。 详见[配置与工具 · 输出与诊断](../capabilities/platform-management/config.md#%E8%BE%93%E5%87%BA%E4%B8%8E%E8%AF%8A%E6%96%AD)。

##### 知识库

-   新增 `kscli` 的 help 与示例现在展示为 `kscli search`、`kscli chat`、`kscli retrieve` 等 Knowledge Studio 独立入口路径。
-   废弃 移除 `bl knowledge retrieve` 已废弃的 AK/SK 鉴权；知识库命令请使用 DashScope API Key。 详见[知识库](../capabilities/agent-infrastructure/rag.md)。

##### 用量与配额

-   变更 Token Plan 命令统一使用 OpenAPI AK/SK 凭据流程，支持登录持久化凭据和 `ALIBABA_CLOUD_ACCESS_KEY_ID` / `ALIBABA_CLOUD_ACCESS_KEY_SECRET` 环境变量。 详见[用量与配额 · Token Plan](../capabilities/platform-management/usage-quota.md#token-plan)。

<a id="release-1-6-1"></a>

<a id="1-6-1"></a>

### 1.6.1

2026-07-03

##### 视觉理解

-   变更 `bl vision describe` 的示例与 skill 参考文档中的模型 id 由旧版 `qwen-vl-plus` 更新为 `qwen3-vl-plus`，与命令默认模型保持一致。 详见[视觉理解 · bl vision describe](../capabilities/model-invocation/vision.md#bl-vision-describe)。

<a id="release-1-6-0"></a>

<a id="1-6-0"></a>

### 1.6.0

2026-07-02

##### 知识库

-   新增 `bl knowledge search`：基于新版 workspace RAG API 的知识库语义检索。支持 `--query`、`--agent-id`、`--workspace-id`、`--image`（多模态检索，可重复）和 `--query-history`（多轮对话上下文 JSON，用于查询重写）。 详见[RAG · bl knowledge search](../capabilities/agent-infrastructure/rag.md#bl-knowledge-search)。
-   新增 `bl knowledge chat`：知识库 SSE 流式问答。支持 `--message`（可重复，支持 `角色:内容` 前缀传入多轮历史）、`--agent-id`、`--workspace-id` 和 `--image`（多模态）。交互模式下实时展示检索、规划、生成等步骤进度。 详见[RAG · bl knowledge chat](../capabilities/agent-infrastructure/rag.md#bl-knowledge-chat)。
-   新增 `bailian-cli-core` 新增 workspace 级知识 API 类型与端点：`KnowledgeSearchRequest` / `KnowledgeSearchResponse`、`KnowledgeChatRequest` / `KnowledgeChatStreamChunk` / `KnowledgeChatMessage` / `KnowledgeChatContentPart`，以及 `knowledgeSearchEndpoint` / `knowledgeChatEndpoint`。
-   新增 `kscli` 现已包含 `search` 和 `chat` 命令。
-   变更 `bl knowledge retrieve` 描述中已标记为废弃，请改用 `bl knowledge search`。 详见[RAG · retrieve 迁移说明](../capabilities/agent-infrastructure/rag.md#bl-knowledge-retrieve)。
-   变更 `kscli` README（中英文）更新，以 `search` 和 `chat` 为主推命令，`retrieve` 标记为废弃。

<a id="release-1-5-0"></a>

<a id="1-5-0"></a>

### 1.5.0

2026-07-01

##### 模型微调

-   新增 模型精调：`bl finetune` 支持创建、列出、查询、观察、取消训练任务；拉取训练日志；列出 checkpoint；将 checkpoint 导出为可部署模型；查询训练能力（按模型或按训练类型）。支持 `sft`、`sft-lora`、`dpo`、`dpo-lora`、`cpt` 训练类型。 详见[模型微调](../capabilities/training-deployment/finetune.md)。

##### 模型部署

-   新增 模型部署：`bl deploy` 支持创建、列出、查询、更新（限流）、扩缩容、删除部署；列出可部署模型与套餐。 详见[模型部署](../capabilities/training-deployment/deploy.md)。

##### 数据集管理

-   新增 数据集管理：`bl dataset` 支持上传、列出、查询、删除数据集文件，并新增 `bl dataset validate` 在上传前本地校验 `.jsonl`（ChatML / DPO / CPT 格式）。 详见[数据集管理](../capabilities/training-deployment/dataset.md)。

##### 用量与配额

-   新增 Token Plan 管理：`bl token-plan` 支持列出订阅座位、添加成员、批量分配座位、为座位创建 API Key。 详见[用量与配额 · Token Plan](../capabilities/platform-management/usage-quota.md#token-plan)。

##### 配置与工具

-   新增 自动更新检查：命令执行完成后，CLI 会（节流地）检查 npm 上是否有新版本并提示 `Update available`；若与稳定版存在大版本差距则自动升级。`--quiet` 或执行 `bl update` 时跳过。 详见[配置与工具 · bl update](../capabilities/platform-management/config.md#bl-update)。
-   新增 可组合包：`bailian-cli-runtime`（CLI 框架）与 `bailian-cli-commands`（命令库）现在与 `bailian-cli-core` 一起发布，并在其之上新增了同家族 CLI `knowledge-studio-cli`（`kscli`）。`bl` 行为保持不变。
-   废弃 移除 `bl config export-schema` 命令（原用于把 CLI 命令导出为 Anthropic/OpenAI 兼容的 JSON tool schema）。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   修复 控制台网关类命令（`bl console call` 等）在网关返回非字符串 `errorCode` 时，现在会给出可读的错误信息，而不是 `[object Object]`。 详见[配置与工具 · bl console call](../capabilities/platform-management/config.md#bl-console-call)。

<a id="release-1-4-2"></a>

<a id="1-4-2"></a>

### 1.4.2

2026-06-24

##### 文本对话与全模态

-   新增 `bl omni --list-voices` 无需 API key 即可打印内置输出音色列表（ID、名称、描述、语言）并退出。内置音色表从 6 个扩展到 17 个，新增 Dylan、Sunny、Kiki 等方言音色。 详见[文本对话与全模态 · bl omni](../capabilities/model-invocation/text-chat.md#bl-omni)。
-   变更 `bl omni` 默认 `--voice` 改为 `Tina`（原为 `Cherry`）。`--voice` 帮助文案改为指向 `--list-voices`，不再内联列出全部音色。 详见[文本对话与全模态 · bl omni](../capabilities/model-invocation/text-chat.md#bl-omni)。

##### 语音合成与识别

-   变更 `bl speech synthesize --list-voices` 输出及缺少 `--voice` 时的提示中，新增官方 CosyVoice 音色文档链接。 详见[语音合成与识别 · bl speech synthesize](../capabilities/model-invocation/speech.md#bl-speech-synthesize)。
-   修复 `bl speech synthesize` 修正 `cosyvoice-v3-flash` 内置音色 ID，由 `longanhuan` 改为 `longanhuan_v3`。 详见[语音合成与识别 · bl speech synthesize](../capabilities/model-invocation/speech.md#bl-speech-synthesize)。

##### 安装与鉴权

-   变更 Agent skill 配置指引新增 console 站点选择说明（`--console-site domestic` / `international`），适用于 console 登录与网关类命令。 详见[安装与鉴权](../getting-started/installation.md)。

<a id="release-1-4-1"></a>

<a id="1-4-1"></a>

### 1.4.1

2026-06-22

##### 视频生成与编辑

-   变更 视频生成默认升级到 HappyHorse 1.1 模型，画面质量更佳。如需使用 1.0 模型，可通过 `--model` 指定。 详见[视频生成与编辑 · bl video generate](../capabilities/model-invocation/video.md#bl-video-generate)。

##### 配置与工具

-   变更 `bl update` 现在会把 agent skill 同步更新到全部 agent 应用（Claude Code、Cursor 等），即使 CLI 已是最新版本也会刷新 skill。 详见[配置与工具 · bl update](../capabilities/platform-management/config.md#bl-update)。

<a id="release-1-4-0"></a>

<a id="1-4-0"></a>

### 1.4.0

2026-06-17

##### 配置与工具

-   新增 控制台网关支持多 region 与多站点：`cn-beijing` 与 `ap-southeast-1`，各含国内与海外站点变体，并新增 `switchAgent` 委托访问。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   新增 新增全局标志 `--console-region`、`--console-site`、`--console-switch-agent`；`bl console call` 另外新增 `--site` 与 `--switch-agent`。 详见[配置与工具 · bl console call](../capabilities/platform-management/config.md#bl-console-call)。
-   新增 `bl auth login --base-url <url>`：使用 API Key 登录时可指定 base URL。 详见[配置与工具 · bl auth login](../capabilities/platform-management/config.md#bl-auth-login)。
-   变更 全部 CLI 文案统一为英文。
-   变更 `bl advisor recommend` 内部意图 / 排序模型由 `qwen-turbo` 升级为 `qwen-flash`。 详见[配置与工具 · bl advisor recommend](../capabilities/platform-management/config.md#bl-advisor-recommend)。
-   变更 优化 `usage`、`quota`、`workspace` 命令的 JSON 输出。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   变更 配置文件中的 `base_url` 现在优先级高于环境变量 `DASHSCOPE_BASE_URL`。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   变更 `bl config show` 现在展示 `config.json` 中的全部字段（敏感值已脱敏）。 详见[配置与工具 · bl config show](../capabilities/platform-management/config.md#bl-config-show)。
-   废弃 移除遗留的 `region` 配置字段及其相关选项。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   废弃 清理 `model list` 命令移除后遗留的无效代码。
-   修复 当控制台会话未登录或已过期时，CLI 现在会给出明确的登录提示，不再是笼统的网关错误。 详见[配置与工具](../capabilities/platform-management/config.md)。

##### 文本对话与全模态

-   新增 `bl omni` 新增 `--voice` 选项（Chelsie、Cherry、Ethan、Serena、Sunny、Tina，默认 Cherry）。 详见[文本对话与全模态 · bl omni](../capabilities/model-invocation/text-chat.md#bl-omni)。

##### 视频生成与编辑

-   修复 修正 `bl video` 命令 `--resolution` / `--ratio` / `--duration` 的帮助文案。 详见[视频生成与编辑](../capabilities/model-invocation/video.md)。

<a id="release-1-3-3"></a>

<a id="1-3-3"></a>

### 1.3.3

2026-06-16

##### 知识库

-   变更 `bl knowledge retrieve --help` 现在明确指出 `--api-key` 是推荐的鉴权方式；AK/SK 相关选项已标注废弃并引导使用 `--api-key`。 详见[知识库 · retrieve 迁移说明](../capabilities/agent-infrastructure/rag.md#bl-knowledge-retrieve)。

##### 配置与工具

-   新增 命令定义新增 `notes` 字段：命令可以附带上下文说明（鉴权要求、废弃提示等），同时展示在 `--help` 输出和生成的命令手册中。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="release-1-3-2"></a>

<a id="1-3-2"></a>

### 1.3.2

2026-06-12

##### 文本对话与全模态

-   修复 修复 `bl omni --audio` 始终返回 HTTP 400 的问题（#54），音频输入现已能正常理解。 详见[文本对话与全模态 · bl omni](../capabilities/model-invocation/text-chat.md#bl-omni)。

<a id="release-1-3-1"></a>

<a id="1-3-1"></a>

### 1.3.1

2026-06-12

##### 配置与工具

-   修复 `bl` 现在会读取 `HTTP_PROXY` / `HTTPS_PROXY` / `NO_PROXY` 环境变量（#35）。Node 内置的 `fetch`（undici）默认忽略代理环境变量，导致 VPN 或公司代理下出现 `ECONNRESET`。现已在启动时根据这些变量安装全局代理 dispatcher，并在 `ECONNRESET` 报错提示中给出 `export HTTPS_PROXY=http://127.0.0.1:<port>` 的指引。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="release-1-3-0"></a>

<a id="1-3-0"></a>

### 1.3.0

2026-06-11

##### 用量与配额

-   新增 **`bl usage free`**：查询全部模型的免费额度（可通过 `--model` 指定模型）。 详见[用量与配额 · bl usage free](../capabilities/platform-management/usage-quota.md#bl-usage-free)。
-   新增 **`bl usage freetier`**：启用（`--on`）或禁用（`--off`）免费额度模型的自动停服。 详见[用量与配额 · bl usage freetier](../capabilities/platform-management/usage-quota.md#bl-usage-freetier)。
-   新增 **`bl usage stats`**：查询模型用量统计（需指定 `--workspace-id`）。 详见[用量与配额 · bl usage stats](../capabilities/platform-management/usage-quota.md#bl-usage-stats)。
-   新增 **`bl quota list`**：查看模型 RPM/TPM 速率限制（支持 `--model` 过滤，`--all` 展示全部）。 详见[用量与配额 · bl quota list](../capabilities/platform-management/usage-quota.md#bl-quota-list)。
-   新增 **`bl quota check`**：查看当前 RPM/TPM 用量与速率限制。 详见[用量与配额 · bl quota check](../capabilities/platform-management/usage-quota.md#bl-quota-check)。
-   新增 **`bl quota history`**：查看配额变更记录，支持分页。 详见[用量与配额 · bl quota history](../capabilities/platform-management/usage-quota.md#bl-quota-history)。
-   新增 **`bl quota request`**：申请模型临时配额提升。 详见[用量与配额 · 限流管理](../capabilities/platform-management/usage-quota.md#%E9%99%90%E6%B5%81%E7%AE%A1%E7%90%86)。

##### 配置与工具

-   新增 `bl workspace list`：列出全部业务空间，包含地域和 endpoint 信息。 详见[配置与工具 · bl workspace list](../capabilities/platform-management/config.md#bl-workspace-list)。
-   变更 凭据解析优先级：显式 API-Key 优先于显式 AK/SK flag，其次自动检测 API-Key，最后回退至配置或环境变量中的 AK/SK。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。
-   变更 `--workspace-id` 仅在 AK/SK 鉴权时必填，API-Key 模式下不再强制要求。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   变更 全部文档中的 API Key 和控制台链接更新为直达密钥管理页面。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。

##### 知识库

-   新增 `bl knowledge retrieve` 新增 API-Key 鉴权（DashScope 网关），与原有 AK/SK 并存，可用时自动优先使用 API-Key。 详见[知识库 · retrieve 迁移说明](../capabilities/agent-infrastructure/rag.md#bl-knowledge-retrieve)。
-   新增 新增检索参数：`--dense-similarity-top-k`、`--sparse-similarity-top-k`、`--rerank-model`、`--rerank-mode`、`--rerank-instruct`，API-Key 与 AK/SK 两条链路均支持。 详见[知识库](../capabilities/agent-infrastructure/rag.md)。
-   新增 `bailian-cli-core` 新增 `DashScopeKnowledgeRetrieveRequest` / `DashScopeKnowledgeRetrieveResponse` 类型及 `knowledgeRetrieveEndpoint` 端点。
-   新增 知识库检索全面 E2E 测试，覆盖两种鉴权路径、dry-run、rerank 参数及错误场景。
-   变更 `--top-k` 标记为废弃，改用 `--rerank-top-n`；使用时输出警告并自动映射。 详见[知识库](../capabilities/agent-infrastructure/rag.md)。
-   变更 `--access-key-id` / `--access-key-secret` 标记为废弃（推荐使用 API-Key）。 详见[知识库](../capabilities/agent-infrastructure/rag.md)。
-   修复 AK/SK 链路 `--rerank` 现在正确设置 `EnableReranking`，而非之前无效的 `Rerank: true` 布尔值。 详见[知识库](../capabilities/agent-infrastructure/rag.md)。

<a id="release-1-2-1"></a>

<a id="1-2-1"></a>

### 1.2.1

2026-06-09

##### MCP & Skill

-   变更 Skill 安装命令从 `npx skills add modelstudioai/skills` 更新为 `npx skills add modelstudioai/cli --all -g`，全部 README 和文档已同步。 详见[安装与鉴权 · 安装 Skills](../getting-started/installation.md#%E5%AE%89%E8%A3%85-skills)。
-   新增 官方 skill（`skills/bailian-cli/`）迁入本仓库，pre-commit 自动生成 reference 文档并同步 SKILL.md 版本号。
-   新增 `bailian-cli` skill 新增中英文双语 README。

##### 配置与工具

-   变更 `bl update` 现在会在 CLI 升级后自动更新 `bailian-cli` agent skill。 详见[配置与工具 · bl update](../capabilities/platform-management/config.md#bl-update)。
-   变更 全仓库 `README_CN.md` 统一重命名为 `README.zh.md`（ISO 639 命名规范）。

<a id="release-1-2-0"></a>

<a id="1-2-0"></a>

### 1.2.0

2026-06-05

##### MCP & Skill

-   新增 `bl mcp` 命令组：`bl mcp list` 列出 MCP 服务器，`bl mcp tools <server>` 查看可用工具，`bl mcp call <server>.<tool>` 通过 `--arg k=v` 或 `--json` 调用工具。 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。
-   修复 MCP 命令现在在参数校验和 dry-run 检查之后才处理鉴权。 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。

##### 配置与工具

-   新增 `bl advisor recommend`：用自然语言描述任务需求，智能推荐最合适的模型，展示上下文窗口、定价及能力详情。 详见[配置与工具 · bl advisor recommend](../capabilities/platform-management/config.md#bl-advisor-recommend)。
-   修复 修复图片 / 视频水印始终开启的问题，现在正确遵守 `bl config set watermark false` 配置。 详见[配置与工具 · bl config set](../capabilities/platform-management/config.md#bl-config-set)。
-   修复 成对 flag（如 `--watermark` / `--no-watermark`）现已正确互斥。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   修复 可选参数为空时 flag 校验不再崩溃。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   安全 凭据不再泄漏到磁盘日志，文件权限已收紧。
-   安全 校验 `base_url` / `console_gateway_url` 为合法 HTTP(S) URL。
-   安全 script/JS `code` 字段强制为字符串字面量（阻止不可信代码 RCE）。
-   安全 URL 路径段已百分号编码，SSE 缓冲区设上限。
-   安全 流水线规划、指针遍历及并发安全加固。
-   变更 全部命令的 flag 默认值文案统一并去重。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   变更 非法 / 未知 flag 名称现在会报明确错误，而非静默忽略。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="release-1-1-3"></a>

<a id="1-1-3"></a>

### 1.1.3

2026-06-02

##### 安装与鉴权

-   新增 `bl auth login --console` 在未配置 DashScope API Key 时会自动获取并保存，一次浏览器登录即可完成 OAuth 与 API Key 配置。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。
-   变更 API Key 校验更稳健：网络 / 401 / 5xx 等瞬时错误会自动重试，单次请求超时上限收紧为 30 秒。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。

<a id="release-1-1-2"></a>

<a id="1-1-2"></a>

### 1.1.2

2026-05-29

##### 视觉理解

-   变更 默认视觉模型由 `qwen-vl` 升级为 `qwen3-vl-plus`，视觉推理与图表 / 文档解析能力更强。 详见[视觉理解 · bl vision describe](../capabilities/model-invocation/vision.md#bl-vision-describe)。

##### 配置与工具

-   修复 修复 1.1.0 开源切换后暴露的 TypeScript / lint 问题。

<a id="release-1-1-1"></a>

<a id="1-1-1"></a>

### 1.1.1

2026-05-29

##### 安装与鉴权

-   维护 本版本仅更新文档，CLI 与 SDK 行为无变化。
-   新增 新增 `INSTALL.md`，提供面向 AI Agent 的安装指引。 详见[安装与鉴权](../getting-started/installation.md)。
-   变更 同步根目录与 `packages/cli` 的 README 互链；中文 README 与英文版对齐。
-   变更 移除 README 中的 unpkg 链接，改用官方来源。

##### 配置与工具

-   变更 `tools/release.mjs` 在发布前会校验根目录与 `packages/cli` 的 README 保持同步。
-   修复 `tools/release.mjs check` 现在会先构建包再执行类型检查，确保 `bailian-cli-core` 在干净检出环境下能正确解析（此前会级联出约 80 个虚假的 TS 错误）。

<a id="release-1-1-0"></a>

<a id="1-1-0"></a>

### 1.1.0

2026-05-28

##### 配置与工具

-   新增 **首次公开发布**：GitHub 上的首次公开发布。本项目此前在内部开发，这是首个以 Apache-2.0 协议开源的版本。
-   新增 **开箱能力**：AI Agent 开箱即可使用模型服务、应用数据、应用构建与工具能力，并可在复杂任务中自动组合调用。
-   新增 **临时文件上传**：默认服务为临时文件上传服务，提供免费临时存储空间，上传本地文件获得 URL（有效期 48 小时）。 详见[配置与工具 · bl file upload](../capabilities/platform-management/config.md#bl-file-upload)。
-   新增 **接口文档**：默认服务为阿里云百炼模型应用 API 调用参考文档，在构建应用的过程中自动为应用集成阿里云百炼模型和应用能力 API。

##### 文本对话与全模态

-   新增 **文本生成**：默认服务为 `qwen3.7-max`，面向智能体时代的旗舰 Max 模型，编程、办公与长周期自主执行能力出色。 详见[文本对话与全模态 · bl text chat](../capabilities/model-invocation/text-chat.md#bl-text-chat)。

##### 语音合成与识别

-   新增 **语音生成**：默认服务为 `cosyvoice-v3-flash`，支持多音色实时流式合成、自然度与情感增强，5-20s 样本即可克隆。 详见[语音合成与识别 · bl speech synthesize](../capabilities/model-invocation/speech.md#bl-speech-synthesize)。
-   新增 **语音识别**：默认服务为 `fun-asr`，支持汉语七大方言与 20+ 口音官话，覆盖 30 种语种。 详见[语音合成与识别 · bl speech recognize](../capabilities/model-invocation/speech.md#bl-speech-recognize)。

##### 图像生成与编辑

-   新增 **图像生成**：默认服务为 `qwen-image-2.0`，图片生成与编辑融合，具备专业文字渲染、真实质感与强语义遵循。 详见[图像生成与编辑 · bl image generate](../capabilities/model-invocation/image.md#bl-image-generate)。
-   新增 **图像编辑**：默认服务为 `qwen-image-2.0`，支持智能编辑与多图合成。 详见[图像生成与编辑 · bl image edit](../capabilities/model-invocation/image.md#bl-image-edit)。

##### 视频生成与编辑

-   新增 **图生视频**：默认服务为 `happyhorse-1.0-i2v`，精准理解文本语义，输出流畅自然的高质量视频。 详见[视频生成与编辑 · bl video generate](../capabilities/model-invocation/video.md#bl-video-generate)。
-   新增 **文生视频**：默认服务为 `happyhorse-1.0-t2v`，高度还原动态画面，细节丰富。 详见[视频生成与编辑 · bl video generate](../capabilities/model-invocation/video.md#bl-video-generate)。
-   新增 **参考生视频**：默认服务为 `happyhorse-1.0-r2v`，支持最多 9 张图片参考，稳定主体与场景保持。 详见[视频生成与编辑 · bl video generate](../capabilities/model-invocation/video.md#bl-video-generate)。
-   新增 **视频编辑**：默认服务为 `happyhorse-1.0-video-edit`，支持自然语言指令编辑视频，最多 5 张图片参考。 详见[视频生成与编辑 · bl video edit](../capabilities/model-invocation/video.md#bl-video-edit)。

##### 视觉理解

-   新增 **视觉理解**：默认服务为 `qwen-vl`，支持长视频分析、图表与文档解析、视觉推理、多语言 OCR。 详见[视觉理解 · bl vision describe](../capabilities/model-invocation/vision.md#bl-vision-describe)。

##### 知识库

-   新增 **知识库**：默认服务为阿里云百炼知识库，支持多模态数据知识库增删改查检索，需 AccessKey 认证。 详见[知识库](../capabilities/agent-infrastructure/rag.md)。

##### Memory

-   新增 **记忆库**：默认服务为阿里云百炼记忆库，跨会话持久化存储，提供个性化连贯对话体验。 详见[Memory](../capabilities/agent-infrastructure/memory.md)。

##### Flow Agent

-   新增 **工作流调用**：默认服务为工作流服务，调用已有的工作流应用服务。 详见[Flow Agent](../capabilities/agent-infrastructure/flow-agent.md)。
-   新增 **智能体调用**：默认服务为智能体服务，调用已有的智能体应用服务。 详见[Flow Agent](../capabilities/agent-infrastructure/flow-agent.md)。

##### 联网搜索

-   新增 **联网搜索**：默认服务为 `bailian_web_search`，实时互联网全栈信息检索，提升回答准确性及时效性。 详见[联网搜索 · bl search web](../capabilities/agent-infrastructure/web-search.md#bl-search-web)。

##### 用量与配额

-   新增 **模型额度查询**：默认服务为模型额度查询，根据模型 id 查询可以使用的免费额度。 详见[用量与配额](../capabilities/platform-management/usage-quota.md)。
