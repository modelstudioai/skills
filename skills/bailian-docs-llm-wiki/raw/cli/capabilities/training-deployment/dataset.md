---
source_url: https://help.aliyun.com/zh/model-studio/cli/dataset
---

# 数据集管理

阿里云百炼 CLI 数据集上传、校验与管理的命令速查。

在终端管理模型微调所需的数据集：上传、本地校验、查看与删除。

> **重要**
>
> 任意命令追加 `--help` 可查看完整参数说明，例如 `bl dataset upload --help`。本文命令明细以 bl 2.17.0 为基准核实；上传与校验的 Schema、容量上限已按 2.15.0 更新，`tts-eval` 与 TTS 时长校验以 bl 2.23.0 为基准核实；`bl dataset generate`、`bl dataset split` 以 bl 2.25.0 为基准核实。

<a id="命令速查"></a>

## 命令速查

<a id="bl-dataset-upload"></a>

### bl dataset upload

将数据集文件（.jsonl 或 .zip）上传到百炼。需要 API Key 鉴权。

**语法**

<a id="code-block"></a>

```bash
bl dataset upload --file <path> [--purpose <name>] [--schema <chatml|dpo|cpt|decision|tts|image|video>] [--no-validate] [--full-validate]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--file <path>` | string | 是 | 本地数据集文件（.jsonl 或 .zip；文本、CPT、decision、TTS 不超过 300MB，图像、视频 ZIP 不超过 1GB） |
| `--purpose <name>` | string | 否 | 数据集用途标签（默认："fine-tune"） |
| `--schema <s>` | string | 否 | 记录 Schema："chatml"（SFT）、"dpo"（chosen/rejected）、"cpt"（原始文本）、"decision"（状态/问题）、"tts"（音频）、"tts-eval"（qwen-audio-tts 评估集）、"image"（图片生成）或 "video"（视频生成）。默认逐条自动识别（tts-eval 仅支持显式指定）。 |
| `--no-validate` | switch | 否 | 跳过本地 JSONL 预检查（不推荐） |
| `--full-validate` | switch | 否 | 使用 JSON.parse 检查每一行，而不是抽样检查（速度较慢） |

**示例**：上传数据集文件到百炼

<a id="code-block-2"></a>

```bash
bl dataset upload --file train.jsonl
```

-   支持 .jsonl（文本/决策数据）和 .zip（包含 data.jsonl 清单的音频、图片或视频归档）。可识别七种记录 Schema：chatml = {messages:\[...\]}（SFT）；dpo = {messages:\[...\], chosen, rejected}；cpt = {text:"..."}（持续预训练，原始文本）；decision = {state:{content}, questions:{...}}（决策数据）；tts = {wav\_fn:"train/xxx.wav", text:"..."}（音频微调）；image = {img\_path:"..."}（图片生成）；video = {first\_frame\_path:...}（视频生成）。
-   未指定 --schema 时，包含 state/questions 的记录按 decision 验证，包含 wav\_fn 的记录按 TTS 验证，包含 img\_path 的按 image 验证，包含 chosen/rejected 的按 DPO 验证，仅含 text（无 messages）的按 CPT 验证，其他记录按 ChatML 验证。
-   上传上限：文本、CPT、decision、TTS 微调数据集 300MB，图像、视频 ZIP 1GB。未传 --schema 时，从 ZIP 内第一条 data.jsonl 记录识别内容，图像、视频 ZIP 自动采用 1GB；识别失败时请传 --schema image|video。上传使用 OpenAI 兼容的 /compatible-mode/v1/files Endpoint，以便保留 purpose 标签；DashScope 原生 /api/v1/files 会丢弃该标签。

<a id="bl-dataset-validate"></a>

### bl dataset validate

在本地验证数据集文件（.jsonl 或 .zip），不执行上传。无需鉴权。

**语法**

<a id="code-block-3"></a>

