# cli changelog group

本页汇总阿里云百炼 CLI（`bl`）的版本更新记录入口与关键变更，覆盖 2.13.0 ~ 2.21.0 的新增命令、参数调整与不兼容变更。原始文档由一个目录页 [更新日志](../../raw/cli/changelog-group.md) 和实际的版本记录页 [更新日志](../../raw/cli/changelog-group/changelog.md) 组成，前者仅作为导航入口，全部版本内容位于后者。面向开发者与 Agent，按版本号（而非发布日期）判断新旧。

## 文档结构与查阅方式

| 文档 | 作用 |
| --- | --- |
| [更新日志](../../raw/cli/changelog-group.md) | 分组目录页，仅包含指向版本记录页的链接 |
| [更新日志](../../raw/cli/changelog-group/changelog.md) | 按版本记录命令、参数与行为变化，含锚点 `#release-<version>` |

- 按能力浏览请转向 CLI 能力参考（`capabilities`）；变更条目中的“详见”链接均指向对应能力页锚点。
- 完整的功能更新、优化与修复记录见 GitHub 仓库的 `CHANGELOG.zh.md`；问题反馈走 GitHub Issues。

> **注意**：原始版本记录在 2.13.0 处截断，更早版本需查阅 GitHub `CHANGELOG.zh.md`；同时存在版本号与日期不单调的情况（如 2.15.1 标注 2026-12-02，晚于 2.16.0 的 2026-12-01），请以版本号排序为准。

## 支持的模型与功能变化

### 视频生成与编辑（2.21.0）

- `bl video generate` / `bl video ref` 的文生视频、按帧生视频、参考生视频默认模型改为 **HappyWan（`happywan`）**。
- `bl video edit` 仅接受 `happyhorse-1.0-video-edit`、`wan2.7-videoedit`，拒绝 HappyWan 等生成类模型；`happywan-prime-us` 等地区型号复用 HappyWan 的时长校验与 `reference_audio` 组装。
- 兼容旧脚本：显式 `--model wan3.0-video` 或在 Profile 中指定该模型可继续使用万相 3.0；Token Plan 未指定模型且使用万相专属参数时仍选万相 3.0。

### 向量、重排与视觉（2.18.0）

- `bl embedding create`：`--text` / `--image` / `--video`；纯文本默认 `text-embedding-v4`，含媒体默认 `qwen3-vl-embedding`。
- `bl rerank`：默认 `qwen3-rerank`，另支持 `gte-rerank-v2`、`qwen3.7-text-rerank`、`qwen3-vl-rerank`。
- `bl vision describe --ocr-task`：切换 DashScope 原生 OCR，默认模型 `qwen-vl-ocr`，内置任务包括 `advanced_recognition`、`key_information_extraction`、`table_parsing`、`document_parsing`、`formula_recognition`、`text_recognition`、`multi_lan`。
- `bl text chat --builtin-tool`：Responses 侧支持 `web_search`、`web_extractor`、`code_interpreter`、`web_search_image`、`image_search`；Chat 侧仅映射 `web_search` 与 `code_interpreter`。

### Agent 与工具生态

- 2.20.0：`bl managed-agent usage summary` / `trend` 查询用量；`agent create --knowledge-application-id` 绑定已发布知识检索服务；`session create` / `session run --resource` 挂载记忆库。
- 2.15.0：`bl connector tools --query` / `schema` / `call` 完成连接器工具查找、入参查看与执行。
- 2.14.0：`bl mcp get`、`bl mcp tool search/list/call`、`bl skill search`；云端 Skill 支持固定版本、预览更新差异与离线移除。

### 训练、部署与评测

- 2.18.2：`bl finetune mtu`（`specs`、`instances list/get/purchase/scale/renew/unsubscribe`、`usage records/total/summary`）管理预付费训练单元。
- 2.15.1：`bl deploy price` 覆盖 `lora` / `cu` / `ptu` / `tpm-mu` / `mu` / `ptu-v2` 六种计费方案；`bl finetune price --mtu-spec-code` 改为按训练单元后付费询价。
- 2.17.0：`bl eval` 覆盖评测对象、基线、维度、任务、报告、用例、标注、分桶与排行榜；`bl dataset create` / `publish` 补齐数据集生命周期。

## 关键参数速查

