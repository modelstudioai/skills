# changelog group

本页汇总阿里云百炼 CLI（`bl`）的版本更新记录，按版本梳理命令、参数与行为变化，面向开发者与 Agent 查阅。内容覆盖鉴权配置、模型微调与部署、MCP/Skill、Connector、语音与视频生成等能力域的新增、变更与修复。完整逐条记录以官方 [CHANGELOG.zh.md](https://github.com/modelstudioai/cli/blob/main/CHANGELOG.zh.md) 为准，详细条目见 [更新日志](../../raw/cli/changelog-group/changelog.md)。

## 覆盖的能力域

CLI 的更新按以下能力域组织，可按需定位对应版本的变更：

| 能力域 | 代表命令 |
| --- | --- |
| 配置与工具（鉴权） | `bl auth login/status/generate-access-token`、`bl update` |
| 用量与配额 | `bl token-plan` |
| 模型微调 | `bl finetune price/params/train-options/text create/decision create` |
| 模型部署 | `bl deploy price/router/capacity` |
| 数据集管理 | `bl dataset upload/validate/generate/split` |
| MCP & Skill | `bl mcp get/list/tools/connect`、`bl skill search/list/update/add` |
| Connector | `bl connector tools/schema/call` |
| 语音合成与识别 | `bl speech synthesize/voice/generate` |
| 视频生成与编辑 | `bl video retalk/style/edit` |
| 文本对话与全模态 | `bl text translate`、`bl image translate`、`bl omni translate` |

## 关键新增功能与参数

### 鉴权与配置

- **阿里云 OAuth 登录**（2.16.0）：`bl auth login --oauth` 使用阿里云账号登录，默认中国站，国际站加 `--console-site international`；控制台会话与 OpenAPI 凭证自动续期，可与 API Key、AK/SK 共存。`--no-browser` 打印授权地址，在其他设备授权后粘贴完整回调 URL 完成登录，不监听本地端口。
- `bl auth generate-access-token`（2.16.0）：AK/SK 参数改为可选，复用已保存的 OpenAPI 凭证（含 OAuth 托管会话），仅在无凭证时才需 `--access-key-id` / `--access-key-secret`。
- 全局 `--biz-from <source>`（2.11.0）：所有命令支持声明业务来源，便于按来源统计 PV/UV。

### 模型微调与估价

- **MTU 计费**（2.15.1）：`bl finetune price --mtu-spec-code` 按训练单元后付费询价，配合 `--unit-count`、`--duration-hours`（单价为每单元每小时），此模式不再需要 `--datasets`。
- **视觉与混训估价**（2.15.1）：`bl finetune price` 新增 `--max-pixels`、`--max-steps`、`--max-token-length`、`--mixed-strategy code:ratio,...`；图片模型（wan2.7-image\*）与训练轮数无关。
- **超参来源与预检**（2.14.1 / 2.11.2）：`create` 输出 `parameter_sources` 标明每个超参取值来源；`bl finetune params` 在控制台登录态可用时自动补齐默认值并拦截非法组合，JSON 输出含 `precheck` 字段。
- **数据增强与 OSS 输入**（2.13.0）：`bl finetune text create` 新增 `--augmentation-types` / `--augmentation-ratio`（0.0～2.0，需同时提供）；`--datasets` / `--validations` 支持 `oss://` 条目，`--oss-region` 默认 `cn-beijing`。
- **决策模型精调流水线**（2.11.2）：`bl dataset generate` → `bl dataset split` → `bl finetune decision create`（LoRA / efficient_sft）。

### 模型部署

- `bl deploy price`（2.15.1）：控制台专属询价，覆盖 `lora` / `cu` / `ptu` / `tpm-mu` / `mu` / `ptu-v2` 六种计费方案，参数与控制台创建页对齐。
- `bl deploy router`（2.10.5）：管理后付费模型路由（`plan=mr`），`create` 通过 `--strategy`（`EFFECT_FIRST` / `COST_FIRST`）与 `--candidates` 创建后立即 RUNNING。

### MCP / Skill / Connector

- `bl connector tools/schema/call`（2.15.0）：查找连接器工具与已授权实例、查看入参、执行工具。
- `bl mcp get`、`bl skill search`（2.14.0）：查看 MCP 服务详情、搜索官方与私有 Skill，云端 Skill 支持固定版本与离线移除。

### 语音与视频

- `bl speech voice`（2.11.0）：`clone/list/get/update/delete/preview` 管理自定义音色，后续 `--model` 须与克隆时的 `--target-model` 一致；Omni 音色仅支持 `clone/list/delete`，Realtime 模型创建时被拒绝。
- `bl video retalk` / `bl video style`（2.12.0）：口型视频（`videoretalk`）与风格转换（`video-style-transform`），均**仅北京**。

## 使用方式

- 按版本查阅具体命令与参数变化，参见 [更新日志](../../raw/cli/changelog-group/changelog.md) 中对应版本小节（如 `2.16.0`、`2.15.1`）。
- 每条变更均附带能力参考链接，可跳转到对应命令的完整参数说明。
- 遇到问题或提交需求，前往 [GitHub Issues](https://github.com/modelstudioai/cli/issues)。

## 限制与注意事项

> **注意**：以下为**不兼容变更**，升级后需调整现有用法：
> - `bl mcp list`（2.14.0）改用普通百炼 API Key，结果包含本地 Agent 注册信息。
> - `bl skill list` / `bl skill update`（2.14.0）默认使用云端目录；原 OSS 脚本需改用 `bl skill list --source oss` / `bl skill update --all`。
> - `bl finetune train-options`（2.13.0）对目录中找不到且无动态选项的模型，以用法错误退出码 2 结束，不再返回 `training_options: null`。

> **注意**：`bl mcp connect` / `bl skill add`（2.14.0）默认自动开通未启用的 MCP 服务，**可能产生费用**；可用 `--dry-run` 预览，或 `--and-activate=false` / `--with-mcp false` 跳过。`bl deploy capacity auto-renew enable/disable` 属高风险计费操作。

> **注意**：默认 TTS 模型自 2.12.0 起改为 `qwen-audio-3.1-tts-flash`（原 `cosyvoice-v3-flash`）。音色 ID 与模型绑定，使用 CosyVoice 音色须显式指定 `--model cosyvoice-v3-flash`。

其他约束：

- **数据集上限**（2.14.1）：文本、CPT、decision、TTS 微调数据集上限 300 MB（原 200 MB）；图像、视频 ZIP 改为 1 GB（原 2 GB）。未传 `--schema` 时从 ZIP 内首条 `data.jsonl` 识别内容，失败时请传 `--schema image|video`。
- **参数校验**：`batch_size` 声明为整数输入时须为正的 2 的幂（2.14.1）；RL `max_prompt_length >= max_length` 会被拒绝，`--dry-run` 同样生效。
- **估价兜底**：服务端无法预估某配置时费用字段省略，以实际账单为准；MTU 计费任务不再按 Token 估算费用。

更多细节与历史版本请以 [更新日志](../../raw/cli/changelog-group/changelog.md) 及官方 CHANGELOG 为准。

## 来源文档

- [更新日志](../../raw/cli/changelog-group/changelog.md)


