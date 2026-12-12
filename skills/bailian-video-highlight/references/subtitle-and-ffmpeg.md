# 字幕生成与 ffmpeg 切片

## 1. 字幕是怎么来的

`transcript.json` → 按 `cuts`/`drop_sentences`/句间停顿切出**保留段** → 每段内的句子裁到段边界 → 平移到成片时间轴 → 按 `--max-chars` 折行 → `clips/NN.srt`。

```
源片：[305.2, 365.8]  
保留段：[305.2, 330.4] + [336.1, 365.8]   （中间 5.7s 停顿被掐掉）
成片：[0, 25.2] + [25.2, 54.9]              （字幕整句平移，不会错位）
```

规则（脚本已实现）：

- 句间停顿 > `--trim-silence`（默认 1.5s）直接掐掉，两侧各留 `--hold/2`（默认 0.15s）
- 与保留段相交但不足 0.3s 的句子直接丢（避免闪一下的残句）
- 一句话折成 N 行时，把该句时长按字数比例分给各行；**每条字幕最多两行**
- 折行不拆英文/数字术语（`Agents API`、`ffmpeg` 整词不拆），优先断在标点，行首不留标点
- 长句切成多块时，尾块只剩几个字会收窄行宽重排，不出现「础数据。」这种孤字条
- 相邻字幕不重叠，最短显示 0.8s
- SRT 时间格式 `HH:MM:SS,mmm`，UTF-8 无 BOM

## 2. 三种字幕模式

| 模式 | 参数 | 产物 | 适用 |
|---|---|---|---|
| 硬字幕 | `--sub-mode burn`（默认） | 字幕烧进像素 | 直接发小红书/抖音/微信，改字要重切 |
| 软字幕 | `--sub-mode soft` | `mov_text` 字幕轨 | 还要二次编辑、要能关字幕 |
| 无字幕 | `--sub-mode none` | 纯净片段 | 后期自己在剪辑软件加 |

**发布到平台一律用 burn**：平台转码经常丢字幕轨。

## 3. 样式参数

```bash
--font "Microsoft YaHei"   # macOS: PingFang SC / Linux: Noto Sans CJK SC
--font-size 20             # 按画高调，1080p 一般 20–28
--max-chars 18             # 每行字数，中文 14–18，再宽会顶到边
--margin-v 28              # 距底边像素
--no-style                 # 关掉全部 force_style，用 libass 默认
```

内部固化的样式（可按需改脚本 `cmd_cut` 里的 `style` 字典）：

```
PrimaryColour=&H00FFFFFF   白字
OutlineColour=&H00000000   黑描边
BorderStyle=1, Outline=1.4, Shadow=0
Alignment=2                底部居中
```

要点：

- **字体名必须是系统里真实存在的名称**，否则 libass 回退成方块或衬线体。Windows 用 `Microsoft YaHei`，macOS 用 `PingFang SC`，Linux 用 `Noto Sans CJK SC`。
- 字号对不上就用 `--font-size` 调，不要改视频缩放——缩放会毁清晰度。
- 想做成「大字报」样式：`--font-size 36 --max-chars 10 --margin-v 60`。

## 4. ffmpeg 命令长什么样

### 单段（窗口内没有停顿要切）

脚本实际执行（在 `clips/` 目录里跑，用相对文件名避开 Windows 路径转义地狱）：

```bash
ffmpeg -y -hide_banner -loglevel error \
  -ss 1248.300 -to 1302.900 -i "/abs/path/source.mp4" \
  -vf "subtitles=03.srt:force_style='FontName=Microsoft YaHei,FontSize=13,...'" \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p \
  -c:a aac -b:a 128k -movflags +faststart 03.mp4
```

### 多段拼接（掐掉停顿/废话后）

一次编码完成，不落中间文件：

```bash
ffmpeg -y -hide_banner -loglevel error -ss 1366.900 -to 1469.010 -i source.mp4 -filter_complex "\
[0:v]trim=start=0:end=52.74,setpts=PTS-STARTPTS[v0];\
[0:a]atrim=start=0:end=52.74,asetpts=PTS-STARTPTS[a0];\
[0:v]trim=start=54.33:end=78.79,setpts=PTS-STARTPTS[v1];\
[0:a]atrim=start=54.33:end=78.79,asetpts=PTS-STARTPTS[a1];\
[v0][a0][v1][a1]concat=n=2:v=1:a=1[vc][ac];\
[vc]subtitles=05.srt:force_style='…'[vsub]" \
  -map "[vsub]" -map "[ac]" -c:v libx264 -preset medium -crf 20 -c:a aac clips/05.mp4
```

