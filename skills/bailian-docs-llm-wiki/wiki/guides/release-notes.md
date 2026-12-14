# release notes

百炼平台持续迭代模型能力、API 接口及控制台功能，近期重点包括 Qwen4-Max 系列模型的正式商用与 Token Plan 权益调整，以及 Agent 平台在自动化任务（Automations）和沙箱持久化方面的重大更新。开发者需关注 `max_tokens` 参数行为的协议对齐变更，并留意部分老旧模型的下线计划以及时调整业务配置。

## 核心模型与功能更新

### 新模型上线
近期多个旗舰级多模态模型已正式上线或进入预览阶段，涵盖文本生成、视觉理解、视频生成及音频处理等场景：

*   **Qwen4-Max 系列**：`qwen4-max` 已于 2026-11-16 正式上线，支持文本、图片、视频理解及深度思考，兼容 OpenAI 与 Anthropic API。其预览版 `qwen4-max-preview` 已于 2026-11-25 下线，原 ID 请求自动路由至正式版 [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md)。
*   **第三方旗舰模型**：`GLM-5.4`（智谱）、`Kimi K3.1 Pro`（月之暗面）、`MiniMax-M4` 及 `Step-5` 等模型陆续接入，均具备强大的推理与多模态处理能力。其中 `happywan` 视频生成模型已全面支持个人版与团队版 Token Plan [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md)。
*   **音频与实时交互**：新增 `qwen-audio-3.1-understanding`（音频理解）、`qwen-audio-3.1-live`（实时语音对话）及 `decision-model`（结构化决策模型），丰富了智能体在多模态感知与高频业务判断场景的能力 [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)。

### Agent 平台增强
Agent 开发运行环境迎来多项关键升级，旨在提升复杂任务的执行效率与安全性：

*   **Automations 上线**：Agents API 新增定时触发机制，支持创建、暂停及查询自动化任务，每个 UID 默认最多 1,000 个生效 Automation [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)。
*   **沙箱持久化与 Git 挂载**：Managed Agent 支持会话级沙箱文件与环境保留（默认 3 天），并允许直接挂载 Git 仓库代码，便于智能体读取上下文进行编码或分析 [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)。
*   **知识库 Wiki 图谱**：旗舰版文档知识库支持生成可检索的 Wiki Page 与本体知识图谱，实现非结构化数据向结构化知识的转化 [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)。

## 关键参数与 API 兼容性

### `max_tokens` 行为变更
自 2026-11-02 起，为对齐 OpenAI 最新协议，Qwen 系列新模型（如 `qwen4-max` 及后续版本）的 `max_tokens` 参数含义发生调整：

*   **新行为**：`max_tokens` 等效于 `max_completion_tokens`，限制**思考内容（Thinking）**与**最终回答**的 Token 总量。开启思考模式时，思考过程将占用同一输出预算。
*   **旧行为**：仅限制最终回答的长度，不包含思考内容。
*   **影响范围**：此变更适用于 `qwen4-max-preview` 之后的新模型；存量旧模型行为保持不变 [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md)。

> **注意**：若您的应用依赖较长的思考链且未显式设置 `thinking_budget`，请检查 `max_tokens` 设置是否足够容纳“思考+回答”的总长度，避免截断导致输出不完整。

### Responses API 异步调用
Responses API 新增异步调用模式，通过设置 `background=true` 提交长耗时任务，开发者可通过轮询获取结果，无需维持长连接 [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md)。

## 计费与套餐权益

*   **Token Plan 调整**：个人版四档套餐额度上调，Pro 套餐目录价下调。Standard 与 Pro 套餐附赠 Harness 权益，覆盖 AgentStudio 工具的每月免费额度 [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md)。
*   **团队版共享用量包**：新增跨坐席共享 Credits 弹性用量包，用于抵扣超额用量 [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md)。
*   **Wiki 抽取独立计费**：知识库 Wiki 与本体图谱的抽取模型按实际输入/输出 Token 独立计费，不包含在知识库规格费用内 [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)。

## 限制与注意事项

### 模型下线机制
平台遵循严格的模型生命周期管理，不同服务形态的下线节点如下：

| 服务形态 | 停止新购 (EoM) | 停止服务 (EoS) |
| :--- | :--- | :--- |
| 公池按量付费 | T+30 天 | T+3 个月 |
| 吞吐预留 (PTU/TPM) | T+3 个月 | T+6 个月 |
| 模型训练/LoRA | T+30 天 / T+3 个月 | T+3 个月 / T+6 个月 |

*   **近期下线提醒**：大量历史模型（如 `qwen-turbo`, `qwen-plus` 旧快照, `wanx-v1` 等）将于 2027-03-01 全地域下线；`qwen3.5-plus` 系列将于 2027-01-19 下线 [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md)。
*   **操作建议**：请前往[模型监控](https://bailian.console.aliyun.com/cn-beijing/model/telemetry)页面检查账号使用情况，提前测试替代模型效果 [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md)。

### 控制台导航迁移
新版控制台已于 2026-12-11 正式取代旧版。主要变化包括：
*   **入口重组**：原“应用”页签拆分为顶部导航的“智能体”子站（Flow Agent, Managed Agent, Knowledge 等）。
*   **菜单更名**：“TPM预留”更名为“吞吐预留”，“模型部署”更名为“专属部署”，“应用管理”更名为“Flow Agent” [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md)。
*   **限流提额移除**：新版控制台不再提供独立的限流提额菜单，相关链接跳转至模型广场 [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md)。

## 来源文档

- [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-product-updates)
- [产品动态](../../raw/product-updates/release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/release-notes)
- [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) · [官网](https://help.aliyun.com/zh/model-studio/newly-released-models)
- [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-depreciation)
- [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-release-notes)
- [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/api-compatibility-upgrade-notice)
- [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/application-release-notes)
- [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md) · [官网](https://help.aliyun.com/zh/model-studio/console-navigation-changes)


