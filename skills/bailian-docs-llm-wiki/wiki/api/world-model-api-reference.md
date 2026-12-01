# world model api reference

世界模型 API 提供对多模态世界建模能力的程序化访问，支持场景理解、动态推演与交互式内容生成。当前以 HappyOyster 系列模型为核心，覆盖 Adventure（探索推演）、Directing（叙事编排）两类稳定开放的能力，Acting（角色行为生成）处于邀测阶段。所有接口均通过 RESTful 方式调用，需使用平台颁发的 API Key 进行鉴权。

## 支持的模型与功能

- **Adventure 模型**：面向环境感知与因果推演，适用于物理空间建模、事件链预测等任务。详见 [Adventure Open API参考](../../raw/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md)。
- **Directing 模型**：面向叙事结构生成与多角色协同调度，支持剧本草稿生成、镜头语言建议、节奏控制等。详见 [Directing Open API参考](../../raw/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md)。
- **Acting 模型（邀测中）**：面向单角色细粒度行为建模，当前仅限白名单用户调用。功能细节与接入方式请参阅 [Acting Open API参考（邀测中）](../../raw/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md)。

> **注意**：原始文档中未明确说明 Acting 模型是否支持流式响应，但 [Directing Open API参考](../../raw/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md) 明确要求 `stream=false`；若在 Acting 接口中尝试启用 `stream=true`，将返回 400 错误——此不一致需以实际接口行为为准。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `model` | string | 是 | 取值为 `happyoyster-adventure`、`happyoyster-directing` 或 `happyoyster-acting`（后者需邀测权限） |
| `input` | object | 是 | 输入数据结构，格式依模型而异（详见各子文档） |
| `temperature` | number | 否 | 控制输出随机性，范围 `[0.0, 1.0]`，默认 `0.7`（Adventure/Directing）或 `0.5`（Acting） |
| `max_tokens` | integer | 否 | 最大输出 token 数，上限为 `2048`（Adventure）、`4096`（Directing）、`1024`（Acting） |

## 使用方式

1. 构造 POST 请求至 `https://dashscope.aliyuncs.com/api/v1/services/aigc/world-model/invoke`  
2. 在 `Authorization` Header 中传入 `Bearer <YOUR_API_KEY>`  
3. Body 使用 JSON 格式，包含 `model` 和 `input` 字段（其他参数可选）  
4. 解析响应体中的 `output` 字段获取结果；错误时检查 `code` 与 `message` 字段  

示例请求（Adventure）：
```json
{
  "model": "happyoyster-adventure",
  "input": {
    "scene": "森林边缘，黄昏，有雾，地面潮湿",
    "goal": "判断是否适合露营"
  }
}
```

## 限制和注意事项

- 单次请求 `input` 总长度（含文本与结构化字段）不得超过 8192 字符；超出将返回 `400 Bad Request`。
- 每个 API Key 默认 QPS 限制为 5，QPD 为 1000；如需提升，请提交配额申请。
- Acting 模型暂不支持图像输入，且 `input` 中 `character_state` 字段为必填项（即使为空对象 `{}`），否则报错；该约束未在 [Adventure Open API参考](../../raw/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) 中体现，属 Acting 特有要求。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md)


