---
source_url: https://help.aliyun.com/zh/model-studio/happywan-guide
---

# HappyWan-视频生成

HappyWan 是 All-in-One 视频生成模型，支持文生视频、首帧与首尾帧控制、图片/视频/音频参考，以及视频编辑与延长。单次生成最长 45 秒，支持 480P、720P、1080P 分辨率（Prime 版另支持 4K 与 HDR），输出帧率为 24 fps，并可生成对白、背景音乐和音效。

提示词编写方法请参见[HappyWan 视频生成Prompt指南](../../../use-cases/happywan-video-generation-prompt-guide.md)。

<a id="适用范围"></a>

<a id="hwg_scope"></a>

## 适用范围

-   各地域资源相互独立。HappyWan 的地域支持情况请参见[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)。
-   调用前，按[模型开通、使用与退款说明](../../model-activation-usage-and-refund.md)开通 HappyWan，并保证账户可用余额满足调用要求。
-   获取所选地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 和[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，将 API Key 配置为环境变量 `DASHSCOPE_API_KEY`。调用时，将代码中的 `{WorkspaceId}` 替换为真实业务空间 ID。
-   **模型、Endpoint URL、API Key 和业务空间必须属于同一地域**，跨地域调用将会失败。

> **说明**
>
> 示例代码适用于**北京地域**。使用其他地域时，同时修改 SDK 的 `region` 或 HTTP 地址中的地域，并使用该地域的 API Key 和业务空间 ID。

<a id="accordion-配置-api-key-环境变量"></a>

配置 API Key 环境变量

以下命令仅对当前终端会话生效。

<a id="sec-tabs"></a>

<a id="macos-linux"></a>

<a id="macos-linux-h4"></a>

#### macOS / Linux

<a id="code-block"></a>

```bash
export DASHSCOPE_API_KEY="YOUR_API_KEY"
```

<a id="windows-powershell"></a>

<a id="windows-powershell-h4"></a>

#### Windows PowerShell

<a id="code-block-2"></a>

```powershell
$env:DASHSCOPE_API_KEY="YOUR_API_KEY"
```

<a id="模型能力"></a>

<a id="hwg_capabilities"></a>

## 模型能力

支持文生视频、首帧/尾帧/首尾帧生视频、图片/视频/音频参考，以及视频编辑与延长。Prime 版（`happywan-prime` 和 `happywan-prime-us`）支持 4K 输出。

> **说明**
>
> 通过 `parameters.reference_task_type` 指定任务类型，通过 `input.media` 中的 `type` 指定素材用途。首帧、尾帧、首尾帧模式不能与 `reference_image`、`reference_video`、`reference_audio` 混用。详细组合规则请参见[素材组合](../../../../model-api-reference/video-generation-api/happywan-api-reference/happywan-video-generation-api-reference.md#hwmedia-combinations)。

<table><thead><tr><th colspan="2">任务类型</th><th>触发方式</th><th>使用说明</th></tr></thead><tbody><tr><td colspan="2">文生视频</td><td><code>reference_task_type=auto</code>；仅传入 <code>prompt</code>，不传 <code>media</code></td><td>支持设置分辨率、宽高比和时长</td></tr><tr><td rowspan="3">图生视频</td><td>首帧生视频</td><td><code>reference_task_type=auto</code>；<code>type</code> 设为 <code>first_frame</code></td><td rowspan="3"><code>ratio</code> 可设为 <code>adaptive</code>，自动匹配输入图片宽高比；首帧、尾帧各最多 1 张</td></tr><tr><td>尾帧生视频</td><td><code>reference_task_type=auto</code>；<code>type</code> 设为 <code>last_frame</code></td></tr><tr><td>首尾帧生视频</td><td><code>reference_task_type=auto</code>；同时传入 <code>first_frame</code> 和 <code>last_frame</code></td></tr><tr><td rowspan="4">全模态参考</td><td>图片参考</td><td><code>reference_task_type=reference</code>；<code>type</code> 设为 <code>reference_image</code></td><td>最多 50 张，单张不超过 30 MB</td></tr><tr><td>视频参考</td><td><code>reference_task_type=reference</code>；<code>type</code> 设为 <code>reference_video</code></td><td>最多 10 段，总时长不超过 45 秒，单文件不超过 200 MB</td></tr><tr><td>音频参考</td><td><code>reference_task_type=reference</code>；<code>type</code> 设为 <code>reference_audio</code></td><td>最多 10 段，总时长不超过 45 秒，单文件不超过 15 MB</td></tr><tr><td>组合参考</td><td><code>reference_task_type=reference</code>；组合传入 <code>reference_image</code>、<code>reference_video</code>、<code>reference_audio</code></td><td>图片、视频、音频合计最多 70 份；提示词按素材类型分别编号引用</td></tr><tr><td colspan="2">视频编辑</td><td><code>reference_task_type=edit</code>；至少传入一个 <code>reference_video</code>，提示词说明编辑意图</td><td>修改主体、场景、风格或声音；<code>ratio=adaptive</code>，<code>duration=-1</code></td></tr><tr><td colspan="2">视频延长</td><td><code>reference_task_type=extend</code>；传入 <code>reference_video</code>，提示词说明延长方向</td><td>支持向前、向后或双向延长；<code>ratio=adaptive</code>。时长与计费规则见对应章节</td></tr></tbody></table>

<a id="提示词优化skill"></a>

<a id="hwg_prompt"></a>

## 提示词优化skill

**下载与安装 Skill**：在终端执行以下命令，也可将命令发送给 AI Agent 进行安装。

<a id="code-block-3"></a>

```bash
npx --yes skills@latest add \
  "https://www.happywan.cn/" \
  --skill happywan-pe \
  --yes
```

**使用方式**：安装并确认 AI 工具已识别该 Skill 后，在对话框中输入 `/happywan-pe`，再输入创作需求或原始提示词，开始优化和调试。例如：

<a id="code-block-4"></a>

```text
/happywan-pe 请优化以下提示词：一只猫在草地上奔跑。
```

<a id="支持的任务"></a>

<a id="hwg_functions"></a>

## 支持的任务

<a id="文生视频"></a>

<a id="hwg_t2v"></a>

### 文生视频

仅通过提示词生成视频，无需传入任何媒体文件。支持最长 45 秒的多镜头叙事，可在提示词中描述对白、背景音乐和音效。

-   **单镜头与多镜头**：描述主体、场景、动作和运镜；长视频可按时间段安排事件与转场。
-   **有声视频**：`audio=true` 时生成对白、背景音乐和音效；设为 `false` 时输出无音轨的视频。
-   **智能时长**：`duration=-1` 时，模型根据提示词决定视频时长。

**参数配置**：`reference_task_type=auto`，不传 `media`；`resolution` 为 `480P`/`720P`/`1080P`（默认）或 `4K`（仅 Prime 版支持）；`ratio` 为 `adaptive`（默认）/`21:9`/`16:9`/`4:3`/`1:1`/`3:4`/`9:16`；`duration` 为 2–45 秒的整数或 `-1`（默认，智能时长）。

| 示例 | 说明 | 生成视频 |
| --- | --- | --- |
| 甩镜 | 一镜到底的暖色家庭喜剧，通过 4 次甩镜快速切换视线主体，每次甩镜配一声短促的「嗖」。 |  |
| 多语种对话 | 雨中门廊下的固定长镜头三人对话，分别使用韩语、波兰语和越南语，关键信息靠手势与视线落实。 |  |

<a id="accordion-示例1提示词-甩镜"></a>

示例1提示词：甩镜

<a id="code-block-5"></a>

```text
夕阳照进客厅，暖色写实家庭喜剧。一镜到底， 期间有4次甩镜。每次甩镜配一声短促的「嗖」。
0–3秒 女主推门回家。镜头从女主近景快速向右向下甩到地上碎掉的花瓶特写，之后又甩回女主正脸，她看向地上气得皱起眉头。
3–7秒 镜头甩到房间角落的柯基，它委屈地缩起耳朵，之后又甩镜回女主正脸，她看向柯基一脸疑惑。
7–12 秒 镜头甩到白色波斯猫，它只顾舔爪子，之后又甩镜回女主正脸，她看向猫咪更困惑了。
12–17 秒 镜头甩到躲在沙发后男主，他探出头笑着悄悄伸手指了指柯基。镜头顺着他手指的方向甩到柯基，柯基扭头冲男主叫了一声，画面结束。
```

<a id="accordion-示例2提示词-多语种对话"></a>

示例2提示词：多语种对话

<a id="code-block-6"></a>

```text
生成一段 45 秒写实多语种对白视频。下午两点四十，欧洲一座城市里一栋写字楼一层的门廊下，三个刚从食堂回来的同事被一场急雨堵住，其中一个人必须去街对面那栋楼签字，另外两个人把这件事替她想清楚了。全片一个固定长镜头，零切镜；三人始终在画面里，谁开口谁把脸朝向镜头 30 度以内，其余人用点头、抬下巴、顺着对方视线看向雨幕来反应，不做正反打。音轨仅收录三人的现场人声与极少环境声（大雨打在雨棚上的密集声、路面积水被车轮胎碾过的声音、远处雷声闷响、门厅风声），不出现音乐、旁白和第四个人声。三人全部空手，没有伞、没有包、没有手机，没有任何道具，剧情完全由台词推进。三人的衣服都湿了半边，头发贴在额头，站得靠里。三人母语不同，彼此不完全听得懂，关键信息靠视线、指向雨幕对面那栋楼的手势与“往下”“往左”的比划在画面上落实。写字楼、玻璃门、对面楼、地面一律不出现任何文字、招牌、logo、字幕、水印。
人物与嗓音：女 A 29 岁，韩国人，在这栋楼工作两年，中音，语速偏快，着急时句子更短，句尾礼貌（韩语）；男 B 34 岁，波兰人，低沉，语速慢，句子完整（波兰语）；女 C 26 岁，越南人，入职一年，明亮偏高，语速最快，声调起伏明显（越南语）。
场景与道具：写字楼一层门廊下的一小块干地，身后是玻璃门与门厅暖光，面前是雨帘，街对面隐约能看到另一栋楼的轮廓。零道具。三人并排面朝街道，A 在左、B 在中、C 在右，全程不换位。
00:00–00:15｜固定中景，不切。A 抬头看雨，先说出自己的时间；C 立刻回一条叫车的现实情况。
  女 A（韩语）：“두 시 사십 분이야. 저기 맞은편 건물에서 서명하고 오래 하는데, 이 비가 안 그칠 것 같아.”（意为：两点四十了，对面楼让我过去签个字，这雨一时半会儿停不了。）
  女 C（越南语）：“Mưa thế này gọi xe khó lắm, phải mười phút nữa mới có.”（意为：这种雨很难叫到车，起码十分钟后才有。）
00:15–00:30｜同一镜头，极缓推近，不切。B 给出雨的时长，A 决定淋着跑，B 拦下来，给出一条不用淋雨的路。
  男 B（波兰语）：“Z prognozy wychodzi, że jeszcze z dwadzieścia minut.”（意为：预报上说还要二十分钟。）
  女 A（韩语）：“못 기다려요. 그냥 뛰어서 갈게요.”（意为：等不了，我直接跑过去算了。）
  男 B（波兰语）：“Nie musisz biec. Z tego budynku jest przejście do tamtego — przez poziom minus jeden.”（意为：你不用跑。这栋楼能直接走到对面那栋，从地下一层穿过去。）
00:30–00:45｜同一镜头，不切。C 补上具体走法并确认自己走过，A 收尾，三人一起转身往门厅里侧的电梯方向走。
  女 C（越南语）：“Em đi một lần rồi, xuống thang máy rồi rẽ trái, không ướt chút nào.”（意为：我上个月走过一次，坐电梯下去再左转，一点都淋不到。）
  女 A（韩语）：“여기 이 년 일했는데 나는 몰랐어요. 같이 가요.”（意为：我在这儿上了两年班都不知道。一起走吧。）
  男 B（波兰语）：“Chętnie, i tak muszę tam dziś wrócić.”（意为：好，我今天正好也要过去一趟。）
收尾：三人转身走进门厅，雨还在下，门廊下空了，只剩雨打雨棚的密集声和地面积水上的反光。
```

以下代码生成 5 秒、720P、16:9 的有声视频。示例仅演示参数用法，`prompt` 与 `duration` 请按实际需求设置；示例使用短提示词和短时长，时长越长计费越多。

<a id="sec-tabs-2"></a>

<a id="python-sdk"></a>

<a id="python-sdk-h4"></a>

#### Python SDK

> **重要**
>
> 运行以下代码前，请先安装 DashScope Python SDK **2.1.5**（Python 3.9 及以上）。安装方法请参见[安装 SDK](../../../../model-api-reference/preparations/install-sdk.md)。

<a id="code-block-7"></a>

```python
import os
import dashscope

with dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",  # 请将{WorkspaceId}替换为实际业务空间 ID
    region="cn-beijing",
) as client:
    try:
        job = client.videos.generate(
            model="happywan",
            prompt="清晨，一只小猫在木桌上伸懒腰，镜头缓缓推进。",
            resolution="720P",
            ratio="16:9",
            duration=5,
            parameters={"reference_task_type": "auto", "audio": True},
        )
        if job.succeeded:
            print("video_url:", job.video_url)
        else:
            print("task_id:", job.task_id)
            print("task_status:", job.status)
            print("output:", job.output)
    except dashscope.DashScopeError as e:
        print("code:", e.code)
        print("message:", e.message)
```

<a id="java-sdk"></a>

<a id="java-sdk-h4"></a>

#### Java SDK

> **重要**
>
> 运行以下代码前，请先安装 DashScope Java SDK **3.0.0**（Java 8 及以上）。安装及 Java 项目配置请参见[安装 SDK](../../../../model-api-reference/preparations/install-sdk.md)。

Java SDK 3.0.0 使用 `DashScopeClient` 和 `VideoGenerateParams`。请勿混用旧版 `VideoSynthesis` 示例。

<a id="code-block-8"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.errors.DashScopeException;
import com.alibaba.dashscope.resources.jobs.Job;
import com.alibaba.dashscope.types.videos.VideoGenerateParams;
import java.util.HashMap;
import java.util.Map;

public class Main {
    public static void main(String[] args) {
        Map<String, Object> parameters = new HashMap<>();
        parameters.put("reference_task_type", "auto");
        parameters.put("audio", true);

        try (DashScopeClient client = DashScopeClient.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .workspace("{WorkspaceId}")  // 请将{WorkspaceId}替换为实际业务空间 ID
                .region("cn-beijing")
                .build()) {
            Job job = client.videos().generate(VideoGenerateParams.builder()
                    .model("happywan")
                    .prompt("清晨，一只小猫在木桌上伸懒腰，镜头缓缓推进。")
                    .resolution("720P")
                    .ratio("16:9")
                    .duration(5)
                    .parameters(parameters)
                    .build());
            if (job.isSucceeded()) {
                System.out.println("video_url: " + job.getVideoUrl());
            } else {
                System.err.println("task_id: " + job.getTaskId());
                System.err.println("task_status: " + job.getTaskStatus());
                System.err.println("output: " + job.getOutput());
            }
        } catch (DashScopeException e) {
            System.err.println("code: " + e.getCode());
            System.err.println("message: " + e.getMessage());
        }
    }
}
```

<a id="curl"></a>

<a id="curl-h4"></a>

#### curl

**步骤1：创建任务获取任务 ID**

<a id="code-block-9"></a>

```bash
# 请将{WorkspaceId}替换为实际业务空间 ID
curl --request POST \
  "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-Async: enable" \
  -d '{
    "model": "happywan",
    "input": {
      "prompt": "清晨，一只小猫在木桌上伸懒腰，镜头缓缓推进。"
    },
    "parameters": {
      "reference_task_type": "auto",
      "resolution": "720P",
      "ratio": "16:9",
      "duration": 5,
      "audio": true
    }
  }'
```

**步骤2：根据任务 ID 获取结果**

将 `{task_id}` 替换为创建任务响应中的 `output.task_id`。任务成功后，从 `output.video_url` 获取结果视频。

<a id="code-block-10"></a>

```bash
curl --request GET \
  "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="图生视频-首帧-尾帧-首尾帧"></a>

<a id="hwg_i2v"></a>

### 图生视频（首帧/尾帧/首尾帧）

通过 `first_frame`、`last_frame` 指定视频起止图像，结合提示词控制画面如何变化，适用于角色动画、产品展示和场景转变。

-   **首帧生视频**：只传入 `first_frame`，以该图片作为视频第一帧。
-   **尾帧生视频**：只传入 `last_frame`，以该图片作为视频最后一帧。
-   **首尾帧生视频**：同时传入 `first_frame` 和 `last_frame`，控制起止画面。
-   **有声视频**：可通过提示词描述对白、环境音和背景音乐。

**参数配置**：`reference_task_type=auto`；首帧、尾帧各最多 1 张，不能与参考图片、视频或音频混用；`ratio` 可设为 `adaptive`（默认），自动匹配输入图片宽高比；`resolution` 为 `480P`/`720P`/`1080P`（默认）或 `4K`（仅 Prime 版支持）；`duration` 为 2–45 秒的整数或 `-1`（默认，智能时长）。

| 输入提示词 | 输入首帧或尾帧 | 输出视频 |
| --- | --- | --- |
| 清晨，南瓜地里一颗挂着露珠的小南瓜裂开，透出金光和白雾，一只小兔子从南瓜中央出现。镜头缓缓推进，伴随清脆的裂开声。 | 首帧：南瓜。<br><br>![首帧输入素材](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260414/welyei/wan2.7-i2v-first-frame.webp)<br><br>尾帧：南瓜中央出现小兔子。<br><br>![尾帧输入素材](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260414/zongha/wan2.7-i2v-last-frame.webp) |  |

以下代码传入表中的首帧和尾帧，设置 720P、自适应宽高比和 5 秒时长。只控制首帧或尾帧时，删除另一帧的媒体对象，并相应调整提示词。

<a id="sec-tabs-3"></a>

<a id="python-sdk-2"></a>

<a id="python-sdk-2-h4"></a>

#### Python SDK

> **重要**
>
> 运行以下代码前，请先安装 DashScope Python SDK **2.1.5**（Python 3.9 及以上）。安装方法请参见[安装 SDK](../../../../model-api-reference/preparations/install-sdk.md)。

<a id="code-block-11"></a>

```python
import os
import dashscope

with dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",  # 请将{WorkspaceId}替换为实际业务空间 ID
    region="cn-beijing",
) as client:
    job = client.videos.generate(
        model="happywan",
        prompt="清晨，南瓜地里一颗挂着露珠的小南瓜裂开，透出金光和白雾，一只小兔子从南瓜中央出现。镜头缓缓推进，伴随清脆的裂开声。",
        media=[
            {"type": "first_frame", "url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260414/welyei/wan2.7-i2v-first-frame.webp"},
            {"type": "last_frame", "url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260414/zongha/wan2.7-i2v-last-frame.webp"},
        ],
        resolution="720P",
        ratio="adaptive",
        duration=5,
        parameters={"reference_task_type": "auto", "audio": True},
    )
    print("video_url:" if job.succeeded else "output:", job.video_url if job.succeeded else job.output)
```

<a id="java-sdk-2"></a>

<a id="java-sdk-2-h4"></a>

#### Java SDK

> **重要**
>
> 运行以下代码前，请先安装 DashScope Java SDK **3.0.0**（Java 8 及以上）。安装方法请参见[安装 SDK](../../../../model-api-reference/preparations/install-sdk.md)。

<a id="code-block-12"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.jobs.Job;
import com.alibaba.dashscope.types.videos.VideoGenerateParams;
import java.util.Arrays;
import java.util.HashMap;
import java.util.Map;

public class Main {
    public static void main(String[] args) {
        Map<String, Object> firstFrame = new HashMap<>();
        firstFrame.put("type", "first_frame");
        firstFrame.put("url", "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260414/welyei/wan2.7-i2v-first-frame.webp");
        Map<String, Object> lastFrame = new HashMap<>();
        lastFrame.put("type", "last_frame");
        lastFrame.put("url", "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260414/zongha/wan2.7-i2v-last-frame.webp");
        Map<String, Object> parameters = new HashMap<>();
        parameters.put("reference_task_type", "auto");
        parameters.put("audio", true);

        try (DashScopeClient client = DashScopeClient.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .workspace("{WorkspaceId}")  // 请将{WorkspaceId}替换为实际业务空间 ID
                .region("cn-beijing")
                .build()) {
            Job job = client.videos().generate(VideoGenerateParams.builder()
                    .model("happywan")
                    .prompt("清晨，南瓜地里一颗挂着露珠的小南瓜裂开，透出金光和白雾，一只小兔子从南瓜中央出现。镜头缓缓推进，伴随清脆的裂开声。")
                    .media(Arrays.asList(firstFrame, lastFrame))
                    .resolution("720P").ratio("adaptive").duration(5)
                    .parameters(parameters).build());
            System.out.println(job.isSucceeded() ? job.getVideoUrl() : job.getOutput());
        }
    }
}
```

<a id="curl-2"></a>

<a id="curl-2-h4"></a>

#### curl

**步骤1：创建任务获取任务 ID**

<a id="code-block-13"></a>

```bash
# 请将{WorkspaceId}替换为实际业务空间 ID
curl --request POST \
  "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-Async: enable" \
  -d '{
    "model": "happywan",
    "input": {
      "prompt": "清晨，南瓜地里一颗挂着露珠的小南瓜裂开，透出金光和白雾，一只小兔子从南瓜中央出现。镜头缓缓推进，伴随清脆的裂开声。",
      "media": [
        {"type": "first_frame", "url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260414/welyei/wan2.7-i2v-first-frame.webp"},
        {"type": "last_frame", "url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260414/zongha/wan2.7-i2v-last-frame.webp"}
      ]
    },
    "parameters": {
      "reference_task_type": "auto",
      "resolution": "720P",
      "ratio": "adaptive",
      "duration": 5,
      "audio": true
    }
  }'
