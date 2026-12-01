# Qwen系列模型、扩展模型与模型详情对比

本文档面向百炼平台开发者，系统梳理 Qwen 系列基础大模型、专用扩展模型（如 OCR、Deep-Research、GUI-Plus、Intent-Detect）及实时/异步等增强能力模型的技术特性与调用差异。对比目的在于帮助开发者在实际项目中快速完成**协议选型、模型匹配、SDK适配与部署规划**，避免因协议不兼容、地域限制、参数错配或 SDK 支持缺失导致集成失败或功能降级。

---

## 关键维度对比表

| 维度 | Qwen 系列基础模型（`qwen4-max`, `qwen3.8-plus`, `qwen3-vl-plus` 等） | 扩展专用模型（`qwen-deep-research`, `qwen3.5-ocr`, `gui-plus`, `tongyi-intent-detect-v3`） | 实时/异步增强模型（`Qwen-Omni-Realtime`, `Qwen-Audio-Realtime`, 文生图/视频任务） |
|------|--------------------------------------------------------------------|----------------------------------------------------------------------------------------|----------------------------------------------------------------------------------|
| **输入格式** | • OpenAI Chat：`messages[]`（含 `user`/`system`/`assistant`）<br>• Anthropic Messages：结构化 `content[]`（支持 `text`/`image`/`video`/`thinking`）<br>• DashScope：`input`（文本）或 `multimodal_input`（多模态） | • `qwen-deep-research`：强制 `messages[]` + `output_format` 参数<br>• `qwen-ocr`/`gui-plus`：支持图像 URL 或 base64，需配合 `min_pixels`/`max_pixels`<br>• `intent-detect`：纯文本 `input`，**必须含 system 指令**（如 `"Response in INTENT_MODE."`） | • 实时模型：通过 AOQ SDK 接入原始音视频帧流（PCM/H.264）<br>• 异步模型：先上传文件获取临时 OSS URL，再提交 `task` 请求（含 `file_url` 字段） |
| **输出格式** | • 同步接口：标准 JSON（`choices[0].message.content` 或 `content[]`）<br>• 流式响应：SSE chunk（OpenAI/Anthropic 格式）或 DashScope 自定义格式 | • `qwen-deep-research`：分阶段流式响应（含 `phase`/`status` 字段，如 `WebResearch`, `typing`）<br>• `ocr`/`gui-plus`：结构化 JSON（含 `text`, `boxes`, `tools` 等）<br>• `intent-detect`：[函数调用](../concepts/function-calling.md)格式（`{"name": "xxx", "arguments": {...}}`）或纯标签字符串 | • 实时模型：AOQ 事件流（`onAudioFrame`, `onTextResult`, `onSessionUpdated`）<br>• 异步模型：轮询 `/tasks/{id}` 或接收 HTTP/MQ 回调（含 `result_url`, `status`, `error_code`） |
| **支持模型** | • 全量 Qwen 主干模型（`qwen4-*`, `qwen3.*`, `qwen-vl-*`）<br>• 第三方直供模型（`deepseek-v4.1-flash`, `kimi-k3.1-pro`, `glm-5.3`）*仅限北京地域* | • `qwen-deep-research`（仅北京）<br>• `qwen3.5-ocr` / `qwen-vl-ocr`（多地域）<br>• `gui-plus`（多地域，高分辨率需显式启用）<br>• `tongyi-intent-detect-v3`（多地域，含免费额度） | • `Qwen-Omni-Realtime` / `Qwen-Audio-Realtime`（需 AOQ SDK）<br>• 文生图（`wanx-image-generation`）、文生视频（`wanx-video-generation`）等异步任务模型 |
| **API 端点** | • OpenAI 兼容：`/{workspace}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions`<br>• Anthropic 兼容：`/{workspace}.cn-beijing.maas.aliyuncs.com/apps/anthropic/v1/messages`<br>• DashScope 原生：`/{workspace}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/text-generation/generation` | • `qwen-deep-research`：DashScope 专属 endpoint（`/api/v1/services/aigc/qwen-deep-research/generation`），**仅 Python SDK 支持**<br>• OCR/GUI/Intent：OpenAI 兼容 `/chat/completions` 或 DashScope `/multimodal-generation`（依模型文档而定） | • 实时模型：AOQ SDK 初始化连接（无传统 HTTP endpoint）<br>• 异步模型：`/api/v1/tasks`（创建） + `/api/v1/tasks/{id}`（查询） |
| **计费方式** | • 按 token 计费（输入+输出）<br>• `Qwen-Audio` 仅 DashScope 协议支持，按音频时长+转录 token 双维度计费 | • `qwen-deep-research`：按报告生成阶段计费（Planning + WebSearch + Report）<br>• `ocr`/`gui-plus`：按图像像素数+[Token](../concepts/token.md) 数综合计费（`min/max_pixels` 影响成本）<br>• `intent-detect`：按输入 [Token](../concepts/token.md) 计费（首 100 万 [Token](../concepts/token.md) 免费） | • 实时模型：按连接时长（分钟）+ 音视频处理时长计费<br>• 异步模型：按任务成功执行次数计费（失败不扣费），结果文件存储另计 OSS 费用 |
| **典型场景** | • 通用对话助手、知识问答、代码生成、基础多模态理解（图文/音视频 URL）<br>• Agent 编排（通过 Responses API 内置工具链） | • 深度行业研究报告生成（金融/法律/科研）<br>• 票据/文档/屏幕截图 OCR 与结构化提取<br>• 桌面 GUI 自动化测试与操作<br>• 智能客服意图识别与工具路由 | • 实时语音会议翻译、AI 视频主播、低延迟音视频交互应用<br>• 长耗时媒体生成（海报设计、短视频制作），需解耦请求与结果获取 |

