---
source_url: https://help.aliyun.com/zh/model-studio/token-plan-video-generation
---

# 接入视频生成模型

在 Agent 工具中调用 Token Plan 视频生成模型，提交异步任务并在生成完成后下载视频。

<a id="支持的模型"></a>

<a id="tp-video-models"></a>

## 支持的模型

| 模型 | 输入 | 说明 |
| --- | --- | --- |
| `happyhorse-1.1-t2v` | 文本 | 文生视频 |
| `happyhorse-1.1-i2v` | 首帧图片、文本 | 图生视频 |
| `happyhorse-1.1-r2v` | 参考图片、文本 | 参考生视频 |
| `wan3.0-video` | 文本、图片或参考素材 | 全能视频生成 |
| `happywan` | 文本、图片、视频、音频 | 全能参考视频生成 |

更多模型以 [个人版](../token-plan-personal/token-plan-personal-overview.md#tppo-h-models)和[团队版](../token-plan-team-edition/token-plan-team-overview.md#tpto-h-models)支持的模型 为准。

<a id="前提"></a>

<a id="tp-video-prereq"></a>

## 前提

-   已订阅 Token Plan，并获取以 `sk-sp-` 开头的 API Key。获取方式见[接入概览](token-plan-integration-overview.md#tp-ext-prereq)。
-   本地已安装 Python 3.9 及以上版本。
-   使用的 AI 编程工具支持 Slash Command。其他工具的配置路径见[其他工具](token-plan-integration-overview.md#tp-ext-tools)。

<a id="接口"></a>

<a id="tp-video-endpoint"></a>

## 接口

提交任务：`POST https://token-plan.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`

查询任务：`GET https://token-plan.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}`

请求头使用 `Authorization: Bearer $ANTHROPIC_AUTH_TOKEN`。提交任务时还需要 `X-DashScope-Async: enable`。

<a id="步骤一-创建-slash-command"></a>

<a id="tp-video-step1"></a>

## 步骤一：创建 Slash Command

以 Claude Code 为例，通过 Slash Command 接入视频生成模型。其他工具的接入方式类似，区别在于扩展机制和配置文件路径不同。

将套餐 API Key 配置为环境变量 `$ANTHROPIC_AUTH_TOKEN`。

在项目根目录创建 `.claude/commands/text-to-video.md`，写入以下内容：

<a id="code-block"></a>

````text
调用 Token Plan 视频生成 API，提交文生视频任务，等待完成后下载视频。

视频描述：$ARGUMENTS

## 步骤

1. 从描述中提取 prompt（视频描述）、model（默认 happyhorse-1.1-t2v）、resolution（默认 720P）、ratio（默认 16:9）、duration（默认 5）。如果描述中明确指定了模型，使用指定的模型名。
2. 安装依赖：pip install requests
3. 使用 Bash 工具执行以下 Python 脚本提交任务、轮询状态并下载视频。脚本优先读取 TOKEN_PLAN_API_KEY，其次读取 ANTHROPIC_AUTH_TOKEN；不要展示 Key，也不要写入文件或日志。

```python
import json
import os
import sys
import time
from pathlib import Path

import requests

prompt = " ".join(sys.argv[1:])
key = os.environ.get("TOKEN_PLAN_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN")
if not key:
    raise SystemExit("Token Plan API Key not found.")

base_url = "https://token-plan.cn-beijing.maas.aliyuncs.com"
headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}

response = requests.post(
    f"{base_url}/api/v1/services/aigc/video-generation/video-synthesis",
    headers={**headers, "X-DashScope-Async": "enable"},
    json={
        "model": "happyhorse-1.1-t2v",
        "input": {"prompt": prompt},
        "parameters": {"resolution": "720P", "ratio": "16:9", "duration": 5},
    },
    timeout=60,
)
if not response.ok:
    raise SystemExit(f"{response.status_code}: {response.text}")
task_id = response.json()["output"]["task_id"]
print(f"任务已提交：{task_id}")

while True:
    time.sleep(10)
    result = requests.get(f"{base_url}/api/v1/tasks/{task_id}", headers=headers, timeout=60)
    if not result.ok:
        raise SystemExit(f"{result.status_code}: {result.text}")
    data = result.json()
    status = data["output"]["task_status"]
    if status == "SUCCEEDED":
        video_url = data["output"]["video_url"]
        output = f"generated_{time.strftime('%Y%m%d_%H%M%S')}.mp4"
        video = requests.get(video_url, timeout=120)
        video.raise_for_status()
        Path(output).write_bytes(video.content)
        print(output)
        break
    if status in {"FAILED", "CANCELED", "UNKNOWN"}:
        raise SystemExit(json.dumps(data, ensure_ascii=False, indent=2))
    print(f"任务状态：{status}")
```

4. 输出下载后的视频文件路径。
````

<a id="步骤二-生成视频"></a>

<a id="tp-video-step2"></a>

## 步骤二：生成视频

在 Claude Code 中输入 `/text-to-video 一只白色的猫在阳台上晒太阳`。如需调整时长、分辨率或宽高比，在指令中写明即可，例如 `/text-to-video 生成 10 秒、1080P、9:16 的城市夜景`。

<a id="请求参数"></a>

<a id="tp-video-params"></a>

## 请求参数

不同模型的输入和参数不同。以下为 HappyHorse 文生视频的主要参数。

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `model` | 是 | 视频生成模型 ID。 |
| `input.prompt` | 是 | 视频描述。 |
| `parameters.resolution` | 否 | 分辨率，支持 `480P`、`720P`、`1080P`，默认 `1080P`。 |
| `parameters.ratio` | 否 | 宽高比，支持 `16:9`、`9:16`、`1:1` 等，默认 `16:9`。 |
| `parameters.duration` | 否 | 时长，取值范围 3 到 15 秒，默认 5 秒。 |

更多参数见 [HappyHorse 文生视频 API](../../model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md)。

<a id="happywan-参数"></a>

<a id="tp-video-happywan-params"></a>

### HappyWan 参数

`happywan` 支持文生视频、图生视频、参考生视频、视频编辑和视频延长。通过 `input.media` 传入媒体素材，并通过 `parameters.reference_task_type` 指定任务类型。

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `model` | 是 | `happywan`。 |
| `input.prompt` | 否 | 视频描述，与 `input.media` 至少传一个。最多 25000 个字符。 |
| `input.media` | 否 | 媒体素材数组，与 `input.prompt` 至少传一个。每个元素包含 `type` 和 `url`。`type` 支持 `first_frame`、`last_frame`、`reference_image`、`reference_video`、`reference_audio`。 |
| `parameters.reference_task_type` | 否 | 任务类型：`auto`（默认，由模型根据素材自动判定；文生视频和图生视频必须为 `auto`）、`reference`（参考生视频）、`edit`（视频编辑）、`extend`（视频延长）。 |
| `parameters.resolution` | 否 | 分辨率档位：`480P`、`720P`、`1080P`，默认 `1080P`。 |
| `parameters.ratio` | 否 | 宽高比：`adaptive`（默认）、`21:9`、`16:9`、`4:3`、`1:1`、`3:4`、`9:16`。视频编辑和视频延长任务必须为 `adaptive`。 |
| `parameters.duration` | 否 | 时长，单位为秒。默认 `-1`（智能时长），取值为 `-1` 或 2 到 45 的整数。视频编辑任务必须为 `-1`；视频延长任务可指定 2 到 45 的整数。 |
| `parameters.audio` | 否 | 是否输出音频，默认 `true`。 |

`first_frame`/`last_frame` 与 `reference_image`/`reference_video`/`reference_audio` 不能在同一请求中混用。

参考生视频时，最多传入 50 张参考图片、10 段参考视频和 10 段参考音频；参考视频和参考音频的总时长均不超过 45 秒。在 `prompt` 中用“图1”“视频1”“音频1”指代素材。

请求体示例：

<a id="code-block-2"></a>

```json
{
  "model": "happywan",
  "input": {
    "prompt": "清晨太阳刚刚升起，南瓜地里一颗挂着露珠的小南瓜缓缓裂开，从裂缝中透出金光",
    "media": [
      {
        "type": "first_frame",
        "url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260414/welyei/wan2.7-i2v-first-frame.webp"
      }
    ]
  },
  "parameters": {
    "reference_task_type": "auto",
    "resolution": "720P",
    "ratio": "adaptive",
    "duration": 5,
    "audio": true
  }
}
```

<a id="返回结果"></a>

<a id="tp-video-response"></a>

## 返回结果

-   提交任务后返回 `output.task_id` 和 `output.task_status`。
-   轮询 `GET /api/v1/tasks/{task_id}`，状态为 `SUCCEEDED` 时返回 `output.video_url`。
-   任务状态包括 `PENDING`、`RUNNING`、`SUCCEEDED`、`FAILED`、`CANCELED` 和 `UNKNOWN`。
-   视频 URL 有时效，生成后及时下载。

<a id="限制"></a>

<a id="tp-video-limits"></a>

## 限制

-   视频生成是异步任务，提交后需要轮询结果。`task_id` 有效期为 24 小时。
-   不同模型支持的输入类型、分辨率、时长和宽高比不同，以本文请求参数或对应模型文档为准。
-   视频生成消耗高于图像和语音合成，具体以控制台[用量统计](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal)为准。

<a id="其他工具"></a>

<a id="tp-video-other-tools"></a>

## 其他工具

其他工具的扩展机制和配置路径见[接入概览](token-plan-integration-overview.md#tp-ext-tools)。将上面的 Slash Command 内容保存到对应路径即可。
