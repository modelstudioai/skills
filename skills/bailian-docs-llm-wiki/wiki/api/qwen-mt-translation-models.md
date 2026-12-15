# qwen mt translation models

阿里云百炼平台提供了一系列基于 Qwen 架构的机器翻译模型，涵盖文本、图像及全模态（文档/音频）场景。这些模型支持术语干预、领域提示及敏感词过滤等高级功能，旨在为开发者提供高保真、可定制的本地化服务。本文档汇总了各模型的 API 调用方式、关键参数配置及地域限制。

## 支持的模型与功能

Qwen-MT 系列主要包含以下三类模型，分别针对不同的输入模态进行了优化：

1.  **Qwen-MT (文本翻译)**
    *   **适用场景**：纯文本内容的多语言互译。
    *   **核心特性**：支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)和 DashScope 原生 API。具备强大的上下文理解能力，支持通过 `translation_options` 进行精细控制。
    *   **参考文档**：[Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)

2.  **Qwen-MT-Image (图像翻译)**
    *   **适用场景**：图片中文字的提取、翻译及排版还原。
    *   **版本差异**：
        *   `qwen-mt-image-2.0`：支持 55 种语言互译，无特定语种限制，支持同步调用。
        *   `qwen-mt-image`：仅支持中文/英文与其他语种的互译（不支持非中英直接互译），必须使用异步调用。
    *   **参考文档**：[千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)

3.  **Qwen-MT-Uni (全模态翻译)**
    *   **适用场景**：统一处理文本、PDF、Word、PPT、Excel、HTML、Markdown、图像及音频文件。
    *   **核心特性**：通过智能路由实现跨模态翻译，保持原文件格式输出（如 PDF 转 PDF）。支持同步（小文件/文本）和异步（大文档/长音频）两种模式。
    *   **参考文档**：[Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)

## 关键参数配置

不同模型的请求结构略有差异，但均支持以下核心自定义参数以提升翻译质量：

### 通用扩展字段 (`ext` / `translation_options`)

| 参数名 | 类型 | 说明 | 注意事项 |
| :--- | :--- | :--- | :--- |
| `source_lang` | string | 源语言代码或名称（如 `zh`, `Chinese`, `auto`） | 大小写不敏感；部分模型要求至少一项为中/英。 |
| `target_lang` | string | 目标语言代码或名称 | 必填项；需与源语言不同。 |
| `terms` / `glossary` | array | 术语干预列表 | 格式通常为 `[{"source": "原文", "target": "译文"}]` 或 `[{"src": "...", "tgt": "..."}]`。用于强制指定特定词汇的翻译结果。 |
| `domainHint` | string | 领域提示 | **仅支持英文**。建议不超过 200 个单词，用于描述场景以调整译文风格。 |
| `sensitives` | array | 敏感词过滤 | **区分大小写**。完全匹配的文本将被保留原文且不发送给模型。建议单次请求不超过 50 个。 |
| `tm_list` | array | 翻译记忆库 | 仅在 Qwen-MT 文本模型中支持。提供历史句对作为参考，提升一致性。 |

### 图像/全模态特有参数

*   **`imageSegment`** (bool): 是否开启图像主体分割。设为 `true` 时跳过人物、商品等主体上的文字翻译。
    > **注意**：在旧版图像翻译 API 中，该参数名为 `skipImgSegment`。虽然仍受支持以保持兼容，但新接入建议使用 `imageSegment`。
*   **`format_hint`** (string): 当 `fileUrl` 后缀无法识别时，显式指定文件格式（如 `pdf`, `image`）。

## 使用方式与接口地址

所有模型均推荐迁移至业务空间专属域名以获得更高稳定性。请根据地域替换 `{WorkspaceId}`。

### 1. 文本翻译 (OpenAI 兼容)

*   **Endpoint**: `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions`
*   **SDK**: 使用标准 OpenAI SDK，通过 `extra_body` 传递 `translation_options`。

```python
from openai import OpenAI

client = OpenAI(
    api_key="sk-xxx",
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

completion = client.chat.completions.create(
    model="qwen-mt-plus",
    messages=[{"role": "user", "content": "待翻译文本"}],
    extra_body={
        "translation_options": {
            "source_lang": "Chinese",
            "target_lang": "English",
            "terms": [{"source": "生物传感器", "target": "biological sensor"}]
        }
    }
)
```

### 2. 图像翻译 (DashScope 协议)

*   **Endpoint**: `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image2image/image-synthesis`
*   **模式**:
    *   **同步**: 直接返回 `output.image_url`。适用于 `qwen-mt-image-2.0`。
    *   **异步**: 需添加 Header `X-DashScope-Async: enable`，先获取 `task_id`，再轮询查询接口。`qwen-mt-image` 必须使用此模式。

### 3. 全模态翻译 (DashScope 协议)

*   **Endpoint**: `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`
*   **输入**: `input.fileUrl` (文件URL) 或 `input.source_texts` (文本数组)，二者必选其一。
*   **响应**: 成功时返回 `output.Data.TranslatedFileUrl` 或 `output.Data.TranslatedTexts`。

## 限制与注意事项

1.  **地域与域名迁移**
    阿里云百炼已推出业务空间专属域名（如 `*.cn-beijing.maas.aliyuncs.com`），相比旧的 `dashscope.aliyuncs.com` 提供更优性能。**强烈建议**开发者迁移至新域名。现有旧域名仍可正常使用，但不再作为首选推荐。

2.  **文件规格限制**
    *   **图像**: 宽高需在 15-8192 像素之间，宽高比 1:10 至 10:1，大小不超过 100MB。URL 中不能包含中文字符。
    *   **文档/音频**: 单文件不超过 100MB，文档不超过 200 页，音频时长 3秒~60分钟。
    *   **格式**: 旧版二进制 Office 文件（`.doc`, `.ppt`）需转换为 OOXML 格式（`.docx`, `.pptx`）后方可上传。

3.  **模型版本差异矛盾点**
    > **注意**：关于 `qwen-mt-image` 与 `qwen-mt-image-2.0` 的语种支持存在显著差异。`2.0` 版本支持任意语种互译且允许同步调用；而基础版 `qwen-mt-image` 严格限制源或目标语言必须包含中文或英文，且**必须**使用异步调用流程。请在选型时仔细核对需求。

4.  **计费与用量**
    *   文本模型通常按 Token 计费。
    *   图像模型按生成的图像数量计费（`usage.image_count`）。
    *   全模态模型按输入 Token 总量计费，并在 `usage.input_tokens_details` 中细分文档、音频、图像等不同模态的消耗。

## 来源文档

- [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-api)
- [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image-api)
- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-uni-api)
- [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-translation-models)


