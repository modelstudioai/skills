# get started with models model studio model list

百炼（Model Studio）的「模型列表」是平台模型能力的总入口，按模态与任务类型划分为 15 个分类子页面，覆盖文本、视觉、图像、视频、音频、3D、向量等方向。该页面本身是一个目录索引，不包含具体的模型规格与参数，实际选型时需进入对应分类子页面查看模型名称、上下文长度、计费与调用方式。本文对分类结构做归并整理，帮助开发者快速定位所需能力。

## 支持的模型分类

原始索引见 [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md)，共 15 个分类。按用途归并如下：

### 理解与文本类

| 分类 | 典型用途 | 子页面 |
| --- | --- | --- |
| 文本生成 | 对话、写作、推理、工具调用（Function Calling）、结构化输出 | `model-list-text-generation` |
| 视觉理解 | 图片/视频帧问答、OCR、图像描述 | `model-list-visual-understanding` |
| 音频理解 | 音频内容问答与理解 | `model-list-audio-understanding` |
| 全模态 | 文本、图像、音频、视频混合输入输出 | `model-list-omni` |

### 生成类

| 分类 | 典型用途 | 子页面 |
| --- | --- | --- |
| 图像生成 | 文生图、图像编辑 | `model-list-image-generation` |
| 视频生成 | 文生视频、图生视频 | `model-list-video-generation` |
| 音频生成 | 音乐/音效等音频内容生成 | `model-list-audio-generation` |
| 3D 模型生成 | 由文本或图像生成 3D 资产 | `model-list-3d-generation` |
| 世界模型 | 可交互场景/环境模拟 | `model-list-world-model` |

### 语音类

| 分类 | 典型用途 | 子页面 |
| --- | --- | --- |
| 语音识别 | ASR，音频转文本 | `model-list-speech-recognition` |
| 语音合成 | TTS，文本转语音 | `model-list-speech-synthesis` |
| 语音转语音 | 端到端语音对话 | `model-list-speech-to-speech` |
| 音频打标 | 音频事件/属性标注 | `model-list-audio-tagging` |

### 检索与决策类

| 分类 | 典型用途 | 子页面 |
| --- | --- | --- |
| 向量与重排序 | Embedding、Rerank，用于 RAG 与语义检索 | `model-list-embedding-reranking` |
| 决策模型 | 面向决策/规划任务的模型 | `model-list-decision` |

> **注意**：「音频理解」「音频打标」「音频生成」「语音转语音」在职责上有重叠边界（例如音频问答与音频标注），目录页未给出区分说明。选型时以各子页面中标注的输入输出模态为准，避免仅按分类名推断能力。

## 关键参数与选型维度

[模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md) 为目录页，未列出任何具体参数值。进入子页面后，建议按以下维度对齐需求：

- **模型标识（`model`）**：调用时传入的模型名，注意区分稳定版、`latest` 版与带日期快照版；快照版行为固定，适合生产环境。
- **模态与输入格式**：文本 / 图像 URL 或 Base64 / 音频采样率与编码 / 视频时长上限。
- **上下文与输出长度**：最大输入 token、最大输出 token、最大思维链长度（推理类模型）。
- **调用协议**：OpenAI 兼容接口、DashScope 原生 SDK、WebSocket（流式语音）、异步任务提交 + 轮询（图像/视频/3D 生成常用）。
- **能力开关**：流式输出、工具调用、结构化输出（JSON）、联网搜索、深度思考等，并非所有模型都支持。
- **计费与限流**：单价计费单位（token / 张 / 秒 / 次）、免费额度、QPS 与并发限制。
- **地域与可用性**：不同地域（如北京、新加坡）可用模型集合与 endpoint 不同。

## 使用方式

1. **确定任务模态**：先按上表定位分类，例如 RAG 检索链路需要「向量与重排序」+「文本生成」两类模型。
2. **在子页面选具体模型**：对照上下文长度、能力开关、价格与限流筛出候选，记录准确的 `model` 字符串。
3. **确认调用协议**：文本/视觉类多可用 OpenAI 兼容接口；语音与图像视频生成类通常需要原生 SDK 或异步任务接口。
4. **配置凭证与 endpoint**：使用 API Key，并按模型所在地域选择 base URL。
5. **小规模验证后再放量**：先用免费额度或最小输入验证输出格式与延迟，再评估并发与成本。

各分类的入口统一从 [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md) 进入，避免直接使用记忆中的旧模型名。

## 限制和注意事项

- **目录页不含规格**：不要以本页作为参数依据，所有上下文长度、价格、限流数值必须回到子页面或控制台确认。
- **模型上下线频繁**：新模型发布、旧模型停服（EOL）与降价会改变可用集合，生产环境应锁定快照版本并关注下线公告。
- **地域差异**：同一模型名在不同地域可能不可用或价格不同，跨地域迁移前需重新核对。
- **异步生成类任务**：图像、视频、3D 等生成通常返回任务 ID，需轮询获取结果，且结果 URL 有有效期，应及时转存。
- **模态限制不可跨用**：语音识别模型不能当作音频理解模型使用，反之亦然；全模态模型的输入组合也有限制。

> **注意**：原文仅为分类链接列表，未标注更新时间与版本信息，无法据此判断各分类下模型的时效性。若发现子页面与控制台「模型广场」展示不一致，以控制台实际可调用列表为准。

## 来源文档

- [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md) · [官网](https://help.aliyun.com/zh/model-studio/model-studio-model-list)


