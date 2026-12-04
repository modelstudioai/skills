# qwen mt translation models

Qwen-MT-Uni 是百炼平台提供的全模态翻译模型，支持文本、图片、音频及多种文档格式的一体化高保真翻译。该模型通过统一的格式识别、智能路由、内容抽取与跨模态翻译链路，实现输入输出格式保持一致，并提供同步和异步两种调用模式以适配不同耗时场景。

## 支持的模型与功能

当前可用的翻译模型为 `qwen-mt-uni`，具备以下核心能力：

- **全模态输入**：支持纯文本字符串（单条或数组）、PDF、Word（`.docx`）、PowerPoint（`.pptx`）、Excel（`.xlsx`）、TXT、HTML、Markdown、图像（PNG/JPG）及音频（MP3/WAV）。
- **原格式重构**：文档类输入输出保持相同文件格式；图像输出统一为 `.jpg`；音频输出统一为 `.mp3`。
- **双调用模式**：同步调用直接返回结果，适合短耗时任务；异步调用先返回 `task_id`，再轮询获取结果，适合大文档或长音频。
- **术语表与敏感词控制**：支持自定义术语映射和敏感词保留原文。
- **领域提示**：可通过英文描述指定译文风格和场景。

详细接口规范参见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)。

## 关键参数

### 请求体核心字段

| 参数 | 类型 | 必选 | 说明 |
|------|------|------|------|
| `model` | string | 是 | 固定为 `qwen-mt-uni` |
| `input.fileUrl` | string | 条件必选 | 文件的可访问 HTTP(S) URL，与 `source_texts` 二选一 |
| `input.source_texts` | string \| array\<string\> | 条件必选 | 待翻译文本，与 `fileUrl` 二选一 |
| `input.target_lang` | string | 是 | 目标语言代码，如 `zh`、`en`、`ko` |
| `input.source_lang` | string | 否 | 源语言代码，不填则自动识别 |

### 扩展字段（`input.ext`）

| 参数 | 类型 | 说明 |
|------|------|------|
| `domainHint` | string | 英文领域提示，最多 200 个英文单词，用于控制译文风格 |
| `format_hint` | string | 当 URL 无可识别后缀时显式指定格式，如 `pdf`、`image` |
| `sensitives` | array\<string\> | 敏感词列表（区分大小写），最多 50 个，匹配项保留原文不翻译 |
| `glossary` | array\<object\> | 术语表，最多 100 组 `{"src": "...", "tgt": "..."}` |
| `config.imageSegment` | bool | 仅图像生效，设为 `true` 时跳过主体（人物/商品/Logo）上的文字翻译 |

完整参数定义与响应结构参见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)。

## 使用方式

### 前提条件

- 已获取百炼 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。
- 已知晓所属 Workspace ID，用于拼接请求域名。

### 同步调用示例

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model": "qwen-mt-uni",
    "input": {
        "source_texts": ["你好世界", "机器学习"],
        "target_lang": "en",
        "ext": {
            "glossary": [{"src": "机器学习", "tgt": "ML"}]
        }
    }
}'
```

成功时响应顶层包含 `output` 对象，翻译结果在 `output.Data.TranslatedTexts`（文本）或 `output.Data.TranslatedFileUrl`（文件）。失败时顶层出现 `code`（字符串错误码）和 `message`。

### 异步调用流程

1. **创建任务**：请求头添加 `X-DashScope-Async: enable`，其余参数与同步一致。响应返回 `output.task_id`。
2. **轮询结果**：使用 `task_id` 查询任务状态，直到 `output.task_status = SUCCEEDED`，再检查 `output.Success` 判断业务是否成功。

`task_id` 有效期为 24 小时，请勿重复创建任务。

### 响应判断逻辑

- **同步成功**：顶层有 `output` 且无 `code` → 结果在 `output.Data`，用量在 `usage`。
- **同步失败**：顶层有 `code`（字符串）→ 错误原因在 `message`。
- **异步完成**：`output.task_status = SUCCEEDED` 且 `output.Success = true` → 业务成功。
- **异步业务失败**：`output.task_status = SUCCEEDED` 但 `output.Success = false` → 原因在 `output.Code` 和 `output.Message`。

更多调用细节与错误码说明参见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)。

## 限制和注意事项

### 文件限制

- 单文件不超过 **100 MB**。
- 文档不超过 **200 页**。
- 音频时长需在 **3 秒 ~ 60 分钟** 之间。
- URL 地址中不能包含中文字符。

### 格式兼容性

> **注意**：旧版二进制 Word（`.doc`）和 PowerPoint（`.ppt`）不受支持，需先转换为 OOXML 格式（`.docx` / `.pptx`）再传入。

### 其他约束

- `fileUrl` 与 `source_texts` 必须且只能提供一个，不可同时传入。
- `domainHint` 领域提示当前**仅支持英文**描述。
- `sensitives` 敏感词匹配区分大小写，需完全相同才保留原文。
- 译后文件下载 URL 带签名且有有效期，请及时下载保存。
- 计费按 `input_tokens` 统计，`usage.input_tokens_details` 可按内容类型（document / audio / character / image）查看明细。

## 来源文档

- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)


