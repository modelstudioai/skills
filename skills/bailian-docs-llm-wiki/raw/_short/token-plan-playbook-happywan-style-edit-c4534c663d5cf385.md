---
source_url: https://help.aliyun.com/zh/model-studio/token-plan-playbook-happywan-style-edit
---

# 视频时段换画风与运镜保留

交给 happywan 一条参考视频，只按时间窗改写画风；运镜、动作与节奏保留，成片比源片短约 0.1–0.2 秒（实测 0.14 秒）。

[

**购买套餐**

选择适合的 Token Plan 套餐。



](https://bailian.console.aliyun.com/cn-beijing/subscription/overview)[

**获取 API Key**

购买后在控制台获取 API Key。



](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal)

> **说明**
>
> **免责声明**：本页成片为 AI 生成，源片为本页示例源片，仅供参考，不构成任何效果承诺；实际产出效果与 Credits 消耗以控制台“用量详情”为准。

只改一条视频里某几秒的画风，却不想重新生成整片。`happywan` 的视频编辑模式保留源片的运镜、动作与节奏，按提示词给定的时间窗重写画面。本篇以一条 5 秒夜站台持信视频为源：0–2.5 秒转油画厚涂，2.5–5 秒转波普拼贴，两种画风在 2.5 秒处自然衔接。成片为 4.875 秒，编辑输出按 24 fps 帧格对齐，比源片短约 0.14 秒，属于该模式的固有行为。

调用链：确认参考视频 → 写时段编辑提示词 → curl 提交（edit / adaptive / -1）→ 轮询任务 → 下载成片 → 前后对比验收。

<a id="实测产出"></a>

<a id="tp-pb-happywan-style-edit-result"></a>

## 实测产出

同一条 5 秒源片，只按时间段换画风：0–2.5 秒为油画厚涂，2.5–5 秒为波普拼贴，2.5 秒处自然过渡；原片运镜、主体动作与节奏保留，构图与主体形态不变。页面内嵌视频为便于加载的压缩预览。

源片（本页示例源片，5.015 秒，音轨近乎静音）：

编辑成片（4.875 秒）：

0–2.5 秒的油画厚涂效果见上方成片视频；下方为 3.5 秒处的前后对比帧：

|  |  |
| --- | --- |
| 源片 3.5 秒：写实画风，运镜与人物姿态保持原样<br><br>![源片 3.5 秒：写实画风，人物持信站在站台](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f97f7.jpg) | 成片 3.5 秒：波普拼贴，高饱和色块与半调网点<br><br>![成片 3.5 秒：波普拼贴画风](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f97f6.jpg) |

本次实测参数：

| 项目 | 实测值 |
| --- | --- |
| 模型与形态 | `happywan` · 视频编辑（`reference_task_type=edit`），`media` 传 1 段 `reference_video` |
| 生成参数 | ratio adaptive · duration -1（跟随源片）· resolution 1080P · audio true · watermark false |
| 源片规格 | 本页示例源片 · 1920×1080 · 30 fps · 5.015s · H.264 + AAC（音轨近乎静音） |
| 成片规格 | 1920×1080 · 24 fps · 4.875s（比源片短 0.14s）· 音轨与源片一致 |

<a id="操作步骤"></a>

## 操作步骤

设置 Token Plan 的 Base URL 和 API Key。Token Plan 的 Key 以 `sk-sp-` 开头，需与 Token Plan Base URL 配套使用：

<a id="code-block"></a>

```bash
export BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com"
export API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

> **说明**
>
> 本页全部调用都使用 Token Plan：
>
> `BASE_URL` 固定为 `https://token-plan.cn-beijing.maas.aliyuncs.com`，`API_KEY` 使用 `sk-sp-` 开头的 Token Plan Key。`bl` 命令也显式传 `--base-url` 和 `--api-key`，不要依赖默认 Profile。

<a id="步骤-1-确认源片"></a>

### 步骤 1：确认源片

源片为本页示例源片，公网 HTTPS URL 可直接提交；也可以换成公网可访问的 mp4/mov 地址。Token Plan 端点不接受本地视频上传，`oss://` 临时链接会因跨账号归属校验被拒绝；把视频放到公网 HTTPS 地址，或先用 `happywan` 生成一段视频，以其输出 URL（24 小时有效）作源片。以下命令把源片另存本地，供步骤 4 前后对比帧使用：

<a id="code-block-2"></a>

```bash
curl -o src.mp4 "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260402/ldnfdf/wan2.7-videoedit-style-change.mp4"

ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of json src.mp4
```

<a id="步骤-2-写时段编辑提示词"></a>

