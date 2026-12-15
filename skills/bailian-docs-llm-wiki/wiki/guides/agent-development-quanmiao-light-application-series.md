# agent development quanmiao light application series

全妙轻应用系列是百炼平台提供的官方轻量级 Agent 开发组件，旨在简化智能体应用的构建与集成流程。该系列涵盖从基础使用指南、计费说明到具体 API 调用的完整生命周期管理，帮助开发者快速落地 AI 应用场景。

### 核心功能与文档体系

全妙轻应用系列提供了一套标准化的开发资源，主要包括更新公告、计费说明、使用指南、开发文档以及常见问题解答。开发者应首先参考 [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) 中的目录结构，根据实际需求选择对应的子文档进行深入阅读。其中，“开发文档”部分通常包含具体的接口定义和参数说明，而“使用指南”则侧重于控制台操作与应用配置。

### 权限配置与关键参数

在通过 API 调用全妙轻应用时，正确的身份认证与权限配置是成功接入的前提。若遇到 `403 Forbidden` 错误（如 `"You are not authorized to do this operation"`），需重点检查以下配置：

1.  **RAM 策略授权**：确保当前使用的 RAM 用户或角色已绑定 `AliyunQuanMiaoLightAppFullAccess` 系统策略。
2.  **业务空间权限**：必须为 RAM 用户授予对应百炼业务空间的访问权限。
3.  **Workspace ID 校验**：API 请求中的 `workspaceId` 参数必须准确无误。开发者需在百炼控制台的“业务空间详情”中获取真实的业务空间 ID（格式如 `ws_cpgCvmBeG...`）及 `agentKey`，并将其填入代码的 `.workspaceId()` 方法中。

详细排查步骤可参考 [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md)。

### 常见报错与调试建议

在使用历史对话功能调用全妙轻应用 API 时，可能会遇到一种特殊的“伪成功”报错。虽然 HTTP 状态码返回 `200` 且外层响应 `code` 为 `successful`，但业务数据 `data.status` 显示为 `FAILED`，且 `errorMessage` 提示 `"No content found"`。

> **注意**：此错误表明服务端未找到有效的对话内容，而非网络或鉴权失败。请优先检查传入的 `contents` 字段是否为空或格式错误，并确认历史上下文数据是否完整且未过期。若问题依旧，建议记录响应体中的 `requestId` 并提交工单寻求技术支持。

### 限制与注意事项

*   **权限隔离**：不同业务空间之间的数据与权限严格隔离，跨空间调用需确保拥有目标空间的明确授权。
*   **数据有效性**：历史对话依赖完整的上下文链，任何环节的数据缺失都可能导致推理失败。
*   **版本更新**：全妙轻应用的功能迭代较快，建议定期查阅 [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) 中的“更新公告”，以获取最新的接口变更和功能支持信息。

## 来源文档

- [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-light-application-series)
- [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-lightapp-faq)


