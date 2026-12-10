# agent development api aimiaobi 2023 08 01 dir wonderful pen sty 910fa6942f5fa0c3

本页汇总百炼「妙笔-文体仿写」（AiMiaoBi 2023-08-01）目录下的 6 个 OpenAPI 接口，覆盖从内容特点分析、文体学习结果保存到查询/删除的完整链路，以及内置写作文体的枚举查询。这些接口用于让模型学习指定样本的文风，并把学习结果沉淀为可复用的自定义文体。目录索引见 [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md)。

## 接口清单

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| RunStyleFeatureAnalysis | 对输入文本/素材做内容特点（文风）分析，流式返回 | `aimiaobi:RunStyleFeatureAnalysis` | get |
| SaveStyleLearningResult | 保存分析结果为自定义文体 | `aimiaobi:SaveStyleLearningResult` | create |
| GetStyleLearningResult | 按 Id 获取单条学习结果（含素材与自定义文本明细） | `aimiaobi:GetStyleLearningResult` | get |
| ListStyleLearningResult | 分页获取学习结果列表 | `aimiaobi:ListStyleLearningResult` | list |
| DeleteStyleLearningResult | 按 Id 删除自定义文体 | `aimiaobi:DeleteStyleLearningResult` | delete |
| ListWritingStyles | 按写作场景获取内置文体列表及模板定义 | `aimiaobi:ListWritingStyles` | list |

所有接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，无条件关键字与关联操作。

## 关键参数

### 业务空间标识

- `AgentKey`：`ListStyleLearningResult`（必填）、`GetStyleLearningResult`（必填）、`DeleteStyleLearningResult`（必填）、`SaveStyleLearningResult`（选填），示例 `xxxxx_p_efm`。
- `WorkspaceId`：`RunStyleFeatureAnalysis`（必填）、`ListWritingStyles`（必填），示例 `llm-2setzb9x4ewsd`。

> **注意**：同一目录下两套空间标识并存——分析/文体列表类接口用 `WorkspaceId`，学习结果 CRUD 类接口用 `AgentKey`。二者取值来源不同，不能互相替代；`SaveStyleLearningResult` 的 403 错误说明却提示「请检查 workspaceId 的赋值」，实际排查时应确认传入的是 `AgentKey`。

### RunStyleFeatureAnalysis

请求语法：`POST /quanmiao/aimiaobi/runStyleFeatureAnalysis`

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| Contents | array\<string\> | 否 | 自定义内容文本集合（如示例散文片段） |
| MaterialIds | array\<integer\> | 否 | 素材库 ID 集合 |

返回为流式结构：`End` 标记输出是否结束；`Header` 含 `Event`（如 `result-generated`）、`SessionId`、`TaskId`、`TraceId`、`ErrorCode`/`ErrorMessage`；`Payload.Output.Text` 为生成内容，`Payload.Usage` 给出 `InputTokens`/`OutputTokens`/`TotalTokens`。详见 [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md)。

### SaveStyleLearningResult

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| TaskId | string | 必须与 SSE 流式接口返回的 `TaskId` 一致 |
| AigcResult | string | 模型生成的文风分析内容 |
| RewriteResult | string | 用户修订后的内容 |
| StyleName | string | 保存后的文体名称，如「学习报告」 |
| CustomTextIdList | array\<long\> | 自定义文本素材 ID 集合 |
| MaterialIdList | array\<long\> | 素材 ID 集合 |
| AgentKey | string | 业务空间标识 |

返回 `PlainResult`，`Data` 为 boolean。

> **注意**：[SaveStyleLearningResult - 保存文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md) 中所有请求参数均标注为「否」（非必填），但缺少 `TaskId` 或 `StyleName` 时无法定位分析任务与命名文体。实践中建议至少传 `AgentKey`、`TaskId`、`StyleName` 及一份分析内容。

### 查询与删除

- `GetStyleLearningResult` / `DeleteStyleLearningResult`：`AgentKey` + `Id`（long，文体学习 ID），均必填。
- `ListStyleLearningResult`：`AgentKey` 必填，`Current`（当前页码）、`Size`（每页条数，默认 10）可选；返回 `Data[]`（`Id`、`StyleName`、`TaskId`、`AigcResult`、`RewriteResult`）与 `Current`/`Size`/`Total`。
- `GetStyleLearningResult` 的 `Data` 除上述字段外，还包含 `MaterialIdList`、`CustomTextIdList`、`ContentList`（自定义文本实体）与 `MaterialInfoList`（素材详情：`DocType` 取值 pdf/word/url/image，`SrcFrom` 取值 user_upload/search/viewpoint，`ShareAttr` 按位表示业务空间/租户/系统三级共享，`Url`/`PublicUrl`/`ExternalUrl` 分别对应内部长期存储、临时公开与外部记录 URL）。字段全量见 [GetStyleLearningResult - 获取文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-getstylelearningresult-5360d3dde2c4474f.md)。

> **注意**：`GetStyleLearningResult` 返回参数表中 `StyleName` 的描述与示例被误写为「用户修订后内容」，其语义应为文体名称（与 `ListStyleLearningResult` 一致）。

