# agent development api aimiaobi 2023 08 01 dir miaobi article re 2d668ac08b5324d6

本文档介绍阿里云百炼平台“妙笔”产品中文章审校功能下的**事实性审核信源管理 API**。该组接口允许开发者自定义联网搜索的事实核查来源，通过提交、获取和删除 URL 列表，控制审核时的信息检索范围，从而提升特定领域或可信源内容的事实准确性。

### 核心功能与使用场景

默认情况下，妙笔的事实性审核会从全网检索信息进行判断。若需限定信息来源（如仅从官方文档、特定新闻站或内部知识库检索），可通过以下三个 API 管理信源 URL 列表：

1.  **SubmitFactAuditUrl**：新增一个用于事实性审核的信源 URL。
2.  **GetFactAuditUrl**：查询当前已配置的所有信源 URL 列表。
3.  **DeleteFactAuditUrl**：移除指定的信源 URL。

> **注意**：根据 [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md) 的目录结构，这三个接口共同构成了事实性审核的配置模块。当信源列表为空时，系统自动回退至全网检索模式；一旦添加 URL，检索将严格限制在配置的列表中。

### 关键参数说明

所有接口均需传入 `WorkspaceId`，即阿里云百炼业务空间的唯一标识。以下是各接口的具体参数细节：

#### 1. SubmitFactAuditUrl (提交信源)
*   **作用**：向审核信源池中添加新的 URL。
*   **必填参数**：
    *   `WorkspaceId` (string): 业务空间 ID。
    *   `Url` (string): 希望作为审核依据的来源 URL。
*   **限制**：每位用户最多可配置 **10 条** 信源 URL。超出限制可能导致提交失败或覆盖旧数据（建议先调用 Get 接口检查数量）。
*   **参考文档**：[SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md)

#### 2. GetFactAuditUrl (获取信源)
*   **作用**：返回当前生效的信源 URL 数组。
*   **必填参数**：
    *   `WorkspaceId` (string): 业务空间 ID。
*   **返回值**：`Data` 字段为字符串数组。若数组为空，表示当前处于全网检索模式。
*   **用途**：在执行删除操作前，务必调用此接口获取准确的 URL 字符串，以确保删除成功。
*   **参考文档**：[GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md)

#### 3. DeleteFactAuditUrl (删除信源)
*   **作用**：从信源池中移除指定 URL。
*   **必填参数**：
    *   `WorkspaceId` (string): 业务空间 ID。
    *   `Url` (string): 需要删除的 URL。**必须与 GetFactAuditUrl 返回的结果完全一致**（包括协议头、路径等），否则无法顺利删除。
*   **参考文档**：[DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md)

### 权限与调试

*   **RAM 授权**：
    *   提交操作对应 Action: `aimiaobi:SubmitFactAuditUrl` (访问级别: create)
    *   获取操作对应 Action: `aimiaobi:GetFactAuditUrl` (访问级别: delete*)
    *   删除操作对应 Action: `aimiaobi:DeleteFactAuditUrl` (访问级别: delete)
    
    > **注意**：在 [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) 的原始文档中，`GetFactAuditUrl` 的访问级别被标记为 `delete`，这可能与常规语义（读取）不符，建议在配置 RAM 策略时仔细核对控制台实际显示的权限点名称，或以 OpenAPI Explorer 生成的 SDK 代码为准。

*   **在线调试**：
    所有接口均支持在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 中直接运行，无需手动计算签名，并可自动生成 Java/Python/Go 等语言的 SDK 示例代码。

### 最佳实践

1.  **先查后删**：调用 `DeleteFactAuditUrl` 前，必须先调用 `GetFactAuditUrl` 确认目标 URL 的确切格式，避免因大小写或末尾斜杠差异导致删除失败。
2.  **监控配额**：由于存在 10 条 URL 的上限，建议在应用层维护本地缓存或定期同步状态，避免频繁提交导致超限错误。
3.  **空列表行为**：如果希望恢复全网搜索，只需删除所有已配置的 URL 即可，无需调用其他特殊接口重置。

## 来源文档

- [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-factual-review)
- [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitfactauditurl)
- [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletefactauditurl)
- [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfactauditurl)