```bash
bl dataset validate --file <path> [--full-validate] [--schema <chatml|dpo|cpt|decision|tts|tts-eval|image|video>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--file <path>` | string | 是 | 本地数据集文件（.jsonl 或 .zip） |
| `--full-validate` | switch | 否 | 使用 JSON.parse 检查每一行，而不是抽样检查（速度较慢） |
| `--schema <s>` | string | 否 | 记录 Schema："chatml"（SFT）、"dpo"（chosen/rejected）、"cpt"（原始文本）、"decision"（状态/问题）、"tts"（音频）、"tts-eval"（qwen-audio-tts 评估集）、"image"（图片生成）或 "video"（视频生成）。默认逐条自动识别（tts-eval 仅支持显式指定）。 |

**示例**：在本地验证数据集文件

<a id="code-block-4"></a>

```bash
bl dataset validate --file train.jsonl
```

**示例**：验证 Qwen-Audio-TTS 评估集

<a id="code-block-5"></a>

```bash
bl dataset validate --file tts-eval.jsonl --schema tts-eval
```

-   默认扫描：对每一行做结构检查，然后对约 160 行（前 50 行、均匀抽取 100 行、末尾 10 行）按当前 Schema 执行 JSON.parse。
-   Schema：chatml = {messages:\[...\]}（SFT）；dpo = {messages:\[...\], chosen, rejected}；cpt = {text:"..."}（持续预训练，原始文本）；decision = {state:{content}, questions:{...}}（决策数据）；tts = {wav\_fn:"train/xxx.wav", text:"..."}（音频微调）；tts-eval = {"text": "...", "language": "..."}（Qwen-Audio-TTS 评估集，language 可省略，最多 100 条，仅显式指定 --schema tts-eval 时启用）；image = {img\_path:"..."}（图片生成）；video = {first\_frame\_path:"...", video\_path:"..."}（视频生成，i2v 首帧或 kf2v 首末帧带 last\_frame\_path）。
-   未指定 --schema 时，包含 state/questions 的记录按 decision 验证，包含 wav\_fn 的记录按 TTS 验证，包含 img\_path 的按 image 验证，包含 first\_frame\_path/video\_path 的按 video 验证，包含 chosen/rejected 的按 DPO 验证，仅含 text（无 messages）的按 CPT 验证，其他记录按 ChatML 验证。传入 --schema 可强制每条记录都符合指定形状。
-   大小上限与 `bl dataset upload` 一致：文本、CPT、decision、TTS 数据 300MB，图像、视频 ZIP 1GB。
-   ZIP 包（.zip）除逐条内容检查外还会做结构校验（data.jsonl 存在、媒体引用可解析）。使用 `tts` Schema 时，ZIP 可沿用 Qwen-Audio-TTS 目录结构（内容包在 `user_data/` 下），检查 `speaker` 在 data.jsonl 中统一出现或统一不出现，核对可选 `speakers.jsonl`，并根据 WAV 文件头估算时长：对短于 1 秒的片段给出警告，按说话人校验 30 分钟最低时长（qwen-audio-tts 报错，其他模型警告）。使用 --full-validate 可对每行执行 JSON.parse。

<a id="bl-dataset-generate"></a>

### bl dataset generate

使用教师模型生成决策训练数据：合成状态、标注概率、转换软目标、切分并写入清单。需要 API Key 鉴权。

**语法**

<a id="code-block-6"></a>

```bash
bl dataset generate --workload <path> [--samples <count>] [--unknowable <count>] \
  [--out-dir <dir>] [--prefix <name>] [--model <model>] [--seed <n>] [--batch <n>] \
  [--concurrency <n>] [--target-temp <t>] [--no-soft-target] \
  [--states-only | --from-states <path> [--resume-raw <path>] | --from-raw <path>] \
  [--schema decision]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--workload <path>` | string | 是 | workload.json 业务配置。各字段的含义和格式见下方说明。 |