### ListWritingStyles

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间 ID |
| Scene | string | 是 | `market` 营销写作 / `government` 法定公文 / `custom` 自定义写作 / `media` 传媒类 / `office` 事务公文 |
| MaxResults | integer | 否 | 最大返回结果数 |
| NextToken | string | 否 | 下一页 Token |

返回 `Data[]`：`StyleKey`（文体唯一标识，后续写作调用的入参）、`StyleName`、`StyleDescription`、`DistributeWriting`（是否支持分步骤写作）、`StyleImage`/`Emoji`，以及 `TemplateDefine` 与 `DistributeStepTemplateDefine`。模板 `Fields` 描述表单约束（`Required`、`MinLength`/`MaxLength`、`Min`/`Max`、`MaxItem`/`MinItemLength`/`MaxItemLength`、`Enums`、`CascadingFields` 级联字段、`Style` 渲染提示如 `Placeholder`/`Format`），`Example` 给出示例取值。参见 [ListWritingStyles - 获取写作文体列表](../../raw/_short/api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md)。

## 使用方式

典型集成流程：

1. **准备样本**：上传素材得到 `MaterialIds`，或直接准备 `Contents` 文本数组。
2. **分析文风**：调用 `RunStyleFeatureAnalysis`（SSE 流式），逐帧读取 `Payload.Output.Text`，直到 `End=true`；记录 `Header.TaskId`。
3. **人工修订（可选）**：在业务侧让作者编辑分析结论，得到 `RewriteResult`。
4. **保存文体**：调用 `SaveStyleLearningResult`，`TaskId` 与步骤 2 保持一致，同时回传 `AigcResult`、`RewriteResult`、`StyleName` 及素材 ID 列表。
5. **管理文体**：用 `ListStyleLearningResult` 分页浏览、`GetStyleLearningResult` 查看明细、`DeleteStyleLearningResult` 清理不再使用的文体。
6. **对接写作**：用 `ListWritingStyles` 按 `Scene` 拉取内置文体及其 `TemplateDefine`，据此渲染写作表单。

调试建议：全部接口可在 OpenAPI Explorer 中直接运行（免手工签名），并自动生成 SDK 示例代码，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveStyleLearningResult`。全妙产品同时支持 iframe 嵌入方式对接（参见「客户对接_全妙公有云 iframe 定制方案」）。

## 限制和注意事项

- **权限**：需在 RAM 策略的 `Action` 中授予对应 `aimiaobi:*` 权限；资源范围只能写 `*`。`RunStyleFeatureAnalysis` 与 `SaveStyleLearningResult` 明确列出 `403 / NoPermission`（`You are not authorized to perform this action.`），其余接口需查阅错误中心。
- **分页方式不统一**：`ListStyleLearningResult` 使用 `Current`/`Size`（页码式，`Size` 默认 10），`ListWritingStyles` 使用 `MaxResults`/`NextToken`（游标式）。封装通用分页逻辑时需区分处理。
- **流式与同步混用**：只有 `RunStyleFeatureAnalysis` 是 SSE 流式（含 `End`/`Header`/`Payload`/`Usage`），其余为同步 `PlainResult`/`PageResult`。`TaskId` 是串联二者的唯一纽带。
- **素材 ID 类型不一致**：`RunStyleFeatureAnalysis.MaterialIds` 声明为 integer，而 `SaveStyleLearningResult.MaterialIdList`、`GetStyleLearningResult.MaterialIdList` 为 long。跨接口传递时按 64 位整型处理更安全。
- **返回示例中的占位值不可作为判断依据**：多个接口示例里 `Code` 为 `NoData`、`Message` 为 `success`/`数据不存在`，同时 `Success=true`、`HttpStatusCode=200`。

> **注意**：判断成功请以 `Success` 与 `HttpStatusCode` 为准，不要依赖 `Code`/`Message` 的示例字面值；另外 `ListWritingStyles` 的 `Success` 在参数表中标为 string，示例中却是 boolean `true`，反序列化时应做兼容。`RunStyleFeatureAnalysis` 的 RAM 访问级别标为 `get`，但请求语法为 `POST`，授权配置按表中 Action 填写即可。

- **素材 URL 时效性**：`MaterialInfoList.PublicUrl` 是临时对外公开 URL，`Url` 为内部存储地址（到期删除），不要将其作为长期引用落库；`ExternalUrl` 仅作记录。图片类素材 `TextContent` 为空，需改用 `ThumbnailInBase64` 等字段。
- **文档未覆盖项**：原始文档未给出模型名称、文本长度上限、QPS/配额与计费口径，`Contents` 与 `MaterialIds` 是否可同时传入、二者数量上限也未说明，需以控制台与错误中心为准。

## 来源文档

- [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-style-imitation-writing)
- [ListStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-liststylelearningresult-6c5e1f83a5872222.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-liststylelearningresult)
- [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstylefeatureanalysis)
- [SaveStyleLearningResult - 保存文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savestylelearningresult)
- [DeleteStyleLearningResult - 删除自定义文体](../../raw/_short/api-aimiaobi-2023-08-01-deletestylelearningresul-6b84f0160aafcb9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletestylelearningresult)
- [GetStyleLearningResult - 获取文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-getstylelearningresult-5360d3dde2c4474f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getstylelearningresult)
- [ListWritingStyles - 获取写作文体列表](../../raw/_short/api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listwritingstyles)


