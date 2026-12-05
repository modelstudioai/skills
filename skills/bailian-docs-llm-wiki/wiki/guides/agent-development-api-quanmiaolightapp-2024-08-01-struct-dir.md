# agent development api quanmiaolightapp 2024 08 01 struct dir

本页面汇总全妙轻应用（QuanMiaoLightApp）API 版本 `2024-08-01` 的数据结构定义，供开发者在调用相关接口时参考请求与响应中的复合类型。当前该目录仅包含一个数据结构 `ModelUsage`，用于描述单次调用的模型 token 用量统计。完整索引见 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md)。

## 支持的数据结构

| 结构名称 | 用途 | 所属 API 版本 |
| --- | --- | --- |
| ModelUsage | 返回模型调用的 token 消耗明细 | QuanMiaoLightApp 2024-08-01 |

目前 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) 目录下只列出 `ModelUsage` 一项，其他接口的入参/出参多为基本类型或内联对象，未单独抽象为公共结构。

## 关键参数：ModelUsage

`ModelUsage` 是一个 object 类型，表示模型用量。字段定义如下（来源：[ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md)）：

| 字段 | 类型 | 说明 | 示例值 |
| --- | --- | --- | --- |
| inputTokens | long | 模型输入 token 数 | 951 |
| outputTokens | long | 模型输出 token 数 | 13 |
| totalTokens | long | 总 token 数（input + output） | 964 |

> **注意**：原始文档中 `totalTokens` 的描述写作"总 token 数据"，从示例值（951 + 13 = 964）可判断其实际含义为"总 token 数"，属于文档措辞瑕疵，使用时以数值语义为准。

## 使用方式

`ModelUsage` 通常作为全妙轻应用各业务接口响应体中的子对象出现，用于计费核对与用量监控。典型处理流程：

1. 调用 QuanMiaoLightApp 2024-08-01 版本的业务 API（如文本生成、摘要等）。
2. 从响应 JSON 中定位 `ModelUsage` 字段（具体路径以各接口文档为准）。
3. 读取 `inputTokens` / `outputTokens` / `totalTokens`，写入日志或计量系统。

示例响应片段（示意）：

```json
{
  "RequestId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "Data": { "...": "..." },
  "ModelUsage": {
    "inputTokens": 951,
    "outputTokens": 13,
    "totalTokens": 964
  }
}
```

字段类型均为 `long`，在 Java/Go 等强类型语言中请使用 64 位整型接收，避免大上下文场景下溢出。详细字段约束请参考 [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md)。

## 限制和注意事项

- **版本绑定**：本结构属于 `2024-08-01` 版本，跨版本调用时字段可能变化，升级 SDK 前需比对结构差异。
- **非必返字段**：并非所有接口都会返回 `ModelUsage`；流式（SSE）响应中通常仅在最后一帧或结束事件中携带完整用量，中间帧可能缺失或为累计值，需按接口文档处理。
- **计数口径**：token 数由后端模型 tokenizer 决定，不同模型的切分规则不同，不能直接跨模型对比 `totalTokens`。
- **精度**：使用 `long`（int64）解析，勿用 `int32` 或浮点数，防止长文本场景精度丢失。
- **计费一致性**：如需与账单对账，应以服务端返回的 `ModelUsage` 为准，本地估算仅供参考。

## 来源文档

- [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-dir)
- [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-modelusage)


