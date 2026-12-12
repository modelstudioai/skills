# cli changelog group

本页面汇总阿里云百炼 CLI（`bl`）的版本更新记录入口与关键变更，覆盖 2.13.0 – 2.21.0 区间的命令新增、参数调整与不兼容变更。原始文档由一个索引页 [更新日志](../../raw/cli/changelog-group.md) 和实际的版本记录页 [更新日志](../../raw/cli/changelog-group/changelog.md) 组成，前者仅作为目录跳转，全部版本内容位于后者。面向开发者与 Agent，升级前请优先阅读下文「不兼容变更」与「限制和注意事项」。

## 版本索引

| 版本 | 发布日期 | 主要内容 |
| --- | --- | --- |
| 2.21.0 | 2026-12-09 | 视频默认模型切换为 HappyWan（不兼容）、异步任务返回 `base_url`/`config`、dry-run 与编辑入口修复 |
| 2.20.0 | 2026-12-08 | Managed Agent 用量查询、知识检索服务绑定、Session 资源挂载 |
| 2.19.0 | 2026-12-07 | AEM 埋点字段调整（`uid` / `device_id`） |
| 2.18.2 | 2026-12-04 | `bl finetune mtu` 训练单元全生命周期管理 |
| 2.18.1 | 2026-12-04 | `bl usage freetier --all` 修复、ParseX 帮助文案修正 |
| 2.18.0 | 2026-12-03 | `bl embedding create`、`bl rerank`、chat 内置工具、OCR 任务、OAuth 推荐、`BAILIAN_PRE` 路由 |
| 2.17.0 | 2026-12-03 | `bl eval` 模型评测、数据集生命周期命令、异步与采样修复 |
| 2.16.0 | 2026-12-01 | 阿里云 OAuth 登录、`auth status` / `generate-access-token` 调整、Token Plan 国际站路由修复 |
| 2.15.1 | 2026-12-02 | `bl deploy price`、MTU 计费询价、视觉/混训估价参数 |
| 2.15.0 | 2026-12-01 | Connector 工具查询 / schema / 调用 |
| 2.14.1 | 2026-12-01 | 超参来源、估价参数、数据集上传上限调整 |
| 2.14.0 | 2026-11-27 | MCP / Skill 管理与目录切换（含不兼容变更） |
| 2.13.0 | 2026-11-27 | 预置数据集、数据增强、`oss://` 数据集、train-options 行为变更 |

> **注意**：版本号顺序与发布日期并非严格一致（2.15.1 标注 2026-12-02，晚于 2.16.0 的 2026-12-01；2.18.0 与 2.17.0 同为 2026-12-03）。判断功能是否可用请以**版本号**为准，不要依赖日期排序。完整、权威的记录以仓库 `CHANGELOG.zh.md` 为准。

## 不兼容变更（升级必读）

- **视频默认模型（2.21.0）**：`bl video generate` / `bl video ref` 的文生视频、按帧生视频、参考生视频默认改用 `happywan`。旧版 DashScope 公共域名不支持 HappyWan，会在上传或提交前直接报用法错误。旧脚本需显式 `--model wan3.0-video` 或在 Profile 中固定该模型。
- **`bl mcp list`（2.14.0）**：改用普通百炼 API Key，返回结果包含本地 Agent 注册信息，原有鉴权与解析逻辑需调整。
- **`bl skill list` / `bl skill update`（2.14.0）**：默认使用云端目录；原 OSS 脚本改为 `bl skill list --source oss` / `bl skill update --all`。
- **`bl finetune train-options`（2.13.0）**：目录中找不到且无动态选项的模型，改为以用法错误退出码 `2` 结束，不再返回 `training_options: null`；脚本需处理非零退出码。
- **`bl finetune price --mtu-spec-code`（2.15.1）**：语义改为按训练单元后付费询价（`--unit-count`、`--duration-hours`），该模式下不再需要 `--datasets`。
- **数据集上传上限（2.14.1）**：文本 / CPT / decision / TTS 由 200 MB 提升到 300 MB；图像、视频 ZIP 由 2 GB **下调**到 1 GB，原本合规的大包可能被拒。

## 按能力的关键变更

