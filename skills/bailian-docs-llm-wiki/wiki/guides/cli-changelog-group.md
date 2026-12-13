# cli changelog group

`cli/changelog-group` 是阿里云百炼 CLI（`bl`）更新日志的目录节点，其下只挂载一个实际的版本记录页。该页面按版本号倒序记录命令、参数与行为变化，重点标注不兼容变更（breaking change），供开发者与 Agent 在升级 CLI 或维护自动化脚本时快速定位影响面。本页汇总当前文档覆盖的 **2.13.0 – 2.21.0** 区间内容，并整理出模型默认值、关键参数与迁移注意事项。

## 文档结构与入口

目录页 [更新日志](../../raw/cli/changelog-group.md) 本身不含版本内容，仅指向子页面；真正的版本记录在 [更新日志](../../raw/cli/changelog-group/changelog.md)（`changelog-group/changelog.md`）。查阅时的建议路径：

- 按版本查变更 → 本页 / [更新日志](../../raw/cli/changelog-group/changelog.md)
- 按能力查命令与参数 → CLI 能力参考（`capabilities`）下的对应子页
- 完整历史（含本目录未收录的更早版本与补丁）→ GitHub 仓库 `modelstudioai/cli` 的 `CHANGELOG.zh.md`
- 问题反馈 → GitHub Issues

> **注意**：原始文档在 2.13.0 条目处被截断，2.13.0 及更早版本的记录不完整；需要完整历史时以仓库 `CHANGELOG.zh.md` 为准。

## 版本能力概览

| 版本 | 日期 | 主要内容 |
| --- | --- | --- |
| 2.21.0 | 2026-12-09 | 视频默认模型改为 HappyWan（不兼容）；异步任务返回 `base_url`/`config`；dry-run 不再上传素材 |
| 2.20.0 | 2026-12-08 | `bl managed-agent usage summary/trend`；Agent 绑定知识检索服务；Session 挂载记忆库 |
| 2.19.0 | 2026-12-07 | AEM 埋点字段调整：`uid` 写主账号 ID，安装 UUID 改写 `device_id` |
| 2.18.2 | 2026-12-04 | `bl finetune mtu` 全套 MTU 生命周期管理（含真实计费操作） |
| 2.18.1 | 2026-12-04 | 修复 `bl usage freetier --all` 批量中断；ParseX 帮助文案对齐公开 API |
| 2.18.0 | 2026-12-03 | 新增 `bl embedding create`、`bl rerank`、`text chat --builtin-tool`、`vision describe --ocr-task`；鉴权推荐 OAuth；`BAILIAN_PRE` 改为域名改写 |
| 2.17.0 | 2026-12-03 | `bl eval` 模型评测；`bl dataset create/publish`；异步超时与中断控制 |
| 2.16.0 | 2026-12-01 | `bl auth login --oauth`；`generate-access-token` 复用已存凭证；Token Plan 国际站路由修复 |
| 2.15.1 | 2026-12-02 | `bl deploy price` 六种计费方案询价；MTU 后付费询价；精调费用兜底价 |
| 2.15.0 | 2026-12-01 | `bl connector tools/schema/call` |
| 2.14.1 | 2026-12-01 | 超参来源 `parameter_sources`；`batch_size` 校验；数据集上传上限调整 |
| 2.14.0 | 2026-11-27 | MCP/Skill 管理命令；`mcp list`、`skill list/update` 默认行为不兼容变更 |
| 2.13.0 | 2026-11-27 | `finetune preset-datasets`、数据增强参数、`oss://` 数据集；`train-options` 未知模型报错 |

> **注意**：版本号与发布日期并非严格单调（2.15.1 为 2026-12-02，晚于 2.16.0 的 2026-12-01；2.17.0 与 2.18.0 同为 2026-12-03）。判断变更先后请以**版本号**为准，不要按日期排序。

## 支持的模型与默认值

