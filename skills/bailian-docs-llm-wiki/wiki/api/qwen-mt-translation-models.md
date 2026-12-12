# qwen mt translation models

百炼平台的 Qwen-MT 系列是面向翻译场景的专用模型族，按输入模态分为三条 API 线：文本翻译（Qwen-MT）、图片翻译（Qwen-MT-Image）和全模态翻译（Qwen-MT-Uni，支持文本/文档/图片/音频）。三者均支持术语干预、领域提示等定制化能力，但接口协议、参数命名和调用模式并不统一，接入时需按模态分别处理。本页汇总模型选型、关键参数、调用示例与限制。

## 模型与能力总览

根据 [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) 的划分：

| API | 模型名 | 输入 | 输出 | 协议 |
| --- | --- | --- | --- | --- |
| Qwen-MT | `qwen-mt-plus` | 文本（`messages`） | 译文文本 | OpenAI 兼容 / DashScope |
| Qwen-MT-Image | `qwen-mt-image-2.0`、`qwen-mt-image` | 图片 URL | JPG 图片 URL（与原图同尺寸） | DashScope `image2image/image-synthesis` |
| Qwen-MT-Uni | `qwen-mt-uni` | 文本 / 文档 / 图片 / 音频 URL | 同格式文件或文本 | DashScope `multimodal-generation/generation` |

选型建议：

- 纯文本、需要流式或复用 OpenAI SDK → Qwen-MT。
- 只做图片本地化、要求排版还原 → `qwen-mt-image-2.0`（55 语种任意互译，支持同步调用）。
- 混合模态、文档保格式翻译、音频翻译 → `qwen-mt-uni`。

> **注意**：`qwen-mt-image`（旧版）仅支持中/英文与其他语种互译，不支持非中英语种直译（如日→韩），且仅部署在华北2（北京）、必须使用异步调用；`qwen-mt-image-2.0` 无语种方向限制，可用地域为北京 + 新加坡，且支持同步调用。新项目应直接使用 `qwen-mt-image-2.0`。

## 关键参数

### Qwen-MT（文本）

参数细节见 [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)。翻译控制通过 `translation_options` 传入：

| 字段 | 说明 |
| --- | --- |
| `source_lang` | 源语种，支持语种全称（`Chinese`）或 `auto` 自动检测 |
| `target_lang` | 目标语种，如 `English` |
| `terms` | 术语干预，`[{"source": "...", "target": "..."}]` |
| `tm_list` | 翻译记忆（句对示例），结构同 `terms`，用于风格/句式对齐 |

待翻译文本放在 `messages` 的 `user` 消息中，不要写成指令式 prompt。

### Qwen-MT-Image（图片）

参数细节见 [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)。请求体为 `model` + `input`：

| 字段 | 必选 | 说明 |
| --- | --- | --- |
| `input.image_url` | 是 | 公网可访问图片 URL |
| `input.source_lang` | 是 | 语种全称/编码/`auto`，大小写不敏感 |
| `input.target_lang` | 是 | 语种全称/编码，需与源语种不同 |
| `input.ext.domainHint` | 否 | 领域提示，**仅支持英文**，建议 ≤200 个英文单词 |
| `input.ext.sensitives` | 否 | 敏感词数组，**区分大小写**、完全匹配才过滤，建议 ≤50 个 |
| `input.ext.terminologies` | 否 | 术语对 `[{"src": "...", "tgt": "..."}]`，语种需与源/目标语种一致 |
| `input.ext.config.imageSegment` | 否 | `true` 时跳过图像主体（人物、商品、Logo）上的文字，默认 `false` |

### Qwen-MT-Uni（全模态）

参数细节见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)：

| 字段 | 必选 | 说明 |
| --- | --- | --- |
| `input.fileUrl` | 条件必选 | 文件 URL，服务端自动判模态；与 `source_texts` 二选一 |
| `input.source_texts` | 条件必选 | `string` 或 `array<string>`，输出保持相同标量/数组形状 |
| `input.source_lang` | 否 | 不填自动识别 |
| `input.target_lang` | 是 | 目标语言代码，如 `ko` |
| `input.ext.domainHint` | 否 | 英文领域提示，≤200 词 |
| `input.ext.format_hint` | 否 | URL 无可识别后缀时显式指定格式，如 `pdf`、`image` |
| `input.ext.sensitives` | 否 | 区分大小写，≤50 个非空字符串，命中则保留原文且不送模型 |
| `input.ext.glossary` | 否 | 术语表 ≤100 组 `{"src","tgt"}`，支持空目标词（保持原文） |
| `input.ext.config.imageSegment` | 否 | 仅图像生效，语义同 Image API |

> **注意**：三条 API 的术语字段名不同——文本用 `translation_options.terms`、图片用 `ext.terminologies`、Uni 用 `ext.glossary`；`source_lang` 在 Image API 中为必选，在 Uni 中可省略。跨模态复用代码时不要直接套用同一份参数结构。

