# qwen mt translation models

Qwen-MT 是百炼平台提供的专用机器翻译模型系列，覆盖纯文本、图像以及文档/音频等多模态输入场景。系列包含三条产品线：面向文本的 Qwen-MT（[OpenAI 兼容接口](../concepts/openai-compatible-api.md)）、面向图像的 Qwen-MT-Image（DashScope 图像接口）和面向全模态统一翻译的 Qwen-MT-Uni（DashScope 多模态接口）。三者均支持术语干预、领域提示等定制能力，但在调用协议、参数命名和支持范围上存在差异，接入前需按场景选型。

## 模型选型

| 模型 | 输入类型 | 调用协议 | 可用地域 |
| --- | --- | --- | --- |
| `qwen-mt-plus` | 纯文本 | OpenAI 兼容 / DashScope | 北京、新加坡、美国（弗吉尼亚） |
| `qwen-mt-image-2.0` | 图像 | DashScope image2image | 北京、新加坡 |
| `qwen-mt-image` | 图像 | DashScope image2image（仅异步） | 北京 |
| `qwen-mt-uni` | 文本 / 图像 / 文档 / 音频 | DashScope multimodal-generation | 北京 |

选型建议：

- **只翻译文本**：用 `qwen-mt-plus`，可直接复用 OpenAI SDK，详见 [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)。
- **只翻译图片且需要保留排版**：用 `qwen-mt-image-2.0`，支持 55 个语种任意互译；旧版 `qwen-mt-image` 要求源语种或目标语种至少一项为中文或英文，不支持非中英语种直接互译（如日→韩），详见 [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)。
- **混合模态或文档翻译（PDF/Word/PPT/Excel/音频）**：用 `qwen-mt-uni`，一个接口自动识别模态并保持原格式输出，详见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)。

> **注意**：`qwen-mt-image` 与 `qwen-mt-image-2.0` 的语种限制不同，且前者不支持同步调用（必须携带 `X-DashScope-Async: enable` 请求头）。新项目建议直接使用 2.0 版本。

## 关键参数

### 公共参数

所有模型均需指定源/目标语种：

- `source_lang`：源语种，支持语种全称（`Chinese`）、编码（`zh`）或 `auto`（自动检测），大小写不敏感。Qwen-MT-Uni 中该字段可选，不填即自动识别。
- `target_lang`：目标语种（必选），不能与源语种相同。

### 定制能力参数对照

三个产品线的定制功能语义一致，但**字段名和位置不同**，迁移时需注意：

| 功能 | Qwen-MT（文本） | Qwen-MT-Image | Qwen-MT-Uni |
| --- | --- | --- | --- |
| 参数容器 | `translation_options` | `input.ext` | `input.ext` |
| 术语干预 | `terms`：`{source, target}` | `terminologies`：`{src, tgt}` | `glossary`：`{src, tgt}`，最多 100 组 |
| 领域提示 | — | `domainHint`（仅英文，≤200 词） | `domainHint`（仅英文，≤200 词） |
| 敏感词过滤 | — | `sensitives`（完全匹配、区分大小写，建议 ≤50 个） | `sensitives`（同左，最多 50 个） |
| 翻译记忆 | `tm_list`：`{source, target}` | — | — |
| 主体分割 | — | `config.imageSegment` | `config.imageSegment`（仅图像生效） |

> **注意**：图像翻译的旧版参数 `skipImgSegment`（是否跳过主体分割）仍受兼容支持，但语义与新参数 `imageSegment` 相反，建议统一改用 `imageSegment`。

## 使用方式

### 前提条件

获取百炼 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。各地域的 API Key 与请求域名不同，不可混用。

### 文本翻译（OpenAI 兼容）

请求地址：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions`（`{WorkspaceId}` 替换为业务空间 ID）。待翻译文本放入 `messages` 的 user content，翻译选项通过 `extra_body.translation_options` 传入：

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
    extra_body={"translation_options": {
        "source_lang": "Chinese",
        "target_lang": "English",
        "terms": [{"source": "石墨烯", "target": "graphene"}]
    }}
)
print(completion.choices[0].message.content)
```

完整参数与 Node.js/curl 示例见 [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)。

### 图像翻译（DashScope）

请求地址：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image2image/image-synthesis`

- **同步**（仅 `qwen-mt-image-2.0`）：直接返回 `output.image_url`。
- **异步**：请求头加 `X-DashScope-Async: enable`，先返回 `task_id`，再轮询查询接口获取结果。`task_id` 有效期 24 小时，请勿重复创建任务。

```bash
curl 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image2image/image-synthesis' \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
-d '{
  "model": "qwen-mt-image-2.0",
  "input": {
    "image_url": "https://example.com/source.webp",
    "source_lang": "zh",
    "target_lang": "en",
    "ext": {"terminologies": [{"src": "应用程序接口", "tgt": "API"}]}
  }
}'
```

输出为与原图同尺寸的 JPG，URL 有效期 24 小时，请及时下载保存。详细参数见 [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)。

### 全模态翻译（Qwen-MT-Uni）

请求地址：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`

输入二选一（必须且只能提供一个）：

- `source_texts`：字符串或字符串数组，输出保持相同的标量/数组形状；
- `fileUrl`：文件公网 URL，服务端自动判断模态；无后缀时用 `ext.format_hint` 显式指定（如 `pdf`、`image`）。

同步适合文本、图片、小文件；大文档、长音频建议异步（加 `X-DashScope-Async: enable` 后轮询 `task_status` 至 `SUCCEEDED`，再检查 `output.Success`）。成功响应中：

- 文本结果在 `output.Data.TranslatedTexts`；
- 文件结果在 `output.Data.TranslatedFileUrl`（带签名、有有效期）；
- 用量在顶层 `usage`，按 `input_tokens` 计费，含 `document_tokens`/`audio_tokens`/`character_tokens`/`image_tokens` 明细。

失败判定：同步看顶层是否出现字符串 `code`；异步看 `output.Success` 是否为 `false`（原因在 `output.Code`/`output.Message`）。完整说明见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)。

## 限制和注意事项

**输入限制**

- 图像（Qwen-MT-Image）：JPG/JPEG/PNG/BMP/PNM/PPM/TIFF/WEBP，宽高 15–8192 px，宽高比 1:10–10:1，≤100 MB。
- 文件（Qwen-MT-Uni）：单文件 ≤100 MB，文档 ≤200 页，音频时长 3 秒–60 分钟；`.doc`/`.ppt` 需先转换为 `.docx`/`.pptx`。
- 所有 URL 必须公网可访问（HTTP/HTTPS），且**不能包含中文字符**。本地文件需先上传获取临时 URL。

**输出与时效**

- 图像输出统一为 JPG；文档输出格式与输入一致（Markdown 统一输出 `.md`，HTML 统一输出 `.html`）。
- 结果 URL 和异步 `task_id` 有效期均为 24 小时，需及时下载/轮询。

**其他**

- `domainHint` 仅支持英文描述；`sensitives` 为完全匹配且区分大小写，命中后保留原文不送模型。
- 术语对的语种必须与 `source_lang`/`target_lang` 对应。
- 建议使用业务空间专属域名 `https://{WorkspaceId}.<region>.maas.aliyuncs.com`；旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但官方推荐迁移以获得更好的性能与稳定性。

## 来源文档

- [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)
- [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)
- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)


