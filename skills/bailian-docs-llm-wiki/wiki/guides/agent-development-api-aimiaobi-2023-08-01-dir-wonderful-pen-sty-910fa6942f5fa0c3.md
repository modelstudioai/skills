# agent development api aimiaobi 2023 08 01 dir wonderful pen sty 910fa6942f5fa0c3

本页汇总 AiMiaoBi（妙笔）2023-08-01 版本下「文体仿写」目录的 OpenAPI 接口，覆盖文体特征分析、文体学习结果的增删查以及写作文体列表查询。开发者可用这组接口把「上传/选择素材 → 分析文体特征 → 保存为自定义文体 → 在写作中复用」的流程集成到自己的应用中。接口清单见 [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md)。

## 接口清单与能力

| 接口 | 作用 | RAM Action / 访问级别 | 关键入参 |
| --- | --- | --- | --- |
| RunStyleFeatureAnalysis | 对素材或自定义文本做内容特点（文体特征）分析，流式返回 | `aimiaobi:RunStyleFeatureAnalysis` / get | `WorkspaceId`、`Contents`、`MaterialIds` |
| SaveStyleLearningResult | 将分析结果保存为自定义文体 | `aimiaobi:SaveStyleLearningResult` / create | `TaskId`、`StyleName`、`AigcResult`、`RewriteResult` |
| ListStyleLearningResult | 分页获取已保存的文体学习结果 | `aimiaobi:ListStyleLearningResult` / list | `AgentKey`、`Current`、`Size` |
| GetStyleLearningResult | 获取单条结果详情（含素材与自定义文本明细） | `aimiaobi:GetStyleLearningResult` / get | `AgentKey`、`Id` |
| DeleteStyleLearningResult | 删除指定自定义文体 | `aimiaobi:DeleteStyleLearningResult` / delete | `AgentKey`、`Id` |
| ListWritingStyles | 按写作场景获取平台内置文体列表及模板定义 | `aimiaobi:ListWritingStyles` / list | `WorkspaceId`、`Scene` |

所有接口的资源类型均为「全部资源」，不支持资源级授权，也无条件关键字与关联操作。

## 关键参数

### 业务空间标识

- `WorkspaceId`：百炼业务空间 ID，形如 `llm-2setzb9x4ewsd`，用于 RunStyleFeatureAnalysis 与 ListWritingStyles。
- `AgentKey`：业务空间唯一标识，形如 `xxxxx_p_efm`，用于文体学习结果的 List/Get/Delete/Save。

> **注意**：同一目录内两种空间标识并存（`WorkspaceId` 与 `AgentKey`），且 [SaveStyleLearningResult - 保存文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md) 中 `AgentKey` 标为「非必填」，而 Get/Delete/List 中为必填。实际调用建议一律显式传入正确的空间标识，避免 403 `NoPermission`。

### RunStyleFeatureAnalysis

- 请求语法：`POST /quanmiao/aimiaobi/runStyleFeatureAnalysis`。
- `Contents`（array\<string\>，可选）：直接传入自定义文本段落。
- `MaterialIds`（array\<integer\>，可选）：引用素材库中的文档 ID。
- 返回为流式结构：`Header`（`Event`、`TaskId`、`SessionId`、`TraceId`、`ErrorCode`/`ErrorMessage`）、`Payload.Output.Text`（生成内容）、`Payload.Usage`（`InputTokens`/`OutputTokens`/`TotalTokens`）、`End`（是否输出结束）。
- `Header.TaskId` 是后续保存结果的关联键，务必记录。详见 [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md)。

> **注意**：该接口会产生生成内容并消耗 Token，但授权表中访问级别标注为 `get`，与语义不一致；配置 RAM 策略时以 Action 名为准。

### SaveStyleLearningResult

- `TaskId`：必须与 SSE 流式接口返回的 `TaskId` 一致。
- `StyleName`：保存后的文体名称（如「学习报告」）。
- `AigcResult` / `RewriteResult`：模型生成的分析内容与用户修订后的内容，二者可并存，写作时通常以修订版为准。
- `MaterialIdList` / `CustomTextIdList`（array\<long\>）：关联的素材 ID 与自定义文本 ID。
- 返回 `PlainResult`，`Data` 为 boolean。

### ListStyleLearningResult

- 分页参数 `Current`（页码）、`Size`（每页条数，默认 10）。
- 返回 `PageResult`：`Data[]` 含 `Id`、`StyleName`、`TaskId`、`AigcResult`、`RewriteResult`，外层含 `Total`、`Current`、`Size`。

### GetStyleLearningResult

- 入参 `Id`（long，必填）为文体学习 ID。
- `Data` 除基础字段外，还返回 `MaterialIdList`、`CustomTextIdList`、`ContentList`（自定义文本的标题/正文/创建修改信息）与 `MaterialInfoList`（`DocType` 支持 pdf/word/url/image，含 `TextContent`、`HtmlContent`、`Url`/`PublicUrl`/`ExternalUrl`、`ShareAttr`、`ThumbnailInBase64` 等）。
- `ShareAttr` 按位存储：第 1 位业务空间内共享、第 2 位租户内共享、第 3 位系统范围共享。

