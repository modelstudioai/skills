# ASR 与口误修正

## 1. 命令与参数

```bash
bl speech recognize --url <local.mp3|url> --out result.json --output json \
  --model fun-asr --language zh \
  --context "百炼 Fun-ASR Agent Skill"      # 或 --vocabulary '{"百炼":4}'
```

脚本封装的等价命令：

```bash
python highlight_clip.py asr --audio audio.mp3 --out asr.json --duration 5400 \
  --model fun-asr --context "…" [--diarization --speaker-count 2]
```

### 模型选择

| 模型 | 时间戳 | 适用 |
|---|---|---|
| `fun-asr`（默认） | ✅ 句级 | 长录音、可复用、异步任务 |
| `*-filetrans` 系列 | ✅ | 更长的音频、需要说话人分离 |
| `paraformer-*` | ✅ | 中文会议、可用热词表 |
| `qwen3-asr-flash` / `fun-asr-flash*` | ❌（多数只回文本） | 短音频、低延迟 —— **本流水线不要用** |

判定依据：只要 `transcripts[].sentences[]` 里没有 `begin_time/end_time`，脚本就报错退出。

### 输出结构（fun-asr，实测）

```json
{
  "transcripts": [
    {
      "channel_id": 0,
      "text": "整段文本",
      "sentences": [
        {"begin_time": 160, "end_time": 6160, "text": "……", "sentence_id": 1,
         "words": [{"begin_time": 160, "end_time": 440, "text": "大家", "confidence": 1}]}
      ]
    }
  ],
  "properties": {"original_duration_in_milliseconds": 10704}
}
```

时间是**毫秒**。脚本会按总时长自动判定毫秒/秒（`> duration*1.5` 视为毫秒），转成 `asr.json`：

```json
{"duration": 10.7, "model": "fun-asr",
 "sentences": [{"id": 1, "start": 0.16, "end": 6.16, "text": "……", "confidence": 1.0}]}
```

### 热词怎么给

| 手段 | 生效模型 | 备注 |
|---|---|---|
| `--context "词1 词2"` | Qwen-Audio-3.0-ASR-Flash、Fun-ASR-Flash | 400 字上限，**必须写目标词本身**，写主题描述几乎无效 |
| `--vocabulary '{"百炼":4}'` | Qwen-Audio-3.0-ASR-Flash 系列 | 权重 1–5，**从 4 起**，全设 5 会互相压制 |
| `--vocabulary-id` | Fun-ASR / Paraformer | 需先 `bl speech vocabulary create`，`--model` 必须完全一致否则静默失效 |

长视频里专有名词错一次会错一片，**先花 30 秒列 10–20 个热词**比后面修字幕省事。

### 长音频分段

> 1 小时以上建议分段，避免单任务过大、失败重跑成本高。

```bash
python highlight_clip.py split-audio --audio audio.mp3 --output-dir segs --segment-seconds 1800
python highlight_clip.py asr-batch --audio-dir segs --out asr.json --context "…"
```

`asr-batch` 读 `segs/parts.json` 的 `offset`（累计时长）把每段句子平移到**全片绝对时间轴**，并把「前句没有句末标点且后句紧接（<1s）」的两句合并回一句——被硬切的半句话就是这样救回来的。

分段副作用：切口处的词可能被截断，靠上面的合并逻辑兜；切口尽量选在 1800s 这种整数边界，避开人声密集区。

## 2. 修正流程

```bash
# 规则修正
python highlight_clip.py fix-transcript --asr asr.json --out transcript.json \
  --report corrections.md --replacements replacements.json --drop-fillers --terms "Fun-ASR,ASR"

# 模型修正（读 corrections.md 后写）
python highlight_clip.py fix-transcript --asr asr.json --out transcript.json \
  --report corrections.md --replacements replacements.json --drop-fillers \
  --apply corrections.model.json
```

### replacements.json（错词表）

```json
{
  "放ASR": "Fun-ASR",
  "云里物理": "云里雾里",
  "可辣": "Claude",
  "海螺": "Hello"
}
```

也接受 `[{"from": "...", "to": "..."}]` 形式。字面替换，不做正则。

### corrections.model.json（模型修正）

```json
{
  "corrections": [
    {"sentence_id": 12, "text": "这个是深蓝色的。", "reason": "原句自我纠正后残留『不对，是深蓝色』，按口误处理只留结论"},
    {"sentence_id": 47, "text": "百炼的 Fun-ASR 支持长录音转写。", "reason": "『放ASR』为同音错词"}
  ]
}
```

也可以写成 `{"12": {"text": "...", "reason": "..."}}`。**`reason` 必填**，会进 `corrections.md`。

### 规则会自动做的事

- 词表替换（逐条记录到报告）
- `--drop-fillers`：删 嗯/呃/额/啊/哦/诶/那个/这个/就是说/然后呢/就是
- 重复词合并：`然后然后然后` → `然后`（连续 2 次以上同词）
- 标点规整：连续逗号、句末补句号

### 会被标记 `suspicious` 的情况

| 标记 | 含义 | 建议动作 |
|---|---|---|
| 中英混排… | 出现不在 `--terms` 里的拉丁词 | 术语就加进 `--terms`/词表，不是术语就改 |
| 含数字 | 数字读法/单位可能错 | 对照上下文核（「一千五」/「1500」） |
| 连续重复字 | 疑似口误或 ASR 抖动 | 看原句，删重复或改词 |
| ASR 置信度低 | 该句词级置信度均值 < `--min-confidence` | 优先人工/模型复核 |

`corrections.md` 是给人看的：上半是已改（原句/新句/来源/理由），下半是待确认清单。**待确认项必须逐条给结论**，不能直接交付。

## 3. 口误修正的边界（重要）

改字幕的目的是「让观众看懂，同时不脱离口型」，不是把口播重写成文章。

✅ 该改：

- 同音/近音错词：「放ASR」→「Fun-ASR」、「云里物理」→「云里雾里」
- 自我纠正的残留：「这个是蓝的，不对，是深蓝」→「这个是深蓝的」
- 术语统一：全片「agent / Agent / 智能体」统一一种写法
- 口水词、结巴、「呃……那个……」

❌ 不要改：

- 有信息量的语气词（「但是」「所以」「其实」）
- 真实的重复（强调用）：「非常非常关键」
- 为通顺而改写句式 —— 观众会发现字幕和口型不同步
- 补全口播没说出的内容（哪怕是正确的）

拿不准就**保留原文 + 标 suspicious + 在交付说明里点出来**，这比悄悄改错更专业。