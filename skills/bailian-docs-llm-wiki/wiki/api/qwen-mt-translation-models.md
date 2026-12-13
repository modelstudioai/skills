# qwen mt translation models

Qwen-MT 是阿里云百炼提供的机器翻译模型系列，按输入模态分为三条产品线：文本翻译（Qwen-MT）、图像翻译（Qwen-MT-Image）和全模态翻译（Qwen-MT-Uni）。三者均支持领域提示、术语干预、敏感词过滤等可控翻译能力，但接口协议、参数命名和调用模式并不完全一致。本页汇总模型选型、关键参数、调用方式与限制，便于开发者快速接入。

## 模型与能力矩阵

根据 [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) 的总览，百炼翻译 API 分为三类：

| 产品线 | 模型名 | 输入 | 输出 | 接口协议 | 可用地域 |
| --- | --- | --- | --- | --- | --- |
| 文本翻译 | `qwen-mt-plus` 等 | 纯文本（messages） | 译文文本 | OpenAI 兼容 / DashScope | 北京、新加坡、美国（弗吉尼亚） |
| 图像翻译 | `qwen-mt-image-2.0` | 图片 URL | JPG 图片（保留排版） | DashScope `image2image/image-synthesis` | 北京、新加坡 |
| 图像翻译 | `qwen-mt-image` | 图片 URL | JPG 图片 | 同上（**仅异步**） | 北京 |
| 全模态翻译 | `qwen-mt-uni` | 文本 / 文档 / 图片 / 音频 | 同格式文件或文本 | DashScope `multimodal-generation/generation` | 北京 |

选型建议：

- 纯文本、需要接入现有 OpenAI SDK 链路 → Qwen-MT。
- 只做图片本地化、需要主体保护与排版还原 → `qwen-mt-image-2.0`。
- 输入类型混杂（PDF/PPTX/XLSX/音频/图片/文本批量）→ `qwen-mt-uni`，避免自行做模态路由。

> **注意**：`qwen-mt-image` 与 `qwen-mt-image-2.0` 的语种能力不同。前者要求源语种或目标语种至少一方为中文/英文，不支持非中英语种直接互译（如日→韩）；后者覆盖 55 个语种且无此限制。新项目应直接使用 `qwen-mt-image-2.0`。

## 关键参数

### 公共语义参数

| 能力 | Qwen-MT（文本） | Qwen-MT-Image | Qwen-MT-Uni |
| --- | --- | --- | --- |
| 源语种 | `translation_options.source_lang`（支持 `auto`） | `input.source_lang`（必选，支持 `auto`） | `input.source_lang`（可选，不填自动识别） |
| 目标语种 | `translation_options.target_lang` | `input.target_lang`（必选） | `input.target_lang`（必选） |
| 术语干预 | `terms: [{source, target}]` | `ext.terminologies: [{src, tgt}]` | `ext.glossary: [{src, tgt}]`，≤100 组 |
| 翻译记忆 | `tm_list: [{source, target}]` | — | — |
| 领域提示 | — | `ext.domainHint` | `ext.domainHint` |
| 敏感词 | — | `ext.sensitives` | `ext.sensitives` |
| 主体分割 | — | `ext.config.imageSegment` | `ext.config.imageSegment`（仅图像生效） |
| 格式提示 | — | — | `ext.format_hint`（URL 无后缀时指定 `pdf`/`image` 等） |

> **注意**：术语字段名三条产品线互不相同（`terms` / `terminologies` / `glossary`），且元素键名分别为 `source/target` 与 `src/tgt`，跨模型迁移代码时不能直接复用同一份配置对象。

参数细节（详见 [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md) 与 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)）：

- `domainHint`：**只支持英文**，建议不超过 200 个英文单词，用于描述场景与译文风格。
- `sensitives`：**区分大小写**，仅对**完全匹配**的文本生效（命中后保留原文、不送模型），建议单次 ≤50 个；语种可与源语种不一致。
- 术语对语种必须与 `source_lang` / `target_lang` 对应；Uni 的 `glossary` 以 Prompt 术语表方式接入，支持空目标词（保持原文）。
- `imageSegment=true` 时跳过人物、商品、Logo 等主体上的文字翻译，默认 `false`。

> **注意**：图像翻译旧参数 `skipImgSegment`（语义为"是否跳过主体分割"）与新参数 `imageSegment` 语义相反。旧参数仍兼容，但请统一改用 `imageSegment`，避免布尔值取反导致行为相反。

## 使用方式

### 前置条件

获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。**各地域的 API Key 不通用**，北京与新加坡需分别申请。

### 请求地址

推荐使用业务空间专属域名，`{WorkspaceId}` 在控制台"业务空间详情"页查看：

```
# 文本翻译（OpenAI 兼容，北京）
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions
# 新加坡：ap-southeast-1.maas.aliyuncs.com；弗吉尼亚：us-east-1.maas.aliyuncs.com

# 图像翻译
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image2image/image-synthesis

# 全模态翻译
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
```

