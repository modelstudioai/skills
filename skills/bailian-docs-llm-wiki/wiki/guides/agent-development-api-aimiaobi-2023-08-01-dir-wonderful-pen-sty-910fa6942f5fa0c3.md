# agent development api aimiaobi 2023 08 01 dir wonderful pen sty 910fa6942f5fa0c3

本页面汇总百炼平台 AiMiaoBi（全妙）`2023-08-01` 版本下「妙笔 - 文体仿写」目录的 API，覆盖文体特征分析、自定义文体的保存/查询/删除，以及系统写作文体列表获取。开发者可通过这组接口实现"上传参考文本 → 分析文体特征 → 保存为自定义文体 → 在写作中复用"的完整链路。所有接口均支持 OpenAPI Explorer 在线调试并自动生成 SDK 示例。

## 接口总览

根据 [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md) 目录文档，该分组共包含 6 个接口：

| 接口 | 功能 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| RunStyleFeatureAnalysis | 对输入内容做文体特点分析（流式输出） | `aimiaobi:RunStyleFeatureAnalysis` | get |
| SaveStyleLearningResult | 保存文体学习结果为自定义文体 | `aimiaobi:SaveStyleLearningResult` | create |
| GetStyleLearningResult | 按 ID 获取单条文体学习结果详情 | `aimiaobi:GetStyleLearningResult` | get |
| ListStyleLearningResult | 分页获取文体学习结果列表 | `aimiaobi:ListStyleLearningResult` | list |
| DeleteStyleLearningResult | 删除指定自定义文体 | `aimiaobi:DeleteStyleLearningResult` | delete |
| ListWritingStyles | 按场景获取系统写作文体列表 | `aimiaobi:ListWritingStyles` | list |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字和关联操作。RAM 策略中直接在 `Action` 元素填写上表中的操作名即可。

## 典型调用流程

1. **分析**：调用 `RunStyleFeatureAnalysis`，传入参考文本或素材库 ID，获得 AIGC 生成的文体特征描述（SSE 流式返回）。
2. **修订与保存**：用户可人工修订分析结果，然后调用 `SaveStyleLearningResult`，将 `AigcResult` / `RewriteResult` 连同 `TaskId` 一起保存为命名文体。
3. **管理与复用**：通过 `ListStyleLearningResult` / `GetStyleLearningResult` 查询已保存文体，`DeleteStyleLearningResult` 删除；通过 `ListWritingStyles` 获取系统内置文体及其模板定义用于写作。

## 关键参数说明

### RunStyleFeatureAnalysis（文体特征分析）

请求语法：`POST /quanmiao/aimiaobi/runStyleFeatureAnalysis`。详见 [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md)。

请求参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间 ID，如 `llm-2setzb9x4ewsd` |
| Contents | array\<string\> | 否 | 自定义参考文本集合 |
| MaterialIds | array\<integer\> | 否 | 素材库 ID 集合 |

返回为流式结构：`Header` 中包含 `Event`（如 `result-generated`）、`SessionId`、`TaskId`、`TraceId`；`Payload.Output.Text` 为生成内容；`Payload.Usage` 提供 `InputTokens` / `OutputTokens` / `TotalTokens` 用量；`End=true` 表示输出完成。**此处的 `TaskId` 需保留，后续保存文体时作为关联标识传入。**

### SaveStyleLearningResult（保存自定义文体）

