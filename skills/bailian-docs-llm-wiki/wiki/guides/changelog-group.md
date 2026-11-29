# changelog group

`changelog group` 是百炼 CLI 工具中用于组织和追踪各功能模块版本演进的逻辑分组，聚焦于命令行能力的持续交付与兼容性保障。该分组不对应单一服务，而是通过语义化版本（如 `2.12.1`）聚合 CLI 客户端在精调、部署、语音、视频、AIGC 等垂直领域的增量变更。所有变更均经严格预检与服务端协同校验，确保本地命令行为与后端 API 语义一致。

## 支持的模型/功能

- **精调（Fine-tuning）**：支持文本精调（`bl finetune text`）、决策模型精调（`bl finetune decision`）、强化学习（`bl finetune rl`）和在线蒸馏（`bl finetune opd`）四类训练范式；新增 `bl finetune preset-datasets` 查询预置数据集，[原文标题](../../raw/cli/changelog-group/changelog.md) 中明确其返回字段为 `dataset_code`、`dataset_title`、`dataset_desc`。
- **语音（Speech）**：覆盖音色管理（`bl speech voice`）、文字转语音（`bl speech synthesize`）、播客生成（`bl speech generate`）及语音识别；默认 TTS 模型已切换为 `qwen-audio-3.1-tts-flash`，[原文标题](../../raw/cli/changelog-group/changelog.md) 指出 CosyVoice 音色需显式指定 `--model cosyvoice-v3-flash`。
- **视频（Video）**：提供口型驱动（`bl video retalk`）、风格迁移（`bl video style`）及通用编辑（`bl video edit`）能力；`bl video retalk` 仅在北京地域可用，且固定使用 `videoretalk` 模型，[原文标题](../../raw/cli/changelog-group/changelog.md) 明确标注此限制。
- **其他核心能力**：包括模型路由（`bl deploy router`）、闲时容量（8 小时 PTU）、应用管理（`bl flow-agent`）、文档解析（`bl parsex`）、批量任务（`bl batch`）及知识库初始化（`bl knowledge init`）等。

## 关键参数

- `--augmentation-types` / `--augmentation-ratio`：配对使用，启用数据增强；前者为小写数据集编码列表，后者为对应倍率（0.0–2.0），见 [原文标题](../../raw/cli/changelog-group/changelog.md)。
- `--modality` / `--reasoning-mode`：适用于支持动态训练选项的模型，影响超参推荐与校验逻辑（如 `bl finetune text create` 和 `bl finetune params`）。
- `--oss-region`：配合 `oss://<bucket>/<object key>` 类型数据集路径使用，默认 `cn-beijing`，原样下发至服务端。
- `--biz-from <source>`：全局参数，所有命令均支持，用于声明业务来源以支撑 PV/UV 统计。
- `--output text|json`：强制输出格式；`--output` 仅接受这两个值，其他取值将在执行前被拒绝（2.10.1 版本修复）。

## 使用方式

- 所有命令均以 `bl <subcommand>` 形式调用，例如：
  ```bash
  bl finetune text create --base-model qwen3.5 --datasets oss://my-bucket/data.jsonl --oss-region cn-shanghai
  bl speech voice clone --name my-voice --audio ./ref.wav --target-model qwen-audio-3.1-tts-flash
  bl deploy router create --name my-router --strategy COST_FIRST --candidates qwen3.5,qwen3.8
  ```
- 登录态影响参数预检：控制台登录后，`bl finetune params` 和 `bl finetune text create` 会自动补齐训练选项默认值并拦截非法组合；无登录态时降级为警告并透传服务端。
- OSS 数据路径（`oss://...`）由服务端直接读取，不上传、不校验本地文件，跳过样本数预检，但需确保 Bucket 地域与 `--oss-region` 一致。

## 限制和注意事项

> **注意**：`bl app` 命令组（如 `bl app create`）已在 2.10.0 版本废弃，应改用 `bl flow-agent`，[原文标题](../../raw/cli/changelog-group/changelog.md) 明确提示“将在未来版本移除”，避免新项目依赖已弃用接口。

- **地域限制**：`bl video retalk`、`bl video style`、`bl cmodel base-models/import` 等命令仅支持北京地域（`cn-beijing`）；跨地域调用将失败。
- **模型绑定约束**：自定义音色克隆时指定的 `--target-model` 必须与后续 `bl speech synthesize` 的 `--model` 严格一致；Omni 音色仅支持 `clone`/`list`/`delete`，不支持 `update` 或 `preview`。
- **闲时容量不可变**：8 小时闲时 PTU 实例创建后不可变配、续订、自动续费、释放或退订，到期自动失效，且仅在 UTC+8 22:00–24:00 售卖。
- **RL/OPD 沙箱环境**：`bl finetune rl run` 和 `bl finetune opd run` 仅支持 macOS/Linux，依赖托管 Python 运行时；沙箱网络被阻断时会明确提示 `EPERM`/`EACCES` 等错误码，并引导配置代理。
- **免费额度行为**：`bl usage freetier` 在模型列表未解析完成时，会标明“范围为全部模型且尚未解析”，而非误判为确定集合（2.10.1 修复）。

## 来源文档

- [更新日志](../../raw/cli/changelog-group/changelog.md)