要点：

- `trim` 的时间是**相对于 `-ss` 之后的 0**，不是源片绝对时间；每段都 `setpts=PTS-STARTPTS` 才能无偏移拼接。
- 字幕在 concat **之后**烧：SRT 已经按保留段重建过，直接对成片时间轴。
- 音频要成对 `atrim/asetpts`，否则音画会越拼越偏。
- 无音轨的源片加 `--no-audio`（脚本会走纯视频分支）。

为什么这样写：

- `-ss/-to` 在 `-i` **之前** + 重编码 = 帧精确（fast seek 后再解码到目标帧）。只用 `-c copy` 会在关键帧处抖动，字幕和画面错位。
- `subtitles=` 吃的是**片段相对时间**的 SRT，因为我们先做了平移。
- `subtitles=` 里只写**文件名**：ffmpeg 以 `cwd=clips` 运行。绝对路径里的盘符、反斜杠、甚至用户名里的单引号（`xu'jing`）都会被 filtergraph 解析器吃掉，报 `No option name near`。
- `force_style` 用单引号包裹，逗号分隔，晴天不要在值里再放逗号。
- `-pix_fmt yuv420p` 保证所有播放器/平台都能播。
- `+faststart` 让网页拖动进度条即时。

## 5. 验收方法（不靠人眼也能查）

### 字幕真的烧进去了吗

抽一帧底部区域算亮度均值，和 `--sub-mode none` 的同片段对比：

```bash
ffmpeg -y -ss 2 -i clips/01.mp4 -frames:v 1 \
  -vf "crop=iw:ih*0.25:0:ih*0.72,format=gray" -f rawvideo /tmp/band.gray
python -c "b=open('/tmp/band.gray','rb').read(); print(sum(b)/len(b), sum(1 for x in b if x>200))"
```

有字幕：`>200` 的亮像素明显 > 0，均值更高。实测样例：有字幕 `mean 47.3 / 10330 bright`，无字幕 `mean 40.0 / 0 bright`。

### 时长对不对

```bash
ffprobe -v error -show_entries format=duration -of csv=p=0 clips/01.mp4
# 没有 ffprobe：
ffmpeg -hide_banner -i clips/01.mp4 2>&1 | grep Duration
```

### 字幕文本对不对

```bash
diff <(sed -n '1,40p' clips/01.srt) <(预期文本)
```

## 6. 常见故障

| 现象 | 原因 | 处理 |
|---|---|---|
| `No such filter: 'subtitles'` | ffmpeg 精简构建没带 libass | 换 gyan.dev essentials / homebrew / apt 版本 |
| 字幕全是方块 | 字体名不存在或缺中文字体 | `--font` 换成系统真实字体名 |
| 字幕显示上一句的尾巴 | 时间轴重叠没清理 | 检查 `transcript.json` 句子是否重叠（`fix-transcript` 后仍可能），必要时手调那句的 `end` |
| 画面糊 | CRF 太高 | `--crf 18`（默认 20） |
| 切片开头黑屏/卡一下 | 关键帧不在起点 | 保持默认重编码；不要用 `-c copy` |
| 文件很大 | crf + preset 组合偏高质量 | `--preset veryfast --crf 22` 换体积 |
| Windows 上字幕滤镜报路径错误 | 路径里有 `:` 和中文 | 脚本已在 `clips/` 目录用相对名执行；自定义命令时照做 |

## 7. 批量重切

改了 `clip_plan.json`（含 `cuts`/`drop_sentences`）或 `transcript.json` 后重切：

```bash
python highlight_clip.py cut <video> --plan clip_plan.json --transcript transcript.json \
  --output-dir clips --dry-run          # 打印「原窗口 → 成片时长（几段，剔除多少秒，几条字幕）」
python highlight_clip.py cut <video> --plan clip_plan.json --transcript transcript.json \
  --output-dir clips                    # 再切
```

`cut` 每次都覆盖输出目录里的同名文件，不会残留旧片段（文件名按序号）。

想恢复「不掐停顿」的整段版：`--trim-silence 0`；只想轻微收紧：`--trim-silence 2.5 --hold 0.5`。
