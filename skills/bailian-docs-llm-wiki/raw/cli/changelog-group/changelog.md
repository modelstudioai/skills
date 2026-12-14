---
source_url: https://help.aliyun.com/zh/model-studio/cli/changelog
---

# 更新日志

阿里云百炼 CLI 的版本更新记录

本页按版本记录 CLI 的命令、参数和行为变化，面向开发者与 Agent 查阅；如需按能力浏览，请参见 [CLI 能力参考](../capabilities.md)。

遇到问题或有新想法，欢迎去 [GitHub](https://github.com/modelstudioai/cli/issues) 提交 Issue。阿里云百炼 CLI 的功能更新、优化和问题修复完整记录见 [**CHANGELOG.zh.md**](https://github.com/modelstudioai/cli/blob/main/CHANGELOG.zh.md)。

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

2026-12-01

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

<a id="release-1-28-0"></a>

<a id="1-28-0"></a>

### 1.28.0

2026-09-20

##### Security

新增 新增 Agent 安全命令：`bl agents security overview` 查看最近 24 小时的防护总览，`bl agents security alerts` 查看告警列表，支持按风险等级、资产类型、状态等筛选。 详见[Security · bl agents security overview](../capabilities/agent-infrastructure/security.md#bl-agents-security-overview)。

<a id="release-1-27-0"></a>

<a id="1-27-0"></a>

### 1.27.0

2026-09-18

##### 监控、日志与告警

新增 新增 `bl monitor`、`bl log`、`bl alert` 命令组，支持查看模型调用量、Token 用量、调用日志与配置告警；新增 `bl model search` 按相关度搜索模型目录，`bl model code` 获取 SDK 调用示例代码。 详见[监控、日志与告警 · 日志](../capabilities/platform-management/monitor-log-alert.md#%E6%97%A5%E5%BF%97)。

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

<a id="release-1-24-0"></a>

<a id="1-24-0"></a>

### 1.24.0

2026-09-11

##### Sandbox

新增 新增 Sandbox 沙箱实例与模版生命周期命令。 详见[Sandbox](../capabilities/agent-infrastructure/sandbox.md)。

<a id="release-1-23-0"></a>

<a id="1-23-0"></a>

### 1.23.0

2026-09-10

##### 语音合成与识别

新增 语音识别支持即时热词（`--vocabulary`）与上下文增强（`--context`），新增语音热词表管理命令。 详见[语音合成与识别 · 语音识别](../capabilities/model-invocation/speech.md#%E8%AF%AD%E9%9F%B3%E8%AF%86%E5%88%AB)。

<a id="release-1-22-0"></a>

<a id="1-22-0"></a>

### 1.22.0

2026-09-08

##### Managed Agent

变更 Managed Agent 项目 Build / Publish 流程调整：`project init` 默认在 `./managed-agent` 子目录初始化，`project build` 无需确认，Publish 仍需显式确认。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。

<a id="release-1-21-0"></a>

<a id="1-21-0"></a>

### 1.21.0

2026-09-07

##### Managed Agent

新增 Managed Agent 支持本地目录项目、项目版本管理与 Workbench。 详见[Managed Agent · 项目版本](../capabilities/agent-infrastructure/managed-agent.md#%E9%A1%B9%E7%9B%AE%E7%89%88%E6%9C%AC)。

<a id="release-1-20-0"></a>

<a id="1-20-0"></a>

### 1.20.0

2026-09-03

##### Managed Agent

新增 Managed Agent 新增 AgentStudio 资源操作命令（Agent、Environment、Skill、Vault、Deployment、Session、File）。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。

<a id="release-1-19-0"></a>

<a id="1-19-0"></a>

### 1.19.0

2026-09-01

##### 配置与工具

新增 高风险操作新增确认机制：未加 `--yes` 时阻断执行（退出码 7），`--dry-run` 可预览。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="release-1-18-0"></a>

<a id="1-18-0"></a>

### 1.18.0

2026-08-27

##### 配置与工具

新增 支持 Profile API Key 自动回退。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。

变更 视频生成默认模型升级至 Wan3.0。 详见[视频生成与编辑](../capabilities/model-invocation/video.md)。

<a id="release-1-17-0"></a>

<a id="1-17-0"></a>

### 1.17.0

2026-08-18

##### Managed Agent

新增 Managed Agent 支持原生 Deployment；CLI 支持中英文界面切换。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。

<a id="release-1-16-0"></a>

<a id="1-16-0"></a>

### 1.16.0

2026-08-17

##### RAG

新增 新增知识库全生命周期管理命令。 详见[RAG · 知识库管理](../capabilities/agent-infrastructure/rag.md#%E7%9F%A5%E8%AF%86%E5%BA%93%E7%AE%A1%E7%90%86)。

<a id="release-1-15-0"></a>

<a id="1-15-0"></a>

### 1.15.0

2026-08-14

##### 用量与配额

新增 新增订阅套餐用量视图（`bl usage token-plan`、`bl usage coding-plan`）。 详见[用量与配额 · bl usage token-plan](../capabilities/platform-management/usage-quota.md#bl-usage-token-plan)。

<a id="release-1-14-0"></a>

<a id="1-14-0"></a>

### 1.14.0

2026-08-04

##### 安装与鉴权

新增 支持免 Node.js 的二进制安装与指定版本更新。 详见[安装与鉴权 · 安装 CLI](../getting-started/installation.md#%E5%AE%89%E8%A3%85-cli)。

<a id="2-22-0-2"></a>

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

<a id="2-21-0-2"></a>

### 2.21.0

2026-12-09

##### 视频生成与编辑

-   变更 **视频默认模型（不兼容变更）**：`bl video generate` 和 `bl video ref` 的文生视频、按帧生视频和参考生视频默认使用 HappyWan（`happywan`）。旧版 DashScope 公共域名不支持 HappyWan，CLI 会在上传或提交前报用法错误；请用 `--base-url` 指定与 API Key 地域一致的新业务空间域名，北京地域未配置 base URL 时可设置 `BAILIAN_WORKSPACE_ID`。 详见[视频生成与编辑 · bl video generate](../capabilities/model-invocation/video.md#bl-video-generate)。
-   变更 **异步任务与旧脚本兼容**：使用 HappyWan 或 Prime 执行 `--async` 时，CLI 随任务 ID 返回 `base_url` 和 `config`，查询或下载时分别传给 `--base-url` 和 `--config`。旧脚本可通过 `--model wan3.0-video` 或在 Profile 中指定该模型继续使用万相 3.0；Token Plan 沿用原选模规则，未指定模型且使用万相专属参数时仍选万相 3.0。省略 `--duration` 时使用模型 API 默认值（HappyWan 为智能时长），不再固定 5 秒；HappyWan 的 `--duration` 必须是整数 `-1` 或 `2–45`。 详见[视频生成与编辑 · bl video task get](../capabilities/model-invocation/video.md#bl-video-task-get)。
-   修复 **视频配置**：`--last-frame` 使用 Profile 的图生视频默认模型；`--duration` 帮助说明省略时由模型 API 决定默认值；配置页用占位文字显示默认值，保存时保留未设置字段的空值。 详见[视频生成与编辑](../capabilities/model-invocation/video.md)。
-   修复 **视频 dry-run 与编辑入口**：`video generate` / `ref` / `edit` 的 `--dry-run` 不再上传本地素材；Data URI 输入会脱敏，Token Plan 本地图片预览为脱敏 Data URI（与真实内联发送一致）；多余的 `--image-voice` / `--video-voice` 会报用法错误，不再静默丢弃。`video edit` 接受 `happyhorse-1.0-video-edit` 与 `wan2.7-videoedit`，并拒绝 HappyWan 等生成类模型；Token Plan 允许显式 `--model happywan`，仍拒绝 HappyWan Prime 与旧版 DashScope 公共域名；`happywan-prime-us` 等地区型号复用 HappyWan 的时长校验与 `reference_audio` 组装；旧模型仍会省略 `--duration 0`，不会发送 `duration: 0`。 详见[视频生成与编辑 · bl video edit](../capabilities/model-invocation/video.md#bl-video-edit)。

<a id="2-20-0-2"></a>

### 2.20.0

2026-12-08

##### Managed Agent

-   新增 `bl managed-agent usage`：使用 `bl managed-agent usage summary` 查询工作空间、Agent 或会话的用量汇总，使用 `bl managed-agent usage trend` 查询工作空间或 Agent 的用量趋势。文本输出使用表格，JSON 输出包含完整结果。 详见[Managed Agent · bl managed-agent usage summary](../capabilities/agent-infrastructure/managed-agent.md#bl-managed-agent-usage-summary)。
-   新增 `bl managed-agent agent create --knowledge-application-id`：绑定已发布的知识检索服务，也可以在 `agents.yaml` 中通过 `agents.<key>.knowledge_application_id` 配置。 详见[Managed Agent · bl managed-agent agent create](../capabilities/agent-infrastructure/managed-agent.md#bl-managed-agent-agent-create)。
-   新增 **Session 资源挂载**：使用 `bl managed-agent session create` 或 `bl managed-agent session run` 的 `--resource` 挂载百炼记忆库，也可以在 `agents.yaml` 中配置 Agent 的默认资源。 详见[Managed Agent · bl managed-agent session create](../capabilities/agent-infrastructure/managed-agent.md#bl-managed-agent-session-create)。

<a id="2-19-0-2"></a>

### 2.19.0

2026-12-07

##### 配置与工具

-   变更 **AEM 命令埋点**：将通过 Console 或 OAuth 验证的主账号 ID 写入 `uid`，用于跨设备统计账号 UV。原安装 UUID 改为写入 `device_id`。

<a id="2-18-2-2"></a>

### 2.18.2

2026-12-04

-   新增 `bl finetune mtu`：端到端管理预付费模型训练单元（MTU）。`bl finetune mtu specs` 查询可购规格的容量、库存、支持模型与适配情况；`bl finetune mtu instances list` / `get` 查看持有实例与消耗，`bl finetune mtu usage records` / `total` / `summary` 按规格或实例汇报用量。`bl finetune mtu instances purchase` / `scale` / `renew` / `unsubscribe` 会产生真实计费订单——每个命令先输出计划并要求 `--yes` 确认（`--dry-run` 可只预览不下单）；`purchase --follow` 会轮询订单直至生效。详见[模型微调 · bl finetune mtu](../capabilities/training-deployment/finetune.md#bl-finetune-mtu)。

<a id="2-18-1-2"></a>

### 2.18.1

2026-12-04

-   修复 `bl usage freetier --all`：启用自动停止且未指定 `--model` 时，仅针对有有效免费额度的模型，批量操作不再因无免费额度模型提前中断。
-   修复 **ParseX 帮助**：说明中不再提及预发业务空间域名，与公开 API 面一致。

<a id="2-18-0-2"></a>

### 2.18.0

2026-12-03

-   新增 `bl embedding create`：创建文本或多模态向量（`--text` / `--image` / `--video`）。纯文本默认 `text-embedding-v4`，含媒体时默认 `qwen3-vl-embedding`；多模态融合用 `--fuse`，完整向量用 `--out` / `--output json`。
-   新增 `bl rerank`：对候选文档做文本或多模态重排序（默认 `qwen3-rerank`；另支持 `gte-rerank-v2`、`qwen3.7-text-rerank`、`qwen3-vl-rerank`）。文档可通过可重复的 `--document` 或 `--documents-file` 传入。
-   新增 `bl text chat` **内置工具**：`--builtin-tool` 启用 Responses 工具（`web_search`、`web_extractor`、`code_interpreter`、`web_search_image`、`image_search`）；Chat 侧映射 `web_search` 与 `code_interpreter`。Responses 专用 `--image` 会把 `input_image` 挂到最后一条用户消息。
-   新增 `bl vision describe` **OCR 任务**：`--ocr-task` 切换到 DashScope 原生 OCR 接口，支持内置任务（`advanced_recognition`、`key_information_extraction`、`table_parsing`、`document_parsing`、`formula_recognition`、`text_recognition`、`multi_lan`）。OCR 默认模型为 `qwen-vl-ocr`；不带 `--ocr-task` 的普通描述行为不变。
-   变更 **鉴权推荐**：欢迎横幅、恢复提示、配置 UI 与文档优先推荐 `bl auth login --oauth`。缺少模型 API Key 时仍引导 `--api-key` / `DASHSCOPE_API_KEY`（OAuth 不会发放推理密钥）；控制台浏览器登录保留为兼容备选。
-   变更 `BAILIAN_PRE` **预发路由**：设置 `BAILIAN_PRE=1` 时，CLI 将已知的 DashScope、batch DashScope 与工作空间 MaaS 主机改写为预发对应域名，入口不再拦截命令；预发后端未就绪时按普通请求错误暴露。例外：`finetune rl` / `opd` 在 `BAILIAN_PRE` 下仍走沙箱 SDK 自带的线上管理面网关。

<a id="2-17-0-2"></a>

### 2.17.0

2026-12-03

-   新增 **模型评测**：新增 `bl eval` 命令，覆盖评测对象、基线、评测维度、任务、基线任务、报告、用例、标注、分桶和排行榜。
-   新增 **评测数据集**：新增按 schema 的本地校验，以及 `bl dataset create` / `bl dataset publish` 生命周期命令；扩展数据集组筛选和版本状态轮询，支持完整评测工作流。
-   修复 **评测任务安全**：校验合并后的配置与基线选择，按场景应用默认并发，并跨全部分页查找评测对象。
-   修复 **异步操作**：在途请求现在受超时与中断控制；失败或过期任务不再误报成功。
-   修复 **评测数据集处理**：修复空行附近的采样校验，检查未采样记录的媒体引用，按目录匹配媒体路径，并避免同步将大型上传文件读入内存。

<a id="2-16-0-2"></a>

### 2.16.0

2026-12-01

##### 配置与工具

-   新增 **阿里云 OAuth 登录**：`bl auth login --oauth` 使用阿里云账号登录（默认中国站；国际站使用 `--console-site international`），控制台会话与 OpenAPI 凭证自动续期。OAuth 凭证与 API Key、控制台、AK/SK 凭证可共存。`--no-browser` 打印授权地址，在其他设备授权后粘贴完整回调 URL 即可完成登录，不监听本地端口。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。
-   变更 `bl auth generate-access-token`：AK/SK 参数改为可选，命令复用已保存的 OpenAPI 凭证（含 OAuth 托管会话）；仅在未保存凭证时才需要 `--access-key-id` / `--access-key-secret`。 详见[配置与工具 · bl auth generate-access-token](../capabilities/platform-management/config.md#bl-auth-generate-access-token)。
-   变更 `bl auth status`：展示阿里云 OAuth 会话与 OAuth 托管的控制台/OpenAPI 凭证。 详见[配置与工具 · bl auth status](../capabilities/platform-management/config.md#bl-auth-status)。

##### 用量与配额

-   修复 **Token Plan 国际站路由**：`bl token-plan` 命令识别国际站 Model Studio Endpoint（`modelstudio.ap-southeast-1.aliyuncs.com`），正确路由到国际站 OpenAPI 主机，不再因地域预设误判。 详见[用量与配额](../capabilities/platform-management/usage-quota.md)。

<a id="2-15-1-2"></a>

### 2.15.1

2026-12-02

##### 模型部署

-   新增 `bl deploy price`：新增控制台专属部署询价命令，覆盖六种计费方案——`lora` / `cu` / `ptu` 按目录单价、`tpm-mu` / `mu` 按预付费或后付费订单询价、`ptu-v2` 按控制台预置吞吐订单询价（kTPM ×1000，含预付费按天与 8 小时时段）。参数与控制台创建页表单对齐，出价、配额约束与错误门控均与控制台一致。 详见[模型部署 · bl deploy price](../capabilities/training-deployment/deploy.md#bl-deploy-price)。

##### 模型微调

-   新增 **训练单元（MTU）计费**：`bl finetune price --mtu-spec-code` 改为按训练单元后付费询价（`--unit-count`、`--duration-hours`，单价为每单元每小时）；此模式下不再需要 `--datasets`。 详见[模型微调 · bl finetune price](../capabilities/training-deployment/finetune.md#bl-finetune-price)。
-   新增 **视觉与混训估价参数**：`bl finetune price` 新增 `--max-pixels`、`--max-steps`、`--max-token-length` 与 `--mixed-strategy code:ratio,...`，使估价与计划创建任务参数一致。图片模型（wan2.7-image\*）与训练轮数无关；服务端无法预估某配置时，费用字段省略，以实际账单为准。 详见[模型微调 · bl finetune price](../capabilities/training-deployment/finetune.md#bl-finetune-price)。
-   变更 **精调费用兜底价**：模型目录缺少 ft 价格时（如 CosyVoice），`bl finetune fee` / `get` / `watch` 回退到控制台单价计算，不再直接省略费用。 详见[模型微调 · bl finetune get](../capabilities/training-deployment/finetune.md#bl-finetune-get)。
-   变更 **MTU 计费任务**：`bl finetune watch` / `get` 对 MTU 计费任务不再按 Token 估算费用（其费用按训练单元计）。 详见[模型微调 · bl finetune watch](../capabilities/training-deployment/finetune.md#bl-finetune-watch)。

<a id="2-15-0-2"></a>

### 2.15.0

2026-12-01

##### Connector

-   新增 **连接器工具**：`bl connector tools --query` 查找工作空间中的连接器工具和已授权实例；`bl connector schema` 查看所选工具的入参，`bl connector call` 在所选实例上执行工具。 详见[Connector](../capabilities/agent-infrastructure/connector.md)。

<a id="2-14-1-2"></a>

### 2.14.1

2026-12-01

##### 模型微调

-   新增 **超参来源**：`bl finetune <modality> create` 输出新增 `parameter_sources`，逐个超参标明取值来源：显式指定、参数配置默认值或推荐值、训练选项默认值、训练 Profile 默认值。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   新增 **估价参数**：`bl finetune price` 新增 `--batch-size` 与 `--max-length`，使估价与计划创建任务参数一致；结果新增估价所用的 `hyper_parameters`。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   变更 `batch_size` **校验**：参数配置声明为整数输入时，`bl finetune text create` 会拒绝不是正的 2 的幂的 `batch_size`。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   变更 **RL** `max_prompt_length`：`bl finetune rl run` 在合并 YAML 与 `--hp` 后校验 `max_prompt_length >= max_length` 并拒绝；`--dry-run` 同样生效。 详见[模型微调](../capabilities/training-deployment/finetune.md)。

##### 数据集管理

-   变更 **数据集上传上限**：文本、CPT、decision、TTS 微调数据集上限改为 300 MB（原 200 MB）；图像、视频 ZIP 改为 1 GB（原 2 GB）。未传 `--schema` 时，从 ZIP 内第一条 `data.jsonl` 记录识别内容；识别失败时请传 `--schema image|video`。适用于 `bl dataset upload` 与 `bl dataset validate`。 详见[数据集管理](../capabilities/training-deployment/dataset.md)。
-   修复 **数据集上传报错**：服务端返回 `failed_uploads` 时，`bl dataset upload` 会报出被拒文件、服务端错误码与被拒数量；未返回文件 ID 时列出响应字段结构。超限报错给出精确的文件大小与上限；不支持的格式会带出文件名。 详见[数据集管理](../capabilities/training-deployment/dataset.md)。

##### 配置与工具

-   变更 **工作空间提示**：`--workspace-id` 未匹配到可访问工作空间时，错误提示会列出请求的 ID、命中数量及最多 10 个可访问的工作空间 ID。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="2-14-0-2"></a>

### 2.14.0

2026-11-27

##### MCP & Skill

-   新增 新增 `bl mcp get` 查看 MCP 服务详情；自定义服务支持增删改，官方及自定义服务支持批量启停，`bl mcp tool search/list/call` 可通过 OpenAPI 管理工具。 详见[MCP & Skill · bl mcp get](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-get)。
-   新增 新增 `bl skill search` 搜索官方和工作空间私有 Skill，支持选择 Agent 和安装范围；云端 Skill 支持固定版本、预览更新差异和离线移除。 详见[MCP & Skill · bl skill search](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-search)。
-   变更 变更 `bl mcp list` 改用普通百炼 API Key，结果包含本地 Agent 注册信息。**（不兼容变更，需调整现有用法）** 详见[MCP & Skill · bl mcp list](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-list)。
-   变更 变更 `bl skill list` / `bl skill update` 默认使用云端目录；原有 OSS 脚本改用 `bl skill list --source oss` / `bl skill update --all`。**（不兼容变更，需调整现有用法）** 详见[MCP & Skill · bl skill list](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-list)。
-   变更 变更 `bl mcp connect` / `bl skill add` 默认自动开通未启用的 MCP 服务，可能产生费用；可用 `--dry-run` 预览，或用 `--and-activate=false` / `--with-mcp false` 跳过。 详见[MCP & Skill · bl mcp connect](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-connect)。
-   修复 修复 `bl mcp tools` 读取后续分页，工具较多时也能列出完整清单。 详见[MCP & Skill · bl mcp tools](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-tools)。

<a id="2-13-0-2"></a>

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

<a id="2-12-0-2"></a>

### 2.12.0

2026-11-25

##### 视频生成与编辑

-   新增 新增 `bl video retalk`：根据驱动音频生成人像口型视频（固定模型 `videoretalk`，仅北京）。需提供 `--video` 与 `--audio`（URL 或本地路径）；多人视频可选 `--ref-image` / `--face-threshold`；音频长于视频时可使用 `--video-extension`。 详见[视频生成与编辑](../capabilities/model-invocation/video.md#bl-video-retalk)。
-   新增 新增 `bl video style`：按 8 种预设风格转换视频（固定模型 `video-style-transform`，仅北京），通过 `--style` `0`–`7` 指定；输入为公网视频 URL；可选 `--fps`、`--animate-emotion`、`--min-len`、`--super-resolution`。基于提示词的编辑仍使用 `bl video edit`。 详见[视频生成与编辑](../capabilities/model-invocation/video.md#bl-video-style)。

##### 语音合成与识别

-   变更 默认 TTS 模型改为 `qwen-audio-3.1-tts-flash`（原 `cosyvoice-v3-flash`）。`bl speech synthesize` 与 Profile `default_speech_model` 未指定时使用新默认；音色 ID 仍与模型绑定，CosyVoice 音色需显式指定 `--model cosyvoice-v3-flash`。 详见[语音合成与识别 · bl speech synthesize](../capabilities/model-invocation/speech.md#bl-speech-synthesize)。

<a id="2-11-2-2"></a>

### 2.11.2

2026-11-24

##### 模型微调

-   新增 新增决策模型精调流水线：`bl dataset generate` 依据 `workload.json` 业务配置生成带标注的决策训练样本；`bl dataset split` 将已标注 JSONL 切分为训练集与评估集；`bl finetune decision create` 提交决策模型精调（LoRA / efficient\_sft）；`bl dataset validate` 支持决策样本格式校验。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   新增 新增 `bl finetune train-options`，从控制台查询模型的动态训练选项，包括选项定义、默认值和合法组合。`training_options: null` 表示模型无需训练选项；`--training-type` 默认 `sft`。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   新增 `bl finetune text create` 新增 `--modality` 和 `--reasoning-mode`，适用于配置了动态训练选项的模型。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   新增 `bl finetune params` 和 `bl finetune text create` 新增精调参数预检：控制台登录态可用时自动补齐训练选项默认值，并在提交前拦截非法取值或组合；无登录态时降级为警告并原样透传服务端。`bl finetune params` 的 JSON 输出新增 `precheck` 字段，用于说明预检是否执行。 详见[模型微调 · bl finetune params](../capabilities/training-deployment/finetune.md#bl-finetune-params)。

<a id="2-11-1-2"></a>

### 2.11.1

2026-11-24

##### 配置与工具

-   修复 修复符号链接下载目标：文件下载会穿过符号链接写入真实文件，并保留链接本身，不再把链接替换为普通文件。 详见[配置与工具 · 通用工具](../capabilities/platform-management/config.md#%E9%80%9A%E7%94%A8%E5%B7%A5%E5%85%B7)。

##### 语音合成与识别

-   修复 修复 `bl speech generate` 下载失败恢复：音频已生成但落盘失败时，错误提示会带上可重新下载的地址，无需重新生成。 详见[语音合成与识别](../capabilities/model-invocation/speech.md)。

<a id="2-11-0-2"></a>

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

<a id="2-10-5-2"></a>

### 2.10.5

2026-11-23

##### 模型部署

-   新增 新增 `bl deploy router` 命令组，管理后付费模型路由（`plan=mr`）：`versions` 列出可用版本、支持的策略与候选模型；`create` 通过 `--name`、`--route-version`、`--strategy`（`EFFECT_FIRST` / `COST_FIRST`）和 `--candidates` 创建，创建后立即 RUNNING；`list` / `get` 查询路由，`get` 校验 `plan=mr`；`update` 更新 RUNNING 路由的指定字段并保留未提供字段，`--candidates` 替换整个候选列表；`delete` 确认后永久删除，RUNNING 路由无需先停机。 详见[模型部署 · bl deploy router create](../capabilities/training-deployment/deploy.md#bl-deploy-router-create)。
-   新增 新增 `bl deploy capacity auto-renew enable` / `disable`，通过 `--cycle Day` 和 `--auto-renewal-duration` 开启或关闭单个预付费容量实例的自动续费；均为高风险计费操作，支持试运行预览与实例能力预检，8 小时闲时实例不支持。 详见[模型部署 · bl deploy capacity auto-renew enable](../capabilities/training-deployment/deploy.md#bl-deploy-capacity-auto-renew-enable)。
-   新增 新增 8 小时闲时容量：`bl deploy capacity create` 和 `bl deploy text create --plan ptu` 支持 `--pricing-cycle Hour --duration 8 --auto-renewal false`；PTU 还须指定 `--service-tier ptu_default`。售卖时段（UTC+8 22:00–24:00）与模型支持由服务端校验；闲时实例不可变配、续订、自动续费、释放或退订，到期自动失效。 详见[模型部署 · bl deploy capacity create](../capabilities/training-deployment/deploy.md#bl-deploy-capacity-create)。
-   变更 变更 PTU 思考输出容量：`bl deploy text create --thinking-output-tpm` 不再在本地对 PTU 拒绝，是否支持由模型决定并由服务端校验。 详见[模型部署 · bl deploy text create](../capabilities/training-deployment/deploy.md#bl-deploy-text-create)。
-   变更 变更部署删除：`bl deploy delete` 识别模型路由（`plan=mr`），允许 RUNNING 路由无需停机即可删除。 详见[模型部署 · bl deploy delete](../capabilities/training-deployment/deploy.md#bl-deploy-delete)。

<a id="2-10-4-2"></a>

### 2.10.4

2026-11-20

##### 模型微调

-   新增 新增 `bl finetune rl` 命令组，覆盖百炼强化学习训练的端到端链路：`authorize` 检查准入白名单、服务关联角色与业务开通状态，绝不自动创建角色，缺失时中止并给出双语手动授权指引；`run` 通过 flag 或 YAML 规格提交训练任务并打包 Rollout/Reward 函数代码，在托管 OS 沙箱 Python 运行时内执行（仅 macOS/Linux），创建任务消耗计费的 MTU 算力；`get` / `list` / `watch` / `logs` / `cancel` / `delete` 经共享 fine-tunes 后端管理任务。 详见[模型微调 · bl finetune rl run](../capabilities/training-deployment/finetune.md#bl-finetune-rl-run)。
-   新增 新增 `bl finetune opd` 命令组，使用平台登记的教师模型进行纯模型在线蒸馏：支持 `authorize` / `run` / `params` / `get` / `watch` / `logs` / `cancel` / `delete`，`run` 可用 `--dry-run` 预览任务规格，`params` 查询学生基座模型支持的超参数。 详见[模型微调 · bl finetune opd run](../capabilities/training-deployment/finetune.md#bl-finetune-opd-run)。
-   新增 新增 `bl finetune runtime prepare` / `doctor` / `clean` 命令，管理 RL/OPD 沙箱运行时：`prepare` 按多源清单下载固定版本 CPython + dashscope 运行时并逐源 SHA256 校验；`doctor` 验证沙箱隔离并探测宿主出站网络可达性；`clean` 回收孤儿任务目录与旧版本运行时。 详见[模型微调 · bl finetune runtime prepare](../capabilities/training-deployment/finetune.md#bl-finetune-runtime-prepare)。
-   新增 新增沙箱网络拒绝提示：连接级网络拒绝（`EPERM` / `EACCES` / `ENETUNREACH` / `EHOSTUNREACH`）给出双语提示，说明执行环境可能阻断出站网络，并引导放行网络、改在普通终端执行或设置 `HTTPS_PROXY`。 详见[模型微调 · bl finetune rl run](../capabilities/training-deployment/finetune.md#bl-finetune-rl-run)。
-   变更 变更代理环境变量：大写变量未设置时，小写 `http_proxy` / `https_proxy` / `no_proxy` 作为兜底生效，大写仍优先。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="2-10-3-2"></a>

### 2.10.3

2026-11-18

##### 配置与工具

-   修复 修复 `bl workspace list` 现在返回全部可访问的业务空间，不再只返回网关默认的第一页（10 个）。遥测、告警、日志、数据集、文件与部署命令使用的控制台工作空间解析同样覆盖第一页之外的空间。 详见[配置与工具 · bl workspace list](../capabilities/platform-management/config.md#bl-workspace-list)。

<a id="2-10-2-2"></a>

### 2.10.2

2026-11-17

##### 监控、日志与告警

-   变更 变更 `bl monitor delivery enable` 与 `bl log audit/inference enable` 不再自动创建服务关联角色，改为检查角色状态，缺失时以双语指引中止并指向模型可观测文档，避免静默授予跨服务权限。 详见[监控、日志与告警 · bl monitor delivery enable](../capabilities/platform-management/monitor-log-alert.md#bl-monitor-delivery-enable)。

<a id="2-10-1-2"></a>

### 2.10.1

2026-11-13

##### 配置与工具

-   修复 **输出格式**：`--output` 仅接受 `text` 或 `json`，其他取值会在命令执行前报错。详见[配置与工具 · 输出与诊断](../capabilities/platform-management/config.md#%E8%BE%93%E5%87%BA%E4%B8%8E%E8%AF%8A%E6%96%AD)。
-   修复 **API Key 登录**：密钥校验现在遵循已配置的请求超时，不会再被固定的短时限提前中断；实际等待时间跟随配置的请求超时。

##### 用量与配额

-   修复 **免费额度试运行**：`bl usage free` 与 `bl usage freetier` 在尚未解析出模型列表时，试运行结果会明确标注范围为全部模型且尚未解析，避免被当成已确定的模型集合。详见[用量与配额 · 用量统计](../capabilities/platform-management/usage-quota.md#%E7%94%A8%E9%87%8F%E7%BB%9F%E8%AE%A1)。

<a id="2-10-0-2"></a>

### 2.10.0

2026-11-13

##### Flow Agent

-   新增 **命令组**：新增 `bl flow-agent`，通过控制台网关管理智能体与工作流。
-   新增 **智能体管理**：支持 create / get / update / publish / delete / copy / versions；`delete` 为高风险操作，需 `--yes`。详见[Flow Agent · bl flow-agent create](../capabilities/agent-infrastructure/flow-agent.md#bl-flow-agent-create)。
-   新增 **工作流画布**：支持 get / save / publish / export；`save` 整幅替换草稿并带乐观锁版本，`publish` 按控制台编辑器逻辑规范化触发器。详见[Flow Agent · bl flow-agent workflow get](../capabilities/agent-infrastructure/flow-agent.md#bl-flow-agent-workflow-get)。
-   新增 智能体配置更新先读取当前草稿，再合并 `--model` / `--instructions` / `--config-json` / `--config-file`。 详见[Flow Agent](../capabilities/agent-infrastructure/flow-agent.md)。
-   新增 `bl flow-agent list --type workflow` 按控制台排除法列出工作流。 详见[Flow Agent · bl flow-agent list](../capabilities/agent-infrastructure/flow-agent.md#bl-flow-agent-list)。
-   废弃 `bl app call` / `bl app list` 已废弃，将在后续版本移除。请改用 `bl flow-agent call` / `bl flow-agent list`。 详见[Flow Agent · bl flow-agent call](../capabilities/agent-infrastructure/flow-agent.md#bl-flow-agent-call)。

<a id="2-9-0-2"></a>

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

<a id="2-8-6-2"></a>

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

<a id="2-8-5-2"></a>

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

<a id="2-8-4-2"></a>

### 2.8.4

2026-11-06

##### 模型微调

-   新增 新增 `bl finetune params`，查询基础模型的训练超参配置，支持 `--training-type`、`--param-type`、`--mtu-spec-code` 筛选及 `--modality` / `--reasoning-mode` 动态训练选项。 详见[模型微调 · bl finetune params](../capabilities/training-deployment/finetune.md#bl-finetune-params)。
-   新增 新增 `bl finetune metrics`，查询微调任务的训练指标，支持 `--page` / `--page-size` 显式分页。 详见[模型微调 · bl finetune metrics](../capabilities/training-deployment/finetune.md#bl-finetune-metrics)。

<a id="2-8-3-2"></a>

### 2.8.3

2026-11-06

##### 联网搜索

-   新增 `bl search web` 新增模型搜索模式（`--mode model`），并改为默认实现：通过 Chat Completions 的 `enable_search` 由模型联网作答；`--mode mcp` 仍调用 DashScope MCP WebSearch 服务。 详见[联网搜索 · bl search web](../capabilities/agent-infrastructure/web-search.md#bl-search-web)。

##### 文本对话与全模态

-   新增 `bl text chat` 新增 `--enable-search`，支持模型内置联网搜索；qwen3.8-max 默认开启，可用 `--enable-search false` 关闭。 详见[文本对话与全模态 · bl text chat](../capabilities/model-invocation/text-chat.md#bl-text-chat)。

##### 配置与工具

-   变更 Profile 可按搜索模式（`model` / `mcp`）声明凭证，切换搜索模式时自动选择对应 Profile 凭证。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。

<a id="2-8-2-2"></a>

### 2.8.2

2026-11-04

##### 配置与工具

维护 完善 CLI 使用统计。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="2-8-1-2"></a>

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

<a id="2-8-0-2"></a>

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

<a id="2-7-2-2"></a>

### 2.7.2

2026-10-30

##### 图像生成与编辑

-   新增 `bl image generate`、`bl image edit`、`bl video generate`、`bl speech synthesize` 和 `bl speech recognize` 新增 `--model auto`，通过百炼自研 MCP 实现 AIGC 模型自动路由。 详见[图像生成与编辑 · bl image generate](../capabilities/model-invocation/image.md#bl-image-generate)。

##### MCP & Skill

-   变更 自研 SSE MCP 客户端替换为官方 MCP SDK。 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。

<a id="2-7-1-2"></a>

### 2.7.1

2026-10-29

##### 用量与配额

-   修复 `bl usage token-plan` 支持展示接口返回的全部配额窗口；JSON 输出新增 `hasQuotaData`，用于区分无配额数据与正常结果。 详见[用量与配额 · bl usage token-plan](../capabilities/platform-management/usage-quota.md#bl-usage-token-plan)。

<a id="2-7-0-2"></a>

### 2.7.0

2026-10-29

##### ParseX 文档解析

-   新增 新增 `bl parsex parse submit/result`，支持文档及音视频解析、结果查询和 Markdown 输出。 详见[ParseX 文档解析 · bl parsex parse submit](../capabilities/agent-infrastructure/parsex.md#bl-parsex-parse-submit)。
-   新增 新增 `bl parsex extract submit/result`，支持按 JSON Schema 从文档或已有解析结果中抽取字段，并返回原文引用。 详见[ParseX 文档解析 · bl parsex extract submit](../capabilities/agent-infrastructure/parsex.md#bl-parsex-extract-submit)。

##### 配置与工具

-   新增 `bl config show` 展示 API Key 与 Base URL 的生效来源，两者来自不同配置源时给出提示。 详见[配置与工具 · bl config show](../capabilities/platform-management/config.md#bl-config-show)。
-   修复 修复 `bl auth login` 在 MaaS Endpoint 上拒绝有效工作空间 API Key 的问题。 详见[配置与工具 · bl auth login](../capabilities/platform-management/config.md#bl-auth-login)。
-   修复 API Key 校验保留服务端及网络错误，不再把全部失败统一报告为 Key 无效。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。

<a id="2-6-2-2"></a>

### 2.6.2

2026-10-28

##### 监控、日志与告警

-   变更 `bl alert`、`bl monitor` 和 `bl log` 的业务结果统一默认 JSON，即使 Profile 配置为 text。依赖文本输出的脚本需显式传入 `--output text` 或设置 `DASHSCOPE_OUTPUT=text`。 详见[监控、日志与告警 · 日志](../capabilities/platform-management/monitor-log-alert.md#%E6%97%A5%E5%BF%97)。
-   修复 遥测命令根据选定空间自动解析控制台身份，预检、业务请求、异步轮询及后续请求使用同一身份，修复 `--workspace-id` 过滤失效及跨空间结果异常。 详见[监控、日志与告警](../capabilities/platform-management/monitor-log-alert.md)。
-   修复 审计日志规范化时间、模型、请求 ID、工作空间及用量字段，修复缺失字段、NaN 时间及异常计数展示，并拒绝空间不匹配的审计结果。 详见[监控、日志与告警 · 日志](../capabilities/platform-management/monitor-log-alert.md#%E6%97%A5%E5%BF%97)。
-   修复 `log audit count` 和 `log inference count` 使用对应列表接口的 `totalCount`，修复列表非空而计数为 0 的问题。 详见[监控、日志与告警 · 日志](../capabilities/platform-management/monitor-log-alert.md#%E6%97%A5%E5%BF%97)。
-   修复 推理计数保留多模型、多 API Key 过滤，去重后按单值组合查询并汇总；支持异步轮询，仅全部成功后输出。 详见[监控、日志与告警](../capabilities/platform-management/monitor-log-alert.md)。
-   修复 dry-run 展示工作空间身份解析计划和实际计数请求组合，不发送业务请求。 详见[监控、日志与告警](../capabilities/platform-management/monitor-log-alert.md)。

<a id="2-6-1-2"></a>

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

<a id="2-6-0-2"></a>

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

<a id="2-5-1-2"></a>

### 2.5.1

2026-10-23

##### 安装与鉴权

-   新增 控制台登录支持 `--no-browser` 手动打开登录地址，以及 `--token-stdin` 从标准输入导入并校验控制台凭证。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。
-   新增 支持声明 Agent 来源、Skill 名称和版本；未声明来源记为未知。 详见[安装与鉴权](../getting-started/installation.md)。
-   修复 修复浏览器快速回调时的登录完成判定；未收到凭证时明确报告超时。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。

##### 配置与工具

-   修复 修复控制台凭证刷新的地域选择，刷新后验证请求成功再保存凭证。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。

<a id="2-5-0-2"></a>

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

<a id="2-4-0-2"></a>

### 2.4.0

2026-10-19

##### Managed Agent

-   新增 Managed Agent 新增 Memory Store、记忆内容和历史版本管理，并可将记忆挂载到 Session。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。
-   新增 新增工作空间级 Webhook 管理：创建、更新、启停、测试、重置签名密钥和查询投递事件。 详见[Managed Agent · Webhook](../capabilities/agent-infrastructure/managed-agent.md#webhook)。
-   新增 创建 Agent 时可通过 `--environment`、`--vault` 和 `--mcp` 绑定默认 Environment、Vault 及 MCP 市场服务。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。
-   新增 创建 Session、运行 Session 和创建 Deployment 时可重复传入 `--environment_variables KEY=VALUE`。 详见[Managed Agent · Deployment](../capabilities/agent-infrastructure/managed-agent.md#deployment)。

<a id="2-3-3-2"></a>

### 2.3.3

2026-10-19

##### 配置与工具

-   修复 修复二进制 CLI 的模型 API 请求失败问题，包括语音和视频生成。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   修复 修复核心 API 长请求在配置的 `--timeout` 前提前超时的问题；补充流式响应空闲保护，并在流结束时释放连接。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   修复 控制台登录后或执行 `bl auth status` 时，若未配置模型 API Key，会提示模型调用仍需配置 Key。 详见[配置与工具 · bl auth status](../capabilities/platform-management/config.md#bl-auth-status)。

##### 安装与鉴权

-   修复 修复 Windows 打开浏览器时控制台登录链接的查询参数丢失问题。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。

<a id="2-3-2-2"></a>

### 2.3.2

2026-10-16

##### 安装与鉴权

-   修复 `bl update` 在升级失败或无法获取最新版本时返回非零退出码，便于脚本和 Agent 识别失败。 详见[安装与鉴权 · 安装 CLI](../getting-started/installation.md#%E5%AE%89%E8%A3%85-cli)。

<a id="2-3-1-2"></a>

### 2.3.1

2026-10-16

##### 配置与工具

-   修复 设置超过 300 秒的请求超时后，不再被默认的响应头超时提前中断。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="2-3-0-2"></a>

### 2.3.0

2026-10-14

##### 配置与工具

-   新增 新增 Pi 支持：`bl config agent` 和 `bl mcp connect` / `bl mcp disconnect` 支持 `--agent pi`。 详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。
-   修复 支持在完整命令路径前使用全局参数，例如 `bl --config token-plan auth status`；命令专属参数和鉴权参数需放在路径后。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。
-   修复 帮助和版本查询会校验已传入的参数；未知参数、缺少参数值或参数值非法时返回用法错误退出码 2，解析错误提示跟随 Profile 语言。 详见[配置与工具 · 配置管理](../capabilities/platform-management/config.md#%E9%85%8D%E7%BD%AE%E7%AE%A1%E7%90%86)。
-   修复 本地文件上传到临时 OSS 时，`--timeout` 可设置传输超时。 详见[配置与工具 · 通用工具](../capabilities/platform-management/config.md#%E9%80%9A%E7%94%A8%E5%B7%A5%E5%85%B7)。

<a id="2-2-2-2"></a>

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

<a id="2-2-1-2"></a>

### 2.2.1

2026-10-12

##### 配置与工具

-   修复 `bl config agent --agent hermes` 改为写入 Hermes 实际读取的位置：`$HERMES_HOME/config.yaml`，或平台原生默认路径（Windows 为 `%LOCALAPPDATA%\hermes`，其他平台为 `~/.hermes`）。 详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。

<a id="2-2-0-2"></a>

### 2.2.0

2026-10-12

##### 用量与配额

-   变更 `bl usage token-plan` 只展示月度额度（使用百分比与重置时间），不再显示 5 小时和 1 周窗口。 详见[用量与配额 · bl usage token-plan](../capabilities/platform-management/usage-quota.md#bl-usage-token-plan)。

<a id="2-1-0-2"></a>

### 2.1.0

2026-09-28

##### 模型微调

新增 `bl finetune text create` 新增任务名、优先级、LoRA、评估、Checkpoint 保存、数据集切分与数据增强等高级参数；`bl finetune get` 返回更完整的任务元数据与超参数。 详见[模型微调 · bl finetune text create](../capabilities/training-deployment/finetune.md#bl-finetune-text-create)。

修复 修复 Windows 下 Skill 安装：兼容传统路径长度限制，运行中的 Agent 占用目录时原地更新已安装的 Skill。 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。

<a id="2-0-1-2"></a>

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

<a id="2-0-0-2"></a>

### 2.0.0

2026-09-22

##### MCP & Skill

-   新增 `bl mcp connect`：把百炼 MCP 服务注册进 Agent 原生配置，支持 streamable-http 与 SSE，可指定单个 Agent 或 `--agent all`（Codex、Claude Code、Cursor、Qoder、Qwen Code、Gemini、OpenCode 等）；不覆盖非 CLI 管理的同名配置 详见[MCP & Skill · bl mcp connect](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-connect)。
-   新增 `bl mcp disconnect`：移除 CLI 注册的 MCP 配置，已被修改的注册项会保留并按冲突报告 详见[MCP & Skill · bl mcp disconnect](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-disconnect)。
-   新增 Skill 安装与更新扩展到 WorkBuddy、Trae CLI 与 DeepSeek DSH，`bl skill init`、`bl skill add`、`bl skill update`、`bl skill remove` 支持 `--dry-run` 预览 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。

<a id="1-28-0-2"></a>

### 1.28.0

2026-09-20

##### Security

新增 新增 Agent 安全命令：`bl agents security overview` 查看最近 24 小时的防护总览，`bl agents security alerts` 查看告警列表，支持按风险等级、资产类型、状态等筛选。 详见[Security · bl agents security overview](../capabilities/agent-infrastructure/security.md#bl-agents-security-overview)。

<a id="1-27-0-2"></a>

### 1.27.0

2026-09-18

##### 监控、日志与告警

新增 新增 `bl monitor`、`bl log`、`bl alert` 命令组，支持查看模型调用量、Token 用量、调用日志与配置告警；新增 `bl model search` 按相关度搜索模型目录，`bl model code` 获取 SDK 调用示例代码。 详见[监控、日志与告警 · 日志](../capabilities/platform-management/monitor-log-alert.md#%E6%97%A5%E5%BF%97)。

<a id="1-26-0-2"></a>

### 1.26.0

2026-09-17

##### 安装与鉴权

变更 简化认证方式：默认推荐控制台登录，需要时可自动创建普通 API Key；API Key 保存前自动校验并自动选择可用地域。已有普通 API Key 和 Token Plan 订阅 Key 统一使用 `bl auth login --api-key` 登录。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。

<a id="1-25-0-2"></a>

### 1.25.0

2026-09-14

##### 用量与配额

新增 新增 Token Plan harness 权益额度查询（`bl token-plan harness-quota`）。 详见[用量与配额 · bl token-plan harness-quota](../capabilities/platform-management/usage-quota.md#bl-token-plan-harness-quota)。

<a id="1-24-0-2"></a>

### 1.24.0

2026-09-11

##### Sandbox

新增 新增 Sandbox 沙箱实例与模版生命周期命令。 详见[Sandbox](../capabilities/agent-infrastructure/sandbox.md)。

<a id="1-23-0-2"></a>

### 1.23.0

2026-09-10

##### 语音合成与识别

新增 语音识别支持即时热词（`--vocabulary`）与上下文增强（`--context`），新增语音热词表管理命令。 详见[语音合成与识别 · 语音识别](../capabilities/model-invocation/speech.md#%E8%AF%AD%E9%9F%B3%E8%AF%86%E5%88%AB)。

<a id="1-22-0-2"></a>

### 1.22.0

2026-09-08

##### Managed Agent

变更 Managed Agent 项目 Build / Publish 流程调整：`project init` 默认在 `./managed-agent` 子目录初始化，`project build` 无需确认，Publish 仍需显式确认。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。

<a id="1-21-0-2"></a>

### 1.21.0

2026-09-07

##### Managed Agent

新增 Managed Agent 支持本地目录项目、项目版本管理与 Workbench。 详见[Managed Agent · 项目版本](../capabilities/agent-infrastructure/managed-agent.md#%E9%A1%B9%E7%9B%AE%E7%89%88%E6%9C%AC)。

<a id="1-20-0-2"></a>

### 1.20.0

2026-09-03

##### Managed Agent

新增 Managed Agent 新增 AgentStudio 资源操作命令（Agent、Environment、Skill、Vault、Deployment、Session、File）。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。

<a id="1-19-0-2"></a>

### 1.19.0

2026-09-01

##### 配置与工具

新增 高风险操作新增确认机制：未加 `--yes` 时阻断执行（退出码 7），`--dry-run` 可预览。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="1-18-0-2"></a>

### 1.18.0

2026-08-27

##### 配置与工具

新增 支持 Profile API Key 自动回退。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。

变更 视频生成默认模型升级至 Wan3.0。 详见[视频生成与编辑](../capabilities/model-invocation/video.md)。

<a id="1-17-0-2"></a>

### 1.17.0

2026-08-18

##### Managed Agent

新增 Managed Agent 支持原生 Deployment；CLI 支持中英文界面切换。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。

<a id="1-16-0-2"></a>

### 1.16.0

2026-08-17

##### RAG

新增 新增知识库全生命周期管理命令。 详见[RAG · 知识库管理](../capabilities/agent-infrastructure/rag.md#%E7%9F%A5%E8%AF%86%E5%BA%93%E7%AE%A1%E7%90%86)。

<a id="1-15-0-2"></a>

### 1.15.0

2026-08-14

##### 用量与配额

新增 新增订阅套餐用量视图（`bl usage token-plan`、`bl usage coding-plan`）。 详见[用量与配额 · bl usage token-plan](../capabilities/platform-management/usage-quota.md#bl-usage-token-plan)。

<a id="1-14-0-2"></a>

### 1.14.0

2026-08-04

##### 安装与鉴权

新增 支持免 Node.js 的二进制安装与指定版本更新。 详见[安装与鉴权 · 安装 CLI](../getting-started/installation.md#%E5%AE%89%E8%A3%85-cli)。

<a id="2-21-0-3"></a>

### 2.21.0

2026-12-09

##### 视频生成与编辑

-   变更 **视频默认模型（不兼容变更）**：`bl video generate` 和 `bl video ref` 的文生视频、按帧生视频和参考生视频默认使用 HappyWan（`happywan`）。旧版 DashScope 公共域名不支持 HappyWan，CLI 会在上传或提交前报用法错误；请用 `--base-url` 指定与 API Key 地域一致的新业务空间域名，北京地域未配置 base URL 时可设置 `BAILIAN_WORKSPACE_ID`。 详见[视频生成与编辑 · bl video generate](../capabilities/model-invocation/video.md#bl-video-generate)。
-   变更 **异步任务与旧脚本兼容**：使用 HappyWan 或 Prime 执行 `--async` 时，CLI 随任务 ID 返回 `base_url` 和 `config`，查询或下载时分别传给 `--base-url` 和 `--config`。旧脚本可通过 `--model wan3.0-video` 或在 Profile 中指定该模型继续使用万相 3.0；Token Plan 沿用原选模规则，未指定模型且使用万相专属参数时仍选万相 3.0。省略 `--duration` 时使用模型 API 默认值（HappyWan 为智能时长），不再固定 5 秒；HappyWan 的 `--duration` 必须是整数 `-1` 或 `2–45`。 详见[视频生成与编辑 · bl video task get](../capabilities/model-invocation/video.md#bl-video-task-get)。
-   修复 **视频配置**：`--last-frame` 使用 Profile 的图生视频默认模型；`--duration` 帮助说明省略时由模型 API 决定默认值；配置页用占位文字显示默认值，保存时保留未设置字段的空值。 详见[视频生成与编辑](../capabilities/model-invocation/video.md)。
-   修复 **视频 dry-run 与编辑入口**：`video generate` / `ref` / `edit` 的 `--dry-run` 不再上传本地素材；Data URI 输入会脱敏，Token Plan 本地图片预览为脱敏 Data URI（与真实内联发送一致）；多余的 `--image-voice` / `--video-voice` 会报用法错误，不再静默丢弃。`video edit` 接受 `happyhorse-1.0-video-edit` 与 `wan2.7-videoedit`，并拒绝 HappyWan 等生成类模型；Token Plan 允许显式 `--model happywan`，仍拒绝 HappyWan Prime 与旧版 DashScope 公共域名；`happywan-prime-us` 等地区型号复用 HappyWan 的时长校验与 `reference_audio` 组装；旧模型仍会省略 `--duration 0`，不会发送 `duration: 0`。 详见[视频生成与编辑 · bl video edit](../capabilities/model-invocation/video.md#bl-video-edit)。

<a id="2-20-0-3"></a>

### 2.20.0

2026-12-08

##### Managed Agent

-   新增 `bl managed-agent usage`：使用 `bl managed-agent usage summary` 查询工作空间、Agent 或会话的用量汇总，使用 `bl managed-agent usage trend` 查询工作空间或 Agent 的用量趋势。文本输出使用表格，JSON 输出包含完整结果。 详见[Managed Agent · bl managed-agent usage summary](../capabilities/agent-infrastructure/managed-agent.md#bl-managed-agent-usage-summary)。
-   新增 `bl managed-agent agent create --knowledge-application-id`：绑定已发布的知识检索服务，也可以在 `agents.yaml` 中通过 `agents.<key>.knowledge_application_id` 配置。 详见[Managed Agent · bl managed-agent agent create](../capabilities/agent-infrastructure/managed-agent.md#bl-managed-agent-agent-create)。
-   新增 **Session 资源挂载**：使用 `bl managed-agent session create` 或 `bl managed-agent session run` 的 `--resource` 挂载百炼记忆库，也可以在 `agents.yaml` 中配置 Agent 的默认资源。 详见[Managed Agent · bl managed-agent session create](../capabilities/agent-infrastructure/managed-agent.md#bl-managed-agent-session-create)。

<a id="2-19-0-3"></a>

### 2.19.0

2026-12-07

##### 配置与工具

-   变更 **AEM 命令埋点**：将通过 Console 或 OAuth 验证的主账号 ID 写入 `uid`，用于跨设备统计账号 UV。原安装 UUID 改为写入 `device_id`。

<a id="2-18-2-3"></a>

### 2.18.2

2026-12-04

-   新增 `bl finetune mtu`：端到端管理预付费模型训练单元（MTU）。`bl finetune mtu specs` 查询可购规格的容量、库存、支持模型与适配情况；`bl finetune mtu instances list` / `get` 查看持有实例与消耗，`bl finetune mtu usage records` / `total` / `summary` 按规格或实例汇报用量。`bl finetune mtu instances purchase` / `scale` / `renew` / `unsubscribe` 会产生真实计费订单——每个命令先输出计划并要求 `--yes` 确认（`--dry-run` 可只预览不下单）；`purchase --follow` 会轮询订单直至生效。详见[模型微调 · bl finetune mtu](../capabilities/training-deployment/finetune.md#bl-finetune-mtu)。

<a id="2-18-1-3"></a>

### 2.18.1

2026-12-04

-   修复 `bl usage freetier --all`：启用自动停止且未指定 `--model` 时，仅针对有有效免费额度的模型，批量操作不再因无免费额度模型提前中断。
-   修复 **ParseX 帮助**：说明中不再提及预发业务空间域名，与公开 API 面一致。

<a id="2-18-0-3"></a>

### 2.18.0

2026-12-03

-   新增 `bl embedding create`：创建文本或多模态向量（`--text` / `--image` / `--video`）。纯文本默认 `text-embedding-v4`，含媒体时默认 `qwen3-vl-embedding`；多模态融合用 `--fuse`，完整向量用 `--out` / `--output json`。
-   新增 `bl rerank`：对候选文档做文本或多模态重排序（默认 `qwen3-rerank`；另支持 `gte-rerank-v2`、`qwen3.7-text-rerank`、`qwen3-vl-rerank`）。文档可通过可重复的 `--document` 或 `--documents-file` 传入。
-   新增 `bl text chat` **内置工具**：`--builtin-tool` 启用 Responses 工具（`web_search`、`web_extractor`、`code_interpreter`、`web_search_image`、`image_search`）；Chat 侧映射 `web_search` 与 `code_interpreter`。Responses 专用 `--image` 会把 `input_image` 挂到最后一条用户消息。
-   新增 `bl vision describe` **OCR 任务**：`--ocr-task` 切换到 DashScope 原生 OCR 接口，支持内置任务（`advanced_recognition`、`key_information_extraction`、`table_parsing`、`document_parsing`、`formula_recognition`、`text_recognition`、`multi_lan`）。OCR 默认模型为 `qwen-vl-ocr`；不带 `--ocr-task` 的普通描述行为不变。
-   变更 **鉴权推荐**：欢迎横幅、恢复提示、配置 UI 与文档优先推荐 `bl auth login --oauth`。缺少模型 API Key 时仍引导 `--api-key` / `DASHSCOPE_API_KEY`（OAuth 不会发放推理密钥）；控制台浏览器登录保留为兼容备选。
-   变更 `BAILIAN_PRE` **预发路由**：设置 `BAILIAN_PRE=1` 时，CLI 将已知的 DashScope、batch DashScope 与工作空间 MaaS 主机改写为预发对应域名，入口不再拦截命令；预发后端未就绪时按普通请求错误暴露。例外：`finetune rl` / `opd` 在 `BAILIAN_PRE` 下仍走沙箱 SDK 自带的线上管理面网关。

<a id="2-17-0-3"></a>

### 2.17.0

2026-12-03

-   新增 **模型评测**：新增 `bl eval` 命令，覆盖评测对象、基线、评测维度、任务、基线任务、报告、用例、标注、分桶和排行榜。
-   新增 **评测数据集**：新增按 schema 的本地校验，以及 `bl dataset create` / `bl dataset publish` 生命周期命令；扩展数据集组筛选和版本状态轮询，支持完整评测工作流。
-   修复 **评测任务安全**：校验合并后的配置与基线选择，按场景应用默认并发，并跨全部分页查找评测对象。
-   修复 **异步操作**：在途请求现在受超时与中断控制；失败或过期任务不再误报成功。
-   修复 **评测数据集处理**：修复空行附近的采样校验，检查未采样记录的媒体引用，按目录匹配媒体路径，并避免同步将大型上传文件读入内存。

<a id="2-16-0-3"></a>

### 2.16.0

2026-12-01

##### 配置与工具

-   新增 **阿里云 OAuth 登录**：`bl auth login --oauth` 使用阿里云账号登录（默认中国站；国际站使用 `--console-site international`），控制台会话与 OpenAPI 凭证自动续期。OAuth 凭证与 API Key、控制台、AK/SK 凭证可共存。`--no-browser` 打印授权地址，在其他设备授权后粘贴完整回调 URL 即可完成登录，不监听本地端口。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。
-   变更 `bl auth generate-access-token`：AK/SK 参数改为可选，命令复用已保存的 OpenAPI 凭证（含 OAuth 托管会话）；仅在未保存凭证时才需要 `--access-key-id` / `--access-key-secret`。 详见[配置与工具 · bl auth generate-access-token](../capabilities/platform-management/config.md#bl-auth-generate-access-token)。
-   变更 `bl auth status`：展示阿里云 OAuth 会话与 OAuth 托管的控制台/OpenAPI 凭证。 详见[配置与工具 · bl auth status](../capabilities/platform-management/config.md#bl-auth-status)。

##### 用量与配额

-   修复 **Token Plan 国际站路由**：`bl token-plan` 命令识别国际站 Model Studio Endpoint（`modelstudio.ap-southeast-1.aliyuncs.com`），正确路由到国际站 OpenAPI 主机，不再因地域预设误判。 详见[用量与配额](../capabilities/platform-management/usage-quota.md)。

<a id="2-15-1-3"></a>

### 2.15.1

2026-12-02

##### 模型部署

-   新增 `bl deploy price`：新增控制台专属部署询价命令，覆盖六种计费方案——`lora` / `cu` / `ptu` 按目录单价、`tpm-mu` / `mu` 按预付费或后付费订单询价、`ptu-v2` 按控制台预置吞吐订单询价（kTPM ×1000，含预付费按天与 8 小时时段）。参数与控制台创建页表单对齐，出价、配额约束与错误门控均与控制台一致。 详见[模型部署 · bl deploy price](../capabilities/training-deployment/deploy.md#bl-deploy-price)。

##### 模型微调

-   新增 **训练单元（MTU）计费**：`bl finetune price --mtu-spec-code` 改为按训练单元后付费询价（`--unit-count`、`--duration-hours`，单价为每单元每小时）；此模式下不再需要 `--datasets`。 详见[模型微调 · bl finetune price](../capabilities/training-deployment/finetune.md#bl-finetune-price)。
-   新增 **视觉与混训估价参数**：`bl finetune price` 新增 `--max-pixels`、`--max-steps`、`--max-token-length` 与 `--mixed-strategy code:ratio,...`，使估价与计划创建任务参数一致。图片模型（wan2.7-image\*）与训练轮数无关；服务端无法预估某配置时，费用字段省略，以实际账单为准。 详见[模型微调 · bl finetune price](../capabilities/training-deployment/finetune.md#bl-finetune-price)。
-   变更 **精调费用兜底价**：模型目录缺少 ft 价格时（如 CosyVoice），`bl finetune fee` / `get` / `watch` 回退到控制台单价计算，不再直接省略费用。 详见[模型微调 · bl finetune get](../capabilities/training-deployment/finetune.md#bl-finetune-get)。
-   变更 **MTU 计费任务**：`bl finetune watch` / `get` 对 MTU 计费任务不再按 Token 估算费用（其费用按训练单元计）。 详见[模型微调 · bl finetune watch](../capabilities/training-deployment/finetune.md#bl-finetune-watch)。

<a id="2-15-0-3"></a>

### 2.15.0

2026-12-01

##### Connector

-   新增 **连接器工具**：`bl connector tools --query` 查找工作空间中的连接器工具和已授权实例；`bl connector schema` 查看所选工具的入参，`bl connector call` 在所选实例上执行工具。 详见[Connector](../capabilities/agent-infrastructure/connector.md)。

<a id="2-14-1-3"></a>

### 2.14.1

2026-12-01

##### 模型微调

-   新增 **超参来源**：`bl finetune <modality> create` 输出新增 `parameter_sources`，逐个超参标明取值来源：显式指定、参数配置默认值或推荐值、训练选项默认值、训练 Profile 默认值。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   新增 **估价参数**：`bl finetune price` 新增 `--batch-size` 与 `--max-length`，使估价与计划创建任务参数一致；结果新增估价所用的 `hyper_parameters`。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   变更 `batch_size` **校验**：参数配置声明为整数输入时，`bl finetune text create` 会拒绝不是正的 2 的幂的 `batch_size`。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   变更 **RL** `max_prompt_length`：`bl finetune rl run` 在合并 YAML 与 `--hp` 后校验 `max_prompt_length >= max_length` 并拒绝；`--dry-run` 同样生效。 详见[模型微调](../capabilities/training-deployment/finetune.md)。

##### 数据集管理

-   变更 **数据集上传上限**：文本、CPT、decision、TTS 微调数据集上限改为 300 MB（原 200 MB）；图像、视频 ZIP 改为 1 GB（原 2 GB）。未传 `--schema` 时，从 ZIP 内第一条 `data.jsonl` 记录识别内容；识别失败时请传 `--schema image|video`。适用于 `bl dataset upload` 与 `bl dataset validate`。 详见[数据集管理](../capabilities/training-deployment/dataset.md)。
-   修复 **数据集上传报错**：服务端返回 `failed_uploads` 时，`bl dataset upload` 会报出被拒文件、服务端错误码与被拒数量；未返回文件 ID 时列出响应字段结构。超限报错给出精确的文件大小与上限；不支持的格式会带出文件名。 详见[数据集管理](../capabilities/training-deployment/dataset.md)。

##### 配置与工具

-   变更 **工作空间提示**：`--workspace-id` 未匹配到可访问工作空间时，错误提示会列出请求的 ID、命中数量及最多 10 个可访问的工作空间 ID。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="2-14-0-3"></a>

### 2.14.0

2026-11-27

##### MCP & Skill

-   新增 新增 `bl mcp get` 查看 MCP 服务详情；自定义服务支持增删改，官方及自定义服务支持批量启停，`bl mcp tool search/list/call` 可通过 OpenAPI 管理工具。 详见[MCP & Skill · bl mcp get](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-get)。
-   新增 新增 `bl skill search` 搜索官方和工作空间私有 Skill，支持选择 Agent 和安装范围；云端 Skill 支持固定版本、预览更新差异和离线移除。 详见[MCP & Skill · bl skill search](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-search)。
-   变更 变更 `bl mcp list` 改用普通百炼 API Key，结果包含本地 Agent 注册信息。**（不兼容变更，需调整现有用法）** 详见[MCP & Skill · bl mcp list](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-list)。
-   变更 变更 `bl skill list` / `bl skill update` 默认使用云端目录；原有 OSS 脚本改用 `bl skill list --source oss` / `bl skill update --all`。**（不兼容变更，需调整现有用法）** 详见[MCP & Skill · bl skill list](../capabilities/agent-infrastructure/mcp-skill.md#bl-skill-list)。
-   变更 变更 `bl mcp connect` / `bl skill add` 默认自动开通未启用的 MCP 服务，可能产生费用；可用 `--dry-run` 预览，或用 `--and-activate=false` / `--with-mcp false` 跳过。 详见[MCP & Skill · bl mcp connect](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-connect)。
-   修复 修复 `bl mcp tools` 读取后续分页，工具较多时也能列出完整清单。 详见[MCP & Skill · bl mcp tools](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-tools)。

<a id="2-13-0-3"></a>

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

<a id="2-12-0-3"></a>

### 2.12.0

2026-11-25

##### 视频生成与编辑

-   新增 新增 `bl video retalk`：根据驱动音频生成人像口型视频（固定模型 `videoretalk`，仅北京）。需提供 `--video` 与 `--audio`（URL 或本地路径）；多人视频可选 `--ref-image` / `--face-threshold`；音频长于视频时可使用 `--video-extension`。 详见[视频生成与编辑](../capabilities/model-invocation/video.md#bl-video-retalk)。
-   新增 新增 `bl video style`：按 8 种预设风格转换视频（固定模型 `video-style-transform`，仅北京），通过 `--style` `0`–`7` 指定；输入为公网视频 URL；可选 `--fps`、`--animate-emotion`、`--min-len`、`--super-resolution`。基于提示词的编辑仍使用 `bl video edit`。 详见[视频生成与编辑](../capabilities/model-invocation/video.md#bl-video-style)。

##### 语音合成与识别

-   变更 默认 TTS 模型改为 `qwen-audio-3.1-tts-flash`（原 `cosyvoice-v3-flash`）。`bl speech synthesize` 与 Profile `default_speech_model` 未指定时使用新默认；音色 ID 仍与模型绑定，CosyVoice 音色需显式指定 `--model cosyvoice-v3-flash`。 详见[语音合成与识别 · bl speech synthesize](../capabilities/model-invocation/speech.md#bl-speech-synthesize)。

<a id="2-11-2-3"></a>

### 2.11.2

2026-11-24

##### 模型微调

-   新增 新增决策模型精调流水线：`bl dataset generate` 依据 `workload.json` 业务配置生成带标注的决策训练样本；`bl dataset split` 将已标注 JSONL 切分为训练集与评估集；`bl finetune decision create` 提交决策模型精调（LoRA / efficient\_sft）；`bl dataset validate` 支持决策样本格式校验。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   新增 新增 `bl finetune train-options`，从控制台查询模型的动态训练选项，包括选项定义、默认值和合法组合。`training_options: null` 表示模型无需训练选项；`--training-type` 默认 `sft`。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   新增 `bl finetune text create` 新增 `--modality` 和 `--reasoning-mode`，适用于配置了动态训练选项的模型。 详见[模型微调](../capabilities/training-deployment/finetune.md)。
-   新增 `bl finetune params` 和 `bl finetune text create` 新增精调参数预检：控制台登录态可用时自动补齐训练选项默认值，并在提交前拦截非法取值或组合；无登录态时降级为警告并原样透传服务端。`bl finetune params` 的 JSON 输出新增 `precheck` 字段，用于说明预检是否执行。 详见[模型微调 · bl finetune params](../capabilities/training-deployment/finetune.md#bl-finetune-params)。

<a id="2-11-1-3"></a>

### 2.11.1

2026-11-24

##### 配置与工具

-   修复 修复符号链接下载目标：文件下载会穿过符号链接写入真实文件，并保留链接本身，不再把链接替换为普通文件。 详见[配置与工具 · 通用工具](../capabilities/platform-management/config.md#%E9%80%9A%E7%94%A8%E5%B7%A5%E5%85%B7)。

##### 语音合成与识别

-   修复 修复 `bl speech generate` 下载失败恢复：音频已生成但落盘失败时，错误提示会带上可重新下载的地址，无需重新生成。 详见[语音合成与识别](../capabilities/model-invocation/speech.md)。

<a id="2-11-0-3"></a>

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

<a id="2-10-5-3"></a>

### 2.10.5

2026-11-23

##### 模型部署

-   新增 新增 `bl deploy router` 命令组，管理后付费模型路由（`plan=mr`）：`versions` 列出可用版本、支持的策略与候选模型；`create` 通过 `--name`、`--route-version`、`--strategy`（`EFFECT_FIRST` / `COST_FIRST`）和 `--candidates` 创建，创建后立即 RUNNING；`list` / `get` 查询路由，`get` 校验 `plan=mr`；`update` 更新 RUNNING 路由的指定字段并保留未提供字段，`--candidates` 替换整个候选列表；`delete` 确认后永久删除，RUNNING 路由无需先停机。 详见[模型部署 · bl deploy router create](../capabilities/training-deployment/deploy.md#bl-deploy-router-create)。
-   新增 新增 `bl deploy capacity auto-renew enable` / `disable`，通过 `--cycle Day` 和 `--auto-renewal-duration` 开启或关闭单个预付费容量实例的自动续费；均为高风险计费操作，支持试运行预览与实例能力预检，8 小时闲时实例不支持。 详见[模型部署 · bl deploy capacity auto-renew enable](../capabilities/training-deployment/deploy.md#bl-deploy-capacity-auto-renew-enable)。
-   新增 新增 8 小时闲时容量：`bl deploy capacity create` 和 `bl deploy text create --plan ptu` 支持 `--pricing-cycle Hour --duration 8 --auto-renewal false`；PTU 还须指定 `--service-tier ptu_default`。售卖时段（UTC+8 22:00–24:00）与模型支持由服务端校验；闲时实例不可变配、续订、自动续费、释放或退订，到期自动失效。 详见[模型部署 · bl deploy capacity create](../capabilities/training-deployment/deploy.md#bl-deploy-capacity-create)。
-   变更 变更 PTU 思考输出容量：`bl deploy text create --thinking-output-tpm` 不再在本地对 PTU 拒绝，是否支持由模型决定并由服务端校验。 详见[模型部署 · bl deploy text create](../capabilities/training-deployment/deploy.md#bl-deploy-text-create)。
-   变更 变更部署删除：`bl deploy delete` 识别模型路由（`plan=mr`），允许 RUNNING 路由无需停机即可删除。 详见[模型部署 · bl deploy delete](../capabilities/training-deployment/deploy.md#bl-deploy-delete)。

<a id="2-10-4-3"></a>

### 2.10.4

2026-11-20

##### 模型微调

-   新增 新增 `bl finetune rl` 命令组，覆盖百炼强化学习训练的端到端链路：`authorize` 检查准入白名单、服务关联角色与业务开通状态，绝不自动创建角色，缺失时中止并给出双语手动授权指引；`run` 通过 flag 或 YAML 规格提交训练任务并打包 Rollout/Reward 函数代码，在托管 OS 沙箱 Python 运行时内执行（仅 macOS/Linux），创建任务消耗计费的 MTU 算力；`get` / `list` / `watch` / `logs` / `cancel` / `delete` 经共享 fine-tunes 后端管理任务。 详见[模型微调 · bl finetune rl run](../capabilities/training-deployment/finetune.md#bl-finetune-rl-run)。
-   新增 新增 `bl finetune opd` 命令组，使用平台登记的教师模型进行纯模型在线蒸馏：支持 `authorize` / `run` / `params` / `get` / `watch` / `logs` / `cancel` / `delete`，`run` 可用 `--dry-run` 预览任务规格，`params` 查询学生基座模型支持的超参数。 详见[模型微调 · bl finetune opd run](../capabilities/training-deployment/finetune.md#bl-finetune-opd-run)。
-   新增 新增 `bl finetune runtime prepare` / `doctor` / `clean` 命令，管理 RL/OPD 沙箱运行时：`prepare` 按多源清单下载固定版本 CPython + dashscope 运行时并逐源 SHA256 校验；`doctor` 验证沙箱隔离并探测宿主出站网络可达性；`clean` 回收孤儿任务目录与旧版本运行时。 详见[模型微调 · bl finetune runtime prepare](../capabilities/training-deployment/finetune.md#bl-finetune-runtime-prepare)。
-   新增 新增沙箱网络拒绝提示：连接级网络拒绝（`EPERM` / `EACCES` / `ENETUNREACH` / `EHOSTUNREACH`）给出双语提示，说明执行环境可能阻断出站网络，并引导放行网络、改在普通终端执行或设置 `HTTPS_PROXY`。 详见[模型微调 · bl finetune rl run](../capabilities/training-deployment/finetune.md#bl-finetune-rl-run)。
-   变更 变更代理环境变量：大写变量未设置时，小写 `http_proxy` / `https_proxy` / `no_proxy` 作为兜底生效，大写仍优先。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="2-10-3-3"></a>

### 2.10.3

2026-11-18

##### 配置与工具

-   修复 修复 `bl workspace list` 现在返回全部可访问的业务空间，不再只返回网关默认的第一页（10 个）。遥测、告警、日志、数据集、文件与部署命令使用的控制台工作空间解析同样覆盖第一页之外的空间。 详见[配置与工具 · bl workspace list](../capabilities/platform-management/config.md#bl-workspace-list)。

<a id="2-10-2-3"></a>

### 2.10.2

2026-11-17

##### 监控、日志与告警

-   变更 变更 `bl monitor delivery enable` 与 `bl log audit/inference enable` 不再自动创建服务关联角色，改为检查角色状态，缺失时以双语指引中止并指向模型可观测文档，避免静默授予跨服务权限。 详见[监控、日志与告警 · bl monitor delivery enable](../capabilities/platform-management/monitor-log-alert.md#bl-monitor-delivery-enable)。

<a id="2-10-1-3"></a>

### 2.10.1

2026-11-13

##### 配置与工具

-   修复 **输出格式**：`--output` 仅接受 `text` 或 `json`，其他取值会在命令执行前报错。详见[配置与工具 · 输出与诊断](../capabilities/platform-management/config.md#%E8%BE%93%E5%87%BA%E4%B8%8E%E8%AF%8A%E6%96%AD)。
-   修复 **API Key 登录**：密钥校验现在遵循已配置的请求超时，不会再被固定的短时限提前中断；实际等待时间跟随配置的请求超时。

##### 用量与配额

-   修复 **免费额度试运行**：`bl usage free` 与 `bl usage freetier` 在尚未解析出模型列表时，试运行结果会明确标注范围为全部模型且尚未解析，避免被当成已确定的模型集合。详见[用量与配额 · 用量统计](../capabilities/platform-management/usage-quota.md#%E7%94%A8%E9%87%8F%E7%BB%9F%E8%AE%A1)。

<a id="2-10-0-3"></a>

### 2.10.0

2026-11-13

##### Flow Agent

-   新增 **命令组**：新增 `bl flow-agent`，通过控制台网关管理智能体与工作流。
-   新增 **智能体管理**：支持 create / get / update / publish / delete / copy / versions；`delete` 为高风险操作，需 `--yes`。详见[Flow Agent · bl flow-agent create](../capabilities/agent-infrastructure/flow-agent.md#bl-flow-agent-create)。
-   新增 **工作流画布**：支持 get / save / publish / export；`save` 整幅替换草稿并带乐观锁版本，`publish` 按控制台编辑器逻辑规范化触发器。详见[Flow Agent · bl flow-agent workflow get](../capabilities/agent-infrastructure/flow-agent.md#bl-flow-agent-workflow-get)。
-   新增 智能体配置更新先读取当前草稿，再合并 `--model` / `--instructions` / `--config-json` / `--config-file`。 详见[Flow Agent](../capabilities/agent-infrastructure/flow-agent.md)。
-   新增 `bl flow-agent list --type workflow` 按控制台排除法列出工作流。 详见[Flow Agent · bl flow-agent list](../capabilities/agent-infrastructure/flow-agent.md#bl-flow-agent-list)。
-   废弃 `bl app call` / `bl app list` 已废弃，将在后续版本移除。请改用 `bl flow-agent call` / `bl flow-agent list`。 详见[Flow Agent · bl flow-agent call](../capabilities/agent-infrastructure/flow-agent.md#bl-flow-agent-call)。

<a id="2-9-0-3"></a>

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

<a id="2-8-6-3"></a>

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

<a id="2-8-5-3"></a>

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

<a id="2-8-4-3"></a>

### 2.8.4

2026-11-06

##### 模型微调

-   新增 新增 `bl finetune params`，查询基础模型的训练超参配置，支持 `--training-type`、`--param-type`、`--mtu-spec-code` 筛选及 `--modality` / `--reasoning-mode` 动态训练选项。 详见[模型微调 · bl finetune params](../capabilities/training-deployment/finetune.md#bl-finetune-params)。
-   新增 新增 `bl finetune metrics`，查询微调任务的训练指标，支持 `--page` / `--page-size` 显式分页。 详见[模型微调 · bl finetune metrics](../capabilities/training-deployment/finetune.md#bl-finetune-metrics)。

<a id="2-8-3-3"></a>

### 2.8.3

2026-11-06

##### 联网搜索

-   新增 `bl search web` 新增模型搜索模式（`--mode model`），并改为默认实现：通过 Chat Completions 的 `enable_search` 由模型联网作答；`--mode mcp` 仍调用 DashScope MCP WebSearch 服务。 详见[联网搜索 · bl search web](../capabilities/agent-infrastructure/web-search.md#bl-search-web)。

##### 文本对话与全模态

-   新增 `bl text chat` 新增 `--enable-search`，支持模型内置联网搜索；qwen3.8-max 默认开启，可用 `--enable-search false` 关闭。 详见[文本对话与全模态 · bl text chat](../capabilities/model-invocation/text-chat.md#bl-text-chat)。

##### 配置与工具

-   变更 Profile 可按搜索模式（`model` / `mcp`）声明凭证，切换搜索模式时自动选择对应 Profile 凭证。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。

<a id="2-8-2-3"></a>

### 2.8.2

2026-11-04

##### 配置与工具

维护 完善 CLI 使用统计。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="2-8-1-3"></a>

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

<a id="2-8-0-3"></a>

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

<a id="2-7-2-3"></a>

### 2.7.2

2026-10-30

##### 图像生成与编辑

-   新增 `bl image generate`、`bl image edit`、`bl video generate`、`bl speech synthesize` 和 `bl speech recognize` 新增 `--model auto`，通过百炼自研 MCP 实现 AIGC 模型自动路由。 详见[图像生成与编辑 · bl image generate](../capabilities/model-invocation/image.md#bl-image-generate)。

##### MCP & Skill

-   变更 自研 SSE MCP 客户端替换为官方 MCP SDK。 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。

<a id="2-7-1-3"></a>

### 2.7.1

2026-10-29

##### 用量与配额

-   修复 `bl usage token-plan` 支持展示接口返回的全部配额窗口；JSON 输出新增 `hasQuotaData`，用于区分无配额数据与正常结果。 详见[用量与配额 · bl usage token-plan](../capabilities/platform-management/usage-quota.md#bl-usage-token-plan)。

<a id="2-7-0-3"></a>

### 2.7.0

2026-10-29

##### ParseX 文档解析

-   新增 新增 `bl parsex parse submit/result`，支持文档及音视频解析、结果查询和 Markdown 输出。 详见[ParseX 文档解析 · bl parsex parse submit](../capabilities/agent-infrastructure/parsex.md#bl-parsex-parse-submit)。
-   新增 新增 `bl parsex extract submit/result`，支持按 JSON Schema 从文档或已有解析结果中抽取字段，并返回原文引用。 详见[ParseX 文档解析 · bl parsex extract submit](../capabilities/agent-infrastructure/parsex.md#bl-parsex-extract-submit)。

##### 配置与工具

-   新增 `bl config show` 展示 API Key 与 Base URL 的生效来源，两者来自不同配置源时给出提示。 详见[配置与工具 · bl config show](../capabilities/platform-management/config.md#bl-config-show)。
-   修复 修复 `bl auth login` 在 MaaS Endpoint 上拒绝有效工作空间 API Key 的问题。 详见[配置与工具 · bl auth login](../capabilities/platform-management/config.md#bl-auth-login)。
-   修复 API Key 校验保留服务端及网络错误，不再把全部失败统一报告为 Key 无效。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。

<a id="2-6-2-3"></a>

### 2.6.2

2026-10-28

##### 监控、日志与告警

-   变更 `bl alert`、`bl monitor` 和 `bl log` 的业务结果统一默认 JSON，即使 Profile 配置为 text。依赖文本输出的脚本需显式传入 `--output text` 或设置 `DASHSCOPE_OUTPUT=text`。 详见[监控、日志与告警 · 日志](../capabilities/platform-management/monitor-log-alert.md#%E6%97%A5%E5%BF%97)。
-   修复 遥测命令根据选定空间自动解析控制台身份，预检、业务请求、异步轮询及后续请求使用同一身份，修复 `--workspace-id` 过滤失效及跨空间结果异常。 详见[监控、日志与告警](../capabilities/platform-management/monitor-log-alert.md)。
-   修复 审计日志规范化时间、模型、请求 ID、工作空间及用量字段，修复缺失字段、NaN 时间及异常计数展示，并拒绝空间不匹配的审计结果。 详见[监控、日志与告警 · 日志](../capabilities/platform-management/monitor-log-alert.md#%E6%97%A5%E5%BF%97)。
-   修复 `log audit count` 和 `log inference count` 使用对应列表接口的 `totalCount`，修复列表非空而计数为 0 的问题。 详见[监控、日志与告警 · 日志](../capabilities/platform-management/monitor-log-alert.md#%E6%97%A5%E5%BF%97)。
-   修复 推理计数保留多模型、多 API Key 过滤，去重后按单值组合查询并汇总；支持异步轮询，仅全部成功后输出。 详见[监控、日志与告警](../capabilities/platform-management/monitor-log-alert.md)。
-   修复 dry-run 展示工作空间身份解析计划和实际计数请求组合，不发送业务请求。 详见[监控、日志与告警](../capabilities/platform-management/monitor-log-alert.md)。

<a id="2-6-1-3"></a>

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

<a id="2-6-0-3"></a>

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

<a id="2-5-1-3"></a>

### 2.5.1

2026-10-23

##### 安装与鉴权

-   新增 控制台登录支持 `--no-browser` 手动打开登录地址，以及 `--token-stdin` 从标准输入导入并校验控制台凭证。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。
-   新增 支持声明 Agent 来源、Skill 名称和版本；未声明来源记为未知。 详见[安装与鉴权](../getting-started/installation.md)。
-   修复 修复浏览器快速回调时的登录完成判定；未收到凭证时明确报告超时。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。

##### 配置与工具

-   修复 修复控制台凭证刷新的地域选择，刷新后验证请求成功再保存凭证。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。

<a id="2-5-0-3"></a>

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

<a id="2-4-0-3"></a>

### 2.4.0

2026-10-19

##### Managed Agent

-   新增 Managed Agent 新增 Memory Store、记忆内容和历史版本管理，并可将记忆挂载到 Session。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。
-   新增 新增工作空间级 Webhook 管理：创建、更新、启停、测试、重置签名密钥和查询投递事件。 详见[Managed Agent · Webhook](../capabilities/agent-infrastructure/managed-agent.md#webhook)。
-   新增 创建 Agent 时可通过 `--environment`、`--vault` 和 `--mcp` 绑定默认 Environment、Vault 及 MCP 市场服务。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。
-   新增 创建 Session、运行 Session 和创建 Deployment 时可重复传入 `--environment_variables KEY=VALUE`。 详见[Managed Agent · Deployment](../capabilities/agent-infrastructure/managed-agent.md#deployment)。

<a id="2-3-3-3"></a>

### 2.3.3

2026-10-19

##### 配置与工具

-   修复 修复二进制 CLI 的模型 API 请求失败问题，包括语音和视频生成。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   修复 修复核心 API 长请求在配置的 `--timeout` 前提前超时的问题；补充流式响应空闲保护，并在流结束时释放连接。 详见[配置与工具](../capabilities/platform-management/config.md)。
-   修复 控制台登录后或执行 `bl auth status` 时，若未配置模型 API Key，会提示模型调用仍需配置 Key。 详见[配置与工具 · bl auth status](../capabilities/platform-management/config.md#bl-auth-status)。

##### 安装与鉴权

-   修复 修复 Windows 打开浏览器时控制台登录链接的查询参数丢失问题。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。

<a id="2-3-2-3"></a>

### 2.3.2

2026-10-16

##### 安装与鉴权

-   修复 `bl update` 在升级失败或无法获取最新版本时返回非零退出码，便于脚本和 Agent 识别失败。 详见[安装与鉴权 · 安装 CLI](../getting-started/installation.md#%E5%AE%89%E8%A3%85-cli)。

<a id="2-3-1-3"></a>

### 2.3.1

2026-10-16

##### 配置与工具

-   修复 设置超过 300 秒的请求超时后，不再被默认的响应头超时提前中断。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="2-3-0-3"></a>

### 2.3.0

2026-10-14

##### 配置与工具

-   新增 新增 Pi 支持：`bl config agent` 和 `bl mcp connect` / `bl mcp disconnect` 支持 `--agent pi`。 详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。
-   修复 支持在完整命令路径前使用全局参数，例如 `bl --config token-plan auth status`；命令专属参数和鉴权参数需放在路径后。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。
-   修复 帮助和版本查询会校验已传入的参数；未知参数、缺少参数值或参数值非法时返回用法错误退出码 2，解析错误提示跟随 Profile 语言。 详见[配置与工具 · 配置管理](../capabilities/platform-management/config.md#%E9%85%8D%E7%BD%AE%E7%AE%A1%E7%90%86)。
-   修复 本地文件上传到临时 OSS 时，`--timeout` 可设置传输超时。 详见[配置与工具 · 通用工具](../capabilities/platform-management/config.md#%E9%80%9A%E7%94%A8%E5%B7%A5%E5%85%B7)。

<a id="2-2-2-3"></a>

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

<a id="2-2-1-3"></a>

### 2.2.1

2026-10-12

##### 配置与工具

-   修复 `bl config agent --agent hermes` 改为写入 Hermes 实际读取的位置：`$HERMES_HOME/config.yaml`，或平台原生默认路径（Windows 为 `%LOCALAPPDATA%\hermes`，其他平台为 `~/.hermes`）。 详见[配置与工具 · bl config agent](../capabilities/platform-management/config.md#bl-config-agent)。

<a id="2-2-0-3"></a>

### 2.2.0

2026-10-12

##### 用量与配额

-   变更 `bl usage token-plan` 只展示月度额度（使用百分比与重置时间），不再显示 5 小时和 1 周窗口。 详见[用量与配额 · bl usage token-plan](../capabilities/platform-management/usage-quota.md#bl-usage-token-plan)。

<a id="2-1-0-3"></a>

### 2.1.0

2026-09-28

##### 模型微调

新增 `bl finetune text create` 新增任务名、优先级、LoRA、评估、Checkpoint 保存、数据集切分与数据增强等高级参数；`bl finetune get` 返回更完整的任务元数据与超参数。 详见[模型微调 · bl finetune text create](../capabilities/training-deployment/finetune.md#bl-finetune-text-create)。

修复 修复 Windows 下 Skill 安装：兼容传统路径长度限制，运行中的 Agent 占用目录时原地更新已安装的 Skill。 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。

<a id="2-0-1-3"></a>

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

<a id="2-0-0-3"></a>

### 2.0.0

2026-09-22

##### MCP & Skill

-   新增 `bl mcp connect`：把百炼 MCP 服务注册进 Agent 原生配置，支持 streamable-http 与 SSE，可指定单个 Agent 或 `--agent all`（Codex、Claude Code、Cursor、Qoder、Qwen Code、Gemini、OpenCode 等）；不覆盖非 CLI 管理的同名配置 详见[MCP & Skill · bl mcp connect](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-connect)。
-   新增 `bl mcp disconnect`：移除 CLI 注册的 MCP 配置，已被修改的注册项会保留并按冲突报告 详见[MCP & Skill · bl mcp disconnect](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-disconnect)。
-   新增 Skill 安装与更新扩展到 WorkBuddy、Trae CLI 与 DeepSeek DSH，`bl skill init`、`bl skill add`、`bl skill update`、`bl skill remove` 支持 `--dry-run` 预览 详见[MCP & Skill](../capabilities/agent-infrastructure/mcp-skill.md)。

<a id="1-28-0-3"></a>

### 1.28.0

2026-09-20

##### Security

新增 新增 Agent 安全命令：`bl agents security overview` 查看最近 24 小时的防护总览，`bl agents security alerts` 查看告警列表，支持按风险等级、资产类型、状态等筛选。 详见[Security · bl agents security overview](../capabilities/agent-infrastructure/security.md#bl-agents-security-overview)。

<a id="1-27-0-3"></a>

### 1.27.0

2026-09-18

##### 监控、日志与告警

新增 新增 `bl monitor`、`bl log`、`bl alert` 命令组，支持查看模型调用量、Token 用量、调用日志与配置告警；新增 `bl model search` 按相关度搜索模型目录，`bl model code` 获取 SDK 调用示例代码。 详见[监控、日志与告警 · 日志](../capabilities/platform-management/monitor-log-alert.md#%E6%97%A5%E5%BF%97)。

<a id="1-26-0-3"></a>

### 1.26.0

2026-09-17

##### 安装与鉴权

变更 简化认证方式：默认推荐控制台登录，需要时可自动创建普通 API Key；API Key 保存前自动校验并自动选择可用地域。已有普通 API Key 和 Token Plan 订阅 Key 统一使用 `bl auth login --api-key` 登录。 详见[安装与鉴权 · 鉴权配置](../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。

<a id="1-25-0-3"></a>

### 1.25.0

2026-09-14

##### 用量与配额

新增 新增 Token Plan harness 权益额度查询（`bl token-plan harness-quota`）。 详见[用量与配额 · bl token-plan harness-quota](../capabilities/platform-management/usage-quota.md#bl-token-plan-harness-quota)。

<a id="1-24-0-3"></a>

### 1.24.0

2026-09-11

##### Sandbox

新增 新增 Sandbox 沙箱实例与模版生命周期命令。 详见[Sandbox](../capabilities/agent-infrastructure/sandbox.md)。

<a id="1-23-0-3"></a>

### 1.23.0

2026-09-10

##### 语音合成与识别

新增 语音识别支持即时热词（`--vocabulary`）与上下文增强（`--context`），新增语音热词表管理命令。 详见[语音合成与识别 · 语音识别](../capabilities/model-invocation/speech.md#%E8%AF%AD%E9%9F%B3%E8%AF%86%E5%88%AB)。

<a id="1-22-0-3"></a>

### 1.22.0

2026-09-08

##### Managed Agent

变更 Managed Agent 项目 Build / Publish 流程调整：`project init` 默认在 `./managed-agent` 子目录初始化，`project build` 无需确认，Publish 仍需显式确认。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。

<a id="1-21-0-3"></a>

### 1.21.0

2026-09-07

##### Managed Agent

新增 Managed Agent 支持本地目录项目、项目版本管理与 Workbench。 详见[Managed Agent · 项目版本](../capabilities/agent-infrastructure/managed-agent.md#%E9%A1%B9%E7%9B%AE%E7%89%88%E6%9C%AC)。

<a id="1-20-0-3"></a>

### 1.20.0

2026-09-03

##### Managed Agent

新增 Managed Agent 新增 AgentStudio 资源操作命令（Agent、Environment、Skill、Vault、Deployment、Session、File）。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。

<a id="1-19-0-3"></a>

### 1.19.0

2026-09-01

##### 配置与工具

新增 高风险操作新增确认机制：未加 `--yes` 时阻断执行（退出码 7），`--dry-run` 可预览。 详见[配置与工具](../capabilities/platform-management/config.md)。

<a id="1-18-0-3"></a>

### 1.18.0

2026-08-27

##### 配置与工具

新增 支持 Profile API Key 自动回退。 详见[配置与工具 · 鉴权管理](../capabilities/platform-management/config.md#%E9%89%B4%E6%9D%83%E7%AE%A1%E7%90%86)。

变更 视频生成默认模型升级至 Wan3.0。 详见[视频生成与编辑](../capabilities/model-invocation/video.md)。

<a id="1-17-0-3"></a>

### 1.17.0

2026-08-18

##### Managed Agent

新增 Managed Agent 支持原生 Deployment；CLI 支持中英文界面切换。 详见[Managed Agent · Agent](../capabilities/agent-infrastructure/managed-agent.md#agent)。

<a id="1-16-0-3"></a>

### 1.16.0

2026-08-17

##### RAG

新增 新增知识库全生命周期管理命令。 详见[RAG · 知识库管理](../capabilities/agent-infrastructure/rag.md#%E7%9F%A5%E8%AF%86%E5%BA%93%E7%AE%A1%E7%90%86)。

<a id="1-15-0-3"></a>

### 1.15.0

2026-08-14

##### 用量与配额

新增 新增订阅套餐用量视图（`bl usage token-plan`、`bl usage coding-plan`）。 详见[用量与配额 · bl usage token-plan](../capabilities/platform-management/usage-quota.md#bl-usage-token-plan)。

<a id="1-14-0-3"></a>

### 1.14.0

2026-08-04

##### 安装与鉴权

新增 支持免 Node.js 的二进制安装与指定版本更新。 详见[安装与鉴权 · 安装 CLI](../getting-started/installation.md#%E5%AE%89%E8%A3%85-cli)。
