# cli changelog group

本页汇总阿里云百炼 CLI（`bl`）的版本更新记录入口与近期关键变更，面向开发者与 Agent 快速定位命令、参数和行为变化。完整的逐版本记录见 [更新日志](../../raw/cli/changelog-group/changelog.md)，功能更新、优化与问题修复的原始记录维护在 GitHub 的 `CHANGELOG.zh.md`。如需按能力浏览而非按版本查阅，请转向 CLI 能力参考文档。

## 文档结构与入口

[更新日志](../../raw/cli/changelog-group.md) 本身是一个分组索引页，仅指向下属的实际更新日志页面。真正的版本记录位于 [更新日志](../../raw/cli/changelog-group/changelog.md)，按版本号倒序排列，每个版本标注发布日期与变更分类（如 Managed Agent、模型微调、配置与工具等）。

- 问题反馈与新需求：GitHub Issues（`modelstudioai/cli`）。
- 完整变更记录：仓库中的 `CHANGELOG.zh.md`。

## 近期关键变更速览

以下按能力域归纳近期版本的重要新增与行为变化，便于快速判断是否需要升级或调整用法。

### 鉴权与配置

- **OAuth 登录**（2.16.0）：`bl auth login --oauth` 使用阿里云账号登录，控制台会话与 OpenAPI 凭证自动续期；国际站用 `--console-site international`；`--no-browser` 打印授权地址，跨设备粘贴回调 URL 完成登录。
- **鉴权推荐调整**（2.18.0）：欢迎横幅、配置 UI 与文档优先推荐 OAuth。但 OAuth 不发放推理密钥，缺少模型 API Key 时仍需 `--api-key` / `DASHSCOPE_API_KEY`。
- `bl auth generate-access-token`（2.16.0）：AK/SK 参数改为可选，复用已保存凭证。

> **注意**：OAuth 登录不会发放模型推理密钥。即使已通过 OAuth 登录，调用推理类命令仍需单独配置 API Key，不要误以为 OAuth 可替代 `DASHSCOPE_API_KEY`。

### 模型调用

- `bl embedding create`（2.18.0）：文本默认 `text-embedding-v4`，含媒体默认 `qwen3-vl-embedding`，多模态融合用 `--fuse`。
- `bl rerank`（2.18.0）：默认 `qwen3-rerank`，另支持 `gte-rerank-v2`、`qwen3.7-text-rerank`、`qwen3-vl-rerank`。
- `bl text chat --builtin-tool`（2.18.0）：启用 Responses 内置工具（`web_search`、`code_interpreter` 等）。
- `bl vision describe --ocr-task`（2.18.0）：切换 DashScope 原生 OCR，默认模型 `qwen-vl-ocr`。
- `bl video retalk` / `bl video style`（2.12.0）：口型视频与风格转换，均固定模型且**仅北京**可用。

### 微调、部署与计费

- `bl finetune mtu`（2.18.2）：端到端管理预付费训练单元（MTU），`purchase` / `scale` / `renew` / `unsubscribe` 会产生真实计费订单，需 `--yes` 确认，`--dry-run` 仅预览。
- `bl deploy price`（2.15.1）：覆盖六种计费方案的控制台专属询价。
- `bl finetune price`（2.14.1 / 2.15.1）：新增 `--batch-size`、`--max-length`、`--max-pixels`、`--mixed-strategy` 等估价参数，与创建任务参数对齐。

### Agent 基础设施

- `bl managed-agent usage`（2.20.0）：用量汇总与趋势查询。
- Session 资源挂载（2.20.0）：`--resource` 挂载记忆库。
- `bl connector tools/schema/call`（2.15.0）、`bl mcp get`、`bl skill search`（2.14.0）。

## 不兼容变更与注意事项

升级到相关版本前，请重点关注以下破坏性变更：

- **`bl mcp list`**（2.14.0）：改用普通百炼 API Key，结果包含本地 Agent 注册信息，需调整现有用法。
- **`bl skill list` / `bl skill update`**（2.14.0）：默认改用云端目录；原 OSS 脚本需改为 `bl skill list --source oss` / `bl skill update --all`。
- **`bl finetune train-options`**（2.13.0）：目录中找不到且无动态选项的模型，以退出码 2 结束，不再返回 `training_options: null`。
- **`bl mcp connect` / `bl skill add`**（2.14.0）：默认自动开通未启用的 MCP 服务，**可能产生费用**；用 `--dry-run` 预览或 `--and-activate=false` / `--with-mcp false` 跳过。

> **注意**：数据集上传上限在 2.14.1 发生调整——文本/CPT/decision/TTS 由 200 MB 提升至 300 MB，而图像/视频 ZIP 由 2 GB **下调**至 1 GB。旧文档或脚本中沿用的 2 GB 上限已过时，超限会直接报错。

> **注意**：默认 TTS 模型在 2.12.0 由 `cosyvoice-v3-flash` 改为 `qwen-audio-3.1-tts-flash`。音色 ID 与模型绑定，切换默认模型后原 CosyVoice 音色不再适用，需相应更新音色配置。

更多逐版本细节请以 [更新日志](../../raw/cli/changelog-group/changelog.md) 为准。

## 来源文档

- [更新日志](../../raw/cli/changelog-group.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog-group)
- [更新日志](../../raw/cli/changelog-group/changelog.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog)


