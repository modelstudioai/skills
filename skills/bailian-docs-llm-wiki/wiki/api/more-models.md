# more models

百炼平台提供一系列面向特定任务的专用模型（more models），覆盖意图理解、机器翻译、深度研究、界面交互与OCR等场景。这些模型在对应领域具备更强的专业能力与优化性能，适用于需要高精度、低延迟或结构化输出的业务需求。所有模型均支持通过 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)或 DashScope SDK 调用，但部分模型存在地域、协议或 SDK 限制。

## 支持的模型/功能

| 模型名称 | 主要能力 | 支持地域 | 接口兼容性 | 关键特性 |
|----------|----------|----------|-------------|-----------|
| `tongyi-intent-detect-v3` | 多模态意图识别与[函数调用](../concepts/function-calling.md)决策 | 华北2（北京）、新加坡、中国香港 | OpenAI / DashScope | 支持 `INTENT_MODE` 输出结构化工具调用；可配置纯标签分类模式 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) |
| `qwen-mt-plus` | 高质量机器翻译（含术语干预、翻译记忆） | 华北2（北京）、新加坡、美国（弗吉尼亚） | OpenAI / DashScope | 通过 `translation_options` 传入 `source_lang`/`target_lang`/`terms`/`tm_list` [Qwen-MT API参考](../../raw/model-api-reference/more-models/qwen-mt-api.md) |
| `qwen-deep-research` | 多阶段网络增强型深度研究报告生成 | **仅华北2（北京）** | DashScope SDK **仅限 Python** | 两阶段流程（反问确认 → 深入研究）；支持 `output_format=model_detailed_report` 或 `model_summary_report` [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) |
| `gui-plus` | GUI 界面理解与自动化操作（支持图文多模态输入） | 华北2（北京）、新加坡 | OpenAI / DashScope | 支持 `vl_high_resolution_images`、`enable_thinking`（仅 `gui-plus-2026-02-26`）、`min_pixels`/`max_pixels` 图像分辨率控制 |
| `qwen3.5-ocr` / `qwen-vl-ocr-*` | 高精度图像文字提取与结构化信息抽取 | 华北2（北京）、新加坡、美国（弗吉尼亚） | OpenAI / DashScope | 支持自定义 Prompt 提取字段（如车票信息）；`min_pixels`/`max_pixels` 阈值与模型版本强相关（`qwen3.5-ocr`: 32×32 px/token） [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) |

> **注意**：文档 3 明确指出 `qwen-deep-research` “仅支持华北2（北京）地域”，且“暂不支持 Java SDK 与 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)”；而文档 1 和文档 2 均提及中国香港地域支持新域名，但文档 4 和文档 5 的地域列表中未包含中国香港。该不一致需以控制台实际可用地域为准，开发者应优先查阅 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) 中的强制约束。

## 关键参数

所有模型共享以下通用参数（[OpenAI 兼容接口](../concepts/openai-compatible-api.md)下）：
- `model`: 必填，模型名称（如 `"tongyi-intent-detect-v3"`）。
- `messages`: 必填，按角色（`system`/`user`/`assistant`）组织的对话数组；`user` 消息内容支持 `text` 或 `image_url` 类型（视觉模型）。
- `stream`: 可选布尔值，默认 `false`；流式响应需客户端逐块解析。
- `max_tokens`: 可选整数，限制输出长度；各模型默认值不同（如 `qwen3.5-ocr` 默认 32768，`qwen-vl-ocr` 默认 4096）。
- `temperature` / `top_p`: 控制生成多样性，**建议只设置其一**；默认值普遍较低（0.01 或 0.001），适合确定性任务。

模型特有参数：
- `tongyi-intent-detect-v3`: 依赖 `system` 消息中的 `Response in INTENT_MODE.` 指令及工具/意图 JSON 定义。
- `qwen-mt-plus`: 必须通过 `extra_body={"translation_options": {...}}`（Python）或顶层字段（Node.js/curl）传入 `source_lang`, `target_lang`, `terms`, `tm_list`。
- `gui-plus` / `qwen-vl-ocr`: `min_pixels` 和 `max_pixels` 的默认值与取值范围**因模型版本而异**（例如 `qwen3.5-ocr` 的 `min_pixels` 默认为 3072，而旧版为 3136）[Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)。
- `qwen-deep-research`: 使用 `output_format` 指定报告粒度（`model_detailed_report` 或 `model_summary_report`），且必须使用 DashScope Python SDK 的 `Generation.call` 方法。

## 使用方式

### 1. 域名与认证
- **强制迁移新域名**：华北2（北京）、新加坡、中国香港地域用户**必须**使用业务空间专属域名（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），旧域名 `dashscope.aliyuncs.com` 已不推荐 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)。
- **API Key**: 各地域 API Key 独立，请在 [百炼控制台](https://bailian.console.aliyun.com/model/settings/api-key) 获取并配置至环境变量 `DASHSCOPE_API_KEY`。
- **SDK 初始化**：
  - OpenAI 兼容：`base_url` 设为对应地域专属域名 + `/compatible-mode/v1`。
  - DashScope：`workspace="{WorkspaceId}"` + `region="cn-beijing"`（或其他有效 region）。

### 2. 调用示例要点
- **意图识别**：`system` 消息需显式声明 `Response in INTENT_MODE.` 并内嵌工具 JSON；响应需用正则 `parse_text()` 解析 `<tags>`/<tool_call>/`<content>` 结构。
- **机器翻译**：`translation_options` 是核心，`terms` 数组用于专业术语强制对齐，`tm_list` 用于上下文一致的翻译记忆。
- **深度研究**：严格遵循两阶段流程——先发初始请求获取 `assistant` 的澄清问题，再将该问题作为 `assistant` 消息、用户补充指令作为第二条 `user` 消息组合发起第二次调用。
- **GUI/OCR**：`user` 消息 `content` 为数组，需同时包含 `{"type": "image_url", "image_url": {"url": "..."}}` 和可选的 `{"type": "text", "text": "Prompt"}`；`min_pixels`/`max_pixels` 应根据所选模型版本查表设置。

## 限制和注意事项

- **地域限制**：`qwen-deep-research` 仅在华北2（北京）可用，且**不支持 OpenAI 兼容接口**，必须使用 DashScope Python SDK [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)。
- **SDK 限制**：`dashscope CLI` 不支持 `understanding` 子命令，意图识别等场景需直接使用 Python SDK [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)。
- **图像参数差异**：`min_pixels`/`max_pixels` 的默认值、取值范围及像素/Token 换算关系**随模型版本变化**（如 `qwen3.5-ocr` vs `qwen-vl-ocr`），务必查阅对应模型的最新 API 文档，不可跨版本复用参数。
- **输出解析**：`tongyi-intent-detect-v3` 返回非标准 JSON，必须使用提供的 `parse_text()` 函数提取 `tool_call` 和 `content`；其他模型返回标准 OpenAI 格式。
- **成本与配额**：`tongyi-intent-detect-v3` 提供 100 万 Token 免费额度（开通后 90 天内），详见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) 表格。

## 来源文档

- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)
- [Qwen-MT API参考](../../raw/model-api-reference/more-models/qwen-mt-api.md)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)