---

## 各方案适用场景建议

| 方案类型 | 推荐使用场景 | 不推荐场景 | 关键避坑提示 |
|----------|--------------|------------|--------------|
| **Qwen 基础模型（OpenAI 兼容 Chat）** | 快速接入已有 OpenAI 生态（如 LangChain、LlamaIndex）、轻量级对话/摘要/代码辅助；需多模态但仅处理 URL 类资源（非本地大图/长音频） | 需要深度 Agent 工具链（搜索/代码解释器）、需 `Qwen-Audio` 支持、需精细控制思考强度（`effort`） | ❌ `Qwen-Audio` 不支持该协议；❌ `temperature` 范围为 `[0,2)`（非 OpenAI 的 `[0,1]`）；✅ 建议搭配 `store=true` 用于上下文持久化 |
| **Qwen 基础模型（Responses API）** | 构建生产级 AI Agent（需联网搜索、代码执行、网页抽取、知识库检索）；需服务端 Session 管理与多轮响应追溯 | 纯文本生成无工具需求、对延迟极度敏感（内置工具增加 RTT）、需调用 `Qwen-Audio` 或 `Qwen-Deep-Research` | ❌ 不支持 `Qwen-Audio`；⚠️ 上下文自动截断至模型窗口的 ~80%；✅ `previous_response_id` 是实现多轮状态的关键字段 |
| **Qwen 基础模型（Anthropic 兼容 Messages）** | 需结构化多模态输入（混合 text/image/video）、需显式控制模型“思考强度”（`output_config.effort`）、适配 Anthropic 生态（如 Claude 工具链） | 需调用第三方直供模型（仅北京支持）、需 `Qwen-Audio`、需 `system` 消息强约束（`QVQ` 模型忽略 `system`） | ❌ `temperature` 范围 `[0,2)` 与 Anthropic 官方不同；✅ `thinking` content type 是开启推理过程的关键 |
| **Qwen 基础模型（DashScope 原生协议）** | 需调用 `Qwen-Audio`、需最高精度图像处理（`image_url.detail` 与 `image.detail` 分层控制）、需对接 DashScope SDK（Java/Python） | 已重度依赖 OpenAI SDK 且无改造意愿、需 Node.js 直接调用 `qwen-deep-research`（不支持） | ✅ 是唯一支持 `Qwen-Audio` 的协议；⚠️ `image_url.detail` 在 Chat 中嵌套于 `image_url` 对象内，DashScope 中与 `image` 同级 |
| **扩展专用模型（OCR / GUI-Plus / Intent-Detect）** | 高精度票据识别、桌面自动化脚本生成、毫秒级客服意图分类（[函数调用](../concepts/function-calling.md)路由） | 通用对话生成、长文本创作、需多轮复杂 Agent 协作 | ✅ `intent-detect` 必须带 system 指令；⚠️ `qwen-deep-research` **仅 Python DashScope SDK + 北京地域**；❌ `gui-plus` 的 `vl_high_resolution_images=true` 会覆盖 `max_pixels` |
| **扩展专用模型（Qwen-Deep-Research）** | 生成 5000+ Token 行业分析报告（含反问确认、多源网络研究、结构化结论） | 简单问答、实时交互、移动端轻量集成 | ❌ 不支持 Java SDK / [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)；✅ 流式响应需解析 `phase` 字段（`ResearchPlanning` → `WebResearch` → `ReportGeneration`） |
| **实时/异步增强模型** | 实时双语会议字幕、AI 视频直播互动、批量海报生成（100+并发） | 简单文本 API 调用、低 QPS 场景（AOQ 连接开销大）、无音视频采集能力的 Web 端 | ✅ 异步任务**优先用事件总线回调**（非轮询）；⚠️ 临时文件 URL 仅限 48 小时且**禁止用于生产**；❌ AOQ Linux C++ SDK 不支持音频采集 |

