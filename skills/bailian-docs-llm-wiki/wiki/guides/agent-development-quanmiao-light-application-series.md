# agent development quanmiao light application series

全妙轻应用系列是百炼平台提供的官方预置应用集合，开发者可通过 API 直接调用这些轻应用的能力，无需自行构建完整的 Agent 流程。该系列涵盖多种场景化应用，支持通过 RAM 权限体系进行访问控制，并以业务空间（Workspace）为单位进行管理。本文汇总了全妙轻应用的接入方式、权限配置及常见问题排查要点。

## 文档体系与功能概览

全妙轻应用系列的官方文档按以下模块组织，开发者可按需查阅：

| 模块 | 说明 |
|------|------|
| 更新公告 | 功能迭代与版本变更记录 |
| 计费说明 | 各轻应用的计费规则与用量统计 |
| 使用指南 | 控制台操作与应用配置流程 |
| 开发文档 | API 接口定义、请求/响应结构及 SDK 示例 |
| 常见问题 | 典型报错与排查方案 |

完整目录结构参见 [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md)。

## 关键参数

调用全妙轻应用 API 时，需要正确配置以下核心参数：

- **`workspaceId`**：业务空间 ID，格式如 `ws_cpgCvmBeG...`，在百炼控制台的「业务空间详情」对话框中获取。必须填写当前 RAM 用户或 RAM 角色所属的业务空间 ID。
- **`agentKey`**：应用标识，同样从业务空间详情中获取，用于指定调用的具体轻应用。
- **`contents`**：对话内容数组，传入历史对话时需确保内容非空且格式正确。

> **注意**：`workspaceId` 填错是 403 权限报错的常见原因之一。请确认该值对应的是当前调用账号实际归属的业务空间，而非其他空间的 ID。

## 权限配置与接入方式

全妙轻应用 API 的访问需要同时满足两层授权：

### 1. RAM 策略授权

使用主账号在 [RAM 控制台](https://ram.console.aliyun.com/) 为 RAM 用户或 RAM 角色附加系统策略：

```
AliyunQuanMiaoLightAppFullAccess
```

也可通过 RAM API `AttachPolicyToUser` 接口以编程方式完成授权。

### 2. 百炼业务空间授权

在百炼控制台中，将 RAM 用户或 RAM 角色添加到目标业务空间并授予相应权限。两层授权缺一不可。

详细的权限问题排查流程可参考 [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md)。

## 常见错误与排查

### 403 权限不足

收到 `"You are not authorized to do this operation"` 或 `"You are not authorized to perform this action"` 时，按以下顺序排查：

1. 确认已附加 `AliyunQuanMiaoLightAppFullAccess` 策略。
2. 确认已在百炼业务空间中完成授权。
3. 确认 `workspaceId` 赋值正确，与当前账号所属空间一致。

### 400 Invalidcontents（HTTP 200 但业务失败）

在历史对话场景中，API 可能返回 HTTP 200 且外层 `code: "successful"`，但 `data.status` 为 `FAILED`：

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

> **注意**：此场景下不能仅依赖 HTTP 状态码或外层 `success` 字段判断调用是否成功，必须检查 `data.status` 的值。

排查方向：
- 检查 `contents` 是否为空或格式异常。
- 确认历史对话上下文数据完整且未过期。
- 若仍无法解决，提交工单时附上响应中的 `requestId` 以便定位。

更多错误场景与解决方案详见 [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md)。

## 限制与注意事项

- 全妙轻应用为平台预置应用，开发者无法修改其内部 Prompt 或模型配置，仅能通过 API 参数控制输入输出。
- 计费规则因应用而异，接入前务必查阅对应的计费说明文档。
- RAM 权限变更可能存在短暂生效延迟，授权后建议等待数秒再发起调用。
- 历史对话的上下文存在有效期限制，过期的会话数据会导致 `No content found` 错误。

## 来源文档

- [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-light-application-series)
- [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-lightapp-faq)


