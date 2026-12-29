---
source_url: https://help.aliyun.com/zh/model-studio/cli/video
---

# 视频生成与编辑

阿里云百炼 CLI 视频生成、参考生视频与视频编辑的命令速查。

一条命令即可在终端调用阿里云百炼视频生成与编辑能力。

> **重要**
>
> 任意命令追加 `--help` 可查看完整参数说明，例如 `bl video generate --help`。标注为 `<url-or-path>` 的参数也接受本地路径——CLI 会自动上传到临时存储（有效期 48 小时），无需手动托管为 URL。本文命令明细中，原有命令以 bl 2.8.0 为基准核实，`bl video retalk` 和 `bl video style` 以 bl 2.12.0 为基准核实，视频默认模型与时长行为以 bl 2.21.0 为基准核实，旧参数选模与 Token Plan 登录预设以 bl 2.24.0 为基准核实，模型开通指引与分辨率档位说明以 bl 2.28.0 为基准核实。

> **说明**
>
> 使用 HappyWan 时需要与 API Key 地域一致的工作空间 Endpoint：通过 `--base-url` 指定新业务空间域名；北京地域未配置 base URL 时，可设置 `BAILIAN_WORKSPACE_ID`。旧版 DashScope 公共域名不支持 HappyWan，CLI 会在上传或提交前报用法错误。Token Plan 允许显式使用标准 happywan。使用 Token Plan Key 重新登录会把视频默认模型预设为 `happywan`（原 `happyhorse-1.1` 系列）；已保存的 Profile 不重新登录则保持不变。使用 HappyWan 或 Prime 执行 `--async` 时，CLI 会随任务 ID 返回 `base_url` 和 `config`，查询或下载时分别传给 `--base-url` 和 `--config`。

<a id="model-activation"></a>

