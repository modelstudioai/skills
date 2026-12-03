# world model api reference

世界模型 API 提供对多模态世界模拟能力的程序化访问，支持动态场景生成、角色行为编排与交互式叙事控制。当前以 HappyOyster 系列为主要实现，涵盖 Adventure（探索）、Directing（导演）和 Acting（表演）三类核心能力。所有接口均通过 RESTful 方式调用，需使用平台颁发的 API Key 进行鉴权。

## 支持的模型/功能

- **Adventure 模型**：用于生成开放世界环境、地理拓扑与事件驱动的探索逻辑，适用于游戏引擎集成或沙盒仿真。  
- **Directing 模型**：提供高层叙事调度能力，如镜头切换、节奏控制、多角色协同指令编排。  
- **Acting 模型**（邀测中）：支持细粒度角色动作、微表情、语音韵律等实时表演生成，当前仅限白名单用户调用。  
  > **注意**：[Acting Open API参考（邀测中）](../../raw/model-api-reference/world-model-api-reference.md) 中标注的“预计 Q3 全量开放”已过期，实际开放时间请以 [Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) 的最新公告为准。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `model` | string | 是 | 取值为 `happyoyster/adventure`、`happyoyster/directing` 或 `happyoyster/acting`（后者需权限） |
| `input` | object | 是 | 场景上下文输入，结构依模型类型而异；详见 [Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md) 的 `input.schema` 定义 |
| `stream` | boolean | 否 | 是否启用流式响应，默认 `false`；仅 `adventure` 和 `directing` 模型支持 |

## 使用方式

1. 构造 POST 请求至 `https://dashscope.aliyuncs.com/api/v1/services/aigc/world-model`  
2. 设置请求头：`Authorization: Bearer <YOUR_API_KEY>`，`Content-Type: application/json`  
3. 在请求体中传入 `model` 和 `input` 字段（示例见 [Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) 的 cURL 片段）  
4. 解析响应中的 `output` 字段，其结构与所选模型强相关，不具跨模型通用性  

## 限制和注意事项

- 单次请求 `input` 总长度上限为 8192 tokens（按模型内部 tokenizer 计算）；超长输入将被截断且不报错。  
- Acting 模型暂不支持 `stream=true`，启用后将返回 400 错误。  
- 所有模型均不支持跨会话状态保持；若需连续交互，请在 `input` 中显式携带历史摘要。  
- 当前无全局 rate limit，但单个 `model` 实例有独立 QPS 限制（默认 5 QPS），超出将返回 `429 Too Many Requests`。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md)


