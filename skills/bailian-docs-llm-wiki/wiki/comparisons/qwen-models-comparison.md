# Qwen 系列大模型能力对比

为帮助开发者在百炼平台上高效选型，本文系统对比 Qwen 系列主流调用协议与专用模型的能力边界、技术约束与适用场景。对比范围覆盖**通用大模型接口（OpenAI/Anthropic 兼容 + DashScope 原生）**、**专业翻译模型（Qwen-MT 系列）** 以及**世界模拟能力（HappyOyster）**。所有分析均基于当前（2024年Q3）百炼平台正式发布的 API 文档与运行时行为，聚焦可落地的技术决策依据，不涉及训练细节或未开放能力。

---

## 关键维度对比表

| 维度 | OpenAI 兼容 Chat API | OpenAI 兼容 Responses API | Anthropic 兼容 Messages API | DashScope 原生 API | Qwen-MT 翻译系列 | World Model（HappyOyster） |
|------|------------------------|----------------------------|------------------------------|----------------------|-------------------|-----------------------------|
| **输入格式** | `messages[]`（含 `text`/`image_url`）；多模态需 `detail` 或 `max_pixels` | `input`（字符串或 `messages[]`）；支持 `previous_response_id` 自动补全上下文 | `messages[]`（含 `text`/`image_url`）；`system` 字段需在 `messages[0]` | `input`（结构化对象）；图像用 `image`（URL/Base64），视频/音频用 `video`/`audio` 字段；`max_pixels` 位于顶层 | 多样化：<br>• 图像：`image_url`（`qwen-mt-image*`）<br>• 文本：`source_texts[]`（`qwen-mt-plus`）<br>• 全模态：`fileUrl`（`qwen-mt-uni`） | `input`（JSON Schema 定义，依模型类型差异显著）；无统一消息结构，需严格遵循各子模型文档 |
| **输出格式** | 标准 OpenAI `choices[].message.content`；流式响应兼容 | `response_id` + `output`；支持 `store=true` 后通过 ID 查询完整输入项与历史 | `content[]`（含 `text`/`image`/`tool_use`）；支持 `stop_reason` 和 `usage` | 原生 `output.text` / `output.images[]` / `output.audio`；`usage` 细粒度（如 `reasoning_tokens`, `image_count`） | 按模型而异：<br>• `qwen-mt-image*`：`output.translated_image_url`<br>• `qwen-mt-plus`：`choices[].message.content`<br>• `qwen-mt-uni`：`output.file_url`（保持原始格式） | `output`（强类型 JSON，如 `adventure` 返回 `world_state`，`directing` 返回 `shot_list`）；无通用字段 |
| **支持模型** | `qwen4-max`, `qwen3.8-*`, `qwen-vl`, `qwen-coder`, `qwen-omni`, `qwen-math`；**不支持 `qwen-audio`** | 同 Chat，且额外支持 `qwen4-max` 的增强推理模式（`reasoning.effort`） | `qwen4-max`, `qwen3.7-plus`, `qwen3.6-plus`, `qwen3.5-plus`, `qwen3-vl-plus`；`temperature` 范围 `[0,2)` | **全量支持**：包括 `qwen-audio`, `qwen-vl`, `qwen-omni`, `qwen-math`, `qwen-coder` 及所有 MT/World Model 模型 | `qwen-mt-image`, `qwen-mt-image-2.0`, `qwen-mt-plus`, `qwen-mt-uni`（均为独立模型名） | `happyoyster/adventure`, `happyoyster/directing`, `happyoyster/acting`（后者需白名单） |
| **API 端点（推荐域名）** | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/responses` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic/v1/messages` | 文本：`/api/v1/services/aigc/text-generation/generation`<br>多模态：`/api/v1/services/aigc/multimodal-generation/generation` | `qwen-mt-image*`: `/api/v1/services/aigc/image2image/image-synthesis`<br>`qwen-mt-uni`: `/api/v1/services/aigc/multimodal-generation/generation`<br>`qwen-mt-plus`: 复用 Chat 端点（`extra_body.translation_options`） | `https://dashscope.aliyuncs.com/api/v1/services/aigc/world-model`（**不支持 Workspace 专属域名**） |
| **计费方式** | 按 `input_tokens` + `output_tokens` 计费；`qwen-vl`/`qwen-omni` 额外计图像 token | 同 Chat，但 `reasoning.effort=high` 会显著增加 `reasoning_tokens` 成本；`store=true` 不额外计费 | 按 `input_tokens` + `output_tokens` 计费；`output_config.effort` 影响 reasoning token | 按实际消耗计费，细粒度区分：<br>• `text_tokens`, `image_tokens`, `audio_tokens`<br>• `reasoning_tokens`, `image_count`, `video_seconds` | 差异化：<br>• `qwen-mt-plus`: 按请求次数<br>• `qwen-mt-image*`: 按 `image_count`<br>• `qwen-mt-uni`: 按 `input_tokens`（含 document/audio tokens） | 按请求次数计费（`model` 粒度）；无 token 级细分；Acting 模型费用高于 Adventure/Directing |
| **典型场景** | 快速接入已有 OpenAI SDK 的应用；轻量文本/图文生成；Agent 基础编排 | 需要内置工具链（联网搜索、代码解释器、知识库检索）的智能体；复杂多轮对话需自动上下文管理 | 追求可控推理强度（`effort`）与结构化输出（`tool_use`）；适配 Anthropic 生态工具调用习惯 | 需调用 `qwen-audio` 或要求最高精度控制（如 `max_pixels` 精确配置）；自研 SDK 或需最大灵活性的场景 | 专业翻译任务：<br>• 实时图像翻译（`qwen-mt-image-2.0`）<br>• 术语强干预文本翻译（`qwen-mt-plus`）<br>• PDF/音视频等长文档跨模态翻译（`qwen-mt-uni`） | 游戏/仿真/影视领域：<br>• 动态世界构建与事件生成（Adventure）<br>• 影视分镜与叙事节奏调度（Directing）<br>• 角色实时表演驱动（Acting，邀测） |

