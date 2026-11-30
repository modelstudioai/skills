# 实时API与向量/排序API适用场景对比

本文旨在帮助开发者清晰区分百炼平台中两类核心能力接口的定位与边界：**实时API**（面向低延迟音视频流式交互）与**向量/排序API**（面向语义表征与检索精排）。二者在设计目标、技术约束、调用范式及业务价值上存在本质差异，不可互换或混用。正确选型是构建高性能、低时延、高相关性AI应用的前提。

---

## 关键维度对比

| 维度 | 实时API | 向量/排序API |
|------|---------|--------------|
| **核心目标** | 实现端到端低延迟（<500ms）音视频流式理解与生成，保障交互实时性 | 构建语义空间表征（Embedding）与精细化相关性排序（Rerank），提升检索质量与召回精度 |
| **输入格式** | 二进制音频帧（PCM/WAV/MP3等）、流式文本片段、多模态混合帧（含音频+文本上下文）；需按固定时长分块（20–200ms/帧） | 同步：纯文本字符串、图像URL/bytes、视频URL/bytes、结构化多模态对象（`input.contents`）；异步：文本文件URL或批量文本数组；排序：查询（query）+ 文档列表（documents） |
| **输出格式** | 流式事件帧（`type=event`），含 `partial`（增量识别/合成结果）、`final`（终态结果）、`vtt`（带时间戳字幕）、`detailed`（含置信度/说话人ID等元数据） | 同步：JSON结构化响应，含 `data[0].embedding`（浮点数组或base64编码）、`usage`；异步：任务状态+最终向量结果文件URL；排序：`results` 数组，含 `index`、`relevance_score`、`document` 等字段 |
| **支持模型类型** | 音视频专用模型：<br>• `qwen-audio-realtime-v1`（多模态流式交互）<br>• `qwen-audio-live-v1`（端到端语音翻译）<br>• ASR/TTS专用模型（如 `asr-realtime-en-v1`, `tts-realtime-zh-v1`） | 语义计算模型：<br>• 文本向量：`qwen3.7-text-embedding`, `text-embedding-v4`, `text-embedding-async-v2`<br>• 多模态向量：`qwen3-vl-embedding`, `tongyi-embedding-vision-plus-2026-03-06`<br>• 排序模型：`qwen3.7-text-rerank`, `qwen3-vl-rerank`, `gte-rerank-v2`（即将下线） |
| **API 端点协议** | WebSocket（`wss://.../api/v1/realtime/{model}`），强制流式连接，需初始化帧（`type=init`）与心跳保活 | HTTP/HTTPS：<br>• 同步向量/排序：`POST /api/v1/services/embeddings/...` 或 OpenAI 兼容 `/v1/embeddings`<br>• 异步向量：`POST /api/v1/services/embeddings/text-embedding/...` + 轮询 `/api/v1/tasks/{id}` |
| **计费方式** | 按**实际音频处理时长（秒）** 计费（ASR/TTS）或**会话时长×并发路数**（多模态）；无免费额度，按量付费 | 按**Token数**（向量模型）或**查询-文档对数量**（排序模型）计费；提供新用户90天免费额度（如100万Token），地域间价格与额度不同 |
| **典型场景** | • 通话实时字幕与双语翻译<br>• 虚拟人语音交互（听-思-说闭环）<br>• 在线会议实时转录与发言人分离<br>• 游戏/教育类实时语音反馈系统 | • RAG知识库向量化与语义检索<br>• 电商/内容平台跨模态搜索（图文搜图、视频搜文本）<br>• 法律/金融文档相似性比对与聚类<br>• 搜索引擎二次精排（Query→召回→重排序） |
| **延迟敏感度** | ⚠️ 极高：端到端P95延迟要求 ≤ 800ms；中断超1.5秒自动断连 | ✅ 低：同步向量P95延迟通常 <1s（文本≤8k token），异步任务分钟级完成；排序模型P95 <500ms（单次≤10文档） |
| **状态与上下文** | ❌ 无服务端上下文：不支持`system`消息、历史对话回溯；会话状态需客户端自行维护 | ✅ 支持语义上下文建模：向量模型隐式编码语义，排序模型通过`instruct`参数显式控制任务逻辑（如“找出法律条款中的例外情形”） |
| **扩展性限制** | 单次会话时长硬限制（ASR/TTS：5分钟；多模态：3分钟）；不支持跨模型复用连接 | 向量：同步单请求≤128k token（`qwen3.7-text-embedding`），异步单任务≤10万行；排序：单文档≤4k token（超限直接报错，不截断） |

