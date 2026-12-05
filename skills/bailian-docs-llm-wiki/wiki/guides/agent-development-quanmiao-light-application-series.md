# agent development quanmiao light application series

全妙轻应用系列是百炼平台提供的官方预置应用，开发者可通过 API 接口直接调用，无需自行构建 Agent 流程。该系列涵盖多种轻量级应用场景，支持通过 RAM 权限体系进行访问控制，并基于业务空间（Workspace）进行资源隔离与管理。本文汇总了全妙轻应用的接入方式、权限配置及常见问题排查要点。

## 文档结构与入口

根据 [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md)，该系列的完整文档体系包括：

| 文档 | 说明 |
|------|------|
| 更新公告 | 功能迭代与版本变更记录 |
| 计费说明 | 调用计费规则与额度说明 |
| 使用指南 | 控制台操作与应用配置流程 |
| 开发文档 | API 接口定义、参数说明与调用示例 |
| 常见问题 | 典型报错与排查方案 |

开发者应优先阅读**开发文档**获取接口规范，再结合**使用指南**完成应用配置。

## 权限与接入配置

调用全妙轻应用 API 前，需完成以下权限配置：

### 1. RAM 策略授权

为 RAM 用户或 RAM 角色附加系统策略 `AliyunQuanMiaoLightAppFullAccess`。可通过 [RAM 控制台](https://ram.console.aliyun.com/) 操作，也可调用 `AttachPolicyToUser` 接口实现程序化授权。

### 2. 业务空间权限

在百炼控制台中，为目标 RAM 用户/角色授予对应业务空间的访问权限。未授权业务空间将导致 403 错误。

### 3. workspaceId 参数

API 调用时必须正确填写 `workspaceId`，值为当前账号所属业务空间 ID（格式如 `ws_cpgCvmBeG...`）。获取路径：百炼控制台 → **业务空间详情** → **业务空间 id**。

> **注意**：`workspaceId` 必须与当前 RAM 用户/角色实际归属的业务空间一致，跨空间填写会导致鉴权失败。详见 [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md) 中的说明。

## 常见错误与排查

### 403 权限不足

**错误信息**：`"You are not authorized to do this operation"` 或 `"You are not authorized to perform this action"`

**排查清单**：
- ✅ RAM 用户已附加 `AliyunQuanMiaoLightAppFullAccess` 策略
- ✅ RAM 用户已被授予目标业务空间权限
- ✅ `workspaceId` 填写正确且属于当前账号的业务空间

### 历史对话调用返回 "No content found"

**现象**：HTTP 状态码 200，外层 `code` 为 `successful`，但 `data.status` 为 `FAILED`，`data.errorMessage` 为 `No content found`。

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

**排查方向**：
1. 检查请求中 `contents` 字段是否为空或格式异常
2. 确认历史对话上下文数据完整且未过期
3. 若仍无法解决，提交工单并附上响应中的 `requestId`

> **注意**：该场景下 HTTP 层返回成功但业务层失败，开发者不应仅依据 `httpStatusCode` 或外层 `success` 判断调用结果，必须检查 `data.status` 字段。更多细节参见 [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md)。

## 开发建议

- **响应解析**：始终校验 `data.status` 而非仅依赖 HTTP 状态码，避免静默失败。
- **权限最小化**：生产环境建议按需授权，避免直接使用主账号 AK 调用。
- **参数获取**：`workspaceId` 和 `agentKey` 均从百炼控制台业务空间详情页获取，参考 [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) 中链接的开发文档获取完整参数列表。
- **错误追踪**：所有 API 响应均包含 `requestId`，排障时务必保留该字段用于工单提交。

## 来源文档

- [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-light-application-series)
- [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-lightapp-faq)


