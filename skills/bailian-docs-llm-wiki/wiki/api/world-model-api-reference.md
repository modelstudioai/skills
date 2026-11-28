# world model api reference

世界模型 API 提供对多模态世界模拟能力的程序化调用，支持场景生成、角色行为编排与动态交互推演。当前以 HappyOyster 系列为主要实现，涵盖 Adventure（探索推演）、Directing（叙事调度）和 Acting（角色动作生成）三类核心能力。所有接口均通过 RESTful 方式提供，需使用平台颁发的 API Key 进行鉴权。

## 支持的模型/功能

- **Adventure 模型**：用于生成符合物理规律与逻辑约束的开放世界状态演化序列，适用于沙盒环境建模与因果链推理。  
- **Directing 模型**：负责多角色叙事节奏控制、事件触发条件判定与剧情分支调度，常用于交互式故事引擎。  
- **Acting 模型**（邀测中）：面向单角色的细粒度动作生成与微表情/姿态合成，依赖前置的场景与角色状态输入。  
> **注意**：Acting 模型当前仅对白名单用户开放，其输入 schema 与 Adventure/Directing 存在显著差异，详见 [原文标题](../../raw/model-api-reference/world-model-api-reference.md) 中的子链接说明。

## 关键参数

所有请求共用以下基础参数：

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `model` | string | 是 | 取值为 `happyoyster-adventure`、`happyoyster-directing` 或 `happyoyster-acting` |
| `input` | object | 是 | 模型特定输入结构，详见各子文档；其中 `scene_state` 和 `character_context` 为高频字段 |
| `max_steps` | integer | 否 | 最大演化步数（Adventure 默认 5，Directing 默认 1，Acting 不支持） |
| `temperature` | number | 否 | 采样随机性（0.0–1.0），仅 Adventure 与 Directing 支持 |

完整参数定义请参考 [原文标题](../../raw/model-api-reference/world-model-api-reference.md) 下挂载的各 OpenAPI 参考文档。

## 使用方式

1. 构造 POST 请求至 `https://dashscope.aliyuncs.com/api/v1/services/aigc/world-model/invoke`  
2. 设置 Header：`Authorization: Bearer <YOUR_API_KEY>`，`Content-Type: application/json`  
3. Body 示例（Adventure）：
```json
{
  "model": "happyoyster-adventure",
  "input": {
    "scene_state": {"location": "forest", "time_of_day": "dawn"},
    "goal": "find hidden cave"
  },
  "parameters": {"max_steps": 3}
}
```
调用细节与响应格式请严格遵循 [原文标题](../../raw/model-api-reference/world-model-api-reference.md) 所引述的各子文档规范。

## 限制和注意事项

- 单次请求最大 `input` 字符数为 8192；超过将返回 `400 Bad Request`  
- Acting 模型暂不支持流式响应，且 `max_steps` 参数会被忽略（强制为 1）  
- Adventure 与 Directing 的 `scene_state` 字段语义不同：前者描述物理环境快照，后者描述叙事上下文；混用将导致不可预测输出  
> **注意**：原始文档中 `happyoyster-directing-openapi-reference.md` 对 `narrative_depth` 参数的默认值描述（`2`）已过时，实际默认为 `1`，请以最新 OpenAPI Schema 为准。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md)


