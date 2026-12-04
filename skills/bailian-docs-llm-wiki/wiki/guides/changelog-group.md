# changelog group

本页汇总阿里云百炼 CLI（`bl`）的版本更新记录，按版本梳理命令、参数与行为变化，覆盖鉴权配置、模型微调与部署、语音/视频生成、MCP & Skill、Connector 等能力域。面向开发者与 Agent 查阅，便于快速定位新增功能、不兼容变更和修复项。完整逐条记录见 [更新日志](../../raw/cli/changelog-group/changelog.md) 中链接的 GitHub CHANGELOG.zh.md；遇到问题可在 [GitHub Issues](https://github.com/modelstudioai/cli/issues) 反馈。

## 版本总览

| 版本 | 日期 | 主要变化 |
| --- | --- | --- |
| 2.16.0 | 2026-12-01 | 阿里云 OAuth 登录；Token Plan 国际站路由修复 |
| 2.15.1 | 2026-12-02 | `bl deploy price` 询价；MTU 训练单元计费；视觉/混训估价参数 |
| 2.15.0 | 2026-12-01 | Connector 工具查找 / 入参查看 / 调用 |
| 2.14.1 | 2026-12-01 | 超参来源标注；数据集上传上限调整；`batch_size` 校验 |
| 2.14.0 | 2026-11-27 | MCP/Skill 云端目录管理（含不兼容变更） |
| 2.13.0 | 2026-11-27 | 预置数据集查询、数据增强、OSS 数据集、OpenAPI 登录引导 |
| 2.12.0 | 2026-11-25 | `bl video retalk` / `bl video style`；默认 TTS 模型切换 |
| 2.11.2 | 2026-11-24 | 决策模型精调流水线；动态训练选项与参数预检 |
| 2.11.1 | 2026-11-24 | 符号链接下载、音频落盘失败恢复修复 |
| 2.11.0 | 2026-11-24 | 自定义音色管理、播客音频生成、Qwen-MT 翻译、`--biz-from` |
| 2.10.5 | 2026-11-23 | 后付费模型路由 `bl deploy router`；容量自动续费开关 |

> **注意**：原始文档中 2.15.1 的发布日期（2026-12-02）晚于 2.16.0（2026-12-01），版本号与时间顺序不一致，疑为笔误。以 [更新日志](../../raw/cli/changelog-group/changelog.md) 及 GitHub CHANGELOG 为准。

## 鉴权与配置

- **OAuth 登录（2.16.0）**：`bl auth login --oauth` 使用阿里云账号登录，默认中国站，国际站加 `--console-site international`。控制台会话与 OpenAPI 凭证自动续期，可与 API Key、AK/SK 凭证共存。`--no-browser` 打印授权地址，在其他设备完成授权后粘贴完整回调 URL 即可，不监听本地端口。
- **凭证复用（2.16.0）**：`bl auth generate-access-token` 的 AK/SK 参数改为可选，优先复用已保存的 OpenAPI 凭证（含 OAuth 托管会话）；仅在无保存凭证时才需 `--access-key-id` / `--access-key-secret`。`bl auth status` 同步展示 OAuth 会话信息。
- **OpenAPI 登录引导（2.13.0）**：`bl auth login --open-api` 未提供 AccessKey 时打开控制台配置页并给出后续命令；生成的命令保留 `--console-site` 和 `--config`。
- **业务来源标记（2.11.0）**：全局参数 `--biz-from <source>`，所有命令可用，供 skill / agent / 产品声明调用来源，用于 PV/UV 统计。
- **工作空间提示（2.14.1）**：`--workspace-id` 未命中时，错误信息列出请求 ID、命中数量及最多 10 个可访问的工作空间 ID。
- **修复**：进程退出前完整刷写 stdout/stderr，避免管道读取截断（2.13.0）；文件下载穿过符号链接写入真实文件并保留链接（2.11.1）；`bl update` 改从官方 npm registry 安装，避免镜像滞后误报（2.11.0）。

## 模型微调

### 计费与估价

- **MTU 训练单元计费（2.15.1）**：`bl finetune price --mtu-spec-code` 按训练单元后付费询价，配合 `--unit-count`、`--duration-hours`（单价为每单元每小时），此模式不需要 `--datasets`。MTU 计费任务的 `watch` / `get` 不再按 Token 估算费用。
- **估价参数对齐（2.14.1 / 2.15.1）**：`bl finetune price` 陆续新增 `--batch-size`、`--max-length`、`--max-pixels`、`--max-steps`、`--max-token-length`、`--mixed-strategy code:ratio,...`，结果附带估价所用 `hyper_parameters`。图片模型（wan2.7-image*）费用与训练轮数无关；服务端无法预估时费用字段省略，以实际账单为准。
- **费用兜底（2.15.1）**：模型目录缺少 ft 价格时（如 CosyVoice），`bl finetune fee` / `get` / `watch` 回退到控制台单价计算。

### 训练创建与校验

- **超参来源（2.14.1）**：`bl finetune <modality> create` 输出 `parameter_sources`，标明每个超参来自显式指定、参数配置默认/推荐值、训练选项默认值或 Profile 默认值。
- **数据增强（2.13.0）**：`bl finetune text create` 新增 `--augmentation-types` 与 `--augmentation-ratio`（0.0～2.0，须同时提供）。
- **OSS 数据集（2.13.0）**：`--datasets` / `--validations` 支持 `oss://` 条目，服务端原地读取；`--oss-region` 默认 `cn-beijing`。
- **动态训练选项与预检（2.11.2 / 2.13.0）**：`bl finetune train-options` 查询模型的选项定义、默认值和合法组合，`--training-type` 默认 `sft`；结果含 `status`（`configured` / `not_configured` / `unverified`）。控制台登录态可用时自动补齐默认值并在提交前拦截非法取值，无登录态降级为警告透传；`bl finetune params` 输出 `precheck` 字段。
- **决策模型精调（2.11.2）**：`bl dataset generate`（依据 `workload.json` 生成标注样本）→ `bl dataset split`（切分训练/评估集）→ `bl finetune decision create`（LoRA / efficient_sft）；`bl dataset validate` 支持决策样本格式。
- **预置数据集（2.13.0）**：`bl finetune preset-datasets` 查询指定基础模型和训练类型可混入的预置数据集，空结果也算成功。
- **校验规则**：整数型 `batch_size` 必须为正的 2 的幂（2.14.1）；RL 任务 `max_prompt_length >= max_length` 会被拒绝，`--dry-run` 同样生效（2.14.1）。

> **注意**：2.13.0 起 `bl finetune train-options` 对目录中找不到且无动态选项的模型以退出码 2 结束（不兼容变更），不再返回 `training_options: null`。依赖旧行为的脚本需调整，详见 [更新日志](../../raw/cli/changelog-group/changelog.md)。

## 数据集管理（2.14.1）

- 上传上限调整：文本、CPT、decision、TTS 数据集上限 **300 MB**（原 200 MB）；图像、视频 ZIP 上限 **1 GB**（原 2 GB，收紧）。适用于 `bl dataset upload` 与 `bl dataset validate`。
- 未传 `--schema` 时从 ZIP 内第一条 `data.jsonl` 记录识别内容，识别失败需显式传 `--schema image|video`。
- 上传报错改进：服务端返回 `failed_uploads` 时报出被拒文件、错误码与数量；超限报错给出精确文件大小与上限。

## 模型部署

- **部署询价（2.15.1）**：`bl deploy price` 覆盖六种计费方案——`lora` / `cu` / `ptu` 按目录单价，`tpm-mu` / `mu` 按预付费或后付费订单询价，`ptu-v2` 按控制台预置吞吐订单询价（kTPM ×1000，含预付费按天与 8 小时时段）。参数与控制台创建页表单对齐。
- **模型路由（2.10.5）**：`bl deploy router` 管理后付费路由（`plan=mr`）：`versions` 列出版本/策略/候选模型；`create` 需 `--name`、`--route-version`、`--strategy`（`EFFECT_FIRST` / `COST_FIRST`）、`--candidates`，创建后立即 RUNNING；`update` 保留未提供字段但 `--candidates` 整体替换；`delete` 确认后永久删除，RUNNING 路由无需先停机。
- **自动续费（2.10.5）**：`bl deploy capacity auto-renew enable` / `disable`，通过 `--cycle Day` 与 `--auto-renewal-duration` 控制单个预付费容量实例；属高风险计费操作，支持试运行预览与能力预检。

## 语音与视频

- **自定义音色（2.11.0）**：`bl speech voice` 命令组——`clone` 用参考音频克隆，`list` / `get` / `update` / `delete` / `preview` 管理。CosyVoice / Qwen-Audio 音色经 `bl speech synthesize` 使用，Omni 音色经 `bl omni` 使用，后续 `--model` 须与克隆时 `--target-model` 一致；Realtime 模型创建时被拒绝，Omni 仅支持 `clone` / `list` / `delete`。`bl speech voice design` 用文字描述生成音色（不支持 Omni）。
- **播客音频（2.11.0）**：`bl speech generate` 通过 `--text-prompt` 与可选 `--audio` 参考音频（`@voice1`…`@voice3`）生成对话类音频；参考音频仅 WAV / MP3 / OGG Opus，不接受系统音色或已克隆音色 ID；默认北京 MaaS 端点需指定 Workspace ID。
- **默认 TTS 切换（2.12.0）**：默认模型改为 `qwen-audio-3.1-tts-flash`（原 `cosyvoice-v3-flash`）。音色 ID 与模型绑定，使用 CosyVoice 音色须显式 `--model cosyvoice-v3-flash`。
- **视频口型（2.12.0）**：`bl video retalk`（固定模型 `videoretalk`，仅北京），需 `--video` 与 `--audio`；多人视频可选 `--ref-image` / `--face-threshold`，音频长于视频可用 `--video-extension`。
- **风格转换（2.12.0）**：`bl video style`（固定模型 `video-style-transform`，仅北京），`--style 0`–`7` 指定 8 种预设风格，输入为公网视频 URL；基于提示词的编辑仍用 `bl video edit`。

## 翻译（2.11.0）

- `bl text translate`：Qwen-MT（`qwen-mt-flash` / `plus` / `lite`），支持 `--term` 术语对与[流式输出](../concepts/streaming-output.md)。
- `bl image translate`：翻译图片内文字并尽量保留排版，默认 `qwen-mt-image`，可选 `qwen-mt-image-2.0`。
- `bl omni translate`：`qwen-mt-uni` 翻译文档、图片或音频，支持术语表与敏感词选项；图片/文件翻译支持等待完成或 `--async`。

## MCP、Skill 与 Connector

- **MCP 管理（2.14.0）**：新增 `bl mcp get`；自定义服务支持增删改，官方及自定义服务支持批量启停；`bl mcp tool search/list/call` 经 OpenAPI 管理工具。
- **Skill 搜索（2.14.0）**：`bl skill search` 搜索官方与工作空间私有 Skill，支持选择 Agent 和安装范围；云端 Skill 支持固定版本、预览更新差异和离线移除。
- **Connector（2.15.0）**：`bl connector tools --query` 查找工具与已授权实例，`bl connector schema` 查看入参，`bl connector call` 在所选实例上执行。

> **注意**：2.14.0 包含多项不兼容变更——`bl mcp list` 改用普通百炼 API Key；`bl skill list` / `update` 默认改用云端目录（原 OSS 脚本需改为 `bl skill list --source oss` / `bl skill update --all`）；`bl mcp connect` / `bl skill add` 默认自动开通未启用的 MCP 服务，**可能产生费用**，可用 `--dry-run` 预览或 `--and-activate=false` / `--with-mcp false` 跳过。升级前请核对现有脚本，详见 [更新日志](../../raw/cli/changelog-group/changelog.md)。

## 用量与配额

- **国际站路由修复（2.16.0）**：`bl token-plan` 正确识别国际站 Endpoint（`modelstudio.ap-southeast-1.aliyuncs.com`）并路由到国际站 OpenAPI 主机，不再因地域预设误判。

## 升级注意事项汇总

1. **不兼容变更**集中在 2.13.0（`train-options` 退出码）与 2.14.0（MCP/Skill 默认行为），升级跨越这些版本时需检查自动化脚本。
2. **计费相关**：MCP 自动开通、部署自动续费均为可能产生费用的操作，建议先 `--dry-run`；MTU 计费任务的费用口径与 Token 计费不同。
3. **地域限制**：`bl video retalk` / `bl video style` 仅北京；`bl speech generate` 默认北京端点需 Workspace ID；国际站需 `--console-site international`。
4. **数据集上限**：图像/视频 ZIP 上限从 2 GB 收紧至 1 GB（2.14.1），存量大数据集需拆分。

## 来源文档

- [更新日志](../../raw/cli/changelog-group/changelog.md)


