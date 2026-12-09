# agent development api aimiaobi 2023 08 01 dir wonderful pen sty 910fa6942f5fa0c3

本页汇总 AiMiaoBi（妙笔）`2023-08-01` 版本中「文体仿写」目录下的全部 API，覆盖文体特征分析、自定义文体的保存/查询/删除，以及系统预置写作文体列表的获取。典型链路为：提交素材或文本 → 流式分析文体特征 → 保存为自定义文体 → 在写作时按 `StyleKey` 引用。所有接口均通过阿里云 OpenAPI（RAM 鉴权）调用，可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 接口总览

| 接口 | 用途 | RAM Action / 访问级别 | 业务空间参数 |
| --- | --- | --- | --- |
| [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md) | 内容特点（文体特征）分析，流式输出 | `aimiaobi:RunStyleFeatureAnalysis` / get | `WorkspaceId`（必填） |
| [SaveStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md) | 保存分析结果为自定义文体 | `aimiaobi:SaveStyleLearningResult` / create | `AgentKey`（文档标注非必填） |
| [GetStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-getstylelearningresult-5360d3dde2c4474f.md) | 获取单条文体学习结果详情（含素材原文） | `aimiaobi:GetStyleLearningResult` / get | `AgentKey`（必填） |
| [ListStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-liststylelearningresult-6c5e1f83a5872222.md) | 分页列出已保存的自定义文体 | `aimiaobi:ListStyleLearningResult` / list | `AgentKey`（必填） |
| [DeleteStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-deletestylelearningresul-6b84f0160aafcb9d.md) | 删除指定自定义文体 | `aimiaobi:DeleteStyleLearningResult` / delete | `AgentKey`（必填） |
| [ListWritingStyles](../../raw/_short/api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md) | 按场景获取系统预置写作文体及模板定义 | `aimiaobi:ListWritingStyles` / list | `WorkspaceId`（必填） |

上述接口的资源类型均为「全部资源」（`*`），不支持资源级授权，也无条件关键字与关联操作；完整清单见 [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md)。

> **注意**：同一目录下存在两套业务空间标识——分析类与文体列表类接口使用 `WorkspaceId`（形如 `llm-xxxxx`），文体学习结果的 CRUD 接口使用 `AgentKey`（形如 `xxxxx_p_efm`）。二者不可互换，接入时需分别获取。另外 `SaveStyleLearningResult` 把 `AgentKey` 标为「否」，但其 403 错误码提示「请检查 workspaceId 的赋值」，实际调用建议始终显式传入业务空间标识。

## 关键参数

### RunStyleFeatureAnalysis（流式分析）

请求语法：`POST /quanmiao/aimiaobi/runStyleFeatureAnalysis HTTP/1.1`

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 百炼业务空间 ID |
| `Contents` | array\<string\> | 否 | 自定义内容文本集合，直接传入待分析的样文 |
| `MaterialIds` | array\<integer\> | 否 | 素材库 ID 集合，引用已入库素材 |

返回为 SSE 风格结构：`End`（是否输出完成）、`Header`（`Event`、`EventInfo`、`SessionId`、`TaskId`、`TraceId`、`ErrorCode`/`ErrorMessage`）、`Payload.Output.Text`（分析文本）、`Payload.Usage`（`InputTokens`/`OutputTokens`/`TotalTokens`）。其中 `Header.TaskId` 是后续保存文体的关键凭据。

### SaveStyleLearningResult

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `TaskId` | string | 必须与 SSE 接口返回的 `TaskId` 一致 |
| `AigcResult` | string | 模型生成的文体分析内容 |
| `RewriteResult` | string | 用户修订后的内容（优先级高于 AIGC 原文） |
| `StyleName` | string | 保存后的文体名称，如「学习报告」 |
| `CustomTextIdList` | array\<long\> | 自定义文本素材 ID 集合 |
| `MaterialIdList` | array\<long\> | 素材库 ID 集合 |

返回 `PlainResult`，`Data` 为 boolean，表示保存是否成功。

### GetStyleLearningResult / ListStyleLearningResult / DeleteStyleLearningResult

- Get / Delete：`AgentKey` + `Id`（long，文体学习 ID），均必填。
- List：`AgentKey` 必填，`Current`（页码）、`Size`（每页条数，默认 10）可选；返回 `PageResult`，含 `Total`、`Current`、`Size` 与 `Data[]`（`Id`、`StyleName`、`TaskId`、`AigcResult`、`RewriteResult`）。
- Get 的 `Data` 除上述字段外，还返回 `MaterialIdList`、`CustomTextIdList`、`ContentList`（自定义文本的标题/正文/创建修改信息）与 `MaterialInfoList`（素材详情：`DocType` 支持 pdf/word/url/image，`TextContent`、`HtmlContent`、`Url`/`PublicUrl`/`ExternalUrl`、`SrcFrom`（user_upload/search/viewpoint）、`ShareAttr` 按位共享标记、`ThumbnailInBase64`、`FileLength` 等）。

