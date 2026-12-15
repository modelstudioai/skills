# cli changelog group

阿里云百炼 CLI 的更新日志记录了各版本在命令、参数及行为上的变更，涵盖模型调用、Agent 基础设施、训练部署及平台管理等核心功能。开发者可通过查阅 [更新日志](../../raw/cli/changelog-group.md) 了解最新特性与不兼容变更，确保脚本与集成逻辑的稳定性。

## 核心功能演进

### 记忆与知识库管理
近期版本显著增强了 Agent 的记忆能力与知识检索配置。在 **2.22.0** 版本中，新增了 `bl memory library` 用于管理记忆库，支持通过 `--statistics` 查看资源数量，并引入了 `bl memory sync` 以导入本地记忆（需指定 `--user-id`）。同时，知识库服务配置中的布尔开关统一改为 JSON 格式，CLI 虽兼容旧字符串但建议迁移。详见 [更新日志](../../raw/cli/changelog-group/changelog.md)。

### 视频生成与编辑
**2.21.0** 版本对视频生成功能进行了重大调整，默认模型变更为 HappyWan (`happywan`)。这是一个**不兼容变更**，旧版 DashScope 公共域名不再支持该模型，用户需通过 `--base-url` 指定新业务空间域名或设置环境变量。此外，异步任务现在会返回 `base_url` 和 `config`，查询时需显式传入这些参数。

### 模型评测与微调
**2.17.0** 引入了完整的模型评测体系，包括 `bl eval` 命令族及数据集生命周期管理。**2.18.2** 则增加了端到端管理预付费模型训练单元（MTU）的功能，支持规格查询、实例管理及用量汇报，且涉及计费的命令均需 `--yes` 确认。

## 关键参数与使用方式

*   **鉴权登录**：推荐优先使用 `bl auth login --oauth` 进行阿里云账号登录，支持无浏览器模式（`--no-browser`），凭证可与 API Key 共存。OAuth 会话会自动续期，简化了长期运行的维护成本。
*   **向量与重排序**：**2.18.0** 新增 `bl embedding create` 和 `bl rerank` 命令。文本嵌入默认使用 `text-embedding-v4`，多模态场景自动切换至 `qwen3-vl-embedding`；重排序默认使用 `qwen3-rerank`，支持通过 `--documents-file` 批量传入候选文档。
*   **内置工具启用**：在 `bl text chat` 中，可通过 `--builtin-tool` 启用 Responses 工具（如 `web_search`, `code_interpreter`），实现更复杂的智能体交互逻辑。

## 限制与注意事项

> **注意**：**2.21.0** 版本中视频生成默认模型的变更属于**不兼容变更**。若现有脚本依赖旧的万相 3.0 模型，必须显式指定 `--model wan3.0-video` 或在 Profile 中配置，否则将因域名不支持而报错。

> **注意**：**2.14.0** 版本中 `bl mcp list` 的行为发生变更，改用普通百炼 API Key 且结果包含本地 Agent 注册信息。原有基于 OSS 的 Skill 列表脚本需调整为使用 `--source oss` 参数，否则可能获取不到预期数据。

> **注意**：在 **2.22.0** 中，删除记忆库的操作已移除 CLI 支持，必须前往百炼控制台执行。同时，`bl memory rule delete` 必须同时提供 `--library-id` 和 `--project-id`，缺少任一参数将导致操作失败。

## 来源文档

- [更新日志](../../raw/cli/changelog-group.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog-group)
- [更新日志](../../raw/cli/changelog-group/changelog.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/changelog)