## 使用方式

### 接入地址

均建议使用业务空间专属域名（`{WorkspaceId}` 为百炼控制台「业务空间详情」中的业务空间 ID）：

| 用途 | 地址 |
| --- | --- |
| 文本（OpenAI 兼容，北京） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| 文本（新加坡 / 弗吉尼亚） | `...ap-southeast-1.maas.aliyuncs.com` / `...us-east-1.maas.aliyuncs.com` |
| 图片 | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image2image/image-synthesis` |
| 全模态 | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation` |

> **注意**：旧域名 `https://dashscope.aliyuncs.com`（北京）、`https://dashscope-intl.aliyuncs.com`（新加坡）仍可用，但官方建议迁移至业务空间专属域名以获得更好的性能与稳定性。各地域的 API Key 不通用。

### 文本翻译（OpenAI 兼容，Python）

```python
import os
from openai import OpenAI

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
            "target_lang": "English",
            "terms": [{"source": "石墨烯", "target": "graphene"}],
        }
    },
)
print(completion.choices[0].message.content)
```

Node.js（v18+，ES Module）中 `translation_options` 可直接作为顶层字段传入；curl 调用时同样置于请求体顶层。

### 图片翻译（同步）

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image2image/image-synthesis' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model": "qwen-mt-image-2.0",
    "input": {
        "image_url": "https://example.com/a.webp",
        "source_lang": "zh",
        "target_lang": "en"
    }
}'
```

成功响应：`output.image_url`（JPG，有效期 24 小时）、`usage.image_count`（固定 1）、`request_id`。失败时返回顶层 `code` / `message`。

### 全模态翻译（异步）

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' \
--header 'X-DashScope-Async: enable' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model": "qwen-mt-uni",
    "input": {"fileUrl": "https://example.com/a.pdf", "target_lang": "zh"}
}'
```

流程：创建任务拿 `task_id` → 轮询查询接口直到 `output.task_status = SUCCEEDED` → 再判断 `output.Success`（`false` 时看 `output.Code` / `output.Message`）。

### 结果解析约定

- **Image / Uni 同步**：顶层出现字符串 `code` 即失败；否则存在 `output` 即成功。
- **Uni 成功结果**：`output.Data.FileType` ∈ `strings` / `document` / `image` / `audio`；传 `source_texts` 返回 `TranslatedTexts`，传 `fileUrl` 返回带签名有效期的 `TranslatedFileUrl`。
- **Uni 计费**：`usage` 在 `output` 之外的顶层，按 `input_tokens` 计费，并提供 `document_tokens` / `audio_tokens` / `character_tokens` / `image_tokens` 明细。

> **注意**：Uni 的 `output.Code` 是整型业务码（成功为 `200`），而顶层 `code` 是字符串错误码（如 `InvalidParameter`）；两者含义不同，判断成败时不要混用。

## 限制和注意事项

**输入限制**

- 图片（Image API）：格式 JPG/JPEG/PNG/BMP/PNM/PPM/TIFF/WEBP；宽高均在 15–8192 px，宽高比 1:10–10:1；≤100 MB。
- Uni：单文件 ≤100 MB，文档 ≤200 页，音频时长 3 秒–60 分钟；支持 PDF、DOCX、PPTX、XLSX、TXT、HTML、Markdown、PNG/JPG/JPEG、MP3/WAV。
- 所有 URL 必须公网可访问且**不含中文字符**；本地文件需先上传获取临时 URL。
- 旧版二进制 `.doc` / `.ppt` 需先转换为 `.docx` / `.pptx`。

**输出与时效**

- Image 输出固定 JPG，与原图同尺寸，URL 有效期 24 小时，需及时下载落盘。
- Uni 译后文件 URL 带签名且有有效期；`task_id` 有效期 24 小时。
- 异步任务**不要重复创建**，用同一 `task_id` 轮询即可。

**调用模式**

- 同步适合文本、图片、小文件；大文档、长音频用异步（请求头 `X-DashScope-Async: enable`）。
- 缺少该请求头即走同步模式；`qwen-mt-image`（旧版）不支持同步，必须带该头。

**兼容性与文案约束**

> **注意**：Image API 的 `skipImgSegment`（是否跳过主体分割）为旧参数名，语义与新参数 `imageSegment`（是否开启主体分割）相反。旧参数仍兼容，但迁移时务必核对布尔取值，建议统一改用 `imageSegment`。

- `domainHint` 当前仅支持英文描述，中文提示不生效。
- `sensitives` 区分大小写且要求**完全匹配**，不是子串过滤；命中后保留原文。
- 术语对语种必须与 `source_lang` / `target_lang` 对应，否则干预可能失效。
- 调用前需完成 API Key 获取与环境变量配置；使用 OpenAI SDK 时需安装 SDK。图片翻译可先在控制台 Playground 验证效果再写代码。

## 来源文档

- [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-translation-models)
- [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-api)
- [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image-api)
- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-uni-api)


