# changelog group

`changelog group` 是百炼 CLI 的版本变更聚合视图，按语义分组（如“模型微调”“MCP & Skill”）组织各版本新增、变更与修复项，便于开发者快速定位功能演进路径和兼容性影响。该分组不对应单一命令，而是对 CLI 所有子命令变更的逻辑归类，其内容直接映射至 CLI 源码仓库的 `CHANGELOG.zh.md` 主干记录。所有变更均需结合具体能力文档理解上下文与约束条件，例如参数行为变化可能依赖服务端校验逻辑。

## 支持的模型/功能

- **模型微调**：覆盖 SFT、RL（强化学习）、OPD（在线蒸馏）、决策模型精调等全链路，支持 `bl finetune text/create`、`bl finetune rl/run`、`bl finetune opd/run` 等命令；新增 `preset-datasets` 查询预置数据集、`--augmentation-types` 数据增强、`--modality` 与 `--reasoning-mode` 动态训练模式配置。  
- **MCP & Skill**：提供 `bl mcp get/list/connect/tools` 和 `bl skill search/list/add/update`，支持官方/私有 Skill 管理、MCP 服务启停与工具调用，详见 [MCP & Skill · bl mcp get](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-get)。  
- **视频生成与编辑**：新增 `bl video retalk`（口型驱动）与 `bl video style`（风格迁移），固定模型 `videoretalk` / `video-style-transform`，仅限北京地域，详见 [视频生成与编辑](../capabilities/model-invocation/video.md#bl-video-retalk)。  
- **语音合成与识别**：新增 `bl speech voice` 音色克隆与管理、`bl speech generate` 多参考音频播客生成、`bl speech voice design` 文本生音色，详见 [语音合成与识别](../capabilities/model-invocation/speech.md)。  
- **模型部署**：新增 `bl deploy router` 后付费路由管理、8 小时闲时容量（`--pricing-cycle Hour --duration 8`）、`bl deploy capacity auto-renew` 自动续费控制，详见 [模型部署 · bl deploy router create](../capabilities/training-deployment/deploy.md#bl-deploy-router-create)。

## 关键参数

- `--batch-size`：在 `bl finetune price` 和 `bl finetune text create` 中用于估价与训练，2.14.1 起要求为正的 2 的幂（[原文标题](../../raw/cli/changelog-group/changelog.md)）。  
- `--max-prompt-length`：`bl finetune rl run` 中强制校验 `>= max_length`，合并 YAML 与 `--hp` 后生效，`--dry-run` 同样触发（[原文标题](../../raw/cli/changelog-group/changelog.md)）。  
- `--oss-region`：`bl finetune text create` 支持 `oss://` 数据集路径时指定地域，默认 `cn-beijing`（[原文标题](../../raw/cli/changelog-group/changelog.md)）。  
- `--dry-run`：广泛用于预览高风险操作，如 `bl mcp connect`（跳过自动开通）、`bl finetune rl run`（打包规格预览）、`bl deploy capacity auto-renew enable`（试运行预检）。  
- `--biz-from <source>`：全局参数，所有命令支持，用于声明业务来源以统计 PV/UV（2.11.0 新增）。

## 使用方式

- 版本变更按语义分组呈现（如“模型微调”“MCP & Skill”），每组内按时间倒序列出版本号、日期及条目类型（新增/变更/修复）。  
- 命令级变更需结合具体子命令文档使用，例如 `bl finetune rl authorize` 的白名单检查逻辑见 [模型微调 · bl finetune rl run](../capabilities/training-deployment/finetune.md#bl-finetune-rl-run)，而 `bl mcp list` 的 API Key 认证变更见 [MCP & Skill · bl mcp list](../capabilities/agent-infrastructure/mcp-skill.md#bl-mcp-list)。  
- 不兼容变更明确标注（如 2.14.0 中 `bl mcp list` 改用普通 API Key、2.13.0 中 `bl finetune train-options` 对未知模型返回错误码 2），需调整现有脚本或调用逻辑。

## 限制和注意事项

> **注意**：文档中“图像、视频 ZIP 改为 1 GB（原 2 GB）”与历史描述矛盾——原始文档 2.14.1 明确写为“图像、视频 ZIP 改为 1 GB（原 2 GB）”，但此变更实际降低了上限，需确认是否为笔误；当前行为以服务端实际校验为准，建议上传前本地校验文件大小。  
- 数据集上传：文本/CPT/decision/TTS 上限为 300 MB；图像/视频 ZIP 为 1 GB；未传 `--schema` 时从 ZIP 内首条 `data.jsonl` 推断格式，失败需显式指定（2.14.1）。  
- RL/OPD 沙箱：`bl finetune rl run` 仅支持 macOS/Linux，沙箱内出站网络被阻断时会报 `EPERM`/`EACCES` 等错误并提示双语解决方案（2.10.4）。  
- 闲时容量：`--pricing-cycle Hour --duration 8` 创建的实例仅在 UTC+8 22:00–24:00 售卖，不可变配、续订、自动续费、释放或退订，到期自动失效（2.10.5）。  
- 默认模型变更：TTS 默认模型自 2.12.0 起改为 `qwen-audio-3.1-tts-flash`，CosyVoice 音色需显式指定 `--model cosyvoice-v3-flash`（2.12.0）。

## 来源文档

- [更新日志](../../raw/cli/changelog-group/changelog.md)