| 能力 | 命令 | 默认模型 | 其他可选 |
| --- | --- | --- | --- |
| 文生/按帧/参考生视频 | `bl video generate` / `bl video ref` | `happywan`（2.21.0 起） | `wan3.0-video`、`happywan-prime-us` 等地区型号 |
| 视频编辑 | `bl video edit` | — | `happyhorse-1.0-video-edit`、`wan2.7-videoedit`（拒绝生成类模型） |
| 文本向量 | `bl embedding create --text` | `text-embedding-v4` | — |
| 多模态向量 | `bl embedding create --image/--video` | `qwen3-vl-embedding` | `--fuse` 融合 |
| 重排序 | `bl rerank` | `qwen3-rerank` | `gte-rerank-v2`、`qwen3.7-text-rerank`、`qwen3-vl-rerank` |
| OCR | `bl vision describe --ocr-task` | `qwen-vl-ocr` | 内置任务见下 |

OCR 内置任务：`advanced_recognition`、`key_information_extraction`、`table_parsing`、`document_parsing`、`formula_recognition`、`text_recognition`、`multi_lan`。不带 `--ocr-task` 时 `vision describe` 行为不变。

`bl text chat --builtin-tool` 支持 Responses 工具 `web_search`、`web_extractor`、`code_interpreter`、`web_search_image`、`image_search`；Chat 侧仅映射 `web_search` 与 `code_interpreter`。

## 关键参数

**视频（2.21.0）**

- `--base-url`：HappyWan 必须使用与 API Key 地域一致的新业务空间域名；北京地域未配置时可设 `BAILIAN_WORKSPACE_ID`。
- `--config`：异步任务查询/下载时回传提交时返回的 `config`。
- `--duration`：省略时由模型 API 决定（HappyWan 为智能时长）；HappyWan 取值必须是整数 `-1` 或 `2–45`。
- `--model wan3.0-video`：旧脚本沿用万相 3.0 的兼容开关。
- `--dry-run`：不再上传本地素材，Data URI 输入脱敏。

**微调与数据集**

- `bl finetune price`：`--mtu-spec-code` + `--unit-count` + `--duration-hours`（MTU 后付费，无需 `--datasets`）；估价参数 `--batch-size`、`--max-length`、`--max-pixels`、`--max-steps`、`--max-token-length`、`--mixed-strategy code:ratio,...`。
- `bl finetune text create`：`--augmentation-types` + `--augmentation-ratio`（0.0–2.0，须成对出现）；`--datasets`/`--validations` 支持 `oss://`，配合 `--oss-region`（默认 `cn-beijing`）。
- `bl finetune mtu instances purchase|scale|renew|unsubscribe`：必须 `--yes` 确认，`--dry-run` 仅预览；`purchase --follow` 轮询至生效。
- `bl dataset upload|validate`：未传 `--schema` 时从 ZIP 内首条 `data.jsonl` 识别，失败时显式传 `--schema image|video`。

**鉴权与路由**

- `bl auth login --oauth`（推荐），国际站加 `--console-site international`；`--no-browser` 打印授权地址并粘贴回调 URL，不监听本地端口。
- `bl auth generate-access-token`：AK/SK 参数已改为可选，仅在无已保存凭证时需要。
- `BAILIAN_PRE=1`：改写 DashScope / batch DashScope / 工作空间 MaaS 主机到预发域名；`finetune rl` / `opd` 例外，仍走沙箱 SDK 线上管理面网关。

## 使用方式

```bash
# 视频：HappyWan + 新业务空间域名
bl video generate --prompt "..." --base-url <workspace-endpoint> --duration 8

# 旧脚本保持万相 3.0 行为
bl video generate --model wan3.0-video --duration 5

# 异步任务：提交返回的 base_url / config 需原样回传
bl video task get --task-id <id> --base-url <...> --config <...>

# 向量与重排序
bl embedding create --text "..." --output json --out vec.json
bl rerank --query "..." --documents-file docs.json

# 计费类操作先预览
bl finetune mtu instances purchase --spec-code <...> --dry-run

# MCP / Skill 迁移后的等价写法
bl skill list --source oss
bl skill update --all
bl mcp connect <service> --and-activate=false
```

