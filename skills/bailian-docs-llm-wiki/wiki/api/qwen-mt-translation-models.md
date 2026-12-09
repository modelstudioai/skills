# qwen mt translation models

百炼平台提供 Qwen-MT 系列翻译模型，覆盖纯文本、图片以及文档/音频等全模态输入场景。开发者可通过 DashScope API（部分模型兼容 OpenAI 接口）完成多语种翻译，并支持术语表、敏感词保留、领域风格提示等定制能力。本文汇总模型选型、关键参数与调用方式，便于快速接入。

## 支持的模型与功能

根据 [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) 总览，百炼当前提供三类翻译 API：

| 模型 | 适用场景 | 接口协议 |
| --- | --- | --- |
| **Qwen-MT** | 纯文本翻译 | [OpenAI 兼容接口](../concepts/openai-compatible-interface.md) + DashScope API |
| **Qwen-MT-Image** | 图片翻译，精准还原图文排版 | DashScope API |
| **Qwen-MT-Uni** | 全模态翻译：文本、文档、图片、音频 | DashScope API（同步 / 异步） |

其中 Qwen-MT-Uni 通过统一的格式识别、智能路由、内容抽取、跨模态翻译与原格式重构链路，实现"输入什么格式、输出什么格式"的高保真翻译。详细字段定义见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)。

### Qwen-MT-Uni 支持的输入格式

- **字符串**：`str` 或 `list[str]`，输出保持相同的标量/数组形状。
- **文档**：`.pdf`、`.docx`、`.pptx`、`.xlsx`、`.txt`、`.html`/`.htm`、`.md`/`.markdown`/`.mdown`/`.mkd`，输出格式与输入一致（HTML 统一输出 `.html`，Markdown 统一输出 `.md`）。
- **图像**：`.png`、`.jpg`、`.jpeg` → 输出 `.jpg`。
- **音频**：`.mp3`、`.wav` → 输出 `.mp3`。

> **注意**：旧版二进制 Word（`.doc`）和 PowerPoint（`.ppt`）**不被直接支持**，需先转换为 OOXML 格式（`.docx`/`.pptx`）再传入。

## 关键参数

以下参数适用于 Qwen-MT-Uni 的 `input` 对象（同步与异步请求体完全一致）：

| 参数 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `model` | string | 是 | 固定为 `qwen-mt-uni` |
| `input.fileUrl` | string | 二选一 | 可访问的 HTTP(S) URL，服务端自动判断模态；与 `source_texts` 互斥 |
| `input.source_texts` | string \| array\<string\> | 二选一 | 非空字符串或字符串数组，批量翻译保持顺序与形状 |
| `input.source_lang` | string | 否 | 源语言代码（如 `zh`），不填则自动识别 |
| `input.target_lang` | string | 是 | 目标语言代码（如 `ko`、`en`） |
| `input.ext.domainHint` | string | 否 | 领域/风格提示，**仅支持英文**，最多 200 个英文单词 |
| `input.ext.format_hint` | string | 否 | 当 `fileUrl` 无可识别后缀时显式指定格式，如 `pdf`、`image` |
| `input.ext.sensitives` | array | 否 | 敏感词列表，**区分大小写**，最多 50 项；命中后保留原文且不发送给模型 |
| `input.ext.glossary` | array | 否 | 术语表，最多 100 组 `{"src": "...", "tgt": "..."}`，支持保持原文、指定翻译、空目标词 |
| `input.ext.config.imageSegment` | bool | 否 | **仅图像生效**。`true` 时跳过对图像主体（人物、商品、Logo）上文字的翻译，默认 `false` |

> **注意**：`domainHint` 当前**只接受英文描述**，即使源语言/目标语言为中文也需用英文撰写领域提示，否则可能不生效。

## 使用方式

### 前提条件

已获取百炼 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。

### 端点

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
```

将 `{WorkspaceId}` 替换为真实的 Workspace ID。

### 同步调用

适合文本、图片、小文件等耗时较短的场景，请求后直接返回结果。

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model": "qwen-mt-uni",
    "input": {
        "fileUrl": "https://example.com/sample.jpg",
        "target_lang": "zh"
    }
}'
```

成功响应结构：

- `output.Success = true`、`output.Code = 200`
- `output.Data.FileType`：`strings` / `document` / `image` / `audio`
- `output.Data.TranslatedTexts`：仅传 `source_texts` 时返回，形状与入参一致
- `output.Data.TranslatedFileUrl`：仅传 `fileUrl` 时返回，带签名且有有效期
- `usage`：顶层用量统计，含 `input_tokens`、`output_tokens`、`total_tokens` 及按模态拆分的 `*_tokens_details`

失败时顶层返回字符串 `code`（如 `InvalidParameter`）与 `message`，**不会**出现 `output` 字段。

### 异步调用

适合大文档、长音频等耗时较长的场景。请求体与同步完全一致，只需额外添加请求头：

```
X-DashScope-Async: enable
```

流程分两步：

1. **创建任务**：接口返回 `output.task_id`（有效期 24 小时）。
2. **轮询查询**：使用 `task_id` 查询任务状态，直到 `output.task_status = SUCCEEDED`，再检查 `output.Success`：
   - `true`：业务成功，读取译后文件 URL 或译文文本；
   - `false`：业务失败，原因在 `output.Code` / `output.Message`。

> **注意**：缺少 `X-DashScope-Async: enable` 请求头会**退化为同步模式**；创建任务成功后请勿重复提交，使用同一 `task_id` 轮询即可。

### 错误判定速查

| 调用模式 | 判定方式 |
| --- | --- |
| 同步 | 顶层有字符串 `code` → 失败；顶层有 `output` → 成功 |
| 异步 | 轮询至 `task_status = SUCCEEDED` 后，再看 `output.Success` 区分业务成败 |

## 限制与注意事项

- **文件大小**：单文件 ≤ **100 MB**。
- **文档页数**：≤ **200 页**。
- **音频时长**：**3 秒 ~ 60 分钟**。
- **URL 规范**：`fileUrl` 中**不能包含中文字符**，需提前 URL 编码或使用纯 ASCII 路径。
- **输入互斥**：`fileUrl` 与 `source_texts` 必须且只能提供一个。
- **术语表上限**：`glossary` 最多 100 组，`sensitives` 最多 50 项。
- **领域提示语言**：`domainHint` 仅支持英文，最多 200 个英文单词。
- **译后文件 URL**：带签名且有有效期，需及时下载或转存，不要长期缓存链接。
- **task_id 有效期**：异步任务 ID 查询有效期为 24 小时。
- **计费维度**：按 `input_tokens` 计费，`usage.input_tokens_details` 可按 `document_tokens` / `audio_tokens` / `character_tokens` / `image_tokens` 拆分核对。

更多字段细节、错误码与示例请参考 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)；如需纯文本或图片专项翻译，请回到 [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) 总览选择对应 API。

## 来源文档

- [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-translation-models)
- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-uni-api)


