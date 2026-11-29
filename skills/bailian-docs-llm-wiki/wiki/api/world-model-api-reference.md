# world model api reference

世界模型 API 提供面向游戏化、叙事交互场景的多模态推理与行为生成能力，支持剧情推演、角色调度、动作决策等核心功能。当前以 HappyOyster 系列为主要实现载体，涵盖 Adventure（剧情推演）、Directing（场景调度）和 Acting（角色动作生成）三类子服务。所有接口均基于 RESTful 设计，需通过 API Key 鉴权调用。

## 支持的模型/功能

- **Adventure 模型**：用于长周期剧情状态建模与分支推演，支持时间线锚定、因果链回溯及多结局概率预测。  
- **Directing 模型**：负责跨角色、跨场景的指令编排与资源协调，例如镜头切换、NPC 位置同步、环境状态广播等。  
- **Acting 模型**（邀测中）：生成细粒度角色行为序列（含肢体动作、语音节奏、微表情时序），当前仅对白名单用户开放。  
> **注意**：[Acting Open API参考（邀测中）](../../raw/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md) 中描述的 `action_duration_ms` 参数在 v2.3.1 版本后已弃用，实际应使用 `timing_profile` 字段替代；请以 [Adventure Open API参考](../../raw/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) 的参数规范为准。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `world_state_id` | string | 是 | 全局唯一世界快照 ID，由上一次响应返回或通过 `/state/init` 创建 |
| `context_window` | integer | 否 | 推理上下文长度（token），默认 4096，最大 8192（Adventure/Directing）或 2048（Acting） |
| `temperature` | number | 否 | 采样随机性，范围 [0.0, 1.5]，默认 0.7；Acting 模型建议 ≤ 0.4 以保障动作连贯性 |
| `response_format` | string | 否 | 可选 `json`（默认）或 `stream`（SSE 流式响应） |

## 使用方式

1. 初始化世界状态：`POST /v1/world/state/init`，传入初始场景描述与角色配置；  
2. 调用具体模型：如 `POST /v1/world/adventure/step` 或 `POST /v1/world/directing/plan`；  
3. 处理响应中的 `next_world_state_id`，用于后续连续调用。  
完整请求示例与错误码说明详见 [Directing Open API参考](../../raw/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md)。

## 限制和注意事项

- 单次请求最大输入长度为 16KB（UTF-8 编码），超长文本需预切分并启用 `stream` 模式；  
- Acting 模型暂不支持跨会话状态继承，每次调用必须显式传入完整角色状态快照；  
- 所有模型均禁止输入含 PII（个人身份信息）或真实地理坐标的数据，违反将触发自动拦截；  
- 世界状态快照有效期为 24 小时，过期后需重新初始化。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md)


