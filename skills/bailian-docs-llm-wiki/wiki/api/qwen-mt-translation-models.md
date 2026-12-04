# qwen mt translation models

Qwen-MT 是百炼平台提供的专用机器翻译模型系列，覆盖纯文本、图像和全模态（文档/音频）三大场景。开发者可根据输入类型选择对应模型：`qwen-mt-plus` / `qwen-mt-turbo` 用于文本翻译，`qwen-mt-image` / `qwen-mt-image-2.0` 用于图像翻译并保留排版，`qwen-mt-uni` 则统一处理文本、图片、文档和音频的翻译需求。三者均支持术语干预、领域提示等自定义能力，通过 DashScope API 或 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用。

## 支持的模型与功能

### 文本翻译：Qwen-MT

通过 [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md) 可了解完整参数。该模型提供两个版本：

| 模型名称 | 定位 |
|---|---|
| `qwen-mt-plus` | 高质量翻译，适合对译文质量要求较高的场景 |
| `qwen-mt-turbo` | 快速翻译，适合低延迟场景 |

核心功能：
- **术语干预**（`terms`）：指定源词到目标词的固定译法
- **翻译记忆**（`tm_list`）：提供参考译文对，引导模型输出风格一致的翻译
- **领域提示**（`domains`）：用英文描述翻译场景和风格要求
- **自动语种检测**：`source_lang` 设为 `auto` 即可

### 图像翻译：Qwen-MT-Image

根据 [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)，图像翻译模型可精准翻译图中文字并还原原始排版：

| 模型名称 | 语种支持 | 可用地域 | 同步调用 |
|---|---|---|---|
| `qwen-mt-image-2.0` | 55 种语言任意互译 | 华北2（北京）、新加坡 | ✅ 支持 |
| `qwen-mt-image` | 中/英文与其他语种互译（不支持非中英语种间直译） | 华北2（北京） | ❌ 仅异步 |

核心功能：
- **术语干预**（`terminologies`）：为特定术语设定固定译文
- **敏感词过滤**（`sensitives`）：完全匹配的文本在翻译前被过滤，大小写敏感
- **领域提示**（`domainHint`）：英文描述使用场景，不超过 200 个英文单词
- **图像主体分割**（`imageSegment`）：开启后跳过人物、商品、Logo 上的文字

### 全模态翻译：Qwen-MT-Uni

[Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) 描述了这一统一翻译模型的能力。它通过智能路由自动识别输入模态，支持以下格式：

| 输入类型 | 支持格式 | 输出格式 |
|---|---|---|
| 文本 | `string` / `list[string]` | 保持相同形状 |
| 文档 | PDF、DOCX、PPTX、XLSX、TXT、HTML、Markdown | 与输入相同 |
| 图像 | PNG、JPG、JPEG | JPG |
| 音频 | MP3、WAV | MP3 |

核心功能与 Qwen-MT-Image 类似，额外支持：
- **术语表**（`glossary`）：最多 100 组术语对，支持保持原文、指定翻译和空目标词
- **格式提示**（`format_hint`）：当 URL 无可识别后缀时显式指定格式

> **注意**：旧版二进制 Word（`.doc`）和 PowerPoint（`.ppt`）需先转换为 `.docx` / `.pptx` 再传入 Qwen-MT-Uni。

## 关键参数对比

### 输入参数

| 参数 | Qwen-MT（文本） | Qwen-MT-Image（图像） | Qwen-MT-Uni（全模态） |
|---|---|---|---|
| 输入内容 | `messages[].content`（文本） | `input.image_url`（图片 URL） | `input.fileUrl` 或 `input.source_texts`（二选一） |
| 源语种 | `translation_options.source_lang` | `input.source_lang`（必填） | `input.source_lang`（可选，默认自动检测） |
| 目标语种 | `translation_options.target_lang` | `input.target_lang`（必填） | `input.target_lang`（必填） |
| 术语干预 | `translation_options.terms`（`source`/`target`） | `input.ext.terminologies`（`src`/`tgt`） | `input.ext.glossary`（`src`/`tgt`） |
| 翻译记忆 | `translation_options.tm_list` | — | — |
| 领域提示 | `translation_options.domains` | `input.ext.domainHint` | `input.ext.domainHint` |
| 敏感词 | — | `input.ext.sensitives` | `input.ext.sensitives` |
| 主体分割 | — | `input.ext.config.imageSegment` | `input.ext.config.imageSegment`（仅图像生效） |

> **注意**：三个模型的术语干预字段名不同——文本模型用 `terms`（键为 `source`/`target`），图像模型用 `terminologies`（键为 `src`/`tgt`），全模态模型用 `glossary`（键为 `src`/`tgt`）。集成时需注意区分。

### 文件限制

