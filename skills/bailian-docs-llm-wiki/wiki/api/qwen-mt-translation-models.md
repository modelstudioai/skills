# qwen mt translation models

百炼平台提供 Qwen-MT 系列翻译模型，覆盖纯文本、图片和全模态（文档/音频）三大场景。开发者可根据输入类型选择对应 API：轻量文本翻译使用 Qwen-MT，图片排版还原使用 Qwen-MT-Image，多格式文件一体化翻译使用 Qwen-MT-Uni。三者均通过 DashScope 标准协议调用，支持同步与异步模式。

## 模型矩阵

根据 [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) 总览，当前可用的翻译模型如下：

| 模型 | 适用场景 | 输入类型 | 接口兼容 |
|------|---------|---------|---------|
| **Qwen-MT** | 纯文本翻译 | `string` / `array<string>` | OpenAI 兼容 + DashScope |
| **Qwen-MT-Image** | 图片翻译（保留排版） | 图片 URL | DashScope |
| **Qwen-MT-Uni** | 全模态翻译 | 文本、PDF、DOCX、PPTX、XLSX、TXT、HTML、Markdown、图片、音频 | DashScope |

> **注意**：Qwen-MT-Image 专注于图片排版还原，而 Qwen-MT-Uni 同样支持图片输入但走统一链路。如果仅需图片翻译且对排版精度要求高，优先选用 Qwen-MT-Image；如果需要混合处理多种格式，使用 Qwen-MT-Uni 更便捷。

## Qwen-MT-Uni 支持的输入格式

详细规格见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)。

| 类别 | 输入格式 | 输出格式 |
|------|---------|---------|
| 文本 | `str` / `list[str]` | 同形状返回 |
| PDF | `.pdf` | `.pdf` |
| Word | `.docx` | `.docx` |
| PowerPoint | `.pptx` | `.pptx` |
| Excel | `.xlsx` | `.xlsx` |
| 纯文本文件 | `.txt` | `.txt` |
| HTML | `.html` / `.htm` | `.html` |
| Markdown | `.md` / `.markdown` / `.mdown` / `.mkd` | `.md` |
| 图像 | `.png` / `.jpg` / `.jpeg` | `.jpg` |
| 音频 | `.mp3` / `.wav` | `.mp3` |

**硬性限制：**
- 单文件 ≤ **100 MB**，文档 ≤ **200 页**，音频时长 **3 秒 ~ 60 分钟**。
- URL 中不能包含中文字符。
- 旧版 `.doc` / `.ppt` 需先转换为 `.docx` / `.pptx`。

## 关键参数

以下参数适用于 Qwen-MT-Uni 的同步和异步调用（请求体结构一致）：

### 必选参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `model` | `string` | 固定为 `qwen-mt-uni` |
| `input.target_lang` | `string` | 目标语言代码，如 `zh`、`en`、`ko` |
| `input.fileUrl` | `string` | 文件 HTTP(S) URL，与 `source_texts` **二选一** |
| `input.source_texts` | `string \| array<string>` | 待翻译文本，与 `fileUrl` **二选一** |

### 可选参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `input.source_lang` | `string` | 源语言代码，不填则自动识别 |
| `input.ext.domainHint` | `string` | 领域提示（**仅支持英文**，≤200 词），用于调整译文风格 |
| `input.ext.format_hint` | `string` | 当 URL 无可识别后缀时显式指定格式，如 `pdf`、`image` |
| `input.ext.sensitives` | `array<string>` | 敏感词列表（区分大小写，≤50 项），完全匹配时保留原文不翻译 |
| `input.ext.glossary` | `array<object>` | 术语表（≤100 组），格式 `{"src": "源文本", "tgt": "目标文本"}`，`tgt` 为空则保留原文 |
| `input.ext.config.imageSegment` | `bool` | 仅图像生效。`true` 时跳过主体（人物/商品/Logo）上的文字翻译，默认 `false` |

## 使用方式

### 同步调用

适合文本、图片、小文件等耗时较短的场景。请求后阻塞等待，直接返回结果。

```bash
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' \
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

**成功响应**关键字段：
- `output.Data.TranslatedTexts` — 文本翻译结果（传 `source_texts` 时）
- `output.Data.TranslatedFileUrl` — 译后文件下载地址（传 `fileUrl` 时，带签名有效期）
- `usage.input_tokens` — 按此计费

**失败判断**：顶层出现字符串 `code` 字段即为失败，错误原因在 `message` 中。

### 异步调用

适合大文档、长音频等耗时较长的场景。流程分两步：

**第一步：创建任务**

在同步调用的基础上，请求头增加 `X-DashScope-Async: enable`，其余参数完全一致。返回 `task_id`（有效期 24 小时）。

```bash
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' \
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

**第二步：轮询结果**

使用返回的 `task_id` 查询任务状态，直到 `output.task_status = SUCCEEDED`，再检查 `output.Success`：
- `true` → 业务成功，取翻译结果
- `false` → 业务失败，查看 `output.Code` 和 `output.Message`

> **注意**：`task_id` 有效期 24 小时，请勿重复创建任务，应复用已有 `task_id` 轮询获取结果。

### 端点地址

所有调用统一使用：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
```

将 `{WorkspaceId}` 替换为实际的 Workspace ID。调用前需完成 API Key 的获取与环境变量配置。

## 限制和注意事项

1. **`fileUrl` 与 `source_texts` 互斥**：每次请求必须且只能提供其中一个，同时传入会报错。
2. **领域提示仅限英文**：`domainHint` 字段当前只接受英文描述，中文提示无效。
3. **敏感词精确匹配**：`sensitives` 列表区分大小写，只有提取文本与某项完全相同时才保留原文，不做子串匹配。
4. **术语表上限**：`glossary` 最多 100 组，以 Prompt 方式接入模型，非硬规则约束。
5. **文件格式兼容**：旧版二进制 Office 格式（`.doc`、`.ppt`）不被支持，需预先转换为 OOXML 格式。
6. **译后文件 URL 有时效**：`TranslatedFileUrl` 带签名且有有效期，应及时下载，不可作为永久链接存储。
7. **计费依据**：按 `usage.input_tokens` 计费，`input_tokens_details` 可按内容类型（document / audio / character / image）查看明细。

## 来源文档

- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-uni-api)
- [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-translation-models)