> **注意**：[GetStyleLearningResult - 获取文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-getstylelearningresult-5360d3dde2c4474f.md) 中 `StyleName` 的描述与示例误写为「用户修订后内容」，实际含义应为文体名称，以 List 接口定义为准。

### ListWritingStyles

- `Scene`（必填）枚举：`market`（营销写作）、`government`（法定公文）、`custom`（自定义写作）、`media`（传媒类）、`office`（事务公文）。
- 分页方式为 Token 翻页：`MaxResults` + `NextToken`，返回 `TotalCount`、`MaxResults`、`NextToken`。
- 每个文体返回 `StyleKey`（唯一标识，写作时引用）、`StyleName`、`StyleDescription`、`StyleImage`、`Emoji`、`DistributeWriting`（是否支持分步骤写作），以及 `TemplateDefine` / `DistributeStepTemplateDefine`。
- 模板 `Fields` 描述表单约束：`Key`、`Name`、`Required`、`BuildIn`、`Min/Max`、`MinLength/MaxLength`、`MinItem/MaxItem`、`MinItemLength/MaxItemLength`、`Enums`、`CascadingFields`（级联字段，可嵌套）、`Style`（`Type`、`Placeholder`、`Format`、`ShowTime`、`Suffix`、`Description`）、`InitialValue`；`Example` 给出示例取值。可据此在前端动态渲染写作表单，见 [ListWritingStyles - 获取写作文体列表](../../raw/_short/api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md)。

> **注意**：ListWritingStyles 的 `Success` 在参数表中标为 string，示例中却是 boolean `true`；同时其 `Code` 成功值为 `successful`，而文体学习类接口示例中的 `Code` 为 `NoData`。解析响应时请以 `Success` 与 `HttpStatusCode` 为主判据，不要硬编码 `Code`。

## 使用方式

典型集成流程：

1. **准备语料**：上传文档到素材库得到 `MaterialIds`，或直接准备 `Contents` 文本数组。
2. **分析文体**：调用 RunStyleFeatureAnalysis（SSE 流式），逐段读取 `Payload.Output.Text`，直到 `End=true`，记录 `Header.TaskId`。
3. **人工修订并保存**：调用 SaveStyleLearningResult，传入同一 `TaskId`、`StyleName`、`AigcResult`、可选 `RewriteResult` 及素材/自定义文本 ID 列表。
4. **管理自定义文体**：ListStyleLearningResult 分页浏览 → GetStyleLearningResult 查看详情 → DeleteStyleLearningResult 按 `Id` 删除。
5. **写作时选择文体**：ListWritingStyles 按 `Scene` 拉取内置文体，用 `StyleKey` 与 `TemplateDefine` 组装写作请求；自定义文体则使用保存后的结果。

调试与 SDK：所有接口均可在 OpenAPI Explorer 中直接运行（免签名），并自动生成 SDK 示例，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveStyleLearningResult`。若不想自研 UI，全妙产品支持 iframe 嵌入定制方案。

## 限制和注意事项

- **权限**：需为 RAM 用户/角色授予对应 `aimiaobi:*` Action；未授权或空间标识错误会返回 HTTP 403 `NoPermission`（`You are not authorized to perform this action.`，提示检查 workspaceId 赋值）。
- **分页不统一**：文体学习结果用 `Current`/`Size` 页码分页；文体列表用 `MaxResults`/`NextToken` 游标分页，客户端需分别实现。
- **ID 类型**：`Id`、`MaterialIdList`、`CustomTextIdList` 为 long；RunStyleFeatureAnalysis 的 `MaterialIds` 元素为 integer，跨接口传递时注意类型与取值范围。
- **TaskId 一致性**：Save 的 `TaskId` 必须来自分析接口的流式返回，否则无法正确关联分析结果。
- **素材 URL 时效**：`Url` 为内部长期存储地址（到期删除），`PublicUrl` 为临时对外地址，`ExternalUrl` 仅作记录；图片类素材 `TextContent` 为空，需用 `ThumbnailInBase64` 或 OCR 结果。
- **流式错误处理**：RunStyleFeatureAnalysis 的异常信息在 `Header.ErrorCode`/`ErrorMessage` 中返回（如签名不匹配 `Pop sign mismatch, please check.`），需在流内判断，不能只看 HTTP 状态码。
- 完整错误码参见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`；接口字段可能随版本变更，以官方变更历史为准。

## 来源文档

- [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-style-imitation-writing)
- [ListStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-liststylelearningresult-6c5e1f83a5872222.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-liststylelearningresult)
- [SaveStyleLearningResult - 保存文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savestylelearningresult)
- [DeleteStyleLearningResult - 删除自定义文体](../../raw/_short/api-aimiaobi-2023-08-01-deletestylelearningresul-6b84f0160aafcb9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletestylelearningresult)
- [GetStyleLearningResult - 获取文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-getstylelearningresult-5360d3dde2c4474f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getstylelearningresult)
- [ListWritingStyles - 获取写作文体列表](../../raw/_short/api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listwritingstyles)
- [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstylefeatureanalysis)


