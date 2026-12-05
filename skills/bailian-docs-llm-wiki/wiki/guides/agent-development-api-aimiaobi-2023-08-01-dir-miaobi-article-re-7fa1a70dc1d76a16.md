# agent development api aimiaobi 2023 08 01 dir miaobi article re 7fa1a70dc1d76a16

本页面汇总 AiMiaoBi（妙笔）`2023-08-01` 版本中「文章审校 - 词库管理」目录下的全部 API，用于对自定义审核词库进行增删改查以及批量导入导出。词库记录由关键词、建议词、审核依据和例外语句组成，供文章审校能力在检测文本时命中并给出修改建议。所有接口均以 `WorkspaceId`（百炼业务空间 ID）作为必填参数，可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 接口总览

完整目录见 [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md)，共 8 个接口，分为两类：

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| ListAuditTerms | 分页获取词库记录 | `aimiaobi:ListAuditTerms` | list |
| AddAuditTerms | 添加单条词库记录 | `aimiaobi:AddAuditTerms` | create |
| EditAuditTerms | 编辑指定记录 | `aimiaobi:EditAuditTerms` | update |
| DeleteAuditTerms | 按 ID 列表批量删除 | `aimiaobi:DeleteAuditTerms` | delete |
| SubmitImportTermsTask | 提交导入任务 | `aimiaobi:SubmitImportTermsTask` | none |
| FetchImportTermsTask | 查询导入任务状态 | `aimiaobi:FetchImportTermsTask` | none |
| SubmitExportTermsTask | 提交导出任务 | `aimiaobi:SubmitExportTermsTask` | none |
| FetchExportTermsTask | 查询导出任务状态与文件地址 | `aimiaobi:FetchExportTermsTask` | none |

> **注意**：四个异步任务接口的授权信息中访问级别标注为 `none`，但资源类型仍为「全部资源」。这类接口不支持资源级授权，配置 RAM 策略时需按 Action 粒度授权，不要依赖资源条件收敛权限。

## 数据模型与关键参数

### 词库记录字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `Id` | string / long | 记录主键 ID |
| `Keyword` | string | 关键词，即需要被审校命中的词，如 `龘` |
| `SuggestWord` | string | 建议词，命中后给出的替换/提示文本，如 `龘(dá)` |
| `TermsDesc` | string | 审核依据，说明该词条的来源或判定理由 |
| `ExceptionWord` | array\<string\> | 例外语句，命中这些上下文时不触发审校 |
| `TermsName` | string | 词典名称，不填默认为 `Default` |

`TermsName` 是词库的逻辑分组维度：Add / List / SubmitImport / SubmitExport 均支持该参数，可用于维护多套独立词库。

### 公共请求参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，形如 `llm-xx`。
- 分页参数仅 ListAuditTerms 支持：`NextToken`（下一页 Token）、`MaxResults`（单页最大记录数）。返回体中同时给出 `NextToken`、`MaxResults`、`TotalCount`，采用游标翻页而非页码翻页。

### 公共返回结构

所有接口返回统一信封：`RequestId`、`Success`（boolean）、`Code`、`Message`、`HttpStatusCode`，业务数据放在 `Data` 中。判断成功应以 `Success` 为准，`Code` 的示例值 `DataNotExists` 只是文档占位示例，不代表正常返回时的实际取值。

## 使用方式

### 1. 单条记录的增删改查

**新增**：调用 [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md)，传入 `Keyword`、`SuggestWord`、`TermsDesc`、`ExceptionWord`、`TermsName`。

> **注意**：该接口的 `Data`（boolean）字段已标记为**弃用**，请改用 `DataV1.Id` 获取新建记录的主键 ID，后续编辑/删除都依赖这个 ID。另外文档中 `DataV1.Id` 声明类型为 `long`，但示例值给的是 32 位十六进制字符串 `562fe4163a59d7bcb44bfdde4e3d5046`，而 JSON 示例里又是 `0`。集成时建议按字符串接收并做兼容处理，不要强转为整型。

**查询**：调用 [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md)，按 `TermsName` 过滤词典，用 `NextToken` 循环拉取直到返回的 `NextToken` 为空。

**编辑**：调用 EditAuditTerms，通过 `Id` 定位记录，其余字段按需覆盖。

**删除**：调用 DeleteAuditTerms，传 `IdList`（long 数组）批量删除，返回 `Data` 为 boolean。

> **注意**：ID 类型在各接口间不一致——Add 返回 `DataV1.Id` 为 long、List 返回 `Id` 为 string（示例 `1`）、Edit 入参 `Id` 为 string（示例 `20103`）、Delete 入参 `IdList` 元素为 long（示例 `4463`）。跨接口传递 ID 时统一以字符串保存、按目标接口要求转换，避免精度丢失。此外 DeleteAuditTerms 的参数描述写的是「用户登录的规则 id 列表」，属于文案复用错误，实际含义是词库记录 ID。

