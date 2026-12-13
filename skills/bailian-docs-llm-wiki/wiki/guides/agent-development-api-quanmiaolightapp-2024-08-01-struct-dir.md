# agent development api quanmiaolightapp 2024 08 01 struct dir

本页汇总百炼「全妙轻应用系列」API（版本 `2024-08-01`）参考文档中的**数据结构目录**，用于说明接口请求/响应中复用的复合对象定义。当前该目录下仅收录一个结构体 `ModelUsage`，用于描述单次调用的模型 token 用量。开发者在解析接口返回、做用量统计与成本核算时，可直接参照本页字段定义。

## 结构目录总览

根据 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) 页面，`2024-08-01` 版本的结构目录当前包含：

| 结构体 | 类型 | 用途 |
| --- | --- | --- |
| `ModelUsage` | object | 模型用量（token 计数） |

> **注意**：目录页当前仅列出 `ModelUsage` 一项，不代表接口返回中不存在其他嵌套对象。以具体 API 的响应参数说明为准；若接口文档引用了目录中未列出的结构，应视为文档收录不完整。

## ModelUsage 字段说明

字段定义来自 [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md)：

| 名称 | 类型 | 描述 | 示例值 |
| --- | --- | --- | --- |
| （根节点） | object | 模型用量 | — |
| `inputTokens` | long | 模型输入 token 数 | 951 |
| `outputTokens` | long | 模型输出 token 数 | 13 |
| `totalTokens` | long | 总 token 数 | 964 |

要点：

- 三个字段均为 `long`（64 位整数），Java/Go 侧请使用 `long`/`int64`，避免用 32 位整型接收。
- 示例值满足 `inputTokens + outputTokens = totalTokens`（951 + 13 = 964），可作为解析自检的参考关系。
- 结构中**不包含**模型名称、缓存命中 token、思考（reasoning）token 等细分维度；如需按模型或按 token 类型拆分统计，需自行在调用侧记录。

> **注意**：原文对 `totalTokens` 的描述写作「总 token 数据」，结合示例值判断应为「总 token 数」，属文档笔误，不影响字段语义。

## 使用方式

`ModelUsage` 是数据结构定义，不能单独调用，需配合全妙轻应用系列的具体 API 使用。典型响应片段（字段外层名称以实际接口返回为准）：

```json
{
  "ModelUsage": {
    "inputTokens": 951,
    "outputTokens": 13,
    "totalTokens": 964
  }
}
```

解析建议：

1. **做空值兜底**：结构体字段在异常、超时或提前终止的调用中可能缺失或为 0，累加前先判空。
2. **按调用累加**：单次返回只代表本次调用的用量；多轮会话或批量任务需在业务侧自行求和。
3. **流式场景取末帧**：若接口以流式返回，用量信息通常只在最后一个数据块中给出，中间帧不要重复累加。
4. **对账口径**：以接口返回的 token 数为准做统计，不要用本地分词器估算值替代计费口径。

## 限制与注意事项

- **版本绑定**：本结构属于 `2024-08-01` 版本，跨版本不保证字段兼容；升级 API 版本时需重新核对 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) 目录。
- **只读语义**：`ModelUsage` 为服务端返回的统计结果，不可作为请求参数传入以控制用量或成本。
- **非计费凭据**：token 用量仅反映模型消耗，最终账单还可能受计费单位、免费额度、折扣等因素影响。
- **字段扩展**：后续可能新增字段，反序列化时请忽略未知字段（如 Jackson 关闭 `FAIL_ON_UNKNOWN_PROPERTIES`），避免升级后解析失败。
- 完整字段与示例值请以 [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md) 原文为准。

## 来源文档

- [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-dir)
- [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-modelusage)


