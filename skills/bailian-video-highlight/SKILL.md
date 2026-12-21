---
name: bailian-video-highlight
description: 长视频高光剪辑工作流（阿里云百炼 ASR 版）。把长视频、会议录像、课程、访谈、直播回放、产品演示拆成几个**可直接发布**的核心片段：先用 bl speech recognize 转写口播，修正常见口误/错词，按字幕时间轴选高光，再用 review-clip 体检片段自洽性（首尾整句、能独立看懂）并自动剔除片内长停顿、空等、扫码促销等废话句，最后用 ffmpeg 多段拼接 + 硬字幕烧进画面，可选出回顾页。当用户提出"长视频剪成几个高光片段""剪出来的片段能直接发""视频自动加字幕""把等待/废话剪掉""口播口误修正""按字幕挑片段""会议/课程录像出集锦"时使用。
---

# 长视频高光剪辑（百炼 ASR）

输入一条长视频，输出几条**带硬字幕的核心片段** + 一份字幕稿 + 一份修正报告。判片靠字幕，切片靠 ffmpeg，转写靠百炼 `bl speech recognize`。

## 百炼 CLI 依赖

下文的 `doctor` 自检已包含版本检查。安装后重新自检即可。

- 首次使用百炼 CLI 前，运行 `bl --version`。
- 若未安装，按[官方安装指引](https://bailian.aliyun.com/cli/install.md)安装，再运行 `bl --version` 验证。

## 产物

```
<workdir>/
  metadata.json          probe 结果（时长/分辨率/音轨，不需要 ffprobe）
  audio.mp3              16kHz 单声道，喂 ASR
  asr.raw.json           百炼原始结果（留档，不要手改）
  vocabulary.json        ★ bl speech vocabulary 建的热词表（id + 词表 + 目标模型）
  asr.json               规整后的转写（秒级时间戳 + 置信度）
  transcript.json        ★ 修正后的字幕稿，切片唯一依据
  corrections.md         ★ 修正报告 + 待确认清单
  corrections.model.json 模型/人工修正回填（可选）
  replacements.json      错词→正确词表
  outline.md             ★ 全片结构分析（自动切块 + 资产/对外引用，选片前先看）
  structure.json         结构分析的机器可读版本（给 validate/review 用）
  content_index.md       带时间戳的内容索引（逐句查阅用）
  clip_plan.json         ★ 选片计划（唯一事实源，含 spans / cuts / drop_sentences）
  clip_review.md         ★ 片段体检报告（边界是否自洽 + 停顿/废话剔除建议）
  clips/01.mp4 01.srt …  成品切片 + 字幕 + clips_manifest.json
  site/index.html        回顾页（可选）
```

标注 ★ 的三个文件是人工/模型判断的落点，其余都是脚本产物。

## 0. 先自检

```bash
python <skill_dir>/scripts/highlight_clip.py doctor
```

会报：ffmpeg 路径与是否有 `subtitles`(libass) / `drawtext` 滤镜、ffprobe 是否存在（可选）、`bl` 版本与鉴权状态。

- 没有 ffmpeg → 先装。脚本会兜底用 `imageio-ffmpeg` 自带的静态版，但它**不含 ffprobe**（脚本能用 `ffmpeg -i` 解析时长，所以能跑）。
- 调 `bl` 前按 `bailian-protocol` 走一遍：确认用户同意用百炼、检查版本预检、命令加调用归因（`BAILIAN_SKILL_NAME`）。ASR 要花钱，长视频先估算。

## 1. 建工作目录

```bash
python <skill_dir>/scripts/highlight_clip.py init --output <workdir> --scenario highlight
```

生成 clip_plan 骨架、选片提示词（`prompts/select-highlights.md`）、`replacements.json`、`corrections.model.json`、目录说明。

`--scenario` 取 `highlight|meeting|course|live|report`，决定选片标准（见 `references/clip-plan-schema.md`）。

## 2. 探元数据

```bash
python <skill_dir>/scripts/highlight_clip.py probe <video> --output <workdir>/metadata.json
```

有 ffprobe 走 ffprobe，没有就走 `ffmpeg -i` 解析。重点看 `duration` 和 `has_audio`：**没有音轨就不用往下走了**，先让用户补音轨。

## 3. 抽音频 + 转写

### 3.0 先建热词表（专有名词全靠它）

```bash
python <skill_dir>/scripts/highlight_clip.py vocabulary \
  --model fun-asr --prefix hl1110 \
  --terms "百炼,Agents API,MCP,CLI,CosyVoice,Qoder,Playground,Managed Agent,Token Plan" \
  --replacements <workdir>/replacements.json \
  --output <workdir>/vocabulary.json
```

背后是 `bl speech vocabulary create --model … --prefix … --words-file …`，产出 `vocabulary.json`（含 `vocabulary_id`）：

```json
{"model": "fun-asr", "prefix": "hl1110", "vocabulary_id": "vocab-hl1110-…", "words": {"百炼": 4, "MCP": 4}}
```

要点：

- **`--model` 必须和后面 `asr --model` 完全一致**，否则 bl 静默忽略这张表（脚本会先比对 `vocabulary.json` 里的 model）。
- 热词写**说话人真的会说的词**（"MCP"、"CosyVoice"、"Qoder"、"借火"），写主题描述没用；权重 4 起，别全设 5。
- 一个账号最多 10 张表、更新间隔 ≥5 分钟，所以别每跑一次就建一张，改内容用 `bl speech vocabulary update`。
- `bl speech vocabulary list --output json` 可以看已有表（脚本 `vocabulary --list`）。
- **`--context` 不是万能**：只对 Qwen-Audio-3.0-ASR-Flash / Fun-ASR-Flash 生效；用 `fun-asr` 时脚本会提示改用热词表。

实测（fun-asr，75 秒片段）：加表后 `ncp 工具` → `M C P 工具`，`fix-transcript` 会把 `M C P` 合回 `MCP`。
副作用也要认：热词会改变邻近词的识别（同一段里 `生图`→`申图`），所以加完热词**要重跑一遍 `fix-transcript` 并抽查**。


```bash
python <skill_dir>/scripts/highlight_clip.py extract-audio <video> --output <workdir>/audio.mp3

python <skill_dir>/scripts/highlight_clip.py asr \
  --audio <workdir>/audio.mp3 \
  --out <workdir>/asr.json \
  --duration <metadata.json 里的 duration> \
  --model fun-asr \
  --vocab-file <workdir>/vocabulary.json    # 自动取 vocabulary_id
```

一条命令 `auto` 可以把 2–3 步串起来（不含选片）：

```bash
python <skill_dir>/scripts/highlight_clip.py auto <video> --workdir <workdir> \
  --context "百炼 Fun-ASR Agent Skill"
```

要点：

- **模型必须返回时间戳**。`fun-asr` / `*-filetrans` / `paraformer-*` 有句级时间戳；`qwen3-asr-flash` 这类同步模型不给时间戳，本流水线的核心（按句子边界切片、按句子生成字幕）就废了。脚本会直接报错提示换模型。
- **热词**优先用 `--context`（Fun-ASR-Flash / Qwen-Audio-3.0-ASR-Flash）或 `--vocabulary '{"百炼":4}'`；要跨多次请求复用热词再建 vocabulary（`--vocabulary-id`，model 必须与 `--model` 完全一致，否则静默失效）。
- 多个说话人加 `--diarization --speaker-count N`，句子会带 `speaker` 字段。
- **超过 1 小时**建议分段跑，避免单次任务过大：

```bash
python <skill_dir>/scripts/highlight_clip.py split-audio --audio <workdir>/audio.mp3 \
  --output-dir <workdir>/segs --segment-seconds 1800
python <skill_dir>/scripts/highlight_clip.py asr-batch --audio-dir <workdir>/segs \
  --out <workdir>/asr.json --context "…"
```

`asr-batch` 会按累计时长把各段拼回**全片绝对时间轴**，并把被切段切断的半句话合并回一句。

## 4. 口误 / 错词修正（这一步必须有模型参与）

```bash
# 4.1 先跑确定性规则（词表替换、口水词、重复词、标点）
python <skill_dir>/scripts/highlight_clip.py fix-transcript \
  --asr <workdir>/asr.json --out <workdir>/transcript.json --report <workdir>/corrections.md \
  --replacements <workdir>/replacements.json --drop-fillers \
  --terms "Fun-ASR,ASR,Agent"

# 4.2 读 corrections.md 的「待人工/模型确认」，逐条判断后写 corrections.model.json
# 4.3 回填并复跑（规则会再跑一遍，模型修正优先级最高）
python <skill_dir>/scripts/highlight_clip.py fix-transcript \
  --asr <workdir>/asr.json --out <workdir>/transcript.json --report <workdir>/corrections.md \
  --replacements <workdir>/replacements.json --drop-fillers --apply <workdir>/corrections.model.json
```

判断规则（口误修正的边界）：

| 该改 | 不该改 |
|---|---|
| 明显同音错字：「放ASR」→「Fun-ASR」、「云里雾里」被识别成「云里物理」 | 口语重复但真实的语气：「我们，我们再看一遍」 |
| 自我纠正的残留：「这个是蓝色的，不对，是深蓝色」→ 只留「这个是深蓝色」 | 会改变原意的删改（宁可保留并标 `suspicious`） |
| 术语、人名、产品名按 `replacements.json` + `--terms` 统一 | 为了通顺而重写句子——字幕要和口型对得上 |
| 口水词（嗯/那个/就是说）在 `--drop-fillers` 下删除 | 删除有信息量的停顿词（「但是」「所以」） |

写了模型修正就**必须写 reason**，它会进 `corrections.md` 供人复核。格式见 `references/asr-and-correction.md`。

## 4.5 全片结构分析（选片前必做）

```bash
python <skill_dir>/scripts/highlight_clip.py outline --transcript <workdir>/transcript.json \
  --output <workdir>/outline.md --structure <workdir>/structure.json
```

按 ≥8 秒停顿 + 话题切换词把全片自动切成候选块，每块给出：时间、类型猜测（概念/演示/社群/收尾）、首尾句、
**资产句**（这一块里播了视频/展示了页面/生成了报告）、**对外引用句**（这一块在指别处的视频/案例/报告）。

你要做的三件事：

1. 给每块写一句话 `topic`（说清这块在讲什么）；
2. 找出**同一条片子的多个块**——同一案例的需求/过程/结果，常被答疑、促销、别的主题隔开；
3. 把「对外引用」串起来：A 块说「开头那段视频」，就把那段资产所在的块一起并进这条片子的 `spans`。

```bash
# 切细一点，方便看清结构
python <skill_dir>/scripts/highlight_clip.py outline --transcript transcript.json --block-gap 4 --min-block 15

# 加上画面：对每个带资产的块抽一帧，用 bl vision describe 记下「这一块屏幕上是什么」
python <skill_dir>/scripts/highlight_clip.py outline --transcript transcript.json \
  --vision --video <video>
```

`--vision` 会在 `structure.json` 每块加 `screen` 字段，并把结果写进 `outline.md` 的「画面记录」小节，例如：

> 块 22（01:09:59）：软件界面中嵌入视频播放画面，正在播放身穿阿根廷 9 号球衣的球员站在绿茵场上，画面显示比分 0:1、时间 38:42

这样「这块到底有没有播成片/是否只是讲师机位」有机器证据，不用靠猜；跨块的「开头那段视频」也能对上具体是哪个块。

## 5. 建索引 + 选片

```bash
python <skill_dir>/scripts/highlight_clip.py index \
  --transcript <workdir>/transcript.json --output <workdir>/content_index.md --group 120
```

然后**你（Agent）来做选片**，不要写规则脚本：

1. 先读 `content_index.md`（粗读）+ 需要精确定位时读 `transcript.json`（秒级时间戳 + `suspicious` 标记）。
2. 按 `prompts/select-highlights.md` 的提示词选 3–8 个片段（1–2 小时视频），写 `clip_plan.json`。
3. 可选：`frames` 抽帧确认画面（体育/演示/无口播段必须看帧）。

```bash
python <skill_dir>/scripts/highlight_clip.py frames <video> --output-dir <workdir>/frames --interval 30
```

选片硬约束（脚本会校验）：单段片段 20–120 秒、首尾取**整句边界**、相邻片段不重叠、`title/summary/reason` 非空。

### 先分「单元」，再定时间轴（最重要）

**一个片段 = 一条能独立发布的片子**：一个完整案例 / 一个完整论点 / 一次完整演示。

同一案例在录播里常常散落在几处（30 分钟前讲需求、10 分钟前看召回、最后开箱），这时**不要拆成三条**，用 `spans` 把它们拼成一条：

```json
{
  "title": "音视频知识库：从一句需求到自己生成一页解说报告",
  "spans": [[3092.03, 3182.39], [4199.06, 4268.57], [4431.0, 4492.83]],
  "start": 3092.03,
  "end": 4492.83
}
```

- `spans` 是**保留区间**（绝对源时间，按顺序），中间的空等、别的话题整段丢掉；`cut` 会按段拼接成一条片子（每段一个 `-ss/-t` 输入，只解码要留的部分）。
- `start/end` 只当首尾显示用，脚本以 `spans` 为准。
- **一个案例只出一条 highlight**。拆成三条的后果：观众点开其中任一条都缺前因或缺结果。
- 判断标准：把这条片子单独发给没看过原片的人，他能不能完整看懂前因后果。
- 源片跨度可以几十几分钟，成片建议 ≤ 5 分钟；超过就说明可以拆成两条**各自完整**的片子（例如「怎么召回素材」+「成品长什么样」）。
- 如果两段间隔不到 60 秒，中间多半没别的内容，合成一段就好（`review-clip` 会提醒）。
- **`spans` 按写入顺序拼接**，可以不是源片时间顺序：把后面的成品视频当片头 hook 就写成 `[[成品片段时间], [讲解时间]]`。
- 片段里播了**自带字幕的成片**时，用 `sub_exclude_spans`（绝对源时间）压掉我们的字幕，避免两层字幕打架：
  `"sub_exclude_spans": [[1913.2, 1941.0]]`。
- 片段里那句「也就是我们开头会看到的视频」如果**素材已经并进 spans**，把句子 id 写进 `refs_resolved`，体检就不再报它：
  `"refs_resolved": [149]`。

### 内容自洽

- 首句必须是**能独立起头**的完整句：不要落在「然后…」「那…」「所以…」「其实…」这种半截话上，往前补一句铺垫。
- 尾句必须**收得住**：不要停以「以及」「然后」「或者」「的」结尾的句子，往后接一句收口。
- 一个片段至少 3 句、剔除停顿/废话后仍有 15 秒以上；讲完一个完整的小论点或一次完整演示。
- 多段拼接的片段（`spans`）成片 15–300 秒；超过 300 秒就该拆成两条各自完整的片子。
- 等待、空跑、扫码进群、双十一促销、看进度、切镜头这类句子不用手动避让，`review-clip` 会挑出来。

```bash
python <skill_dir>/scripts/highlight_clip.py validate-plan <workdir>/clip_plan.json \
  --metadata <workdir>/metadata.json
```

校验不过就别切，先改时间轴。重叠只警告——除非用户要蒙太奇。

## 6. 片段体检 + 切片 + 烧字幕

### 6.1 体检（必做，决定成品能不能直接发）

```bash
python <skill_dir>/scripts/highlight_clip.py review-clip \
  --plan <workdir>/clip_plan.json --transcript <workdir>/transcript.json \
  --output <workdir>/clip_review.md
```

逐片段给出三类结论，先看报告再决定写不写：

| 结论 | 含义 | 处理 |
|---|---|---|
| `start → …` / `end → …` | 开头是「那…/然后…」半截话、或指代前文（刚才/刚打开），或结尾悬在「以及/的」/枚举没列完 | 认可就 `--write` 回填，脚本会把边界扩到整句 |
| `⚠️ 单独看会困惑` | 片段里出现「开头那段视频」「前面那个案例」这类**指向片外**的话 | 把被引用的素材并进 `spans`，或用 `drop_sentences` 剔掉这句 |
| `cuts 12:34–12:36 停顿 3.1s` | 句间长停顿、空等 | 默认 `cut --trim-silence 1.5` 已自动切；写进 plan 才能手改 |
| `drop_sentences: [17, 52]` | 整句废话（稍等 / 扫码进群 / 促销 / 看进度） | 整句剔除，字幕也不会留 |

```bash
# 认可体检建议就一次性回填（start/end/cuts/drop_sentences 全写回 plan）
python <skill_dir>/scripts/highlight_clip.py review-clip --plan <workdir>/clip_plan.json \
  --transcript <workdir>/transcript.json --output <workdir>/clip_review.md --write

# 再带画面：每段的片头、片尾、每个接头各抽一帧 describe，确认「片头画面」和口播对得上
python <skill_dir>/scripts/highlight_clip.py review-clip --plan <workdir>/clip_plan.json \
  --transcript <workdir>/transcript.json --output <workdir>/clip_review.md --vision --video <video>
```

体检抓不到「跑题、重复解释、同一件事说三遍」——这类靠你自己读 `transcript.json`，手工在对应片段加一条 `cuts`：

```json
"cuts": [[1248.0, 1266.5]]
```

### 6.2 切片

```bash
python <skill_dir>/scripts/highlight_clip.py cut <video> \
  --plan <workdir>/clip_plan.json \
  --transcript <workdir>/transcript.json \
  --output-dir <workdir>/clips \
  --sub-mode burn --max-chars 18 --font "Microsoft YaHei" --font-size 13 --margin-v 40
```

- **默认会切掉句间停顿**：`--trim-silence 1.5`（超过 1.5s 的静默直接跳掉，两侧各留 `--hold/2`≈0.15s）；`--trim-silence 0` 才是「整段保留」。
- 片段因此变成**多段拼接**：脚本按保留段 `trim/atrim + concat` 一次编码搞定（`spans` 给的每段一个输入，源片中间的大段内容不会被解码），字幕按段重建并平移到成片时间轴，不会错位。
- `clips_manifest.json` 里每段都带 `spans`（计划的保留区间）、`segments`（实际保留了哪些源片区间）、`removed_sec`（段内剔除多少秒）、`duration`（成片真实时长）。
- 先 `--dry-run`：它会打印每片的「原窗口 → 成片时长（保留几段 / 拼接几段，剔除多少秒，几条字幕）」，确认再真切。

字幕规则（脚本已实现）：每行 ≤ `--max-chars`，英文/数字术语整词不拆（`Agents API` 不会被切成两行），优先断在标点，行首不留标点，**每条最多两行**；一句话尾块只剩几个字时会自动收窄行宽重排，避免出现「础数据。」这种孤字条。

- `--sub-mode burn`（默认）硬字幕烧进画面，`soft` 走字幕轨（可关），`none` 纯净片。
- **源片自带上字幕时别烧**：加 `--auto-sub-mode`，脚本会先让 `bl vision describe` 看一眼源片画面底部有没有已烧好的字幕，
  有就自动改走 `none`（否则成片里会出现两层字幕，一粗一细叠在一起）。
- 需要卡点更准用 `-ss/-to` 放在 `-i` 前 + 重编码（脚本默认如此）。

产物：`clips/NN.mp4` + `clips/NN.srt` + `clips/clips_manifest.json`（含每片段标题/摘要/起止/段数/剔除秒数/字幕条数/体积）。

### 6.3 单点画面核查（可选）

```bash
python <skill_dir>/scripts/highlight_clip.py vision --video <video> --times 1930,885,1440 \
  --output-dir <workdir>/vision_frames
```

逐点抽帧 → `bl vision describe`（Qwen-VL）→ 写 `vision_frames.json/.md`。用在两种场景：
核对「这句说『开头那段视频」究竟是哪段素材」，以及交付前确认某个时间点的画面是不是你想的那一屏。

## 7. 回顾页（可选）

```bash
python <skill_dir>/scripts/highlight_clip.py page \
  --plan <workdir>/clip_plan.json --clips-dir <workdir>/clips \
  --output <workdir>/site/index.html --source-video <video>
```

左侧主播放器 + 右侧片段列表，点列表切片段，下方显示标题/摘要/理由/原话/评分/时间码。路径用相对路径，整个 `site/` 可直接托管。

## 8. 交付前自检

- [ ] 每个 `clips/*.mp4` 非空，能播，时长与 `clips_manifest.json` 里的 `duration` 一致（±0.2s）
- [ ] **片中没有等待/空跑/看进度/扫码进群这类废话**：听一遍开头、中间切口、结尾三处
- [ ] **切口不刺耳**：拼接点上的词是完整的，没有半个字被削掉（`segments` 的边界都落在句子前后 0.15s）
- [ ] **每个片段单独拿出来能看懂**：首句不需要前情提要，尾句把话说完了
- [ ] 画面里能看到字幕，且**没有出现上一句残留**，也没有「础数据。」这种孤字条
- [ ] 字幕文字与 `transcript.json` 一致，没有把 `[Music]`、无意义标点烧上去
- [ ] `corrections.md` 里的 `suspicious` 都有结论，或明确告诉用户「这几句没把握」
- [ ] 告诉用户：字幕是**硬字幕（burn-in）**，改字要重切；停顿切除意味着**画面有跳切**，介意就给 `--trim-silence 0`

## 常见坑

| 现象 | 原因 / 处理 |
|---|---|
| 专有名词错一片（ncp / COI / Q的CN） | 没建热词表：`vocabulary` + `asr --vocab-file`；`--context` 对 `fun-asr` 无效 |
| 字幕里出现「M C P」「A P I」 | 热词生效后 ASR 把缩写念开：`fix-transcript` 已自动合并，手改就改 `replacements.json` |
| 加了热词反而别处变差 | 热词会扰动邻近词：权重别拉满（4 够）、只放真正会说的词、加完重跑 `fix-transcript` 抽查 |
| 不知道某段画面到底是不是成片 | `outline --vision` / `vision --times` 让 `bl vision describe` 说一遍 |
| 同一个案例被切成好几条，每条都不完整 | 选片时按时间戳切而不是按「单元」切：用 `spans` 把散落的几段合成一条 highlight |
| 片段里说「开头那段视频」但片子里没有 | 用 `outline` 的「对外引用」列找到资产块并进 `spans`，或剔掉那句话 |
| 片段里出现两层字幕 | 源片本身带字幕 → `cut --auto-sub-mode`（或 `--sub-mode none`）；只是某段素材自带 → `sub_exclude_spans` |
| 开头说「刚打开的那个 Agent」观众没看到 | 起点往前补到「打开/选中」那一步（`review-clip` 会报「指向观众看不到前文」） |
| `spans` 报错「与上一段重叠或没按时间排序」 | spans 必须是绝对源时间且升序不重叠 |
| 成片时长 3 分钟以上觉得拖 | 说明该拆成两条各自完整的片子，而不是把一条拉长 |
| 成品里还留着「稍等一下」「还在跑」 | 没跑 `review-clip`，或没加 `--write` 回填 `drop_sentences` |
| 片段中间有大段空等画面 | `--trim-silence` 太大 / 被设成 0；默认 1.5s，可降到 1.0 |
| 切口很跳、听感断裂 | `--trim-silence` 太小或 `--hold` 太小；调到 1.5–2.0 / 0.3–0.5 |
| 片段开头像半截话 | `review-clip` 提示过 `start →`，没回填；手动把 `start` 往前挪一句 |
| 字幕出现「础数据。」这种孤字条 | 折行把长句切出了 3 行且尾块太短；已由 `_wrap_groups` 收窄行宽兜，仍出现就调小 `--max-chars` |
| `subtitles=` 报 `No option name near` | 路径里有单引号（如 `xu'jing`）被 filtergraph 吃掉；脚本固定用 `cwd=clips` 的相对文件名，自定义命令照做 |
| `ASR 结果里没有带时间戳的句子` | 用了同步 flash 模型，换 `fun-asr` / `*-filetrans` |
| `当前 ffmpeg 没有 subtitles 滤镜` | 装完整版 ffmpeg（gyan.dev essentials / homebrew / apt 均可），别用精简构建 |
| 字幕是方块/乱码 | `--font` 换成系统里有的中文字体（Windows `Microsoft YaHei`，macOS `PingFang SC`，Linux `Noto Sans CJK SC`） |
| 字幕太小/太大 | `--font-size`（默认 13）是 libass 384×288 坐标系下的值，实际像素 ≈ 字号×视频高/288；1080p 用 12–14（≈45–52px），4K 翻倍 |
| 字幕超出画面 | 减小 `--max-chars`，或调 `--margin-v` |
| 切出来的音频卡顿 | `-ss` 精度问题；脚本已用重编码，若自定义命令请保持 `-ss` 在 `-i` 之前 |
| 时间轴整体偏移 | 用了分段 ASR 但没走 `asr-batch`（普通 `asr` 只认单文件，不会加偏移） |
| 中文乱码在 Windows 控制台 | Python 侧已 `reconfigure(utf-8)`；被其他程序调用时设 `PYTHONIOENCODING=utf-8` |

## 不要做

- ❌ 不要用同步 ASR 模型跑这条流水线（没时间戳 = 整条链断）
- ❌ 不要让模型"顺手润色"字幕文案（字幕必须能和口型对上）
- ❌ 不要在未跑 `validate-plan` 的情况下切几十个片段（错误时间轴会放大成几十个废片）
- ❌ 不要跳过 `review-clip` 直接切——等待/空跑/扫码促销句子会原样留在成片里
- ❌ 不要把同一个案例按时间戳拆成多条 highlight——那是碎片，不是片子
- ❌ 不要跳过 `outline` 直接选片——不知道块之间的引用关系，就会切出「没头没尾」的片段
- ❌ 不要把 `asr.raw.json` 当事实源改（要改改 `corrections.model.json`，便于复现）
- ❌ 不要为了「完整」把片段拉到 3 分钟以上——超过 120 秒就该拆成两条

## 参考

- `references/clip-plan-schema.md` — clip_plan.json 契约（含 `cuts` / `drop_sentences`）+ 各场景打分标准
- `references/asr-and-correction.md` — ASR 参数、热词、长音频分段、口误修正格式与实例
- `references/subtitle-and-ffmpeg.md` — 字幕时间轴规则、多段拼接、样式、burn/soft 取舍、验收方法
- `assets/sample_clip_plan.json`、`assets/replacements.sample.json`