# changelog group

本页汇总阿里云百炼 CLI 的版本更新记录，按版本梳理命令、参数与行为变化，面向开发者与 Agent 快速定位变更点。内容覆盖鉴权配置、模型微调与部署、语音/视频生成、MCP & Skill、Connector 等能力域。完整逐条记录见 [更新日志](../../raw/cli/changelog-group/changelog.md) 及其指向的 GitHub CHANGELOG。

## 概述与查阅方式

- 官方页面按版本号倒序记录每次发布的新增、变更与修复项，每条均链接到对应能力参考页。
- 完整的功能更新、优化和问题修复记录见 GitHub 上的 `CHANGELOG.zh.md`；问题反馈通过 GitHub Issues 提交。
- 如需按能力（而非版本）浏览命令用法，应查阅 CLI 能力参考文档，本组文档只负责"何时变了什么"。

详细版本条目参见 [更新日志](../../raw/cli/changelog-group/changelog.md)。

## 核心能力变更概览

### 配置与鉴权

| 版本 | 变更 |
| --- | --- |
| 2.16.0 | 新增阿里云 OAuth 登录 `bl auth login --oauth`，控制台会话与 OpenAPI 凭证自动续期，可与 API Key / AK/SK 共存 |
| 2.16.0 | `bl auth generate-access-token` 的 AK/SK 参数改为可选，复用已保存凭证 |
| 2.13.0 | `bl auth login --open-api` 未提供 AccessKey 时引导打开控制台配置页 |
| 2.11.0 | 新增全局 `--biz-from <source>`，用于按业务来源统计调用量 |

### 模型微调与数据集

- **2.15.1**：新增训练单元（MTU）计费询价 `bl finetune price --mtu-spec-code`（配合 `--unit-count`、`--duration-hours`）；新增视觉与混训估价参数 `--max-pixels`、`--max-steps`、`--max-token-length`、`--mixed-strategy`。
- **2.14.1**：`create` 输出新增 `parameter_sources` 标明超参来源；数据集上限调整——文本/CPT/decision/TTS 由 200 MB 提升至 300 MB，图像/视频 ZIP 由 2 GB 降至 1 GB。
- **2.13.0**：新增 `bl finetune preset-datasets`；`text create` 支持数据增强（`--augmentation-types` + `--augmentation-ratio`，0.0～2.0）与 `oss://` 数据集条目（`--oss-region` 默认 `cn-beijing`）。
- **2.11.2**：新增决策模型精调流水线（`bl dataset generate` / `split`、`bl finetune decision create`）与动态训练选项查询 `bl finetune train-options`。

### 模型部署

- **2.15.1**：新增 `bl deploy price`，覆盖 `lora` / `cu` / `ptu` / `tpm-mu` / `mu` / `ptu-v2` 六种计费方案，参数与控制台创建页对齐。
- **2.10.5**：新增 `bl deploy router` 命令组管理后付费模型路由（`plan=mr`），策略支持 `EFFECT_FIRST` / `COST_FIRST`；新增容量自动续费开关。

### 语音、视频与翻译

- **2.12.0**：新增 `bl video retalk`（口型驱动，固定模型 `videoretalk`）与 `bl video style`（8 种预设风格，`--style 0`–`7`），均仅北京可用。
- **2.11.0**：新增 `bl speech voice` 音色管理命令组（clone/list/get/update/delete/preview/design）、播客生成 `bl speech generate`，以及 Qwen-MT 翻译命令 `bl text translate` / `bl image translate` / `bl omni translate`。

### MCP、Skill 与 Connector

- **2.15.0**：新增连接器工具链 `bl connector tools --query` / `schema` / `call`。
- **2.14.0**：新增 `bl mcp get`、`bl skill search`；MCP 服务支持批量启停与工具管理。

## 关键参数速查

| 参数 | 所属命令 | 说明 |
| --- | --- | --- |
| `--oauth` / `--no-browser` | `bl auth login` | OAuth 登录；`--no-browser` 打印授权地址，粘贴回调 URL 完成登录，不监听本地端口 |
| `--console-site international` | 全局/鉴权 | 切换国际站 |
| `--mtu-spec-code` `--unit-count` `--duration-hours` | `bl finetune price` | MTU 后付费询价，此模式无需 `--datasets` |
| `--mixed-strategy code:ratio,...` | `bl finetune price` | 混训估价 |
| `--augmentation-types` `--augmentation-ratio` | `bl finetune text create` | 需同时提供，取值 0.0～2.0 |
| `--and-activate=false` / `--with-mcp false` | `bl mcp connect` / `bl skill add` | 跳过自动开通 MCP 服务 |
| `--dry-run` | 多个命令 | 预览操作，不实际执行/提交 |

## 不兼容变更（升级前必读）

以下变更需要调整现有脚本或 Agent 用法，均来自 [更新日志](../../raw/cli/changelog-group/changelog.md)：

1. **2.14.0 · `bl mcp list`**：改用普通百炼 API Key，结果包含本地 Agent 注册信息。
2. **2.14.0 · `bl skill list` / `update`**：默认使用云端目录；原 OSS 脚本需改为 `bl skill list --source oss` / `bl skill update --all`。
3. **2.13.0 · `bl finetune train-options`**：目录中找不到且无动态选项的模型，以用法错误退出码 2 结束，不再返回 `training_options: null`。
4. **2.12.0 · 默认 TTS 模型**：由 `cosyvoice-v3-flash` 改为 `qwen-audio-3.1-tts-flash`；音色 ID 与模型绑定，继续使用 CosyVoice 音色须显式指定 `--model cosyvoice-v3-flash`。

## 限制与注意事项

- **费用风险**：`bl mcp connect` / `bl skill add` 默认自动开通未启用的 MCP 服务，可能产生费用；建议先 `--dry-run` 预览。
- **地域限制**：`bl video retalk` / `bl video style` 仅北京可用；`bl speech generate` 使用默认北京 MaaS 端点时需指定 Workspace ID。
- **估价准确性**：服务端无法预估某配置时费用字段省略，以实际账单为准；图片模型（wan2.7-image*）费用与训练轮数无关；MTU 计费任务不按 Token 估算费用。
- **参数校验**：`batch_size` 声明为整数输入时须为正的 2 的幂；RL 场景 `max_prompt_length >= max_length` 会被拒绝（`--dry-run` 同样生效）。
- **音色约束**：克隆音色后续使用的 `--model` 须与 `--target-model` 一致；Realtime 模型创建时被拒绝；Omni 音色仅支持 clone/list/delete。

> **注意**：原始文档中版本日期存在时序异常——2.15.1 标注为 2026-12-02，晚于其后的 2.16.0（2026-12-01）；同日发布多个版本（如 2.16.0 / 2.15.0 / 2.14.1 均为 2026-12-01）。按版本号判断新旧更可靠，日期仅供参考，请以 GitHub `CHANGELOG.zh.md` 为准。

> **注意**：原始文档在 2.10.5 版本条目处截断（`bl deploy capacity auto-renew` 参数说明不完整），更早版本的变更记录未包含在本页范围内，需查阅完整 CHANGELOG。

## 来源文档

- [更新日志](../../raw/cli/changelog-group/changelog.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog)