| `--samples <count>` | number | 否 | 生成的普通样本数（默认：200） |
| `--unknowable <count>` | number | 否 | 额外生成的无可依据状态数，使用均匀目标（默认：0） |
| `--out-dir <dir>` | string | 否 | 输出目录（默认：data） |
| `--prefix <name>` | string | 否 | 输出文件名前缀（默认：tickets） |
| `--model <model>` | string | 否 | 教师/生成模型（默认：qwen4-max） |
| `--seed <n>` | number | 否 | 计划和切分的打乱种子（默认：0） |
| `--batch <n>` | number | 否 | 每次生成调用的状态数（默认：5） |
| `--concurrency <n>` | number | 否 | 并行 API 调用数（默认：8） |
| `--target-temp <t>` | number | 否 | 软目标平滑温度；1.0 保留教师分布（默认：1.5） |
| `--no-soft-target` | switch | 否 | 仅使用硬标签（无可依据状态保留均匀目标） |
| `--states-only` | switch | 否 | 生成状态后停止，不产生标注费用 |
| `--from-states <path>` | string | 否 | 标注已有 JSONL（`{state, plan?}` 记录），不重新生成 |
| `--resume-raw <path>` | string | 否 | 与 --from-states 一起使用：跳过该原始文件中已标注的状态 |
| `--from-raw <path>` | string | 否 | 零 API 调用：重新转换已保存的教师标签（例如调整 --target-temp） |
| `--schema <decision>` | string | 否 | 记录 Schema，目前仅支持 "decision"（state/questions） |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API Base URL |

**示例**：生成决策训练数据

<a id="code-block-7"></a>

```bash
bl dataset generate --workload workload.json --samples 200 --unknowable 20 --out-dir output/demo
```

**示例**：预览生成计划

<a id="code-block-8"></a>

```bash
bl dataset generate --workload workload.json --samples 20 --dry-run
```

**示例**：仅生成状态

<a id="code-block-9"></a>

```bash
bl dataset generate --workload workload.json --states-only
```

**示例**：从已有状态继续标注

<a id="code-block-10"></a>

```bash
bl dataset generate --workload workload.json --from-states data/states.jsonl --resume-raw data/raw/labeled.jsonl
```

**示例**：零 API 调用重新转换教师标签

<a id="code-block-11"></a>

```bash
bl dataset generate --workload workload.json --from-raw data/raw/labeled.jsonl --target-temp 1.0
```

-   目前仅支持决策模型数据（state/questions 记录）；`--schema` 仅接受 `"decision"`。
-   生成和标注会调用教师模型并消耗 Token（产生计费）。可使用 `--dry-run` 预览计划和提示词，使用 `--states-only` 在标注前停止以控制费用，或使用 `--from-raw` 进行零 API 转换。
-   workload.json 字段说明（含义与格式）。完整带注释示例可参考 bailian-finetune Skill 中的 workload.json format。
-   `questions`（必填）：问题表，`id` 到 `{type, criteria, instructions?}` 的映射。`choice`：`criteria` 为 1–255 个“选项名称到描述”的对象；`score`：`criteria` 为 2–255 个等级描述的数组，按从低到高的顺序排列；`noul`：`criteria` 可选，仅支持 `"true"`/`"false"` 键。`instructions` 为可选自由文本。
-   `description`（生成时必填）：一句话描述输入业务数据，会被注入生成提示词。
-   `state_schema`（生成时必填）：输入字段名到非空示例值的映射；字段名会原样出现在每个生成的状态中。
-   `id_fields`（可选，默认 `["ticket_id"]`）：用于去重和续跑的状态键字段；值为记录 ID，不作为模型输入。
-   `axes`（可选）：画像轴名称到取值列表的映射，用于均衡生成。以问题 ID 命名的轴表示预期答案（score 轴使用从 0 开始的等级索引）；省略的轴会随机化。
-   `guidance`（可选）：业务规则，会被注入生成和标注提示词。
-   `difficulty_hints`（可选）：`clean` / `unknowable` 键可覆盖内置生成难度提示。
-   崩溃恢复：状态按批次追加，标签按行追加；使用 `--from-states` 加 `--resume-raw` 继续标注。原始标签保留教师概率，因此 `--from-raw` 可在不调用 API 的情况下按新的 `--target-temp` 重新推导目标。
-   输出 `<prefix>.train.jsonl` / `<prefix>.development.jsonl`（15% 为 development）、`<prefix>.manifest.json`（包含 workload sha256、标签平衡、生成器/教师一致性、用量）以及 `<out-dir>/raw` 下的原始教师标签。状态 Token 预算检查会被跳过（需要 Python transformers tokenizer）。
-   标注强制启用 `enable_search=false`，因此概率仅取决于 STATE。打乱 PRNG 与 Python `random.Random` 不同：相同种子仅在该 CLI 内可复现结果。请求超时使用全局 `--timeout`。

