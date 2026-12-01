# changelog group

`changelog group` 是百炼 CLI 中用于组织和呈现版本迭代历史的逻辑分组机制，它将功能变更、参数调整、行为优化与问题修复按语义聚类（如 MCP & Skill、模型微调、视频生成等），便于开发者快速定位影响范围并评估升级适配成本。该分组不对应单一命令，而是贯穿所有 CLI 命令的版本演进视图；其结构由 CLI 发布流程自动生成，并与服务端能力变更强同步。变更详情均以语义化版本（SemVer）为锚点，关键不兼容变更明确标注。

## 支持的模型/功能

- **MCP & Skill 管理**：支持 `bl mcp` 和 `bl skill` 命令组的全生命周期操作，包括服务启停、工具搜索/调用、Skill 搜索/安装/版本固定等，详见 [MCP & Skill · bl mcp get](../../raw/cli/changelog-group/changelog.md)。
- **模型微调**：覆盖 SFT、RL、OPD、决策模型精调四类流水线，提供 `bl finetune text/create`、`bl finetune rl/run`、`bl finetune opd/run` 等命令，支持数据增强、OSS 数据源、动态训练选项查询等能力，详见 [模型微调](../../raw/cli/changelog-group/changelog.md)。
- **视频生成与编辑**：新增 `bl video retalk`（口型驱动）与 `bl video style`（风格迁移）命令，限定北京地域且使用固定模型（`videoretalk` / `video-style-transform`），详见 [视频生成与编辑](../../raw/cli/changelog-group/changelog.md)。
- **语音合成与识别**：包含音色克隆（`bl speech voice clone`）、播客生成（`bl speech generate`）、多模态翻译（`bl omni translate`）等，TTS 默认模型已切换为 `qwen-audio-3.1-tts-flash`，详见 [语音合成与识别](../../raw/cli/changelog-group/changelog.md)。

## 关键参数

- `--dry-run`：广泛用于高风险操作（如 `bl mcp connect`、`bl finetune rl run`、`bl deploy router create`），预览变更效果而不实际执行，避免误操作引发计费或状态变更。
- `--source oss` / `--all`：用于 `bl skill list` 和 `bl skill update`，显式指定数据源或批量操作范围，解决 2.13.0 版本中默认行为变更带来的兼容性问题。
- `--and-activate=false` / `--with-mcp false`：在 `bl mcp connect` 和 `bl skill add` 中禁用自动开通 MCP 服务，规避非预期费用。
- `--modality` / `--reasoning-mode`：仅对配置了动态训练选项的模型生效，需配合 `bl finetune train-options` 查询后使用。
- `--biz-from <source>`：全局参数（2.11.0 起），所有命令均支持，用于声明业务来源，支撑后端用量统计（PV/UV）。

> **注意**：`bl finetune train-options` 在 2.11.2 引入时返回 `training_options: null` 表示“无需训练选项”，但 2.13.0 变更为以退出码 2 报错并返回 `status: "not_configured"`，二者语义冲突。实际行为以 2.13.0 为准，旧脚本需适配错误处理逻辑。

## 使用方式

- 所有变更均按版本号组织，推荐通过 `bl --version` 确认本地 CLI 版本，再对照 [更新日志](../../raw/cli/changelog-group/changelog.md) 查阅对应小节。
- 不兼容变更（如 `bl mcp list` 认证方式变更、`bl skill list` 默认源变更）均标注 **（不兼容变更，需调整现有用法）**，升级前必须检查脚本调用链。
- 新增命令（如 `bl flow-agent`、`bl video retalk`）需确保 CLI ≥ 对应版本（2.10.0 / 2.12.0），低版本调用将报 `unknown command` 错误。
- 功能依赖服务端能力，部分命令（如 `bl deploy router`）要求后端已开通对应服务（如 MR 路由），否则返回明确错误而非静默失败。

## 限制和注意事项

- **地域限制**：`bl video retalk` 和 `bl video style` 仅支持北京地域；`bl speech generate` 使用默认 MaaS 端点时需显式传入 `--workspace-id`。
- **模型绑定约束**：自定义音色（`bl speech voice clone`）必须与 `bl speech synthesize` 的 `--model` 参数严格匹配目标模型（CosyVoice/Qwen-Audio/Omni），不匹配将报错。
- **闲时容量不可变性**：8 小时闲时 PTU 实例（`--pricing-cycle Hour --duration 8`）创建后不可变配、续订、自动续费、释放或退订，到期自动失效。
- **沙箱网络隔离**：RL/OPD 训练任务在托管沙箱中运行，若宿主环境阻断出站网络（如企业防火墙），会触发双语提示并建议设置 `HTTPS_PROXY` 或改用普通终端执行。
- **符号链接处理**：CLI 下载文件时会穿透符号链接写入真实路径，同时保留原链接（2.11.1 修复），但不支持对符号链接本身进行原子性替换操作。

## 来源文档

- [更新日志](../../raw/cli/changelog-group/changelog.md)


