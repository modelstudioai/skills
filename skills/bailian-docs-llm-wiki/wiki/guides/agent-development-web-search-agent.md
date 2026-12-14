# agent development web search agent

千问联网检索 Agent 是百炼平台提供的官方应用，具备实时全网信息检索、权威来源筛选及多轮追问能力。它支持文本与多模态输入，通过流式 API 提供低延迟的结构化回答，适用于需要高时效性和准确性的智能问答场景。

## 核心功能与配置

该 Agent 允许开发者在控制台进行精细化配置，主要包含检索策略、生成样式及多模态支持：

*   **检索增强**：支持开启“智能改写”以优化匹配度，“网页深度阅读”以提升精度（但增加耗时），以及“指定检索范围”实现精准优先搜索 [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md)。
*   **执行策略**：提供 `standard`（默认）、`agentic`（强制边想边搜）和 `turbo`（极速模式）三种策略，也可通过 `forced_search` 参数强制触发联网检索。
*   **多模态支持**：支持图片理解与检索。单次对话最多上传 10 张图片，单张大小限制 4MB，格式支持 JPG/PNG/WebP/BMP/JPE。
*   **输出特性**：可配置引用角标、百度百科词条链接、相关视频插入及推荐追问问题。

## API 接入与关键参数

所有接口均基于 DashScope HTTP 协议，服务接入点为 `https://dashscope.aliyuncs.com/api/v2/apps/` [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md)。调用前需获取 API Key，且目前仅百炼默认业务空间的 Key 拥有权限。

### 生成对话 (Chat Completions)

这是核心交互接口，请求路径为 `POST /web-search-agent/chat/completions`。

**关键请求参数说明：**

| 参数名 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `stream` | bool | 是 | **必须设为 true**。当前版本仅支持流式响应，非流式请求将失败。 |
| `input.messages` | array | 是 | 对话历史，角色枚举值为 `user` 和 `assistant`。 |
| `parameters.agent_options.agent_id` | string | 是 | 应用 ID，需在控制台发布后获取。 |
| `parameters.agent_options.agent_version` | string | 是 | 应用版本号。 |
| `parameters.agent_options.location` | object | 否 | 位置信息对象，包含 `province`, `city`, `district`, `longitude`, `latitude` 等字段，用于本地生活类检索。 |
| `parameters.agent_options.enable_citation` | bool | 否 | 是否透出引用信息。 |
| `parameters.agent_options.enable_text_image_mixed` | bool | 否 | 是否开启图文并茂生成。 |

> **注意**：API 请求中传入的动态参数会直接覆盖控制台应用配置中的对应状态值。例如，若控制台关闭了引用，但 API 中设置 `enable_citation: true`，则最终结果将包含引用。

### 多模态文件操作

为了获得更流畅的多模态问答体验，建议先通过文件接口将图片上传至 OSS，再在对话中使用 URL [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md)。

流程如下：
1.  **申请上传地址**：调用 `/file/upload/apply` 获取预签名 URL。
2.  **执行上传**：使用 `PUT` 方法将文件上传至返回的 `upload_url`。
3.  **回调确认**：调用 `/file/upload/callback` 确认上传状态。
4.  **获取信息/删除**：可通过 `/file/info/get` 查询状态或 `/file/delete` 清理资源。

## 响应结构与工具调用

响应采用流式 JSON 格式，核心字段位于 `output.choices[].message`。开发者需关注以下特殊字段以解析复杂逻辑：

*   **思考过程**：`reasoning_content` 字段包含模型的中间推理步骤。
*   **工具调用状态**：当 Agent 调用外部工具时，`extra.step` 字段会显示具体工具名称，如 `tool_calling_search`（联网搜索）、`tool_calling_visit`（网页阅读）、`tool_calling_poi_search`（周边搜索）等 [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md)。
*   **图文并茂数据**：若开启图文混合，消息内容中会穿插 `<img>` 标签，同时 `additional_kwargs.extra_json` 中包含完整的图片元数据（URL、标题、尺寸等）。

## 计费与限制

*   **计费模式**：按量后付费，自 2026 年 7 月 3 日起正式收费。基础联网检索费用为 22 元/千次，增值服务（如百科词条、图片视频检索、本地生活卡片）单独计费 [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md)。
*   **测试消耗**：控制台配置页面的测试行为同样计入调用次数并产生费用。
*   **错误处理**：常见错误包括 `InvalidParameter`（参数校验失败）、`LoadConfig.Error`（应用配置加载失败，请检查 `agent_id` 和发布状态）以及 `ProcessTimeout.Error`（内部超时，建议重试） [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md)。

## 来源文档

- [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-guide)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api)
- [官方应用-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent)
- [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md) · [官网](https://help.aliyun.com/zh/model-studio/service-access-point)
- [API概览](../../raw/_short/web-search-agent-api-overview-4402c32ee9e36409.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-overview)
- [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat)
- [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat-multimodal-file)
- [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-error-code)


