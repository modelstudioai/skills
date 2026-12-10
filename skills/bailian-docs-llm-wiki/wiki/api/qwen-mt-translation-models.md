# qwen mt translation models

百炼平台提供 Qwen-MT 系列翻译模型，覆盖纯文本翻译、图片翻译以及文本/文档/图片/音频的全模态翻译。其中 `qwen-mt-uni` 通过统一接口完成格式识别、内容抽取、跨模态翻译与原格式重构，支持同步与异步两种调用模式。本页汇总模型选型、关键参数、调用方式与限制，便于开发者快速接入。

## 支持的模型与功能

根据 [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) 总览，百炼提供三类翻译 API：

| 模型 / API | 适用场景 | 接口形态 |
| --- | --- | --- |
| Qwen-MT | 纯文本翻译 | [OpenAI 兼容接口](../concepts/openai-compatible-api.md) + DashScope API |
| Qwen-MT-Image | 图片翻译，精准还原图文排版 | DashScope API |
| Qwen-MT-Uni（`qwen-mt-uni`） | 全模态：文本、文档、图片、音频 | DashScope 标准协议，同步 / 异步 |

`qwen-mt-uni` 支持的输入与输出格式（详见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)）：

- 字符串：`str` 或 `list[str]`，输出保持相同的标量/数组形状与顺序。
- 文档：`.pdf` → `.pdf`；`.docx` → `.docx`；`.pptx` → `.pptx`；`.xlsx` → `.xlsx`；`.txt` → `.txt`。
- HTML：`.html` / `.htm` → `.html`；Markdown：`.md` / `.markdown` / `.mdown` / `.mkd` → `.md`。
- 图像：`.png` / `.jpg` / `.jpeg` → `.jpg`。
- 音频：`.mp3` / `.wav` → `.mp3`。

> **注意**：[翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) 中 Qwen-MT-Image 与 Qwen-MT-Uni 的图片翻译能力存在重叠。若项目同时涉及文本、文档或音频，建议统一使用 `qwen-mt-uni`；仅需图片排版还原时可评估专用的 Qwen-MT-Image 接口。

## 关键参数

请求体核心字段（`model` 固定为 `qwen-mt-uni`）：

| 参数 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `input.fileUrl` | string | 条件必选 | 可公网访问的 HTTP(S) URL，服务端自动判断模态。与 `source_texts` 二选一 |
| `input.source_texts` | string \| array\<string\> | 条件必选 | 非空字符串或字符串数组，批量翻译保持输入顺序 |
| `input.source_lang` | string | 否 | 源语言代码（如 `zh`），不填自动识别 |
| `input.target_lang` | string | 是 | 目标语言代码或语言名称（如 `ko`） |
| `input.ext.domainHint` | string | 否 | 领域/风格提示，**仅支持英文**，最多 200 个英文单词 |
| `input.ext.format_hint` | string | 否 | URL 无可识别后缀时显式指定格式，如 `pdf`、`image` |
| `input.ext.sensitives` | array | 否 | 敏感词列表，区分大小写，最多 50 项；完全匹配则保留原文且不发送给模型 |
| `input.ext.glossary` | array | 否 | 术语表，最多 100 组 `{"src": "...", "tgt": "..."}`，以 Prompt 术语表方式生效 |
| `input.ext.config.imageSegment` | bool | 否 | 仅图像生效，默认 `false`；`true` 时跳过图像主体（人物、商品、Logo）上的文字翻译 |

`fileUrl` 与 `source_texts` **必须且只能提供一个**。

## 使用方式

前提：已获取百炼 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。

接口地址（`{WorkspaceId}` 替换为真实 Workspace ID）：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
```

### 同步调用

适合文本、图片、小文件等耗时较短的请求，请求返回即包含译文或译后文件 URL。

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model": "qwen-mt-uni",
    "input": {
        "fileUrl": "https://example.com/demo.jpg",
        "target_lang": "zh"
    }
}'
```

响应判定逻辑：

- 顶层出现字符串 `code` → 失败，错误码为 `code`，原因为 `message`。
- 顶层存在 `output` → 成功，结果在 `output.Data`：
  - `FileType`：`strings` / `document` / `image` / `audio`。
  - `TranslatedTexts`：仅传 `source_texts` 时返回，形状与入参一致。
  - `TranslatedFileUrl`：仅传 `fileUrl` 时返回，带签名且有有效期，需及时下载。
- 用量在顶层 `usage`，含 `input_tokens`、`output_tokens`、`total_tokens`，以及按 `document_tokens` / `audio_tokens` / `character_tokens` / `image_tokens` 拆分的明细。

### 异步调用

适合大文档、长音频等耗时较长的场景，请求体与同步调用完全一致，仅需增加请求头 `X-DashScope-Async: enable`。

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' \
--header 'X-DashScope-Async: enable' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model": "qwen-mt-uni",
    "input": {
        "fileUrl": "https://example.com/demo.pdf",
        "target_lang": "en"
    }
}'
```

流程：

1. 创建任务，获取 `output.task_id`（有效期 24 小时）。
2. 用 `task_id` 轮询查询接口，直到 `output.task_status = SUCCEEDED`。
3. 再判断 `output.Success`：`true` 为业务成功；`false` 时失败原因在 `output.Code` 与 `output.Message`。

> **注意**：`task_status = SUCCEEDED` 仅表示任务执行完毕，不等于翻译业务成功，必须额外检查 `output.Success`。同时请勿重复创建任务，`task_id` 在 24 小时内轮询复用即可。

## 限制与注意事项

- 单文件不超过 **100 MB**；文档不超过 **200 页**；音频时长需在 **3 秒 ~ 60 分钟** 之间。
- 文件 URL 中不能包含中文字符。
- 旧版二进制 `.doc` / `.ppt` 需先转换为 `.docx` / `.pptx` 再传入。
- `domainHint` 当前只支持英文；`sensitives` 区分大小写且为完全匹配；`glossary` 为 Prompt 级约束，不保证 100% 强制生效。
- `imageSegment` 仅对图像输入生效，对文档/音频无影响。
- 译后文件 URL 为带签名的临时地址，请在有效期内下载并转存。
- 缺少 `X-DashScope-Async` 请求头会退化为同步模式，长耗时任务可能超时。

> **注意**：[Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) 描述用量“按 `input_tokens` 计费”，但响应示例同时返回了 `output_tokens` 与 `total_tokens`。计费口径请以百炼控制台账单与最新计费文档为准，不要仅依据该段描述估算成本。

> **注意**：原始文档中异步查询接口的响应字段说明存在截断，`task_status` 的完整枚举值（如排队、运行中、失败状态）未在文中列全，实现轮询逻辑时建议对未知状态做兜底处理并设置最大轮询时长。

## 来源文档

- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-uni-api)
- [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-translation-models)