| 限制项 | Qwen-MT-Image | Qwen-MT-Uni |
|---|---|---|
| 文件大小 | ≤ 100 MB | ≤ 100 MB |
| 图像尺寸 | 宽高 15–8192 px，宽高比 1:10–10:1 | 同左（图像模态） |
| 图像格式 | JPG/JPEG/PNG/BMP/PNM/PPM/TIFF/WEBP | PNG/JPG/JPEG |
| 文档页数 | — | ≤ 200 页 |
| 音频时长 | — | 3 秒–60 分钟 |
| URL 要求 | 不含中文字符，公网可访问 | 同左 |

## 使用方式

### 接口协议与端点

| 模型 | 协议 | 端点路径 |
|---|---|---|
| Qwen-MT | OpenAI 兼容 / DashScope | `/compatible-mode/v1/chat/completions` |
| Qwen-MT-Image | DashScope | `/api/v1/services/aigc/image2image/image-synthesis` |
| Qwen-MT-Uni | DashScope | `/api/v1/services/aigc/multimodal-generation/generation` |

所有端点的域名格式为 `https://{WorkspaceId}.<region>.maas.aliyuncs.com`，其中 `{WorkspaceId}` 替换为百炼业务空间 ID。

### 同步与异步调用

**Qwen-MT（文本）**：仅支持同步调用，通过 OpenAI SDK 或 HTTP 请求直接获取结果。

**Qwen-MT-Image（图像）**：
- `qwen-mt-image-2.0`：支持同步和异步
- `qwen-mt-image`：**必须使用异步模式**（请求头加 `X-DashScope-Async: enable`）

**Qwen-MT-Uni（全模态）**：支持同步和异步，建议大文档、长音频使用异步模式。

异步调用流程统一为两步：
1. 发送请求（带 `X-DashScope-Async: enable` 头），获取 `task_id`
2. 轮询查询接口，直到 `task_status` 为 `SUCCEEDED`，获取结果

`task_id` 有效期 24 小时，请勿重复创建任务。

### 代码示例

**文本翻译（OpenAI SDK）**：

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen-mt-plus",
    messages=[{"role": "user", "content": "我看到这个视频后没有笑"}],
    extra_body={
        "translation_options": {
            "source_lang": "Chinese",
            "target_lang": "English"
        }
    }
)
print(completion.choices[0].message.content)
```

**图像翻译（HTTP 同步）**：

```bash
curl 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image2image/image-synthesis' \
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

**全模态翻译（HTTP 同步，文档输入）**：

```bash
curl 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' \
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

### 响应结构差异

| 模型 | 成功标志 | 结果位置 | 用量统计 |
|---|---|---|---|
| Qwen-MT | `choices[0].message.content` 有值 | `choices[0].message.content` | `usage.prompt_tokens` / `completion_tokens` |
| Qwen-MT-Image | 顶层有 `output` | `output.image_url`（JPG，24h 有效） | `usage.image_count`（固定为 1） |
| Qwen-MT-Uni | `output.Success == true` | `output.Data.TranslatedTexts` 或 `output.Data.TranslatedFileUrl` | `usage.input_tokens` / `output_tokens`（含按模态明细） |

失败时，Qwen-MT-Image 和 Qwen-MT-Uni 均在顶层返回 `code`（字符串）和 `message`。

## 限制和注意事项

1. **语种限制**：`qwen-mt-image` 要求源语种或目标语种至少有一项为中文或英文，不支持如日语→韩语的直译。`qwen-mt-image-2.0` 无此限制，支持 55 种语言任意互译。

2. **领域提示仅支持英文**：三个模型的领域提示（`domains` / `domainHint`）均只接受英文描述，建议不超过 200 个英文单词。

3. **敏感词匹配规则**：图像和全模态模型的敏感词过滤为**完全匹配、大小写敏感**，建议单次不超过 50 个。

4. **输出文件有效期**：图像翻译和全模态翻译返回的文件 URL 均有有效期（图像翻译为 24 小时），请及时下载保存。

5. **地域可用性**：
   - Qwen-MT 文本模型：华北2（北京）、新加坡、美国（弗吉尼亚）
   - `qwen-mt-image-2.0`：华北2（北京）、新加坡
   - `qwen-mt-image`：仅华北2（北京）
   - Qwen-MT-Uni：华北2（北京）

6. **`fileUrl` 与 `source_texts` 互斥**：Qwen-MT-Uni 的两个输入字段必须且只能提供一个，不可同时传入。

> **注意**：`qwen-mt-image` 旧版参数 `skipImgSegment`（是否跳过主体分割）仍受支持但已废弃，建议迁移至新参数 `imageSegment`（语义相反：`true` 表示开启分割即跳过主体文字）。

## 来源文档

- [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image-api)
- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-uni-api)
- [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-api)


