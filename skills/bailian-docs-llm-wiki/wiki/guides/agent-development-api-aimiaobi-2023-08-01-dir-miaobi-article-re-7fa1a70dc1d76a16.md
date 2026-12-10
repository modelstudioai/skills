# agent development api aimiaobi 2023 08 01 dir miaobi article re 7fa1a70dc1d76a16

本页面汇总百炼平台妙笔（AiMiaoBi）产品 `2023-08-01` 版本中**文章审校 - 词库管理**相关的 API 接口。该模块提供自定义审校词库的增删改查及批量导入导出能力，开发者可通过这些接口为文章审校流程配置专属的关键词规则、建议词和例外语句。所有接口均通过阿里云 OpenAPI 调用，需指定业务空间 ID（WorkspaceId）。

---

## 接口总览

根据 [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md)，词库管理共包含 8 个接口，分为三类：

| 类别 | 接口名称 | 说明 | RAM Action |
|------|---------|------|------------|
| **CRUD** | ListAuditTerms | 分页查询词库记录 | `aimiaobi:ListAuditTerms` (list) |
| | AddAuditTerms | 添加单条词库记录 | `aimiaobi:AddAuditTerms` (create) |
| | EditAuditTerms | 编辑已有词库记录 | `aimiaobi:EditAuditTerms` (update) |
| | DeleteAuditTerms | 按 ID 批量删除词库记录 | `aimiaobi:DeleteAuditTerms` (delete) |
| **导入** | SubmitImportTermsTask | 提交异步导入任务 | `aimiaobi:SubmitImportTermsTask` |
| | FetchImportTermsTask | 轮询导入任务状态 | `aimiaobi:FetchImportTermsTask` |
| **导出** | SubmitExportTermsTask | 提交异步导出任务 | `aimiaobi:SubmitExportTermsTask` |
| | FetchExportTermsTask | 轮询导出任务状态并获取下载链接 | `aimiaobi:FetchExportTermsTask` |

所有接口的资源类型均为"全部资源"，不支持资源级授权。

---

## 公共参数与返回结构

### 必填公共参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `WorkspaceId` | string | 百炼业务空间唯一标识，格式如 `llm-xx`。所有接口必填。 |

### 公共返回字段

每个接口响应均包含以下字段：

```json
{
  "RequestId": "F2F366D6-E9FE-1006-BB70-2C650896AAB5",
  "Success": true,
  "Code": "...",
  "Message": "...",
  "HttpStatusCode": 200,
  "Data": ...
}
```

