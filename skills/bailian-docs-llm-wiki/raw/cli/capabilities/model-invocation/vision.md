---
source_url: https://help.aliyun.com/zh/model-studio/cli/vision
---

# 视觉理解

阿里云百炼 CLI 视觉理解能力——图像、文档、长视频解析与多语言 OCR 的命令速查。

一条命令即可在终端调用阿里云百炼视觉理解能力，解析图像、文档与长视频内容。

> **重要**
>
> 任意命令追加 `--help` 可查看完整参数说明，例如 `bl vision describe --help`。所有接受文件 URL 的参数也接受本地路径——CLI 会自动上传到临时存储（有效期 48 小时），无需手动托管为 URL。本文命令明细以 bl 2.18.0 为基准核实。

<a id="命令速查"></a>

## 命令速查

<a id="bl-vision-describe"></a>

### bl vision describe

使用 Qwen-VL 描述图片或视频。需要 API Key 鉴权。

**语法**

<a id="code-block"></a>

```bash
bl vision describe --image <path-or-url> [--video <url>] [--prompt <text>] [--ocr-task <task>] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--image <path-or-url>` | string | 否 | 本地图片路径或 URL |
| `--video <url>` | array | 否 | 视频文件 URL 或本地路径（mp4/mov/avi/mkv/webm） |
| `--prompt <text>` | string | 否 | 针对内容的问题（默认：自动识别） |
| `--model <model>` | string | 否 | 视觉模型（默认：qwen3-vl-plus；OCR 任务默认 qwen-vl-ocr） |
| `--ocr-task <advanced_recognition\|key_information_extraction\|table_parsing\|document_parsing\|formula_recognition\|text_recognition\|multi_lan>` | string | 否 | 切换到 DashScope 原生 OCR 接口并指定内置任务；省略时保持普通描述行为不变 |

**示例**：描述指定图片或视频内容

<a id="code-block-2"></a>

```bash
bl vision describe --image photo.jpg
```

**示例**：执行文档解析 OCR 任务

<a id="code-block-3"></a>

```bash
bl vision describe --image invoice.png --ocr-task document_parsing --output json
```

-   不带 --ocr-task 时，行为与之前版本一致：调用 Qwen-VL 返回自然语言描述。传入 --ocr-task 后切换到 DashScope 原生 OCR 接口，支持七种内置任务：advanced\_recognition、key\_information\_extraction、table\_parsing、document\_parsing、formula\_recognition、text\_recognition、multi\_lan。
-   OCR 默认模型为 qwen-vl-ocr；可通过 --model 覆盖，但需确认目标模型支持所选任务。
-   JSON 输出形状取决于任务：部分任务返回结构化字段（如 table\_parsing 返回 tables 数组），其他任务返回 content 文本。两种形状均保留 request\_id 和 usage。
-   图片最短边必须 >10px（服务端强制校验）。视频仅支持 mp4/mov/avi/mkv/webm 格式。
