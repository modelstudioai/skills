# 通义千问基础模型、机器翻译专用模型与决策模型对比

为帮助开发者在百炼平台上快速识别并选用最适合业务需求的模型服务，本文对三类核心能力模型进行系统性对比：**通义千问基础大模型（Qwen）**、**Qwen MT 系列机器翻译专用模型** 和 **决策模型（Decision Model）**。三者虽同属通义大模型生态，但在设计目标、输入输出范式、能力边界及工程约束上存在本质差异。本对比聚焦实际开发视角，涵盖 API 接入方式、功能特性、适用场景与选型建议，旨在降低技术误用风险，提升集成效率与线上稳定性。

## 关键维度对比

| 维度 | 通义千问基础模型（Qwen） | 机器翻译专用模型（Qwen MT） | 决策模型（Decision Model） |
|------|--------------------------|------------------------------|-----------------------------|
| **核心定位** | 通用文本生成与多轮对话大模型，支持推理、工具调用、代码生成等泛化能力 | 面向跨语言信息转换的垂直优化模型，强调语义保真、格式还原与多模态输入适配 | 面向结构化业务判断的轻量级推理服务，专注分类、是非判断、有序评分等确定性决策任务 |
| **典型支持模型** | `qwen-max`（高性能）、`qwen-plus`（均衡）、`qwen-turbo`（轻量） | `qwen-mt-uni`（全模态主力）、`qwen-mt-plus`（纯文本增强）、`qwen-mt-image-2.0`（图像翻译） | `decision-model`（唯一生产可用版本；`decision-model-preview` 已于2026年12月14日下线） |
| **输入格式** | 文本为主：<br>• `messages` 数组（角色+内容）<br>• 支持 `tool_use`/`thinking` 模式（Anthropic 兼容接口）<br>• 不原生支持图像/文档/音频直接输入 | 多模态混合：<br>• 文本：`source_texts` 或 `messages`<br>• 图像：`image_url` 或 `data_base64`<br>• 文档/音视频：`fileUrl`（PDF/DOCX/MP3等）<br>• 支持术语表（`glossary`/`terms`）、敏感词（`sensitives`）、领域提示（`domainHint`） | 结构化上下文 + 显式问题定义：<br>• `state`: 文本/JSON/数组（业务上下文）<br>• `questions`: 键值对象，每个含 `type`（`choice`/`noul`/`score`）、`criteria`、可选 `instructions`<br>• 可选图像：`image`（全局单图）、`images`（全局多图）、`assets`（按ID绑定到具体问题） |
| **输出格式** | 文本流或 JSON：<br>• `choices[0].message.content`（标准响应）<br>• 支持 `stream` [流式输出](../concepts/streaming-output.md)<br>• 工具调用需自行解析 `tool_calls` 字段 | 按模态严格对应：<br>• `qwen-mt-uni`: `TranslatedTexts`（文本）或 `TranslatedFileUrl`（图像/文档/音频）<br>• `qwen-mt-image-2.0`: JPG 图像 URL（24小时有效期）<br>• `qwen-mt-plus`: 纯文本字符串 | 结构化 JSON，**无自由文本生成**：<br>• 每个问题返回 `result`（值）、`probabilities`（各选项/等级概率）、`confidence`（仅 `choice`/`score` 类型）<br>• 示例：`{"q1": {"result": "spam", "probabilities": {"spam": 0.92, "ham": 0.08}, "confidence": 0.87}}` |
| **API 端点（OpenAI 兼容）** | `/v1/chat/completions`（标准）、`/compatible-mode/v1/chat/completions`（带工具链的 Responses 接口） | `/compatible-mode/v1/chat/completions`（`qwen-mt-plus`）<br>注：`qwen-mt-uni` 和 `qwen-mt-image-2.0` 使用 DashScope 原生端点（如 `/api/v1/services/aigc/multimodal-generation/generation`） | `/compatible-mode/v1/systemone`（专属端点，非 OpenAI 兼容） |
| **API 端点（DashScope 原生）** | `/api/v1/services/aigc/text-generation/generation`（已逐步迁移至兼容接口） | `/api/v1/services/aigc/multimodal-generation/generation`（`qwen-mt-uni`）<br>`/api/v1/services/aigc/image2image/image-synthesis`（`qwen-mt-image-2.0`） | `/compatible-mode/v1/systemone`（唯一端点） |
| **计费方式** | 按 **输入 token + 输出 token** 总和计费（单位：千 tokens）<br>• `qwen-max`: 最高单价<br>• `qwen-turbo`: 最低单价<br>• 所有模型共享账户级 QPS 与日调用量配额 | 按 **请求次数 + 输入资源复杂度** 计费：<br>• 文本翻译：按字符数或 token 数（依模型而定）<br>• 图像/文档/音频：按文件页数、时长、分辨率加权计费<br>• 异步任务按完成计费（无论是否成功） | 按 **单次请求** 计费（flat fee），与 `state` 长度、问题数量、图像大小无关<br>• 单次最多支持 16 个问题<br>• 超出上限需拆分请求 |
| **上下文长度** | `qwen-max`: 32,768 tokens<br>`qwen-plus`: 32,768 tokens<br>`qwen-turbo`: 2048 tokens（默认） | `qwen-mt-uni`: 支持超长文档（PDF ≤200页），内部自动分块处理<br>`qwen-mt-image-2.0`: 图像 OCR 后文本上下文隐式受限于识别精度 | `decision-model`: **268,288 tokens**（业界领先的大上下文决策模型）<br>• 超长 `state` 将直接拒绝（HTTP 400），不截断 |
| **典型场景** | • 智能客服对话<br>• 技术文档摘要与问答<br>• 代码补全与解释<br>• 多步骤工具协同（如搜索+计算+生成） | • App/网站国际化本地化<br>• 技术白皮书、合同、说明书多语种交付<br>• 截图/扫描件中的文字实时翻译<br>• 视频字幕批量生成（音频→文本→翻译） | • 工单智能分流（“该问题属于售前/售后/技术？”）<br>• 内容安全审核（“是否含违禁词？严重程度1–4级？”）<br>• Agent 任务完成度判定（“用户目标是否达成？Yes/No/Partial”）<br>• 客服会话情感与解决状态双判别 |

