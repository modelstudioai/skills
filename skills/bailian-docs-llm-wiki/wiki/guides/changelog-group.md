# changelog group

`changelog group` 是百炼 CLI 中按功能模块组织的版本变更归类机制，用于结构化呈现各能力域（如模型微调、MCP & Skill、视频生成等）在不同 CLI 版本中的新增、变更与修复。该分组不对应单一命令，而是贯穿所有 `bl <subcommand>` 的演进逻辑，帮助开发者快速定位影响自身集成的关键变更点。变更记录严格区分兼容性（如标注“不兼容变更，需调整现有用法”），并关联到具体能力文档以供深入查阅。

## 支持的模型/功能

- **模型微调**：覆盖 SFT（`bl finetune text create`）、决策模型精调（`bl finetune decision create`）、强化学习（`bl finetune rl run`）和在线蒸馏（`bl finetune opd run`）全链路；支持动态训练选项查询（`bl finetune train-options`）与参数预检（`bl finetune params`）。详见 [模型微调](../../raw/cli/changelog-group/changelog.md)。
- **MCP & Skill**：提供 MCP 服务生命周期管理（`bl mcp get/list/connect`）与 Skill 全生命周期操作（`bl skill search/list/add/update`），支持云端目录优先、本地注册信息透出及自动开通 MCP 服务（可能产生费用）。详见 [MCP & Skill · bl mcp get](../../raw/cli/changelog-group/changelog.md)。
- **视频生成与编辑**：包含口型驱动（`bl video retalk`）、风格迁移（`bl video style`）及通用编辑（`bl video edit`）三类能力，当前仅限北京地域。详见 [视频生成与编辑](../../raw/cli/changelog-group/changelog.md)。
- **语音合成与识别**：新增音色克隆与管理（`bl speech voice`）、播客生成（`bl speech generate`）、多模态翻译（`bl omni translate`）等；默认 TTS 模型已切换为 `qwen-audio-3.1-tts-flash`。详见 [语音合成与识别](../../raw/cli/changelog-group/changelog.md)。

## 关键参数

- `--dry-run`：广泛用于高风险操作（如 `bl mcp connect`、`bl finetune rl run`、`bl deploy router create`），预览执行效果而不实际提交，避免误操作。
- `--source oss` / `--all`：用于 `bl skill list` 和 `bl skill update`，显式指定数据源或批量操作范围，解决 2.13.0 版本中默认行为变更带来的兼容性问题。
- `--and-activate=false` / `--with-mcp false`：在 `bl mcp connect` 和 `bl skill add` 中跳过自动开通 MCP 服务，规避非预期计费。
- `--modality` / `--reasoning-mode`：仅对配置了动态训练选项的模型生效，用于 `bl finetune text create`，需配合 `bl finetune train-options` 查询合法取值。
- `--biz-from <source>`：全局参数（2.11.0 起），所有命令均支持，用于声明业务来源，便于后端按来源统计 PV/UV。

## 使用方式

- 变更按语义分组（如 “MCP & Skill”、“模型微调”），每组内按 `新增` / `变更` / `修复` 分类，条目末尾均附带指向能力文档的锚点链接。
- 不兼容变更明确标注“（不兼容变更，需调整现有用法）”，例如 `bl mcp list` 在 2.14.0 中改用普通 API Key 并透出本地注册信息，旧脚本需适配认证方式与响应结构。
- 所有命令变更均需结合对应能力文档验证行为细节，例如 `bl finetune rl run` 的沙箱网络限制与代理变量优先级规则，详见 [模型微调 · bl finetune rl run](../../raw/cli/changelog-group/changelog.md)。

## 限制和注意事项

> **注意**：`bl mcp list` 在 2.14.0 版本中结果包含本地 Agent 注册信息，但该行为依赖 CLI 运行时环境中的本地注册状态，若 Agent 未在当前终端会话中注册，则不会出现在列表中——这与控制台侧的全局 MCP 服务视图存在差异，不可用于一致性校验。

> **注意**：`bl finetune train-options` 在 2.13.0 中对未知模型返回退出码 2（用法错误），而 2.11.2 版本描述为返回 `training_options: null`。此为明确的不兼容变更，旧脚本需将 `null` 响应处理逻辑替换为捕获非零退出码并解析 `status` 字段（值为 `unverified` 或 `not_configured`）。

- 闲时容量（`--pricing-cycle Hour --duration 8`）仅在 UTC+8 22:00–24:00 售卖，且不可变配、续订、自动续费、释放或退订，到期自动失效。
- `bl speech generate` 的参考音频仅支持本地 WAV/MP3/OGG Opus 文件或 `@voice1`…`@voice3` 占位符，不接受系统音色 ID 或已克隆音色 ID；使用默认北京 MaaS 端点时必须显式指定 Workspace ID。
- `bl deploy router` 创建后立即进入 RUNNING 状态，`bl deploy delete` 允许直接删除 RUNNING 路由，无需先停机——但路由被删除后，所有指向该路由的流量将失败，需确保上游已切换。

## 来源文档

- [更新日志](../../raw/cli/changelog-group/changelog.md)


