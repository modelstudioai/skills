# agent development api aimiaobi 2023 08 01 dir miaobi article re 7fa1a70dc1d76a16

本页面汇总阿里云百炼平台「妙笔」产品（AiMiaoBi，API 版本 `2023-08-01`）中**文章审校 - 词库管理**模块的全部 API。该模块提供自定义审核词库的增删改查以及批量导入/导出能力，适用于在文章审校流程中维护敏感词、纠错建议词等自定义规则。所有接口均通过阿里云 OpenAPI 调用，需传入 `WorkspaceId` 标识业务空间。

---

## 接口总览

词库管理共包含 8 个接口，分为 **CRUD 操作**和**异步任务**两类：

| 类别 | 接口名称 | 功能说明 | RAM Action |
|------|---------|---------|------------|
| CRUD | [ListAuditTerms](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md) | 分页获取词库记录列表 | `aimiaobi:ListAuditTerms` (list) |
| CRUD | [AddAuditTerms](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md) | 添加单条词库记录 | `aimiaobi:AddAuditTerms` (create) |
| CRUD | EditAuditTerms | 编辑已有词库记录 | `aimiaobi:EditAuditTerms` (update) |
| CRUD | DeleteAuditTerms | 按 ID 批量删除词库记录 | `aimiaobi:DeleteAuditTerms` (delete) |
| 异步任务 | SubmitImportTermsTask | 提交词库文件导入任务 | `aimiaobi:SubmitImportTermsTask` |
| 异步任务 | FetchImportTermsTask | 查询导入任务执行状态 | `aimiaobi:FetchImportTermsTask` |
| 异步任务 | SubmitExportTermsTask | 提交词库导出任务 | `aimiaobi:SubmitExportTermsTask` |
| 异步任务 | FetchExportTermsTask | 查询导出任务状态并获取下载链接 | `aimiaobi:FetchExportTermsTask` |

完整接口目录参见 [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md)。

---

## 公共参数与返回结构

### 必填公共参数

所有接口的唯一必填公共参数为：

| 参数 | 类型 | 说明 |
|------|------|------|
| `WorkspaceId` | string | 百炼业务空间 ID，格式如 `llm-xx` |

### 统一返回结构

所有接口共享以下返回字段：

```json
{
  "RequestId": "F2F366D6-E9FE-1006-BB70-2C650896AAB5",
  "Success": true,
  "Code": "DataNotExists",
  "Message": "success",
  "HttpStatusCode": 200,
  "Data": ...
}
```

- `Success`：布尔值，表示请求是否成功。
- `Code` / `Message`：错误码与描述，排查问题时使用。
- `Data`：各接口业务数据，类型因接口而异。

---

## CRUD 接口详解

### AddAuditTerms — 添加词库记录

向指定词典中添加一条审核词条。

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `Keyword` | string | 否 | 待审核关键词，如 `"龘"` |
| `SuggestWord` | string | 否 | 建议替换词，如 `"龘(dá)"` |
| `TermsDesc` | string | 否 | 审核依据说明 |
| `ExceptionWord` | array\<string\> | 否 | 例外语句列表（命中时跳过审核） |
| `TermsName` | string | 否 | 词典名称，不填默认 `Default` |

**返回值要点：**

> **注意**：返回中的 `Data`（boolean）字段已弃用。应使用 `DataV1.Id` 获取新创建记录的主键 ID，后续编辑和删除依赖此 ID。详见 [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md)。

### ListAuditTerms — 查询词库列表

支持分页查询，可按词典名称过滤。

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `NextToken` | string | 否 | 翻页 Token，首次查询不传 |
| `MaxResults` | integer | 否 | 每页最大记录数 |
| `TermsName` | string | 否 | 词典名称过滤，不填默认 `Default` |

**返回 `Data`** 为数组，每条记录包含 `Id`、`Keyword`、`SuggestWord`、`TermsDesc`、`ExceptionWord`、`TermsName`。同时返回 `TotalCount`（总数）、`NextToken`（下一页标记）。

### EditAuditTerms — 编辑词库记录

