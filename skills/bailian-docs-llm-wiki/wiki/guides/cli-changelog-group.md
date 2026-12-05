# cli changelog group

阿里云百炼 CLI 更新日志的索引与摘要页，汇总各版本在鉴权、模型微调、部署询价、MCP/Skill、语音与视频等能力上的命令、参数和行为变化。完整逐条记录见 [更新日志](../../raw/cli/changelog-group/changelog.md)，本页只做导航与关键变更提炼，便于开发者和 Agent 快速判断升级影响。

## 文档结构

[更新日志](../../raw/cli/changelog-group.md) 本身是目录节点，仅指向唯一的子页面：

| 页面 | 内容 |
| --- | --- |
| [更新日志](../../raw/cli/changelog-group/changelog.md) | 按版本号倒序记录新增 / 变更 / 修复条目，每条附对应能力参考链接 |

按能力（而非版本）浏览时，应转向 CLI 能力参考文档；问题反馈走 GitHub Issue，最完整的原始记录在仓库 `CHANGELOG.zh.md`。

## 覆盖的能力域

更新日志按功能模块分组，常见小节包括：

- **配置与工具**：`bl auth login/status/generate-access-token`、`bl update`、全局参数、输出与诊断
- **模型微调**：`bl finetune text/rl/decision create`、`price`、`params`、`train-options`、`preset-datasets`
- **模型部署**：`bl deploy price`、`bl deploy router`、容量与自动续费
- **数据集管理**：`bl dataset upload/validate/generate/split`
- **MCP & Skill / Connector**：`bl mcp get/list/tools/connect`、`bl skill search/list/update`、`bl connector tools/schema/call`
- **模型调用**：`bl speech synthesize/voice/generate`、`bl video retalk/style`、`bl text translate`、`bl image translate`、`bl omni translate`
- **用量与配额**：`bl token-plan`

## 关键变更速查

### 鉴权与凭证

- `bl auth login --oauth`：阿里云账号登录，默认中国站，国际站加 `--console-site international`；控制台会话与 OpenAPI 凭证自动续期，可与 API Key、AK/SK 共存。
- `--no-browser`：只打印授权地址，在其他设备授权后粘贴完整回调 URL，不监听本地端口，适合无 GUI 环境。
- `bl auth generate-access-token`：AK/SK 参数改为可选，优先复用已保存凭证（含 OAuth 托管会话）。

### 计费与询价

- `bl deploy price`：覆盖 `lora` / `cu` / `ptu` / `tpm-mu` / `mu` / `ptu-v2` 六种方案，参数与控制台创建页对齐；`ptu-v2` 的 kTPM 需 ×1000。
- `bl finetune price --mtu-spec-code`：按训练单元后付费询价，配合 `--unit-count`、`--duration-hours`，该模式下不需要 `--datasets`。
- 估价参数补齐：`--batch-size`、`--max-length`、`--max-pixels`、`--max-steps`、`--max-token-length`、`--mixed-strategy code:ratio,...`。

### 微调校验

- `batch_size` 在参数配置声明为整数输入时必须是正的 2 的幂。
- RL 任务要求 `max_prompt_length < max_length`，合并 YAML 与 `--hp` 后校验，`--dry-run` 同样生效。
- `bl finetune train-options` 对未知模型以退出码 2 结束；结果中的 `status` 说明 `training_options` 为 null 的原因（`configured` / `not_configured` / `unverified`）。

### 数据集上限

文本、CPT、decision、TTS 数据集上限 300 MB（原 200 MB）；图像、视频 ZIP 上限 1 GB（原 2 GB）。未传 `--schema` 时从 ZIP 内首条 `data.jsonl` 识别内容，识别失败需显式 `--schema image|video`。

## 使用方式

```bash
# 查看当前版本与可用更新
bl --version
bl update

# 升级到含 OAuth 登录的版本后登录
bl auth login --oauth --console-site international --no-browser
bl auth status

# 提交前预检微调参数与费用
bl finetune params --model <model>
bl finetune price --model <model> --batch-size 8 --max-length 4096
```

阅读建议：先在本页定位受影响的能力域，再跳转 [更新日志](../../raw/cli/changelog-group/changelog.md) 中对应版本锚点（形如 `#release-2-16-0`）核对细节，最后按条目末尾链接进入能力参考确认完整参数表。

## 限制和注意事项

> **注意**：版本时间线存在交叉——2.15.1 标注日期为 2026-12-02，晚于其后的 2.16.0（2026-12-01）。按版本号而非日期判断新旧，必要时以仓库 `CHANGELOG.zh.md` 为准。

> **注意**：以下均为**不兼容变更**，升级前需调整脚本：`bl mcp list` 改用普通百炼 API Key；`bl skill list` / `bl skill update` 默认走云端目录（原 OSS 行为需 `--source oss` / `--all`）；`bl finetune train-options` 未知模型改为错误退出。

> **注意**：`bl mcp connect` / `bl skill add` 默认自动开通未启用的 MCP 服务，**可能产生费用**。用 `--dry-run` 预览，或 `--and-activate=false` / `--with-mcp false` 跳过。

> **注意**：默认 TTS 模型已由 `cosyvoice-v3-flash` 改为 `qwen-audio-3.1-tts-flash`。音色 ID 与模型绑定，沿用 CosyVoice 音色必须显式 `--model cosyvoice-v3-flash`。

其他约束：

- `bl video retalk` / `bl video style` 固定模型且**仅北京地域**可用；风格转换输入必须是公网视频 URL。
- 自定义音色使用时 `--model` 须与克隆时的 `--target-model` 一致；Realtime 模型不支持克隆，Omni 音色仅支持 `clone` / `list` / `delete`。
- `bl speech generate` 的参考音频仅接受 WAV / MP3 / OGG Opus，不接受系统音色或已克隆音色 ID；使用默认北京 MaaS 端点需指定 Workspace ID。
- 服务端无法预估某配置的费用时会省略费用字段，图片模型（`wan2.7-image*`）费用与训练轮数无关，一切以实际账单为准。
- 原始文档在 2.10.5 的「模型部署」条目处截断，更早版本的变更请查阅仓库完整 CHANGELOG。

## 来源文档

- [更新日志](../../raw/cli/changelog-group.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog-group)
- [更新日志](../../raw/cli/changelog-group/changelog.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog)



