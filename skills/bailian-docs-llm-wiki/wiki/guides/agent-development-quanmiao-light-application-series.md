# agent development quanmiao light application series

全妙轻应用系列是百炼平台提供的一组官方预置智能体应用，开发者可通过 API 接口直接调用，无需自行构建 Agent。该系列涵盖多种轻量级应用场景，支持历史对话上下文传入，适用于快速集成 AI 能力到业务系统中。使用前需完成 RAM 权限配置和业务空间绑定。

## 文档体系与入口

根据 [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md)，该系列的完整文档包括：

| 文档 | 用途 |
|------|------|
| 更新公告 | 跟踪功能迭代与变更 |
| 计费说明 | 了解调用成本与计费模式 |
| 使用指南 | 控制台操作与快速上手 |
| 开发文档 | API 接入与参数详情 |
| 常见问题 | 排障与错误处理 |

## 关键参数

调用全妙轻应用 API 时，需要关注以下核心参数：

- **`workspaceId`**：业务空间 ID（格式如 `ws_cpgCvmBeG...`），必须填写当前 RAM 用户或角色所属的业务空间 ID。可在百炼控制台的「业务空间详情」对话框中获取。
- **`agentKey`**：应用标识，同样从业务空间详情中获取。
- **`contents`**：对话内容数组，用于传入当前请求或历史对话上下文。不可为空，且格式需符合接口规范。

## 权限配置

调用 API 前必须完成两层授权，否则将收到 `403` 错误（`You are not authorized to do this operation`）。根据 [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md)，具体步骤如下：

1. **RAM 策略授权**：使用主账号在 RAM 控制台为子账号或角色附加系统策略 `AliyunQuanMiaoLightAppFullAccess`。也可通过 `AttachPolicyToUser` API 实现。
2. **业务空间授权**：为 RAM 用户或角色授予百炼业务空间访问权限。
3. **校验 `workspaceId`**：确保代码中 `.workspaceId()` 的值与实际所属业务空间一致。

> **注意**：仅完成 RAM 策略授权不够，还需单独授予业务空间权限，两步缺一不可。

## 常见错误与排查

### 403 权限不足

```
"You are not authorized to do this operation"
"You are not authorized to perform this action"
```

按上述权限配置三步逐一检查。重点确认 `workspaceId` 是否指向正确的业务空间。

### 400 历史对话内容为空

调用历史对话场景时，可能遇到 HTTP 状态码 `200`、外层 `code` 为 `successful`，但业务数据返回失败的情况：

```json
{
  "code": "successful",
  "data": {
    "errorMessage": "No content found",
    "results": [],
    "status": "FAILED"
  },
  "httpStatusCode": "200",
  "success": true
}
```

> **注意**：此场景下 HTTP 层返回成功，但业务层实际失败。开发者不应仅依赖 `httpStatusCode` 或外层 `success` 判断调用结果，必须检查 `data.status` 字段。

排查方向（参考 [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md)）：

- 检查 `contents` 是否为空或格式不正确。
- 确认历史对话上下文数据是否完整且未过期。
- 若仍无法解决，提交工单并附上响应中的 `requestId`。

## 开发建议

- **错误处理**：始终解析 `data.status` 和 `data.errorMessage`，不要仅依赖 HTTP 状态码。
- **参数获取**：`workspaceId` 和 `agentKey` 均从百炼控制台获取，避免硬编码，建议通过环境变量管理。
- **详细 API 规格**：具体的请求/响应结构、支持的模型列表及完整参数说明，请参阅 [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) 中链接的开发文档和使用指南。

## 来源文档

- [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-light-application-series)
- [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-lightapp-faq)