详见 [SaveStyleLearningResult - 保存文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 否 | 业务空间唯一标识，如 `xxxxx_p_efm` |
| TaskId | string | 否 | 与分析接口 SSE 返回的 TaskId 保持一致 |
| StyleName | string | 否 | 保存后的文体名称 |
| AigcResult | string | 否 | AIGC 生成的分析内容 |
| RewriteResult | string | 否 | 用户修订后内容 |
| CustomTextIdList | array\<long\> | 否 | 自定义文本素材 ID 集合 |
| MaterialIdList | array\<long\> | 否 | 素材库 ID 集合 |

返回 `Data`（boolean）表示保存是否成功。

> **注意**：该接口文档中所有参数均标注为"非必填"，但实际使用中 `AgentKey`、`TaskId` 及分析结果是建立文体记录的必要信息，建议始终传入；错误码表提示 403 时"请检查 workspaceId 的赋值"，而请求参数中并无 `WorkspaceId` 字段，疑为文档沿用模板未更新，鉴权排查时应以 `AgentKey` 为准。

### GetStyleLearningResult / DeleteStyleLearningResult

两者请求参数一致且均为必填：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| AgentKey | string | 业务空间唯一标识 |
| Id | long | 文体学习记录 ID |

`GetStyleLearningResult` 返回完整的文体记录，包括 `AigcResult`、`RewriteResult`、`StyleName`、`TaskId`，以及关联素材详情 `MaterialInfoList`（含 `DocType`：pdf/word/url/image、`TextContent`、`Url`/`PublicUrl`/`ExternalUrl`、`ShareAttr` 共享位标记等）和自定义文本 `ContentList`。`DeleteStyleLearningResult` 返回 `Data`（boolean）表示删除结果。

> **注意**：[GetStyleLearningResult - 获取文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-getstylelearningresult-5360d3dde2c4474f.md) 中返回字段 `StyleName` 的描述误写为"用户修订后内容"，实际语义应为文体风格名称（与 ListStyleLearningResult 中的定义一致）。

### ListStyleLearningResult（分页列表）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识 |
| Current | integer | 否 | 当前页码 |
| Size | integer | 否 | 每页条数，默认 10 |

返回 `Data` 数组，每项含 `Id`、`TaskId`、`StyleName`、`AigcResult`、`RewriteResult`，外层带 `Current` / `Size` / `Total` 分页信息。采用**页码式分页**。

### ListWritingStyles（系统文体列表）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间 ID |
| Scene | string | 是 | 写作场景：`market`（营销）、`government`（法定公文）、`custom`（自定义）、`media`（传媒）、`office`（事务公文） |
| MaxResults | integer | 否 | 最大返回条数 |
| NextToken | string | 否 | 翻页 Token |

返回文体对象包含 `StyleKey`（唯一标识）、`StyleName`、`StyleDescription`、`DistributeWriting`（是否支持分步骤写作）、`TemplateDefine` / `DistributeStepTemplateDefine`（模板字段定义，含字段类型、长度限制、枚举、级联字段、UI Style 等）。采用 **Token 式分页**（`NextToken` + `MaxResults` + `TotalCount`）。

> **注意**：同一分组内业务空间标识不统一——`RunStyleFeatureAnalysis` 和 `ListWritingStyles` 使用 `WorkspaceId`（形如 `llm-xxxxx`），其余四个接口使用 `AgentKey`（形如 `xxxxx_p_efm`）。二者取值来源不同，集成时需分别获取，不可混用。此外两类列表接口分页机制不同（页码 vs Token），封装通用分页逻辑时需注意区分。

## 使用方式

- **在线调试**：所有接口均可在 OpenAPI Explorer 直接运行，免去手动计算签名，成功后可自动生成各语言 SDK 代码示例。
- **前端嵌入**：全妙产品支持 iframe 嵌入集成，具体参见客户对接_全妙公有云 iframe 定制方案文档。
- **流式处理**：`RunStyleFeatureAnalysis` 为 SSE 流式接口，客户端需按事件（`Event`）逐段消费 `Payload.Output.Text`，直到 `End=true`；同时记录 `Header.TaskId` 供保存环节使用。

## 限制与注意事项

- **权限**：需在 RAM 策略中授予对应 `aimiaobi:*` Action；所有操作仅支持全部资源级别授权。返回 403 `NoPermission` 时优先检查业务空间标识（WorkspaceId / AgentKey）是否正确。
- **状态码语义**：多数接口成功示例中 `Code` 为 `NoData`、`Message` 为 `success`，判断成功应以 `Success` 字段为准，不要依赖 `Code` 字符串。
- **类型不一致**：`ListWritingStyles` 返回参数表中 `Success` 标注为 string，但示例 JSON 中为 boolean，解析时建议做兼容处理。
- **素材 URL 时效**：`MaterialInfoList` 中 `Url` 为内部长期存储地址（到期删除），`PublicUrl` 为临时公开地址，`ExternalUrl` 仅作记录，不应假定永久可访问。
- **错误码与变更历史**：完整错误码见 AiMiaoBi 2023-08-01 错误中心；各接口变更记录见对应 API 的变更详情页。

## 来源文档

- [ListStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-liststylelearningresult-6c5e1f83a5872222.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-liststylelearningresult)
- [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-style-imitation-writing)
- [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstylefeatureanalysis)
- [SaveStyleLearningResult - 保存文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savestylelearningresult)
- [GetStyleLearningResult - 获取文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-getstylelearningresult-5360d3dde2c4474f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getstylelearningresult)
- [ListWritingStyles - 获取写作文体列表](../../raw/_short/api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listwritingstyles)
- [DeleteStyleLearningResult - 删除自定义文体](../../raw/_short/api-aimiaobi-2023-08-01-deletestylelearningresul-6b84f0160aafcb9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletestylelearningresult)


