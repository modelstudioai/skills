# agent development api aimiaobi 2023 08 01 dir wonderful pen sty 910fa6942f5fa0c3

妙笔（AiMiaoBi）文体仿写 API 目录提供了一组用于文体特征分析、自定义文体管理和写作文体查询的接口，属于百炼平台全妙解决方案产品的一部分。开发者可通过这些接口实现"学习样本文本风格 → 保存自定义文体 → 在写作中复用"的完整流程。所有接口均基于 AiMiaoBi 2023-08-01 版本，支持通过 OpenAPI Explorer 在线调试和自动生成 SDK 代码。

## 接口总览

本目录包含以下 6 个接口，覆盖文体仿写的核心生命周期：

| 接口 | 功能 | RAM Action | 访问级别 |
|------|------|------------|----------|
| [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md) | 对输入文本进行文体特征分析（流式输出） | `aimiaobi:RunStyleFeatureAnalysis` | get |
| [SaveStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md) | 保存文体学习分析结果为自定义文体 | `aimiaobi:SaveStyleLearningResult` | create |
| [GetStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-getstylelearningresult-5360d3dde2c4474f.md) | 获取单条文体学习分析结果详情 | `aimiaobi:GetStyleLearningResult` | get |
| [ListStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-liststylelearningresult-6c5e1f83a5872222.md) | 分页获取文体学习分析结果列表 | `aimiaobi:ListStyleLearningResult` | list |
| [DeleteStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-deletestylelearningresul-6b84f0160aafcb9d.md) | 删除指定自定义文体 | `aimiaobi:DeleteStyleLearningResult` | delete |
| [ListWritingStyles](../../raw/_short/api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md) | 按场景获取系统预置写作文体列表 | `aimiaobi:ListWritingStyles` | list |

## 典型使用流程

```
1. RunStyleFeatureAnalysis  ──→  输入样本文本，获得文体特征分析（SSE 流式）
         │
         ▼
2. SaveStyleLearningResult  ──→  将分析结果保存为自定义文体（可修订后保存）
         │
         ▼
3. ListStyleLearningResult / GetStyleLearningResult  ──→  查询已保存的文体
         │
         ▼
4. 在写作接口中引用自定义文体 StyleKey 进行仿写
         │
         ▼
5. DeleteStyleLearningResult  ──→  不再需要时删除自定义文体
```

`ListWritingStyles` 独立于上述流程，用于查询系统内置文体（如营销、公文、传媒等场景）。

## 关键参数说明

### 业务空间标识

> **注意**：不同接口使用了不同的业务空间标识参数名。`RunStyleFeatureAnalysis` 和 `ListWritingStyles` 使用 **WorkspaceId**（如 `llm-2setzb9x4ewsd`），而 `ListStyleLearningResult`、`GetStyleLearningResult`、`DeleteStyleLearningResult`、`SaveStyleLearningResult` 使用 **AgentKey**（如 `xxxxx_p_efm`）。两者均为必填（SaveStyleLearningResult 中 AgentKey 标记为非必填，但实际调用时建议传入）。请根据具体接口文档确认所需参数。

### RunStyleFeatureAnalysis 请求参数

- **WorkspaceId**（string，必填）：百炼业务空间 ID
- **Contents**（array\<string\>，选填）：自定义样本文本集合，直接传入待分析的文本内容
- **MaterialIds**（array\<integer\>，选填）：素材库 ID 集合，引用已上传到素材库的文档

请求方式为 `POST /quanmiao/aimiaobi/runStyleFeatureAnalysis`，返回为 SSE 流式结构，包含 `Header`（事件元信息、TaskId、SessionId）和 `Payload`（Output.Text + Usage token 统计）。通过 `End=true` 判断输出完成。

### SaveStyleLearningResult 请求参数

- **TaskId**（string）：与 RunStyleFeatureAnalysis 返回的 TaskId 保持一致
- **AigcResult**（string）：AIGC 生成的分析内容
- **RewriteResult**（string）：用户修订后的内容（可选，用于人工校正）
- **StyleName**（string）：保存后的文体名称
- **CustomTextIdList** / **MaterialIdList**（array\<long\>）：关联的素材引用

### ListWritingStyles 请求参数

- **WorkspaceId**（string，必填）
- **Scene**（string，必填）：写作场景枚举值
  - `market` — 营销写作
  - `government` — 法定公文
  - `custom` — 自定义写作
  - `media` — 传媒类
  - `office` — 事务公文
- **MaxResults** / **NextToken**：游标分页参数

返回的每个文体对象包含 `StyleKey`（唯一标识）、`StyleName`、`DistributeWriting`（是否支持分步骤写作）、`TemplateDefine`（模板字段定义，含级联字段、枚举、校验规则等）。

### 分页模式差异

- `ListStyleLearningResult`：传统页码分页（`Current` + `Size`，默认每页 10 条）
- `ListWritingStyles`：游标分页（`MaxResults` + `NextToken`）

## 权限与鉴权

所有接口的资源类型均为"全部资源"（`*`），不支持资源级授权。需在 RAM 策略中授予对应的 `aimiaobi:<ActionName>` 权限。无额外条件关键字或关联操作要求。

常见错误码：HTTP 403 `NoPermission` — 通常由 WorkspaceId 赋值错误或 RAM 权限不足导致。

## 限制和注意事项

1. **流式接口**：`RunStyleFeatureAnalysis` 采用 SSE 流式返回，客户端需支持流式读取；其他接口为标准 JSON 响应。
2. **iframe 嵌入**：全妙产品支持 iframe 嵌入方式集成，具体方案参见客户对接文档。
3. **素材类型**：`GetStyleLearningResult` 返回的素材详情中，`DocType` 支持 pdf、word、url、image 四种类型；图片类型的 `TextContent` 为空，缩略图通过 `ThumbnailInBase64` 字段返回。
4. **共享属性**：素材的 `ShareAttr` 按位存储——第 1 位表示业务空间内共享，第 2 位表示租户内共享，第 3 位表示系统范围共享。
5. **调试工具**：所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 中直接调试，免去手动签名计算。

## 来源文档

- [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-style-imitation-writing)
- [ListStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-liststylelearningresult-6c5e1f83a5872222.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-liststylelearningresult)
- [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstylefeatureanalysis)
- [DeleteStyleLearningResult - 删除自定义文体](../../raw/_short/api-aimiaobi-2023-08-01-deletestylelearningresul-6b84f0160aafcb9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletestylelearningresult)
- [SaveStyleLearningResult - 保存文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savestylelearningresult)
- [ListWritingStyles - 获取写作文体列表](../../raw/_short/api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listwritingstyles)
- [GetStyleLearningResult - 获取文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-getstylelearningresult-5360d3dde2c4474f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getstylelearningresult)


