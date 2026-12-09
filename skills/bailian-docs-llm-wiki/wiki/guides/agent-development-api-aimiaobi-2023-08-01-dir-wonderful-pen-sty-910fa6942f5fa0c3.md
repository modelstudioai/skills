# agent development api aimiaobi 2023 08 01 dir wonderful pen sty 910fa6942f5fa0c3

本页面汇总百炼平台妙笔（AiMiaoBi）产品 `2023-08-01` 版本下「文体仿写」目录的 API 接口，涵盖文体特征分析、学习结果的增删查以及写作文体列表获取共 6 个接口。开发者可通过这些接口实现自定义文体的学习、保存与复用，构建风格化内容生成能力。

## 接口总览

| 接口 | 功能 | RAM Action | 访问级别 |
|------|------|------------|----------|
| RunStyleFeatureAnalysis | 对输入文本进行文体特征分析（流式输出） | `aimiaobi:RunStyleFeatureAnalysis` | get |
| SaveStyleLearningResult | 保存文体学习分析结果为自定义文体 | `aimiaobi:SaveStyleLearningResult` | create |
| GetStyleLearningResult | 获取单条文体学习分析结果详情 | `aimiaobi:GetStyleLearningResult` | get |
| ListStyleLearningResult | 分页获取文体学习分析结果列表 | `aimiaobi:ListStyleLearningResult` | list |
| DeleteStyleLearningResult | 删除指定自定义文体 | `aimiaobi:DeleteStyleLearningResult` | delete |
| ListWritingStyles | 按写作场景获取系统预置文体列表 | `aimiaobi:ListWritingStyles` | list |

完整接口目录见 [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md)。

## 典型工作流

```
1. RunStyleFeatureAnalysis  →  输入样本文本，获取文体特征分析（SSE 流式）
2. SaveStyleLearningResult  →  将分析结果（可人工修订）保存为自定义文体
3. ListStyleLearningResult / GetStyleLearningResult  →  查询已保存的文体
4. 在写作接口中引用 StyleKey 或文体 ID 进行仿写
5. DeleteStyleLearningResult  →  清理不再需要的自定义文体
```

## 关键参数说明

### 业务空间标识

> **注意**：不同接口使用的空间标识参数不一致。[RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md) 和 [ListWritingStyles](../../raw/_short/api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md) 使用 `WorkspaceId`（如 `llm-xxxxx`），而其余 CRUD 接口使用 `AgentKey`（如 `xxxxx_p_efm`）。调用时务必区分，传错会导致 403 NoPermission。

### RunStyleFeatureAnalysis

- **请求方式**：`POST /quanmiao/aimiaobi/runStyleFeatureAnalysis`
- **必填**：`WorkspaceId`（string）
- **可选输入**（二选一或组合）：
  - `Contents`（array\<string\>）：直接传入样本文本
  - `MaterialIds`（array\<integer\>）：引用素材库中已有文档的 ID
- **返回**：SSE 流式响应，包含 `Header`（Event/TaskId/SessionId）、`Payload.Output.Text`（分析结果）、`Payload.Usage`（token 用量）。`End=true` 表示输出完成。

### SaveStyleLearningResult

详细参数见 [SaveStyleLearningResult - 保存文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md)。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| AgentKey | string | 否 | 业务空间标识 |
| TaskId | string | 否 | 与 RunStyleFeatureAnalysis SSE 返回的 TaskId 保持一致 |
| AigcResult | string | 否 | 模型生成的分析内容 |
| RewriteResult | string | 否 | 用户修订后的内容（优先级高于 AigcResult） |
| StyleName | string | 否 | 保存后的文体名称 |
| CustomTextIdList | array\<long\> | 否 | 关联的自定义文本素材 ID |
| MaterialIdList | array\<long\> | 否 | 关联的素材库 ID |

### ListWritingStyles

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| Scene | string | 是 | 写作场景枚举：`market`（营销）、`government`（法定公文）、`custom`（自定义）、`media`（传媒）、`office`（事务公文） |
| MaxResults | integer | 否 | 最大返回数，默认 100 |
| NextToken | string | 否 | 分页 token |

返回的每个文体对象包含 `StyleKey`（唯一标识）、`StyleName`、`DistributeWriting`（是否支持分步写作）、`TemplateDefine`（模板字段定义）等。

### 分页模式差异

- **ListStyleLearningResult**：传统分页，使用 `Current`（页码）+ `Size`（每页条数，默认 10），返回 `Total`。
- **ListWritingStyles**：游标分页，使用 `MaxResults` + `NextToken`，返回 `TotalCount`。

## 使用方式

1. **OpenAPI Explorer 调试**：所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 中直接运行，自动生成 SDK 代码示例。
2. **RAM 授权**：在权限策略的 `Action` 中配置对应操作（如 `aimiaobi:RunStyleFeatureAnalysis`），资源类型为全部资源（`*`），无条件关键字和关联操作。
3. **iframe 嵌入**：全妙产品支持 iframe 集成方案，适用于需要在自有系统中嵌入文体仿写 UI 的场景。

## 限制与注意事项

- `RunStyleFeatureAnalysis` 为流式接口（SSE），客户端需支持流式读取；通过 `End` 字段判断输出是否结束。
- `SaveStyleLearningResult` 的所有参数均标记为非必填，但实际使用时至少应提供 `AgentKey` + `TaskId`（或 `AigcResult`）才能有效保存。
- `GetStyleLearningResult` 返回完整的素材详情（含文档解析文本、缩略图等），数据量可能较大，按需使用。
- 错误码统一参考 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。常见错误：`403 NoPermission` — 检查 WorkspaceId / AgentKey 是否正确赋值。

## 来源文档

- [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-style-imitation-writing)
- [ListStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-liststylelearningresult-6c5e1f83a5872222.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-liststylelearningresult)
- [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstylefeatureanalysis)
- [SaveStyleLearningResult - 保存文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savestylelearningresult)
- [DeleteStyleLearningResult - 删除自定义文体](../../raw/_short/api-aimiaobi-2023-08-01-deletestylelearningresul-6b84f0160aafcb9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletestylelearningresult)
- [GetStyleLearningResult - 获取文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-getstylelearningresult-5360d3dde2c4474f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getstylelearningresult)
- [ListWritingStyles - 获取写作文体列表](../../raw/_short/api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listwritingstyles)


