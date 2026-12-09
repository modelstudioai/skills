# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise clue mining

泛企业线索挖掘是百炼平台全妙轻应用系列（QuanMiaoLightApp）下的一组 API，用于从非结构化文本中按自定义标签体系提取结构化信息。该 API 组属于 `2024-08-01` 版本，包含两个接口：**GenerateOutputFormat**（获取输出格式示例）和 **RunTagMiningAnalysis**（执行标签挖掘分析），典型工作流为先调用前者生成 JSON 输出模板，再将其传入后者完成实际分析。

---

## 接口总览

| 接口 | 用途 | HTTP 方法 & 路径 |
|---|---|---|
| GenerateOutputFormat | 根据标签体系生成推荐的 JSON 输出格式 | `POST /{workspaceId}/quanmiao/lightapp/generateOutputFormat` |
| RunTagMiningAnalysis | 对文本执行标签挖掘，返回结构化结果 | `POST /{workspaceId}/quanmiao/lightapp/runTagMiningAnalysis` |

详细接口定义参见 [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md)。

---

## 关键参数说明

### 公共参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `workspaceId` | string | 是 | 业务空间唯一标识，路径参数 |
| `businessType` | string | 否 | 业务类型，线索挖掘场景填 `clueMining` |
| `taskDescription` | string | 否 | 任务描述，引导模型理解打标意图 |
| `tags` | array\<object\> | 见下文 | 标签体系列表，每个对象含 `tagName`、`tagDefinePrompt`、`extraInfo` |

### GenerateOutputFormat 特有参数

- **`tags`**：必填。需传入完整标签体系以生成对应输出格式。
- **`content`**：选填。可传入样本文本辅助格式生成。

返回的 `data.outputFormat` 字段为一段提示词字符串，内含推荐 JSON 结构，可直接用于下游调用。完整参数与返回结构见 [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md)。

### RunTagMiningAnalysis 特有参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `content` | string | **是** | 待分析文本 |
| `modelId` | string | 否 | 指定推理模型，如 `qwen-max` |
| `outputFormat` | string | 否 | 输出格式约束，建议填入 GenerateOutputFormat 返回值 |
| `apiKey` | string | 否 | 集成接入的 API 密钥 |
| `tags` | array\<object\> | 否 | 标签体系列表 |

返回结构采用 `header` + `payload` 模式，`payload.output.text` 为模型输出的打标结果文本，`payload.usage` 包含 token 消耗统计。完整参数与返回结构见 [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md)。

---

## 推荐使用流程

```text
1. 定义标签体系 (tags)
       │
       ▼
2. 调用 GenerateOutputFormat
   → 获取 data.outputFormat（JSON 模板提示词）
       │
       ▼
3. 调用 RunTagMiningAnalysis
   ├─ content = 待分析文本
   ├─ tags = 标签体系
   └─ outputFormat = 步骤 2 的返回值
       │
       ▼
4. 解析 payload.output.text 中的 JSON 结果
```

---

## 授权与鉴权

两个接口均通过 RAM 权限策略控制访问：

| 接口 | RAM Action | 访问级别 |
|---|---|---|
| GenerateOutputFormat | `quanmiaolightapp:GenerateOutputFormat` | none |
| RunTagMiningAnalysis | `quanmiaolightapp:RunTagMiningAnalysis` | create |

资源类型均为全部资源（`*`），不支持资源级授权。可通过 [OpenAPI Explorer](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/) 在线调试并自动生成 SDK 代码。

---

## 限制与注意事项

- **workspaceId 必须正确赋值**：两个接口在 workspaceId 无效时均返回 HTTP 403 / `NoPermission`。
- **tags 必填性差异**：GenerateOutputFormat 中 `tags` 为必填，RunTagMiningAnalysis 中 `tags` 为选填——若省略标签体系，需确保 `taskDescription` 或 `outputFormat` 已充分描述打标需求。
- **返回结构不一致**：GenerateOutputFormat 返回扁平结构（`code` / `data` / `success`），RunTagMiningAnalysis 返回事件式结构（`header.event` / `payload`）。集成时需分别处理。

> **注意**：RunTagMiningAnalysis 的正常返回示例中 `header.errorCode` 值为 `"AccessForbidden"`，这与成功响应的语义矛盾，疑为文档示例错误。实际开发中应以 `header.event == "task-finished"` 且无错误码作为成功判断依据。

- **模型选择**：`modelId` 仅在 RunTagMiningAnalysis 中可指定（示例值 `qwen-max`），GenerateOutputFormat 不支持该参数。
- **Token 计费**：RunTagMiningAnalysis 返回 `usage` 对象（`inputTokens` / `outputTokens` / `totalTokens`），可用于成本监控；GenerateOutputFormat 不返回 token 用量。

## 来源文档

- [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-clue-mining)
- [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-generateoutputformat)
- [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runtagmininganalysis)


