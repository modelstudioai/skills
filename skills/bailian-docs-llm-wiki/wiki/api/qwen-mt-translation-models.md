# qwen mt translation models

Qwen-MT 是阿里云百炼提供的专用翻译模型系列，覆盖文本、图片和全模态（文档/音频）翻译场景。该系列包含三个子产品线：面向纯文本的 Qwen-MT、面向图像排版还原的 Qwen-MT-Image，以及支持多格式文件输入的全模态翻译模型 Qwen-MT-Uni。开发者可根据输入类型和输出需求选择对应 API 进行集成。

## 支持的模型与功能

根据[翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md)总览，百炼翻译模型分为以下三类：

| 模型 | 用途 | 可用模型名称 | 可用地域 |
|------|------|-------------|---------|
| **Qwen-MT** | 纯文本翻译 | `qwen-mt-plus` | 北京、新加坡、美国（弗吉尼亚） |
| **Qwen-MT-Image** | 图片文字翻译，保留原始排版 | `qwen-mt-image-2.0`、`qwen-mt-image` | 北京；`qwen-mt-image-2.0` 额外支持新加坡 |
| **Qwen-MT-Uni** | 全模态翻译（文本/文档/图片/音频） | `qwen-mt-uni` | 北京 |

### Qwen-MT（文本翻译）

通过 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)或 DashScope API 调用，支持术语干预（terms）、翻译记忆（tm_list）等高级功能。详见 [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)。

### Qwen-MT-Image（图片翻译）

精准翻译图像中的文字并保留原始排版，支持领域提示、敏感词过滤、术语干预和商品主体检测。两个版本的主要区别：

- **`qwen-mt-image-2.0`**：支持 55 个语种之间任意互译，同时支持同步和异步调用。
- **`qwen-mt-image`**：仅支持中文/英文与其他语种之间的互译，不支持非中英语种直接互译（如日→韩），且**必须使用异步调用**。

> **注意**：旧版参数名 `skipImgSegment`（是否跳过图像主体分割）已被 `imageSegment` 替代。为保持兼容旧参数仍受支持，但建议使用新参数名。语义相反：`imageSegment: true` 表示开启主体分割（跳过主体文字翻译），而旧参数 `skipImgSegment: true` 表示跳过分割。迁移时请注意逻辑取反。

详见 [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)。

### Qwen-MT-Uni（全模态翻译）

支持文本字符串、PDF、Word、PowerPoint、Excel、TXT、HTML、Markdown、图片和音频的统一翻译入口，输出保持原格式。详见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)。

## 关键参数

### Qwen-MT 文本翻译参数

通过 `translation_options` 对象传递翻译配置（OpenAI SDK 中放在 `extra_body` 内）：

| 参数 | 类型 | 必选 | 说明 |
|------|------|------|------|
| `source_lang` | string | 否 | 源语言，如 `"Chinese"`、`"auto"`（自动检测） |
| `target_lang` | string | 是 | 目标语言，如 `"English"` |
| `terms` | array | 否 | 术语干预列表，每项含 `source` 和 `target` |
| `tm_list` | array | 否 | 翻译记忆列表，每项含 `source` 和 `target`，用于风格参考 |

### Qwen-MT-Image / Qwen-MT-Uni 共用扩展参数

通过 `input.ext` 对象传递：

| 参数 | 类型 | 说明 |
|------|------|------|
| `domainHint` | string | 领域提示，**仅支持英文**，建议不超过 200 个英文单词 |
| `sensitives` | array\<string\> | 敏感词列表，完全匹配时保留原文不翻译，区分大小写，最多 50 个 |
| `terminologies` / `glossary` | array\<object\> | 术语表，每项含 `src` 和 `tgt`，最多 100 组 |
| `config.imageSegment` | bool | 是否开启图像主体分割，`true` 时跳过主体上的文字翻译 |

