# agent development api quanmiaolightapp 2024 08 01 struct dir

本文档描述百炼平台全妙轻应用系列 API（版本 `2024-08-01`）中使用的公共数据结构。当前该目录下定义了 `ModelUsage` 结构体，用于在 API 响应中返回模型调用的 token 用量信息。开发者可据此进行用量统计与计费核对。

## 支持的数据结构

根据 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) 目录页，当前版本包含以下结构：

| 结构名称 | 用途 |
|---|---|
| ModelUsage | 模型用量统计 |

## ModelUsage 字段说明

`ModelUsage` 是一个 object 类型，包含以下字段（详见 [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md)）：

| 字段名 | 类型 | 描述 | 示例值 |
|---|---|---|---|
| `inputTokens` | long | 模型输入 token 数 | 951 |
| `outputTokens` | long | 模型输出 token 数 | 13 |
| `totalTokens` | long | 总 token 数 | 964 |

### 关键参数说明

- **inputTokens**：本次请求中发送给模型的 prompt 所消耗的 token 数量。
- **outputTokens**：模型生成的回复内容所消耗的 token 数量。
- **totalTokens**：`inputTokens + outputTokens` 的总和，用于快速判断单次调用的整体消耗。

## 使用方式

`ModelUsage` 作为嵌套对象出现在全妙轻应用系列各 API 的响应体中。典型用法：

```json
{
  "modelUsage": {
    "inputTokens": 951,
    "outputTokens": 13,
    "totalTokens": 964
  }
}
```

开发者可在接收到响应后，读取该结构中的字段进行日志记录、用量监控或成本分析。

> **注意**：原始文档中 `totalTokens` 的描述为"总 token 数据"，疑为笔误，实际含义应为"总 token 数"（即 inputTokens 与 outputTokens 之和）。以实际接口返回值为准。

## 限制和注意事项

1. 所有 token 计数字段类型为 `long`，在高并发或长文本场景下注意使用 64 位整数接收，避免溢出。
2. 该结构仅反映单次 API 调用的用量，如需累计统计需自行聚合。
3. 具体哪些 API 接口的响应中包含 `ModelUsage`，请参阅 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) 所属的 API 参考文档中各接口的响应参数说明。

## 来源文档

- [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-dir)
- [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-modelusage)


