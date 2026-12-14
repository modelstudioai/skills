# agent development quanmiao light application series

全妙轻应用系列是百炼平台提供的官方轻量级 Agent 开发套件，旨在帮助开发者快速构建和部署基于大模型的应用场景。该系列涵盖了从基础使用指南、计费说明到具体 API 调用及故障排查的完整生命周期支持。

### 核心功能与文档结构

全妙轻应用系列提供了标准化的开发入口，主要包含以下关键模块：
*   **更新公告**：记录功能迭代与版本变更。
*   **计费说明**：明确资源消耗与费用结算规则。
*   **使用指南**：提供控制台操作与应用配置的基础流程。
*   **开发文档**：详细的 API 接口定义与集成示例。
*   **常见问题（FAQ）**：针对高频报错与权限问题的解决方案。

详细的功能列表与子文档索引可参考 [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md)。

### 权限配置与身份验证

在通过 API 调用全妙轻应用时，权限管理是最常见的阻碍点。若收到 `403 Forbidden` 错误（如 `"You are not authorized to do this operation"`），通常由以下原因导致：

1.  **RAM 策略缺失**：当前使用的 RAM 用户或角色未绑定 `AliyunQuanMiaoLightAppFullAccess` 系统策略。需主账号在 RAM 控制台中进行授权。
2.  **业务空间权限不足**：RAM 用户未被授予对应百炼业务空间的访问权限。
3.  **Workspace ID 错误**：API 请求中的 `workspaceId` 参数填写不正确。必须确保该 ID 属于当前 RAM 用户有权访问的业务空间。可在百炼控制台的“业务空间详情”中获取正确的 ID（格式如 `ws_cpgCvmBeG...`）和 `agentKey`。

具体的权限排查步骤与代码参数映射关系，请查阅 [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md) 中的相关章节。

### 历史对话调用异常处理

在使用全妙轻应用 API 进行多轮对话或历史上下文回溯时，可能会遇到一种特殊的“伪成功”状态。即使 HTTP 状态码为 `200` 且外层响应 `code` 为 `successful`，业务数据层仍可能返回失败。

典型错误表现为：
```json
{
  "data": {
    "status": "FAILED",
    "errorMessage": "No content found"
  }
}
```

> **注意**：此错误表明服务端未能解析到有效的对话内容。开发者应重点检查传入的 `contents` 字段是否为空、格式是否符合 JSON Schema 要求，以及历史会话上下文是否已过期或被清理。若问题持续存在，建议保留响应体中的 `requestId` 并提交工单寻求技术支持。更多调试细节参见 [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md)。

## 来源文档

- [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-light-application-series)
- [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-lightapp-faq)


