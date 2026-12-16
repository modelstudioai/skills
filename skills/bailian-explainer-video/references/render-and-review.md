# ⑤⑥ 装配渲染与复核

## 时间轴数学契约（template 已固化，改代码时保持一致）

常量：FPS=30、1920×1080、LEAD=0.4s、GAP=0.3s、TAIL=0.7s（theme.ts）。

- 旁白幕 q=0 时 GAP 折叠为 0（timeline.ts `gapOf`）。
- `sceneFrames(q,a) = ceil((LEAD + q + gapOf(q) + a + TAIL) * FPS)`
- 幕内音频：问在 LEAD 处、答在 `answerStartOf(q) = LEAD + q + gapOf(q)` 处（SceneFrame 的 Sequence）。
- Root：`Sequence from=累计offset durationInFrames=sceneFrames premountFor={FPS}`；`Composition durationInFrames=totalFrames`。
- build-dialogue.mjs 用同一公式产 boundaries.json；**三处（timeline/Root/build）公式必须一致**。

## 渲染（G3）

Chrome 探测见 `references/environment.md`（不写死路径）。告知用户预估耗时后**后台**执行：

```sh
zsh -lic 'cd <project> && pnpm exec remotion render src/index.ts <Id> out/<name>.mp4 --browser-executable="<Chrome 路径>"'
```

- 估时：先渲 5s 片段（`--frames=0-149`）测秒/帧，再乘 totalFrames 外推；1080p30 经验值约 0.3–1s/帧（机器差异大，务必实测）。
- 保留默认日志（`--log=error` 没有进度，后台任务无法估进度）。
- Remotion 先写临时 pre-encode 文件、结束原子替换 out/<name>.mp4；中途看到半成品文件不代表失败。
- 渲染期间可用 still 预览其它幕，不占渲染进程。
- >3min 的片：按幕拆成多个 Composition 分段渲染，再 `ffmpeg -f concat -safe 0 -i list.txt -c copy out/full.mp4` 拼接（静音窗口复核按段跑）。

## 复核三件套

```sh
zsh <skill>/scripts/review.sh --project <dir> --mp4 out/<name>.mp4
```

自动化部分（全绿才继续）：
1. ffprobe 规格：时长 vs boundaries.totalSeconds ±1s、1920×1080、30fps、h264+aac。
2. 静音走**两遍**，阈值不同（`out/review/silence.txt` 与 `silence-long.txt`）：
   - `d=0.35`：正向核对 boundaries 的静音窗口确实出现（合并相邻窗口后 ±0.35s 匹配；<0.35s 的幕内 gap 不上报、不判失败）。
   - `d=1.2`：反向抓「台词中间掉了一大段」（某行没配上、音画错位）。只有落在预期窗口外且 ≥1.2s 才 FAIL。
   - 分档依据（实测）：TTS 在分号/逗号处的**正常换气只有 0.35–0.75s**（峰值约 −32~−36 dBFS，确实是真空档），
     幕间结构静音 ≥1.3s。所以异常静音必须用更长阈值，否则长句会被整排误判。
     脚本会把这些短档位以 `INFO clause-boundary breaths: N` 输出，不参与门禁。N 偏多是**台词写法问题**，
     定位手段是 build-dialogue 末尾的 `PAUSE_DENSITY` / `CHOPPY_LINES` 报告（按行测内部停顿，与幕结构无关）。
   - 换音色/语速后分布不同可用 `REVIEW_STRAY_MIN` 微调，**不要**去动 `d=0.35` 那遍，也**不要**收紧 dB 阈值
     （实测换气档峰值就在 −32~−36 dB，调 dB 只会让检测变得不稳定）。
3. 按幕中点与末段（幕尾 −0.6s）抽帧到 `out/review/frames/<sceneId>.png` 与 `<sceneId>-late.png`：中点看溢出，末段看顺序弹入元素是否齐全。

人工部分（agent 必做，脚本不替代）：
- Read 每张抽帧图：无文字溢出/截断、无黑帧、元素与剧本画面描述一致。
- 文案追溯：画面文字与配音台词逐条对 `notes.md` 与**确认版 script.md**（幕序/画面要素/台词一致；BREAKING 语义不得说反）。
- 听感抽查（可选）：`ffmpeg -ss <start> -t <a> -i mp4 out/check.wav` 抽一段确认音色/语速/无截断。

## 回修循环

- 布局/溢出 → 改 scene → **先 still 该幕验证** → 再全量重渲 → review。
- 配音/台词 → 改 script.md 对应幕 → **重新 G1 确认** → 同步 lines.json 单行 → synth（已有 wav 跳过，只重合成改的行；必要时删该 wav 或 --force 单行）→ build → 重渲 → review。
- 同一问题修 2 次仍失败 → 停，上报用户现状与证据，不硬交付。

## 交付物

mp4 + script.md（确认版）+ dialogue.json + boundaries.json + out/review/（specs/silence/frames）+ 一段交付说明（时长/幕数/音色/复核结论）。
