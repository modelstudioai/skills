# agent development ui agent

通义 UI Agent 是基于终端屏幕理解的多模态智能体方案，支持对手机、车机、电视、PC 等终端进行跨应用操作，无需训练即可使用。开发者通过 DashScope API 传入屏幕截图和任务指令，Agent 返回具体的操作动作（点击、滑动等），逐步完成任务。当前版本为 V0.0.1，提供移动端（Mobile）和 PC 端两条链路。

## 支持的模型与功能

根据 [通义 UI Agent 接口文档](../../raw/application-user-guide/agent-development/application-gallery/ui-agent/ui-agent-api.md)，UI Agent 的核心能力包括：

- **多终端支持**：`device_type` 可设为 `mobile` 或 `pc`，分别对应移动端和桌面端链路。
- **跨应用操作**：Agent 可在不同应用间切换执行任务，如"在去哪儿旅行中查询火车票"。
- **会话关联**：通过 `session_id` 将多次调用串联为一个连续任务流。
- **PC 端增强能力**：PC 链路额外支持反思 Agent（`enable_reflector`）和记忆 Agent（`enable_notetaker`），可为决策、规划、反思、记忆四个子 Agent 分别指定模型。

当前可用模型名称为 `pre-gui_owl_7b`。

## 关键参数

### 公共参数

| 参数 | 类型 | 必选 | 说明 |
|------|------|------|------|
| `app_id` | String | 是 | 固定值 `gui-owl` |
| `image` | String | 是 | 当前屏幕截图的 URL（HTTP/HTTPS 或 OSS 地址） |
| `instruction` | String | 是 | 任务指令，描述需要完成的操作 |
| `session_id` | String | 是 | 首次调用传空字符串，后续填入返回值中的 `session_id` |
| `device_type` | String | 是 | `mobile` 或 `pc` |
| `pipeline_type` | String | 是 | 固定值 `agent` |
| `model_name` | String | 是 | 模型名称，如 `pre-gui_owl_7b` |
| `thought_language` | String | 否 | 思考语言，如 `chinese`（仅 Mobile 链路） |
| `add_info` | String | 是 | 操作补充说明，可提供分步操作知识辅助 Agent 决策 |

### PC 端专属参数

| 参数 | 类型 | 必选 | 说明 |
|------|------|------|------|
| `worker_model` | String | 是 | 决策 Agent 使用的模型 |
| `manager_model` | String | 是 | 规划 Agent 使用的模型 |
| `reflector_model` | String | 是 | 反思 Agent 使用的模型 |
| `notetaker_model` | String | 是 | 记忆 Agent 使用的模型 |
| `enable_reflector` | Boolean | 否 | 是否启用反思 Agent |
| `enable_notetaker` | Boolean | 否 | 是否启用记忆 Agent |

> **注意**：PC 端链路中 `reflector_model` 和 `notetaker_model` 标记为必选，但对应的 `enable_reflector` / `enable_notetaker` 为可选开关。实际使用时建议确认：当开关关闭时这两个模型字段是否仍需传入，[原始接口文档](../../raw/application-user-guide/agent-development/application-gallery/ui-agent/ui-agent-api.md) 未明确说明此行为。

## 使用方式

### 前置准备

1. 获取并配置阿里云百炼平台的 API Key。
2. 准备目标设备的屏幕截图，上传至可访问的 URL。

### 请求格式

**Endpoint**：`POST https://dashscope.aliyuncs.com/api/v2/apps/gui-owl/gui_agent_server`

**请求头**：

```
Authorization: Bearer sk-xxxxxxxxxxxxxxxxxxxx
Content-Type: application/json
```

**请求体示例（Mobile）**：

```json
{
  "app_id": "gui-owl",
  "input": [{
    "role": "user",
    "content": [{
      "type": "data",
      "data": {
        "messages": [
          {"image": "https://example.com/screenshot.png"},
          {"instruction": "打开微博"},
          {"session_id": ""},
          {"device_type": "mobile"},
          {"pipeline_type": "agent"},
          {"model_name": "pre-gui_owl_7b"},
          {"thought_language": "chinese"},
          {"param_list": [{"add_info": ""}]}
        ]
      }
    }]
  }]
}
```

### 响应结构

成功响应的核心字段位于 `output[0].content[0].data`：

| 字段 | 说明 | 示例 |
|------|------|------|
| `Thought` | Agent 的思考过程 | "用户想打开微博，图标在主屏第一行…" |
| `Explanation` | 动作的自然语言解释 | "Tap on the Weibo app icon…" |
| `Operation` | 具体操作及坐标 | `Click (144, 248, 144, 248)` |

顶层还返回 `session_id`（用于后续调用）和 `usage`（token 消耗统计）。

### 多轮调用流程

1. 首次调用：`session_id` 传空，获取返回的 `session_id` 和操作指令。
2. 在设备上执行返回的操作，截取新的屏幕截图。
3. 后续调用：带上 `session_id` 和新截图，重复直到任务完成。

详细的全链路调用示例参见 [通义 UI Agent](../../raw/application-user-guide/agent-development/application-gallery/ui-agent.md) 及其子页面。

## 限制和注意事项

- **单条输入限制**：`input` 数组和 `content` 数组当前均只处理第一个元素，多余元素会被忽略。
- **图片要求**：`image` 必须为有效的 HTTP/HTTPS URL 或 OSS 地址，不支持 Base64 内联。
- **版本状态**：当前为 V0.0.1 早期版本，接口可能发生变更。
- **`add_info` 的作用**：合理填写分步操作提示可显著提升 Agent 的操作准确率，建议在复杂任务中提供。
- **PC 端多模型架构**：PC 链路采用四 Agent 协作架构（决策 / 规划 / 反思 / 记忆），需分别为每个 Agent 指定模型，调用成本和复杂度高于 Mobile 链路。

## 来源文档

- [通义 UI Agent](../../raw/application-user-guide/agent-development/application-gallery/ui-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/ui-agent)
- [通义 UI Agent](../../raw/application-user-guide/agent-development/application-gallery/ui-agent/ui-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/ui-agent-api)


