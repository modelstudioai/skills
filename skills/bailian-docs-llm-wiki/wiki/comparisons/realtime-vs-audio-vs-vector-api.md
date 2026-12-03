# 实时API、通用音频API与向量/排序API对比

## 背景与目的  
百炼平台提供三类面向不同计算范式的音视频与语义处理能力：**实时API**（低延迟流式交互）、**通用音频API**（离线/准实时批量处理）和**向量/排序API**（语义表征与检索优化）。开发者在构建AI应用（如智能会议系统、RAG知识库、音视频内容分析平台）时，常需在三者间进行技术选型。本页旨在从输入输出、模型能力、调用方式、计费逻辑等关键维度进行横向对比，帮助开发者快速识别各方案的适用边界，避免因误用接口导致延迟超标、功能缺失或成本异常。

---

### 关键维度对比表

| 维度 | 实时API | 通用音频API | 向量/排序API |
|------|---------|-------------|----------------|
| **核心定位** | 面向端到端低延迟音视频流交互（毫秒级响应），支持全双工实时对话、同传、直播增强等场景 | 面向离线或弱实时音视频文件处理（秒级响应），适用于转写归档、配音生成、内容打标等批处理任务 | 面向语义理解与检索优化，将文本/多模态内容映射为向量或对候选结果重排序，支撑搜索、RAG、推荐等上层应用 |
| **输入格式** | • WebSocket：二进制音频帧（PCM/Opus，严格要求采样率 8kHz/16kHz 单声道）<br>• HTTP 流：分块传输（`Transfer-Encoding: chunked`）的原始音频流<br>• 不支持 Base64 或文件 URL | • Base64 编码的音频二进制数据（≤25 MB）<br>• 公开可访问的 OSS URL（推荐用于长音频）<br>• 支持格式：`wav`、`mp3`（ASR/Captioning）、`wav`（Audio Generation）；**不支持流式分片** | • 文本：字符串、字符串数组、OSS URL（含文本行文件）<br>• 多模态：`contents` 数组（含 `text`/`image`/`video` 对象，图片支持 URL 或 Base64）<br>• 排序任务：`query` + `documents` 列表（纯文本或结构化多模态对象） |
| **输出格式** | • 流式 JSON（含 `delta`/`final` 标志、时间戳、置信度）<br>• 可选 `vtt`/`srt` 字幕格式（ASR/翻译）<br>• TTS 支持 `raw` 二进制音频流（`audio/wav`）<br>• **必须启用 `stream=true` 才能获得实时性** | • 同步 JSON 响应（含 `text`、`segments`、`labels`、`audio_url` 等结构化字段）<br>• 输出格式由 `output_format` 参数控制（如 `"srt"`、`"json"`）<br>• **无原生流式音频输出**，TTS 返回音频下载链接或 Base64 | • 向量：JSON 数组（`float`）或 Base64 编码向量<br>• 排序：JSON 数组（含 `index`、`relevance_score`、`document` 字段）<br>• 异步批处理：返回任务 ID，结果通过 URL 下载（CSV/JSONL） |
| **支持模型（典型）** | • ASR：`qwen-audio-realtime-v1`、`qwen2-asr-realtime-v1`<br>• TTS：`qwen2-tts-realtime-v1`、`qwen3-tts-realtime-v1`<br>• 多模态：`qwen-omni-realtime-v1`<br>• 直播增强：`qwen-audio-live-v1`（内测通道支持 48kHz） | • ASR：`qwen-audio-asr`（带说话人分离）<br>• TTS：`qwen-audio-tts`（多音色）<br>• 打标：`qwen-audio-captioner`<br>• 生成：`qwen-audio-generator`<br>• 翻译：`qwen3-livetranslate-flash`（仅支持完整文件） | • 文本向量：`qwen3.7-text-embedding`、`text-embedding-v4`、`text-embedding-async-v2`（异步）<br>• 多模态向量：`qwen3-vl-embedding`（支持融合）、`tongyi-embedding-vision-plus-2026-03-06`<br>• 排序：`qwen3.7-text-rerank`、`qwen3-vl-rerank`（多模态） |
| **API 端点协议** | • WebSocket：`wss://dashscope.aliyuncs.com/realtime/v1/{model}`（推荐全双工）<br>• HTTP 流：`https://dashscope.aliyuncs.com/realtime/v1/{model}`（单向流） | • RESTful HTTPS POST：<br> ASR → `/v1/audio/transcriptions`<br> TTS → `/v1/audio/speech`<br> 打标 → `/v1/audio/captioning`<br> 生成 → `/v1/audio/generation` | • 向量（同步）：`POST /v1/embeddings`（OpenAI 兼容）或 `/services/embeddings/text-embedding/text-embedding`（原生）<br>• 向量（异步）：`POST /services/embeddings/text-embedding/text-embedding`（创建任务）→ 轮询 `/api/v1/tasks/{id}`<br>• 排序：`POST /services/rerank/text-rerank/text-rerank` |
| **计费方式** | • 按**实际音频时长（秒）** 计费（ASR/TTS）或**连接时长（分钟）**（多模态/翻译）<br>• WebSocket 连接数计入并发配额（免费版限 5 并发）<br>• 无请求次数计费，但超时重建连接会重复计费 | • 按**调用次数 + 音频时长（秒）** 双因子计费<br>• 长音频（>600 秒）需分段，每段单独计费<br>• OSS URL 方式不额外收取存储费用，但需确保 URL 可公开访问 | • 向量：按**输入 Token 数量**（文本）或**输入内容条数+模态复杂度**（多模态）计费<br>• 排序：按 `Query Tokens × Document 数量 + Documents Tokens 总和` 计费<br>• 异步批处理：按任务总 Token/行数计费，与运行时长无关<br>• 北京地域部分模型享免费额度，新加坡地域无 |
| **典型场景** | • 视频会议实时字幕与同传<br>• 智能硬件语音助手（耳机/车载）<br>• 直播互动（语音弹幕、实时翻译）<br>• 多模态客服机器人（音视频+文本联合响应） | • 会议录音转写归档（带说话人标签）<br>• 音频内容审核与标签提取（如“广告”“客服投诉”）<br>• 批量生成配音音频（课件、短视频旁白）<br>• 长视频端到端翻译（非实时字幕生成） | • RAG 应用中对文档切片做向量化入库<br>• 电商搜索：用户查询 → 商品图文召回 → 重排序<br>• 跨模态检索：以图搜视频、以文搜图<br>• 知识库问答：对检索结果按相关性重排答案 |