```

**步骤2：根据任务 ID 获取结果**

将 `{task_id}` 替换为创建任务响应中的 `output.task_id`。任务成功后，从 `output.video_url` 获取结果视频。

<a id="code-block-14"></a>

```bash
curl --request GET \
  "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="全模态参考生视频"></a>

<a id="hwg_reference"></a>

### 全模态参考生视频

传入图片、视频和音频，结合提示词生成新视频。最多支持 50 张图片、10 段视频、10 段音频，合计 70 份参考素材。在提示词中说明每份素材的用途，例如角色外观、场景、动作、镜头节奏或声音。

> **说明**
>
> 图片、视频和音频**分别计数**。使用 `@图1`、`@视频1`、`@音频1` 引用对应素材，按各自类型在 `media` 中的出现顺序从 1 编号。例如，依次传入图片、视频、图片、音频时，对应 `@图1`、`@视频1`、`@图2`、`@音频1`。素材编号也可以使用英文写法 `@Image1`、`@Video1`、`@Audio1`，与中文编号指代同一素材。

-   **角色与物品参考**：参考图片中的外观特征，例如人物服饰、商品造型。
-   **动作与运镜参考**：参考视频中的动作、镜头运动和节奏。
-   **构图与布局参考**：在指定镜头下参考布局图，控制画面的构图与景别。
-   **声音参考**：参考音频中的声音风格。
-   **组合参考**：同时传入图片、视频、音频，并分别说明用途；视频与音频各自的总时长不得超过 45 秒。

