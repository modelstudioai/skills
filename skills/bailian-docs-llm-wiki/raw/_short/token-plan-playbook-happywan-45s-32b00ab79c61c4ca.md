---
source_url: https://help.aliyun.com/zh/model-studio/token-plan-playbook-happywan-45s
---

# 45 秒四季短片生成

用 happywan 一次生成 45 秒、1080P 的四季短片，原生配乐与环境音随画面同步，主角跨镜头保持一致。

[

**购买套餐**

选择适合的 Token Plan 套餐。



](https://bailian.console.aliyun.com/cn-beijing/subscription/overview)[

**获取 API Key**

购买后在控制台获取 API Key。



](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal)

> **说明**
>
> **免责声明**：本页展示内容均为 AI 生成，仅供参考，不构成任何效果承诺；实际产出效果与 Credits 消耗以控制台“用量详情”为准。

四季短片需要转场、配乐和统一的画面风格，分段生成再拼接，主角形象和音乐容易在拼接处突变。`happywan` 单次调用最长直出 45 秒，把时间轴直接写进一条提示词，一次拿到带原生配乐与环境音的完整短片。本篇以绘本质感的“小红狐四季”为例：春、夏、秋、冬四个镜头，主角的毛色、耳形与脸部斑纹跨镜头一致。

调用链：写四段时间轴提示词 → `bl video generate --async` 提交 `happywan` → 轮询任务 → 下载成片 → ffprobe / 关键帧 / 音频验收。一次调用，无拼接。

<a id="实测产出"></a>

<a id="tp-pb-happywan-45s-result"></a>

## 实测产出

一次调用拿到 45 秒完整短片：春夏秋冬四个镜头，小红狐的毛色、耳形与脸部斑纹跨镜头一致；原生配乐与环境音随画面生成，实测音轨非静音，无对白、无旁白。页面内嵌视频为便于加载的压缩预览，原画质母片按步骤 3 取回。

四个时间窗的对应画面：

|  |  |
| --- | --- |
| 春 · 0–11s：白桦林花丛，镜头俯拍推进至特写，花瓣飘落<br><br>![春：小红狐蜷睡在白桦林花丛中](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f97fb.jpg) | 夏 · 11–22s：溪涧追鱼，镜头低机位横移跟随<br><br>![夏：小红狐跃入溪涧追鱼](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f97fa.jpg) |
| 秋 · 22–33s：金黄林道打滚，镜头环绕半圈后升高<br><br>![秋：小红狐在金黄落叶堆里打滚](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f97f9.jpg) | 冬 · 33–45s：雪原落日，镜头拉远升高收束<br><br>![冬：小红狐蜷成一团呼出白气](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f97f8.jpg) |

本次实测参数：

| 项目 | 实测值 |
| --- | --- |
| 模型与形态 | `happywan` · 文生视频（`reference_task_type=auto`），单次调用直出 45s |
| 生成参数 | duration 45 · ratio 16:9 · resolution 1080P · watermark false · 原生音频 |
| 成片规格 | 1920×1080 · 24 fps · 45.04s · H.264 + AAC |
| 产出 | 一条完整短片，原生配乐 + 环境音，无对白、无字幕 |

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
> `BASE_URL` 固定为 `https://token-plan.cn-beijing.maas.aliyuncs.com`，`API_KEY` 使用 `sk-sp-` 开头的 Token Plan Key。`bl` 命令也显式传 `--base-url` 和 `--api-key`，不要依赖默认 Profile；`task.json` 里的 `config` 只是提交时的 CLI 配置名。

<a id="步骤-1-写时间轴提示词"></a>

### 步骤 1：写时间轴提示词

把 45 秒拆成四个时间段写进同一条提示词：每段给出“时间窗 + 场景 + 主体动作 + 运镜”；段间写一致性约束（毛色、耳形、脸部斑纹严格一致）；音频直接写进提示词（配乐过渡 + 环境音同步）；末尾列严禁事项。以下为本次实测送生成原文，另存为 `prompt.txt`：

<a id="code-block-2"></a>

```text
绘本风电影感短片，45 秒，四个镜头讲同一只小红狐的四季：0-11 秒春，清晨光线穿过白桦林，小红狐蜷睡在花丛里，镜头自高空俯拍缓缓推进至特写，它睁眼抖落花瓣；11-22 秒夏，同一只小红狐跃入溪涧追鱼，水花慢动作溅起，镜头低机位横移跟随；22-33 秒秋，金黄银杏道，小红狐在落叶堆里打滚，镜头环绕半圈后升高；33-45 秒冬，雪原落日，小红狐蜷成一团呼出白气，镜头缓缓拉远升高，收束于雪原与暖橙天空的辽阔远景。四个镜头间小红狐的毛色、耳朵形状与脸部斑纹严格一致，场景随光影自然过渡；绘本质感，柔和体积光，毛发细节清晰，胶片颗粒；原生配乐随四季由轻钢琴过渡到暖弦乐，环境音（鸟鸣、水声、风声、踩雪声）与画面同步。无对白，无旁白，无字幕，无水印，画面不出现任何可辨识文字。
```

