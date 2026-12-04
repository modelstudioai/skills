# decision model

决策模型是阿里云百炼提供的一类专用模型，通过 System One 协议在单次前向推理中同时返回分类、评分与是非判断结果。与传统生成式大模型不同，决策模型面向结构化判定场景，输出包含概率分布与置信度信息，适用于需要快速、确定性决策的业务流程。

## 支持的模型与功能

根据 [决策模型](../../raw/model-api-reference/decision-model.md) 文档，百炼平台当前提供的决策模型资源包括：

- **决策模型 API**：基于 System One 协议调用，一次前向即可返回以下三类结果：
  - **分类**（classification）：将输入归入预定义类别
  - **评分**（scoring）：对输入进行数值评分
  - **是非判断**（yes/no judgment）：对命题给出布尔判定
- 每类结果均附带**概率分布**与**置信度**，便于下游系统做阈值过滤或多级决策。

具体的模型版本、上下文长度限制、定价及限流策略，参见 [decision-model 模型信息](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md)。

## 关键参数

决策模型通过 System One 协议交互，核心关注点包括：

| 参数维度 | 说明 |
|---------|------|
| 协议 | System One（非标准 Chat Completion 协议） |
| 输出结构 | 分类标签 + 评分值 + 是非判断，各附概率分布与置信度 |
| 上下文限制 | 因模型版本而异，详见模型列表页 |
| 限流 | 按模型粒度配置，具体 QPS/TPM 见模型信息文档 |

> **注意**：System One 协议与百炼平台其他模型使用的 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)不同，接入时请确认使用正确的 endpoint 和请求格式，避免混用导致调用失败。

## 使用方式

1. **查阅模型列表**：在 [决策模型](../../raw/model-api-reference/decision-model.md) 总览页确认可用的模型 ID 及其能力范围。
2. **构造请求**：按照 System One 协议规范组装输入，指定所需的决策类型（分类 / 评分 / 是非判断）。
3. **解析响应**：从返回结果中提取对应字段，结合置信度做业务侧阈值判断。
4. **集成上线**：根据限流配额做好并发控制与降级策略。

详细请求/响应 schema 请参考决策模型 API 参考文档。

## 限制和注意事项

- **协议差异**：决策模型使用 System One 协议，不能直接套用 Chat Completion SDK 的默认调用方式。
- **单次前向**：所有决策结果在一次推理中返回，不支持[流式输出](../concepts/streaming-output.md)。
- **模型版本管理**：stable 版本与非 stable 版本的能力和限制可能不同，生产环境建议锁定 stable 版本。
- **置信度解读**：概率分布反映模型内部确信程度，不等同于业务准确率，上线前应结合标注数据做校准评估。

## 来源文档

- [决策模型](../../raw/model-api-reference/decision-model.md)


