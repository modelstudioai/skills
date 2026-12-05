# agent development ui agent

通义 UI Agent 是基于终端屏幕理解的多模态智能体方案，可操作手机、车机、电视、PC 等终端设备。它支持跨应用操作，无需训练即可即插即用，通过传入屏幕截图和任务指令，返回下一步应执行的操作动作（如点击、滑动）。本文档面向开发者，介绍其接口调用方式、关键参数与使用限制。

## 功能概述

UI Agent 接收当前设备的屏幕截图与自然语言任务指令，输出结构化的操作决策，包括思考过程（Thought）、动作说明（Explanation）和具体操作（Operation）。开发者据此在设备端执行动作，再将新截图回传，形成"感知—决策—执行"的闭环。

根据 [通义 UI Agent](../../raw/application-user-guide/agent-development/application-gallery/ui-agent.md) 的介绍，该能力以 Agent API 协议对外提供，目前版本号为 **V0.0.1**。详细接口定义见 [通义 UI Agent 接口文档](../../raw/application-user-guide/agent-development/application-gallery/ui-agent/ui-agent-api.md)。

支持的链路类型（`device_type`）：
- `mobile`：移动端链路
- `pc`：PC 端链路

## 基础信息

| 项目 | 值 |
| --- | --- |
| 版本号 | V0.0.1 |
| API Endpoint | `https://dashscope.aliyuncs.com/` |
| 请求地址 | `https://dashscope.aliyuncs.com/api/v2/apps/gui-owl/gui_agent_server` |
| app_id | 固定为 `gui-owl` |

**使用准备**：需先获取并配置 API Key。请求头必须包含：

| 字段 | 必选 | 说明 |
| --- | --- | --- |
| Authorization | 是 | `Bearer sk-xxxxxxxx`，控制台获取的 API Key |
| Content-Type | 是 | `application/json` |

## 关键参数

请求体核心结构为 `input[0].content[0].data.messages`，是一个单键值对对象数组。以下为通用关键字段：

| 字段 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| image | String | 是 | 屏幕截图路径（URL / OSS 地址） |
| instruction | String | 是 | 任务指令，Agent 需要完成的目标 |
| session_id | String | 是 | 关联历史操作的会话 ID，首次调用留空，后续填入返回值 |
| device_type | String | 是 | 链路类型：`mobile` 或 `pc` |
| pipeline_type | String | 是 | 框架类型，固定 `agent` |
| model_name | String | 是 | 模型名称，如 `pre-gui_owl_7b` |
| thought_language | String | 否 | 返回语言，如 `chinese` |
| param_list | Array | 是 | 额外参数，内含 `add_info` |
| add_info | String | 是 | 操作说明，可补充操作知识以提升准确率 |

> **注意**：`image` 字段在移动端描述为图片 URL（`http(s)://`），而 PC 端描述为"本地路径 / oss 地址"。实际调用示例中两端均使用 URL，请以有效的可访问 URL 为准。

### PC 端专属参数

PC 端链路采用多 Agent 协作架构，除通用参数外还支持以下字段（详见 [接口文档](../../raw/application-user-guide/agent-development/application-gallery/ui-agent/ui-agent-api.md)）：

| 字段 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| enable_reflector | Boolean | 否 | 是否启用反思 Agent |
| enable_notetaker | Boolean | 否 | 是否启用 memory Agent |
| worker_model | String | 是 | 决策 Agent 使用的模型 |
| manager_model | String | 是 | 规划 Agent 使用的模型 |
| reflector_model | String | 是 | 反思 Agent 使用的模型 |
| notetaker_model | String | 是 | Memory Agent 使用的模型 |

> **注意**：PC 端将 `worker_model`、`manager_model`、`reflector_model`、`notetaker_model` 均标记为"必选"，但 `enable_reflector` / `enable_notetaker` 为可选开关。当对应 Agent 未启用时相关模型字段是否仍必填，原文未明确说明，建议实测确认。

## 使用方式

### 移动端请求示例

```bash
curl --location --request POST 'https://dashscope.aliyuncs.com/api/v2/apps/gui-owl/gui_agent_server' \
--header 'Authorization: Bearer sk-' \
--header 'Content-Type: application/json' \
--data-raw '{
  "app_id": "gui-owl",
  "input": [
    {
      "role": "user",
      "content": [
        {
          "type": "data",
          "data": {
            "messages": [
              { "image": "http://" },
              { "instruction": "打开微博" },
              { "session_id": "" },
              { "device_type": "mobile" },
              { "pipeline_type": "agent" },
              { "model_name": "pre-gui_owl_7b" },
              { "thought_language": "chinese" },
              { "param_list": [ { "add_info": "" } ] }
            ]
          }
        }
      ]
    }
  ]
}'
```

### 多轮调用流程

1. 首次调用 `session_id` 留空，传入初始截图与指令。
2. 从响应中取出 `session_id`，并解析 `Operation` 在设备端执行动作。
3. 截取执行后的新屏幕，携带同一 `session_id` 再次请求，直至任务完成。

Python 调用可参考接口文档中的完整示例，核心是通过 `response_data['session_id']` 保存会话状态并在后续请求中复用。

### 响应结构

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | String | 请求 ID |
| session_id | String | 会话 ID，用于多轮关联 |
| output[0].code | String | 业务状态码，`200` 表示成功 |
| output[0].content.data.Thought | String | 思考内容 |
| output[0].content.data.Explanation | String | 动作说明 |
| output[0].content.data.Operation | String | 操作动作，如 `Click (144, 248, 144, 248)` |
| usage | Dict | token 消耗（input_tokens / output_tokens） |

响应示例（节选）：

```json
{
  "output": [
    {
      "code": "200",
      "content": [
        {
          "data": {
            "Explanation": "Swipe up from the bottom of the screen to open the app drawer.",
            "Operation": "Swipe (512, 708, 512, 353)",
            "Thought": "To achieve the user's request ..."
          },
          "type": "data"
        }
      ],
      "status": "Success"
    }
  ],
  "session_id": "7c86289e-127a-4edf-8055-5727489aef49",
  "usage": { "input_tokens": 0, "output_tokens": 0 }
}
```

## 限制与注意事项

- **单条输入**：`input` 列表目前固定为单条；`content` 数组当前版本只处理第一个元素，其余忽略。
- **会话关联**：多轮操作依赖 `session_id`，务必正确保存并回传，否则历史操作无法关联。
- **操作坐标**：`Operation` 返回的是基于截图像素的坐标（如 `Click`、`Swipe`），设备端执行时需保证截图分辨率与实际屏幕一致。
- **add_info 提升准确率**：对于复杂任务，建议在 `add_info` 中补充分步操作说明，帮助 Agent 更准确地决策。
- **版本早期**：当前为 V0.0.1，接口字段与行为可能随版本调整。

> **注意**：接口文档中 PC 端请求示例在原始文档中被截断（`pipeline_type` 后内容缺失），完整的 PC 端请求体请以最新官方文档为准。

## 来源文档

- [通义 UI Agent](../../raw/application-user-guide/agent-development/application-gallery/ui-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/ui-agent)
- [通义 UI Agent](../../raw/application-user-guide/agent-development/application-gallery/ui-agent/ui-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/ui-agent-api)