> **说明**
>
> Wan 和 Happy 系列模型需分别开通。使用前前往[模型开通管理](https://bailian.console.aliyun.com/cn-beijing/settings/model-service-manage)开通；模型返回 `AccessDenied.Unpurchased` 时，错误提示会附带该链接。

<a id="命令速查"></a>

## 命令速查

<a id="bl-video-generate"></a>

### bl video generate

根据文本或图片生成视频（happywan / wan3.0-video / wan2.6-t2v / happyhorse-1.1-i2v）。需要 API Key 鉴权。

**语法**

<a id="code-block"></a>

```bash
bl video generate --prompt <text> [--image <url>] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <model>` | string | 否 | 模型 ID（默认：happywan） |
| `--prompt <text>` | string | 是 | 视频描述 |
| `--image <url>` | string | 否 | 图生视频使用的输入图片 URL |
| `--last-frame <url>` | string | 否 | 尾帧图片 URL。使用 HappyWan 时可单独传入，与 --image 配合时启用 kf2v 首尾帧模式。 |
| `--negative-prompt <text>` | string | 否 | 负向提示词，用于排除不需要的内容 |
| `--resolution <res>` | string | 否 | 分辨率档位：480P / 720P / 1080P（默认：1080P；可选值取决于模型） |
| `--ratio <ratio>` | string | 否 | 宽高比（例如 16:9、9:16、1:1） |
| `--duration <seconds>` | number | 否 | 视频时长，单位为秒。不传时使用模型 API 默认值（HappyWan 为智能时长）；HappyWan 的取值必须为整数 -1 或 2–45。 |
| `--prompt-extend <bool>` | boolean | 否 | 是否启用提示词扩展（true/false）。不传时省略该参数（使用 DashScope 默认值）。 |
| `--watermark <bool>` | boolean | 否 | 是否启用水印（true/false）。不传时使用 Profile 配置或 CLI 默认值 true。 |
| `--seed <n>` | number | 否 | 用于复现生成结果的随机种子 |
| `--download <path>` | string | 否 | 完成后将视频保存到文件 |
| `--file <url-or-path>` | string | 否 | 参考文件 URL 或本地路径，用于文件生视频（仅 wan3.0-video；与 --image/--last-frame 互斥） |
| `--prime` | switch | 否 | 使用工作空间专属 Endpoint 的 Prime 模式 |
| `--workspace-id <id>` | string | 否 | 默认 Prime Endpoint 使用的 Workspace ID（也可设置 BAILIAN\_WORKSPACE\_ID） |
| `--async` | switch | 否 | 直接返回异步任务 ID，不等待任务完成 |
| `--concurrent <n>` | number | 否 | 并行发送 N 个请求（默认：1） |
| `--poll-interval <seconds>` | number | 否 | 等待任务时的轮询间隔（默认：5 秒） |

**示例**：根据文本描述生成视频

<a id="code-block-2"></a>

```bash
bl video generate --prompt "一个人正在读书，固定镜头"
```

-   分辨率档位取决于模型：happywan、happywan-prime、wan3.0-video 支持 480P / 720P / 1080P（4K 仅 happywan-prime）；happyhorse i2v 支持 480P / 720P / 1080P；wan2.7 系列仅支持 720P / 1080P。
-   显式传入 `--model auto` 时，通过百炼自研 MCP 自动路由 AIGC 模型，只使用 MCP 工具支持的参数。不兼容的参数（如 `--seed`、`--file`、`--negative-prompt`、`--prompt-extend`）直接返回用法错误，不会回退到 REST 调用。
-   未显式指定 `--model` 时，`--file`、`--negative-prompt`、`--prompt-extend`、`--seed` 在 Profile 默认模型未配置、为空白、HappyWan 或 auto 时选用 `wan3.0-video`；其他已配置的 Profile 默认模型保持不变。Profile 默认为 auto 时，这些旧参数会回退到 `wan3.0-video`，不会进入 MCP。
-   Prime 模式必须显式指定模型。
-   Prime Endpoint：已配置的 --base-url、DASHSCOPE\_BASE\_URL 或 Profile base\_url 优先；否则按 --workspace-id、BAILIAN\_WORKSPACE\_ID、配置项 workspace\_id 解析工作空间。

<a id="bl-video-ref"></a>

### bl video ref

参考生视频（happywan / wan3.0-video / happyhorse-1.1-r2v / wan2.6-r2v）：支持多主体、多镜头和语音。需要 API Key 鉴权。

**语法**

<a id="code-block-3"></a>

```bash
bl video ref --prompt <text> --image <url>... [--ref-video <url>...] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <model>` | string | 否 | 模型 ID（默认：happywan） |
| `--prompt <text>` | string | 是 | 包含引用标记的视频描述（image1、video1 等） |
| `--image <url>` | array | 否 | 参考图片 URL 或本地文件（多个主体时可重复） |
| `--ref-video <url>` | array | 否 | 参考视频 URL 或本地文件（可重复） |
| `--image-voice <url>` | array | 否 | 对应图片的语音 URL（按位置配对）。在 HappyWan 或 wan3.0-video 上作为 reference\_audio 条目发送（prompt 中用“音频1”“音频2”引用） |
| `--video-voice <url>` | array | 否 | 对应参考视频的语音 URL（按位置配对）。在 HappyWan 或 wan3.0-video 上作为 reference\_audio 条目发送（prompt 中用“音频1”“音频2”引用） |
| `--resolution <res>` | string | 否 | 分辨率档位：480P / 720P / 1080P（默认：1080P；可选值取决于模型） |
| `--ratio <ratio>` | string | 否 | 宽高比（16:9、9:16、1:1） |
| `--duration <seconds>` | number | 否 | 视频时长，单位为秒。不传时使用模型 API 默认值（HappyWan 为智能时长）；HappyWan 的取值必须为整数 -1 或 2–45。 |
| `--prompt-extend <bool>` | boolean | 否 | 是否启用提示词扩展（true/false）。不传时省略该参数（使用 DashScope 默认值）。 |
| `--watermark <bool>` | boolean | 否 | 是否启用水印（true/false）。不传时使用 Profile 配置或 CLI 默认值 true。 |
| `--seed <n>` | number | 否 | 用于复现生成结果的随机种子 |
| `--download <path>` | string | 否 | 完成后将视频保存到文件 |
| `--async` | switch | 否 | 直接返回异步任务 ID，不等待任务完成 |
| `--concurrent <n>` | number | 否 | 并行发送 N 个请求（默认：1） |
| `--poll-interval <seconds>` | number | 否 | 等待任务时的轮询间隔（默认：15 秒） |

**示例**：参考图片生成多主体视频

<a id="code-block-4"></a>

```bash
bl video ref --prompt "图片 1 中的人物在草地上奔跑" --image person.jpg
```

-   分辨率档位取决于模型：happywan、happywan-prime、wan3.0-video 支持 480P / 720P / 1080P（4K 仅 happywan-prime）；happyhorse r2v 除 happyhorse-1.0-r2v 外支持 480P；wan2.7 系列仅支持 720P / 1080P。
-   未显式指定 `--model` 时，`--prompt-extend` 和 `--seed` 在 Profile 默认模型未配置、为空白、HappyWan 或 auto 时选用 `wan3.0-video`；其他已配置的 Profile 默认模型保持不变。

<a id="bl-video-edit"></a>

### bl video edit

使用 happyhorse-1.0-video-edit 或 wan2.7-videoedit 编辑视频（风格转换、对象替换等）。需要 API Key 鉴权。

**语法**

<a id="code-block-5"></a>

```bash
bl video edit --video <url> --prompt <text> [flags]
```

> **说明**
>
> 只接受兼容的编辑模型（happyhorse-1.0-video-edit、wan2.7-videoedit）；HappyWan 等生成类模型请使用 `bl video generate` 或 `bl video ref`。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <model>` | string | 否 | 模型 ID（默认：happyhorse-1.0-video-edit；也可使用 wan2.7-videoedit） |
| `--video <url>` | string | 是 | 输入视频 URL 或本地文件（mp4/mov，2–10 秒） |
| `--prompt <text>` | string | 否 | 编辑指令（例如“将场景转换为黏土动画风格”） |
| `--ref-image <url>` | string | 否 | 参考图片 URL（最多 4 个，以逗号分隔） |
| `--negative-prompt <text>` | string | 否 | 负向提示词，用于排除不需要的内容 |
| `--resolution <res>` | string | 否 | 分辨率：720P 或 1080P（默认：1080P） |
| `--ratio <ratio>` | string | 否 | 宽高比（16:9、9:16、1:1、4:3、3:4） |
| `--duration <seconds>` | number | 否 | 输出视频时长，单位为秒（2–10） |
| `--audio-setting <mode>` | string | 否 | 音频：auto（默认）或 origin（保留原音频） |
| `--prompt-extend <bool>` | boolean | 否 | 是否启用提示词扩展（true/false）。不传时省略该参数（使用 DashScope 默认值）。 |
| `--watermark <bool>` | boolean | 否 | 是否启用水印（true/false）。不传时使用 Profile 配置或 CLI 默认值 true。 |
| `--seed <n>` | number | 否 | 用于复现生成结果的随机种子 |
| `--download <path>` | string | 否 | 完成后将视频保存到文件 |
| `--async` | switch | 否 | 直接返回异步任务 ID，不等待任务完成 |
| `--concurrent <n>` | number | 否 | 并行发送 N 个请求（默认：1） |
| `--poll-interval <seconds>` | number | 否 | 等待任务时的轮询间隔（默认：15 秒） |

**示例**：将视频转换为黏土动画风格

<a id="code-block-6"></a>

```bash
bl video edit --video https://example.com/input.mp4 --prompt "将整个场景转换为黏土动画风格"
```

<a id="bl-video-retalk"></a>

### bl video retalk

根据驱动音频生成人像口型视频（固定模型 videoretalk，仅北京）。需要 API Key 鉴权。

**语法**

<a id="code-block-7"></a>

```bash
bl video retalk --video <url-or-path> --audio <url-or-path> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--video <url-or-path>` | string | 是 | 输入视频 URL 或本地文件（mp4/avi/mov） |
| `--audio <url-or-path>` | string | 是 | 驱动音频 URL 或本地文件（wav/mp3/aac） |
| `--ref-image <url-or-path>` | string | 否 | 多人视频中可选的参考人脸图 |
| `--video-extension <bool>` | boolean | 否 | 音频长于视频时，是否通过倒放/正放交替延展视频（默认：false） |
| `--face-threshold <n>` | number | 否 | 人脸匹配阈值 120–200（默认：170；仅与 --ref-image 联用） |
| `--download <path>` | string | 否 | 完成后将视频保存到文件（默认：`<output-dir>/videos/<task_id>.mp4`） |
| `--async` | switch | 否 | 直接返回异步任务 ID，不等待任务完成 |
| `--poll-interval <seconds>` | number | 否 | 等待任务时的轮询间隔（默认：15 秒） |

**示例**：用音频驱动人像口型

<a id="code-block-8"></a>

```bash
bl video retalk --video ./face.mp4 --audio ./speech.wav --download out.mp4
```

-   等待模式下轮询超时至少 600 秒，`--timeout` 小于 600 时按 600 处理。

<a id="bl-video-style"></a>

### bl video style

按 8 种预设风格转换视频（固定模型 video-style-transform，仅北京）。需要 API Key 鉴权。

**语法**

<a id="code-block-9"></a>

```bash
bl video style --video <url> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--video <url>` | string | 是 | 输入视频公网 URL（v1 不支持本地路径） |
| `--style <n>` | number | 否 | 风格编号 0–7（默认：0）：0 日式漫画、1 美式漫画、2 清新漫画、3 3D 卡通、4 国风卡通、5 纸艺、6 简易插画、7 国风水墨 |
| `--fps <n>` | number | 否 | 输出视频帧率 15–25（默认：15） |
| `--animate-emotion <bool>` | boolean | 否 | 是否动画化表情（服务端默认：true） |
| `--min-len <n>` | number | 否 | 短边长度 540 或 720（服务端默认：720；720P 费用高于 540P） |
| `--super-resolution <bool>` | boolean | 否 | 是否启用超分（服务端默认：false；min-len 设为 540 时输出 1080P，按 540P 计费） |
| `--download <path>` | string | 否 | 完成后将视频保存到文件（默认：`<output-dir>/videos/<task_id>.mp4`） |
| `--async` | switch | 否 | 直接返回异步任务 ID，不等待任务完成 |
| `--poll-interval <seconds>` | number | 否 | 等待任务时的轮询间隔（默认：15 秒） |

**示例**：将视频转换为国风卡通风格

<a id="code-block-10"></a>

```bash
bl video style --video https://example.com/clip.mp4 --style 4 --download styled.mp4
```

-   基于提示词的编辑使用 `bl video edit`。
-   等待模式下轮询超时至少 600 秒，`--timeout` 小于 600 时按 600 处理。

<a id="bl-video-download"></a>

### bl video download

通过任务 ID 下载已完成的视频。需要 API Key 鉴权。

**语法**

<a id="code-block-11"></a>

```bash
bl video download --task-id <id> --out <path>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-id <id>` | string | 是 | 要下载的任务 ID |
| `--out <path>` | string | 是 | 输出文件路径 |

**示例**：通过任务 ID 下载已生成视频

<a id="code-block-12"></a>

```bash
bl video download --task-id 3b256896-xxxx --out video.mp4
```

<a id="bl-video-task-get"></a>

### bl video task get

查询异步任务状态。需要 API Key 鉴权。

**语法**

<a id="code-block-13"></a>

```bash
bl video task get --task-id <id>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-id <id>` | string | 是 | 异步任务 ID |

**示例**：查询异步任务状态

<a id="code-block-14"></a>

```bash
bl video task get --task-id 3b256896-3e70-xxxx-xxxx-xxxxxxxxxxxx
```

-   任务状态为 `FAILED` 且失败原因为模型未开通（`AccessDenied.Unpurchased`）时，查询仍以退出码 0 结束，JSON 结果附带 `hint` 字段给出开通指引；使用 `bl video download --task-id` 下载失败任务时，报错同样附带开通指引。
