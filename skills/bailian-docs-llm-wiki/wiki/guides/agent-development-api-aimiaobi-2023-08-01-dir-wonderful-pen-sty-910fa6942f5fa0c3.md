# agent development api aimiaobi 2023 08 01 dir wonderful pen sty 910fa6942f5fa0c3

本页面汇总百炼平台 AiMiaoBi（妙笔）`2023-08-01` 版本中「文体仿写」目录下的全部 API，覆盖文体特征分析、自定义文体的保存/查询/删除，以及系统预置写作文体列表的获取。典型使用链路为：先用 `RunStyleFeatureAnalysis` 对样本文本做风格分析（SSE 流式返回），再通过 `SaveStyleLearningResult` 将分析结果固化为可复用的自定义文体，后续用 List/Get/Delete 系列接口管理这些文体。完整接口清单见 [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md)。

## 接口总览

| 接口 | 用途 | RAM Action / 访问级别 | 业务空间参数 |
| --- | --- | --- | --- |
| RunStyleFeatureAnalysis | 内容特点（文体特征）分析，流式输出 | `aimiaobi:RunStyleFeatureAnalysis` / get | `WorkspaceId`（必填） |
| SaveStyleLearningResult | 保存自定义文体 | `aimiaobi:SaveStyleLearningResult` / create | `AgentKey`（非必填） |
| GetStyleLearningResult | 获取单条文体学习分析结果详情 | `aimiaobi:GetStyleLearningResult` / get | `AgentKey`（必填） |
| ListStyleLearningResult | 分页获取文体学习分析结果列表 | `aimiaobi:ListStyleLearningResult` / list | `AgentKey`（必填） |
| DeleteStyleLearningResult | 删除指定自定义文体 | `aimiaobi:DeleteStyleLearningResult` / delete | `AgentKey`（必填） |
| ListWritingStyles | 按场景获取写作文体列表（含模板定义） | `aimiaobi:ListWritingStyles` / list | `WorkspaceId`（必填） |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

> **注意**：同一目录下存在两套业务空间标识——分析与文体列表类接口使用 `WorkspaceId`（形如 `llm-xxxxx`），文体学习结果 CRUD 类接口使用 `AgentKey`（形如 `xxxxx_p_efm`）。两者不可互换，接入时需分别获取。另外 `SaveStyleLearningResult` 文档把 `AgentKey` 标为非必填，但其错误码表提示 `NoPermission → 请检查 workspaceId 的赋值`，实际调用建议始终传入业务空间标识。

## 核心接口说明

### 1. RunStyleFeatureAnalysis：文体特征分析

请求语法（唯一在文档中显式给出 HTTP 路径的接口）：

```text
POST /quanmiao/aimiaobi/runStyleFeatureAnalysis HTTP/1.1
```

请求参数：

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间 ID，如 `llm-2setzb9x4ewsd` |
| Contents | array\<string\> | 否 | 自定义样本文本集合，用于提取写作风格 |
| MaterialIds | array\<integer\> | 否 | 素材库 ID 集合，从已上传素材中提取风格 |

返回为 SSE 风格的流式结构，详见 [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md)：

- `End`：布尔值，`true` 表示本次输出结束，可作为消费循环的终止条件。
- `Header`：`Event`（如 `result-generated`）、`EventInfo`、`SessionId`、`TaskId`、`TraceId`，异常时携带 `ErrorCode` / `ErrorMessage`。
- `Payload.Output.Text`：增量输出文本。
- `Payload.Usage`：`InputTokens` / `OutputTokens` / `TotalTokens`，用于计费与用量统计。

其中 `Header.TaskId` 是后续保存文体的关键关联字段。

### 2. SaveStyleLearningResult：保存自定义文体

请求参数（均为可选，但业务上需成组提供）：

| 名称 | 类型 | 说明 |
| --- | --- | --- |
| AgentKey | string | 业务空间唯一标识 |
| TaskId | string | 必须与 SSE 接口返回的 `TaskId` 保持一致 |
| StyleName | string | 保存后的文体名称，如「学习报告」 |
| AigcResult | string | 模型生成的风格分析内容 |
| RewriteResult | string | 用户人工修订后的内容 |
| CustomTextIdList | array\<long\> | 自定义文本素材 ID 集合 |
| MaterialIdList | array\<long\> | 素材库 ID 集合 |

返回 `PlainResult`：`Data`（boolean，是否保存成功）、`Code`、`Message`、`HttpStatusCode`、`Success`、`RequestId`。字段细节见 [SaveStyleLearningResult - 保存文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md)。

实践要点：`AigcResult` 直接落库会保留模型原始输出；若前端允许用户编辑风格描述，应把编辑后的文本写入 `RewriteResult`，二者可同时保存以便回溯。

### 3. 查询与删除

- **ListStyleLearningResult**：入参 `AgentKey`（必填）、`Current`（页码）、`Size`（每页条数，默认 10）。返回分页结构 `Current` / `Size` / `Total` 与 `Data` 数组，数组元素包含 `Id`、`StyleName`、`TaskId`、`AigcResult`、`RewriteResult`。适合做「我的文体」列表页。
- **GetStyleLearningResult**：入参 `AgentKey` + `Id`（文体学习 ID，long）。返回除列表字段外，还包含 `MaterialIdList`、`CustomTextIdList`、`ContentList`（自定义文本实体：`Title`/`Content`/创建修改信息）与 `MaterialInfoList`（素材详情：`DocType` 支持 pdf/word/url/image、`TextContent`、`HtmlContent`、`PublicUrl`、`ThumbnailInBase64`、`ShareAttr` 等）。参见 [GetStyleLearningResult - 获取文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-getstylelearningresult-5360d3dde2c4474f.md)。
- **DeleteStyleLearningResult**：入参 `AgentKey` + `Id`，返回 `Data: true` 表示删除成功。删除为不可逆操作，建议先用 Get 校验归属再删。

