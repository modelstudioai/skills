# agent development web search agent

千问联网检索 Agent 是百炼平台提供的官方应用，具备实时全网信息检索、多源数据筛选及权威引用追溯能力。该 Agent 支持文本与多模态（图像理解）交互，适用于需要高时效性、高精度知识问答的场景，开发者可通过 API 集成实现场景化对话与智能决策辅助。

## 核心功能与支持模型

千问联网检索 Agent 基于 DashScope HTTP 协议提供服务，主要包含以下核心能力：

*   **联网知识检索**：自动筛选权威来源并提炼要点，支持追溯引用与多轮追问。
*   **多模态交互**：支持输入图片进行理解与检索，输出结果可包含图文混排内容及相关视频素材。
*   **场景增强**：提供本地生活 POI 检索、百度百科词条关联等垂直领域增强功能。

详细的功能配置与应用开通流程请参考 [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md)。

## 关键参数与配置

在调用 API 或配置应用时，需重点关注以下参数类别：

### 1. 基础鉴权与接入
*   **API Key**：必须使用百炼**默认业务空间**所属的 API Key 才有调用权限（邀测期间限制）。
*   **服务接入点**：目前仅支持华北2（北京）地域，公网地址为 `https://dashscope.aliyuncs.com/api/v2/apps/`。

### 2. 请求参数 (`parameters.agent_options`)
在生成对话接口中，以下参数用于控制 Agent 行为：

| 参数名 | 类型 | 说明 |
| :--- | :--- | :--- |
| `agent_id` | string | **必填**。应用 ID，需在控制台创建并发布后获取。 |
| `agent_version` | string | **必填**。应用版本号。 |
| `stream` | bool | **必填**。当前版本仅支持流式响应，必须设为 `true`。 |
| `agent_policy` | string | 执行策略。可选值：`standard` (默认), `agentic` (边想边搜), `turbo` (极速模式)。 |
| `forced_search` | bool | 是否强制搜索。开启时忽略 `agent_policy` 中的非标准策略，直接触发联网。 |
| `enable_citation` | bool | 是否透出引用信息（数字角标）。 |
| `enable_text_image_mixed` | bool | 是否开启图文并茂生成。 |
| `location` | object | 位置信息对象，包含 `province`, `city`, `longitude`, `latitude` 等，用于本地生活类检索。 |

> **注意**：请求中提供的动态参数会直接覆盖应用配置页面中的状态值。若未在请求中指定，则沿用控制台配置的默认值。

### 3. 计费规则
自 2026 年 7 月 3 日起正式收费，采用按量后付费模式。费用根据实际使用的服务类型分别计算，包括基础联网检索、检索词条、检索图片/视频、本地生活卡片及图片理解等增值服务。具体价格表详见 [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md) 中的“计量计费”章节。

## 使用方式

### 1. 应用创建与发布
1.  登录阿里云百炼控制台，进入应用广场找到“千问联网检索Agent”。
2.  点击“前往开通”，完成应用创建。
3.  在“我的应用”中进行配置（基础信息、检索配置、策略配置、生成配置）。
4.  测试无误后点击**发布**，获取 `agent_id` 和 `agent_version`。

### 2. API 调用示例
所有接口均遵循 DashScope 标准 HTTP 协议。以下是生成对话的核心请求结构：

```http
POST /web-search-agent/chat/completions HTTP/1.1
Host: dashscope.aliyuncs.com
Authorization: Bearer <YOUR_API_KEY>
Content-Type: application/json

{
  "input": {
    "messages": [
      {"role": "user", "content": "杭州今天的天气怎么样？"}
    ]
  },
  "parameters": {
    "agent_options": {
      "agent_id": "aid-xxx",
      "agent_version": "v1",
      "stream": true,
      "enable_citation": true
    }
  }
}
```

### 3. 多模态文件上传流程
若需进行图片理解问答，建议先通过文件接口将图片上传至 OSS，再在对话中使用 URL。流程如下：
1.  **申请上传地址**：调用 `/file/upload/apply` 获取预签名 URL。
2.  **执行上传**：使用 PUT 方法将文件上传至返回的 URL。
3.  **回调确认**：调用 `/file/upload/callback` 通知服务端上传完成。
4.  **获取信息**：调用 `/file/info/get` 获取文件的预览 URL 和状态。

完整的 Python SDK 调用示例及接口定义请参考 [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md)。

## 限制与注意事项

*   **流式响应限制**：当前版本 `stream` 参数必须为 `true`，不支持非流式同步调用。
*   **图片上传限制**：单次最多支持上传 10 张图片，单张文件大小上限为 4MB，支持格式包括 JPG/JPEG、PNG、WebP、BMP、JPE。
*   **错误处理**：常见错误码如 `InvalidParameter` (参数校验失败)、`NotFound` (资源不存在或无权限)、`ProcessTimeout.Error` (深度搜索超时)。遇到内部错误时，请记录 `request_id` 以便排查。详细错误码对照表见 [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md)。
*   **工具调用状态解析**：在流式响应中，需监听 `output.choices[].message.extra.step` 字段来识别当前处于规划 (`planning`)、生成 (`generating`) 还是工具调用 (`tool_calling_xxx`) 阶段。由于模型原因，`step_change` 可能为空，建议使用持久化的 `step` 标志进行状态判断。

## 来源文档

- [官方应用-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent)
- [API概览](../../raw/_short/web-search-agent-api-overview-4402c32ee9e36409.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-overview)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api)
- [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-guide)
- [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md) · [官网](https://help.aliyun.com/zh/model-studio/service-access-point)
- [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat)
- [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-error-code)
- [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat-multimodal-file)


