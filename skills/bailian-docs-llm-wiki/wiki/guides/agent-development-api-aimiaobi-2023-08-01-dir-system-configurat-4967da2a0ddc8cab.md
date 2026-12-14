# agent development api aimiaobi 2023 08 01 dir system configurat 4967da2a0ddc8cab

本文档汇总了百炼平台妙笔（AiMiaoBi）Agent 开发中关于“系统配置-干预配置”模块的 API 接口。该模块允许开发者通过编程方式管理问答与写作场景下的干预规则、全局回复及批量导入导出功能，以实现对模型输出内容的精确控制。所有接口均基于 `AiMiaoBi/2023-08-01` 版本，需配合有效的 `AgentKey` 进行调用。

## 核心功能概览

干预配置主要包含以下三类操作能力：
1. **干预项管理**：支持查询、列出、清除以及批量导入/导出具体的干预条目（如相似问、关键词、正则等）。
2. **干预规则管理**：定义干预生效的范围（命名空间）、时间策略及回复逻辑，支持规则的增删改查。
3. **全局回复配置**：设置当未命中具体干预项时的默认兜底回复内容。

详细的功能列表及子接口索引可参考 [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md)。

## 关键参数说明

### 通用必填参数
*   **AgentKey** (string): 业务空间唯一标识。这是所有干预配置接口的核心鉴权参数，用于定位具体的 Agent 实例。获取方式请参考官方文档中的 AccessKey/AppID/AgentKey 章节。

### 干预类型枚举 (InterveneType)
在创建或查询干预项时，需指定干预类型，不同接口对类型的定义略有差异，常见取值如下：
*   `0`: 相似问干预项目
*   `1`: 关键词表达式干预项
*   `2`: 正则表达式干预项
*   `3`: 关键词库干预项
*   `4`: URL 干预

> **注意**：在 [ListIntervenes - 列出干预项](../../raw/_short/api-aimiaobi-2023-08-01-listintervenes-aeda2abf29c49a64.md) 和 [InsertInterveneRule - 插入干预规则](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md) 中，部分旧版文档可能将 `InterveneType` 同时用于表示“干预匹配类型”和“规则生效类型”（如永久/按时间），请根据具体接口的字段描述仔细区分，避免混淆。

### 命名空间 (Namespace)
干预作用的业务维度，常用值包括：
*   `namespace_qa_query`: 问答输入干预
*   `namespace_qa_result`: 问答结果干预
*   `namespace_writing_query`: 写作输入干预
*   `namespace_writing_result`: 写作结果干预
*   `namespace_writing_image`: 智能配图（仅在部分规则详情接口中出现）

## 使用方式与典型流程

### 1. 批量导入干预项
对于大量干预数据，建议使用文件导入功能。首先获取模板地址，然后上传文件。
*   **获取模板**: 调用 `GetInterveneTemplateFileUrl` 获取 Excel 模板下载地址。
*   **执行导入**: 
    *   **同步导入**: 调用 `ImportInterveneFile`，适用于小批量数据，直接返回成功/失败状态。
    *   **异步导入**: 调用 `ImportInterveneFileAsync`，适用于大批量数据，返回 `TaskId`。随后需轮询 `GetInterveneImportTaskInfo` 或 `ListInterveneImportTasks` 查看任务进度（Status: 0-结束, 1-进行中, 2-错误, 3-超时）。

### 2. 配置干预规则
规则定义了干预项如何生效。
*   **创建规则**: 调用 `InsertInterveneRule`。需配置 `AnswerConfig`（答案类型：统一回复/定向回复）和 `EffectConfig`（生效时间：永久/时间段）。
*   **查询规则**: 使用 `ListInterveneRules` 获取规则列表，或使用 `GetInterveneRuleDetail` 获取特定 `RuleId` 的详细配置。
*   **删除规则**: 调用 `DeleteInterveneRule` 并传入 `RuleId`。