### 视频生成与编辑（2.21.0）

- 异步任务：HappyWan / Prime 执行 `--async` 时，随任务 ID 返回 `base_url` 与 `config`，后续查询 / 下载须分别通过 `--base-url`、`--config` 回传。
- 时长：省略 `--duration` 时由模型 API 决定默认值（HappyWan 为智能时长），不再固定 5 秒；HappyWan 的 `--duration` 只接受整数 `-1` 或 `2–45`；旧模型仍会省略 `--duration 0`。
- 编辑：`video edit` 仅接受 `happyhorse-1.0-video-edit`、`wan2.7-videoedit`，拒绝 HappyWan 等生成类模型；`happywan-prime-us` 等地区型号复用 HappyWan 的时长校验与 `reference_audio` 组装。
- dry-run：`generate` / `ref` / `edit` 的 `--dry-run` 不再上传本地素材，Data URI 输入脱敏；多余的 `--image-voice` / `--video-voice` 报用法错误而非静默丢弃。

### 鉴权与配置（2.16.0 / 2.18.0 / 2.19.0）

- `bl auth login --oauth` 为推荐方式，默认中国站，国际站用 `--console-site international`；`--no-browser` 打印授权地址，粘贴完整回调 URL 完成登录，不监听本地端口。
- OAuth 凭证与 API Key、控制台、AK/SK 凭证可共存；`bl auth generate-access-token` 的 AK/SK 参数变为可选，复用已保存凭证。
- `BAILIAN_PRE=1` 会把已知 DashScope、batch DashScope、工作空间 MaaS 主机改写为预发域名；例外是 `finetune rl` / `opd` 仍走沙箱 SDK 的线上管理面网关。
- 埋点：主账号 ID 写入 `uid`，安装 UUID 改写 `device_id`。

### 模型调用（2.18.0）

| 命令 | 默认模型 | 关键参数 |
| --- | --- | --- |
| `bl embedding create` | 纯文本 `text-embedding-v4`；含媒体 `qwen3-vl-embedding` | `--text` / `--image` / `--video`、`--fuse`、`--out`、`--output json` |
| `bl rerank` | `qwen3-rerank`（另支持 `gte-rerank-v2`、`qwen3.7-text-rerank`、`qwen3-vl-rerank`） | 可重复 `--document`、`--documents-file` |
| `bl text chat` | — | `--builtin-tool`（`web_search`、`web_extractor`、`code_interpreter`、`web_search_image`、`image_search`）、Responses 专用 `--image` |
| `bl vision describe` | OCR 场景 `qwen-vl-ocr` | `--ocr-task`（`advanced_recognition`、`key_information_extraction`、`table_parsing`、`document_parsing`、`formula_recognition`、`text_recognition`、`multi_lan`） |

Chat 侧仅映射 `web_search` 与 `code_interpreter`；不带 `--ocr-task` 的普通描述行为保持不变。

### 微调、训练单元与部署（2.13.0 – 2.18.2）

- `bl finetune mtu`：`specs` 查规格库存；`instances list/get`、`usage records/total/summary` 查持有与消耗；`instances purchase/scale/renew/unsubscribe` **会产生真实计费订单**，先输出计划并要求 `--yes`，`--dry-run` 仅预览，`purchase --follow` 轮询至生效。
- `bl finetune text create`：`--augmentation-types` + `--augmentation-ratio`（0.0–2.0，需成对提供）；`--datasets` / `--validations` 支持 `oss://`，`--oss-region` 默认 `cn-beijing`；输出新增 `parameter_sources` 标明每个超参来源。
- 校验：整数型 `batch_size` 必须为正的 2 的幂；`finetune rl run` 在合并 YAML 与 `--hp` 后拒绝 `max_prompt_length >= max_length`（`--dry-run` 同样生效）。
- 估价：`bl finetune price` 新增 `--batch-size`、`--max-length`、`--max-pixels`、`--max-steps`、`--max-token-length`、`--mixed-strategy code:ratio,...`；`bl deploy price` 覆盖 `lora` / `cu` / `ptu` / `tpm-mu` / `mu` / `ptu-v2` 六种计费方案。
- MTU 计费任务的 `watch` / `get` 不再按 Token 估算费用；目录缺 ft 价格时回退控制台单价。