> **注意**：`GetStyleLearningResult` 返回参数表中 `StyleName` 的描述与示例值被误写为「用户修订后内容」，与 `ListStyleLearningResult` 中的「文体风格名称」不一致。以 List 接口语义为准，`StyleName` 即文体名称。

### 4. ListWritingStyles：预置写作文体与模板

入参：

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间 ID |
| Scene | string | 是 | 场景枚举：`market` 营销写作、`government` 法定公文、`custom` 自定义写作、`media` 传媒类、`office` 事务公文 |
| MaxResults | integer | 否 | 单页最大返回数，示例 100 |
| NextToken | string | 否 | 翻页 Token |

返回 `TotalCount` / `MaxResults` / `NextToken` 与 `Data` 文体数组，每个文体包含 `StyleKey`（唯一标识，写作调用时使用）、`StyleName`、`StyleDescription`、`StyleImage`、`Emoji`、`DistributeWriting`（是否支持分步骤写作），以及 `TemplateDefine` 与 `DistributeStepTemplateDefine` 两套模板定义。

`TemplateDefine.Fields` 是前端动态渲染表单的依据，常用字段：`Key`、`Name`、`Required`、`BuildIn`、`InitialValue`、`MinLength`/`MaxLength`、`MinItemLength`/`MaxItemLength`、`Min`/`Max`/`MaxItem`、`Enums`（含 `Key`/`Name`/`CascadingFields`）、`CascadingFields`（级联子字段，可嵌套）、`Style`（`Type`、`Placeholder`、`Description`、`Suffix`、`ShowTime`、`Format`）。`Example` 提供 `Key`→`Value` 的示例填充。完整结构见 [ListWritingStyles - 获取写作文体列表](../../raw/_short/api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md)。

> **注意**：分页协议在本目录内不统一——`ListStyleLearningResult` 用 `Current`/`Size`/`Total` 页码分页，`ListWritingStyles` 用 `MaxResults`/`NextToken` 游标分页，封装 SDK 时不要复用同一分页器。此外 `ListWritingStyles` 的 `Success` 在参数表中标为 string，而 JSON 示例中为 boolean `true`，解析时应做兼容处理。

## 典型调用流程

1. 准备样本：上传素材得到 `MaterialIds`，或直接准备 `Contents` 文本数组。
2. 调用 `RunStyleFeatureAnalysis`（传 `WorkspaceId`），按 SSE 逐帧读取 `Payload.Output.Text`，直到 `End = true`，记录 `Header.TaskId` 与累计文本。
3. 可选：让用户在前端修订风格描述。
4. 调用 `SaveStyleLearningResult`，传入相同的 `TaskId`、`StyleName`、`AigcResult`、`RewriteResult` 及素材 ID 集合，落库为自定义文体。
5. 通过 `ListStyleLearningResult` 展示、`GetStyleLearningResult` 查看详情、`DeleteStyleLearningResult` 清理。
6. 需要平台预置文体时，调用 `ListWritingStyles` 按 `Scene` 拉取 `StyleKey` 与模板定义。

## 使用方式与鉴权

- 所有接口属于云产品 OpenAPI（产品代号 `AiMiaoBi`，版本 `2023-08-01`），可在 OpenAPI Explorer 中直接调试并自动生成多语言 SDK 示例，免去手工签名。
- 通过 RAM 用户/角色调用时，需在权限策略 `Action` 中授予对应的 `aimiaobi:*` 权限点（见上文总览表）；资源范围只能写 `*`。
- 全妙产品支持 iframe 嵌入集成，前端一体化接入可参考「客户对接_全妙公有云 iframe 定制方案」。

## 限制与注意事项

- **业务空间必填性差异**：`RunStyleFeatureAnalysis`、`ListWritingStyles` 强制 `WorkspaceId`；CRUD 类接口使用 `AgentKey`。缺失或错配会返回 HTTP 403 `NoPermission`（`You are not authorized to perform this action.`），排查方向为业务空间标识赋值。
- **TaskId 一致性**：保存文体时 `TaskId` 必须来自同一次分析任务的 SSE 返回，否则无法正确关联分析上下文。
- **素材类型**：`MaterialInfoList.DocType` 仅支持 pdf、word、url、image；图片类型的 `TextContent` 为空，风格分析请优先提供可解析文本。
- **共享属性**：`ShareAttr` 按位存储（第 1 位业务空间内共享、第 2 位租户内共享、第 3 位系统范围共享），跨空间复用文体前需确认该值。
- **URL 时效**：`Url` 为内部长期存储地址（到期删除），`PublicUrl` 为临时对外地址，`ExternalUrl` 仅作来源记录，不要将 `PublicUrl` 持久化到业务库。
- **错误码**：各接口除文档列出的 403 外，其余错误码统一查阅 AiMiaoBi `2023-08-01` 错误中心；接口字段可能随版本变更，上线前请核对变更历史。

## 来源文档

- [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-style-imitation-writing)
- [ListStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-liststylelearningresult-6c5e1f83a5872222.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-liststylelearningresult)
- [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstylefeatureanalysis)
- [DeleteStyleLearningResult - 删除自定义文体](../../raw/_short/api-aimiaobi-2023-08-01-deletestylelearningresul-6b84f0160aafcb9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletestylelearningresult)
- [SaveStyleLearningResult - 保存文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savestylelearningresult)
- [ListWritingStyles - 获取写作文体列表](../../raw/_short/api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listwritingstyles)
- [GetStyleLearningResult - 获取文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-getstylelearningresult-5360d3dde2c4474f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getstylelearningresult)