---

## 技术选型决策指南（面向开发者）

请按以下流程进行技术选型：

1. **明确核心能力需求**  
   - ✅ 需要 **实时音视频流处理**？ → 选 `Qwen-Omni-Realtime` + AOQ SDK  
   - ✅ 需要 **深度研究报告**？ → 选 `qwen-deep-research`（确认北京地域 + Python）  
   - ✅ 需要 **OCR 或 GUI 自动化**？ → 选对应 `qwen-ocr` / `gui-plus` 模型  
   - ✅ 需要 **毫秒级意图识别**？ → 选 `tongyi-intent-detect-v3`（注意 system 指令）  
   - ✅ 其他通用场景？ → 进入第 2 步  

2. **评估现有技术栈兼容性**  
   - 使用 **OpenAI SDK（Python/Node.js）**？ → 优先 OpenAI 兼容 Chat/Responses（避开 `Qwen-Audio`/`Deep-Research`）  
   - 使用 **Anthropic SDK**？ → 选 Anthropic 兼容 Messages（注意 `temperature` 和 `effort`）  
   - 使用 **DashScope SDK（Java/Python）**？ → 选 DashScope 原生协议（全能力支持，含 `Qwen-Audio`）  
   - 项目为 **Java 后端 + 高并发**？ → DashScope Java SDK（启用连接池）+ 同步 API  
   - 项目为 **前端 Web 应用**？ → 必须后端签发临时 API Key（禁用永久 Key）+ [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)  

3. **验证部署约束条件**  
   - ✅ 地域是否受限？ → `qwen-deep-research` / 第三方模型仅限北京；OCR/GUI/Intent 支持北京/新加坡/弗吉尼亚  
   - ✅ 是否需跨子空间调用？ → 子空间需**显式授权模型权限**（标准模型）；调优部署模型自动继承  
   - ✅ 是否需长期文件存储？ → 禁用 `get-temporary-file-url`；改用阿里云 OSS 直传 + `file_url`  
   - ✅ 是否需高吞吐？ → Python SDK 需自定义 HTTP 客户端启用连接复用；Java SDK 默认支持  

4. **最终检查清单**  
   - [ ] 模型已在百炼控制台开通且地域匹配  
   -

## 被对比主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [more models](../api/more-models.md)
- [more about models](../api/more-about-models.md)


