# agent development quanmiao light application series

全妙轻应用系列是百炼平台提供的官方预置应用，开发者可通过 API 接口直接调用，无需自行构建 Agent。该系列提供独立的计费体系和使用指南，适用于快速集成特定场景的 AI 能力。本文汇总其核心使用方式、权限配置及常见问题排查方法。

## 文档体系与功能概览

根据 [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md)，该系列包含以下子模块：

| 模块 | 说明 |
|------|------|
| 更新公告 | 版本迭代与功能变更记录 |
| 计费说明 | 全妙轻应用独立计费规则 |
| 使用指南 | 控制台操作与基本使用流程 |
| 开发文档 | API 接入与参数详情 |
| 常见问题 | 典型错误排查 |

> **注意**：当前可获取的原始文档为目录索引页和 FAQ 页，具体支持的模型列表、API 参数定义等详细信息需参阅其子文档（开发文档、使用指南）。本页面仅基于已有内容整理。

## 关键参数

调用全妙轻应用 API 时，需要关注以下核心参数：

- **`workspaceId`**：业务空间 ID，格式如 `ws_cpgCvmBeG...`。必须填写当前 RAM 用户或 RAM 角色所属的业务空间 ID，可在百炼控制台的「业务空间详情」对话框中获取。
- **`agentKey`**：应用标识，同样从业务空间详情中获取。
- **`contents`**：对话内容数组，历史对话场景下需确保上下文数据完整且未过期。

## 权限配置

调用 API 前需完成两层授权，详见 [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md)：

1. **RAM 策略授权**：主账号在 RAM 控制台为子账号/角色附加系统策略 `AliyunQuanMiaoLightAppFullAccess`。也可通过 `AttachPolicyToUser` API 实现。
2. **业务空间授权**：为 RAM 用户或 RAM 角色授予百炼业务空间访问权限。

缺少任一层授权均会返回 HTTP 403 错误。

## 常见错误与排查

### 403 权限不足

错误信息：`"You are not authorized to do this operation"` 或 `"You are not authorized to perform this action"`

排查步骤：
1. 确认已附加 `AliyunQuanMiaoLightAppFullAccess` 策略。
2. 确认已授予对应业务空间权限。
3. 检查代码中 `.workspaceId()` 的值是否与当前账号所属业务空间一致。

### 400 Invalidcontents（历史对话场景）

表现为 HTTP 状态码 200、外层 `code: "successful"`，但 `data.status` 为 `FAILED`，`errorMessage` 为 `No content found`。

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

排查方向：
- `contents` 字段是否为空或格式不正确。
- 历史对话上下文是否完整、是否已过期。
- 若仍无法解决，提交工单并附上响应中的 `requestId`。

> **注意**：该错误的外层状态码为 200 且 `success: true`，开发者不能仅依赖 HTTP 状态码判断请求是否成功，必须检查 `data.status` 字段。

## 限制与注意事项

- 全妙轻应用采用独立计费，不等同于通用模型调用计费，接入前务必阅读 [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) 中链接的计费说明文档。
- API 响应存在"外层成功、内层失败"的情况，业务逻辑需解析 `data.status` 做二次判断。
- `workspaceId` 填错不会报参数格式错误，而是返回 403 权限错误，容易误导排查方向。

## 来源文档

- [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-light-application-series)
- [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-lightapp-faq)


