# agent development api quanmiaolightapp 2024 08 01 struct dir

本页汇总全妙轻应用系列 API（版本 `2024-08-01`）中使用的公共数据结构定义。这些结构体在多个接口的请求和响应中被复用，开发者可在此查阅各字段的类型、含义及示例值。当前已收录的结构体为 **ModelUsage**，用于描述模型调用的 token 用量信息。

---

## 支持的数据结构

根据 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) 目录页，当前版本包含以下结构体：

| 结构体名称 | 用途 |
|---|---|
| **ModelUsage** | 描述单次模型调用的 token 消耗量 |

后续如有新增结构体，将在该目录页同步更新。

---

## ModelUsage 详细说明

[ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md) 是一个 object 类型的结构体，用于返回模型推理过程中的 token 用量统计。字段定义如下：

| 字段名 | 类型 | 描述 | 示例值 |
|---|---|---|---|
| `inputTokens` | long | 模型输入 token 数 | `951` |
| `outputTokens` | long | 模型输出 token 数 | `13` |
| `totalTokens` | long | 总 token 数（输入 + 输出） | `964` |

### 关键参数说明

- **inputTokens**：包含 system [prompt](prompt.md)、用户消息、上下文等所有送入模型的 token 总量。
- **outputTokens**：模型生成的回复内容所消耗的 token 数。
- **totalTokens**：等于 `inputTokens + outputTokens`，可用于计费和配额监控。

> **注意**：`totalTokens` 的原始文档描述为"总 token 数据"，实际语义应为"总 token 数"，即输入与输出之和。开发时请以 `inputTokens + outputTokens` 的计算结果为准进行校验。

---

## 使用方式

`ModelUsage` 通常嵌套在 API 响应的顶层或 `usage` 字段中返回。典型的响应片段示例：

```json
{
  "usage": {
    "inputTokens": 951,
    "outputTokens": 13,
    "totalTokens": 964
  }
}
```

开发者可通过解析该结构实现：

1. **用量监控**：累计 `totalTokens` 跟踪调用成本。
2. **限流判断**：结合账户配额，判断是否接近 token 上限。
3. **性能分析**：对比 `inputTokens` 与 `outputTokens` 的比例，优化 [prompt](prompt.md) 长度。

具体哪些接口返回 `ModelUsage`，请参阅 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) 所在层级的 API 参考文档。

---

## 限制和注意事项

- 所有 token 字段类型为 **long**（64 位整数），在 JavaScript 等语言中需注意大数精度问题。
- `ModelUsage` 仅反映单次调用的用量，不包含重试或流式传输中的中间状态统计。
- 该结构体的字段可能随 API 版本迭代扩展，建议做好未知字段的兼容处理。

## 来源文档

- [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-dir)
- [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-modelusage)