### 步骤 2：写时段编辑提示词

`视频1` 对应 `media` 中第 1 段 `reference_video`。按时间窗写目标画风，给出过渡点；显式声明保留运镜、动作、节奏与构图；末尾列严禁事项。以下为本次实测送编辑原文，另存为 `prompt.txt`：

<a id="code-block-3"></a>

```text
将视频1 的 0-2.5 秒转换为油画厚涂风格，笔触厚重、带画布纹理；2.5-5 秒转换为波普拼贴风格，高饱和色块与半调网点；两种风格在 2.5 秒处自然过渡；保留原片运镜、主体动作与节奏，不改变构图与主体形态；不添加任何文字、水印与边框。
```

时间窗须落在源片时长内（本例源片 5.015 秒，写 0–2.5 / 2.5–5 秒）。整片换画风时不写时间窗，直接描述目标风格。

<a id="步骤-3-提交编辑任务"></a>

### 步骤 3：提交编辑任务

编辑模式要求 `ratio=adaptive`、`duration=-1`。以下请求体另存为 `req_edit.json`：

<a id="code-block-4"></a>

```json
{
  "model": "happywan",
  "input": {
    "prompt": "将视频1 的 0-2.5 秒转换为油画厚涂风格，笔触厚重、带画布纹理；2.5-5 秒转换为波普拼贴风格，高饱和色块与半调网点；两种风格在 2.5 秒处自然过渡；保留原片运镜、主体动作与节奏，不改变构图与主体形态；不添加任何文字、水印与边框。",
    "media": [
      {
        "type": "reference_video",
        "url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260402/ldnfdf/wan2.7-videoedit-style-change.mp4"
      }
    ]
  },
  "parameters": {
    "reference_task_type": "edit",
    "resolution": "1080P",
    "ratio": "adaptive",
    "duration": -1,
    "audio": true,
    "watermark": false
  }
}
```

<a id="code-block-5"></a>

```bash
curl -sS -X POST "$BASE_URL/api/v1/services/aigc/video-generation/video-synthesis" \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-Async: enable" \
  -d @req_edit.json

# 返回 output.task_id，记下供步骤 4 轮询使用
```

<a id="步骤-4-轮询-取回与验收"></a>

### 步骤 4：轮询、取回与验收

任务查询和下载使用 `bl video task get` / `bl video download`：

<a id="code-block-6"></a>

```bash
# 将 <task_id> 替换为步骤 3 返回的任务 ID。
bl video task get --api-key "$API_KEY" --base-url "$BASE_URL" \
  --task-id <task_id> --output json

# 查询成功后下载成片：
bl video download --api-key "$API_KEY" --base-url "$BASE_URL" \
  --task-id <task_id> --out out.mp4

ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,r_frame_rate -of json out.mp4

# 前后对比帧（源片与成片各取 0.5s / 3.5s）：
ffmpeg -y -ss 0.5 -i src.mp4 -frames:v 1 s1.jpg
ffmpeg -y -ss 3.5 -i src.mp4 -frames:v 1 s2.jpg
ffmpeg -y -ss 0.5 -i out.mp4 -frames:v 1 k1.jpg
ffmpeg -y -ss 3.5 -i out.mp4 -frames:v 1 k2.jpg
```

-   时段命中：0–2.5 秒油画厚涂、2.5–5 秒波普拼贴，过渡点自然。
-   保留项：运镜、主体动作与节奏同源片，构图与主体形态不变。
-   干净：无新增文字、水印与边框；源片既有的站牌文字随画面风格化保留。
-   规格：1920×1080，时长约 4.875 秒（比源片短约 0.14 秒）。

<a id="说明"></a>

<a id="tp-pb-happywan-style-edit-notes"></a>

## 说明

-   **计费口径**：视频编辑的输入视频与输出视频均按视频秒数计费。长源片整片编辑消耗较高，先裁剪出目标时段再编辑，并以较低分辨率、较短时长试跑，可以降低消耗。消耗以控制台“用量详情”为准。
-   **参数约束**：编辑任务必须使用 `ratio=adaptive`、`duration=-1`；延长任务必须为 `adaptive`，`duration` 可取 2–45 的整数。`first_frame` / `last_frame` 不能与 `reference_image` / `reference_video` / `reference_audio` 在同一请求中混用。编辑输出可能比源片短约 0.2 秒。
-   **素材边界**：源片为本页示例源片，成片为 AI 生成。本页按 `watermark false` 生成，仅用于演示素材制作；对外发布 AI 生成内容时，请遵守适用的 AI 生成内容标识要求。