<a id="bl-dataset-split"></a>

### bl dataset split

在本地将带标签的决策 JSONL 切分为训练和验证文件（去重并按种子打乱，不调用 API）。无需鉴权。

**语法**

<a id="code-block-12"></a>

```bash
bl dataset split --input <path> [--out-dir <dir>] [--prefix <name>] [--seed <n>] [--dev-ratio <ratio>] [--workload <path>] [--id-fields <a,b>] [--schema decision]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--input <path>` | string | 是 | 要切分的带标签 JSONL 文件（使用 `-` 表示标准输入） |
| `--out-dir <dir>` | string | 否 | 输出目录（默认：output/custom） |
| `--prefix <name>` | string | 否 | 输出文件名前缀（默认：tickets） |
| `--seed <n>` | number | 否 | 可复现切分的打乱种子（默认：0） |
| `--dev-ratio <ratio>` | number | 否 | 验证集占比，取值 (0, 1)，记录数为 floor(n \* ratio)（默认：0.15） |
| `--workload <path>` | string | 否 | 用于读取去重 id\_fields 的 workload.json |
| `--id-fields <a,b>` | string | 否 | 以逗号分隔的记录 ID 字段，去重时忽略（覆盖 --workload） |
| `--schema <decision>` | string | 否 | 记录 Schema，目前仅支持 "decision"（state/questions） |

**示例**：切分带标签的决策 JSONL

<a id="code-block-13"></a>

```bash
bl dataset split --input labeled.jsonl
```

**示例**：指定输出目录和文件名前缀

<a id="code-block-14"></a>

```bash
bl dataset split --input labeled.jsonl --out-dir output/custom --prefix tickets
```

**示例**：使用 workload 去重字段并指定随机种子

<a id="code-block-15"></a>

```bash
bl dataset split --input labeled.jsonl --workload workload.json --seed 42
```

**示例**：预览切分结果

<a id="code-block-16"></a>

```bash
bl dataset split --input labeled.jsonl --dev-ratio 0.2 --dry-run
```

-   目前仅支持决策模型数据（state/questions 记录）；`--schema` 仅接受 `"decision"`。
-   去重时比较状态并忽略记录 ID 字段（来自 `--workload` 的 `id_fields`，默认 `ticket_id`，或 `--id-fields`）；出现重复状态会以用法错误中止。
-   至少需要 7 条记录，以确保两个输出文件均非空。
-   按种子打乱后，development 取 floor(n \* --dev-ratio) 条记录，其余进入 train。PRNG 与 Python `random.Random` 不同，相同种子仅在该 CLI 内复现切分结果。
-   在 `--out-dir` 下输出 `<prefix>.train.jsonl` 和 `<prefix>.development.jsonl`，随后使用决策训练 Schema 自检；`--dry-run` 仅预览计数，不写入文件。

<a id="bl-dataset-create"></a>

### bl dataset create

从本地文件创建评测数据集及其首个版本。需要 Console 鉴权。

**语法**

<a id="code-block-17"></a>

