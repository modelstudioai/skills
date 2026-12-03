# more models

百炼平台提供一系列面向特定任务的专用模型，包括意图理解、深度研究、OCR文字识别和GUI界面交互等。这些模型通过统一的 API 接口暴露，支持 OpenAI 兼容模式与 DashScope 原生 SDK 调用，适用于需要高精度、低延迟或结构化输出的垂直场景。所有模型均需配置业务空间专属域名以获得最佳性能与稳定性。

## 支持的模型/功能

| 模型名称 | 用途 | 地域支持 | 调用方式 |
|----------|------|-----------|-----------|
| `tongyi-intent-detect-v3` | 快速解析用户意图并生成[函数调用](../concepts/function-calling.md)指令或标签分类结果 | 华北2（北京）、新加坡、中国香港 | OpenAI 兼容 / DashScope SDK（[意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)） |
| `qwen-deep-research` | 执行两阶段深度研究：先反问澄清需求，再联网检索并生成结构化研究报告 | **仅华北2（北京）** | DashScope SDK 专用（[Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)） |
| `qwen3.5-ocr`, `qwen-vl-ocr-*` | 多格式图像文本提取与结构化信息抽取（如车票、合同、文档） | 华北2（北京）、新加坡、美国（弗吉尼亚） | OpenAI 兼容 / DashScope SDK（[Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)） |
| `gui-plus` | 理解 GUI 截图并生成可执行的计算机操作指令（如点击、输入、等待） | 华北2（北京）、新加坡 | OpenAI 兼容 / DashScope SDK（[GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)） |

> **注意**：`qwen-deep-research` 明确声明“**仅支持华北2（北京）地域**”，而其他模型（如 `tongyi-intent-detect-v3`、`qwen3.5-ocr`、`gui-plus`）在文档中均明确列出对新加坡、弗吉尼亚等多地的支持。若在非北京地域调用 `qwen-deep-research`，将直接失败，此为硬性地域限制，非配置问题。

## 关键参数

- **通用参数**（多数模型共用）：
  - `model`: 必填，指定模型名称（如 `"tongyi-intent-detect-v3"`）。
  - `messages`: 必填，按角色（`system`/`user`/`assistant`）组织的对话数组；OCR 和 GUI-Plus 支持 `image_url` 类型消息体。
  - `max_tokens`: 输出长度上限；各模型默认值不同（如 `qwen3.5-ocr` 默认 32768，`tongyi-intent-detect-v3` 默认 1024）。
  - `temperature` / `top_p`: 控制生成随机性；默认值普遍较低（`0.01`），建议保持默认以保障任务确定性。
  - `min_pixels` / `max_pixels`: 仅视觉模型（OCR、GUI-Plus）支持，用于控制图像预处理缩放；单位为像素，取值与模型版本强相关（详见 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)）。

- **模型特有参数**：
  - `tongyi-intent-detect-v3`: 依赖 `System Message` 中显式声明 `Response in INTENT_MODE.` 或 `just reply with the chosen tag.` 触发对应模式。
  - `qwen-deep-research`: 使用 `output_format`（`model_detailed_report` / `model_summary_report`）控制报告详略；必须分两步调用（反问 → 深入研究）。
  - `gui-plus`: 支持 `vl_high_resolution_images`（启用高分辨率图像处理）和 `enable_thinking`（返回推理过程，仅限 `gui-plus-2026-02-26`）；二者均为非 OpenAI 标准参数，须通过 `extra_body` 传入。

## 使用方式

1. **环境准备**：  
   - 获取并配置 API Key（参见 [获取与配置 API Key](../preparations/get-api-key.md)）。
   - **必须迁移至业务空间专属域名**：华北2（北京）使用 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，新加坡使用 `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`（[意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)、[Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)、[GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) 均强调此要求）。

2. **SDK 配置示例（OpenAI 兼容）**：
   ```python
   from openai import OpenAI
   client = OpenAI(
       api_key=os.getenv("DASHSCOPE_API_KEY"),
       base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
   )
   ```

3. **典型调用流程**：
   - **意图识别**：构造含工具定义或意图字典的 `system` 消息，设置 `INTENT_MODE` 或标签指令（见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)）。
   - **深度研究**：首次调用传入宽泛主题，解析 `assistant` 返回的澄清问题；二次调用时将原始 `user`、`assistant` 反问、新 `user` 回答三者作为完整 `messages`（见 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)）。
   - **OCR/GUI-Plus**：`user` 消息 `content` 为数组，包含 `{"type": "image_url", "image_url": {"url": "..."} }` 和可选 `{"type": "text", "text": "Prompt..."}`。

## 限制和注意事项

- **地域限制**：`qwen-deep-research` 严格限定于华北2（北京）地域，其他地域调用将失败；其余模型支持多地域，但需正确配置对应 `base_url` 和 `region`。
- **SDK 支持差异**：`qwen-deep-research` **仅支持 Python DashScope SDK**，不支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 Java SDK（见 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)）；其余模型均支持 OpenAI 兼容模式。
- **OCR 图像处理**：`min_pixels`/`max_pixels` 的默认值与模型版本强绑定（如 `qwen3.5-ocr` 使用 `32×32` 像素/Token，旧版用 `28×28`），错误配置会导致图像失真或 API 报错（见 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)）。
- **响应解析**：`tongyi-intent-detect-v3` 的 `INTENT_MODE` 响应需用正则解析 `<tags>`/<tool_call>/`<content>` 三段式结构，不可直接 JSON 解析（见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)）。
- **[流式输出](../concepts/streaming-output.md)**：`stream=True` 时，需逐块读取响应；`stream_options.include_usage=True` 可在最后一块获取 `usage` 字段，但并非所有模型均支持（如 `qwen-deep-research` 的流式响应结构特殊，需按 `phase` 字段判断阶段）。

## 来源文档

- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)