| 参数 / 环境变量 | 所属命令 | 说明 |
| --- | --- | --- |
| `--base-url`、`BAILIAN_WORKSPACE_ID` | `video generate/ref`、`video task get` | HappyWan 需与 API Key 地域一致的新业务空间域名；北京地域未配置 base URL 时可用工作空间 ID |
| `--config` | `video task get` / 下载 | 配合异步返回的 `config` 使用 |
| `--duration` | 视频生成 | 省略时用模型 API 默认值；HappyWan 必须为整数 `-1` 或 `2–45` |
| `--fuse`、`--out`、`--output json` | `embedding create` | 多模态融合与完整向量输出 |
| `--document`（可重复）、`--documents-file` | `rerank` | 候选文档输入 |
| `--ocr-task` | `vision describe` | 切换原生 OCR 接口 |
| `--mtu-spec-code`、`--unit-count`、`--duration-hours` | `finetune price` | MTU 后付费询价，无需 `--datasets` |
| `--max-pixels`、`--max-steps`、`--max-token-length`、`--mixed-strategy`、`--batch-size`、`--max-length` | `finetune price` | 使估价与创建任务参数一致 |
| `--augmentation-types`、`--augmentation-ratio`（0.0–2.0） | `finetune text create` | 需同时提供，传入即开启数据增强 |
| `--oss-region`（默认 `cn-beijing`） | `finetune text create` | `--datasets` / `--validations` 支持 `oss://` 原地读取 |
| `--oauth`、`--console-site international`、`--no-browser` | `auth login` | 阿里云账号登录，跨设备授权粘贴回调 URL |
| `--source oss`、`--all` | `skill list` / `skill update` | 保留原 OSS 脚本行为 |
| `--and-activate=false`、`--with-mcp false` | `mcp connect` / `skill add` | 跳过自动开通 MCP 服务 |
| `BAILIAN_PRE=1` | 全局 | DashScope / batch / 工作空间 MaaS 主机改写为预发域名 |

## 使用方式

```bash
# 视频：显式指定域名与模型，异步任务保留返回的 base_url / config
bl video generate --base-url <workspace-endpoint> --model happywan --duration 8 --async
bl video task get <task-id> --base-url <returned-base-url> --config <returned-config>

# 沿用万相 3.0 的旧脚本
bl video generate --model wan3.0-video ...

# 向量与重排
bl embedding create --text "文本" --output json
bl rerank --query "问题" --documents-file docs.json

# 鉴权（推荐 OAuth；推理仍需模型 API Key）
bl auth login --oauth
bl auth status

# 计费类操作先预览再确认
bl finetune mtu instances purchase --dry-run ...
bl finetune mtu instances purchase --yes --follow ...
```

## 限制与注意事项

> **注意**：2.21.0 的视频默认模型变更为**不兼容变更**。旧版 DashScope 公共域名不支持 HappyWan，CLI 会在上传或提交前直接报用法错误；Token Plan 允许显式 `--model happywan`，但仍拒绝 HappyWan Prime 与旧版公共域名。

> **注意**：2.14.0 中 `bl mcp list` 改用普通百炼 API Key，`bl skill list` / `update` 默认改用云端目录，两者均为**不兼容变更**，现有脚本需调整；`bl mcp connect` / `bl skill add` 默认自动开通未启用的 MCP 服务，**可能产生费用**，建议先 `--dry-run`。

> **注意**：2.14.1 调整数据集上传上限——文本 / CPT / decision / TTS 由 200 MB 提升到 300 MB，而图像、视频 ZIP 由 2 GB **收紧**到 1 GB。旧文档或脚本中的 2 GB 假设已过时。

其他约束：

- **计费风险**：`bl finetune mtu instances purchase/scale/renew/unsubscribe` 会产生真实订单，必须 `--yes` 确认；`--dry-run` 仅预览。
- **参数校验**：`finetune text create` 在参数配置声明整数输入时拒绝非正 2 的幂的 `batch_size`；`finetune rl run` 在合并 YAML 与 `--hp` 后拒绝 `max_prompt_length >= max_length`（`--dry-run` 同样生效）；多余的 `--image-voice` / `--video-voice` 报用法错误而非静默丢弃。
- **行为变更**：`finetune train-options` 对目录中找不到且无动态选项的模型以退出码 2 结束（不再返回 `training_options: null`），并通过 `status`（`configured` / `not_configured` / `unverified`）说明原因；MTU 计费任务不再按 Token 估算费用。
- **dry-run 与脱敏**：`video generate/ref/edit` 的 `--dry-run` 不再上传本地素材，Data URI 输入会脱敏。
- **鉴权边界**：OAuth 不发放推理密钥，缺少模型 API Key 时仍需 `--api-key` / `DASHSCOPE_API_KEY`；`auth generate-access-token` 的 AK/SK 参数已改为可选，仅在无已保存凭证时必填。
- **预发路由例外**：`BAILIAN_PRE` 下 `finetune rl` / `opd` 仍走沙箱 SDK 自带的线上管理面网关；预发后端未就绪时按普通请求错误暴露。
- **埋点字段**：2.19.0 起主账号 ID 写入 `uid`，原安装 UUID 改写 `device_id`，依赖旧字段含义的统计需同步调整。

更完整的逐版本条目（含修复项与能力页锚点）请查阅 [更新日志](../../raw/cli/changelog-group/changelog.md)。

## 来源文档

- [更新日志](../../raw/cli/changelog-group.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog-group)
- [更新日志](../../raw/cli/changelog-group/changelog.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog)