### 数据集与评测（2.14.1 / 2.17.0）

- `bl dataset create` / `publish` 生命周期命令、按 schema 的本地校验、数据集组筛选与版本状态轮询。
- 未传 `--schema` 时从 ZIP 内首条 `data.jsonl` 识别内容，识别失败需显式 `--schema image|video`。
- `bl eval` 覆盖评测对象、基线、维度、任务、基线任务、报告、用例、标注、分桶与排行榜；异步在途请求受超时与中断控制，失败 / 过期任务不再误报成功。

### Agent 基础设施（2.14.0 / 2.15.0 / 2.20.0）

- MCP：`bl mcp get` 查详情，自定义服务增删改、批量启停，`bl mcp tool search/list/call` 走 OpenAPI；`bl mcp tools` 修复分页。
- Skill：`bl skill search` 支持官方与私有 Skill、安装范围选择、固定版本与更新差异预览。
- Connector：`bl connector tools --query` → `bl connector schema` → `bl connector call`。
- Managed Agent：`usage summary` / `usage trend`；`agent create --knowledge-application-id`（或 `agents.<key>.knowledge_application_id`）；`session create/run --resource` 挂载记忆库。

## 使用方式

```bash
# 鉴权（推荐 OAuth；推理仍需模型 API Key）
bl auth login --oauth
bl auth status

# 视频：沿用万相 3.0 的旧脚本写法
bl video generate --model wan3.0-video --base-url <workspace-endpoint> ...

# HappyWan 异步：提交后回传 base_url / config
bl video generate --async ...            # 返回 task_id + base_url + config
bl video task get --task-id <id> --base-url <base_url> --config <config>

# 计费类操作先预览
bl finetune mtu instances purchase --dry-run ...
bl finetune mtu instances purchase --yes --follow ...

# 向量与重排
bl embedding create --text "hello" --output json --out vec.json
bl rerank --query "q" --documents-file docs.json
```

按能力浏览命令细节请参见 CLI 能力参考；问题反馈提交至 [GitHub Issues](https://github.com/modelstudioai/cli/issues)。

## 限制和注意事项

- **域名与地域**：HappyWan 不支持旧版 DashScope 公共域名，`--base-url` 必须与 API Key 地域一致；北京地域未配置 base URL 时可设置 `BAILIAN_WORKSPACE_ID`。Token Plan 允许显式 `--model happywan`，但拒绝 HappyWan Prime 与旧版公共域名。
- **Token Plan 选模**：未指定模型且使用万相专属参数时仍选万相 3.0，与通用默认值规则不同。
- **费用风险**：`bl mcp connect` / `bl skill add` 默认自动开通未启用的 MCP 服务，可能产生费用，可用 `--dry-run` 预览或 `--and-activate=false` / `--with-mcp false` 跳过；MTU 购买 / 扩缩 / 续费 / 退订同样产生真实订单。
- **估价仅供参考**：图片模型（`wan2.7-image*`）费用与训练轮数无关；服务端无法预估某配置时费用字段会被省略，以实际账单为准。
- **OAuth 不等于推理密钥**：缺少模型 API Key 时仍需 `--api-key` 或 `DASHSCOPE_API_KEY`。

> **注意**：2.18.0 引入的 `BAILIAN_PRE` 预发路由属于内部环境能力，而 2.18.1 又明确将 ParseX 帮助中的预发业务空间域名移除以「与公开 API 面一致」。预发域名不构成公开契约，外部开发者不应依赖；预发后端未就绪时会按普通请求错误暴露。

> **注意**：索引页 [更新日志](../../raw/cli/changelog-group.md) 本身不含任何版本内容，仅链接到子页面；而 [更新日志](../../raw/cli/changelog-group/changelog.md) 的抓取内容在 2.13.0 处被截断，更早版本（含 2.13.0 的部分条目）未包含在本页汇总中，请查阅仓库 `CHANGELOG.zh.md` 获取完整历史。

## 来源文档

- [更新日志](../../raw/cli/changelog-group.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog-group)
- [更新日志](../../raw/cli/changelog-group/changelog.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog)


