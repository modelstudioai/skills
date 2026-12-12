# agent development api aimiaobi 2023 08 01 dir wonderful pen sty 910fa6942f5fa0c3

本页汇总百炼「妙笔（AiMiaoBi）2023-08-01」版本下 **文体仿写（Style Imitation Writing）** 目录的 6 个 OpenAPI 接口，覆盖从内容特点分析、文体学习结果保存到查询与删除的完整链路。接口目录见 [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md)。所有接口均可在 OpenAPI Explorer 中直接调试并生成 SDK 示例，全妙产品同时支持 iframe 嵌入方式对接。

## 接口清单

| 接口 | 作用 | RAM Action / 访问级别 | 必填参数 |
| --- | --- | --- | --- |
| RunStyleFeatureAnalysis | 对自定义文本或素材做内容特点（文体特征）分析，流式返回 | `aimiaobi:RunStyleFeatureAnalysis` / get | `WorkspaceId` |
| SaveStyleLearningResult | 将分析结果保存为自定义文体 | `aimiaobi:SaveStyleLearningResult` / create | 无（文档标注全部可选） |
| ListStyleLearningResult | 分页获取文体学习分析结果列表 | `aimiaobi:ListStyleLearningResult` / list | `AgentKey` |
| GetStyleLearningResult | 获取单条文体学习分析结果详情（含素材/自定义文本） | `aimiaobi:GetStyleLearningResult` / get | `AgentKey`、`Id` |
| DeleteStyleLearningResult | 删除指定自定义文体 | `aimiaobi:DeleteStyleLearningResult` / delete | `AgentKey`、`Id` |
| ListWritingStyles | 按写作场景获取系统内置写作文体列表及模板定义 | `aimiaobi:ListWritingStyles` / list | `WorkspaceId`、`Scene` |

所有接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，无条件关键字与关联操作。

## 关键参数

### 业务空间标识

- `AgentKey`：业务空间唯一标识，示例 `xxxxx_p_efm`，用于文体学习结果的增删查（List / Get / Delete / Save）。
- `WorkspaceId`：百炼业务空间 ID，示例 `llm-2setzb9x4ewsd`，用于 [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md) 与 [ListWritingStyles - 获取写作文体列表](../../raw/_short/api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md)。

> **注意**：同一目录内两套空间标识混用——分析类接口用 `WorkspaceId`，学习结果 CRUD 类接口用 `AgentKey`。二者取值格式不同（`llm-xxx` vs `xxxxx_p_efm`），不可互换填入；调用前请按接口文档确认参数名。此外 SaveStyleLearningResult / RunStyleFeatureAnalysis 的 403 `NoPermission` 错误描述均为「请检查 workspaceId 的赋值」，即使前者请求参数中只有 `AgentKey`。

### 分析输入（RunStyleFeatureAnalysis）

- `Contents`：`array<string>`，自定义内容文本集合，可选。
- `MaterialIds`：`array<integer>`，素材库 ID 集合，可选。
- 两者均为可选，实际调用应至少提供其中一种作为分析语料。

### 保存参数（SaveStyleLearningResult）

- `TaskId`：必须与 SSE 流式接口返回的 `TaskId` 保持一致，用于关联分析任务。
- `AigcResult`：模型生成的文体分析内容；`RewriteResult`：用户修订后的内容。
- `StyleName`：保存后的文体名称（如「学习报告」）。
- `CustomTextIdList` / `MaterialIdList`：`array<long>`，参与学习的自定义文本与素材 ID。

### 分页参数

- ListStyleLearningResult：`Current`（页码）、`Size`（每页条数，默认 10），返回 `Total`。
- ListWritingStyles：`MaxResults`（最大结果数）、`NextToken`（翻页令牌），返回 `TotalCount`、`NextToken`。

> **注意**：两个列表接口采用不同的分页范式（页码分页 vs Token 分页），封装通用分页逻辑时需分别处理。

### 写作场景枚举（ListWritingStyles.Scene，必填）

| 取值 | 含义 |
| --- | --- |
| `market` | 营销写作 |
| `government` | 法定公文 |
| `custom` | 自定义写作 |
| `media` | 传媒类 |
| `office` | 事务公文 |

## 使用方式

典型集成流程：