> **注意**：旧域名 `https://dashscope.aliyuncs.com` / `https://dashscope-intl.aliyuncs.com` 仍可用，但 [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md) 已建议迁移至业务空间专属域名以获得更好的性能与稳定性。存量代码中的硬编码域名应逐步替换。

### 文本翻译（OpenAI 兼容）

`translation_options` 是非标准字段：Python SDK 需放入 `extra_body`，Node.js SDK 可直接置于顶层，HTTP 调用直接放在请求体顶层。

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
            "source_lang": "auto",
            "target_lang": "English",
            "terms": [{"source": "石墨烯", "target": "graphene"}],
        }
    },
)
print(completion.choices[0].message.content)
```

待翻译文本放在 `user` 消息的 `content` 中，不要写成"请把下面这句话翻译成英文"这类指令式 Prompt。

### 图像翻译（同步）

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image2image/image-synthesis' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
  "model": "qwen-mt-image-2.0",
  "input": {
    "image_url": "https://example.com/a.webp",
    "source_lang": "zh",
    "target_lang": "en",
    "ext": {
      "terminologies": [{"src": "应用程序接口", "tgt": "API"}],
      "config": {"imageSegment": true}
    }
  }
}'
```

同步响应直接取 `output.image_url`；`usage.image_count` 固定为 1。

> **注意**：同步模式仅 `qwen-mt-image-2.0` 支持。调用 `qwen-mt-image` 时**必须**带 `X-DashScope-Async: enable`，否则会按同步模式处理并失败。

### 全模态翻译（异步）

`input.fileUrl` 与 `input.source_texts` **必须且只能提供一个**。文本批量输入支持 `str` 或 `list[str]`，响应保持相同的标量/数组形状与顺序。

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' \
--header 'X-DashScope-Async: enable' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
  "model": "qwen-mt-uni",
  "input": {
    "fileUrl": "https://example.com/report.pdf",
    "target_lang": "zh",
    "ext": {"glossary": [{"src": "机器学习", "tgt": "ML"}]}
  }
}'
```

### 异步任务与结果判定

图像翻译与全模态翻译的异步流程一致：创建任务拿 `task_id` → 轮询查询接口。`task_id` 有效期 24 小时，**不要重复创建任务**。

结果判定逻辑（以 Uni 为例）：

1. 同步：顶层出现字符串 `code` 即失败（原因见 `message`）；否则存在 `output` 即成功，结果在 `output.Data`。
2. 异步：先轮询到 `output.task_status = SUCCEEDED`，再看 `output.Success`；为 `false` 时错误信息在 `output.Code` / `output.Message`。
3. `output.Data.FileType` 取值 `strings` / `document` / `image` / `audio`；传 `source_texts` 返回 `TranslatedTexts`，传 `fileUrl` 返回带签名的 `TranslatedFileUrl`。

计费口径不同：图像翻译按 `usage.image_count` 计数，Uni 按 `usage.input_tokens` 计费，并提供 `document_tokens` / `audio_tokens` / `character_tokens` / `image_tokens` 明细。

## 限制与注意事项

**图像翻译输入**

- 格式：JPG、JPEG、PNG、BMP、PNM、PPM、TIFF、WEBP；输出统一为 JPG，尺寸与原图一致。
- 宽高均需 15–8192 像素，宽高比 1:10 ~ 10:1，文件 ≤100 MB。
- `image_url` 需公网可访问（HTTP/HTTPS），URL 中不能含中文字符；本地文件先上传获取临时 URL。
- `source_lang` 与 `target_lang` 不能相同；语种全称/编码均可，大小写不敏感。

**全模态翻译输入**

- 支持 PDF、DOCX、PPTX、XLSX、TXT、HTML（.html/.htm）、Markdown（.md/.markdown/.mdown/.mkd）、PNG/JPG/JPEG、MP3/WAV，输出保持同类格式（图像输出 .jpg，音频输出 .mp3，Markdown 输出 .md）。
- 单文件 ≤100 MB，文档 ≤200 页，音频时长 3 秒 ~ 60 分钟。
- 旧版 `.doc` / `.ppt` 需先转换为 `.docx` / `.pptx`。
- URL 无可识别后缀时用 `ext.format_hint` 显式指定格式。

**通用**

- 结果文件/图像 URL 有效期 24 小时，需及时下载落盘，不要作为长期存储地址写入业务数据。
- 长耗时场景（大文档、长音频）一律走异步，避免同步请求超时。
- 失败响应中的 `request_id` 是排查问题的关键，建议全量落日志。
- 图像翻译可先在控制台 Playground 验证效果与参数组合，再落地代码。

## 来源文档

- [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-translation-models)
- [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image-api)
- [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-api)
- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-uni-api)