## 各方案适用场景建议

### ✅ 选择通义千问基础模型（Qwen）当：
- 业务需要**开放式文本生成**（如创作、润色、扩写）；
- 对话需维持**多轮上下文连贯性**，且客户端可自主管理 `messages` 历史；
- 场景涉及**动态工具调用**（如联网搜索、执行代码、调用外部 API），且需模型自主规划执行路径；
- 对输出风格、创造性、逻辑深度有较高要求（如 `qwen-max` 的强推理能力）；
- **避免用于**：确定性分类、固定选项打分、低延迟高频判断——此类任务用 Qwen 成本高、延迟大、结果不可控。

### ✅ 选择机器翻译专用模型（Qwen MT）当：
- 核心诉求是**跨语言信息准确、高效、保格式转换**；
- 输入源多样：既有纯文本，也有 PDF 技术文档、产品截图、培训录音；
- 需要**术语强干预**（如品牌名、产品型号不翻译）或**敏感词保留原文**；
- 支持小语种直译（如日→韩、法→阿拉伯语）——务必选用 `qwen-mt-uni`；
- **避免用于**：非翻译类 NLP 任务（如摘要、情感分析）；或需将翻译结果作为中间步骤再加工的复杂 pipeline（此时应优先评估是否可由 Qwen 直接端到端完成）。

### ✅ 选择决策模型（Decision Model）当：
- 业务逻辑中存在大量**结构化判断节点**，且答案空间有限、定义明确；
- 要求**毫秒级响应**与**高并发吞吐**（如每秒数千次工单分类）；
- 需要**可审计的置信度输出**，支撑人工复核或自动化降级策略；
- 输入包含图文混合上下文（如客服工单附带用户截图+文字描述），且不同问题需关注不同图像区域（必须用 `assets`）；
- **避免用于**：需要生成自然语言解释、撰写回复文案、或答案无法穷举的开放问题——此类任务应回归 Qwen。

## 面向开发者的选型参考指南

| 开发者疑问 | 推荐方案 | 关键依据 |
|------------|-----------|-----------|
| “我需要把用户上传的英文PDF一键转成中文PDF，保留表格和公式” | ✅ `qwen-mt-uni` | 唯一支持 PDF 输入+格式重构+任意语种对的模型；同步调用即可返回 `TranslatedFileUrl` |
| “我的客服机器人要能回答用户问题，还能查订单、改地址” | ✅ `qwen-max`（OpenAI 兼容-Responses 接口） | 内置工具链自动调度，无需客户端解析 `tool_calls`；自动维护对话状态，降低 SDK 集成复杂度 |
| “每天要审核10万条UGC评论，判断是否含广告，并按严重程度1–5打分” | ✅ `decision-model` | 单次请求支持16个问题，268K上下文可容纳长评论+历史规则；返回 `score` 概率分布与 `confidence`，便于阈值过滤 |
| “我有一批产品截图，需翻译图中中文为西班牙语，且保持按钮位置不变” | ✅ `qwen-mt-image-2.0` | 专为图像翻译优化，精准OCR+排版重建；支持55语种，含西语 |
| “我要构建一个‘政策问答助手’，用户问‘退休年龄怎么算？’，需引用最新文件条款并解释” | ✅ `qwen-plus`（搭配 RAG） | 均衡性能与成本；通过 `messages` 注入检索片段，利用其强推理能力组织自然语言回答 |
| “系统要自动判断用户提交的报销单是否合规：发票真伪（Yes/No）、金额是否超限（Yes/No）、附件是否齐全（Yes/No/Unknown）” | ✅ `decision-model` | 三个 `noul` 类型问题一次完成；比调用3次 Qwen 节省90% token 成本与延迟；结果确定、可审计 |

> **重要提醒**：  
> - **不要混用模型能力边界**：例如，用 `qwen-turbo` 做翻译（质量不稳定、无术语控制）、用 `qwen-mt-plus` 做客服对话（无上下文记忆、不支持工具）、用 `decision-model` 生成客服回复（根本无文本输出能力）。  
> - **新项目请优先选用主力模型**：`qwen-mt-uni` 替代 `qwen-mt-image`/`qwen-mt-plus`；`decision-model` 替代已下线的预览版；`qwen-plus` 作为 Qwen 系列默认推荐起点（兼顾效果与成本）。  
> - **务必验证输入限制**：Qwen 对超长输入静默截断；Decision Model 对超长 `state` 直接报错；Qwen MT 对图像尺寸/文档页数有硬性校验——所有预处理应在客户端完成。  
> - **调试建议**：Qwen 与 Decision Model 均提供 [Playground](https://bailian.console.aliyun.com) 在线沙箱；Qwen MT 推荐先用小样本同步调用验证效果，再切异步处理大文件。

## 被对比主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [qwen mt translation models](../api/qwen-mt-translation-models.md)
- [decision model](../api/decision-model.md)


