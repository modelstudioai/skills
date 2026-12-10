# agent development quanmiao light application series

全妙轻应用系列是百炼平台官方应用库中的一组预置智能体应用，开发者可通过 API 直接调用其能力，无需自行编排工作流。该系列提供独立的使用指南、开发文档与计费说明，适用于快速集成特定场景的 AI 能力。本文汇总其接入方式、权限配置及常见调用问题的排查方法。

## 功能与文档结构

根据 [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md)，该系列的官方文档由以下部分组成：

| 文档 | 用途 |
| --- | --- |
| 更新公告 | 跟踪应用版本与能力变更 |
| 计费说明（全妙轻应用） | 了解调用计费规则 |
| 使用指南 | 控制台侧的配置与使用流程 |
| 开发文档 | API 接入与参数说明 |
| 全妙轻应用常见问题 | 调用报错排查 |

> **注意**：当前索引页仅列出子文档入口，未包含具体支持的模型列表与接口参数定义。集成前请以「开发文档」和「计费说明」子页面的最新内容为准，不要假设其与其他官方应用共用同一套模型或计费口径。

## 使用方式

### 1. 权限准备

调用全妙轻应用 API 需要同时满足两层授权（详见 [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md)）：

1. **RAM 系统策略**：由主账号在 RAM 控制台为 RAM 用户或 RAM 角色授予 `AliyunQuanMiaoLightAppFullAccess`。也可通过 RAM 的 AttachPolicyToUser 接口完成授权。
2. **百炼业务空间权限**：为该 RAM 用户/角色授予目标业务空间的访问权限。

两者缺一不可，仅配置其中一项仍会返回 403。

### 2. 关键参数

| 参数 | 说明 |
| --- | --- |
| `workspaceId` | 业务空间 ID，形如 `ws_cpgCvmBeG...`，必须填写当前 RAM 用户/角色所属的业务空间 |
| `agentKey` | 应用标识，与业务空间 ID 一同在控制台获取 |
| `contents` | 对话内容，历史对话场景下需保证上下文完整 |

获取路径：百炼控制台 → 打开**业务空间详情**对话框 → 复制**业务空间 id** 与 **agentKey** → 填入调用代码的 `.workspaceId()` 等参数。

### 3. 响应结构

API 采用外层状态 + 内层业务状态的双层结构，示例：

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

> **注意**：`httpStatusCode` 为 200、`code` 为 `successful`、`success` 为 `true` **不代表调用成功**。必须额外判断 `data.status` 是否为 `FAILED` 并读取 `data.errorMessage`，否则会把失败请求当作空结果处理。

## 限制与常见问题

### 403 未授权

报错信息为 `You are not authorized to do this operation` 或 `You are not authorized to perform this action`。按顺序排查：

- 是否已授予 `AliyunQuanMiaoLightAppFullAccess` 系统策略；
- 是否已授予对应百炼业务空间权限；
- `workspaceId` 是否填错（例如误填了主账号或其他业务空间的 ID）。

### 历史对话报 Invalid contents / No content found

表现为 HTTP 200 但业务数据 `status: FAILED`、`errorMessage: No content found`，即应用未找到有效对话内容。排查方向：

- `contents` 是否为空或格式不正确；
- 历史对话上下文是否完整、是否已过期；
- 仍未解决时提交工单，并附上响应体中的 `requestId`。

### 其他注意事项

- 权限变更由主账号操作，子账号无法自助授权，集成前应提前完成 RAM 配置。
- 多业务空间场景下，`workspaceId` 与 `agentKey` 需成对匹配，跨空间混用会导致鉴权或内容查找失败。
- 具体的模型能力、并发与配额限制未在索引页与 FAQ 中说明，请查阅 [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) 下的「开发文档」与「计费说明」子页面确认。

## 来源文档

- [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-light-application-series)
- [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-lightapp-faq)


