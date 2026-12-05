# qwen mt translation models

百炼平台提供 Qwen-MT 系列翻译模型，覆盖文本、图片及全模态（文档/音频）翻译场景。开发者可通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope API 调用，支持术语干预、翻译记忆、敏感词过滤等自定义能力。本文汇总各模型的接入方式、关键参数与使用限制。

## 支持的模型与功能

根据 [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) 总览，当前提供三类翻译 API：

| 模型 | 用途 | 可用地域 | 接口协议 |
|------|------|----------|----------|
| `qwen-mt-plus` / `qwen-mt-turbo` | 纯文本翻译 | 北京、新加坡、美国（弗吉尼亚） | OpenAI 兼容 + DashScope |
| `qwen-mt-image-2.0` | 图片翻译（55语种互译，无方向限制） | 北京、新加坡 | DashScope |
| `qwen-mt-image` | 图片翻译（需中/英为源或目标之一） | 北京 | DashScope |
| `qwen-mt-uni` | 全模态翻译（文本/文档/图片/音频） | 北京 | DashScope |

> **注意**：`qwen-mt-image` 不支持非中英语种之间的直接翻译（如日→韩），如需任意语种互译请使用 `qwen-mt-image-2.0`。

## 关键参数

### 文本翻译（Qwen-MT）

通过 `translation_options` 对象传入翻译控制参数，详见 [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)：

```json
{
  "translation_options": {
    "source_lang": "Chinese",   // 源语种，支持 "auto" 自动检测
    "target_lang": "English",   // 目标语种
    "terms": [                  // 术语干预（可选）
      {"source": "石墨烯", "target": "graphene"}
    ],
    "tm_list": [                // 翻译记忆（可选）
      {"source": "原文句段", "target": "参考译文句段"}
    ]
  }
}
```

- **OpenAI SDK**：将 `translation_options` 放入 `extra_body` 传递。
- **Node.js SDK**：直接在请求体顶层传入 `translation_options`。
- **curl**：在 JSON body 顶层传入。

### 图片翻译（Qwen-MT-Image）

请求体结构为 `model` + `input`，核心字段见 [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)：

| 字段 | 说明 |
|------|------|
| `input.image_url` | 公网可访问的图片 URL |
| `input.source_lang` | 源语种（支持 `auto`） |
| `input.target_lang` | 目标语种 |
| `input.ext.domainHint` | 领域提示（仅英文，≤200词） |
| `input.ext.sensitives` | 敏感词数组（大小写敏感，≤50个） |
| `input.ext.terminologies` | 术语对 `[{"src":"...", "tgt":"..."}]` |
| `input.ext.config.imageSegment` | `true` 时跳过主体上的文字 |

### 全模态翻译（Qwen-MT-Uni）

统一入口，服务端自动识别输入模态，详见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)：

| 字段 | 说明 |
|------|------|
| `input.fileUrl` | 文件 URL（与 `source_texts` 二选一） |
| `input.source_texts` | 字符串或字符串数组（与 `fileUrl` 二选一） |
| `input.source_lang` | 可选，不填则自动识别 |
| `input.target_lang` | 必选，目标语言代码 |
| `input.ext.glossary` | 术语表，≤100组 `{"src","tgt"}` |
| `input.ext.sensitives` | 敏感词，≤50个 |
| `input.ext.domainHint` | 英文领域提示 |
| `input.ext.format_hint` | URL 无后缀时显式指定格式 |

> **注意**：图片翻译的术语字段名为 `terminologies`（含 `src`/`tgt`），而文本翻译为 `terms`（含 `source`/`target`），全模态为 `glossary`（含 `src`/`tgt`）。三者命名不同，接入时需注意区分。

## 使用方式

### 接入地址

所有模型均推荐使用业务空间专属域名：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com
```

各地域端点：

| 地域 | base_url |
|------|----------|
| 华北2（北京） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com` |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com` |
| 美国（弗吉尼亚） | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com` |

`{WorkspaceId}` 在百炼控制台「业务空间详情」页面获取。

### 调用模式

| 模型 | 同步 | 异步 |
|------|------|------|
| Qwen-MT（文本） | ✅ OpenAI chat/completions | — |
| qwen-mt-image-2.0 | ✅ | ✅ |
| qwen-mt-image | ❌ 必须异步 | ✅ |
| qwen-mt-uni | ✅ | ✅ |

**异步调用流程**：
1. 请求头添加 `X-DashScope-Async: enable`，发送请求获取 `task_id`。
2. 使用 `task_id` 轮询查询接口，直到 `task_status = SUCCEEDED`。
3. `task_id` 有效期 24 小时，请勿重复创建任务。

### 快速示例（文本翻译 Python）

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
            "target_lang": "English"
        }
    }
)
print(completion.choices[0].message.content)
```

## 限制和注意事项

### 输入限制

| 约束项 | 图片翻译 | 全模态翻译 |
|--------|----------|------------|
| 文件大小 | ≤100 MB | ≤100 MB |
| 图片尺寸 | 宽高 15–8192 px，宽高比 1:10–10:1 | 同左 |
| 文档页数 | — | ≤200 页 |
| 音频时长 | — | 3 秒–60 分钟 |
| URL 要求 | 不含中文字符，HTTP/HTTPS | 同左 |

### 输出说明

- 图片翻译输出固定为 **JPG** 格式，URL 有效期 **24 小时**，需及时下载保存。
- 全模态翻译保持输入输出格式一致（PDF→PDF、DOCX→DOCX 等），音频输出为 MP3。
- 旧版 `.doc`/`.ppt` 需先转换为 `.docx`/`.pptx` 再传入。

### 其他注意事项

- 各地域的 API Key **不通用**，北京和新加坡需分别获取。
- `domainHint` 领域提示当前**仅支持英文**描述。
- 敏感词过滤为**完全匹配**且**大小写敏感**。
- 旧版参数 `skipImgSegment` 仍受支持但建议迁移至 `imageSegment`（语义相反：`imageSegment=true` 表示开启分割跳过主体文字）。

## 来源文档

- [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-translation-models)
- [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-api)
- [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image-api)
- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-uni-api)



