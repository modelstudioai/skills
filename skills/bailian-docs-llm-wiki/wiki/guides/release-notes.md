# release notes

百炼平台持续迭代模型能力、API 接口及控制台功能，近期重点包括 Qwen4-Max 系列模型的正式商用与 Token Plan 权益调整。开发者需关注 API 参数行为变更（如 `max_tokens` 语义对齐）以及旧版控制台下线带来的导航结构变化。本文汇总了核心更新内容，旨在帮助开发者快速适配最新平台特性。

## 支持的模型与功能更新

### 文本与多模态大模型
近期上线了多款旗舰级模型，显著增强了长程任务执行与多模态理解能力：
*   **Qwen4-Max**：于 2026-11-16 正式上线，支持文本生成、图片/视频理解及深度思考。该模型兼容 OpenAI 与 Anthropic API，适用于编程、办公及复杂智能体任务 [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)。
    > **注意**：预览版 `qwen4-max-preview` 已于 2026-11-25 下线。原模型 ID 请求将自动路由至 `qwen4-max`，但计费标准恢复为正式版价格，预览期折扣不再适用。建议尽快更新配置中的模型 ID [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md)。
*   **DeepSeek-V4.1-Flash**：新增 `deepseek-v4.1-flash-1214` 版本，重点优化了智能体长程任务执行能力，支持并行工具调用以减少等待时间，并提升了 Computer Use 能力 [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)。
*   **GLM-5.4**：智谱新一代旗舰模型，采用 Loop Transformer 架构，支持 1M 上下文，在“泛 Coding”场景（视频制作、3D 建模等）表现优异 [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)。

### 音视频与图像生成
*   **HappyWan**：一体化参考生视频模型，支持文生视频、图生视频及视频延长，最高输出 1080P 分辨率 [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)。
*   **Kling V4**：支持高分辨率（最高 8K）的文生图及电商详情页长图生成 [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)。
*   **音频模型**：新增 `qwen-audio-3.1-understanding` 用于多人录音分角色转写，以及 `qwen-audio-3.1-live` 支持实时语音对话 [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)。

### Agent 平台新功能
*   **Automations**：Agents API 新增定时触发 Agent 运行的功能，支持创建、查询及暂停恢复操作 [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)。
*   **Managed Agents**：Credential 支持 OAuth 托管，会话状态事件新增本轮用量统计，且支持挂载 Git 仓库以读取代码 [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)。

## 关键参数与 API 兼容性

### `max_tokens` 行为变更
自 2026-11-02 起，针对 `qwen4-max` 及后续新模型，OpenAI Chat Completions API 和 DashScope API 中的 `max_tokens` 参数行为已调整：
*   **新语义**：`max_tokens` 等效于 `max_completion_tokens`，限制的是**思考内容与最终回答的 Token 总量**。
*   **影响**：开启思考模式时，思考过程会占用同一输出预算。若需仅限制最终回答长度，请检查是否使用了正确的参数组合。存量旧模型行为保持不变 [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md)。

### Responses API 异步调用
Responses API 新增异步调用模式，通过设置 `background=true` 提交长耗时任务，并轮询获取结果，适用于非实时性要求高的批量处理场景 [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md)。

## 使用方式与控制台迁移

### 新版控制台导航
旧版控制台已于 2026-12-11 正式下线，所有功能入口已迁移至新版控制台。主要变化如下：
*   **模型推理**：原“TPM预留”更名为“吞吐预留”，“模型部署”更名为“专属部署”。
*   **应用管理**：原“应用”页签拆分为“Flow Agent”、“Managed Agent”等子站。例如，“应用管理”现位于 **智能体 > Flow Agent** [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md)。
*   **限流提额**：新版控制台不再提供独立的“限流提额”菜单，相关链接将跳转至模型广场。如需调整限额，请通过工单或联系客户经理处理。

### Token Plan 接入
*   **个人版/团队版**：支持 DeepSeek、Qwen、GLM 等多款主流模型。团队版新增共享用量包，可跨坐席抵扣超额 Credits [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md)。
*   **客户端接入**：新增 Codex 终端 AI 编程助手接入支持，可通过 Token Plan 或按量计费方式使用 [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md)。

## 限制与注意事项

### 模型下线机制
平台遵循严格的模型下线流程，以确保资源优化：
*   **通知时间**：正式版模型不晚于停止服务前 3 个月发布通知；预览版模型不晚于 14 天。
*   **服务停止**：自停止服务之日起，模型推理、控制台功能及官方文档均同步下线。已创建的依赖该模型的应用将无法返回结果 [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md)。
*   **计划下线**：部分老旧模型（如 `qwen-turbo`, `wan2.1` 系列等）已列入 2027 年下线计划，请提前测试替代方案 [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md)。

### 计费与权益
*   **Harness 权益**：Standard 与 Pro 套餐附赠 Harness 权益，覆盖 AgentStudio 工具的每月免费额度，不占用套餐 Credits [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md)。
*   **Wiki 检索计费**：知识库 Wiki 抽取模型按实际输入/输出 Token 独立计费，不包含在知识库规格费用内 [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)。

## 来源文档

- [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-product-updates)
- [产品动态](../../raw/product-updates/release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/release-notes)
- [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) · [官网](https://help.aliyun.com/zh/model-studio/newly-released-models)
- [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-release-notes)
- [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-depreciation)
- [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/application-release-notes)
- [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md) · [官网](https://help.aliyun.com/zh/model-studio/console-navigation-changes)
- [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/api-compatibility-upgrade-notice)


