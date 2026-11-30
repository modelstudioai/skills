# world model api reference

世界模型 API 提供对多模态世界建模能力的程序化访问，支持场景理解、动态推演与行为生成等核心功能。当前以 HappyOyster 系列为主要实现，涵盖 Adventure（探索建模）、Directing（因果推演）和 Acting（具身动作生成）三类子能力。所有接口均基于 RESTful 设计，需通过 API Key 认证调用。

## 支持的模型/功能

- **Adventure 模型**：用于开放世界状态感知与环境演化建模，适用于游戏、仿真等长周期动态场景 [Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md)  
- **Directing 模型**：执行多步因果链推理与事件调度，支持条件干预与反事实推演 [Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md)  
- **Acting 模型**（邀测中）：生成符合物理约束与角色意图的连续动作序列，当前仅对白名单用户开放 [Acting Open API参考（邀测中）](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md)

> **注意**：Acting 模型文档中声明的 `max_action_steps=128` 与最新 SDK v0.4.2 实际返回的 `max_action_steps=64` 不一致，建议以运行时响应头 `X-Model-Limit` 字段为准。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `scene_id` | string | 是 | 场景唯一标识，由 Adventure 初始化后返回；Directing/Acting 调用必须复用同一 scene_id |
| `step_id` | integer | 否 | 当前推演步序号，用于幂等控制；若省略，服务端自动递增 |
| `context_ttl` | integer | 否 | 上下文保留时长（秒），范围 60–3600，默认 300；超时后关联 state 将被清理 |

## 使用方式

1. 首先调用 Adventure 接口初始化场景，获取 `scene_id` 和初始 `state_hash`  
2. 基于该 `scene_id` 调用 Directing 进行事件推演，或（如已获邀测权限）调用 Acting 生成动作  
3. 所有请求需携带 `Authorization: Bearer <API_KEY>` 及 `Content-Type: application/json`  
4. 建议在客户端缓存 `state_hash` 并在后续请求中通过 `If-Match` 头校验状态一致性  

## 限制和注意事项

- 单个 `scene_id` 最多支持 1000 步推演，超出后需新建场景  
- Adventure 与 Directing 接口 QPS 限流为 5，Acting 接口限流为 1（邀测期）  
- 输入 `scene_context` 字段最大长度为 8192 字符；超过将被截断且不报错  
- 若连续 3 次请求返回 `429 Too Many Requests`，需等待 60 秒冷却期，否则可能触发 IP 级临时封禁  
- 所有模型输出中的 `timestamp` 字段为服务端纳秒级时间戳，非客户端本地时间 [Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md)

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md)


