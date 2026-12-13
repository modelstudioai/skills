# agent development quanmiao light application series

全妙轻应用是百炼（Model Studio）应用广场中提供的一组官方轻应用，通过 API 方式对外提供能力，调用时需指定业务空间（workspaceId）与 agentKey。本页汇总该系列的文档入口、调用前置条件（RAM 与业务空间授权）、关键参数以及常见错误的排查方式。具体的模型能力与计费细节需查阅对应子文档，本页不做推测。

## 文档结构与能力范围

根据 [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md)，该系列由以下子文档组成：

| 子文档 | 用途 |
| --- | --- |
| 更新公告 | 版本与能力变更记录 |
| 计费说明（全妙轻应用） | 计费项与计费方式 |
| 使用指南 | 控制台侧的使用流程 |
| 开发文档 | API 接口定义与调用示例 |
| 全妙轻应用常见问题 | 授权、参数与报错排查 |

> **注意**：[官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) 本身仅为目录页，未列出具体支持的模型清单、接口列表与限流配额。集成前请以「开发文档」和「计费说明（全妙轻应用）」的最新版本为准，不要依据本页推断模型能力。

## 关键参数

调用全妙轻应用 API 时涉及的核心参数（来源：[全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md)）：

| 参数 | 说明 | 获取方式 |
| --- | --- | --- |
| `workspaceId` | 业务空间 ID，形如 `ws_cpgCvmBeG...`，必须是当前 RAM 用户/角色**所属**的业务空间 | 百炼控制台 → **业务空间详情**对话框 → **业务空间 id** |
| `agentKey` | 轻应用标识 | 同上，**业务空间详情**对话框 |
| `contents` | 对话内容；历史对话场景下需携带完整上下文 | 由调用方构造 |

响应体中的关键字段：`code`、`httpStatusCode`、`success`（外层）与 `data.status`、`data.errorMessage`、`data.results`（业务层），以及用于工单定位的 `requestId`。

## 使用方式

### 1. 授权（调用前必做）

1. 使用**主账号**在 RAM 控制台为 RAM 用户或 RAM 角色授予系统策略 `AliyunQuanMiaoLightAppFullAccess`；也可通过 RAM 的 `AttachPolicyToUser` 接口完成授权。
2. 为该 RAM 用户/角色授予**百炼业务空间权限**。
3. 在百炼控制台获取业务空间 ID 与 agentKey，填入调用代码的 `.workspaceId()` 等参数。

两步授权缺一不可：仅有 RAM 策略而无业务空间权限，或仅有业务空间权限而无 RAM 策略，都会导致 403。

### 2. 调用与结果判定

调用后**必须同时校验外层状态与业务状态**，示例失败响应（HTTP 200）：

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

> **注意**：外层 `httpStatusCode=200`、`code=successful`、`success=true` **不代表业务成功**。历史对话场景中可能出现 `data.status=FAILED`、`errorMessage="No content found"`（客户端侧表现为 `Error: Invalid contents code: 400, httpStatusCode: 200`）。请以 `data.status` 与 `data.results` 作为最终判定依据。

## 常见错误与排查

### 403：`You are not authorized to do this operation` / `You are not authorized to perform this action`

按顺序检查：

- RAM 用户/角色是否已绑定 `AliyunQuanMiaoLightAppFullAccess`。
- 是否已授予百炼业务空间权限。
- `workspaceId` 是否填写正确，且与当前调用身份所属业务空间一致（跨业务空间填值会鉴权失败）。

### 400 / `No content found`（历史对话场景）

- 检查 `contents` 是否为空或格式不正确。
- 确认历史对话上下文数据完整且未过期。
- 仍无法定位时，提交工单并附上响应体中的 `requestId`。

## 限制与注意事项

- 权限模型为「RAM 策略 + 百炼业务空间权限」双重校验，授权变更需由主账号操作。
- `workspaceId` 与调用身份必须匹配，不能复用其他业务空间的 ID。
- 历史对话依赖上下文数据的有效性，上下文过期会直接导致业务失败。
- 错误码语义存在分层（HTTP 层 / 业务层），SDK 或网关抛出的 code 与 HTTP 状态码可能不一致，日志中建议同时记录 `requestId`、`httpStatusCode`、`data.status`。

更多排查条目见 [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md)；接口签名、请求体结构与计费口径请分别查阅系列目录中的「开发文档」与「计费说明（全妙轻应用）」，入口见 [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md)。

## 来源文档

- [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-light-application-series)
- [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-lightapp-faq)


