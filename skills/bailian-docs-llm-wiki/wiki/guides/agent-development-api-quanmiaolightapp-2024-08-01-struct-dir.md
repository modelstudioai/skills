# agent development api quanmiaolightapp 2024 08 01 struct dir

本页汇总百炼「全妙轻应用系列」Agent 开发 API（版本 `2024-08-01`）参考文档中的**数据结构目录**，用于说明接口请求/响应中复用的复合对象定义。当前该目录下公开的结构体只有 `ModelUsage`，用于描述一次模型调用的 token 用量。开发者在解析接口返回的用量字段、做成本统计或配额监控时，可直接参照本页的字段定义。

## 结构目录概览

根据 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md)，`2024-08-01` 版本的数据结构目录当前仅包含一项：

| 结构体 | 用途 | 说明文档 |
| --- | --- | --- |
| `ModelUsage` | 模型用量（token 统计） | [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md) |

该目录属于 API 参考的公共定义部分，本身不是可调用接口；具体哪些接口返回该结构，需查阅对应接口的响应参数说明。

## 关键参数：ModelUsage

`ModelUsage` 是一个 `object` 类型，语义为「模型用量」，其成员字段如下（见 [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md)）：

| 名称 | 类型 | 描述 | 示例值 |
| --- | --- | --- | --- |
| （根对象） | object | 模型用量 | — |
| `inputTokens` | long | 模型输入 token 数 | 951 |
| `outputTokens` | long | 模型输出 token 数 | 13 |
| `totalTokens` | long | 总 token 数 | 964 |

要点：

- 三个字段均为 `long`（64 位整数），在 Java/Go 等语言中请使用 `long`/`int64` 接收，避免用 32 位整型截断长上下文场景下的大数值。
- 示例值满足 `inputTokens + outputTokens = totalTokens`（951 + 13 = 964），可据此做一致性校验。
- 结构体只统计 token 数量，不包含模型名称、计费金额、调用次数等信息；如需按模型维度聚合，需由调用方自行记录。

> **注意**：原文中 `totalTokens` 的描述写作「总 token 数据」，从示例值与上下文判断应为「总 token 数」，属文档措辞问题，字段语义不受影响。

## 使用方式

1. 调用全妙轻应用系列的相关接口后，从响应中取出用量对象。
2. 按上表字段名反序列化，例如（结构示意，外层字段名以具体接口文档为准）：

```json
{
  "inputTokens": 951,
  "outputTokens": 13,
  "totalTokens": 964
}
```

3. 典型用途：
   - **成本核算**：按 `inputTokens` / `outputTokens` 分别乘以对应单价累计。
   - **上下文优化**：监控 `inputTokens` 增长趋势，判断是否需要裁剪历史或压缩提示词。
   - **输出长度排查**：`outputTokens` 异常偏小时，结合接口的截断/结束原因字段定位问题。
4. 流式调用场景下，用量通常在最终事件中给出；建议以最终值为准，不要对中间增量做简单累加，以免重复计数。

## 限制和注意事项

- **结构覆盖有限**：目录中目前只公开 `ModelUsage`，其他请求/响应对象请查阅各接口自身的参数表，不要假设存在未文档化的结构体。
- **字段可能缺省**：调用失败、被安全拦截或未真正触发模型推理时，用量对象可能为空或字段缺失，解析时需做空值判断，默认按 0 处理。
- **不要硬编码示例值**：表中 951 / 13 / 964 仅为示例，实际值随输入长度与生成结果变化。
- **版本绑定**：本结构对应 API 版本 `2024-08-01`，升级版本时应重新核对 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) 目录是否有字段增删。
- **非计费凭据**：token 用量仅作统计参考，最终计费以账单为准（例如缓存命中、批处理等场景可能存在差异）。

## 来源文档

- [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-dir)
- [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-modelusage)


