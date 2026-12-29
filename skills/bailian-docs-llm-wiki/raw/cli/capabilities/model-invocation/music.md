---
source_url: https://help.aliyun.com/zh/model-studio/cli/music
---

# 音乐生成与编辑

阿里云百炼 CLI 音乐生成、参考音频创作与音乐编辑的命令速查。

一条命令即可在终端调用阿里云百炼音乐生成与编辑能力。

> **重要**
>
> 任意命令追加 `--help` 可查看完整参数说明，例如 `bl music generate --help`。标注为 `<url-or-path>` 的参数也接受本地路径。本文命令明细以 bl 2.28.0 为基准核实。

<a id="model-activation"></a>

> **说明**
>
> 使用 HappyShrimp 2.0 前，需前往[模型开通管理](https://bailian.console.aliyun.com/cn-beijing/settings/model-service-manage)单独开通。提交任务、查询任务与下载音频时，使用同一北京业务空间的专属域名：通过 `--base-url` 指定，例如 `https://<workspace-id>.cn-beijing.maas.aliyuncs.com`。返回 `AccessDenied.Unpurchased` 时，错误提示会附带模型开通管理链接。

<a id="命令速查"></a>

## 命令速查

<a id="bl-music-generate"></a>

### bl music generate

根据文本描述生成音乐（happyshrimp-2.0）。需要 API Key 鉴权。

**语法**

<a id="code-block"></a>

```bash
bl music generate --prompt <text> [--lyrics <text>] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <happyshrimp-2.0>` | string | 否 | 音乐模型（默认：happyshrimp-2.0） |
| `--prompt <text>` | string | 是 | 描述音乐或编辑要求（最多 5000 字符） |
| `--lyrics <text>` | string | 否 | 自定义歌词（最多 5000 字符；省略时自动生成） |
| `--title <text>` | string | 否 | 歌名（最多 50 字符） |
| `--watermark <bool>` | boolean | 否 | 是否启用水印（true/false）。不传时使用 Profile 配置或 CLI 默认值 true。 |
| `--poll-interval <seconds>` | number | 否 | 等待任务时的轮询间隔（默认：5 秒） |
| `--download <path>` | string | 否 | 保存音频到指定路径（以 .wav 结尾保存 WAV，否则保存 MP3） |
| `--async` | switch | 否 | 直接返回异步任务 ID，不等待任务完成 |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API 基础地址 |

**示例**：根据文本描述生成纯音乐

<a id="code-block-2"></a>

```bash
bl music generate --base-url <url> --prompt "Quiet instrumental music" --timeout 900
```

-   通过 `--base-url` 指定北京业务空间的专属域名，例如 `https://<workspace-id>.cn-beijing.maas.aliyuncs.com`；查询任务与下载音频时使用同一业务空间。
-   默认等待任务完成，并把 MP3 保存到 `music/` 目录；使用 `--download` 可指定保存路径。使用 `--async` 时立即返回任务 ID，之后用同一业务空间执行 `music task get`；任务耗时较长时增大 `--timeout`。
-   任务下载链接 24 小时内有效。
-   默认开启的 AIGC 水印在音频中可听。
-   参考音频创作使用 `bl music ref`，修改已有音乐使用 `bl music edit`。

<a id="bl-music-ref"></a>

### bl music ref

根据参考音频创作新音乐（happyshrimp-2.0）。需要 API Key 鉴权。

**语法**

<a id="code-block-3"></a>

```bash
bl music ref --prompt <text> (--audio <url-or-path> | --ref-audios <json>) [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <happyshrimp-2.0>` | string | 否 | 音乐模型（默认：happyshrimp-2.0） |
| `--prompt <text>` | string | 是 | 描述音乐或编辑要求（最多 5000 字符） |
| `--lyrics <text>` | string | 否 | 自定义歌词（最多 5000 字符；省略时自动生成） |
| `--title <text>` | string | 否 | 歌名（最多 50 字符） |
| `--watermark <bool>` | boolean | 否 | 是否启用水印（true/false）。不传时使用 Profile 配置或 CLI 默认值 true。 |
| `--poll-interval <seconds>` | number | 否 | 等待任务时的轮询间隔（默认：5 秒） |
| `--download <path>` | string | 否 | 保存音频到指定路径（以 .wav 结尾保存 WAV，否则保存 MP3） |
| `--async` | switch | 否 | 直接返回异步任务 ID，不等待任务完成 |
| `--audio <url-or-path>` | array | 否 | MP3/WAV 路径或 URL（按顺序最多重复 3 次）。data URI 受 shell 长度限制 |
| `--ref-audios <json>` | string | 否 | 替代 `--audio` 的 JSON 数组，包含 url、可选 tags 以及成对的 start\_ms/end\_ms |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API 基础地址 |

**示例**：按参考音频的节奏创作新曲

<a id="code-block-4"></a>

```bash
bl music ref --audio ./demo.wav --prompt "Create a new piece with the rhythm of audio 1" --async
```

-   参考音频通过 `--audio` 传入 MP3/WAV 路径或 URL，按顺序最多重复 3 次，在提示词中按顺序称为音频 1、音频 2、音频 3；也可用 `--ref-audios` 提供 JSON 数组，包含 url、可选 tags 与成对的 start\_ms/end\_ms。
-   每个 MP3/WAV 文件需为 320 KB–25 MB、10–600 秒、16–48 kHz；仅使用已授权素材。
-   通过 `--base-url` 指定北京业务空间的专属域名，例如 `https://<workspace-id>.cn-beijing.maas.aliyuncs.com`；查询任务与下载音频时使用同一业务空间。
-   默认等待任务完成，并把 MP3 保存到 `music/` 目录；使用 `--async` 时立即返回任务 ID，之后用同一业务空间执行 `music task get`；任务耗时较长时增大 `--timeout`。
-   任务下载链接 24 小时内有效。
-   默认开启的 AIGC 水印在音频中可听。

<a id="bl-music-edit"></a>

### bl music edit

按文本指令编辑已有音乐（happyshrimp-2.0）。需要 API Key 鉴权。

**语法**

<a id="code-block-5"></a>

```bash
bl music edit --prompt <text> (--audio <url-or-path> | --ref-audios <json>) [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <happyshrimp-2.0>` | string | 否 | 音乐模型（默认：happyshrimp-2.0） |
| `--prompt <text>` | string | 是 | 描述音乐或编辑要求（最多 5000 字符） |
| `--lyrics <text>` | string | 否 | 自定义歌词（最多 5000 字符；省略时自动生成） |
| `--title <text>` | string | 否 | 歌名（最多 50 字符） |
| `--watermark <bool>` | boolean | 否 | 是否启用水印（true/false）。不传时使用 Profile 配置或 CLI 默认值 true。 |
| `--poll-interval <seconds>` | number | 否 | 等待任务时的轮询间隔（默认：5 秒） |
| `--download <path>` | string | 否 | 保存音频到指定路径（以 .wav 结尾保存 WAV，否则保存 MP3） |
| `--async` | switch | 否 | 直接返回异步任务 ID，不等待任务完成 |
| `--audio <url-or-path>` | array | 否 | MP3/WAV 路径或 URL（按顺序最多重复 3 次）。data URI 受 shell 长度限制 |
| `--ref-audios <json>` | string | 否 | 替代 `--audio` 的 JSON 数组，包含 url、可选 tags 以及成对的 start\_ms/end\_ms |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API 基础地址 |

**示例**：按指令重新编排已有音乐

<a id="code-block-6"></a>

```bash
bl music edit --audio ./demo.wav --prompt "Rearrange audio 1 for piano and strings" --async
```

-   待编辑音乐通过 `--audio` 传入 MP3/WAV 路径或 URL，按顺序最多重复 3 次，在提示词中按顺序称为音频 1、音频 2、音频 3；也可用 `--ref-audios` 提供 JSON 数组，包含 url、可选 tags 与成对的 start\_ms/end\_ms。
-   每个 MP3/WAV 文件需为 320 KB–25 MB、10–600 秒、16–48 kHz；仅使用已授权素材。
-   通过 `--base-url` 指定北京业务空间的专属域名，例如 `https://<workspace-id>.cn-beijing.maas.aliyuncs.com`；查询任务与下载音频时使用同一业务空间。
-   默认等待任务完成，并把 MP3 保存到 `music/` 目录；使用 `--async` 时立即返回任务 ID，之后用同一业务空间执行 `music task get`；任务耗时较长时增大 `--timeout`。
-   任务下载链接 24 小时内有效。
-   默认开启的 AIGC 水印在音频中可听。

<a id="bl-music-task-get"></a>

### bl music task get

查询音乐任务状态，并可保存任务音频。需要 API Key 鉴权。

**语法**

<a id="code-block-7"></a>

```bash
bl music task get --task-id <id> [--download <path>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-id <id>` | string | 是 | 音乐任务 ID |
| `--download <path>` | string | 否 | 保存音频到指定路径（以 .wav 结尾保存 WAV，否则保存 MP3） |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API 基础地址 |

**示例**：查询任务并以 JSON 输出结果

<a id="code-block-8"></a>

```bash
bl music task get --task-id <id> --base-url <url> --output json
```

**示例**：下载任务生成的音频并保存为 WAV

<a id="code-block-9"></a>

```bash
bl music task get --task-id <id> --download song.wav
```

-   使用与提交任务相同的北京业务空间专属域名（`--base-url`）。
-   不传 `--download` 时返回任务状态与下载链接，下载链接 24 小时内有效。
