# agent development api quanmiaolightapp 2024 08 01 struct dir

本页汇总百炼「全妙轻应用系列」API（版本 `2024-08-01`）中定义的公共数据结构，供开发者在解析接口响应时参考。当前该版本的数据结构目录仅收录一个结构体 `ModelUsage`，用于描述单次调用的模型 token 用量，详见 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md)。数据结构本身不是可调用的接口，而是被各业务 API 的响应体引用的类型定义。

## 结构清单

| 结构体 | 类型 | 用途 |
| --- | --- | --- |
| `ModelUsage` | object | 模型用量统计（输入/输出/总 token 数） |

目录页 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) 中目前只链接了 `ModelUsage` 一项，没有其他公共结构体。

## ModelUsage 字段说明

`ModelUsage` 是一个 object，字段定义如下（来源：[ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md)）：

| 名称 | 类型 | 描述 | 示例值 |
| --- | --- | --- | --- |
| `inputTokens` | long | 模型输入 token 数 | 951 |
| `outputTokens` | long | 模型输出 token 数 | 13 |
| `totalTokens` | long | 总 token 数 | 964 |

要点：

- 三个字段均为 `long`（64 位整数），在 Java/Go 等语言中请使用 64 位整型接收，避免用 32 位 `int` 导致溢出。
- 从示例值可见 `totalTokens = inputTokens + outputTokens`（951 + 13 = 964），可据此做本地校验。
- 结构体本身在文档中未命名父字段（表中首行「名称」为空），实际 JSON 中的键名由引用它的接口决定，常见为 `usage` / `modelUsage`，需以具体接口的响应参数说明为准。

> **注意**：原文对 `totalTokens` 的描述写作「总 token 数据」，结合示例值应理解为「总 token 数」，属文档表述问题，不影响字段语义。

## 使用方式

1. 调用全妙轻应用系列 `2024-08-01` 版本的业务接口。
2. 从响应中取出用量对象，按 [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md) 的字段定义反序列化。
3. 将 token 数写入监控/计费统计，用于成本核算与限流观测。

响应片段示例（键名以实际接口为准）：

```json
{
  "usage": {
    "inputTokens": 951,
    "outputTokens": 13,
    "totalTokens": 964
  }
}
```

Java 侧的接收类型示意：

```java
public class ModelUsage {
    private Long inputTokens;
    private Long outputTokens;
    private Long totalTokens;
    // getters / setters
}
```

Python 侧建议做兜底取值，避免字段缺失时抛异常：

```python
usage = resp.get("usage") or {}
total = int(usage.get("totalTokens") or 0)
```

## 限制和注意事项

- **不包含模型清单**：本目录只定义用量结构，不声明支持哪些模型。模型能力与可选模型请查阅对应业务接口的请求参数说明，不要从 `ModelUsage` 推断模型范围。
- **不含计费信息**：结构中没有单价、计费单位、缓存命中 token 等字段，token 数不能直接换算为费用；如需拆分计费口径，需依赖账单或具体接口的其他返回字段。
- **字段可能缺省**：流式调用、命中缓存或调用失败等场景下，用量对象可能为空或部分字段缺失，解析时应做空值兜底，不要假设三个字段一定同时存在。
- **流式场景的累计语义未定义**：文档未说明流式返回中 `ModelUsage` 是增量还是累计值，接入前建议以实际返回数据验证，避免重复计数。
- **版本绑定**：结构定义属于 `2024-08-01` 版本，跨版本升级时需重新核对字段，不要复用旧版本的解析代码。

> **注意**：截至当前文档，[数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) 目录仅列出 `ModelUsage`。若线上接口返回了目录中未收录的结构体或字段，应以线上实际返回和最新官方文档为准，并考虑该目录页存在更新滞后。

## 来源文档

- [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-modelusage)
- [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-dir)


