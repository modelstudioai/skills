# agent development api aimiaobi 2023 08 01 dir system configurat 4967da2a0ddc8cab

本文档汇总了百炼平台“全妙”解决方案中，针对 Agent 开发场景的系统配置与干预管理 API。开发者可通过这些接口对问答、写作等场景的输入输出进行精细化控制，包括批量导入/导出干预项、配置全局回复策略以及管理复杂的干预规则。

## 核心功能概览

该模块主要提供以下三类能力：
1. **干预项数据管理**：支持同步/异步导入 Excel 文件、列出、清除及导出干预项。
2. **全局回复配置**：设置当未命中特定干预规则时的默认回复内容。
3. **干预规则引擎**：创建、查询、删除基于关键词、正则或相似问的复杂干预规则，并支持按时间生效。

所有接口均需传入 `AgentKey`（业务空间唯一标识）作为必填参数。

## 关键参数与枚举值

### 干预类型 (InterveneType)
在 [ListIntervenes - 列出干预项](../../raw/_short/api-aimiaobi-2023-08-01-listintervenes-aeda2abf29c49a64.md) 和 [InsertInterveneRule - 插入干预规则](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md) 中定义，用于区分不同的匹配逻辑：
*   `0`: 相似问干预项目
*   `1`: 关键词表达式干预项
*   `2`: 正则表达式干预项
*   `3`: 关键词库干预项
*   `4`: URL 干预

> **注意**：不同文档中对 `InterveneType` 的描述略有差异，例如在规则详情中可能仅展示部分类型，建议以实际调用返回为准。

### 命名空间 (Namespace)
用于指定干预生效的场景范围，常见枚举值包括：
*   `namespace_qa_query`: 问答输入干预
*   `namespace_qa_result`: 问答结果干预
*   `namespace_writing_query`: 写作输入干预
*   `namespace_writing_result`: 写作结果干预
*   `namespace_writing_image`: 智能配图（仅在部分规则接口中出现）

### 答案类型 (AnswerType)
在 [ListInterveneRules - 列出干预规则](../../raw/_short/api-aimiaobi-2023-08-01-listintervenerules-b783831749be3506.md) 中定义：
*   `0`: 统一回复
*   `1`: 定向回复

## 使用方式

### 1. 批量导入干预项
对于大量静态干预数据，推荐使用文件导入方式。
*   **获取模板**：调用 [GetInterveneTemplateFileUrl - 获得干预导入模版文件地址](../../raw/_short/api-aimiaobi-2023-08-01-getintervenetemplatefile-fe147f4cb14c0790.md) 获取标准 Excel 模板下载地址。
*   **执行导入**：
    *   **同步导入**：使用 `ImportInterveneFile`，适用于小批量数据，直接返回成功/失败 ID 列表。
    *   **异步导入**：使用 `ImportInterveneFileAsync`，适用于大批量数据，返回 `TaskId`。需后续通过 `ListInterveneImportTasks` 或 `GetInterveneImportTaskInfo` 轮询任务状态（状态码：0-结束, 1-进行中, 2-错误, 3-超时）。

### 2. 配置全局回复
当用户提问未命中任何具体干预规则时，系统会返回全局配置的默认回复。
*   **设置**：调用 `InsertInterveneGlobalReply`，传入 `ReplyMessagList` 数组，每个元素包含 `Message`（回复内容）和 `ReplyType`（对应上述 Namespace）。
*   **查询**：调用 `GetInterveneGlobalReply` 获取当前配置的全局回复列表。

### 3. 管理干预规则
规则比简单的干预项更灵活，支持组合条件和时效性。
*   **创建/更新**：调用 `InsertInterveneRule`。需在 `InterveneRuleConfig` 中详细定义 `AnswerConfig`（回复内容）、`EffectConfig`（生效时间，支持永久或时间段）以及 `InterveneConfigList`（具体的匹配条件，如 Query 和 InterveneType）。
*   **查询详情**：使用 `GetInterveneRuleDetail` 根据 `RuleId` 获取完整规则结构。
*   **删除**：使用 `DeleteInterveneRule` 移除指定规则。

