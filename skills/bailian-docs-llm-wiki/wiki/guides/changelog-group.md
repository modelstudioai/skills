# changelog group

`changelog group` 是百炼 CLI 工具的版本演进记录集合，集中描述各功能模块（如精调、部署、语音、视频、数据集等）在不同 CLI 版本中的新增能力、参数变更、行为修复与限制调整。该日志是开发者验证功能可用性、排查兼容性问题及理解服务端契约变更的核心依据。所有变更均以语义化版本号（如 `2.12.1`）组织，并严格对应发布日期。

## 支持的模型/功能

- **精调（Fine-tuning）**：支持文本（`bl finetune text`）、决策（`bl finetune decision`）、强化学习（`bl finetune rl`）和在线蒸馏（`bl finetune opd`）四类训练范式；基础模型覆盖 Qwen 系列（如 `qwen3.8-max`）、Videoretalk、Video-Style-Transform 等 [更新日志](../../raw/cli/changelog-group/changelog.md)。
- **语音（Speech）**：包含音色管理（`bl speech voice`）、播客生成（`bl speech generate`）、TTS 合成（`bl speech synthesize`），默认 TTS 模型已切换为 `qwen-audio-3.1-tts-flash` [更新日志](../../raw/cli/changelog-group/changelog.md)。
- **视频（Video）**：提供口型驱动（`bl video retalk`）、风格迁移（`bl video style`）和编辑（`bl video edit`）能力，当前仅限北京地域 [更新日志](../../raw/cli/changelog-group/changelog.md)。
- **其他核心能力**：包括模型路由（`bl deploy router`）、闲时容量（`--pricing-cycle Hour --duration 8`）、应用/工作流管理（`bl flow-agent`）、文档解析（`bl parsex`）等。

## 关键参数

- `--augmentation-types` / `--augmentation-ratio`：用于 `bl finetune text create`，启用预置数据集增强，二者必须同时指定，`ratio` 范围为 `0.0–2.0`。
- `--modality` / `--reasoning-mode`：适用于配置了动态训练选项的模型，在 `bl finetune text create` 和 `bl finetune params` 中生效。
- `--oss-region`：配合 `--datasets oss://...` 使用，指定 OSS Bucket 所在地域（默认 `cn-beijing`），由 CLI 原样透传至服务端。
- `--biz-from <source>`：全局参数，所有命令均支持，用于声明业务来源，便于后端按来源统计 PV/UV。
- `--model auto`：在 AIGC 类命令（如 `bl image generate`）中启用百炼自研 MCP 自动路由。

## 使用方式

- CLI 版本需 ≥ `2.8.0` 才支持 AK/SK 鉴权（`BAILIAN_ACCESS_KEY_ID` 等环境变量）及 `aliyun bl` 入口调用。
- 精调任务创建前，建议先运行 `bl finetune params --base-model <id>` 查询合法超参范围；若控制台登录态有效，`bl finetune text create` 会自动补齐默认值并拦截非法组合。
- OSS 数据集路径（`oss://bucket/key`）直接由服务端读取，CLI 不校验本地文件、不上传、跳过样本数预检。
- `bl finetune train-options` 返回 `status` 字段（`configured`/`not_configured`/`unverified`），用于诊断 `training_options: null` 的根本原因，而非简单忽略。

## 限制和注意事项

> **注意**：`bl finetune text create` 在未指定 `n_epochs`、`batch_size` 或 `max_length` 时，**不再**由 CLI 补齐默认值；服务端将直接拒绝提交（见 [更新日志](../../raw/cli/changelog-group/changelog.md) 中 `2.12.1` 条目）。此前版本（≤ `2.11.2`）存在本地补齐逻辑，已废弃。

- `bl video retalk` 与 `bl video style` 仅在北京地域可用，跨地域调用将失败。
- 8 小时闲时容量（`--pricing-cycle Hour --duration 8`）不可变配、续订、自动续费、释放或退订，到期自动失效，且仅在 UTC+8 22:00–24:00 售卖。
- `bl speech voice clone` 创建的音色，后续必须通过 `--model` 显式指定对应目标模型（如 `cosyvoice-v3-flash`），否则无法使用；Omni 音色仅支持 `clone`/`list`/`delete`，不支持 `update` 或 `preview`。
- `bl deploy delete` 对 `plan=mr`（模型路由）类型资源，允许 RUNNING 状态下直接删除，无需先停机；但对 PTU 类型，仍需确保实例处于 STOPPED 状态。

## 来源文档

- [更新日志](../../raw/cli/changelog-group/changelog.md)


