# cli changelog group

阿里云百炼 CLI 更新日志的文档分组入口，汇总了 CLI 各版本的命令、参数与行为变化记录。该分组面向开发者与 Agent，便于按版本追踪功能演进；完整变更记录另见 GitHub 上的 [CHANGELOG.zh.md](https://github.com/modelstudioai/cli/blob/main/CHANGELOG.zh.md)。

## 分组结构

本分组为目录型页面，[更新日志](../../raw/cli/changelog-group.md) 仅包含一个子文档索引：

| 子文档 | 路径 | 说明 |
| --- | --- | --- |
| 更新日志（正文） | `changelog-group/changelog.md` | 按版本号倒序记录 CLI 的命令新增、变更与修复 |

实际内容全部位于 [更新日志](../../raw/cli/changelog-group/changelog.md)，本页不重复维护版本条目。如需按能力而非版本浏览，参见 CLI 能力参考（capabilities）。

## 核心内容概览

[更新日志](../../raw/cli/changelog-group/changelog.md) 覆盖的能力域包括：

- **模型调用**：`bl text chat`（内置工具 `web_search`、`code_interpreter` 等）、`bl embedding create`、`bl rerank`、`bl vision describe --ocr-task`、`bl video retalk` / `bl video style`、语音合成与识别。
- **训练与部署**：`bl finetune`（text / rl / mtu / price / preset-datasets）、`bl deploy price`、`bl dataset upload` / `validate` / `create` / `publish`。
- **Agent 基础设施**：`bl managed-agent`（usage / agent create / session 资源挂载）、`bl mcp`、`bl skill`、`bl connector`。
- **平台管理**：`bl auth login --oauth` / `--open-api`、`bl auth status`、`bl token-plan`、`bl usage freetier`、`bl eval` 评测体系。

### 关键参数与使用方式

- **鉴权**：优先推荐 `bl auth login --oauth`（国际站加 `--console-site international`，无浏览器环境用 `--no-browser` 粘贴回调 URL）。OAuth 不发放推理密钥，模型调用仍需 `--api-key` 或 `DASHSCOPE_API_KEY`。
- **计费类命令**：`bl finetune mtu instances purchase / scale / renew / unsubscribe` 会产生真实订单，默认输出计划并要求 `--yes` 确认，可用 `--dry-run` 仅预览。
- **预发路由**：设置环境变量 `BAILIAN_PRE=1` 可将 DashScope 等主机改写为预发域名；`finetune rl` / `opd` 例外，仍走线上管理面网关。
- **输出格式**：多数命令支持 `--output json` 获取完整结构化结果，文本模式以表格呈现。

## 限制和注意事项

- **不兼容变更**需重点关注：2.14.0 起 `bl mcp list` 改用普通百炼 API Key；`bl skill list` / `update` 默认云端目录（OSS 脚本需显式 `--source oss` / `--all`）；2.13.0 起 `bl finetune train-options` 对未知模型以退出码 2 结束。升级前请核对现有脚本。
- **自动开通可能产生费用**：`bl mcp connect` / `bl skill add` 默认自动开通未启用的 MCP 服务，可用 `--and-activate=false` 或 `--with-mcp false` 跳过。
- **数据集上限调整**（2.14.1）：文本/CPT/decision/TTS 上限 300 MB（原 200 MB），图像/视频 ZIP 上限 1 GB（原 2 GB）。
- **地域限制**：`bl video retalk` 与 `bl video style` 仅支持北京地域。

> **注意**：默认 TTS 模型在 2.12.0 由 `cosyvoice-v3-flash` 变更为 `qwen-audio-3.1-tts-flash`，音色 ID 与模型绑定，依赖旧默认音色的脚本需同步调整。此外，原始文档中 2.12.0 条目末尾内容截断，涉及 CosyVoice 音色兼容性的完整说明请以 GitHub CHANGELOG 为准。

## 来源文档

- [更新日志](../../raw/cli/changelog-group/changelog.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog)
- [更新日志](../../raw/cli/changelog-group.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog-group)


