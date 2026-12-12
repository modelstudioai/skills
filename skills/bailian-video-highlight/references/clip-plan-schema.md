# clip_plan.json 契约

切片脚本只认这个文件。时间单位是**秒**（也接受 `HH:MM:SS` / `MM:SS`）。

## 结构

```json
{
  "scenario": "highlight",
  "source_title": "视频标题",
  "summary": "整条视频一段话概述。",
  "segments": [
    {
      "start": 0,
      "end": 120,
      "title": "开场与背景",
      "summary": "这段讲了什么",
      "topics": ["话题A"],
      "importance": 3
    }
  ],
  "highlights": [
    {
      "start": 305.2,
      "end": 365.8,
      "title": "独立成标题的片段名",
      "summary": "片段里发生了什么",
      "reason": "为什么值得看",
      "score": 92,
      "tags": ["demo"],
      "quote": "片段的代表原话（来自 transcript.json，不要自己编）",
      "takeaways": ["要点一"],
      "speaker": "可选，多人节目用",
      "spans": [[305.2, 365.8], [1180.4, 1246.9]],
      "cuts": [[318.4, 324.9], [340.1, 341.6]],
      "drop_sentences": [42, 47]
    }
  ]
}
```

必填：`scenario`、`source_title`、`highlights[]`（每项 `start/end/title/summary/reason`）。
`segments` 只用于粗粒度索引，可有可无。
`score`、`tags`、`quote`、`takeaways` 不进校验，但回顾页会展示。

### 跨时间段拼接：`spans`（一个案例 = 一条片子）

同一案例在录播里散落几处时，用 `spans` 给**多个保留区间**，中间的内容整段丢掉：

```json
{
  "title": "音视频知识库：从一句需求到自己生成一页解说报告",
  "spans": [[3092.03, 3182.39], [4199.06, 4268.57], [4431.0, 4492.83]],
  "start": 3092.03,
  "end": 4492.83
}
```

| 字段 | 单位 | 规则 |
|---|---|---|
| `spans` | 绝对源时间 `[[起, 止], …]` | **按写入顺序拼接**（可以不是时间顺序，用来把成品视频当片头）；两两不重叠；每段不建议短于 6s；给了 spans 就忽略 start/end |
| `refs_resolved` | 句子 id 数组 | 片段里「开头那段视频」这类引用的素材已经并进 spans，体检时不再报这几句 |
| `sub_exclude_spans` | 绝对源时间 `[[起, 止], …]` | 这段素材自带字幕（成片/成品视频），不叠我们的字幕 |
| `start` / `end` | 秒或 `HH:MM:SS` | 可选；建议写成 `spans[0][0]` / `spans[-1][1]` |

- 源片跨度可以很长（几十几分钟），成片建议 **≤ 5 分钟**；超过就拆成两条各自完整的片子。
- 切片时每段一个 `-ss/-t` 输入再 `concat`，中间那十几分钟不会被解码。
- 校验规则：spans 重叠/错序 = 错误；单段 < 6s = 警告；相邻保留段间隔 < 60s = 警告（应该合成一段）；成片 > 300s = 警告。

### 结构分析：`outline` 与 `structure.json`

```bash
python highlight_clip.py outline --transcript transcript.json --output outline.md --structure structure.json
```

`outline.md` 把全片切成候选块并标出「资产句」「对外引用句」，`structure.json` 里每块形如：

```json
{"id": 22, "start": 4199.06, "end": 4268.57, "kind": "演示/资产", "topic": "",
 "asset_ids": [521, 527], "ref_ids": [], "wait_sentences": 2}
```

选片前先看它：**同一条片子的块往往被答疑/促销隔开**，把它们合成一条 `spans` 片段，而不是切成几条碎片。

### 片内剔除：`cuts` 与 `drop_sentences`

| 字段 | 单位 | 作用 |
|---|---|---|
| `cuts` | 绝对源时间 `[[起, 止], …]` | 从片段里挖掉的区间：长停顿、空等、跑题、重复解释 |
| `drop_sentences` | `transcript.json` 的句子 id | 整句剔除（字幕也不会留），适合「稍等一下」「扫码进群」这类废话 |

两个都**只能缩短片段**，不能超出 `start/end`。`review-clip --write` 会自动把这两项写进 plan：

```bash
python highlight_clip.py review-clip --plan clip_plan.json --transcript transcript.json \
  --output clip_review.md --write
```

不需要手写也能跑：`cut --trim-silence 1.5` 会自己切掉 >1.5s 的句间停顿。写进 plan 的好处是**可改、可复现**。

