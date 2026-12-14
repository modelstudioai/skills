# cli changelog group

阿里云百炼 CLI 的更新日志按版本号记录了命令、参数及行为的变化，旨在帮助开发者与 Agent 快速查阅功能迭代详情。该页面汇总了从模型调用、知识库管理到鉴权配置等核心模块的最新变更，确保用户能够及时适配不兼容更新并利用新特性。如需了解具体能力的详细用法，建议结合 [CLI 能力参考](../capabilities.md) 进行查阅。

### 核心功能与模型支持

近期版本在视频生成、记忆管理及模型评测方面引入了显著的新能力：

*   **视频生成默认模型变更**：自 v2.21.0 起，`bl video generate` 和 `bl video ref` 的文生视频、按帧生视频和参考生视频默认使用 HappyWan (`happywan`) 模型。旧版 DashScope 公共域名不再支持该模型，需通过 `--base-url` 指定新业务空间域名或设置 `BAILIAN_WORKSPACE_ID`。详见 [更新日志](../../raw/cli/changelog-group/changelog.md)。
*   **记忆库与实体查询**：v2.22.0 新增了 `bl memory library`、`bl memory rule` 及 `bl memory entity` 系列命令，支持记忆库管理、抽取规则配置及用户实体查询。同时引入 `bl memory sync` 用于导入本地记忆，支持 `--dry-run` 预览及 `--extract` 事实抽取。
*   **模型评测体系**：v2.17.0 引入了完整的 `bl eval` 命令组，覆盖评测对象、基线、维度、任务及报告管理，并配套 `bl dataset` 命令实现数据集的生命周期管理与本地校验。
*   **向量与重排序**：v2.18.0 新增 `bl embedding create`（支持文本/多模态）和 `bl rerank`（支持文本/多模态重排序），默认模型分别为 `text-embedding-v4`/`qwen3-vl-embedding` 和 `qwen3-rerank`。

### 关键参数与配置变更

在使用 CLI 时，需注意以下参数格式与配置逻辑的调整：

*   **布尔值统一规范**：在知识库服务配置中，六个 `enable_*` 配置项统一使用 JSON 布尔值。虽然 CLI 仍兼容配置文件中的字符串 `"true"`/`"false"`，但读取历史配置时会自动转换。`service list --status` 仅接受 `draft`、`deployed` 或 `edited`，不再支持 `deleted` 状态筛选。
*   **视频时长参数**：HappyWan 模型的 `--duration` 参数必须为整数 `-1` 或 `2–45`。省略该参数时，将使用模型 API 的默认值（智能时长），而非固定的 5 秒。
*   **鉴权方式推荐**：系统优先推荐 `bl auth login --oauth` 进行登录。OAuth 凭证可与 API Key、AK/SK 共存。若无法打开浏览器，可使用 `--no-browser` 模式，并在类 Unix 系统上通过 `Ctrl+Z` 取消登录以恢复终端。
*   **微调计费与估价**：`bl finetune price` 支持训练单元（MTU）后付费询价，需配合 `--mtu-spec-code`、`--unit-count` 和 `--duration-hours` 使用。对于图片模型，费用估算可能与训练轮数无关，且服务端无法预估时字段会省略。

### 使用方式与兼容性注意事项

> **注意**：部分更新涉及**不兼容变更**，升级前请务必检查现有脚本。

1.  **视频模型迁移**：若旧脚本依赖万相 3.0 (`wan3.0-video`)，需在命令中显式指定 `--model wan3.0-video` 或在 Profile 中配置，否则默认将切换至 HappyWan 导致报错。
2.  **MCP 列表命令变更**：v2.14.0 中 `bl mcp list` 改用普通百炼 API Key，结果包含本地 Agent 注册信息。此变更为不兼容变更，需调整现有用法。
3.  **数据集上传限制**：文本/CPT/TTS 数据集上限调整为 300 MB，图像/视频 ZIP 上限调整为 1 GB。未传 `--schema` 时，CLI 尝试从 ZIP 内第一条记录自动识别内容类型，失败时需手动指定 `--schema image|video`。
4.  **异步任务处理**：使用 HappyWan 或 Prime 执行 `--async` 任务时，CLI 返回的 `base_url` 和 `config` 必须在后续查询或下载时分别传给 `--base-url` 和 `--config`，以确保地域一致性。

遇到问题或有新想法，欢迎前往 [GitHub Issues](https://github.com/modelstudioai/cli/issues) 提交反馈。完整的功能更新记录也可参见 [CHANGELOG.zh.md](https://github.com/modelstudioai/cli/blob/main/CHANGELOG.zh.md)。

## 来源文档

- [更新日志](../../raw/cli/changelog-group/changelog.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog)
- [更新日志](../../raw/cli/changelog-group.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog-group)


