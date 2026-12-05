# agent development api quanmiaolightapp 2024 08 01 struct dir

本页面汇总全妙轻应用（QuanMiaoLightApp）API 版本 `2024-08-01` 的数据结构定义，供开发者在调用接口时参考请求与响应中的复合类型。当前该版本公开的数据结构为 `ModelUsage`，用于描述单次调用的模型 token 用量统计。完整目录见 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md)。

## 支持的数据结构

| 结构名称 | 用途 |
| --- | --- |
| ModelUsage | 返回模型调用的输入、输出及总 token 用量 |

目前 `2024-08-01` 版本的结构目录中仅列出 `ModelUsage` 一项，其他接口的出入参字段请参考对应 API 的独立文档。

## ModelUsage 字段说明

`ModelUsage` 是一个 object 类型，表示一次模型调用的用量信息。详细定义参见 [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md)。

| 字段名 | 类型 | 描述 | 示例值 |
| --- | --- | --- | --- |
| inputTokens | long | 模型输入 token 数 | 951 |
| outputTokens | long | 模型输出 token 数 | 13 |
| totalTokens | long | 总 token 数 | 964 |

### 关键参数说明

- **inputTokens**：本次请求中被模型消费的输入 token 数量，包含 prompt、上下文以及系统指令等所有输入内容。
- **outputTokens**：模型生成的输出 token 数量，通常对应 completion 部分。
- **totalTokens**：输入与输出 token 之和，可用于计费核对与配额监控。示例中 `951 + 13 = 964`，符合累加关系。

> **注意**：原始文档中 `totalTokens` 的描述为"总 token 数据"，从示例值推断应为"总 token 数"，即 `inputTokens + outputTokens`。使用时建议以实际返回值为准。

## 使用方式

`ModelUsage` 通常作为 API 响应体中的一个子对象出现，用于向调用方回传本次推理的资源消耗。典型使用场景包括：

1. **用量统计**：将每次响应的 `totalTokens` 累加，得到会话或任务级别的 token 消耗。
2. **成本核算**：结合模型单价，按 `inputTokens` 与 `outputTokens` 分别计费。
3. **限流与告警**：当 `totalTokens` 接近上下文窗口上限时触发截断或分片策略。

解析示例（伪代码）：

```json
{
  "usage": {
    "inputTokens": 951,
    "outputTokens": 13,
    "totalTokens": 964
  }
}
```

字段类型为 `long`，在 Java/Go 等语言中请使用 64 位整型接收，避免大数值溢出；在 JavaScript 中若担心超过 `Number.MAX_SAFE_INTEGER`，可考虑以字符串或 BigInt 处理。

## 限制和注意事项

- 本结构仅反映**单次调用**的用量，多轮对话或流式响应需由调用方自行聚合。
- 字段命名采用 lowerCamelCase，序列化/反序列化时注意与 SDK 默认命名策略保持一致。
- 结构目录当前只包含 `ModelUsage`，如需其他复合类型（如消息体、工具调用结果等），请查阅具体 API 的入参/出参章节，不要假设它们在此目录中定义。
- 版本标识 `2024-08-01` 属于 API 版本号而非发布日期，升级 API 版本时字段可能变化，请以对应版本的 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) 目录为准。

## 来源文档

- [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-dir)
- [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-modelusage)


