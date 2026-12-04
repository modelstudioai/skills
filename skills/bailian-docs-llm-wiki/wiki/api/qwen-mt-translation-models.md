# qwen mt translation models

百炼平台的 Qwen-MT 系列翻译模型覆盖文本、图片与全模态（文档/音频）翻译场景，通过 DashScope 标准协议提供同步与异步两种调用模式。开发者可根据输入类型选择对应模型 API，实现高保真的跨语言内容转换。

## 支持的模型与功能

根据[翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md)总览，平台提供三个翻译 API：

| 模型 | 用途 | 接口协议 |
|------|------|----------|
| **Qwen-MT** | 纯文本翻译 | OpenAI 兼容 + DashScope |
| **Qwen-MT-Image** | 图片翻译，还原图文排版 | DashScope |
| **Qwen-MT-Uni** | 全模态翻译（文本/文档/图片/音频） | DashScope |

其中 Qwen-MT-Uni 是最通用的入口，支持统一格式识别与原格式重构，详见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)。

### Qwen-MT-Uni 支持的输入格式

- **文本**：`str` 或 `list[str]`，输出保持相同形状
- **文档**：PDF、DOCX、PPTX、XLSX、TXT、HTML、Markdown
- **图像**：PNG、JPG/JPEG → 输出 JPG
- **音频**：MP3、WAV → 输出 MP3

> **注意**：旧版 `.doc` / `.ppt` 不受支持，需先转换为 `.docx` / `.pptx`。

## 关键参数

以下参数适用于 Qwen-MT-Uni 的同步和异步调用（请求体结构一致）：

| 参数 | 类型 | 必选 | 说明 |
|------|------|------|------|
| `model` | string | ✅ | 固定为 `qwen-mt-uni` |
| `input.fileUrl` | string | 二选一 | HTTP(S) 文件地址，服务端自动判断模态 |
| `input.source_texts` | string \| array | 二选一 | 文本输入，与 `fileUrl` 互斥 |
| `input.target_lang` | string | ✅ | 目标语言代码，如 `zh`、`en`、`ko` |
| `input.source_lang` | string | ❌ | 源语言代码，不填则自动识别 |
| `input.ext.domainHint` | string | ❌ | 领域提示（**仅支持英文**），最多 200 词 |
| `input.ext.glossary` | array | ❌ | 术语表，最多 100 组 `{src, tgt}` |
| `input.ext.sensitives` | array | ❌ | 敏感词列表（区分大小写），最多 50 项，命中则保留原文 |
| `input.ext.config.imageSegment` | bool | ❌ | 图像主体分割，开启后跳过主体上的文字翻译 |

## 使用方式

### 前提条件

获取并配置百炼 API Key 到环境变量 `DASHSCOPE_API_KEY`。

### 同步调用

适合文本、图片、小文件等耗时较短的场景。请求后直接返回翻译结果。

```bash
curl 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "qwen-mt-uni",
    "input": {
        "source_texts": ["Hello world", "Good morning"],
        "target_lang": "zh"
    }
}'
```

成功响应中，文本结果在 `output.Data.TranslatedTexts`，文件结果在 `output.Data.TranslatedFileUrl`。

### 异步调用

适合大文档、长音频等耗时较长的场景。流程分两步：

1. **创建任务**：请求头加 `X-DashScope-Async: enable`，返回 `task_id`
2. **轮询结果**：用 `task_id` 查询，直到 `output.task_status = SUCCEEDED`

```bash
# 步骤 1：创建任务
curl 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' \
  -H 'X-DashScope-Async: enable' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "qwen-mt-uni",
    "input": {
        "fileUrl": "https://example.com/document.pdf",
        "target_lang": "en"
    }
}'
```

`task_id` 有效期 24 小时，请勿重复创建任务。

### 错误处理

- **同步失败**：顶层出现字符串 `code`（如 `InvalidParameter`）+ `message`
- **异步失败**：`output.Success = false`，原因在 `output.Code` / `output.Message`

## 限制和注意事项

- 单文件不超过 **100 MB**，文档不超过 **200 页**
- 音频时长需在 **3 秒 ~ 60 分钟**之间
- URL 地址中**不能包含中文字符**
- `domainHint` 领域提示**只支持英文**描述
- `fileUrl` 与 `source_texts` 必须且只能提供一个
- 译后文件 URL 带签名且有有效期，需及时下载

> **注意**：[翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md)总览中将 Qwen-MT-Image 列为独立的图片翻译 API，而 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) 同样支持图片输入并具备排版还原能力。对于新项目建议优先使用 Qwen-MT-Uni 作为统一入口，除非有特定的 Image API 功能需求。

## 来源文档

- [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-translation-models)
- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-uni-api)


