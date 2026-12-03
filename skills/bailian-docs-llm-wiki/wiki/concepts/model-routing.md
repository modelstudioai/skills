# 模型路由与抽象层

模型路由与抽象层是百炼平台统一的模型调用中枢，它通过 `model_id` 将上层请求动态分发至适配的底层模型实例，并向上提供语义一致、模态无关的标准化接口，屏蔽模型类型（文本/视觉/语音/向量/全模态）、部署形态（同步/异步/实时流）、服务提供商及地域差异等复杂性。

## 在百炼平台的不同场景中，这个概念如何使用

- **统一 API 调用（Model Experience）**：所有模型请求均经由 `/v1/models/{model_id}/invoke` 入口，平台根据 `model_id` 自动识别模态类别（如 `qwen-max` → 文本、`wanx-v1` → 视觉）、匹配对应推理后端，并校验输入结构（`input.messages` / `input.image_url` / `input.audio_url`）是否合法。这是最核心的抽象落地形式。

- **CLI 工具链（Capabilities）**：`bl text chat`、`bl image generate` 等命令最终均转换为标准 `model_id + input + parameters` 请求，由 CLI 内置路由引擎解析 `--model` 参数，自动选择最优 Endpoint（如 Workspace 专属域名或 Prime 模式），并处理文件上传、异步轮询、流式解析等细节。

- **应用集成（Application Support）**：面向终端应用的 SDK（如 DashScope Python SDK）封装了同一套调用范式，开发者无需关心底层是调用 Qwen-VL 还是 Qwen-Omni-Realtime —— 只需传入正确 `model` 和符合模态要求的 `input`，抽象层自动完成协议适配、媒体流协商与错误归一化。

- **异步与实时场景（More about Models）**：对于长耗时任务（如视频生成）或低延迟交互（如实时语音对话），抽象层仍保持 `model_id` 作为唯一标识，但会将请求路由至专用异步任务队列或 AOQ 实时信令通道，并返回兼容的响应格式（`task_id` 或 `session_id`），对上层保持语义连续性。

- **模型治理与权限（Model Management）**：`model_id` 是权限、限流、监控的原子单位。平台通过 `model_id` 关联模型元信息、Workspace 级授权状态与 QPM/TPM 配额策略，确保路由行为始终受控于当前上下文的安全与资源边界。

## 关键参数和配置

| 参数名 | 位置 | 类型 | 必填 | 说明 |
|--------|------|------|------|------|
| `model_id` | Path / Query / Body | string | 是 | 模型唯一标识符，区分大小写且强绑定模态（如 `qwen-vl-plus` 不接受纯文本输入）；是路由决策的唯一依据 |
| `input` | Body | object | 是 | 模态敏感输入结构：文本用 `{"messages": [...]}`，视觉用 `{"image_url": "..."}`，语音用 `{"audio_url": "..."}`，向量用 `{"text": "..."}` 或 `{"texts": [...]}`；抽象层据此校验并转发 |
| `enable_streaming` / `stream` | Body / Query | boolean | 否 | 控制是否启用流式响应；仅对支持流式的模型生效（文本、部分语音），视觉/向量/异步任务不支持 |
| `workspace_id` | Header / Env / Config | string | 否（但推荐显式指定） | 用于解析 Workspace 专属 Endpoint，影响模型可见性、权限范围与配额归属；未指定则使用默认工作空间 |
| `parameters` | Body | object | 否 | 模型级超参，如 `temperature`（文本）、`seed`（视觉）、`sample_rate`（语音）；抽象层透传至后端，不做语义转换 |

> ⚠️ 注意：`model_id` 必须与输入模态严格匹配，否则返回 `400 InvalidInput`；临时文件 URL（如 `image_url`）有效期为 48 小时，且必须与调用 `model_id` 所属地域和 Workspace 一致。

## 面向开发者，简洁实用

- ✅ **只记一个入口**：无论调什么模型，都走 `POST /v1/models/{model_id}/invoke`（HTTP）或 `client.invoke_model(model_id=...)`（SDK）。
- ✅ **输入即所见**：按模态组织 `input` 字段，平台自动校验格式、转换协议、路由到正确服务。
- ✅ **流式开箱即用**：设 `enable_streaming=True`，响应即为 SSE 流；无需手动管理连接或解析二进制帧。
- ✅ **跨场景无缝迁移**：同一 `model_id` 在 CLI、SDK、HTTP、Agent Flow 中行为一致，参数语义完全对齐。
- ❌ **避免硬编码 Endpoint**：不要拼接 `https://dashscope.aliyuncs.com/...` 等过时地址；务必使用 `workspace_id` 解析的动态域名或 SDK 自动发现机制。
- ❌ **勿混用模态参数**：向文本模型传 `seed`、向视觉模型传 `messages` 会直接失败；参考各模态文档确认 `input` 结构与 `parameters` 合法性。

## 关联主题页

- [model experience](../guides/model-experience.md)
- [more about models](../api/more-about-models.md)
- [capabilities](../guides/capabilities.md)
- [model management](../api/model-management.md)
- [application support](../guides/application-support.md)