- `Success`：布尔值，表示请求是否成功。
- `Code` / `Message`：错误码与描述，排查问题时参考[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

---

## CRUD 接口详解

### ListAuditTerms — 查询词库列表

详见 [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md)。

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| NextToken | string | 否 | 分页 Token，首次查询不传 |
| MaxResults | integer | 否 | 每页最大记录数 |
| TermsName | string | 否 | 词典名称，不填默认 `Default` |

**返回 Data 结构（数组）：** 每条记录包含 `Id`、`Keyword`（关键词）、`SuggestWord`（建议词）、`TermsDesc`（审核依据）、`ExceptionWord`（例外语句数组）、`TermsName`（词典名称）。外层还返回 `MaxResults`、`NextToken`、`TotalCount` 用于分页。

### AddAuditTerms — 添加词库记录

详见 [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md)。

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| Keyword | string | 否 | 待审校的关键词 |
| SuggestWord | string | 否 | 建议替换词 |
| TermsDesc | string | 否 | 审核依据说明 |
| ExceptionWord | array\<string\> | 否 | 例外语句列表，命中时跳过审校 |
| TermsName | string | 否 | 词典名称，默认 `Default` |

**返回值要点：**

> **注意**：返回中的 `Data`（boolean）字段已弃用，应使用 `DataV1.Id` 获取新创建记录的主键 ID。`DataV1.Id` 类型为 long。

### EditAuditTerms — 编辑词库记录

详见 [EditAuditTerms - 编辑自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-editauditterms-ce093d7e95e2db64.md)。

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| Id | string | 否 | 要编辑的记录主键 ID |
| Keyword | string | 否 | 更新后的关键词 |
| SuggestWord | string | 否 | 更新后的建议词 |
| TermsDesc | string | 否 | 更新后的审核依据 |
| ExceptionWord | array\<string\> | 否 | 更新后的例外语句 |

返回 `Data` 为 boolean，表示编辑是否成功。

> **注意**：EditAuditTerms 的请求参数中没有 `TermsName` 字段，而 AddAuditTerms 和 ListAuditTerms 均支持该字段。如需将记录迁移到其他词典，当前接口可能不支持直接修改词典归属，请以实际 API 行为为准。

### DeleteAuditTerms — 删除词库记录

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| IdList | array\<long\> | 否 | 要删除的记录 ID 列表，支持批量 |

返回 `Data` 为 boolean，表示删除是否成功。

---

## 批量导入导出

导入导出采用**异步任务模式**：先调用 Submit 接口提交任务获取 `TaskId`，再轮询 Fetch 接口查询任务状态。

### 导入流程

1. **上传文件**：通过通用接口 `GenerateUploadConfig` 获取上传配置，将词库文件上传至 OSS，得到 `FileKey`。
2. **提交任务**：调用 `SubmitImportTermsTask`，传入 `WorkspaceId`、`FileKey`（必填）和可选的 `TermsName`。返回 `Data.TaskId`。
3. **轮询结果**：调用 `FetchImportTermsTask`，传入 `WorkspaceId` 和 `TaskId`，检查 `Data.Status`。

> **注意**：FetchImportTermsTask 文档中 `TaskId` 参数的描述误写为"文件 FileKey"，示例值也是 OSS 路径。实际应传入 SubmitImportTermsTask 返回的任务 ID（如 `3f7045e099474ba28ceca1b4eb6d6e21`），而非 FileKey。这是文档错误，以实际语义为准。

### 导出流程

1. **提交任务**：调用 `SubmitExportTermsTask`，传入 `WorkspaceId` 和可选的 `TermsName`。返回 `Data.TaskId`。
2. **轮询结果**：调用 `FetchExportTermsTask`，传入 `WorkspaceId` 和 `TaskId`。任务成功后 `Data.FileUrl` 返回导出文件的下载地址。

### 任务状态枚举

导入和导出的 Fetch 接口共用以下状态值：

| Status 值 | 含义 |
|-----------|------|
| `PENDING` | 待执行 |
| `RUNNING` | 执行中 |
| `SUCCESSED` | 成功 |
| `SUSPENDED` | 暂停 |
| `FAILED` | 失败 |
| `CANCELLED` | 取消 |

> **注意**：成功状态的拼写为 `SUCCESSED`（非标准英语 `SUCCEEDED`），开发时请严格按此字符串匹配，避免拼写纠正导致逻辑错误。

---

## 使用方式

### OpenAPI Explorer 调试

所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 中在线调试，免去手动计算签名。调试成功后可自动生成各语言 SDK 代码示例。

### SDK 调用

产品代码为 `AiMiaoBi`，API 版本 `2023-08-01`。使用阿里云 SDK 时，endpoint 和签名方式遵循阿里云 OpenAPI 标准规范。

### 典型调用示例（添加词条）

```json
// 请求
{
  "WorkspaceId": "llm-xx",
  "Keyword": "龘",
  "SuggestWord": "龘(dá)",
  "TermsDesc": "龙行龘龘出自四库本《玉篇》...",
  "ExceptionWord": ["龙行龘龘"],
  "TermsName": "Default"
}

// 响应
{
  "RequestId": "F2F366D6-...",
  "Success": true,
  "HttpStatusCode": 200,
  "Data": true,
  "DataV1": {
    "Id": "562fe4163a59d7bcb44bfdde4e3d5046"
  }
}
```

---

## 限制与注意事项

1. **词典隔离**：通过 `TermsName` 区分不同词典，未指定时统一归入 `Default` 词典。查询、导入、导出均支持按词典名称筛选。
2. **分页机制**：ListAuditTerms 使用 `NextToken` + `MaxResults` 游标分页，非 offset 分页。首次请求不传 NextToken，后续从响应中获取。
3. **ID 类型不一致**：AddAuditTerms 返回的 `DataV1.Id` 为 long 类型（示例为十六进制字符串），EditAuditTerms 的 `Id` 入参为 string，DeleteAuditTerms 的 `IdList` 元素为 long。开发时注意类型转换。
4. **异步任务无回调**：导入导出任务仅支持轮询，无 Webhook 回调机制，建议设置合理的轮询间隔（如 2-5 秒）。
5. **变更历史**：多个接口在 2025-11-11 发生了入参或返回结构变更（ListAuditTerms、AddAuditTerms、SubmitImportTermsTask、SubmitExportTermsTask），集成时请确认使用最新版本的参数定义。

## 来源文档

- [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-thesaurus-management)
- [EditAuditTerms - 编辑自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-editauditterms-ce093d7e95e2db64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editauditterms)
- [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditterms)
- [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-addauditterms)
- [SubmitImportTermsTask - 提交导入词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitimporttermstask-a5e8e8627cfa2b43.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitimporttermstask)
- [DeleteAuditTerms - 删除指定词库记录](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditterms-dcec0441ef3384b0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditterms)
- [SubmitExportTermsTask - 提交导出词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitexporttermstask-ded711ad9a7779f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitexporttermstask)
- [FetchImportTermsTask - 获取导入词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimporttermstask-12ad325ce266ad04.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimporttermstask)
- [FetchExportTermsTask - 获取导出词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexporttermstask-029fa7b5f8e826dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexporttermstask)