## 不兼容变更清单

| 版本 | 变更 | 迁移方式 |
| --- | --- | --- |
| 2.21.0 | 视频默认模型改为 `happywan`，旧 DashScope 公共域名不支持 | 显式 `--model wan3.0-video` 或在 Profile 中固定模型；或配置 `--base-url` |
| 2.21.0 | 省略 `--duration` 不再固定 5 秒 | 需要固定时长时显式传参 |
| 2.21.0 | 多余的 `--image-voice` / `--video-voice` 报用法错误（原静默丢弃） | 清理无效参数 |
| 2.14.0 | `bl mcp list` 改用普通百炼 API Key | 更新凭证配置 |
| 2.14.0 | `bl skill list` / `update` 默认云端目录 | OSS 脚本改用 `--source oss` / `--all` |
| 2.14.0 | `mcp connect` / `skill add` 默认自动开通服务（可能计费） | `--dry-run` 预览或 `--and-activate=false` / `--with-mcp false` |
| 2.13.0 | `finetune train-options` 未知模型以退出码 2 结束 | 不再依赖 `training_options: null` 判空，改判退出码与 `status` |
| 2.14.1 | 图像/视频 ZIP 上限由 2 GB 降为 1 GB | 拆分数据集 |
| 2.15.1 | `finetune price --mtu-spec-code` 语义改为按训练单元询价 | 去掉 `--datasets`，改传 `--unit-count` / `--duration-hours` |

## 限制与注意事项

- **域名与地域**：HappyWan / Prime 不支持旧版 DashScope 公共域名，CLI 在上传或提交前即报用法错误；Token Plan 允许显式 `--model happywan`，但仍拒绝 HappyWan Prime 与旧公共域名。
- **Token Plan 选模**：未指定模型且使用万相专属参数时仍选万相 3.0，与通用默认值规则不同。
- **计费风险**：`finetune mtu` 的购买/扩缩/续费/退订会产生真实订单；`mcp connect`、`skill add` 的自动开通同样可能计费。CI 中务必先 `--dry-run`。
- **费用估算**：服务端无法预估某配置时费用字段会省略，以实际账单为准；MTU 计费任务不再按 Token 估算；图片模型（`wan2.7-image*`）费用与训练轮数无关。
- **鉴权**：OAuth 不发放推理密钥，缺少模型 API Key 时仍需 `--api-key` / `DASHSCOPE_API_KEY`。
- **校验规则**：`batch_size` 在整数输入声明下必须为正的 2 的幂；RL `max_prompt_length >= max_length` 会被拒绝（`--dry-run` 同样生效）。
- **数据集上限**：文本/CPT/decision/TTS 为 300 MB，图像/视频 ZIP 为 1 GB。

> **注意**：`BAILIAN_PRE` 的行为在 2.18.0 已从"入口拦截命令"改为"域名改写、错误按普通请求暴露"，而 2.18.1 又将 ParseX 帮助中的预发域名描述移除。依赖预发环境调试的旧脚本需重新验证，不要以 2.18.0 之前的文档描述为准。

> **注意**：目录页 [更新日志](../../raw/cli/changelog-group.md) 仅有一个子链接，不包含任何版本条目；若自动化流程从该目录页抓取变更内容会得到空结果，应直接解析 [更新日志](../../raw/cli/changelog-group/changelog.md) 或仓库中的 `CHANGELOG.zh.md`。

## 来源文档

- [更新日志](../../raw/cli/changelog-group.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog-group)
- [更新日志](../../raw/cli/changelog-group/changelog.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog)