---

## 各方案适用场景建议

### ✅ 选择实时API，当你的应用需要：
- **真实世界音视频流的即时响应**：例如客服电话中实时识别用户意图并语音播报答案；
- **人机自然对话体验**：虚拟数字人需在用户停顿间隙即开始生成回应，避免“思考延迟”破坏沉浸感；
- **强时间对齐需求**：如直播字幕、会议同传，要求文字输出与语音严格同步（±100ms）；
- **边缘协同架构**：前端设备持续采集音频流，后端仅做轻量推理，降低端侧算力压力。

> ⚠️ 注意：若业务仅需“一次性语音转文字”（如上传录音文件后批量转写），请勿使用实时API——应选用**异步向量API中的ASR离线模式**（如有）或专用离线ASR服务。

### ✅ 选择向量/排序API，当你的应用需要：
- **语义级信息检索与匹配**：例如从百万级产品库中找出与用户描述“防水轻便适合登山的蓝牙耳机”最相关的Top10；
- **构建RAG系统**：将PDF/网页/数据库文档向量化入库，再对用户问题生成向量并检索相似片段；
- **跨模态内容理解**：用一张商品图搜索相似款式（图像→向量→检索图像库），或用一段视频摘要文本反查原始视频片段；
- **搜索结果质量优化**：在Elasticsearch/FAISS等召回层之上叠加`qwen3-vl-rerank`，显著提升点击率与转化率。

> ⚠️ 注意：若需对**长文档做全文向量化**（如整本PDF），优先选用`text-embedding-async-v2`异步接口；同步接口易因token超限失败，且成本更高。

---

## 技术选型决策树（面向开发者）

```mermaid
graph TD
    A[你的核心需求是什么？] --> B{是否涉及实时音视频流？}
    B -->|是| C{是否要求端到端延迟 <1s？<br>且需维持长连接状态？}
    B -->|否| D{是否需语义检索/相似匹配/重排序？}
    C -->|是| E[✅ 选用实时API<br>→ 选对应模型：<br>• 语音转写 → asr-realtime-*<br>• 语音合成 → tts-realtime-*<br>• 多模态交互 → qwen-audio-realtime-v1]
    C -->|否| F[❌ 不适用实时API<br>→ 检查是否为离线批量任务<br>→ 选用异步向量或专用离线服务]
    D -->|是| G[✅ 选用向量/排序API<br>→ 文本检索 → text-embedding-* + text-rerank-*<br>→ 图文混合 → qwen3-vl-embedding + qwen3-vl-rerank]
    D -->|否| H[❌ 两者均不适用<br>→ 评估是否属于大模型基础LLM调用<br>→ 查阅 /api/v1/chat/completions]
```

> 💡 **最佳实践提示**：  
> - **不要混用协议**：实时API必须走WebSocket，向量/排序API必须走HTTP；强行用HTTP调用实时端点将返回405错误。  
> - **注意地域一致性**：实时API与向量API的可用模型、价格、免费额度均按地域独立管理，请统一使用同一地域Endpoint（如`cn-beijing.maas.aliyuncs.com`）。  
> - **监控关键指标**：实时API关注`connection_duration_ms`与`latency_p95`；向量API关注`total_tokens`与`rerank_count`，避免配额超限导致服务中断。  

---  
*最后更新：2025年4月*  
*文档版本：v2.3（适配Qwen3.7系列模型发布）*

## 被对比主题页

- [realtime api directory](../api/realtime-api-directory.md)
- [vector and sort](../api/vector-and-sort.md)


