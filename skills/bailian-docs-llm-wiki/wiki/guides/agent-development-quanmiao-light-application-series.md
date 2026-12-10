# agent development quanmiao light application series

全妙轻应用系列是百炼（Model Studio）应用广场中的一组官方轻应用，通过 API 方式对外提供能力，调用时需绑定百炼业务空间（workspace）并完成 RAM 授权。本页汇总该系列的文档入口、调用所需的关键参数与鉴权要求，以及常见错误的排查方法。系列总入口见 [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md)。

## 文档结构与功能范围

根据 [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md)，该系列由以下子文档组成，按需查阅：

| 子文档 | 用途 |
| --- | --- |
| 更新公告 | 版本变更、能力上线记录 |
| 计费说明（全妙轻应用） | 计费项与计费方式 |
| 使用指南 | 控制台侧的使用流程 |
| 开发文档 | API 接口定义、请求/响应结构、SDK 用法 |
| 全妙轻应用常见问题 | 鉴权与调用报错排查 |

> **注意**：系列入口页仅为目录，未列出具体支持的模型清单、各轻应用的能力边界与接口参数。模型与接口细节请以「开发文档」和「更新公告」为准，不要依据本页推断可用模型。

## 关键参数与鉴权

调用全妙轻应用 API 前，需要准备以下内容（详见 [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md)）：

- **RAM 系统策略**：`AliyunQuanMiaoLightAppFullAccess`。由主账号在 RAM 控制台为 RAM 用户（子账号）或 RAM 角色授予；也可通过 RAM 的 `AttachPolicyToUser` 接口完成授权。
- **百炼业务空间权限**：除 RAM 策略外，还需为该 RAM 用户/角色授予对应百炼业务空间的访问权限，两者缺一不可。
- **`workspaceId`**：必须填写调用账号所属业务空间的 ID（形如 `ws_cpgCvmBeG...`）。在百炼控制台的**业务空间详情**对话框中获取，并填入 SDK 调用代码的 `.workspaceId()`。
- **`agentKey`**：同样在**业务空间详情**对话框中获取，用于标识具体调用的轻应用。
- **`contents`**：对话内容入参，历史对话场景下需保证上下文完整、格式正确。

## 使用方式

1. 主账号在 RAM 控制台为调用身份授予 `AliyunQuanMiaoLightAppFullAccess`。
2. 为该身份授予目标百炼业务空间权限。
3. 在百炼控制台获取 `workspaceId` 与 `agentKey`，写入调用代码。
4. 按「开发文档」中的接口定义构造请求（含 `contents`），发起调用。
5. 解析响应时同时检查外层状态与业务状态，见下节。

## 常见错误与排查

### 403：`You are not authorized to do this operation` / `You are not authorized to perform this action`

账号缺少访问全妙轻应用 API 的权限。按顺序检查：

- 是否已授予 `AliyunQuanMiaoLightAppFullAccess` 系统策略；
- 是否已授予百炼业务空间权限；
- `workspaceId` 是否为该 RAM 用户/角色**所属**业务空间的 ID（填错空间同样会 403）。

### 400：`Invalid contents`（历史对话场景）

典型响应：HTTP 状态码 200、外层 `code` 为 `successful`，但业务数据失败：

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

排查方向：

- `contents` 是否为空或格式不正确；
- 历史对话上下文是否完整、是否已过期；
- 仍无法定位时提交工单，并附上响应体中的 `requestId`。

## 限制与注意事项

> **注意**：HTTP 200、`success: true`、`code: successful` **不代表业务调用成功**。必须判断 `data.status` 是否为 `FAILED` 并读取 `data.errorMessage`，否则会静默丢失失败请求。相关说明见 [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md)。

- RAM 系统策略与业务空间权限是两套独立授权，需同时配置。
- `workspaceId` 与 `agentKey` 与业务空间强绑定，切换空间后需同步更新代码。
- 历史对话上下文存在有效期，过期后可能触发 `No content found`。
- 计费规则与能力更新不在本页覆盖范围，请分别查阅系列下的「计费说明（全妙轻应用）」与「更新公告」。

## 来源文档

- [官方应用-全妙轻应用系列](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-light-application-series)
- [全妙轻应用常见问题](../../raw/_short/quanmiao-lightapp-faq-8f9a9b1494eea761.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-lightapp-faq)