---

### 各方案适用场景建议

#### ✅ 选择 **实时API** 当：
- 应用对**端到端延迟敏感**（要求 <500ms 响应），且需持续双向交互；
- 输入源为**实时音视频流**（如摄像头/麦克风直出、WebRTC 流、RTMP 推流）；
- 需要**[流式输出](../concepts/streaming-output.md)**（如边说边出字幕、边听边合成语音）；
- 场景涉及**多模态联合理解**（如看视频+听语音+读文字指令）；
- ⚠️ 注意：不支持离线文件上传，不适用于处理已录制的 `.mp4`/`.wav` 文件。

#### ✅ 选择 **通用音频API** 当：
- 处理对象是**已录制的音视频文件**（本地文件或云存储 URL）；
- 对延迟要求宽松（可接受 1–30 秒响应），更关注**结果完整性与结构化程度**（如带时间戳的说话人分离、SRT 字幕、多标签打标）；
- 需要**批量处理大量文件**（如每日千条会议录音转写）；
- 任务类型为**单向生成或分析**（如仅转写、仅配音、仅打标），无需实时反馈闭环；
- ⚠️ 注意：不支持 WebSocket，无法实现“边录边转”，所有请求均为同步完成。

#### ✅ 选择 **向量/排序API** 当：
- 核心目标是**语义检索、相似性计算或结果精排**，而非音视频编解码或转录；
- 输入为**文本、图像、视频或其组合**，需统一映射至语义空间；
- 构建 RAG、搜索引擎、推荐系统等**检索增强型应用**；
- 需要高精度相关性判断（如区分“苹果手机”与“苹果水果”），纯关键词匹配不足；
- ⚠️ 注意：该类 API **不处理原始音频信号**——若需对语音内容做语义搜索，须先用 ASR 转文本，再调用向量/排序 API。

---

### 技术选型决策树（面向开发者）

```mermaid
graph TD
    A[你的输入是什么？] -->|实时音视频流<br>（WebRTC/RTMP/麦克风）| B[是否要求毫秒级响应？]
    A -->|已录制文件<br>（.wav/.mp4/OSS URL）| C[是否需要结构化结果？<br>（说话人/时间戳/标签）]
    A -->|文本/图片/视频/混合| D[是否要做搜索/召回/重排？]

    B -->|是| E[✅ 选 实时API]
    B -->|否| F[考虑通用音频API或向量API]

    C -->|是| G[✅ 选 通用音频API]
    C -->|否，仅需简单转文本| H[评估：实时API vs 通用音频API<br>（短音频用实时，长音频用通用）]

    D -->|是| I[✅ 选 向量/排序API]
    D -->|否| J[确认是否真不需要语义能力<br>→ 可能属于其他API范畴]
```

> **重要提醒**：  
> - **不要混用实时与非实时能力**：例如，勿用通用音频API的 `qwen3-livetranslate-flash` 处理直播流（它不支持流式输入）；也勿用实时API的 `qwen-audio-realtime-v1` 处理 1 小时录音文件（它拒绝离线文件）。  
> - **链路设计建议**：典型音视频智能应用常需**组合使用**——例如：直播流 → 实时ASR → 文本 → 向量API入库 → 用户搜索 → 向量API召回 + 排序API重排 → 返回结果。各环节应严格按数据形态与延迟要求选用对应 API。  
> - **务必查阅子文档**：本页为概览，所有参数细节、错误码、地域差异、模型下线计划均以各子目录下的具体 API 文档为准（如 `realtime-asr-model-apis.md`、`text-embedding-synchronous-api.md`）。  

---  
*最后更新：2026年4月*

## 被对比主题页

- [realtime api directory](../api/realtime-api-directory.md)
- [audio api directory](../api/audio-api-directory.md)
- [vector and sort](../api/vector-and-sort.md)