```bash
bl dataset create --name <name> --schema <schema> --file <path> [--description <text>] [--publish] [--no-validate]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <name>` | string | 是 | 数据集组名称 |
| `--description <text>` | string | 否 | 数据集组描述 |
| `--schema <eval-prompt-completion\|eval-chatml\|eval-vision\|eval-text-to-image\|eval-image-to-image\|eval-video-first-frame\|eval-video-first-last-frame>` | string | 是 | 评测集格式；决定 datasetGroupType 和接受的文件类型 |
| `--file <path>` | string | 是 | 本地评测集文件（.jsonl、.xls/.xlsx 或 .zip，取决于 --schema） |
| `--publish` | switch | 否 | 导入成功后立即发布首个版本；否则版本保持草稿状态直到执行 dataset publish |
| `--no-validate` | switch | 否 | 跳过上传前的本地格式校验 |
| `--console-region <region>` | string | 否 | Console 网关地域（例如 cn-beijing、ap-southeast-1） |
| `--console-site <site>` | string | 否 | Console 站点：domestic、international |
| `--workspace-id <id>` | string | 否 | 工作空间 ID（环境变量：BAILIAN\_WORKSPACE\_ID） |

**示例**：创建并发布文本评测数据集

<a id="code-block-18"></a>

```bash
bl dataset create --name qa-evaluation --schema eval-chatml --file ./evaluation.jsonl --publish --output json
```

-   \--schema 映射到控制台 datasetGroupType：eval-prompt-completion（2，.xls/.xlsx）；eval-chatml（17，.jsonl/.xls/.xlsx）；eval-vision（18，.zip）；eval-text-to-image（22，.zip）；eval-image-to-image（23，.zip）；eval-video-first-frame（19，.zip）；eval-video-first-last-frame（20，.zip）。
-   文件先按 dataset validate --schema 规则本地校验，再通过控制台 OSS post policy 上传；一次 create 调用同时创建组、首个版本并启动导入。服务返回的 payload 原样输出；可将版本的 datasetId 传给 dataset version --dataset-id --follow 等待导入和发布完成。
-   评测任务只接受已发布版本。--publish 设置 releaseAfterImport，使服务在导入后自动发布；否则需手动执行 dataset publish --dataset-id。
-   选定的工作空间会在业务请求前解析为 Console 身份，覆盖本次调用的 --console-switch-agent。解析失败会中止查询；dry-run 仅预览此步骤。

<a id="bl-dataset-publish"></a>

### bl dataset publish

发布一个数据集版本（releaseStatus 0 草稿 → 2 已发布）。需要 Console 鉴权。

**语法**

<a id="code-block-19"></a>

```bash
bl dataset publish --dataset-id <id>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--dataset-id <id>` | string | 是 | 控制台数据集版本 ID（datasetId），不是 file ID 或 datasetGroupId |
| `--console-region <region>` | string | 否 | Console 网关地域（例如 cn-beijing、ap-southeast-1） |
| `--console-site <site>` | string | 否 | Console 站点：domestic、international |
| `--workspace-id <id>` | string | 否 | 工作空间 ID（环境变量：BAILIAN\_WORKSPACE\_ID） |

**示例**：发布数据集版本

<a id="code-block-20"></a>

```bash
bl dataset publish --dataset-id <dataset-id>
```

-   发布为异步操作：版本会经过 releaseStatus 1（发布中）再到 2（已发布）或 3（失败）。使用 dataset version --dataset-id <id> --follow 等待完成。评测任务只接受已发布版本。
-   服务返回的 payload 原样输出；错误信息透传不做修改。
-   选定的工作空间会在业务请求前解析为 Console 身份，覆盖本次调用的 --console-switch-agent。解析失败会中止查询；dry-run 仅预览此步骤。

<a id="bl-dataset-list"></a>

### bl dataset list

列出已上传的数据集文件。需要 API Key 鉴权。

**语法**

<a id="code-block-21"></a>

