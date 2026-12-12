# agent development quanmiao light application series

全妙轻应用系列是百炼（Model Studio）应用广场中提供的一组官方轻应用，通过 API 方式对外提供能力，调用时需绑定百炼业务空间（workspace）并完成 RAM 授权。本页汇总该系列的文档入口、调用所需的关键参数，以及目前官方 FAQ 中明确记录的两类高频错误（403 权限错误、历史对话 `No content found`）的排查方法。

## 文档结构与能力范围

根据 [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md)，该系列由以下子文档组成，开发前建议按顺序阅读：

| 子文档 | 用途 |
| --- | --- |
| 更新公告 | 版本变更、能力新增与下线通知 |
| 计费说明（全妙轻应用） | 计费项与计费方式 |
| 使用指南 | 控制台侧的应用使用流程 |
| 开发文档 | API 接口定义、请求/响应结构 |
| 全妙轻应用常见问题 | 调用报错与排查方案 |

> **注意**：[官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) 本身是目录型页面，未列出具体支持的模型清单、接口列表与计费单价。模型支持范围、限流与配额等信息需以「开发文档」「计费说明」「更新公告」子文档的最新版本为准，不要依据本页推断。

## 关键参数

以下参数来自 [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md) 中实际涉及的调用与排错字段：

| 参数 / 字段 | 位置 | 说明 |
| --- | --- | --- |
| `workspaceId` | 请求参数（SDK 中为 `.workspaceId()`） | 业务空间 ID，形如 `ws_cpgCvmBeG...`。必须填写当前 RAM 用户 / RAM 角色**所属**业务空间的 ID |
| `agentKey` | 控制台「业务空间详情」对话框 | 与业务空间配套的应用标识参数，与 `workspaceId` 一同获取 |
| `contents` | 请求参数 | 对话内容。历史对话场景下需保证非空、格式正确、上下文未过期 |
| `code` / `httpStatusCode` / `success` | 响应外层 | 网关/协议层结果，`successful` + `200` 仅代表请求被受理 |
| `data.status` / `data.errorMessage` | 响应业务体 | 真实业务结果，`FAILED` 表示本次处理失败 |
| `requestId` | 响应外层 | 提交工单时必须附带的定位标识 |

## 使用方式

### 1. 授权（调用前必做）

调用全妙轻应用 API 需要同时满足两层权限，缺一即返回 403：

1. **RAM 系统策略**：由主账号在 [RAM 控制台](https://ram.console.aliyun.com/) 为 RAM 用户或 RAM 角色授予 `AliyunQuanMiaoLightAppFullAccess`；也可通过 RAM 的 `AttachPolicyToUser` 接口以编程方式授权。
2. **百炼业务空间权限**：为该 RAM 用户 / RAM 角色授予目标业务空间的访问权限。

### 2. 获取业务空间参数

在百炼控制台打开 **业务空间详情** 对话框，复制 **业务空间 id** 与 **agentKey**，将业务空间 id 填入调用代码的 `.workspaceId()`。

### 3. 发起调用并校验业务结果

接口定义与完整请求示例见系列下的「开发文档」子文档。调用后**必须同时检查外层 `code` 与 `data.status`**，示例响应（失败场景）：

```json
{
  "code": "successful",
  "data": {
    "errorMessage": "No content found",
    "results": [],
    "status": "FAILED"
  },
  "httpStatusCode": "200",
  "message": "successful",
  "requestId": "52676CAF-54AA-50D9-85F6-F6AE5383661A",
  "success": true
}
```

## 限制和注意事项

### 403：`You are not authorized to do this operation` / `...perform this action`

账号缺少访问全妙轻应用 API 的权限。按以下顺序排查：

- 是否已授予 `AliyunQuanMiaoLightAppFullAccess` 系统策略；
- 是否已授予对应百炼业务空间权限；
- `workspaceId` 是否填错——常见错误是填了主账号或其他业务空间的 ID，而非当前 RAM 身份所属业务空间的 ID。

### 历史对话报错：`Invalidcontents code: 400，httpStatusCode: 200`

出现在携带历史对话调用的场景。特征是外层 `code=successful`、`httpStatusCode=200`，但 `data.status=FAILED`、`errorMessage=No content found`，即未找到有效对话内容。排查方向：

- `contents` 是否为空或格式不正确；
- 历史对话上下文是否完整、是否已过期；
- 仍未解决时提交工单，并附响应体中的 `requestId`。

> **注意**：该系列接口存在「HTTP 200 + `success: true` 但业务失败」的返回形态（见 [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md) 中的 `No content found` 示例）。客户端不能仅以 HTTP 状态码或 `success` 字段判定成功，需解析 `data.status` 与 `data.results`，否则会把失败请求当作空结果静默吞掉。

> **注意**：错误文案中的 `code: 400` 与响应体中的 `httpStatusCode: "200"` 并不一致，前者属于业务侧错误描述，后者是 HTTP 层状态码；日志与告警规则应分别记录两者，避免按 HTTP 码聚合时漏报。

### 其他

- 权限策略名称、控制台入口与参数命名可能随版本调整，以「更新公告」和「开发文档」的最新内容为准。
- 计费口径不在 FAQ 覆盖范围内，接入前请核对「计费说明（全妙轻应用）」。

## 来源文档

- [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-light-application-series)
- [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-lightapp-faq)


