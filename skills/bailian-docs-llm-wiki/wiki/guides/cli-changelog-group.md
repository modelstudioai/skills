# cli changelog group

阿里云百炼 CLI（`bl`）的更新日志分组入口，按版本号记录命令、参数与行为变化，面向开发者与 Agent 查阅。本页汇总近期版本的关键变更、不兼容调整与使用注意事项；完整逐条记录见 [更新日志](../../raw/cli/changelog-group/changelog.md) 及仓库中的 `CHANGELOG.zh.md`。

## 文档结构与查阅方式

[更新日志](../../raw/cli/changelog-group.md) 本身是一个目录节点，仅指向唯一的子页面：

| 页面 | 路径 | 用途 |
| --- | --- | --- |
| 更新日志（分组） | `cli/changelog-group` | 导航入口 |
| 更新日志（正文） | `cli/changelog-group/changelog` | 按版本倒序的变更记录 |

- 每个版本带锚点（如 `#release-2-20-0` / `#2-20-0`），可直接深链到指定版本。
- 条目按能力域分节：Managed Agent、配置与工具、模型微调、模型部署、数据集管理、MCP & Skill、Connector、视频生成与编辑、语音合成与识别等。
- 条目前缀区分语义：**新增**（新命令/新参数）、**变更**（行为或默认值调整）、**修复**。标注「不兼容变更，需调整现有用法」的条目需要修改脚本。
- 按能力浏览而非按版本浏览时，走 CLI 能力参考（`capabilities/*`）。

## 近期版本要点

以下摘自 [更新日志](../../raw/cli/changelog-group/changelog.md)，仅保留影响调用方式的条目。

### 2.20.0（2026-12-08）· Managed Agent
- `bl managed-agent usage summary` / `usage trend`：工作空间、Agent、会话维度的用量汇总与趋势；文本输出为表格，JSON 输出含完整结果。
- `bl managed-agent agent create --knowledge-application-id`：绑定已发布的知识检索服务，等价 YAML 键 `agents.<key>.knowledge_application_id`。
- Session 资源挂载：`session create` / `session run` 的 `--resource` 挂载记忆库，也可在 `agents.yaml` 中配置 Agent 默认资源。

### 2.19.0（2026-12-07）· 埋点
- AEM 埋点字段调整：主账号 ID 写入 `uid`，原安装 UUID 改写入 `device_id`。依赖埋点字段的下游统计需同步。

### 2.18.x（2026-12-03 ~ 12-04）
- `bl finetune mtu`：MTU 规格查询（`specs`）、实例查看（`instances list/get`）、用量（`usage records/total/summary`）与交易（`purchase/scale/renew/unsubscribe`）。
- `bl embedding create`：`--text` / `--image` / `--video`，纯文本默认 `text-embedding-v4`，含媒体默认 `qwen3-vl-embedding`；`--fuse` 融合，`--out` / `--output json` 取完整向量。
- `bl rerank`：默认 `qwen3-rerank`，另支持 `gte-rerank-v2`、`qwen3.7-text-rerank`、`qwen3-vl-rerank`；文档用可重复 `--document` 或 `--documents-file`。
- `bl text chat --builtin-tool`：Responses 侧支持 `web_search`、`web_extractor`、`code_interpreter`、`web_search_image`、`image_search`；Chat 侧仅映射 `web_search` 与 `code_interpreter`。
- `bl vision describe --ocr-task`：切换 DashScope 原生 OCR，默认模型 `qwen-vl-ocr`，内置任务含 `advanced_recognition`、`key_information_extraction`、`table_parsing`、`document_parsing`、`formula_recognition`、`text_recognition`、`multi_lan`。
- 修复 `bl usage freetier --all`：自动停止且未指定 `--model` 时不再因无免费额度模型提前中断。

### 2.17.0（2026-12-03）· 评测
- 新增 `bl eval`（评测对象、基线、维度、任务、报告、用例、标注、分桶、排行榜）与 `bl dataset create` / `publish` 生命周期命令。
- 异步操作纳入超时与中断控制，失败或过期任务不再误报成功。

### 2.16.0（2026-12-01）· 鉴权
- `bl auth login --oauth`：阿里云账号登录，控制台会话与 OpenAPI 凭证自动续期；国际站加 `--console-site international`；`--no-browser` 打印授权地址并粘贴回调 URL，不监听本地端口。
- `bl auth generate-access-token`：AK/SK 参数改为可选，复用已保存凭证。
- `bl token-plan` 正确路由国际站 Endpoint（`modelstudio.ap-southeast-1.aliyuncs.com`）。

### 2.15.x（2026-12-01 ~ 12-02）
- `bl deploy price`：覆盖 `lora` / `cu` / `ptu` / `tpm-mu` / `mu` / `ptu-v2` 六种计费方案，参数与控制台创建页对齐。
- `bl finetune price --mtu-spec-code`：按训练单元后付费询价（`--unit-count`、`--duration-hours`），该模式下不需要 `--datasets`。
- `bl connector tools --query` / `schema` / `call`：查找、查看入参、在授权实例上执行连接器工具。