**参数配置**：`reference_task_type=reference`；`resolution` 为 `480P`/`720P`/`1080P`（默认）或 `4K`（仅 Prime 版支持）；`ratio` 为 `adaptive`（默认）或指定宽高比；`duration` 为 2–45 秒的整数或 `-1`（默认，智能时长）。素材格式与大小限制见[输入素材](#hwg_inputs)。

| 示例 | 输入参考素材 | 输出视频 |
| --- | --- | --- |
| 通用参考 | 16 张参考图分别提供产品外观、角色设定、场景空间与屏幕素材。<br><br>![科技广告通用参考图16](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f9619.webp)![科技广告通用参考图2](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f961a.webp)![科技广告通用参考图3](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f961b.webp)![科技广告通用参考图4](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f97a9.webp)![科技广告通用参考图5](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f97aa.webp)![科技广告通用参考图6](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f9617.webp)![科技广告通用参考图7](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f962a.webp)![科技广告通用参考图8](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f9629.webp)![科技广告通用参考图9](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f97a8.webp)![科技广告通用参考图10](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f962c.webp)![科技广告通用参考图11](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f9623.webp)![科技广告通用参考图12](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f9622.webp)![科技广告通用参考图13](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f9625.webp)![科技广告通用参考图14](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f9624.webp)![科技广告通用参考图15](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f963b.webp)![科技广告通用参考图1](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f9664.webp) | 科技广告：为想象腾出空间 |
| 高精度白模参考 | 3 张参考图提供人物与场景外观，1 段高精度白模视频提供人物调度、运镜与空间关系。<br><br>![高精度白模参考场景图](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9676.webp)![高精度白模参考人物1设定图](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9677.webp)![高精度白模参考人物2设定图](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9670.webp) |  |
| 构图/布局参考 | 3 张构图参考图分别控制第 1、2、3 镜的画面构图与景别。<br><br>![构图参考图1](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f97ee.webp)![构图参考图2](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f97ed.webp)![构图参考图3](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f97ec.webp) |  |

<a id="accordion-示例1提示词-通用参考-科技广告-为想象腾出空间"></a>

示例1提示词：通用参考（科技广告：为想象腾出空间）

<a id="code-block-15"></a>

```text
这是一段45秒电影级高密度、多镜头、强运动节奏的原创科技广告，创意主题为“为想象腾出空间”。它不采用One-Take，不重播原视频，不以贴标、换色、拉长旧镜头冒充新创意。视觉语言保留微缩人物探索巨大科技物体、从孔道梦境切回真实工作室、以材质和动作实现尺度跳变的原片美学逻辑，重构为原创的银蓝棱线显示器PRISM VIEW与梯形阶梯主机PRISM CORE共同组成的HAPPY WAN创作系统。微缩主角ECHO沿着主机的巨大斜向长槽寻找一束蓝紫光，把光片交给真实工作室的创作者；屏幕色彩、镜片折射与剪辑波形再把她带入漂浮声场，最后她在自己的白色设计工作室醒来，将梦境转化成原创鞋款。新叙事以一片有橙色折角的蓝紫透明光片贯穿，不沿用原片彩色环带壁纸、苹果圆孔造型、商业肖像或鞋型。
整片使用真实电影摄影与高精度物理合成：人物皮肤、发丝、织物、金属细颗粒、玻璃镀膜、木材与纸张都保持真实实拍观感。梦境空间的银蓝金属与青紫边光叠加暖琥珀反射，实际工作室分别呈蜂蜜木色加紫窗光、冷青书架加暖色设备反光、明亮白色加柔和日光，不能把所有场景统一变成灰暗棚拍。微缩空间可以有轻盈半透明光片，但不出现厚重烟雾、沙流、廉价粒子爆炸或莫名建筑坍塌。景深随景别变化，快甩与极速推拉只产生短暂合理运动模糊，落幅时脸部、产品轮廓和字样立刻清晰。原片的穿孔推进、正反打、孔阵后拉、三级尺度快切、横移到剪辑屏幕、声场漂浮、梦醒和片尾产品揭示顺序保持不变；在同一叙事段内部新增面部反应、光片、镜片、波形、脚部与发丝短镜头，以切镜和视差提升节奏，不进行全片统一降速或无意义每半秒乱切。每刀都有视觉或动作因果，甩镜方向相同，镜头落幅有明确主体与前后景。
原创产品与角色绑定
PRISM VIEW是图1的唯一显示器，薄型横屏、银蓝背壳、微斜切四角、叉形双分支支架、六边形底座、中央圆角八边形相机窗，背部左右狭长弧形扬声器开口。PRISM CORE是图2的唯一主机，前窄后宽的梯形轮廓、两层错位阶梯壳、三排斜20度圆角长槽，不能恢复原片圆角正方盒或圆孔阵列。图3只能用于图1的相机部件；图9的微缩通道来自图2的散热长槽，不是扬声器；图10是为新片原创推演的声场腔室，不能声称原片机械环形结构已证实是扬声器。所有显示器与主机在三个工作室和片尾保持同一模型、材质、支架、接口和品牌字样。HAPPY WAN仅有这一套准确拼写的正式字标，不使用苹果图标或近似果实标识。
ECHO绑定图4：成年虚构女性，肩长黑色微卷发、炭灰奶油扎染宽松长袖、黑色高领内搭、咖棕灯芯绒阔裤、白色无标鞋、紫黑抽象纹袜、银色项链和耳环、少量金银戒指。她既是梦境探索者又是现实鞋履设计师，身份不能变，微缩仅改变比例不改变脸、衣服和配饰。MILO绑定图5：砖红帽、深棕高领针织，暖色影像工作室的虚构成年男性。NIA绑定图6：黑色连帽衫、肩长自然锁发、金色耳饰及手镯，青蓝剪辑工作室的虚构成年女性。图7的肖像艺人与图8的长辫条纹舞者只作为各自的原创屏幕素材出现，不替代三个现实角色，不与NIA混同。所有角色由首次设定图统一身份，不复制原片真人五官。
第1个镜头 0.00-3.44s：起幅为略低机位的巨型斜槽金属墙全景，ECHO在右下方仅占画高六分之一，双手扶住厚实孔缘，斜长槽的前后壁形成强烈视差。摄影机沿墙由左向右快速滑移一小段，随即对准她目光前方的长槽加速推进，擦过银蓝倒角进入孔道。一片蓝紫半透明棱片从前景掠过，橙色折角指向槽外的暖色工作室，远端木桌、薄屏与红帽创作者渐次清晰，观众先看到巨物再看到日常世界。推进连续完成，不插入全帧旧视频，也不把场景设定板当背景贴图。绑定图4、9、14，孔外空间图11，孔外显示器与主机图1、2、创作者图5。
第2个镜头 3.44-4.56s：在主角抬眼的一瞬硬切孔内反打面部近景，保持她位于画右、视线向左上。镜头从略低位置短促推近，暖橙光从脸侧扫过、冷蓝填光留在另一侧；她不是惊恐，而是被远处光片吸引。最后0.2秒，光片倒影擦过瞳孔，给下一镜同方向的屏幕亮部提供匹配点。保留自然皮肤、统一耳环、项链与服装，不用统一胸像替代后续所有人物镜头。绑定图4、9、14。
第3个镜头 4.56-7.60s：硬切暖色影像工作室后侧中广景，红帽MILO坐在蜂蜜木桌前，显示器叉形支架与梯形阶梯主机位于前景两侧。镜头从他右肩后斜向左前方推入，台灯、木桌边、支架依次遮挡画面形成真实视差。屏幕出现全新纸折蝶肖像和浅蓝紫棱片，刚才橙色折角与鼠标选中框同步抬起，使“穿孔寻找光”转为“编辑创造光”的因果。仅在5.20-6.60秒画面上方清晰出现小幅HAPPY WAN，之后退场，不显示Introducing Studio Display或原厂参数。绑定图1、2、5、7、11、14、15的品牌文字。
第4个镜头 7.60-8.44s：新增短镜头，硬切显示器屏幕里的原创肖像细节；画面只取屏内艺人肩头的青绿纸折蝶与白衬衫褶皱，摄影机轻轻横移，使纸折蝶的半透明折面掠过浅桃色背景。这位艺人的面孔与图7一致，但不复制原片蝴蝶覆盖眼睛的照片。纸折蝶折线与下一镜显示器边框斜切边形成形状匹配。绑定图1、7、14。
第5个镜头 8.44-9.92s：硬切显示器侧边到叉形支架的材质近景，沿银蓝金属边缘向下快速滑行，再用低角度短弧绕过六边形底座，台灯琥珀倒影在金属上连续移动。斜切屏角、叉形双分支支架、底座接地阴影和机身厚度清晰可辨，前景略虚、主体锐利；没有无依据的英寸或分辨率宣传。镜尾机位抬起，对准屏幕上边框的相机位置。绑定图1、11。
第6个镜头 9.92-10.40s：从上一镜的上抬动势切入同向极速推近，摄影机掠过屏幕原创光片，形成不超过0.15秒的方向性模糊，落到中央圆角八边形相机窗。不能把这次变景拆成数次随机硬切，也不能把八边形外窗变成苹果圆形相机。蓝绿色镀膜反光在镜头中心形成明亮细点。绑定图1、3、14。
第7个镜头 10.40-13.92s：相机光学微距稳定落幅，先以浅景深看玻璃反射，接着0.6秒快速焦点迁移穿过前镜面，显出三层透镜的细腻反射；摄影机绕光轴作很小的顺时针弧移，橙折角蓝紫光片从倒影一侧滑到另一侧。末端反射中出现斜长孔道的轮廓，把功能特写重新连接到微缩梦境。这是概念影像，不展示12MP、自动追踪等未验证参数。八边形外框保持稳定，镜片不得融化、漂移或新增多个镜头。绑定图3、1、9、14。
第8个镜头 13.92-16.20s：硬切ECHO在巨型斜长槽边缘的侧面中近景，她左手扶壁、右手伸向浮动光片，身体向孔外探出。摄影机沿她行进方向由左向右贴壁跟拍，近处粗颗粒银蓝金属迅速划过，远处青紫光壁缓慢移动，展现高视差。她取得橙角光片后转肩，下一镜保持动作连续。面孔、扎染袖口、戒指与手指数量稳定。绑定图4、9、14。
第9个镜头 16.20-19.68s：切正面略低角度，ECHO从斜长槽爬出半身，孔边橙角光片沿槽口折线展开。摄影机先0.7秒小幅近推，随即反向加速后拉，人物由半身近景缩成微小个体，三排交错斜槽与主机阶梯外壁依次显现。摄影机始终沿同一轴线退出，槽阵不随机增殖，人物保持在同一槽中，蓝紫光片转化为一道细小真实状态光。保持原片由人到孔阵的尺度揭示，而不是无意义长时间远景。绑定图4、9、2、14。
第10个镜头 19.68-20.32s：硬切真实尺寸PRISM CORE背部斜槽微距，延续上一镜槽口角度与光缝的位置，使宏大的梦境突然变为日常主机的一小处散热结构。前窄后宽梯形、斜20度长槽的圆角边缘清晰；ECHO仅以极微小身影存在于同一个槽内，不让她变成巨大的现实人物。镜头短促横移3厘米，冷蓝材质上掠过暖色桌面反光。绑定图2、9、4。
第11个镜头 20.32-21.12s：第二刀扩大景别，主机后背与接口在前景，NIA在背景虚焦处专注剪辑。摄影机低位向右滑，线缆弧线扫过前景；主机接口接线关系正确，不把线缆接到散热槽或穿透壳体。金属阶梯轮廓和斜槽保留同一形态，不能退回原厂圆孔主机。绑定图2、6、12。
第12个镜头 21.12-21.92s：第三刀扩大到青蓝剪辑工作室中广景，显示器背部、主机、书架、植物与NIA形成完整桌面空间。短弧移由背部偏左来到侧面，显示器叉形支架露出，暖色木桌反射沿机壳滑动，连接上一镜线缆动势。三刀总长2.24秒，分别建立孔槽、设备、使用环境的尺度，不乱塞第四个无关空间。绑定图1、2、6、12。
第13个镜头 21.92-23.00s：硬切NIA侧脸近景，她听到一拍脆亮的音乐，视线转向屏幕，手腕轻抬。镜头随视线由左向右快速横摇，发束、金色圈耳环、屏边与植物发生明显前后景擦过；落幅到屏幕左侧时结束，下一镜继续同向推进。她是剪辑师不是探索者，不能戴ECHO项链或穿扎染服。绑定图6、12、1。
第14个镜头 23.00-25.00s：接上横摇的屏幕斜侧中近景，屏内条纹舞者在青蓝背景中作一次有力度的上举转身，下方原创简洁剪辑时间轴与波形同步滚动。镜头沿屏边向右前方压近，屏幕反射随角度变化但舞者脸和条纹服装保持图8身份。新增的蓝紫光片在波形上方折出一道弧，不出现原厂软件Logo、“6 speakers”或假性能数据；画面只用短词SOUND作为创意章节字，不把设定图色卡搬进成片。绑定图1、8、12、14。
第15个镜头 25.00-26.64s：硬切ECHO盘坐在巨大斜槽中，低位中景完整看见棕色阔裤、白鞋和紫黑袜。短暂留住呼吸，她把橙角光片放在膝前，随着第一次低频脉冲轻轻抬眼；镜头缓慢向前推0.3米，银蓝孔壁与暖色边光包围她，但前脸曝光清晰。这个停顿给随后快切提供反差，不做梦幻长慢镜。绑定图4、9、14。
第16个镜头 26.64-27.36s：硬切原创音频界面微距，光标沿同一条蓝紫波形抬起一个峰值，曲线圆滑精确、短词SOUND清晰，不能出现乱码、原厂界面或不明数字参数。摄影机极短推近，蓝紫峰值前端出现橙色折角，其运动方向保持向右上。绑定图14。
第17个镜头 27.36-27.76s：新增0.4秒短镜头，切波形峰值右侧的抽象电平柱，三条浅蓝柱按照一拍依次上升；摄影机略向右滑，金属屏框只占边缘。这里不将所有电平推红、不暗示失真或真实性能，界面只是原创创意图形。绑定图14、1。
第18个镜头 27.76-28.16s：新增0.4秒因果镜头，切回ECHO手边橙角光片的微距，片面沿折线振起，紫黑袜边缘与金属细纹提供真实尺度。摄影机贴光片短促上抬，光片产生清晰波纹而非碎裂爆炸，以同向运动接到人物离地。绑定图4、9、14。
第19个镜头 28.16-29.16s：切斜孔墙前中广景，ECHO从盘坐位置轻盈浮起，先伸展双手再松开膝部；蓝紫声波光片像柔软阶梯从墙面向外展开，橙折角沿阶梯前缘传播。摄影机从左下方短弧绕向右侧，固定斜槽结构形成明显视差；不是静态人物剪影贴背景，身体有重心和惯性。绑定图4、9、14。
第20个镜头 29.16-29.64s：新增0.48秒脚部特写，白鞋鞋尖从斜槽边缘离开两厘米，紫黑纹袜与棕色灯芯绒裤脚向上轻摆。镜头低位跟随离地的垂直方向，鞋形不变、袜子不是另一双紫色鞋、脚不穿透孔壁。落幅保持锐利。绑定图4、9。
第21个镜头 29.64-30.12s：新增0.48秒肩部与发丝特写，ECHO的黑色微卷发从颈侧抬起，银色耳环与吊坠缓慢转动，蓝紫光片擦过眼前。镜头略向右横移，前景发丝与后景金属有真实分层；脸仍是图4，不复制原片演员。绑定图4、9、14。
第22个镜头 30.12-31.44s：回到漂浮中全景，接上右移方向，摄影机沿斜槽轻微滚转约12度并前移，ECHO在声波折片间一次顺势旋身，伸手抓住橙色折角。光片像门一样折开，远处暖铜腔室亮起；无夸张360度翻转、无忽然跳到另一套衣服，漂浮动作在快切后仍连续。绑定图4、9、10、14。
第23个镜头 31.44-32.24s：硬切暖铜与冷蓝交错的原创声场腔室全景，前景是弧形金属网、左侧折返铜带线圈、右侧斜切声学翅片，中央上下错位椭圆振膜以很小幅度轻颤。ECHO被光片带入，在画面下方失去支撑；摄影机从低位沿地面快速前推，铜线圈逐渐占满画左。该空间是新片概念推演，不把原片风机直接当已知扬声器结构，也不恢复原圆孔网格。绑定图10、4、1、14。
第24个镜头 32.24-32.72s：新增0.48秒铜带线圈与半透明振膜微距，琥珀光沿铜纹横扫，蓝紫声波折片的边缘与线圈方向同步，镜头沿铜带快速侧滑。材料有真实细微加工痕和清晰高光，不是粗糙CG圆环或砂粒喷发。绑定图10、14。
第25个镜头 32.72-33.12s：新增0.4秒手部动作特写，ECHO戴金银戒指的右手伸向橙色折角，指尖掠过但未抓住，衣袖因惯性翻起。镜头短促跟手上移，保留手背纹理、正确五指与金属反射，动作落在上一镜声波脉冲上。绑定图4、10、14。
第26个镜头 33.12-34.00s：切主角中近景，ECHO身体轻微下坠，画面沿她肩部逆时针回正，暖铜上光掠过脸，透明折片从前景遮住镜头。最后0.12秒用同色片面遮挡匹配到白桌纸张，不使用白闪遮掩不连续，也不把人物摔落拍成伤害情景。她的右手向下寻找支撑，动作与梦醒手背位置相接。绑定图4、10、14、13的纸张材质。
第27个镜头 34.00-34.92s：硬切真实白色工作室的面部极近景，ECHO头枕右手，眼睛缓缓睁开、眉梢因灵感轻抬。刚才橙折角的暖光变成窗边柔和日光；摄影机仅短促推近并向上微移，让她抬头动作完整。银饰、戒指、扎染衣袖与梦境保持同一套，皮肤清晰，不以突然换脸制造梦醒。绑定图4、13。
第28个镜头 34.92-36.48s：硬切白色鞋履设计工作室中景，ECHO从伏桌姿势坐直，摄影机从她左侧斜向屏幕快速滑移，纸张、杯子、叉形支架与阶梯主机先后掠过前景。明亮菱形微孔隔断替代原圆孔墙，桌面物件有固定位置，屏上深蓝原创模型界面逐渐亮起。她捏起桌上的一片透明模型材料，材料折角正是梦中的橙色。绑定图4、13、1、2、14。
第29个镜头 36.48-38.20s：新增创作细节短镜组中的主体镜头，切屏内原创鞋模型近景，摄影机沿屏面小弧绕行，ECHO的手在前景焦外点击一次；鞋桥折线镂空与轻薄悬浮中底从线框变为银白实体，橙角蓝紫片作为配色样片在侧边旋转。鞋款不复刻原厂运动鞋，也不每帧变成不同款；2D草图、参数线和实体变换都属于同一原创概念鞋。短词CREATE可在深蓝界面上出现，不用Dream machine。绑定图14、1、13、4。
第30个镜头 38.20-39.64s：切ECHO侧面中近景，先看她眼中的屏幕倒影，再小幅向右拉出桌面空间。她把透明材料放在草图上，露出克制自信的微笑，纸张上的折线与屏幕模型轮廓完成一次形状匹配；色彩明亮自然，不用缓慢煽情大特写。下一镜的产品展示由同方向的屏幕边框擦过完成视觉接力。绑定图4、13、1、2、14。
第31个镜头 39.64-42.40s：硬切纯净明亮的独立产品组合全景，PRISM VIEW居中偏左、PRISM CORE居中偏右，两个设备彼此分离并有真实接地阴影。背景是极浅蓝紫无缝渐层，摄影机从略偏侧角用2秒短弧绕正，再向后退半米，叉形双分支支架、六边形底座、梯形阶梯机壳、斜槽散热与小幅HAPPY WAN刻字全部清楚。屏幕只显示原创轻盈蓝紫棱片与橙折角，不采用原片彩色环带商业壁纸；产品几何全程稳定，不让主机和支架相互融化。最后0.36秒一片深墨蓝光面从左向右平稳遮满画面，为片尾纯字版提供干净切换。绑定图1、2、14、15的字标。
第32个镜头 42.40-45.00s：独立静态品牌字版，直接以图15作为唯一全幅视觉，背景深墨蓝#101828；中央略高的白色大写HAPPY WAN完整清晰，下面留出充足间距，准确一行显示MAKE ROOM FOR WONDER.，浅银蓝#B7C8D8。不能再叠产品、人物、鞋款、光片、界面、色卡、尺寸或其他字。两行字从42.40秒开始同时完整存在并持续到45.00秒，文字不得逐字重绘、抖动、扭曲、散开或漂移，画面不摇不推，留白充足，不以黑尾缩短阅读时间。图15的logo行与slogan行保持固定关系，最后一拍音乐自然收束。
声音与节奏提示词
配乐为全新原创的高级律动电子氛围，清晰短促低频、轻盈打击、温暖合成器和细腻空间延迟，不沿用原广告音乐，不用持续轰鸣遮住切镜节奏。开场金属孔壁擦过与空气移动建立微缩尺度，工作室段让电子律动逐步增强，相机微距用一声透亮音色连接镀膜闪光，19.68、20.32、21.12秒三级尺度快切落在三次明确鼓点上。26.64-28.16秒波形快切与三个短脉冲同步，29.16-30.12秒脚与发丝两刀以高频切分回应，31.44-34.00秒声场由温暖低频向轻盈空响递进，34.00秒梦醒瞬间做短暂减法，34.92秒开始恢复清晰节拍，39.64秒产品揭示给出宽阔但不厚重的和声。42.40秒片尾给一个干净品牌落点并保留2.6秒呼吸空间，不新增口播、不念未经验证的参数，不用原轨增益冒充新配乐。文本只定义音画创作要求，不表示已生成或已听审音轨。
图像稳定与文字约束
主要主体必须高清锐利，所有显示器、主机、相机、人物脸、四肢、衣服纹理、鞋袜、耳环与戒指全程一致。快速运镜不等于主体永久模糊；不得产生多手指、浮空键鼠、错接线缆、突然长出新产品部件或变换型号。视频字幕只允许前段小幅HAPPY WAN和创意章节短词SOUND、CREATE，均与镜头固定且清晰；不出现原厂型号、原演员照片、第三方标志和可识别商业软件UI。概念尺寸及色号留在设定图说明区，不进成片。片尾HAPPY WAN与MAKE ROOM FOR WONDER.必须准确同时呈现。保留原片高审美节奏是创作方向，不等于保留其所有产品几何或商业作品；已主动替换品牌、身份、产品结构、屏幕内容与空间布局，但不作法律上的版权风险完全消除承诺。
图片序号与双侧Caption
图片1｜非AI-电商广告-case2-参考图1.png｜HAPPY WAN PRISM VIEW显示器
图片侧Caption：银蓝色薄型横屏显示器，微斜切四角、圆角八边形相机窗、叉形双分支支架、六边形底座、背部弧形狭长开口；同一对象正背左右四视图、金属细节、色卡及概念尺寸，白底无人物。概念整机652×468×190mm，面板652×383×19mm，#C5CFDC/#17202D/#A2A5FF。
目标侧Caption：0.00-3.44秒出现在孔外暖色工作室；4.56-13.92秒作为创作者桌面产品并承接材质与相机微距；21.12-25.00秒进入青蓝剪辑工作室；27.36-27.76秒仅出现金属屏框边缘；31.44-32.24秒仅以其父产品声学部件关系约束原创声场，不展示整台显示器；34.92-39.64秒出现在白色设计桌；39.64-42.40秒以完整原创显示器揭示。保持同一叉形支架、六边形底座、八边形相机窗，不能成为原厂显示器。
图片2｜非AI-电商广告-case2-参考图2.png｜HAPPY WAN PRISM CORE主机
图片侧Caption：银蓝前窄后宽圆角梯形主机，两层错位阶梯壳、三排斜20度长槽、前置暗蓝状态光缝与接口；正背左右四视图、俯视小图与接口散热细节。218×174×86mm为原创概念尺寸，色彩#C5CFDC/#25344C/#A2A5FF。
目标侧Caption：0.00-3.44秒和4.56-7.60秒在暖色桌面出现；16.20-21.92秒由巨型斜槽空间转换为真实主机并完成三级尺度快切；34.92-36.48秒及38.20-39.64秒在白色工作室桌面，36.48-38.20秒为屏内鞋模近景，不要求主机出镜；39.64-42.40秒与显示器同台。斜槽是散热结构，不能误认为扬声器孔，不恢复原厂圆角方盒与圆孔阵列。
图片3｜非AI-电商广告-case2-参考图3.png｜光学相机部件
图片侧Caption：PRISM VIEW上边框的圆角八边形黑曜石窗与中央圆形镜片、银蓝外框及两侧小状态点，同一模块四视图、蓝绿镀膜、安装位置与原创透镜剖面。24×14×7.5mm为概念尺寸，#17202D/#C5CFDC/#56BFCF。
目标侧Caption：9.92-10.40秒极速推近落到上边框相机窗；10.40-13.92秒镜片微距、焦点迁移和光轴弧移。仅绑定图1的相机部件，八边形外窗与中央圆镜片区分清楚，不能出现12MP等原厂参数。
图片4｜非AI-电商广告-case2-参考图4.png｜ECHO探索者与鞋履设计师
图片侧Caption：同一虚构成年女性，肩长黑色微卷发、炭灰奶油扎染卫衣、黑色高领内搭、咖棕灯芯绒阔裤、白鞋与紫黑图案袜、银饰和少量金银戒指。完整正背左右全身视图，附服装、灯芯绒、鞋袜和配饰细节；#29323C/#D5CBB8/#65584B/#A788C4。
目标侧Caption：0.00-4.56秒为扶孔与反打观察；13.92-20.32秒侧探、爬出并在主机槽中保持微缩比例；25.00-26.64秒盘坐；27.76-34.00秒光片、离地、发丝与声场失重；34.00-39.64秒在现实白色工作室梦醒并设计鞋款。所有时段是同一人、同一衣服和饰品，仅尺度和光影变化。
图片5｜非AI-电商广告-case2-参考图5.png｜MILO红帽影像创作者
图片侧Caption：虚构成年男性，砖红棒球帽、短深棕发、深棕高领针织、深炭灰长裤和无标鞋，统一人物四视图与帽檐、帽扣、针织袖口细节；#A44939/#493B32/#32343A。原片未完整露出的裤鞋为原创补全。
目标侧Caption：0.00-3.44秒在孔道外木桌后出现；4.56-7.60秒为暖色影像工作室坐姿创作者，背侧中广景推入。不能用图7屏幕艺人替换他的脸，不能穿ECHO扎染服，不改变砖红帽与深棕高领。
图片6｜非AI-电商广告-case2-参考图6.png｜NIA剪辑师
图片侧Caption：虚构成年女性，深棕肤色、肩长自然锁发、黑色宽松连帽衫、深蓝灰裤、金色小圈耳环及几何手镯，人物四视图与衣料、发束和饰品细节；#171B22/#313D48/#C6A366。裤鞋属于原创补全。
目标侧Caption：20.32-21.92秒在青蓝工作室主机后的背景与完整桌面空间出现；21.92-23.00秒侧脸转看屏幕并触发横摇。她是现实剪辑师，不是ECHO，也不是屏幕长辫条纹舞者。
图片7｜非AI-电商广告-case2-参考图7.png｜原创屏幕肖像艺人
图片侧Caption：虚构成年肖像艺人，原创黑色蓬松后梳发、乳白衬衫、几何花瓣发饰与青绿橙色纸折蝶；人物四视图、肩部肖像和配饰细节。纸折蝶停在肩头，不复刻原片蝴蝶覆盖眼睛的商业照片；#EEE5D6/#D6B39C/#8CD3A0/#E89D65。
目标侧Caption：4.56-7.60秒出现在MILO工作室屏幕素材中；7.60-8.44秒取屏内肩部纸折蝶与白衬衫细节。只有屏内原创照片，不到现实工作室当作另一位主角，人物身份与图14相应摄影素材一致。
图片8｜非AI-电商广告-case2-参考图8.png｜原创条纹舞者
图片侧Caption：虚构成年女性舞者，深棕肤色、及腰细辫、红砖奶油浅黄宽条纹长袖短上衣、高腰暗蓝舞裤、奶油色无标鞋，同一身份四视图、动势小图与条纹发辫细节；#C96B5D/#F2DFBC/#D9B06E/#283A4D。下装为原创补全。
目标侧Caption：23.00-25.00秒仅在显示器青蓝视频素材里作上举转身，剪辑时间轴与动作同步。不可与黑色连帽衫的NIA合并，不在微缩梦境或白色设计桌前出现。
图片9｜非AI-电商广告-case2-参考图9.png｜巨型斜槽探索空间
图片侧Caption：无人物的微缩巨物场景，三排错位斜向圆角长槽、厚孔壁和银蓝曲面通道，正背左右四个空间角度，金属细颗粒、倒角、深度与蓝紫暖橙光细节；#A4BCCB/#1C2D48/#8F80CA/#DFA05D。尺度1:80为超现实概念设定，与图2散热长槽一致，不是实物内部测量。
目标侧Caption：0.00-4.56秒开场巨物穿槽与反打；10.40-13.92秒只在相机倒影里隐约连接；13.92-20.32秒侧探、爬出、孔阵后拉及主机尺度匹配；25.00-26.64秒静听；27.76-31.44秒声波光片与主角漂浮。人物由图4单独加入，场景图片本身不带任何人。
图片10｜非AI-电商广告-case2-参考图10.png｜原创声场腔室
图片侧Caption：无人物的微缩声场概念腔室，错位椭圆长振膜、左侧折返铜带、右侧斜切声学翅片及前景弧形金属网，四个空间角度与铜纹、振膜、织网、冷蓝暖金灯光细节；#9E623E/#A4BCCB/#283A56/#A5B5FF/#E9B16A。是显示器声场的原创可视化，不声称原片风机结构已确认为扬声器。
目标侧Caption：30.12-31.44秒通过折片门在远处预示；31.44-34.00秒声场全景、铜带微距、手部失去支撑与梦醒遮挡。统一空间结构不生成随机圆筒，ECHO由图4独立加入，所有角色尺度保持微缩。
图片11｜非AI-电商广告-case2-参考图11.png｜暖色影像工作室
图片侧Caption：无人蜂蜜木桌工作室，错位短搁板、棱形磨砂窗、陶瓷浅碟台灯、植物与原创几何作品墙，四个空间视图及木纹灯光细节。桌面显示器与主机绑定图1、2，#B38856/#364D59/#E9BE7F/#AD78AC；6.0×4.5×2.8m为原创布景尺寸。
目标侧Caption：0.00-3.44秒出现在孔道另一侧；4.56-7.60秒建立创作桌面，8.44-9.92秒承接产品材质视差；7.60-8.44秒仅为屏内肖像，不展示工作室。按原片暖光与紫窗光关系重构，但物件布局原创，人物MILO由图5加入，不把原片完整帧当背景。
图片12｜非AI-电商广告-case2-参考图12.png｜青蓝剪辑工作室
图片侧Caption：无人冷青工作室，不同高度书格、窄木桌、蓝磨砂玻璃隔墙、折角灯、植物、有序真实线缆与原创抽象海报，四个空间视图及墙木材、线缆、键盘细节；#264B59/#486B70/#B48D61/#769096。桌面设备统一图1、2，5.5×4.0×2.8m为概念尺寸。
目标侧Caption：20.32-21.92秒通过尺度快切的后两刀建立设备后背与工作室空间；21.92-25.00秒侧脸横摇与剪辑屏幕。NIA从图6加入、屏幕舞者从图8加入，场景本身无人，接口线缆关系不得漂移。
图片13｜非AI-电商广告-case2-参考图13.png｜白色鞋履设计工作室
图片侧Caption：无人明亮白色L形桌工作室、菱形微孔银白隔断、磨砂上悬窗、浅灰软木板、无标杯子键鼠、原创鞋稿与纸卡，四个空间视图及桌面、金属、纸张和鞋线稿细节；#F3F2EF/#C9CED3/#304254/#D6C1A0。设备统一图1、2，6.2×4.8×3.0m为概念尺寸。
目标侧Caption：33.12-34.00秒只借纸张色彩做遮挡匹配；34.00-39.64秒梦醒面部、坐直侧向滑移、屏内鞋模及完成设计。ECHO由图4加入，与梦境为同一身份。白桌、设备、杯子和纸张的位置固定，鞋型来自图14。
图片14｜非AI-电商广告-case2-参考图14.png｜原创屏幕图形与创意素材
图片侧Caption：浅蓝紫半透明棱片与橙色折角、深蓝原创剪辑波形、同一原创无标概念鞋模型、图7艺人的原创纸折蝶肖像及图8舞者的青蓝摄影素材，少量清晰短词COLOR/MOTION/SOUND；#BCC9FF/#B5E1EF/#9C85D3/#F59E6D/#223549。鞋长280mm为原创概念，不复制原片壁纸、界面与商业鞋型。
目标侧Caption：0.00-4.56秒光片及瞳孔倒影作为视觉线索；4.56-8.44秒肖像与纸折蝶屏幕内容；9.92-13.92秒相机镀膜倒影；13.92-19.68秒橙角光片引导攀行和尺度转场；23.00-25.00秒舞者及剪辑画面；25.00-29.16秒及29.64-34.00秒光片、波形和声场联动，29.16-29.64秒只拍鞋袜离地，不绑定屏幕图形；34.92-39.64秒灵感转成鞋模型；39.64-42.40秒显示器屏幕使用原创棱片。只取板中的对应元素，不把整张多分区设定板贴进视频。
图片15｜非AI-电商广告-case2-参考图15.png｜正式品牌片尾
图片侧Caption：深墨蓝#101828全幅背景，上方居中白色#F7F9FC大写HAPPY WAN，下方充足留白后一行浅银蓝#B7C8D8的MAKE ROOM FOR WONDER.；只有这两行正式文字，不包含人物、产品、色卡、尺寸或其他说明。
目标侧Caption：5.20-6.60秒仅提取HAPPY WAN准确字标作为工作室画面小标题；39.64-42.40秒只绑定产品上的同一品牌拼写；42.40-45.00秒使用整张字版作为唯一全幅静态画面，HAPPY WAN与MAKE ROOM FOR WONDER.同时完整显示2.60秒，不漂移、不变形、不叠加产品或人。
原片逐帧拉片依据与创意改写对照
原视频文件：Apple创意广告巨物小人_Apple创意广告巨物小人_通过探索的方式讲述产品功能_小红书科技AMA.mov。视频轨约43.016667秒，1280×720，标称23.976fps；已顺序解码1032帧，逐帧记录PTS及画面差分，结合全片0.5秒采样和关键局部画面分析。下面是真实硬切与镜头动势区间，不把快速甩镜造成的连续高差分误判为很多刀。0秒对应源视频首个解码画面；帧号从0开始。原片无法确认的部件类型、尺寸、人物下装和背面，均只作原创推演，不虚构为观测结果。
原片PTS 0.000000-3.457089，帧0-82：巨型圆孔阵列中的扎染探索者，连续向中央孔道推进，看见木桌与红帽创作者。对应新视频0.00-3.44，保留完整穿孔推进动势；圆孔阵改为主机斜槽，增加橙角蓝紫片的贯穿线索。
原片PTS 3.457089-4.541500，帧83-108：孔内面部反打近景，红蓝光变化。对应新视频3.44-4.56，保留反打景别与动作，换为统一虚构ECHO。
原片PTS 4.541500-13.884167，帧109-332：红帽创作者后侧工作室，向显示器靠近；原厂产品与参数字幕依次出现；约10秒极速推近变景到相机微距。对应新视频4.56-13.92，在同段加入7.60-9.92的纸折蝶与产品材质切镜，保留9.92-10.40的极速推近和相机落幅；原片摄像头不是已展示的完整视频通话追踪故事。
原片PTS 13.884167-16.178122，帧333-387：探索者侧面扶孔向外探身，侧向跟随。对应新视频13.92-16.20，保留侧面中近景、贴壁方向和高视差，增加取橙角光片的动作。
原片PTS 16.178122-19.681622，帧388-471：正面孔内人物爬出，后半加速后拉揭示大面积圆孔阵。对应新视频16.20-19.68，保留前景人物到巨物阵列的后拉，并将结构绑定原创斜槽主机。
原片PTS 19.681622-20.265544，帧472-485：真实机壳圆孔微距，主角仍极微小存在。对应新视频19.68-20.32，保持硬切尺度匹配，改为三排斜长槽。
原片PTS 20.265544-21.058000，帧486-504：主机后背、接口前景及另一创作者背景。对应新视频20.32-21.12，保持产品前景、人物背景与线缆关系。
原片PTS 21.058000-21.892167，帧505-524：显示器背面、主机、线缆、创作者完整桌面。对应新视频21.12-21.92，保持三级尺度快切，不加无关切换。
原片PTS 21.892167-24.978589，帧525-598：剪辑师侧脸，快速横移至播放舞者和时间轴的屏幕，原片出现6 speakers文字。对应新视频21.92-25.00，保留向右横移后落屏，删除原厂性能宣传，舞者和界面原创。
原片PTS 24.978589-26.646922，帧599-638：探索者在圆孔内盘坐仰头，镜头基本固定。对应新视频25.00-26.64，保留完整静听姿态和衣服鞋袜细节，空间改为斜槽，随后进入短刀组。
原片PTS 26.646922-28.106711，帧639-673：EQ界面特写，曲线抬升与电平上升。对应新视频26.64-28.16，分成波形、抽象电平和人物手边光片三刀；人物光片反应是新增创作，不能冒充原片镜头。
原片PTS 28.106711-31.443378，帧674-753：探索者在斜向孔墙前漂浮，原片Spatial Audio文字。对应新视频28.16-31.44，保留中广景漂浮并加入29.16-30.12脚部和发丝短刀，原片未完整提供这些独立特写，属于新增创作。
原片PTS 31.443378-33.987589，帧754-814：巨大环形机械结构与探索者失衡，冷蓝暖金光。对应新视频31.44-34.00，保留光色、失衡动作及梦醒前递进，机械空间重新推演为原创声场腔室，新增铜带和手部短刀，不将原片结构未经证实地认作扬声器。
原片PTS 33.987589-34.905167，帧815-836：主角头枕手背梦醒近景。对应新视频34.00-34.92，保留景别、手背动作和自然表情转折，人物用图4统一身份。
原片PTS 34.905167-39.618211，帧837-949：白桌鞋款设计工作室中景、屏内模型变化和Dream machine字幕。对应新视频34.92-39.64，保持梦醒后创作的节奏，但重新设计空间、界面与无标鞋型，加入36.48-38.20的原创模型近景。
原片PTS 39.618211-42.662922，帧950-1022：显示器与主机正面整机组合揭示，背景渐亮，镜头后退。对应新视频39.64-42.40，保持整机组合揭示与后退，加入短弧绕正，使用原创产品和屏幕图形。
原片PTS 42.662922-43.016667，帧1023-1031：纯黑尾。对应新视频42.40-45.00，不沿用黑尾，改为HAPPY WAN与MAKE ROOM FOR WONDER.独立静态字版，确保收尾可读。
```

<a id="accordion-示例2提示词-高精度白模参考"></a>

示例2提示词：高精度白模参考

<a id="code-block-16"></a>

```text
参考@Video1 这个白模视频的人物动作、运动轨迹、运镜、切镜、空间关系、音轨等时序信息。
人物1参考@Image2 对应白模视频中的白色人体
人物2参考@Image3 对应白模视频中的蓝色人体
场景参考@Image1
```

<a id="accordion-示例3提示词-构图-布局参考"></a>

示例3提示词：构图/布局参考

<a id="code-block-17"></a>

```text
生成一段 15 秒、16:9 横屏、24fps 的非写实彩色动画短片《断桥遇龙》。
【参考图使用规则】
在其中三个镜头使用参考图控制布局：
第1镜画面构图参考@Image1。
第2镜画面构图参考@Image2。
第3镜画面构图参考@Image3。
```

以下代码使用表中的「构图/布局参考」示例素材，设置 720P、16:9 宽高比和 15 秒时长。

<a id="sec-tabs-4"></a>

<a id="python-sdk-3"></a>

<a id="python-sdk-3-h4"></a>

#### Python SDK

> **重要**
>
> 运行以下代码前，请先安装 DashScope Python SDK **2.1.5**（Python 3.9 及以上）。安装方法请参见[安装 SDK](../../../../model-api-reference/preparations/install-sdk.md)。

<a id="code-block-18"></a>

```python
import os
import dashscope

with dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",  # 请将{WorkspaceId}替换为实际业务空间 ID
    region="cn-beijing",
) as client:
    job = client.videos.generate(
        model="happywan",
        prompt=(
            "生成一段 15 秒、16:9 横屏、24fps 的非写实彩色动画短片《断桥遇龙》。\n"
            "【参考图使用规则】\n"
            "在其中三个镜头使用参考图控制布局：\n"
            "第1镜画面构图参考@Image1。\n"
            "第2镜画面构图参考@Image2。\n"
            "第3镜画面构图参考@Image3。"
        ),
        media=[
            {"type": "reference_image", "url": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f97ee.webp"},
            {"type": "reference_image", "url": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f97ed.webp"},
            {"type": "reference_image", "url": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f97ec.webp"},
        ],
        resolution="720P",
        ratio="16:9",
        duration=15,
        parameters={"reference_task_type": "reference", "audio": True},
    )
    print("video_url:" if job.succeeded else "output:", job.video_url if job.succeeded else job.output)
```

<a id="java-sdk-3"></a>

<a id="java-sdk-3-h4"></a>

#### Java SDK

> **重要**
>
> 运行以下代码前，请先安装 DashScope Java SDK **3.0.0**（Java 8 及以上）。安装方法请参见[安装 SDK](../../../../model-api-reference/preparations/install-sdk.md)。

<a id="code-block-19"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.jobs.Job;
import com.alibaba.dashscope.types.videos.VideoGenerateParams;
import java.util.Arrays;
import java.util.HashMap;
import java.util.Map;

public class Main {
    public static void main(String[] args) {
        Map<String, Object> layout1 = new HashMap<>();
        layout1.put("type", "reference_image");
        layout1.put("url", "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f97ee.webp");
        Map<String, Object> layout2 = new HashMap<>();
        layout2.put("type", "reference_image");
        layout2.put("url", "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f97ed.webp");
        Map<String, Object> layout3 = new HashMap<>();
        layout3.put("type", "reference_image");
        layout3.put("url", "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f97ec.webp");
        Map<String, Object> parameters = new HashMap<>();
        parameters.put("reference_task_type", "reference");
        parameters.put("audio", true);

        try (DashScopeClient client = DashScopeClient.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .workspace("{WorkspaceId}")  // 请将{WorkspaceId}替换为实际业务空间 ID
                .region("cn-beijing")
                .build()) {
            Job job = client.videos().generate(VideoGenerateParams.builder()
                    .model("happywan")
                    .prompt("生成一段 15 秒、16:9 横屏、24fps 的非写实彩色动画短片《断桥遇龙》。\n"
                            + "【参考图使用规则】\n"
                            + "在其中三个镜头使用参考图控制布局：\n"
                            + "第1镜画面构图参考@Image1。\n"
                            + "第2镜画面构图参考@Image2。\n"
                            + "第3镜画面构图参考@Image3。")
                    .media(Arrays.asList(layout1, layout2, layout3))
                    .resolution("720P").ratio("16:9").duration(15)
                    .parameters(parameters).build());
            System.out.println(job.isSucceeded() ? job.getVideoUrl() : job.getOutput());
        }
    }
}
```

<a id="curl-3"></a>

<a id="curl-3-h4"></a>

#### curl

**步骤1：创建任务获取任务 ID**

<a id="code-block-20"></a>

```bash
# 请将{WorkspaceId}替换为实际业务空间 ID
curl --request POST \
  "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-Async: enable" \
  -d '{
    "model": "happywan",
    "input": {
      "prompt": "生成一段 15 秒、16:9 横屏、24fps 的非写实彩色动画短片《断桥遇龙》。\n【参考图使用规则】\n在其中三个镜头使用参考图控制布局：\n第1镜画面构图参考@Image1。\n第2镜画面构图参考@Image2。\n第3镜画面构图参考@Image3。",
      "media": [
        {"type": "reference_image", "url": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f97ee.webp"},
        {"type": "reference_image", "url": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f97ed.webp"},
        {"type": "reference_image", "url": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f97ec.webp"}
      ]
    },
    "parameters": {
      "reference_task_type": "reference",
      "resolution": "720P",
      "ratio": "16:9",
      "duration": 15,
      "audio": true
    }
  }'
```

**步骤2：根据任务 ID 获取结果**

将 `{task_id}` 替换为创建任务响应中的 `output.task_id`。任务成功后，从 `output.video_url` 获取结果视频。

<a id="code-block-21"></a>

```bash
curl --request GET \
  "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="accordion-组合参考-增加视频或音频"></a>

组合参考：增加视频或音频

复用上方完整示例的客户端配置、模型与结果处理，将 `media` 替换为下方数组，并在提示词中明确每份素材的用途：

<a id="code-block-22"></a>

```json
[
  {"type": "reference_image", "url": "YOUR_IMAGE_URL"},
  {"type": "reference_video", "url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260129/qigswt/wan-r2v-role2.mp4"},
  {"type": "reference_audio", "url": "YOUR_AUDIO_URL"}
]
```

对应提示词可写为“角色外观参考@图1，动作和运镜参考@视频1，声音风格参考@音频1”，或使用英文编号写为“角色外观参考@Image1，动作和运镜参考@Video1，声音风格参考@Audio1”。请将占位符替换为符合输入限制的真实媒体 URL；网页、文档附件入口和本地文件路径不是媒体 URL。

<a id="视频编辑"></a>

<a id="hwg_edit"></a>

### 视频编辑

通过自然语言指令修改输入视频的主体、场景、画风或局部时间段，并在提示词中说明需要保持不变的内容。

-   **主体与场景编辑**：增加、删除或替换视频中的元素。
-   **风格与声音编辑**：修改画风、光线或对白等内容。
-   **参考编辑**：结合参考图片或音频，描述期望的修改效果。

**参数配置**：至少传入一个 `reference_video`；`reference_task_type=edit`，`ratio=adaptive`，`duration=-1`；`resolution` 为 `480P`/`720P`/`1080P`（默认）或 `4K`（仅 Prime 版支持）。提示词需明确编辑对象和要保持的内容。

| 示例 | 输入素材 | 输出视频 |
| --- | --- | --- |
| 稳定参考编辑 | 原视频：五名舞者的完整表演。<br><br>参考图：五只动物的外形与服装设定。<br><br>![五只动物角色设定图](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f97ab.webp) | 按参考图替换五名舞者，保留原片表演与声音 |
| 镜头编辑 | 原视频：多镜头实拍素材。 | 分时段替换原视频的运镜 |

<a id="accordion-示例1提示词-稳定参考编辑-按参考图替换五名舞者"></a>

示例1提示词：稳定参考编辑（按参考图替换五名舞者）

<a id="code-block-23"></a>

```text
对〈视频1〉进行五名舞者的全身角色替换。〈视频1〉提供整段表演、动作、队形、机位、剪辑和声音。〈图片1〉提供五只动物的外形与服装。输出与原片等长、同画幅。第一帧直接承接原片正在发生的动作。
【开场认人】
以观众看向画面的左右为准。在开场第一次看清五人时，从画面最左到最右逐人绑定。如果最初只有中央男领舞被追光照亮，先绑定白天鹅，两翼亮起时再认齐四只蛤蟆。
最左｜棕色齐刘海短发、穿黑红金大裙摆的女舞者 → 图中01 B。宽脸、厚下巴的橄榄绿蛤蟆，穿酒红绣花短外套和草裙。
左二｜金色卷发、穿黑金亮片夹克和黑长裤的女舞者 → 图中02 C。穿黑金夹克和喇叭裤的金色蛤蟆。它自己的右眼青紫浮肿，正面对镜时位于画面左侧，鼻梁贴一小块胶布。
正中｜黑色燕尾服、酒红长裤的男领舞 → 图中03 A。优雅的雌性白天鹅，白羽长颈、橙喙蹼足、香槟金斜襟羽裙、酒红肩花。她从头到尾完整承接这名男舞者的表演。
右二｜黑长直、穿墨绿丝绒长裙的女舞者 → 图中04 D。灰青色窄脸蛤蟆，眼皮半垂，穿墨绿金边马甲和深灰直裤。
最右｜黑色复古短卷发、穿黑红层纱裙的女舞者 → 图中05 E。铜褐色斑点蛤蟆，粉色圆鼓腮，穿黑红层叠短纱裙。
【开场按位置绑定，之后始终跟人】
五个身份各自跟随对应舞者的身体轨迹。两人交叉时，各自穿过；一人暂时挡住另一人时，保留原来的前后遮挡；镜头切近、切远、环绕或换场后，沿同一位舞者的动作接回。例如金发舞者从左二跳到画面最右，右眼青肿的金色蛤蟆就跟到最右。若此时切她的脚部特写，画面里只出现这只蛤蟆的裤脚和双足。青肿与胶布始终长在同一侧，她照原片正常跳舞。
【动作逐帧贴合】
每只动物的骨盆中心、胸肩朝向、视线和承重脚对准原舞者。原片哪条腿吃重、哪只脚擦地、哪一拍下沉回弹、转几圈、何时急停，都照原动作完成。尤其保住五人之间的半拍接力，同一个重拍上，每人仍然跳自己原有的动作。
白天鹅用翼根接原舞者的肩，翼关节接肘腕，翼尖接手势末端，两只蹼足分别踩准原来左右鞋的落点。四只蛤蟆用前肢和指趾完成挥臂、折腕、碰掌与脚步，维持双足直立舞姿。双人互动以接触点为准：原片若是男领舞与金发舞者搭腕，白天鹅翼尖和金色蛤蟆前掌就在同一帧、同一位置相接，按原来的方向带转，到原片松手的那一帧分开。羽尖、草叶和层纱只跟随身体发力产生自然余摆。
【摄影、服装与声音】
原片的背景、光位、推拉、仰俯、环拍、景别、切点和换场节奏全部跟源视频。原镜头里的五个人从头到脚替换完整，地面接触影与倒影同步换成动物轮廓，人物周围露出的空隙补回原场景纹理。动物的明暗、色温、景深和运动模糊融入所在镜头。
五只动物全程穿〈图片1〉里各自的服装。原片发生换装转场时，保留触发转场的那半个动作和原切点，让同一只动物在下一场把后半招跳完。保留原音乐、人声、踩地声及结尾。设定板的编号、分格、色卡和展示站姿均不进入成片。
```

<a id="accordion-示例2提示词-镜头编辑"></a>

示例2提示词：镜头编辑

<a id="code-block-24"></a>

```text
0-2s运镜改为希区柯克推近镜头
3-5s镜头2的运镜从向左摇镜改为向下摇镜加推镜头
8-13s运镜改为环绕镜头
```

以下代码使用表中的「镜头编辑」示例输入视频，设置 720P、`ratio=adaptive` 和 `duration=-1`。这是调用参数示例，具体编辑效果以实际生成结果为准。

<a id="sec-tabs-5"></a>

<a id="python-sdk-4"></a>

<a id="python-sdk-4-h4"></a>

#### Python SDK

> **重要**
>
> 运行以下代码前，请先安装 DashScope Python SDK **2.1.5**（Python 3.9 及以上）。安装方法请参见[安装 SDK](../../../../model-api-reference/preparations/install-sdk.md)。

<a id="code-block-25"></a>

```python
import os
import dashscope

with dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",  # 请将{WorkspaceId}替换为实际业务空间 ID
    region="cn-beijing",
) as client:
    job = client.videos.generate(
        model="happywan",
        prompt=(
            "0-2s运镜改为希区柯克推近镜头\n"
            "3-5s镜头2的运镜从向左摇镜改为向下摇镜加推镜头\n"
            "8-13s运镜改为环绕镜头"
        ),
        media=[{"type": "reference_video", "url": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/videos/6a4b3c2d1e0f9635.mp4"}],
        resolution="720P",
        ratio="adaptive",
        duration=-1,
        parameters={"reference_task_type": "edit", "audio": True},
    )
    print("video_url:" if job.succeeded else "output:", job.video_url if job.succeeded else job.output)
```

<a id="java-sdk-4"></a>

<a id="java-sdk-4-h4"></a>

#### Java SDK

> **重要**
>
> 运行以下代码前，请先安装 DashScope Java SDK **3.0.0**（Java 8 及以上）。安装方法请参见[安装 SDK](../../../../model-api-reference/preparations/install-sdk.md)。

<a id="code-block-26"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.jobs.Job;
import com.alibaba.dashscope.types.videos.VideoGenerateParams;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

public class Main {
    public static void main(String[] args) {
        Map<String, Object> video = new HashMap<>();
        video.put("type", "reference_video");
        video.put("url", "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/videos/6a4b3c2d1e0f9635.mp4");
        Map<String, Object> parameters = new HashMap<>();
        parameters.put("reference_task_type", "edit");
        parameters.put("audio", true);

        try (DashScopeClient client = DashScopeClient.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .workspace("{WorkspaceId}")  // 请将{WorkspaceId}替换为实际业务空间 ID
                .region("cn-beijing")
                .build()) {
            Job job = client.videos().generate(VideoGenerateParams.builder()
                    .model("happywan")
                    .prompt("0-2s运镜改为希区柯克推近镜头\n"
                            + "3-5s镜头2的运镜从向左摇镜改为向下摇镜加推镜头\n"
                            + "8-13s运镜改为环绕镜头")
                    .media(Collections.singletonList(video))
                    .resolution("720P").ratio("adaptive").duration(-1)
                    .parameters(parameters).build());
            System.out.println(job.isSucceeded() ? job.getVideoUrl() : job.getOutput());
        }
    }
}
```

<a id="curl-4"></a>

<a id="curl-4-h4"></a>

#### curl

**步骤1：创建任务获取任务 ID**

<a id="code-block-27"></a>

```bash
# 请将{WorkspaceId}替换为实际业务空间 ID
curl --request POST \
  "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-Async: enable" \
  -d '{
    "model": "happywan",
    "input": {
      "prompt": "0-2s运镜改为希区柯克推近镜头\n3-5s镜头2的运镜从向左摇镜改为向下摇镜加推镜头\n8-13s运镜改为环绕镜头",
      "media": [
        {"type": "reference_video", "url": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/videos/6a4b3c2d1e0f9635.mp4"}
      ]
    },
    "parameters": {
      "reference_task_type": "edit",
      "resolution": "720P",
      "ratio": "adaptive",
      "duration": -1,
      "audio": true
    }
  }'
```

**步骤2：根据任务 ID 获取结果**

将 `{task_id}` 替换为创建任务响应中的 `output.task_id`。任务成功后，从 `output.video_url` 获取结果视频。

<a id="code-block-28"></a>

```bash
curl --request GET \
  "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

编辑输出的时长可能为非整数秒，且可能略短于输入视频，误差约 0.2 秒。

<a id="视频延长"></a>

<a id="hwg_extend"></a>

### 视频延长

传入视频，通过提示词说明延长方向，以及需要延续的动作、场景和声音。

-   **向后延长**：从视频结尾续写后续内容。
-   **向前延长**：补充视频开头之前的内容。
-   **双向延长**：同时补充视频开头与结尾的内容。

**参数配置**：

-   传入 `reference_video`，设置 `reference_task_type=extend`、`ratio=adaptive`；以下示例只传入一段视频，不混入其他类型的素材。
-   `resolution` 为 `480P`/`720P`/`1080P`（默认）或 `4K`（仅 Prime 版支持）；显式设置 `duration` 时，取值为 2–45 秒的整数，默认 `-1` 为智能时长。
-   **单向延长**：输出仅为新增片段，`duration` 指新增片段的时长，输出计费仅针对该片段。需要完整长视频时，需自行将原视频与新增片段拼接。
-   **双向延长**：输出为包含原视频的完整片段，`duration` 指“原视频与延长片段”的总时长，输出计费包含原视频片段。

| 输入提示词 | 输入参考视频 | 输出视频 |
| --- | --- | --- |
| 从@视频1 的结尾向后延长 5 秒，保持人物、场景、动作趋势和镜头运动连贯，声音自然衔接。 | 输入视频：新波普艺术、拼贴与漫画效果、电影级3D动画风格的生成视频。 | 单向延长（向后）的输出：仅包含向后新增的 5 秒片段，不包含原视频。 |

以下代码使用表中的输入视频，设置 720P、自适应宽高比，向后延长 5 秒。更换输入视频时，提示词中的续写内容应与实际结尾相匹配。

<a id="sec-tabs-6"></a>

<a id="python-sdk-5"></a>

<a id="python-sdk-5-h4"></a>

#### Python SDK

> **重要**
>
> 运行以下代码前，请先安装 DashScope Python SDK **2.1.5**（Python 3.9 及以上）。安装方法请参见[安装 SDK](../../../../model-api-reference/preparations/install-sdk.md)。

<a id="code-block-29"></a>

```python
import os
import dashscope

with dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",  # 请将{WorkspaceId}替换为实际业务空间 ID
    region="cn-beijing",
) as client:
    job = client.videos.generate(
        model="happywan",
        prompt="从@视频1 的结尾向后延长 5 秒，保持人物、场景、动作趋势和镜头运动连贯，声音自然衔接。",
        media=[{"type": "reference_video", "url": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/videos/6a4b3c2d1e0f966a.mp4"}],
        resolution="720P",
        ratio="adaptive",
        duration=5,
        parameters={"reference_task_type": "extend", "audio": True},
    )
    print("video_url:" if job.succeeded else "output:", job.video_url if job.succeeded else job.output)
```

<a id="java-sdk-5"></a>

<a id="java-sdk-5-h4"></a>

#### Java SDK

> **重要**
>
> 运行以下代码前，请先安装 DashScope Java SDK **3.0.0**（Java 8 及以上）。安装方法请参见[安装 SDK](../../../../model-api-reference/preparations/install-sdk.md)。

<a id="code-block-30"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.jobs.Job;
import com.alibaba.dashscope.types.videos.VideoGenerateParams;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

public class Main {
    public static void main(String[] args) {
        Map<String, Object> video = new HashMap<>();
        video.put("type", "reference_video");
        video.put("url", "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/videos/6a4b3c2d1e0f966a.mp4");
        Map<String, Object> parameters = new HashMap<>();
        parameters.put("reference_task_type", "extend");
        parameters.put("audio", true);

        try (DashScopeClient client = DashScopeClient.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .workspace("{WorkspaceId}")  // 请将{WorkspaceId}替换为实际业务空间 ID
                .region("cn-beijing")
                .build()) {
            Job job = client.videos().generate(VideoGenerateParams.builder()
                    .model("happywan")
                    .prompt("从@视频1 的结尾向后延长 5 秒，保持人物、场景、动作趋势和镜头运动连贯，声音自然衔接。")
                    .media(Collections.singletonList(video))
                    .resolution("720P").ratio("adaptive").duration(5)
                    .parameters(parameters).build());
            System.out.println(job.isSucceeded() ? job.getVideoUrl() : job.getOutput());
        }
    }
}
```

<a id="curl-5"></a>

<a id="curl-5-h4"></a>

#### curl

**步骤1：创建任务获取任务 ID**

<a id="code-block-31"></a>

```bash
# 请将{WorkspaceId}替换为实际业务空间 ID
curl --request POST \
  "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-Async: enable" \
  -d '{
    "model": "happywan",
    "input": {
      "prompt": "从@视频1 的结尾向后延长 5 秒，保持人物、场景、动作趋势和镜头运动连贯，声音自然衔接。",
      "media": [
        {"type": "reference_video", "url": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/videos/6a4b3c2d1e0f966a.mp4"}
      ]
    },
    "parameters": {
      "reference_task_type": "extend",
      "resolution": "720P",
      "ratio": "adaptive",
      "duration": 5,
      "audio": true
    }
  }'
```

**步骤2：根据任务 ID 获取结果**

将 `{task_id}` 替换为创建任务响应中的 `output.task_id`。任务成功后，从 `output.video_url` 获取结果视频。

<a id="code-block-32"></a>

```bash
curl --request GET \
  "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="输入素材"></a>

<a id="hwg_inputs"></a>

## 输入素材

`input.media` 数组中每个元素包含 `type` 和 `url` 两个字段。支持的 `type` 及限制如下：

| type | 说明 | 限制 |
| --- | --- | --- |
| `first_frame` | 首帧图像，作为视频第一帧 | 最多 1 张；图像限制见下方说明 |
| `last_frame` | 尾帧图像，作为视频最后一帧 | 最多 1 张；图像限制见下方说明 |
| `reference_image` | 参考图像，用于参考人物、物品或场景等外观特征 | 最多 50 张，单张不超过 30 MB |
| `reference_video` | 参考视频，用于参考动作、运镜，或作为编辑与延长任务的输入 | 最多 10 段；单段 2–45 秒，总时长不超过 45 秒；单文件不超过 200 MB |
| `reference_audio` | 参考音频，用于参考声音风格 | 最多 10 段；单段 2–45 秒，总时长不超过 45 秒；单文件不超过 15 MB |

图片素材（`first_frame`、`last_frame`、`reference_image`）共用同一组图像限制：支持 JPEG、PNG、BMP、WEBP、HEIC、HEIF、TIFF、GIF 格式（GIF 作为首尾帧时仅取第一帧画面）；单边 240–8000 像素；长宽比不超过 8:1；单张不超过 30 MB。完整限制及传参方式请参见[API 参考](../../../../model-api-reference/video-generation-api/happywan-api-reference/happywan-video-generation-api-reference.md#hwcreate-body)。

> **重要**
>
> `reference_image`、`reference_video`、`reference_audio` 与 `first_frame`、`last_frame` 互斥，不能在同一请求中混用。参考图片、视频、音频合计最多 70 份。

优先使用可公开访问的 HTTP/HTTPS 媒体直链，或[上传文件获取临时 URL](../../../../model-api-reference/more-about-models/get-temporary-file-url.md)。图片与音频也支持 Base64；大图片不要使用 Base64。视频不支持 Base64 输入。

<a id="输出视频"></a>

<a id="hwg_result"></a>

## 输出视频

-   **分辨率**：480P、720P、1080P（默认）；`happywan-prime` 和 `happywan-prime-us` 另支持 4K。4K 视频采用 12 bit 位深，编码为 H.265 或 ProRes 4444。
-   **动态范围**：默认 SDR；Prime 版在 4K 分辨率下支持输出 HDR。
-   **宽高比**：21:9、16:9、4:3、1:1、3:4、9:16、adaptive（默认，自适应输入素材）。编辑与延长任务必须使用 `adaptive`。4K 分辨率下另支持 `UHD`（16:9）与 `DCI`（17:9）。图生视频时，若将 `ratio` 设为 `UHD` 或 `DCI`，输出视频使用指定画幅，不再沿用原图的宽高比。
-   **时长**：2–45 秒的整数；`-1` 为智能时长（默认），由模型根据提示词和素材决定，实际输出时长也在 2–45 秒范围内。编辑与延长任务的特殊规则见对应章节。
-   **格式**：默认输出 MP4。将 `output_format` 设为 `mov` 可输出 MOV。当 `resolution` 为 `4K` 且 `output_format` 为 `mov` 时，默认不加水印（`watermark=false`），输出视频采用 12 bit 位深和 ProRes 4444 编码。详见[API 参考](../../../../model-api-reference/video-generation-api/happywan-api-reference/happywan-video-generation-api-reference.md#hwcreate-body)；输出帧率为 **24 fps**。
-   **水印**：设置 `watermark=true` 后，系统会在添加水印时重新编码视频。4K MOV 视频由 ProRes 4444 转为 H.265，其他视频采用 H.264 或 H.265 编码。
-   **有声视频**：默认开启，可通过 `audio=false` 关闭，关闭后输出不包含音轨。开关声音价格相同。
-   视频 URL 有效期为 **24 小时**，请及时下载并保存。

<a id="计费与限流"></a>

<a id="hwg_billing"></a>

## 计费与限流

-   计费详情请参见[模型调用计费](../../../test-1/model-pricing.md)。输入视频和输出视频分别按秒计费；失败任务不收费，HappyWan 系列模型均无免费额度。价格因模型、地域与输出分辨率而异。
-   限流详情请参见[限流](../../../get-started-with-models/rate-limit.md)。提交任务与查询任务有各自的限流规则，并发限制还会随服务状态动态调整；不要将排队状态视为失败或反复提交同一任务。

调用 HappyWan 模型时，账户需有可用余额。

<a id="api文档"></a>

<a id="hwg_api"></a>

## API文档

[HappyWan-视频生成 API参考](../../../../model-api-reference/video-generation-api/happywan-api-reference/happywan-video-generation-api-reference.md)
