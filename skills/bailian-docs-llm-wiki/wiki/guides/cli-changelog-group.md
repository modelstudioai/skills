# cli changelog group

阿里云百炼 CLI 更新日志分组页，汇总各版本的命令、参数与行为变化记录。本页面向开发者与 Agent，按版本倒序整理关键变更，便于快速定位不兼容改动和新增能力。完整逐条记录见 [CHANGELOG.zh.md](https://github.com/modelstudioai/cli/blob/main/CHANGELOG.zh.md)。

## 文档结构

[更新日志](../../raw/cli/changelog-group.md) 为分组入口页，仅包含指向详细记录的链接；实际版本条目位于 [更新日志](../../raw/cli/changelog-group/changelog.md)，按版本号组织，每个版本下按能力域（配置与工具、模型微调、模型部署、语音合成与识别等）分类列出新增、变更与修复项。

> **注意**：两篇原始文档标题均为"更新日志"，但层级不同——`changelog-group.md` 是目录索引，`changelog-group/changelog.md` 才是正文。引用时请区分路径，避免混淆。

## 近期版本概览

以下摘要基于 [更新日志](../../raw/cli/changelog-group/changelog.md) 中的条目，覆盖 2.10.5–2.16.0。

| 版本 | 日期 | 核心变更 |
|------|------|----------|
| 2.16.0 | 2026-12-01 | OAuth 登录、Token Plan 国际站路由修复 |
| 2.15.1 | 2026-12-02 | `bl deploy price` 六种计费询价、MTU 训练单元计费 |
| 2.15.0 | 2026-12-01 | Connector 工具查询/调用 |
| 2.14.1 | 2026-12-01 | 超参来源标注、数据集上限调整（文本 300 MB / ZIP 1 GB） |
| 2.14.0 | 2026-11-27 | MCP/Skill 管理重构（含不兼容变更） |
| 2.13.0 | 2026-11-27 | 数据增强、OSS 数据集、预置数据集查询 |
| 2.12.0 | 2026-11-25 | `bl video retalk/style`、TTS 默认模型切换 |
| 2.11.x | 2026-11-24 | 自定义音色管理、Qwen-MT 翻译、决策模型精调 |
| 2.10.5 | 2026-11-23 | 模型路由 `bl deploy router`、容量自动续费 |

> **注意**：2.15.1（2026-12-02）的发布日期晚于 2.16.0（2026-12-01），属于补丁版本后发，查阅时以版本号而非日期判断先后。

## 不兼容变更（需调整现有用法）

升级前务必检查以下破坏性改动，均出自 [更新日志](../../raw/cli/changelog-group/changelog.md)：

- **2.14.0 `bl mcp list`**：改用普通百炼 API Key，结果包含本地 Agent 注册信息，原有鉴权方式需调整。
- **2.14.0 `bl skill list/update`**：默认使用云端目录；原 OSS 脚本需改为 `bl skill list --source oss` / `bl skill update --all`。
- **2.14.0 `bl mcp connect` / `bl skill add`**：默认自动开通未启用的 MCP 服务，**可能产生费用**。用 `--dry-run` 预览，或 `--and-activate=false` / `--with-mcp false` 跳过。
- **2.13.0 `bl finetune train-options`**：未知模型改为以退出码 2 结束，不再返回 `training_options: null`。
- **2.12.0 TTS 默认模型**：由 `cosyvoice-v3-flash` 改为 `qwen-audio-3.1-tts-flash`。CosyVoice 音色须显式指定 `--model cosyvoice-v3-flash`，否则音色 ID 与模型不匹配。

## 关键参数速查

### 鉴权（2.16.0）

```bash
bl auth login --oauth                          # 阿里云账号登录（默认中国站）
bl auth login --oauth --console-site international  # 国际站
bl auth login --oauth --no-browser             # 打印授权地址，跨设备粘贴回调 URL
```

OAuth 凭证与 API Key、控制台、AK/SK 可共存并自动续期。`bl auth generate-access-token` 的 AK/SK 参数已改为可选，优先复用已保存凭证。

### 微调估价（2.15.1）

```bash
bl finetune price --mtu-spec-code <code> --unit-count N --duration-hours H  # MTU 后付费，无需 --datasets
bl finetune price --max-pixels ... --max-steps ... --mixed-strategy code:ratio,...
```

图片模型（`wan2.7-image*`）费用与训练轮数无关；服务端无法预估时费用字段省略，以实际账单为准。

### 全局参数（2.11.0）

所有命令支持 `--biz-from <source>`，供 skill/agent/产品声明业务来源用于 PV/UV 统计。

## 限制与注意事项

- **地域限制**：`bl video retalk`（模型 `videoretalk`）与 `bl video style`（模型 `video-style-transform`）仅北京可用；`bl speech generate` 使用默认北京 MaaS 端点时需指定 Workspace ID。
- **音色约束**：克隆音色后续 `--model` 须与 `--target-model` 一致；Realtime 模型创建时被拒绝；Omni 音色仅支持 `clone/list/delete`。`bl speech generate` 参考音频仅接受 WAV/MP3/OGG Opus，不接受系统或已克隆音色 ID。
- **数据集上限**（2.14.1 起）：文本/CPT/decision/TTS 为 300 MB，图像/视频 ZIP 为 1 GB（由 2 GB 下调）。ZIP 内容识别失败时须传 `--schema image|video`。
- **参数校验**：`batch_size` 须为正的 2 的幂；RL 任务 `max_prompt_length >= max_length` 会被拒绝（`--dry-run` 同样生效）。
- **费用兜底**：目录缺少 ft 价格时（如 CosyVoice）回退控制台单价；MTU 计费任务不再按 Token 估算费用。

反馈问题请至 [GitHub Issues](https://github.com/modelstudioai/cli/issues)。

## 来源文档

- [更新日志](../../raw/cli/changelog-group/changelog.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog)
- [更新日志](../../raw/cli/changelog-group.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog-group)



