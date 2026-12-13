# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise clue mining

泛企业线索挖掘是百炼「全妙轻应用」系列下的一组 OpenAPI（产品码 `QuanMiaoLightApp`，版本 `2024-08-01`），用于按自定义标签体系对文本做结构化打标，典型场景是从对话、评论、工单等文本中挖掘销售/业务线索。该目录当前包含两个接口：`GenerateOutputFormat`（根据标签体系生成输出格式示例）与 `RunTagMiningAnalysis`（执行标签挖掘分析）。典型用法是先调用前者拿到 JSON 输出模板，再把模板作为 `outputFormat` 传给后者，保证模型输出可被程序稳定解析。

## 接口清单

参见 [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md)，目录下共 2 个 API：

| 接口 | 作用 | 请求路径 | RAM Action / 访问级别 |
| --- | --- | --- | --- |
| GenerateOutputFormat | 由标签体系生成输出格式示例（Prompt 片段） | `POST /{workspaceId}/quanmiao/lightapp/generateOutputFormat` | `quanmiaolightapp:GenerateOutputFormat` / none |
| RunTagMiningAnalysis | 对文本执行标签挖掘，返回打标结果与 token 用量 | `POST /{workspaceId}/quanmiao/lightapp/runTagMiningAnalysis` | `quanmiaolightapp:RunTagMiningAnalysis` / create |

两个接口均不支持资源级授权（资源类型为「全部资源」`*`），无条件关键字与关联操作。

## 关键参数

### 公共参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `workspaceId` | string（路径参数，必填） | 业务空间唯一标识，两个接口都必须传 |
| `businessType` | string（可选） | 业务类型，线索挖掘取 `clueMining` |
| `taskDescription` | string（可选） | 任务描述，如「给你一条待分析文本数据，请你按照标签体系来对数据进行打标。」 |
| `tags` | array&lt;object&gt; | 标签体系列表，元素含 `tagName`（标签名）、`tagDefinePrompt`（标签定义提示词）、`extraInfo`（额外信息） |
| `content` | string | 待分析文本 |

### GenerateOutputFormat 专有

- `tags`：**必填**，是生成输出格式的依据。
- `content`：可选。
- 返回 `data.outputFormat`：一段可直接拼进 Prompt 的字符串，形如「请直接以如下 JSON 格式输出，不要输出其他内容：{ "是否近期买房": "", ... }」。

完整字段与返回示例见 [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md)。

### RunTagMiningAnalysis 专有

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `content` | string | 是 | 待分析文本 |
| `tags` | array&lt;object&gt; | 否 | 标签体系列表 |
| `modelId` | string | 否 | 模型 ID，示例值 `qwen-max` |
| `outputFormat` | string | 否 | 输出格式约束，如 `请返回如下JSON格式，{"key1":"","key2":""}` |
| `apiKey` | string | 否 | 集成接入用的 API Key |

返回为 `header` + `payload` 结构：

- `header`：`event`（如 `task-finished`）、`sessionId`、`taskId`、`traceId`、`errorCode`、`errorMessage`。
- `payload.output.text`：模型输出文本（按 `outputFormat` 约束时应为 JSON 字符串）。
- `payload.usage`：`inputTokens` / `outputTokens` / `totalTokens`。
- 顶层 `requestId`。

字段与示例见 [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md)。

## 使用方式

推荐调用链：

1. 定义标签体系 `tags`（`tagName` + `tagDefinePrompt`，定义越明确打标越稳定）。
2. 调用 `GenerateOutputFormat`，取 `data.outputFormat`。
3. 调用 `RunTagMiningAnalysis`，传入相同的 `tags`、`taskDescription`、`content`，并把上一步结果作为 `outputFormat`。
4. 读取 `payload.output.text`，按 JSON 解析；用 `payload.usage` 做成本统计，用 `header.traceId` / `requestId` 做问题排查。

调试与 SDK：两个接口都可在 OpenAPI Explorer 中直接运行并自动生成 SDK 代码示例，免去手工签名：

- `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/GenerateOutputFormat`
- `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunTagMiningAnalysis`

响应结构差异需要注意：`GenerateOutputFormat` 是普通同步响应（`code` / `success` / `httpStatusCode` / `data`），而 `RunTagMiningAnalysis` 是 `header.event` 驱动的消息结构，客户端应以 `event == task-finished` 作为结束判据，不要按前者的 `success` 字段判断成功。

## 限制与注意事项

- **权限**：两个接口都返回 `403 NoPermission`（`You are not authorized to perform this action, Please check the assignment of the workspaceId.`）。优先核对 `workspaceId` 是否属于当前账号/RAM 用户已授权的业务空间。更多错误码见错误中心 `https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode`。
- **必填项不一致**：`tags` 在 `GenerateOutputFormat` 中必填、在 `RunTagMiningAnalysis` 中可选；`content` 反之。跨接口复用同一份请求体时会踩坑，建议分别构造。
- **输出可靠性**：`outputFormat` 只是 Prompt 级约束，模型仍可能输出多余文本，解析前应做容错（提取首个 JSON 对象 / 解析失败重试）。
- **模型选择**：文档仅给出 `modelId` 示例 `qwen-max`，未列出完整可选模型清单与默认值；`apiKey` 为「集成接入」场景参数，普通 OpenAPI 调用通常无需传入。

> **注意**：`workspaceId` 的示例值在两篇文档中不一致——[GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md) 写作 `llm-xxxxxxx`，而 [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md) 写作 `w-08a4a3ba7104917c`。请以控制台业务空间详情页实际展示的 ID 为准，不要照抄示例前缀。

> **注意**：`RunTagMiningAnalysis` 的「正常返回示例」中 `header.errorCode` 为 `AccessForbidden`、`errorMessage` 为「错误信息」，这是文档示例的占位内容而非成功态取值。实际成功响应中这两个字段应为空，判断成败请以 `header.event` 与错误码为准。

> **注意**：`GenerateOutputFormat` 的授权表中访问级别标为 `none`，`RunTagMiningAnalysis` 标为 `create`，与文档开头「取值为 Write/Read/List」的通用说明不一致。配置 RAM 策略时直接使用 Action 名称即可，不要依赖访问级别字段推断读写语义。

## 来源文档

- [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-clue-mining)
- [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-generateoutputformat)
- [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runtagmininganalysis)