## 校验规则（`validate-plan`）

| 规则 | 级别 |
|---|---|
| `end > start` | 错误 |
| `end <= 视频时长` | 错误 |
| 片段长度 `>= 3s` | 错误（低于 3 秒基本没法看） |
| 片段长度 `<= 300s` | 警告 |
| `title / summary / reason` 非空 | 错误 |
| 相邻片段时间重叠 | 警告 |
| `score` 缺失 | 警告 |

### 加上 `--transcript` 后的「能不能直接发」校验

```bash
python highlight_clip.py validate-plan clip_plan.json \
  --metadata metadata.json --transcript transcript.json
```

| 规则 | 级别 |
|---|---|
| 区间内没有任何字幕句子 | 错误 |
| 剔除停顿/废话后 < 15s | 错误（太碎，没法独立发） |
| 剔除后 > 150s | 警告（考虑拆成两条） |
| `start`/`end` 与句边界偏差 > 0.35s | 警告（切在半句上） |
| 首句以「然后/那/所以/其实/呢…」开头 | 警告（缺铺垫，往前补一句） |
| 尾句以「以及/然后/的/给…」结尾或无标点 | 警告（没收住，往后接一句） |
| 含废话/等待句 | 警告（跑 `review-clip --write`） |
| 片段少于 3 句 | 警告（信息量可能不够） |
| `spans` 重叠或未按时间排序 | 错误 |
| `spans` 单段 < 6s | 警告（碎片凑不成素材） |
| 相邻保留段间隔 < 60s | 警告（合成一段即可） |
| 多段拼接后成片 > 300s | 警告（拆成两条完整片子） |

> 「独立成片」的验收标准：**把这段单独发给没看过原片的人，他能听懂是在讲什么、结论是什么**。首句不需要前情，尾句不吊着。

**建议区间是 20–120 秒**：默认值偏严（`--min-len 3`）只是因为 3 秒是硬底线；实际交付请按 20–120 秒来选。

## 时间轴怎么取

必须落在**整句边界**上，取自 `transcript.json`：

```json
{"id": 42, "start": 305.2, "end": 365.8, "text": "……", "suspicious": false}
```

```bash
# 找句子
python - <<'PY'
import json
t = json.load(open("workdir/transcript.json", encoding="utf-8"))
for s in t["sentences"]:
    if 280 <= s["start"] <= 400:
        print(s["id"], s["start"], s["end"], s["text"])
PY
```

- 首尾各留 1–3 秒上下文（直接前推一句的 `start` / 后延一句的 `end` 也行）。
- `suspicious: true` 的句子不要当片段开头（容易带着口误进画面）。

## 各场景选片标准

### highlight（默认）

| 分数 | 含义 |
|---|---|
| 90–100 | 完整 demo、结论性判断、强反差、金句、现场反应 |
| 75–89 | 清晰解释、具体例子、可复用方法 |
| 60–74 | 给邻近片段铺垫的上下文 → 放 `segments` |
| <60 | 跳过 |

### meeting

- 最高分：**决定**、带负责人的行动项、截止时间
- 次高：风险、阻塞、未决问题
- 闲聊不进 `highlights`，必要时放 `segments`
- `takeaways` 写成「[负责人] 要在 [时间] 前完成 [事]」

### course

- 一个片段 = 一个可教学单元，边界卡在话题切换处
- `title` 写成知识点名（「三分钟讲懂注意力机制」而不是「第二节课」）
- `takeaways` 是学完能复述的结论

### live

- 看画面：事件高峰、关键操作、观众反应、比分变化、转折点
- 无口播的段必须 `frames --interval 5` 抽帧确认，别只靠字幕
- `quote` 可以空，但 `summary` 要写清楚"画面里发生了什么"

### report

- 优先：论点、数据、证据、结论、前后矛盾
- `takeaways` 里写「需要核实：…」

## 好的片段长什么样

```json
{
  "start": 1248.3,
  "end": 1302.9,
  "title": "为什么 3 秒就够：切片阈值背后的取舍",
  "summary": "作者用两个反例说明片段太短会被系统判为噪声，并给出 20 秒下限的来由。",
  "reason": "独立成立的推理段，听完就懂结论，不依赖前文。",
  "score": 91,
  "tags": ["方法论", "反例"],
  "quote": "短到三秒，观众还没进入语境，这段就已经结束了。",
  "takeaways": ["片段下限不是审美问题，是信息密度问题"]
}
```

反面例子：`"title": "第二部分"`、`start` 落在半句话中间、`reason` 写「很精彩」（没说明为什么）。