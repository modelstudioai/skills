# qwen mt translation models

阿里云百炼平台提供基于 Qwen 系列的翻译模型服务，涵盖文本、图像及全模态（文档/音频）翻译场景。开发者可通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope 原生 API 调用 `qwen-mt-plus`、`qwen-mt-image` 和 `qwen-mt-uni` 等模型，实现高保真、多语种的本地化内容生成。本文档汇总了各模型的适用场景、关键参数配置及调用限制。

## 支持的模型与功能

根据输入数据类型和业务需求，百炼平台主要提供以下三类翻译模型：

| 模型名称 | 核心能力 | 适用场景 | 参考文档 |
| :--- | :--- | :--- | :--- |
| **Qwen-MT** (`qwen-mt-plus`) | 纯文本翻译 | 聊天消息、短文本、需要术语干预或翻译记忆的场景 | [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md) |
| **Qwen-MT-Image** (`qwen-mt-image`, `qwen-mt-image-2.0`) | 图片内文字翻译 | 海报、UI截图、商品图，需保留原始排版 | [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md) |
| **Qwen-MT-Uni** (`qwen-mt-uni`) | 全模态翻译 | PDF、Word、PPT、Excel、HTML、Markdown、音频及混合内容 | [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) |

> **注意**：
> - `qwen-mt-image` 旧版模型仅支持中文/英文与其他语种互译，不支持非中英语种间直接翻译（如日译韩）。
> - `qwen-mt-image-2.0` 支持 55 种语言间的自由互译，且具备更精准的排版还原能力。
> - `qwen-mt-uni` 是最新的全模态模型，建议新项目优先使用，以统一处理多种文件格式。

## 关键参数配置

不同模型的参数结构略有差异，但核心逻辑均围绕“源语言”、“目标语言”及“扩展控制”展开。

### 1. 基础语言参数
所有模型均需指定 `source_lang` 和 `target_lang`。
- **取值格式**：支持语种全称（如 `Chinese`）、ISO 编码（如 `zh`, `en`）或 `auto`（自动检测，部分模型支持）。
- **大小写**：通常对大小写不敏感，但敏感词过滤等功能可能区分大小写。

### 2. 高级控制参数 (ext / translation_options)
为了提升专业领域的翻译质量，各模型提供了类似的扩展字段：

*   **术语干预 (Terms/Glossary)**：
    *   用于强制特定词汇的翻译结果。
    *   **Qwen-MT**: 在 `translation_options.terms` 中传入 `{source, target}` 列表。
    *   **Qwen-MT-Image/Uni**: 在 `ext.terminologies` 或 `ext.glossary` 中传入 `{src, tgt}` 列表。
    *   *示例*：`{"src": "生物传感器", "tgt": "biological sensor"}`

*   **领域提示 (Domain Hint)**：
    *   通过自然语言描述使用场景，引导译文风格。
    *   **限制**：当前仅支持**英文**描述，建议不超过 200 个单词。
    *   *示例*：`"Translate into clear, engaging customer service language."`

*   **敏感词过滤 (Sensitives)**：
    *   在翻译前过滤完全匹配的文本，保留原文不发送给模型。
    *   **限制**：区分大小写，单次请求建议不超过 50 个词。

*   **翻译记忆 (TM List)**：
    *   仅 **Qwen-MT** 支持。传入历史翻译对 `{source, target}`，模型会参考这些上下文以保持术语一致性。

*   **图像主体分割 (Image Segment)**：
    *   仅 **Qwen-MT-Image/Uni** 支持。设置 `imageSegment: true` 可跳过对人物、Logo 等主体上文字的翻译，避免破坏视觉焦点。

## 使用方式

### 接入地址与认证
所有模型均使用阿里云百炼 API Key 进行认证。建议使用业务空间专属域名以提升稳定性。

*   **北京地域 Base URL**: `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
*   **新加坡地域 Base URL**: `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
*   **美国地域 Base URL**: `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com`

> **注意**：阿里云已推出业务空间专属域名，建议从通用的 `dashscope.aliyuncs.com` 迁移至上述带 `{WorkspaceId}` 的新域名。现有通用域名仍可用，但新域名性能更优。

### 调用模式

#### 1. Qwen-MT (文本)
支持 **[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)**。可直接使用 OpenAI SDK 调用，只需修改 `base_url` 和 `api_key`。

```python
from openai import OpenAI

client = OpenAI(
    api_key="sk-xxx",
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

completion = client.chat.completions.create(
    model="qwen-mt-plus",
    messages=[{"role": "user", "content": "你好"}],
    extra_body={
        "translation_options": {
            "source_lang": "Chinese",
            "target_lang": "English"
        }
    }
)
```

#### 2. Qwen-MT-Image & Qwen-MT-Uni (文件/图像)
采用 **DashScope 标准协议**，分为同步和异步两种模式。

*   **同步调用**：适用于小文件或耗时较短的任务。请求后直接返回结果（URL 或文本）。
    *   Endpoint: `/api/v1/services/aigc/image2image/image-synthesis` (Image) 或 `/api/v1/services/aigc/multimodal-generation/generation` (Uni)
*   **异步调用**：适用于大文档、长音频或高并发场景。
    *   需在 Header 中添加 `X-DashScope-Async: enable`。
    *   第一步：提交任务获取 `task_id`。
    *   第二步：轮询查询接口直到状态为 `SUCCEEDED`。

## 限制与注意事项

1.  **文件大小与格式**：
    *   **Qwen-MT-Image**: 图片宽/高需在 15-8192 像素之间，宽高比 1:10 至 10:1，单张不超过 100MB。输出固定为 JPG 格式。
    *   **Qwen-MT-Uni**: 单文件不超过 100MB，文档不超过 200 页，音频时长 3秒~60分钟。不支持旧版二进制 `.doc`/`.ppt`，需转换为 OOXML (`.docx`/`.pptx`)。

2.  **URL 规范**：
    *   所有传入的文件 URL 必须公网可访问。
    *   **严禁**在 URL 中包含中文字符，否则可能导致解析失败。

3.  **结果有效期**：
    *   生成的图片或文档下载链接通常有 **24小时** 有效期，请及时下载保存。

4.  **模型选择建议**：
    *   若仅需翻译纯文本，使用 `qwen-mt-plus` 成本最低且延迟最小。
    *   若涉及复杂排版图片，优先尝试 `qwen-mt-image-2.0`。
    *   若需处理 Office 文档或音视频，必须使用 `qwen-mt-uni`，其他模型不支持此类输入。

## 来源文档

- [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-translation-models)
- [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-api)
- [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image-api)
- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-uni-api)


