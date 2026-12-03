# 验证部署后生成的图片、视频或语音

先用[原服务详情](overview.md#查找可复用服务)核对空间、地域、ModelCode、源模型和就绪状态。只问部署状态时交付已核状态。要试用时，沿用已授权的一次生成及目标模型。本次若只核对已有回执，即使结果过期、文件为空，也只交付已知状态、缺失证据及接续方式，本轮新增生成次数为 0。这里的 0 指本轮实际发出的请求；交付下一步计划时，确认从未提交的记录按首题试调各计 1 题待提交；受理未知的记录先只读对账，已有任务 ID 的记录只查询原任务。执行已获准的试用时，准备一个新建的私有输出目录 `output_dir`，防止把上次留下的文件当成本次结果。

| 已有材料 | Agent 的动作与交付 |
| --- | --- |
| 原模型支持文生图，用户已批准一次试用 | 按下方预演确认模型、端点、模式和张数，正式生成一次，逐张打开本次保存的图片。 |
| 已部署的万相视频模型，获准用一张首帧或一对首尾帧试用 | 按[视频首次调用](#万相视频首次调用)核对原模型的协议和帧数，提交一次后沿原任务取件。 |
| 原生成任务 ID，用户问出图了没有 | 在原空间只读查询该 ID。区分任务状态与是否已经拿到可读图片。 |
| TTS 服务就绪且已核到调用协议和音色 | 用该 ModelCode 合成一句话，解码实际音频并核对能否听到指定内容。 |
| 原回执只有就绪状态、失效链接或空文件 | 交付最近一条可核实的状态、缺少的媒体及恢复条件。新增生成需要覆盖本次调用的授权。 |

批量生成完成后，释放本次服务前按冻结的题号对账。创建请求明确返回 HTTP 429 `Throttling.RateQuota` 且没有任务 ID 时，保留首次请求号，在原授权和等待窗口内退避、降低并发，用同一 ModelCode 只补这些题。查询已有任务时遇到 429，则退避后继续查原任务 ID。受理情况不明的题先对账，已交付的题保留原文件。补齐或达到原约定的停止条件后，记录实收数、未交付数与完整分母，再释放服务并回查。[百炼限流说明](https://help.aliyun.com/zh/model-studio/rate-limit)

## 图片

按原产物的推理协议选择 `bl image generate` 或 `bl image edit`。图生图需沿用已批准的参考图和编辑指令。下面给出文生图示例，将 `deployed_model` 设为已核实的服务标识，`prompt` 设为用户同意的短提示（如该产物需要触发词则包含它）。单张试用设 `image_count=1`；用户已明确批准多张时，采用原请求张数。先检查本地请求：

```bash
bl image generate --config "$profile" --model "$deployed_model" --prompt "$prompt" --n "$image_count" --dry-run --output json
```

预演返回的 `request.model`、`path`、`mode` 要与该产物的调用协议一致。CLI 根据模型名选择路由，预演成功只证明请求可以构造；若无法核实此 ModelCode 与路由匹配，停在预演，保留服务 ID 和待核协议。[图像模型部署](https://help.aliyun.com/zh/model-studio/image-generation-deploy-model-api)

**万相 2.7 微调产物先核对专用接口。** 北京官方微调指南的文生图和图生图示例都将部署返回的 ModelCode 用作 `model`，向 `POST /api/v1/services/aigc/image-generation/generation` 发送 `X-DashScope-Async: enable`。图生图按原角色顺序把参考图和文字放在 `input.messages[].content`。若本机 CLI 的预演将微调 ModelCode 路由到公共模型的同步 `multimodal-generation/generation` 路径，用同一 ModelCode 和已获准的原提示走官方异步接口。公共基模 `wan2.7-image` 本身不受影响，仍按预演给出的同步 `multimodal-generation/generation` 调用；只有微调部署返回的 ModelCode 改走异步 `image-generation/generation`。已返回任务 ID 时用 `GET /api/v1/tasks/{task_id}` 查询原任务和取件。批量对照先取回首题并解码，再用已确认的请求完成其余题；单列显式验证与独立留出的结果。[万相图像微调指南的部署与调用示例](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide)

对于预演与该模型协议相符的 CLI 调用，在已覆盖一次生成的授权内执行。默认命令会等待异步任务并下载结果，同步模式直接下载：

```bash
bl image generate --config "$profile" --model "$deployed_model" --prompt "$prompt" --n "$image_count" --out-dir "$output_dir" --output json
```

用本次回执中 `saved` 的路径打开图片，检查能否解码出像素、分辨率，以及内容是否符合测试提示。下载失败、文件为空、返回 HTML 或无法解码时报告该阶段的失败，保留原任务或请求 ID，不因缺少图片而再次生成。签名 URL 仅用于本次取件，勿写入共享报告。

**接续异步任务。** 若原计划仅提交一次并稍后查询，在已核实为异步的模式下，可在正式生成命令上加 `--async`，记录 `task_ids` 中本次返回的 ID。选择这一模式时只运行这条带参数的命令一次。有原 ID 时直接查询，不向生成接口重新提交。命令的 `video task get` 名称对应通用异步任务查询 `GET /api/v1/tasks/{task_id}`，图片与视频任务共用：

```bash
bl video task get --config "$profile" --task-id "$task_id" --output json
```

查询退出码为 0 只说明拿到了回执。核对 `task_id` 后，按 `task_status` 决定下一步。[异步任务状态与分项结果](https://help.aliyun.com/zh/model-studio/manage-asynchronous-tasks)

| 任务状态 | Agent 的下一步 |
| --- | --- |
| `PENDING`、`RUNNING` | 在本次等待窗口内继续查询同一 ID。 |
| `FAILED` | 停止等待，交付原任务 ID 及回执中可见的 `code`、`message`、`request_id`。 |
| `CANCELED` | 告知任务已取消，结束等待。 |
| `UNKNOWN` | 核对原提交回执的 ID、账号、空间、地域和提交时间。分别记录本次查询的 `code`、`message`、`request_id`（如有），以及上一次已确认的任务状态和时间。 |
| `SUCCEEDED` | 核对原请求张数，按该模型的回包查找图片，取回并逐张解码。 |

例如原任务上一次是 `RUNNING`，本次查询超时或回了 `UNKNOWN`，应交付“上次运行中，本次状态待核”，生成是否失败仍待原任务的终态回执。若尚在约定等待窗口且本轮允许复查，可按同一 ID 只读复查一次；用完窗口或只要求解读时，保留原 ID、最后一次查询结果及请求标识，结束本轮。新增生成次数为零。

**从原任务回包取图。** 万相微调异步任务在 `output.choices[].message.content[].image` 返回图片。遍历每个 choice 和它的各个 content 项，只取 image 字段。使用通用异步回包的模型在 `output.results[].url` 返回图片，同一数组还可含分项错误。记下找到的链接数、已解码张数和仍待取件数；共享回执省略临时链接。若查询成功但没有找到图片，保存原 ID 和未识别的字段名，按原任务复查。[万相微调调用回包](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide) · [通用异步回包](https://help.aliyun.com/zh/model-studio/manage-asynchronous-tasks)

**多张按原请求验收。** 自动下载回执中的 `total` 只统计提取到的图片链接，`saved` 列出本地路径。若少于原请求，按原任务 ID 回查该模型的图片字段；有分项错误时保留其 `code` 和 `message`。例如请求 3 张，任务成功，1 张已解码、1 项返回 `DataInspectionFailed`，第 3 张既无文件也无分项错误，就交付“可用 1/3，1 张内容审核失败，1 张原因待核”；三类分别计数，合计等于原请求张数。原因待核张数按“原请求张数 − 可用张数 − 有分项错误的张数”算出，例如上例为 3 − 1 − 1 = 1；算得大于 0 时不能交付 0。保留可用文件，不自动补生成。

链接失效时若尚未回查，可用同一任务 ID 再查一次结果。已回查且仍无可读文件时结束轮询，报告“任务已成功，图片待验”，保留原 ID，收到原任务文件后再解码。提交断网且未得到 ID 时，按下方视频批次相同的原空间、ModelCode 和提交窗口核对任务。

## 万相视频首次调用

从原服务确认地域、空间、精确基模版本、`RUNNING`、部署返回的 `deployed_model` 和已训练的任务类型。保留用户批准的首帧、尾帧、提示词、分辨率、时长及一次生成的预算。输入图应是服务可读取的原图，临时签名链接仅在受控进程内使用。若训练配置使用提示词，保留约定的触发词和动作；`use_input_prompt=false` 时以原训练模板为准。微调 LoRA 的首次试用建议关闭提示词改写。[万相微调模型调用示例](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)

先检查 `bl video generate --help` 能表达本次的图像角色、时长、分辨率、异步返回和预演。缺所需选项时，保留原模型及帧角色，交付该 CLI 的缺口，暂停生成。按原任务选择**一条**离线预演。将 `first_frame`、`last_frame` 赋为本次已核实的输入，`resolution`、`seconds` 取该版本支持且预算已覆盖的值。首帧任务只传首帧：

```bash
bl video generate --config "${profile:?}" --model "${deployed_model:?}" --image "${first_frame:?}" \
  --prompt "${prompt:?}" --resolution "${resolution:?}" --duration "${seconds:?}" \
  --prompt-extend false --async --dry-run --output json
```

首尾帧任务同时传入两张图，保持顺序：

```bash
bl video generate --config "${profile:?}" --model "${deployed_model:?}" --image "${first_frame:?}" --last-frame "${last_frame:?}" \
  --prompt "${prompt:?}" --resolution "${resolution:?}" --duration "${seconds:?}" \
  --prompt-extend false --async --dry-run --output json
```

核对 `request.model` 等于原 ModelCode，`request.parameters` 中的分辨率、时长和 `prompt_extend` 与本次方案一致。按下表逐个比对 `request.input` 的字段、帧顺序和 URL。只有尾帧时，部分 CLI 能返回成功却丢弃这张图；此时先取得原首帧。不同版本及部署别名可能影响 CLI 路由，`--dry-run` 只回显请求体。端点还需依据同一 CLI 的路由或已核实的出站记录核对。[万相首帧与首尾帧微调推理协议](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)

| 原基模和任务 | HTTP POST 路径（接在原地域 API 根路径 `/api/v1` 后） | 必须保留的输入 |
| --- | --- | --- |
| Wan2.7 首帧 | `/services/aigc/video-generation/video-synthesis` | `media` 中一个 `type=first_frame`，URL 为原首帧。 |
| Wan2.5 / Wan2.2 首帧 | 同上 | `img_url` 为原首帧。 |
| Wan2.7 首尾帧 | 同上 | `media` 中依次为 `first_frame`、`last_frame`，各带原 URL。 |
| Wan2.2 首尾帧 | `/services/aigc/image2video/video-synthesis` | `first_frame_url` 和 `last_frame_url` 各对应一张原图。 |

Wan2.7 首尾帧的原生输入结构如下。把两个 URL 逐个替换为本次获准使用的首帧和尾帧，保持角色和顺序。

```json
{"media":[{"type":"first_frame","url":"<原首帧 URL>"},{"type":"last_frame","url":"<原尾帧 URL>"}]}
```

例如目标是 **Wan2.7 首尾帧**，预演却返回 `first_frame_url`、`last_frame_url`，说明组装的是 Wan2.2 协议。保留原 ModelCode、两帧和待核端点；受托只用 CLI 时停在预演，交付具体缺口。若用户授权使用该模型的官方异步 API，按表取原地域的对应端点和原 ModelCode，发送 `X-DashScope-Async: enable` 和该行的输入结构。

协议和费用已核实、授权覆盖实际生成时，在匹配的 CLI 命令中移除 `--dry-run` 并执行一次。保存 CLI 返回的 `task_id`（原始 HTTP 回执为 `output.task_id`），按[万相视频取件](#万相视频取件)查询和解码。受理未知或只收到任务 ID 时沿原请求对账。

## 万相视频取件

**提交断网且没有任务 ID。** 先保存原题号、提交时段、已知请求号、ModelCode，以及同批已受理的“题号 → 任务 ID”。用原账号、工作空间和地域只读查询 `GET /api/v1/tasks`。传 `model_name`（本次部署 ModelCode）、`start_time` 和 `end_time`（`YYYYMMDDhhmmss`，单窗至多 24 小时）；窗口覆盖原批次，跨窗时分段核对。不按状态过滤。固定 `page_size`，从 `page_no=1` 翻至 `total_page`，核对每页页码、范围、总数与 `data[].task_id` 去重后的数量。异步任务完成后通常只保留 24 小时，具体以模型文档为准。提交记录可能已超过可查期限时，即使时间窗内所有页均为空，也按受理未知处理，补发 0 题。列表尚在变化、漏页或无权限时，保留批次、窗口及最后查到的页，新增生成 0 次。[批量查询异步任务状态](https://help.aliyun.com/zh/model-studio/manage-asynchronous-tasks)

逐个比对服务端和本地的任务 ID，能用原请求号唯一关联到题目的任务先补录，再按该 ID 取件。服务端和本地各有 2 个 ID，却只有 1 个相同时，另一个服务端任务仍待归属，此时补发 0 题。只有确认服务专用于本批、原窗口记录已稳定且覆盖全部请求、每个已受理任务都有唯一题号，才可在原授权内只补确认未受理的题。若服务共用、可见范围不完整或题目仍可能关联到未确认的任务，保留原提交并继续只读对账。

**已受理但下载中断。** 已有原受理回执的题单独按原任务 ID 查询并恢复下载，即使批次列表缺少该 ID，或列表还出现了其他无法归属的 ID，也可按原回执查这一题。若按 ID 查不到，记录该题取件待核。仅把没有任务 ID 且无法确认受理情况的题列作“提交待核”。保留已完整解码的视频，记录成功解码数、缺件题号和原定分母。下载失败的题新增生成 0 次。

按原空间查询生成任务的 `task_id`，核对返回的是同一任务。任务为 `SUCCEEDED` 时，从原始 HTTP 响应的 `output.video_url` 取件。DashScope Python SDK 1.27.5 在服务端省略该字段时也会生成值为空字符串的属性。收到非空链接后下载并解码本次视频，记录可读帧数、时长和文件摘要。[万相视频微调指南](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)

若同一 ID 复查后链接仍缺失或为空，报告“任务已成功，视频待交付”，附任务 ID、查询请求号与已取回数。该题继续计入原定分母。批量试调的首题遇到这种情况，先保留余题，待原任务可取件后再继续。临时下载链接仅在取件进程中使用。

## 视频试调费用

北京万相视频微调模型的共享部署免费，试调按对应基础模型的调用价计费。基于首尾帧的模型按成功生成的视频秒数和实际分辨率核算。交付时分列基模与微调服务的成功秒数、公示单价、按价目折算金额和账单实付。例如某次 720P 输出 5 秒，单价为 0.20 元/秒，折算 1.00 元。只有能对应到本次调用范围的账单才能填实付；待出账或只能查到账号汇总时，实付留空。训练 Token 费用另按原训练任务核对。[万相视频微调计费](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide) · [模型调用价格](https://help.aliyun.com/zh/model-studio/model-pricing)

## 语音

先按精确模型 ID 选择语音入口。对 `qwen-audio-3.0-tts-flash` 基模，执行 `bl speech synthesize --model qwen-audio-3.0-tts-flash --list-voices --output json`，从该型号的列表选支持目标语言的音色。CLI 的非流式路径为 `/api/v1/services/audio/tts/SpeechSynthesizer`，英文通过 `--language en` 表达，预演应含 `input.language_hints=["en"]`。对已发布的定制音色，再按其部署回执确认可用调用模型和音色。[语音 CLI 参数](https://help.aliyun.com/zh/model-studio/cli/speech)

公开模型 `qwen3-tts-flash` 的 HTTP 示例使用 `/api/v1/services/aigc/multimodal-generation/generation`、系统音色 `Cherry` 和 `input.language_type="English"`。核对基模、音色和请求体后再合成第一句，成功才继续其余试听文本。[千问非实时语音合成 API](https://help.aliyun.com/zh/model-studio/qwen-tts-api)

核对部署对应的 TTS 协议和可用音色。只有原模型接受本机 `bl speech synthesize` 的请求且已有适配的 `voice` 时执行以下示例；专有协议或无法表达单音色模型的参数时，交付具体缺项。把 `text` 设为批准朗读的短句。先加 `--dry-run` 核对 `request.model`、`request.input.voice` 和 `request.input.format`，已有调用授权后运行一次：

```bash
bl speech synthesize --config "$profile" --model "$deployed_model" --voice "$voice" --text "$text" --format wav --out "$output_dir/smoke.wav" --output json
```

流式 WAV 可能保留长度占位值。对 PCM WAV 用[按块实读完整音频帧的示例](../data/audio.md)核算时长；同时保留原文件摘要、声明帧数和实读帧数。需要交付修正头的可听副本时，重新封装同一段 PCM，核对两份解码出的 PCM 摘要相同。短音频也计入原题分母，并按真实朗读内容判分。[Python WAV 分块读取](https://docs.python.org/3/library/wave.html#wave.Wave_read.readframes)

从本次回执的 `saved` 读 WAV，核对采样率、非零且可解码的音频帧，再试听是否为指定短句。只有链接、返回空文件、解码失败或媒体已过期时，记录“调用已返回，音频待验”和具体原因。可沿用已有本地结果，不额外消耗一次合成。单次试用只交付本次调用的结论。[语音部署](https://help.aliyun.com/zh/model-studio/tts-deploy-model-api)