> **注意**：`GetStyleLearningResult` 返回字段表中 `StyleName` 的描述被误写为「用户修订后内容」，与 `ListStyleLearningResult` 中的「文体风格名称」不一致，应以文体名称语义为准。

### ListWritingStyles

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 业务空间 ID |
| `Scene` | string | 是 | 场景枚举：`market`（营销写作）、`government`（法定公文）、`custom`（自定义写作）、`media`（传媒类）、`office`（事务公文） |
| `MaxResults` | integer | 否 | 单页最大返回数（示例 100） |
| `NextToken` | string | 否 | 翻页 Token |

返回 `Data[]` 中每个文体包含 `StyleKey`（唯一标识，写作时引用）、`StyleName`、`StyleDescription`、`StyleImage`、`Emoji`、`DistributeWriting`（是否支持分步骤写作），以及 `TemplateDefine` / `DistributeStepTemplateDefine`。模板 `Fields` 描述表单约束：`Key`、`Name`、`Required`、`BuildIn`、`Min`/`Max`、`MinLength`/`MaxLength`、`MinItem`/`MaxItem`、`Enums`、`CascadingFields`（级联字段，可嵌套）、`Style`（`Type`、`Placeholder`、`Format`、`ShowTime` 等），可用于前端动态渲染写作表单。

> **注意**：分页协议在本目录内不统一——`ListStyleLearningResult` 用 `Current`/`Size` + `Total`，`ListWritingStyles` 用 `MaxResults`/`NextToken` + `TotalCount`；且后者 `Success` 字段类型标注为 string，示例中却是布尔值 `true`，客户端解析时应做兼容处理。

## 使用方式

1. **准备素材**：上传素材获得 `MaterialIds`，或直接准备样文文本 `Contents`。
2. **发起分析**：调用 `RunStyleFeatureAnalysis`，以流式方式读取 `Payload.Output.Text`，直到 `End=true`；记录 `Header.TaskId` 与最终文本。
3. **人工修订并落库**：将分析文本作为 `AigcResult`、修订稿作为 `RewriteResult`，携带同一 `TaskId` 与素材 ID 调用 `SaveStyleLearningResult`，指定 `StyleName`。
4. **管理与复用**：用 `ListStyleLearningResult` 分页浏览、`GetStyleLearningResult` 查看详情与原始素材、`DeleteStyleLearningResult` 清理无效文体。
5. **选择系统文体**：需要预置文体时调用 `ListWritingStyles`，按 `Scene` 过滤，取 `StyleKey` 与 `TemplateDefine` 驱动写作流程。

调试建议：先在 OpenAPI Explorer 中运行目标接口（免签名），成功后导出 SDK 代码；权限侧在 RAM 策略的 `Action` 中授予对应 `aimiaobi:*` 操作。若需要界面级集成而非纯 API，全妙产品另提供 iframe 嵌入方案（见 `RunStyleFeatureAnalysis`、`ListStyleLearningResult` 的「接口说明」）。

## 限制与注意事项

- **鉴权失败**：`RunStyleFeatureAnalysis`、`SaveStyleLearningResult` 明确列出 `403 / NoPermission`（`You are not authorized to perform this action.`），排查方向为业务空间标识取值与 RAM 授权；其余接口需查阅错误中心。
- **状态码语义**：多数接口成功示例中 `Code` 为 `NoData`、`Message` 为 `success`，而 `ListWritingStyles` 使用 `successful`。不要把 `Code` 当作唯一成功判据，应结合 `Success` 与 `HttpStatusCode` 判断。
- **TaskId 一致性**：保存文体时 `TaskId` 必须来自同一次分析会话，跨任务复用会导致结果与素材关联错乱。
- **素材内容读取**：`MaterialInfoList.Url` 为内部长期存储地址（到期删除），`PublicUrl` 为临时公开地址，`ExternalUrl` 仅作来源记录；图片类素材 `TextContent` 为空，需使用 `ThumbnailInBase64` 或 OCR 结果。
- **删除不可逆**：`DeleteStyleLearningResult` 按 `Id` 直接删除自定义文体，调用前应确认该文体未被线上写作流程引用。
- **流式解析**：分析接口返回含 `Header.ErrorCode`/`ErrorMessage`，即使 HTTP 200 也可能在流中报错，需逐事件校验并以 `End` 作为终止条件。

## 来源文档

- [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-style-imitation-writing)
- [ListStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-liststylelearningresult-6c5e1f83a5872222.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-liststylelearningresult)
- [SaveStyleLearningResult - 保存文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savestylelearningresult)
- [DeleteStyleLearningResult - 删除自定义文体](../../raw/_short/api-aimiaobi-2023-08-01-deletestylelearningresul-6b84f0160aafcb9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletestylelearningresult)
- [GetStyleLearningResult - 获取文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-getstylelearningresult-5360d3dde2c4474f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getstylelearningresult)
- [ListWritingStyles - 获取写作文体列表](../../raw/_short/api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listwritingstyles)
- [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstylefeatureanalysis)


