# world model api reference

世界模型 API 提供面向游戏化、叙事交互场景的多模态推理与行为生成能力，支持剧情推演、角色调度、动作决策等核心功能。当前以 HappyOyster 系列为主要实现载体，涵盖 Adventure（剧情推演）、Directing（场景调度）和 Acting（角色动作生成）三类子服务。所有接口均基于 RESTful 设计，需通过 API Key 鉴权调用。

## 支持的模型/功能

- **Adventure 模型**：用于长周期剧情状态建模与分支推演，支持时间线锚定、因果链回溯及多结局概率预测。  
- **Directing 模型**：负责跨角色、跨场景的指令编排与资源协调，例如镜头切换、NPC 位置同步、环境状态广播等。  
- **Acting 模型**（邀测中）：生成细粒度角色行为序列（含肢体动作、语音节奏、微表情时序），当前仅对白名单用户开放。  
> **注意**：[Acting Open API参考（邀测中）](../../raw/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md) 中描述的 `action_duration_ms` 参数在 v2.3.0 后已弃用，实际应使用 `timing_profile` 字段替代；请同步参考 [Adventure Open API参考](../../raw/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) 的版本兼容说明。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `world_state_id` | string | 是 | 全局唯一世界状态快照 ID，由上一次响应返回或通过 `/state/init` 创建 |
| `context_window` | integer | 否 | 推理上下文窗口长度（单位：token），默认 4096，最大 8192（[Directing Open API参考](../../raw/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md) 明确限制） |
| `response_format` | string | 否 | 可选 `json` 或 `stream`；流式响应仅支持 Acting 模型 |

## 使用方式

1. 初始化世界状态：`POST /v1/world/state/init`，传入初始场景描述与角色配置；  
2. 调用具体模型：如 `POST /v1/world/adventure/step`（Adventure）、`POST /v1/world/directing/plan`（Directing）；  
3. 持续更新：每次请求需携带上一轮返回的 `world_state_id`，确保状态一致性。  
所有端点均要求 `Content-Type: application/json` 与 `Authorization: Bearer <API_KEY>`。

## 限制和注意事项

- 单次请求最大输入长度为 16384 字符（含 JSON 结构开销）；  
- Adventure 模型单次推演最多返回 3 个高置信度分支，超出部分需显式指定 `top_k`；  
- Acting 模型暂不支持跨会话状态恢复，`world_state_id` 有效期为 15 分钟；  
- 若遇到 `429 Too Many Requests`，需按 `Retry-After` 响应头重试，而非指数退避——该行为与 [Adventure Open API参考](../../raw/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) 中的限流策略一致。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md)