### 2. 批量导入

流程为「上传文件 → 提交任务 → 轮询结果」：

1. 通过通用接口 `GenerateUploadConfig`（文件上传下载）上传词库文件，得到 `FileKey`，形如 `oss://default/oss-bucket-name/aimiaobi/2021/07/01/1625126400000/1.docx`。
2. 调用 [SubmitImportTermsTask - 提交导入词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitimporttermstask-a5e8e8627cfa2b43.md)，必填 `WorkspaceId` + `FileKey`，可选 `TermsName` 指定目标词典；返回 `Data.TaskId`。
3. 用 `TaskId` 轮询 FetchImportTermsTask，读取 `Data.Status`。

> **注意**：FetchImportTermsTask 文档中 `TaskId` 参数的「描述」和「示例值」被误写为 FileKey 及其 OSS 路径。实际应传入 SubmitImportTermsTask 返回的任务 ID（如 `3f7045e099474ba28ceca1b4eb6d6e21`），而不是文件路径。

### 3. 批量导出

1. 调用 SubmitExportTermsTask，仅需 `WorkspaceId`，可选 `TermsName`（默认 `Default`），返回 `Data.TaskId`。
2. 用 `TaskId` 轮询 FetchExportTermsTask，成功后从 `Data.FileUrl` 下载导出文件。

> **注意**：FetchExportTermsTask 中 `FileUrl` 的描述被误写为「任务 ID」，且示例值 `https//xxxx` 缺少协议冒号。该字段实际是导出文件的下载地址，请以线上真实返回为准。

### 4. 任务状态机

导入与导出任务共用同一套状态枚举：

| Status | 含义 | 建议处理 |
| --- | --- | --- |
| `PENDING` | 待执行 | 继续轮询 |
| `RUNNING` | 执行中 | 继续轮询 |
| `SUCCESSED` | 成功 | 导入结束；导出可取 `FileUrl` |
| `SUSPENDED` | 暂停 | 继续轮询或人工介入 |
| `FAILED` | 失败 | 终止并排查文件格式/内容 |
| `CANCELLED` | 取消 | 终止 |

注意成功态拼写为 `SUCCESSED`（非 `SUCCESS`/`SUCCEEDED`），做字符串匹配时不要写错。文档未给出轮询间隔与任务超时时长，建议采用指数退避并设置客户端侧超时上限。

## 限制与注意事项

- **词库隔离**：所有操作都以 `WorkspaceId` 为边界，不同业务空间的词库互不可见；`TermsName` 进一步在空间内分组，缺省一律落到 `Default`。
- **参数必填性偏松**：Add / Edit 中除 `WorkspaceId` 外的字段在文档中均标为「否」，但语义上新增至少需要 `Keyword`、编辑必须提供 `Id`，否则无法定位或产生有效记录。不要依赖服务端的宽松校验，客户端应自行做必填约束。
- **Edit 无 TermsName**：EditAuditTerms 的入参不含 `TermsName`，无法通过编辑把记录迁移到另一个词典；如需换词典，需删除后重新添加或走导入流程。
- **导入文件来源受限**：`FileKey` 必须由 `GenerateUploadConfig` 生成，不能直接传任意外部 URL 或本地路径。
- **变更记录**：ListAuditTerms、AddAuditTerms、SubmitImportTermsTask、SubmitExportTermsTask 均在 **2025-11-11** 发生过入参或返回结构变更（List 同时变更了返回结构）。使用旧版 SDK 的项目应升级依赖并回归验证，尤其是 Add 的 `DataV1` 与 List 的分页字段。
- **错误码**：各接口共用 AiMiaoBi `2023-08-01` 的错误中心，排查时结合 `RequestId` 与 `Code` 定位。

## 来源文档

- [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditterms)
- [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-thesaurus-management)
- [EditAuditTerms - 编辑自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-editauditterms-ce093d7e95e2db64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editauditterms)
- [DeleteAuditTerms - 删除指定词库记录](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditterms-dcec0441ef3384b0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditterms)
- [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-addauditterms)
- [SubmitImportTermsTask - 提交导入词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitimporttermstask-a5e8e8627cfa2b43.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitimporttermstask)
- [SubmitExportTermsTask - 提交导出词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitexporttermstask-ded711ad9a7779f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitexporttermstask)
- [FetchImportTermsTask - 获取导入词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimporttermstask-12ad325ce266ad04.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimporttermstask)
- [FetchExportTermsTask - 获取导出词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexporttermstask-029fa7b5f8e826dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexporttermstask)