### 4. 数据维护
*   **统计数量**：调用 `ListInterveneCnt` 获取各分类下的干预项总数，便于监控数据规模。
*   **清空数据**：调用 `ClearIntervenes` 可一次性清除当前 AgentKey 下的所有干预项（慎用，不可逆）。
*   **导出数据**：调用 `ExportIntervenes` 生成包含所有干预内容的 Excel 文件下载链接。

## 限制与注意事项

1.  **权限要求**：所有接口均需在 RAM 策略中授予对应的 `aimiaobi:*` 操作权限（如 `aimiaobi:ListIntervenes`, `aimiaobi:InsertInterveneRule` 等）。
2.  **分页处理**：列表类接口（如 `ListIntervenes`, `ListInterveneRules`）均支持 `PageIndex` 和 `PageSize` 参数，默认页大小通常为 10 或 20，处理大数据集时务必遍历所有页面。
3.  **ID 类型一致性**：注意 `RuleId` 在不同接口中可能被定义为 `long` 或 `string`，示例中甚至出现数字字符串混合的情况，建议在代码层做兼容处理。
4.  **异步任务轮询**：使用异步导入后，必须轮询任务状态直到 `Status` 为 `0` (结束) 或 `2` (错误)，否则无法确认数据是否真正生效。

## 来源文档

- [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-intervention-configuration)
- [ListIntervenes - 列出干预项](../../raw/_short/api-aimiaobi-2023-08-01-listintervenes-aeda2abf29c49a64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenes)
- [ListInterveneCnt - 获得所有干预项的数量](../../raw/_short/api-aimiaobi-2023-08-01-listintervenecnt-2d93b76026d1ed5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenecnt)
- [ImportInterveneFile - 同步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefile-a4d65125f35c2f6b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-importintervenefile)
- [InsertInterveneGlobalReply - 插入干预全局回复项](../../raw/_short/api-aimiaobi-2023-08-01-insertinterveneglobalrep-298cfcee20646204.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-insertinterveneglobalreply)
- [ImportInterveneFileAsync - 异步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefileasync-34c43150e55a6512.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-importintervenefileasync)
- [GetInterveneTemplateFileUrl - 获得干预导入模版文件地址](../../raw/_short/api-aimiaobi-2023-08-01-getintervenetemplatefile-fe147f4cb14c0790.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getintervenetemplatefileurl)
- [ClearIntervenes - 清除所有干预项](../../raw/_short/api-aimiaobi-2023-08-01-clearintervenes-aa9df2177225ab48.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-clearintervenes)
- [GetInterveneGlobalReply - 获得干预全局回复内容](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneglobalreply-cea7cb5dcdfaf5ab.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneglobalreply)
- [ListInterveneRules - 列出干预规则](../../raw/_short/api-aimiaobi-2023-08-01-listintervenerules-b783831749be3506.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenerules)
- [ListInterveneImportTasks - 列出干预项导入任务](../../raw/_short/api-aimiaobi-2023-08-01-listinterveneimporttasks-e3b269367d9de10e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listinterveneimporttasks)
- [InsertInterveneRule - 插入干预规则](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-insertintervenerule)
- [GetInterveneRuleDetail - 获得干预规则的详情](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneruledetail-2a38c8e60d5f6b9b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneruledetail)
- [DeleteInterveneRule - 删除干预规则](../../raw/_short/api-aimiaobi-2023-08-01-deleteintervenerule-85d7c16bea7a6615.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteintervenerule)
- [ExportIntervenes - 导出干预项内容](../../raw/_short/api-aimiaobi-2023-08-01-exportintervenes-665adb0369561931.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportintervenes)
- [GetInterveneImportTaskInfo - 获得干预项目导入任务信息](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneimporttaskin-3a75bb78582f514b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneimporttaskinfo)