### 3. 设置全局回复
当用户提问未命中任何干预项时，触发全局回复。
*   **设置**: 调用 `InsertInterveneGlobalReply`，传入 `ReplyMessagList`，其中包含 `Message`（回复内容）和 `ReplyType`（对应上述 Namespace）。
*   **查询**: 调用 `GetInterveneGlobalReply` 获取当前配置的全局回复内容。

## 限制与注意事项

1.  **权限要求**: 所有接口均需 RAM 用户具备对应的 `aimiaobi:*` 权限点（如 `aimiaobi:ListIntervenes`, `aimiaobi:InsertInterveneRule` 等）。资源类型通常为“全部资源”。
2.  **分页处理**: 列表类接口（如 `ListIntervenes`, `ListInterveneRules`）均支持 `PageIndex` 和 `PageSize` 参数。建议在生产环境中合理设置分页大小，避免单次请求数据过大导致超时。
3.  **数据一致性**: 
    *   `ClearIntervenes` 会清除指定 AgentKey 下的**所有**干预项，操作不可逆，请务必谨慎调用。
    *   修改干预规则后，可能需要一定时间才能在全链路生效，建议在测试环境验证后再上线。
4.  **文件格式**: 导入文件通常支持 `.xls` 或 `.xlsx` 格式，具体列结构请以 `GetInterveneTemplateFileUrl` 下载的模板为准。
5.  **错误码**: 若接口返回 `Success: false`，请检查 `Code` 和 `Message` 字段。常见错误包括 AgentKey 无效、权限不足或参数格式错误。详细错误码请查阅阿里云 OpenAPI 错误中心。

## 来源文档

- [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-intervention-configuration)
- [ListInterveneCnt - 获得所有干预项的数量](../../raw/_short/api-aimiaobi-2023-08-01-listintervenecnt-2d93b76026d1ed5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenecnt)
- [ListIntervenes - 列出干预项](../../raw/_short/api-aimiaobi-2023-08-01-listintervenes-aeda2abf29c49a64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenes)
- [ImportInterveneFile - 同步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefile-a4d65125f35c2f6b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-importintervenefile)
- [InsertInterveneGlobalReply - 插入干预全局回复项](../../raw/_short/api-aimiaobi-2023-08-01-insertinterveneglobalrep-298cfcee20646204.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-insertinterveneglobalreply)
- [GetInterveneTemplateFileUrl - 获得干预导入模版文件地址](../../raw/_short/api-aimiaobi-2023-08-01-getintervenetemplatefile-fe147f4cb14c0790.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getintervenetemplatefileurl)
- [ImportInterveneFileAsync - 异步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefileasync-34c43150e55a6512.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-importintervenefileasync)
- [ClearIntervenes - 清除所有干预项](../../raw/_short/api-aimiaobi-2023-08-01-clearintervenes-aa9df2177225ab48.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-clearintervenes)
- [GetInterveneGlobalReply - 获得干预全局回复内容](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneglobalreply-cea7cb5dcdfaf5ab.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneglobalreply)
- [ListInterveneRules - 列出干预规则](../../raw/_short/api-aimiaobi-2023-08-01-listintervenerules-b783831749be3506.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenerules)
- [ListInterveneImportTasks - 列出干预项导入任务](../../raw/_short/api-aimiaobi-2023-08-01-listinterveneimporttasks-e3b269367d9de10e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listinterveneimporttasks)
- [GetInterveneRuleDetail - 获得干预规则的详情](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneruledetail-2a38c8e60d5f6b9b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneruledetail)
- [InsertInterveneRule - 插入干预规则](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-insertintervenerule)
- [DeleteInterveneRule - 删除干预规则](../../raw/_short/api-aimiaobi-2023-08-01-deleteintervenerule-85d7c16bea7a6615.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteintervenerule)
- [ExportIntervenes - 导出干预项内容](../../raw/_short/api-aimiaobi-2023-08-01-exportintervenes-665adb0369561931.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportintervenes)
- [GetInterveneImportTaskInfo - 获得干预项目导入任务信息](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneimporttaskin-3a75bb78582f514b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneimporttaskinfo)


