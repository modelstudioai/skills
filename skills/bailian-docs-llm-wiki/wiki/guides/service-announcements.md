# service announcements

阿里云百炼平台通过“服务公告”汇总所有产品变更、模型上下线、计费调整及运维通知，旨在帮助开发者及时感知平台动态并调整集成策略。核心信息主要来源于[产品公告](../../raw/product-updates/service-announcements/product-announcements.md)，该文档按时间倒序记录了从 2026 年至今的关键变更事件。开发者应定期查阅此页面，重点关注模型生命周期管理、API 接口兼容性以及计费模式的变动。

### 1. 模型生命周期与功能调整

平台持续优化模型库，涉及新模型上线、旧模型下线及特定功能的迭代。

*   **模型下线与退市**：
    *   近期有多批老旧模型启动下线或退市流程，包括 `decision-model-preview`、部分 Qwen3.5 系列旧版本、`kimi/kimi-k2.5` 以及 `qwen-turbo` 资源包等。
    *   语音系列历史主线及快照模型也在分批下线中。
    *   具体下线时间表和替代方案需参考 [产品公告](../../raw/product-updates/service-announcements/product-announcements.md) 中的对应条目。
*   **模型升级与新增**：
    *   `DeepSeek-V4.1-Flash`、`Qwen3.8-Max`、`Qwen-Image-2.0-Pro` 等模型进行了版本升级或能力增强。
    *   新加坡地域新增了全球（Global）服务部署范围。
*   **功能组件变更**：
    *   **MCP 广场**：多个 MCP 服务（如网页解析 WebParser、天气通、DMS 数据库安全访问等）已下线或进行升级。
    *   **智能体与知识库**：Agent 1.0 长期记忆功能下线；企业知识库（旧版）下线；星尘知识库和网络搜索功能迁移至百炼并正式商业化。
    *   **其他组件**：应用广场部分轻应用组件下线；夸克搜索组件下线；灵汐快速图片识别下线。

> **注意**：部分模型的下线通知存在“延期下线”的情况（如 2026-07-06 发布的部分老旧模型延期下线通知），请务必以最新日期的公告为准，避免依赖已过时的截止日期。

### 2. 计费与价格调整

平台对多种服务模式进行了价格调整，涵盖 Token 消耗、预置吞吐（PTU）、专属部署及套餐订阅。

*   **降价通知**：
    *   `Token Plan` 个人版套餐降价。
    *   部分语音系列模型、`Qwen3-VL-Rerank`、`Qwen3.8-Flash`、`GLM-5.2 Fast mode` 等模型单价下调。
    *   `DeepSeek-V4.1-Flash` 系列模型缓存命中价格调整。
*   **涨价通知**：
    *   `DeepSeek-V4-Flash-0731` 模型价格上涨。
    *   `glm-5.1` 模型 PTU 服务价格上涨。
    *   部分模型单元服务价格上涨。
*   **商业化进程**：
    *   **Managed Agents**、**记忆库**、**千问联网检索 Agent**、**多模态交互开发套件**等功能已从免费或测试阶段转为正式商业化收费。
    *   **联网搜索**在 MCP 广场下的服务也于 2026 年 5 月 7 日正式商业化。

### 3. API 接入与安全规范

为了提升安全性和稳定性，平台对 API 接入方式和密钥管理进行了重要调整。

*   **域名与入口变更**：
    *   `DashScope` 域名进入维护状态，建议关注新的推理 API 域名。
    *   百炼控制台进行了升级，访问入口发生切换。
    *   北京地域公网出口 IP 进行了扩容升级。
*   **安全指南**：
    *   发布了《API Key 安全使用指南》，强调 API Key 的加密存储及业务空间专属推理 API 域名的使用。
    *   智能路由入口及权限进行了调整。
*   **SLA 协议**：
    *   《大模型服务平台百炼模型推理服务等级协议（SLA）》发生变更，开发者需重新评估业务连续性保障条款。

### 4. 开发者注意事项

*   **及时迁移**：对于已宣布下线的模型或服务（如 GTE-RERANK、Coding Plan Lite 基础套餐停止续费/新购），请提前规划迁移路径，避免业务中断。
*   **监控告警**：利用平台升级后的模型监控、告警及日志功能，实时跟踪 API 调用状态和性能指标。
*   **文档同步**：由于公告更新频繁，建议在代码注释或内部 Wiki 中链接至最新的 [产品公告](../../raw/product-updates/service-announcements/product-announcements.md) 页面，确保团队获取的信息一致。

## 来源文档

- [产品公告](../../raw/product-updates/service-announcements/product-announcements.md) · [官网](https://help.aliyun.com/zh/model-studio/product-announcements)
- [服务公告](../../raw/product-updates/service-announcements.md) · [官网](https://help.aliyun.com/zh/model-studio/service-announcements)


