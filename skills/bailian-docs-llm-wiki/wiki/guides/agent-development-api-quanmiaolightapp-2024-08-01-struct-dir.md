# agent development api quanmiaolightapp 2024 08 01 struct dir

本文档描述百炼平台全妙轻应用系列 API（版本 `quanmiaolightapp-2024-08-01`）中使用的公共数据结构。当前该目录下定义了 `ModelUsage` 结构体，用于在 API 响应中返回模型调用的 token 用量信息。开发者可据此进行用量统计与计费核对。

## 支持的数据结构

根据 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) 目录页，当前版本仅包含一个公共结构：

| 结构名称 | 用途 |
| --- | --- |
| ModelUsage | 模型用量统计（输入/输出/总 token 数） |

## ModelUsage 字段说明

以下字段定义来自 [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md)：

| 字段名 | 类型 | 描述 | 示例值 |
| --- | --- | --- | --- |
| inputTokens | long | 模型输入 token 数 | 951 |
| outputTokens | long | 模型输出 token 数 | 13 |
| totalTokens | long | 总 token 数 | 964 |

**关键约束：**

- 所有字段均为 `long` 类型（64 位整数），解析时注意避免使用 32 位整型接收。
- `totalTokens = inputTokens + outputTokens`，可用于校验数据一致性。

## 使用方式

`ModelUsage` 作为嵌套对象出现在 API 响应的 JSON 结构中，典型示例：

```json
{
  "modelUsage": {
    "inputTokens": 951,
    "outputTokens": 13,
    "totalTokens": 964
  }
}
```

开发者可在调用全妙轻应用相关接口后，从响应体中提取该对象，用于：

1. **用量监控** — 累计各次调用的 token 消耗。
2. **成本估算** — 结合模型单价计算费用。
3. **调试排查** — 确认实际输入长度是否符合预期。

> **注意**：[数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) 原文中 `totalTokens` 的描述为"总 token 数据"，疑为笔误，实际含义应为"总 token 数"（即输入与输出之和）。以字段语义和示例值为准。

## 限制和注意事项

- 该结构仅反映单次 API 调用的 token 用量，不包含历史累计值；如需累计统计需自行聚合。
- 具体哪些 API 接口的响应中包含 `ModelUsage`，请参阅对应接口的返回值文档。
- 字段值为非负整数；若接口异常未产生有效推理，相关字段可能为 0 或缺省，建议做空值防御处理。

## 来源文档

- [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-dir)
- [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-modelusage)