### 2.14.x（2026-11-27 ~ 12-01）
- MCP & Skill：新增 `bl mcp get`、`bl skill search`；`bl mcp tool search/list/call` 走 OpenAPI。
- 微调超参可观测性：`create` 输出 `parameter_sources`，`price` 输出 `hyper_parameters`。
- 数据集上传上限调整（见下文注意事项）。

### 2.13.0 / 2.12.0（2026-11-25 ~ 11-27）
- `bl finetune preset-datasets`、`--augmentation-types` + `--augmentation-ratio`（0.0～2.0，需成对提供）、`--datasets` 支持 `oss://`（`--oss-region` 默认 `cn-beijing`）。
- `bl video retalk`（模型 `videoretalk`）与 `bl video style`（模型 `video-style-transform`，`--style 0`–`7`），均仅北京可用。

## 关键参数速查

| 场景 | 参数 | 说明 |
| --- | --- | --- |
| 计费类命令 | `--dry-run` / `--yes` | `finetune mtu` 交易先出计划，`--yes` 才下单；`purchase --follow` 轮询至生效 |
| OAuth 登录 | `--oauth` / `--no-browser` / `--console-site` | 无头设备用 `--no-browser` 粘贴回调 URL |
| 向量与重排 | `--text` / `--image` / `--video` / `--fuse` / `--document(s-file)` | 模型默认值随输入模态切换 |
| 内置工具 | `--builtin-tool` / `--image` | Chat 与 Responses 支持的工具集不同 |
| 微调估价 | `--batch-size` / `--max-length` / `--max-pixels` / `--max-steps` / `--max-token-length` / `--mixed-strategy` | 与 `create` 参数保持一致才能准确估价 |
| 数据增强 | `--augmentation-types` + `--augmentation-ratio` | 必须同时提供 |
| 预发路由 | `BAILIAN_PRE=1` | 改写 DashScope / batch / MaaS 主机为预发域名 |
| MCP 自动开通 | `--and-activate=false` / `--with-mcp false` | 跳过可能产生费用的自动开通 |

## 不兼容变更清单

升级前请对照以下条目检查脚本（详见 [更新日志](../../raw/cli/changelog-group/changelog.md)）：

- **2.14.0** `bl mcp list` 改用普通百炼 API Key，结果包含本地 Agent 注册信息。
- **2.14.0** `bl skill list` / `bl skill update` 默认使用云端目录；原 OSS 脚本改为 `bl skill list --source oss` / `bl skill update --all`。
- **2.13.0** `bl finetune train-options` 对目录中找不到且无动态选项的模型，以用法错误退出码 `2` 结束，不再返回 `training_options: null`；结果新增 `status`（`configured` / `not_configured` / `unverified`）。
- **2.14.1** `batch_size` 在整数输入声明下必须为正的 2 的幂；`bl finetune rl run` 拒绝 `max_prompt_length >= max_length`（`--dry-run` 同样校验）。
- **2.14.1** 数据集上限：文本 / CPT / decision / TTS 由 200 MB 提升至 **300 MB**；图像、视频 ZIP 由 2 GB 下调至 **1 GB**。未传 `--schema` 时从 ZIP 内首条 `data.jsonl` 识别，失败需显式 `--schema image|video`。
- **2.12.0** 默认 TTS 模型由 `cosyvoice-v3-flash` 改为 `qwen-audio-3.1-tts-flash`，音色 ID 与模型绑定，切换默认模型时需同步更换音色。

## 限制与注意事项

- **真实计费**：`bl finetune mtu instances purchase/scale/renew/unsubscribe` 会生成真实订单；`bl mcp connect` / `bl skill add` 默认自动开通未启用的 MCP 服务，同样可能产生费用。CI 中建议先 `--dry-run`。
- **OAuth 不等于推理密钥**：OAuth 登录不会发放模型 API Key，推理仍需 `--api-key` 或 `DASHSCOPE_API_KEY`。
- **地域约束**：`bl video retalk` / `bl video style` 仅北京；`video style` 输入必须是公网视频 URL。
- **预发例外**：`BAILIAN_PRE=1` 下 `finetune rl` / `opd` 仍走沙箱 SDK 自带的线上管理面网关；预发后端未就绪时按普通请求错误暴露。
- **估价仅供参考**：服务端无法预估某配置时费用字段会省略，以实际账单为准；MTU 计费任务不再按 Token 估算费用。

> **注意**：分组页 [更新日志](../../raw/cli/changelog-group.md) 只是一个链接壳，不含任何版本内容，所有实质信息都在子页 `changelog-group/changelog.md`；引用具体版本时请直接指向子页锚点，避免链到空目录。

> **注意**：子页正文的版本时间并非严格倒序——2.16.0 标注 2026-12-01，却排在标注 2026-12-02 的 2.15.1 之前；2.18.0 与 2.17.0 同为 2026-12-03。判断先后请以版本号为准，不要依赖日期排序。

> **注意**：正文开头引用的「CLI 能力参考」指向 `../capabilities.md`，而各条目内的深链指向 `../capabilities/<domain>/<page>.md`，两类相对路径基准不一致，迁移或镜像文档时需要重新解析链接。

## 来源文档

- [更新日志](../../raw/cli/changelog-group.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog-group)
- [更新日志](../../raw/cli/changelog-group/changelog.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog)