通过 `Id`（主键）定位记录，可更新 `Keyword`、`SuggestWord`、`TermsDesc`、`ExceptionWord` 字段。返回 `Data` 为 boolean，表示更新是否成功。

### DeleteAuditTerms — 删除词库记录

通过 `IdList`（long 数组）批量删除指定记录。返回 `Data` 为 boolean。

---

## 异步导入/导出任务

导入和导出采用**提交 + 轮询**的两步模式：

### 导入流程

1. **上传文件**：先通过通用接口 `GenerateUploadConfig` 获取上传配置，将词库文件上传至 OSS，得到 `FileKey`。
2. **提交任务**：调用 `SubmitImportTermsTask`，传入 `FileKey`（必填）和可选的 `TermsName`，返回 `TaskId`。
3. **轮询结果**：调用 `FetchImportTermsTask`，传入 `TaskId`，检查 `Data.Status`。

### 导出流程

1. **提交任务**：调用 `SubmitExportTermsTask`，可选传入 `TermsName`（不填默认导出 `Default` 词典），返回 `TaskId`。
2. **轮询结果**：调用 `FetchExportTermsTask`，传入 `TaskId`。当 `Status` 为 `SUCCESSED` 时，`Data.FileUrl` 即为导出文件的下载地址。

### 任务状态枚举

导入和导出共用以下状态值：

| Status | 含义 |
|--------|------|
| `PENDING` | 待执行 |
| `RUNNING` | 执行中 |
| `SUCCESSED` | 成功 |
| `SUSPENDED` | 暂停 |
| `FAILED` | 失败 |
| `CANCELLED` | 取消 |

> **注意**：`FetchImportTermsTask` 文档中 `TaskId` 参数的描述写为"文件 FileKey"，示例值也是 OSS 路径，这与实际语义不符。根据 `SubmitImportTermsTask` 的返回值，此处应传入提交任务后获得的 `TaskId`（如 `3f7045e099474ba28ceca1b4eb6d6e21`），而非 FileKey。开发时请以实际接口行为为准。

---

## 权限与调试

- 所有接口的资源类型均为**全部资源**（不支持资源级授权），无额外条件关键字或关联操作。
- RAM 策略示例：在 `Action` 中配置 `aimiaobi:AddAuditTerms`、`aimiaobi:ListAuditTerms` 等即可授予对应权限。
- 可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 中在线调试任意接口，自动生成 SDK 代码示例。
- 错误码统一查阅：[AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

---

## 开发注意事项

1. **词典隔离**：通过 `TermsName` 区分不同词典。未指定时所有操作默认作用于 `Default` 词典。导入/导出也支持按词典名称操作。
2. **ID 类型不一致**：`AddAuditTerms` 返回的 `DataV1.Id` 类型为 `long`，而 `EditAuditTerms` 接收的 `Id` 类型为 `string`，`DeleteAuditTerms` 的 `IdList` 元素类型为 `long`。开发时注意类型转换。
3. **变更记录**：`AddAuditTerms`、`ListAuditTerms`、`SubmitImportTermsTask`、`SubmitExportTermsTask` 在 2025-11-11 有入参或返回结构变更，集成前建议查看最新变更详情确认兼容性。
4. **导入文件格式**：文档未明确说明支持的词库文件格式，`FileKey` 示例为 `.docx`，实际使用时建议参考产品控制台导出文件的格式作为导入模板。

## 来源文档

- [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-thesaurus-management)
- [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-addauditterms)
- [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditterms)
- [EditAuditTerms - 编辑自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-editauditterms-ce093d7e95e2db64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editauditterms)
- [DeleteAuditTerms - 删除指定词库记录](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditterms-dcec0441ef3384b0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditterms)
- [FetchImportTermsTask - 获取导入词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimporttermstask-12ad325ce266ad04.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimporttermstask)
- [SubmitImportTermsTask - 提交导入词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitimporttermstask-a5e8e8627cfa2b43.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitimporttermstask)
- [FetchExportTermsTask - 获取导出词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexporttermstask-029fa7b5f8e826dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexporttermstask)
- [SubmitExportTermsTask - 提交导出词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitexporttermstask-ded711ad9a7779f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitexporttermstask)