```bash
bl dataset list [--page <n>] [--page-size <n>] [--purpose <name>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--page <n>` | number | 否 | 页码（默认：1） |
| `--page-size <n>` | number | 否 | 每页结果数（默认：10，最多：100） |
| `--purpose <name>` | string | 否 | 按用途筛选（例如 "fine-tune"、"evaluation"）。省略时列出全部。 |

**示例**：列出已上传的数据集文件

<a id="code-block-22"></a>

```bash
bl dataset list --purpose fine-tune
```

<a id="bl-dataset-get"></a>

### bl dataset get

获取单个数据集文件的详情。需要 API Key 鉴权。

**语法**

<a id="code-block-23"></a>

```bash
bl dataset get --file-id <id>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--file-id <id>` | string | 是 | 数据集文件 ID |

**示例**：获取数据集文件的详情

<a id="code-block-24"></a>

```bash
bl dataset get --file-id file-xxx
```

<a id="bl-dataset-groups"></a>

### bl dataset groups

列出 Console 数据集组。需要 Console 鉴权。

**语法**

<a id="code-block-25"></a>

```bash
bl dataset groups [--page <n>] [--page-size <n>] [--name <name>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--page <n>` | number | 否 | 页码（默认：1） |
| `--page-size <n>` | number | 否 | 每页条数（默认：10） |
| `--name <name>` | string | 否 | 按名称筛选（服务端过滤，传入前去除首尾空白） |
| `--workspace-id <id>` | string | 否 | 工作空间 ID（环境变量：BAILIAN\_WORKSPACE\_ID） |

**示例**：列出 Console 数据集组

<a id="code-block-26"></a>

```bash
bl dataset groups --page 2 --page-size 20
```

-   仅获取请求的当前页。records 包含数据集组列表，items 为服务端返回的查询总数。每个组的 datasets 仅为单版本预览，不是完整版本列表；使用 `dataset version --dataset-group-id` 获取该组的版本列表。

<a id="bl-dataset-version"></a>

### bl dataset version

按组列出版本或按 ID 查询单个版本详情。需要 Console 鉴权。

**语法**

<a id="code-block-27"></a>

```bash
bl dataset version (--dataset-group-id <id> | --dataset-id <id> [--include-status])
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--dataset-group-id <id>` | string | 否 | 按组列出 Console 数据集版本；与 `--dataset-id` 互斥 |
| `--dataset-id <id>` | string | 否 | Console 数据集版本 ID（非 API 文件 ID） |
| `--include-status` | switch | 否 | 同时查询导入/发布状态；仅与 `--dataset-id` 一起使用 |
| `--workspace-id <id>` | string | 否 | 工作空间 ID（环境变量：BAILIAN\_WORKSPACE\_ID） |

**示例**：按组列出数据集版本

<a id="code-block-28"></a>

```bash
bl dataset version --dataset-group-id example-group-id
```

**示例**：查询单个版本详情及状态

<a id="code-block-29"></a>

```bash
bl dataset version --dataset-id example-version-id --include-status --output json
```

-   `--dataset-group-id` 和 `--dataset-id` 必须且只能提供一个。`--include-status` 仅在指定 `--dataset-id` 时有效。
-   先用 `dataset groups` 获取 datasetGroupId，再用 `--dataset-group-id` 列出版本；从返回结果中取 datasetId，通过 `--dataset-id` 查询详情。fileId 属于文件/训练流程，不能替代 Console ID。

<a id="bl-dataset-delete"></a>

### bl dataset delete

通过 ID 删除数据集文件。需要 API Key 鉴权。

**语法**

<a id="code-block-30"></a>

```bash
bl dataset delete --file-id <id>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--file-id <id>` | string | 是 | 数据集文件 ID |
| `--yes` | switch | 否 | 确认执行此高风险操作 |

> **警告**
>
> 该操作会永久删除指定的数据集文件，且无法撤销。

**示例**：通过 ID 删除数据集文件

<a id="code-block-31"></a>

```bash
bl dataset delete --file-id file-id-xxx
```
