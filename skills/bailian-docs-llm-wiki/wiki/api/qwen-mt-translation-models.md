# qwen mt translation models

Qwen-MT 是百炼平台上的专用机器翻译模型系列，覆盖纯文本翻译（Qwen-MT）、图像翻译（Qwen-MT-Image）和全模态翻译（Qwen-MT-Uni，支持文本/图片/音频/文档）。三类模型使用不同的接口协议：文本模型走 OpenAI 兼容的 `chat/completions`，图像与全模态模型走 DashScope 原生协议。本文汇总各模型的调用方式、关键参数与限制，便于开发者选型和集成。

## 模型与接口一览

| 模型 | 输入类型 | 协议 / 路径 | 同步 | 异步 |
| --- | --- | --- | --- | --- |
| `qwen-mt-plus` 等 Qwen-MT 文本模型 | 纯文本 | OpenAI 兼容 `/compatible-mode/v1/chat/completions` | 支持 | — |
| `qwen-mt-image-2.0` | 图片（55 语种互译） | DashScope `/api/v1/services/aigc/image2image/image-synthesis` | 支持 | 支持 |
| `qwen-mt-image` | 图片（需中/英之一） | 同上 | **不支持** | 必须异步 |
| `qwen-mt-uni` | 文本 / 图片 / 音频 / 文档 | DashScope `/api/v1/services/aigc/multimodal-generation/generation` | 支持 | 支持 |

详细参数分别见 [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)、[千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md) 与 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)。

### 地域与域名

- 华北2（北京）：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
- 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
- 美国（弗吉尼亚）：`https://{WorkspaceId}.us-east-1.maas.aliyuncs.com`（文本模型）

`{WorkspaceId}` 为业务空间 ID，可在控制台「业务空间详情」查看。各地域 API Key 不通用。

> **注意**：`https://dashscope.aliyuncs.com` / `https://dashscope-intl.aliyuncs.com` 为旧域名，虽仍可用，但官方建议迁移到业务空间专属域名。另外，`qwen-mt-image` 仅在华北2（北京）可用，`qwen-mt-image-2.0` 支持北京与新加坡；文档中 Qwen-MT-Uni 与图像翻译的示例 URL 均只给出北京地域。

## 关键参数

### 文本翻译：`translation_options`

通过 `extra_body`（Python）或请求体顶层（Node.js / HTTP）传入：

| 字段 | 说明 |
| --- | --- |
| `source_lang` | 源语言，语种全称（如 `Chinese`）或 `auto` 自动检测 |
| `target_lang` | 目标语言，如 `English` |
| `terms` | 术语干预，数组 `[{"source": "...", "target": "..."}]` |
| `tm_list` | 翻译记忆（相似句对参考），结构同 `terms` |
| `domains` | 领域提示（英文描述场景与风格） |

待翻译文本放在 `messages` 的最后一条 `user` 消息中，不支持多轮上下文语义。

### 图像翻译：`input` + `ext`

- `image_url`（必选）：公网可访问 URL，不能含中文字符。
- `source_lang` / `target_lang`（必选）：语种全称或编码，大小写不敏感；`source_lang` 可为 `auto`，两者不可相同。
- `ext.domainHint`：英文领域提示，建议 ≤200 个英文单词。
- `ext.sensitives`：敏感词数组，**完全匹配、区分大小写**，命中则保留原文，建议 ≤50 个。
- `ext.terminologies`：术语对 `[{"src": "...", "tgt": "..."}]`，语种须与源/目标语种一致。
- `ext.config.imageSegment`：`true` 时跳过图像主体（人物、商品、Logo）上的文字，默认 `false`。

### 全模态翻译：`input` + `ext`

- `fileUrl` 与 `source_texts` **二选一且必填其一**；`source_texts` 支持 `string` 或 `array<string>`，输出形状与输入一致。
- `target_lang`（必选）：语言代码，如 `zh`、`ko`；`source_lang` 可选，不填自动识别。
- `ext.domainHint`：英文领域提示，最多 200 个英文单词。
- `ext.format_hint`：`fileUrl` 无可识别后缀时显式指定格式（如 `pdf`、`image`）。
- `ext.sensitives`：最多 50 个非空字符串，区分大小写。
- `ext.glossary`：术语表，最多 100 组 `{"src": ..., "tgt": ...}`，支持空目标词（保持原文）。
- `ext.config.imageSegment`：仅图像生效，语义同图像翻译。

> **注意**：三条产品线的术语字段名不统一——文本模型用 `terms`（`source`/`target`），图像模型用 `ext.terminologies`（`src`/`tgt`），Uni 用 `ext.glossary`（`src`/`tgt`）。跨模型迁移代码时不能直接复用参数结构。