提示词上限为 25000 字符。时间段划分是叙事约束，模型按整条提示词一次性生成，不存在“分段调用”。

<a id="步骤-2-提交生成并轮询"></a>

### 步骤 2：提交生成并轮询

45 秒 1080P 生成耗时较长，用 `--async` 先取任务 ID 再轮询，避免同步等待超时。不加 `--async` 时命令会等待生成完成，也可直接用 `--download` 落盘；长任务建议使用 `--async`。

<a id="code-block-3"></a>

```bash
bl video generate --api-key "$API_KEY" --base-url "$BASE_URL" --model happywan \
  --prompt "$(cat prompt.txt)" \
  --duration 45 --ratio 16:9 --resolution 1080P --watermark false \
  --async --output json > task.json

# task.json 中包含 task_id；CLI 2.21.0 起还会返回 base_url 和 config。
# 将 task_id、base_url、config 替换到下方命令；没有 config 字段时省略 --config，并把 <base_url> 换成 $BASE_URL。
# 轮询至 SUCCEEDED（PENDING → RUNNING → SUCCEEDED / FAILED）：
bl --config "<config>" video task get --api-key "$API_KEY" \
  --base-url "<base_url>" --task-id <task_id> --output json
```

<a id="步骤-3-取回成片与关键帧"></a>

### 步骤 3：取回成片与关键帧

<a id="code-block-4"></a>

```bash
# task.json 中同样包含 task_id、base_url 和 config。
# bl video download 会查询任务并直接下载成片（视频 URL 有效期 24 小时）：
bl --config "<config>" video download --api-key "$API_KEY" \
  --base-url "<base_url>" --task-id <task_id> --out happywan_45s.mp4

ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,r_frame_rate -of json happywan_45s.mp4

# 四季各取一帧（对应四段时间窗）：
ffmpeg -y -i happywan_45s.mp4 -vf "select='eq(n\,120)+eq(n\,384)+eq(n\,648)+eq(n\,912)'" -vsync vfr k%d.jpg
```

`bl video task get` / `bl video download` 与直接请求 `GET /api/v1/tasks/{task_id}`、下载 `output.video_url` 等价，CLI 会沿用 `task.json` 里的 `base_url` 和 `config`。如果使用的 CLI 版本不支持 `--config`，可省略该参数，改用 `--base-url "$BASE_URL"` 并在命令中保留 `--api-key "$API_KEY"`。

<a id="步骤-4-验收"></a>

### 步骤 4：验收

-   叙事：四个时间窗的场景与运镜按提示词执行，转场自然。
-   一致性：逐帧对比主角毛色、耳形与脸部斑纹。
-   音频：配乐与环境音在位，无对白、无旁白，听检与画面同步。
-   规格：时长、分辨率与帧率符合目标。

本次实测中，秋段提示词写“银杏”，成片落叶为枫叶形，树种未严格遵循；金黄影调、林道构图与打滚动作命中。春段白桦树干、夏段溪涧追鱼、冬段雪原白气均命中。

<a id="说明"></a>

<a id="tp-pb-happywan-45s-notes"></a>

## 说明

-   **消耗提醒**：`happywan` 按输出视频时长秒计费，分辨率与时长越高消耗越大；45 秒 1080P 属于高消耗规格。建议先用 720P、较短时长试跑，确认提示词与构图后再以目标规格出片；如改用 HTTP 接口，可用 480P 进一步降低试跑成本。实际消耗以[控制台“用量详情”](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal/usage-detail)为准。
-   **一次直出的边界**：跨镜头一致性与配乐过渡由模型在一次生成内保证。45 秒是单次生成上限，更长的成片需要多次生成再拼接，而每次生成会自动配上不同的配乐与环境音，拼接处音画可能突变。
-   **音频边界**：原生配乐与环境音随画面生成。本例约束无对白、无字幕；需要对白或多语言口播时，把台词写进提示词并另行实测。
-   **合规边界**：小红狐与四季场景均为 AI 生成，不含真实人物与真实地标。本页按 `watermark false` 生成，仅用于演示素材制作；对外发布 AI 生成内容时，请遵守适用的 AI 生成内容标识要求。