1. **分析**：调用 `RunStyleFeatureAnalysis`（`POST /quanmiao/aimiaobi/runStyleFeatureAnalysis`），传入 `WorkspaceId` 与 `Contents`/`MaterialIds`，以流式方式接收结果，记录 `Header.TaskId`。
2. **保存**：调用 `SaveStyleLearningResult`，携带同一 `TaskId`、`AigcResult`（或人工修订后的 `RewriteResult`）与 `StyleName`，落库为自定义文体。
3. **查询**：用 `ListStyleLearningResult` 分页列出，再用 `GetStyleLearningResult`（`AgentKey` + `Id`）取详情，详情中包含 `MaterialInfoList`（文档类型、解析文本、URL、共享属性等）与 `ContentList`。
4. **删除**：`DeleteStyleLearningResult`（`AgentKey` + `Id`）。
5. **内置文体**：通过 `ListWritingStyles` 按 `Scene` 获取系统文体的 `StyleKey`、`StyleName`、`DistributeWriting`（是否支持分步骤写作）以及 `TemplateDefine` / `DistributeStepTemplateDefine` 模板字段定义，用于前端表单渲染。

### 返回结构

- **流式（RunStyleFeatureAnalysis）**：`End`（是否结束）、`Header`（`Event`、`EventInfo`、`SessionId`、`TaskId`、`TraceId`、`ErrorCode`/`ErrorMessage`）、`Payload.Output.Text`、`Payload.Usage`（`InputTokens`/`OutputTokens`/`TotalTokens`）、`RequestId`。常见事件为 `result-generated`。
- **PlainResult（Save / Get / Delete）**：`RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode`、`Data`。Save/Delete 的 `Data` 为 boolean；Get 的 `Data` 为对象。
- **PageResult（ListStyleLearningResult）**：在 PlainResult 基础上增加 `Current`、`Size`、`Total`，`Data` 为数组，元素含 `Id`、`TaskId`、`StyleName`、`AigcResult`、`RewriteResult`。

## 限制和注意事项

- **权限**：需为 RAM 用户/角色授予对应 `aimiaobi:*` Action；不支持资源级授权，策略资源需写 `*`。
- **错误码**：已明确的有 HTTP 403 `NoPermission`（`You are not authorized to perform this action.`），其余参见 AiMiaoBi 2023-08-01 错误中心。
- **TaskId 一致性**：保存时 `TaskId` 必须来自分析接口的流式返回，否则无法正确关联学习结果。
- **素材字段语义**：`GetStyleLearningResult` 返回的 `Url` 为内部长期存储地址（到期删除），`PublicUrl` 为临时公开地址，`ExternalUrl` 仅作记录；图片类文档 `TextContent` 为空，缩略图见 `ThumbnailInBase64`。`ShareAttr` 按位表示业务空间内/租户内/系统范围共享。

> **注意**：原始文档存在若干字段描述与示例不一致，集成时以实际返回为准：
> - [GetStyleLearningResult - 获取文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-getstylelearningresult-5360d3dde2c4474f.md) 中 `StyleName` 的描述被误写为「用户修订后内容」，实际应为文体风格名称。
> - `ListWritingStyles` 的 `Success` 声明为 string，示例中却是 boolean `true`；`Code` 示例为 `successful`，而其余接口示例为 `NoData`，判断成功请优先依据 HTTP 状态码与 `Success`。
> - [DeleteStyleLearningResult - 删除自定义文体](../../raw/_short/api-aimiaobi-2023-08-01-deletestylelearningresul-6b84f0160aafcb9d.md) 中 `Data` 类型为 boolean，但示例值写作 `xxx`。
> - `RunStyleFeatureAnalysis` 的 RAM 访问级别标为 `get`，但请求语法为 `POST`，属文档标注口径差异，不影响调用方式。
> - [SaveStyleLearningResult - 保存文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md) 所有请求参数均标为「否」，但缺少 `AgentKey`/`TaskId` 时无法定位业务空间与任务，实践中应视为必填。

## 来源文档

- [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-style-imitation-writing)
- [ListStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-liststylelearningresult-6c5e1f83a5872222.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-liststylelearningresult)
- [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstylefeatureanalysis)
- [GetStyleLearningResult - 获取文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-getstylelearningresult-5360d3dde2c4474f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getstylelearningresult)
- [ListWritingStyles - 获取写作文体列表](../../raw/_short/api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listwritingstyles)
- [SaveStyleLearningResult - 保存文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savestylelearningresult)
- [DeleteStyleLearningResult - 删除自定义文体](../../raw/_short/api-aimiaobi-2023-08-01-deletestylelearningresul-6b84f0160aafcb9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletestylelearningresult)