> **注意**：图像翻译的 `ext.config.skipImgSegment` 为旧参数（含义为"是否跳过主体分割"），与新的 `imageSegment` 语义方向相反，虽仍兼容但建议统一改用 `imageSegment`。

## 使用方式

### 文本翻译（OpenAI 兼容）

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
            "terms": [{"source": "生物传感器", "target": "biological sensor"}],
        }
    },
)
print(completion.choices[0].message.content)
```

Node.js SDK 需 v18+ 且运行在 ES Module 环境，`translation_options` 直接作为顶层参数传入。

### 图像翻译（同步，仅 2.0）

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image2image/image-synthesis' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
  "model": "qwen-mt-image-2.0",
  "input": {
    "image_url": "https://example.com/1.jpg",
    "source_lang": "zh",
    "target_lang": "en"
  }
}'
```

成功响应取 `output.image_url`（JPG，与原图同尺寸，**有效期 24 小时**），用量为 `usage.image_count`（固定 1）。

### 全模态翻译（同步 / 异步）

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
  "model": "qwen-mt-uni",
  "input": {"fileUrl": "https://example.com/a.pdf", "target_lang": "zh"}
}'
```

- 同步成功：`output.Data.FileType` 为 `strings` / `document` / `image` / `audio`；文本结果在 `output.Data.TranslatedTexts`，文件结果在 `output.Data.TranslatedFileUrl`（带签名、有有效期）。
- 异步：请求头加 `X-DashScope-Async: enable`，返回 `output.task_id`（有效期 24 小时），再轮询查询接口至 `output.task_status = SUCCEEDED`，然后判断 `output.Success`。

### 错误判定

- DashScope 协议（图像 / Uni 同步）：顶层出现字符串 `code` 即失败，原因在 `message`；顶层有 `output` 即成功。
- Uni 异步：`task_status = SUCCEEDED` 只表示任务执行完毕，业务成败还需看 `output.Success`，失败原因在 `output.Code` / `output.Message`。

> **注意**：不要把异步任务的 `SUCCEEDED` 直接当作翻译成功，这是 Uni 异步链路最容易踩的坑；同理，同步接口 HTTP 200 也可能携带业务错误码。

## 限制与注意事项

**输入限制**

- 图像翻译：JPG/JPEG/PNG/BMP/PNM/PPM/TIFF/WEBP；宽高 15–8192 px，宽高比 1:10–10:1；≤100 MB。
- Uni：文本 `str`/`list[str]`；PDF、DOCX、PPTX、XLSX、TXT、HTML、Markdown、PNG/JPG/JPEG、MP3/WAV。单文件 ≤100 MB，文档 ≤200 页，音频 3 秒–60 分钟。`.doc` / `.ppt` 需先转 OOXML。
- 所有 URL 均不得包含中文字符；本地文件需先上传获取临时公网 URL。

> **注意**：图像格式支持范围不一致——专用图像模型接受 BMP/TIFF/WEBP 等，而 Qwen-MT-Uni 的图像输入仅支持 PNG/JPG/JPEG。同一张 WEBP 图走 Uni 可能失败，需先转码或改用 `qwen-mt-image-2.0`。

**语种限制**

- `qwen-mt-image`：源语种或目标语种至少一项为中文或英文，不支持日→韩这类非中英语种直译。
- `qwen-mt-image-2.0`：55 语种任意互译，无此限制。
- 文本模型 `source_lang` 支持 `auto`；Uni 的 `source_lang` 留空即自动识别。

**输出与计费**

- 图像翻译输出统一为 JPG，URL 有效期 24 小时，需及时下载落盘。
- Uni 输出保持输入格式（Markdown 统一输出 `.md`，HTML 统一输出 `.html`，图像输出 `.jpg`，音频输出 `.mp3`）。
- Uni 按 `input_tokens` 计费，`usage` 中提供 `document_tokens` / `audio_tokens` / `character_tokens` / `image_tokens` 明细；图像翻译按张数计量。

**其他**

- `domainHint` 当前**只支持英文**，中文提示不生效。
- 敏感词与术语匹配均为完全匹配、区分大小写，不做模糊/子串匹配。
- 异步任务创建后请勿重复提交，使用 `task_id` 轮询即可。
- 调用前需完成 API Key 获取与环境变量配置；图像翻译可先在控制台 Playground 验证效果。

完整的参数枚举、语种列表与错误码请查阅 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) 和 [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)；文本模型的术语干预、翻译记忆完整示例见 [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)。

## 来源文档

- [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)
- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)
- [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)