> **注意**：Qwen-MT-Image 中术语字段名为 `terminologies`，而 Qwen-MT-Uni 中为 `glossary`，两者结构相同（`{src, tgt}`），但字段名不同，集成时需注意区分。

## 使用方式

### 接入地址

所有模型均推荐使用业务空间专属域名：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com
```

其中 `{WorkspaceId}` 为百炼控制台中的业务空间 ID。各地域域名：

| 地域 | 域名 |
|------|------|
| 华北2（北京） | `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` |
| 新加坡 | `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com` |
| 美国（弗吉尼亚） | `{WorkspaceId}.us-east-1.maas.aliyuncs.com` |

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可使用，但官方建议迁移至专属域名以获得更好的性能和稳定性。各地域的 API Key 不同，不可混用。

### Qwen-MT 文本翻译示例（Python，OpenAI 兼容）

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen-mt-plus",
    messages=[{"role": "user", "content": "待翻译文本"}],
    extra_body={
        "translation_options": {
            "source_lang": "Chinese",
            "target_lang": "English",
            "terms": [{"source": "百炼", "target": "Model Studio"}]
        }
    }
)
print(completion.choices[0].message.content)
```

### Qwen-MT-Image 图片翻译示例（curl，同步）

```bash
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image2image/image-synthesis' \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
-d '{
    "model": "qwen-mt-image-2.0",
    "input": {
        "image_url": "https://example.com/image.jpg",
        "source_lang": "zh",
        "target_lang": "en"
    }
}'
```

响应中 `output.image_url` 为译后图片地址（JPG 格式，有效期 24 小时）。

### Qwen-MT-Uni 全模态翻译示例（curl，同步）

```bash
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' \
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

文本输入使用 `source_texts` 字段（string 或 array\<string\>），与 `fileUrl` 二选一。

### 异步调用

Qwen-MT-Image 和 Qwen-MT-Uni 均支持异步模式，流程一致：

1. **创建任务**：在请求头中添加 `X-DashScope-Async: enable`，其余参数不变。响应返回 `task_id`。
2. **轮询结果**：使用 `task_id` 查询任务状态，直到 `task_status` 为 `SUCCEEDED` 或 `FAILED`。

`task_id` 有效期 24 小时，请勿重复创建任务。

## 限制和注意事项

### 文件与输入限制

| 约束项 | Qwen-MT-Image | Qwen-MT-Uni |
|--------|--------------|-------------|
| 单文件大小 | ≤ 100 MB | ≤ 100 MB |
| 图片尺寸 | 宽高 15–8192 px，宽高比 1:10–10:1 | — |
| 文档页数 | — | ≤ 200 页 |
| 音频时长 | — | 3 秒–60 分钟 |
| URL 要求 | 不能包含中文字符 | 不能包含中文字符 |

### 格式支持

- **Qwen-MT-Image 输入**：JPG、JPEG、PNG、BMP、PNM、PPM、TIFF、WEBP；输出固定为 JPG。
- **Qwen-MT-Uni 输入**：PDF、DOCX、PPTX、XLSX、TXT、HTML、Markdown、PNG、JPG、MP3、WAV；输出保持原格式（图片输出 JPG，音频输出 MP3）。
- 旧版 `.doc` / `.ppt` 需先转换为 `.docx` / `.pptx` 再传入 Qwen-MT-Uni。

### 其他注意事项

- `domainHint` 领域提示**仅支持英文**描述，不支持中文或其他语言。
- 敏感词匹配为**完全匹配且区分大小写**，部分匹配不会触发过滤。
- 译后文件 URL 带签名且有时效（通常 24 小时），请及时下载保存。
- Qwen-MT-Uni 同步响应中，顶层出现 `code` 字符串字段表示失败；成功时结果在 `output.Data` 中。异步响应需检查 `output.Success` 判断业务是否成功。

## 来源文档

- [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-translation-models)
- [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-api)
- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-uni-api)
- [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image-api)