---

## 各方案适用场景建议

### ✅ 推荐选择 OpenAI 兼容 Chat API 当：
- 项目已使用 OpenAI SDK（Python/JS），希望**零改造迁移**；
- 主要处理**文本与标准图文生成**，无需音频或多模态精细控制；
- 对 `qwen-audio` 无需求，且模型列表满足业务（如 `qwen3.8-max`, `qwen-vl`）；
- 团队熟悉 `messages` 结构与 `temperature`/`top_p` 等经典参数。

### ✅ 推荐选择 OpenAI 兼容 Responses API 当：
- 构建**生产级 AI Agent**，需开箱即用的联网搜索、网页抽取、代码执行、知识库检索等能力；
- 多轮对话中**上下文管理复杂**，希望避免手动拼接 `messages`，依赖 `previous_response_id` 自动回溯；
- 需要**显式控制推理深度**（如数学题需 `reasoning.effort=high`），并接受对应成本上升；
- 接受其对上下文长度约 20% 的缓冲区预留（实际可用窗口 ≈ 模型上限 × 0.8）。

### ✅ 推荐选择 Anthropic 兼容 Messages API 当：
- 已有 Anthropic 生态工具链（如 Claude Tools），希望**复用现有提示工程与工具定义**；
- 强依赖 `output_config.effort` 进行推理强度分级，且能适配其 `temperature` 范围 `[0,2)`；
- 需要 `tool_use` 类型的结构化输出（如 JSON Schema 工具调用），且偏好 Anthropic 的 `content` 数组范式。

### ✅ 推荐选择 DashScope 原生 API 当：
- **必须使用 `qwen-audio`**（语音理解/生成）或要求**最高多模态精度控制**（如 `max_pixels` 精确到像素级）；
- 开发自研 SDK 或集成到非标准框架，需要**最底层、最完整的参数暴露**（如 `fps`、`imageSegment`）；
- 需要调用**世界模型（HappyOyster）或 Qwen-MT 全模态能力**（`qwen-mt-uni` 的异步文档处理）；
- 对计费透明度要求极高，需按 `image_count`、`video_seconds` 等维度精细化核算。

### ✅ 推荐选择 Qwen-MT 翻译系列当：
- 核心需求是**高质量、生产就绪的翻译**，而非通用生成；
- 输入形态复杂：图像需保留排版（`qwen-mt-image-2.0`）、PDF/Word 需格式还原（`qwen-mt-uni`）、文本需术语强干预（`qwen-mt-plus`）；
- 需要敏感词过滤、领域提示（`domainHint`）等企业级功能；
- 注意：`qwen-mt-image` **强制异步**，`qwen-mt-plus` **仅支持同步**，选型需匹配业务吞吐要求。

### ✅ 推荐选择 World Model（HappyOyster）当：
- 应用领域明确属于**交互式叙事、游戏沙盒或虚拟制作**；
- 需要超越 LLM 的**动态状态建模能力**（如世界演化、角色意图链、镜头语言调度）；
- 能接受其**无通用消息结构、强 Schema 依赖**的开发模式；
- Acting 模型需求明确且已获白名单权限（当前非公开邀测）。

---

## 技术选型参考（面向开发者）

| 你的需求 | 推荐方案 | 关键理由 | 注意事项 |
|----------|-----------|-----------|-----------|
| “我用着 OpenAI SDK，想快速把 GPT-4 替成 Qwen4-Max” | ✅ OpenAI 兼容 Chat API | 接口完全一致，只需改 `base_url` 和 `model`；支持全部主流 Qwen 文本/图文模型 | `qwen-audio` 不可用；`qwen-vl` 的 `detail` 参数行为与 OpenAI 略有差异 |
| “我要做一个能联网查资料、跑 Python 代码的客服助手” | ✅ OpenAI 兼容 Responses API | 内置工具链开箱即用；`previous_response_id` 简化多轮状态管理；`reasoning.effort` 提升复杂任务准确率 | 上下文实际可用长度减少约 20%；`store=true` 才能后续查询输入项 |
| “我们团队用 Claude，已有大量 `tool_use` 提示和工具定义” | ✅ Anthropic 兼容 Messages API | 协议语义高度一致；`output_config.effort` 提供类 `max_tokens` 的推理控制 | `temperature` 范围不同（`[0,2)` vs `[0,1]`），需调整采样策略 |
| “我要处理用户上传的会议录音（WAV），转文字+翻译” | ✅ DashScope 原生 API + `qwen-audio` + `qwen-mt-uni` | 唯一支持 `qwen-audio` 的协议；`qwen-mt-uni` 可直接传 `fileUrl` 处理音频并输出翻译文本 | 音频 URL 必须公网可访问且无中文字符；需自行处理异步轮询 |
| “APP 里用户拍一张菜单照片，实时翻译成英文并高亮菜品” | ✅ `qwen-mt-image-2.0`（DashScope 或 OpenAI 兼容） | 专为图像翻译优化；支持任意语种直译；返回 `translated_image_url` 可直接展示 | `qwen-mt-image` 不支持小语种直译；`qwen-mt-uni` 虽支持但延迟更高，适合长文档 |
| “开发一个开放世界 RPG 游戏，NPC 行为需动态生成” | ✅ `happyoyster/adventure`（World Model） | 提供地理生成、事件触发、状态演化等世界

## 被对比主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [qwen mt translation models](../api/qwen-mt-translation-models.md)
- [world model api reference](../api/world-model-api-reference.md)


