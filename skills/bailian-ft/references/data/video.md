# 准备万相图生视频微调数据

先从目标模型和任务确定每条样本需要哪些帧。北京地域的万相视频微调使用 SFT-LoRA。已知 `wan2.2-kf2v-flash` 就按首尾帧准备，`wan2.2-i2v-flash`、`wan2.5-i2v-preview` 按首帧准备。`wan2.7-i2v` 同时支持两种任务，沿用用户要控制首帧还是首尾两帧的约定。只问数据质量时，交付材料检查结果即可。[万相微调指南](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)

## 选片、清洗和标注

1. **先定要学的变化。** 一批素材训练一个可辨认的特效、人物动作或运镜。动作交互可选实拍，特效可从生成结果中挑选，精确的镜头轨迹可用三维渲染。先看一个完整片段，记下运动的起点、方向、速度、结束状态，再用同一标准筛其余素材。
2. **剪到动作完整。** 去掉反方向、动作截断、带水印字幕、黑边或噪点的片段。目标是 5 秒内完成的动作，可剪成 4–5 秒并保留完整起落。各类主体、背景、视角、画幅和距离要有变化，各风格数量尽量均衡。统计清洗后的独立片段数。官方建议至少 10 条，常用推荐为 20–100 条。相同原片的不同裁剪、抽帧和复本留在同一数据划分内。
3. **按目标模型查媒体。** 首尾帧支持 BMP、JPEG、PNG、WEBP，目标视频支持 MP4、MOV。逐文件读取媒体宽高，每边最多 4096 像素。官方建议万相 2.2 素材取 2–5 秒，2.5、2.7 取 2–10 秒。时长建议用于选片。单张图、单段视频没有另列字节上限，整个压缩包仍受大小限制。
4. **逐条写标注。** 写清开场主体与背景，并按时间顺序描述实际运动。要复现固定特效时，可给它取一个少见的触发词，训练与验证沿用同一拼写和运动表述，只替换随片段变化的主体、环境。逐片检查标注、首帧、尾帧和目标视频是否属于同一动作。 [官方采集与清洗建议](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide#数据收集和清洗)

## 按任务和用途打包

训练 ZIP 提供目标视频。显式验证 ZIP 用来在各个评估节点生成预览，只需提供输入帧与标注。省略显式验证时，平台支持从训练集划分。每个 ZIP 的根目录放 UTF-8 的 `data.jsonl`，清单最大 **20 MB**，每行写一个 JSON 对象。首帧包可把图片和视频平铺在根目录，首尾帧包按 `image/`、`video/` 分放。使用包内相对路径，并核对每一条路径。以下各例分别是一个包的一行。

**首帧训练（i2v）**，同包放 `tile_start.png` 和 `tile_slide.mp4`。

```jsonl
{"prompt":"白色桌面上，蓝色方块位于左侧。v7slide 方块匀速滑向右侧并停住。","first_frame_path":"tile_start.png","video_path":"tile_slide.mp4"}
```

**首帧验证（i2v）**，同包放独立验证素材 `circle_start.png`。

```jsonl
{"prompt":"灰色桌面上，黄色圆片位于左侧。v7slide 圆片匀速滑向右侧并停住。","first_frame_path":"circle_start.png"}
```

**首尾帧训练（kf2v）**，`image/` 内放同一段视频的起止帧，`video/` 内放完整视频。

```jsonl
{"prompt":"白色桌面上，蓝色方块位于左侧。v7slide 方块匀速滑向右侧并停住。","first_frame_path":"image/tile_start.png","last_frame_path":"image/tile_end.png","video_path":"video/tile_slide.mp4"}
```

**首尾帧验证（kf2v）**，`image/` 内放独立验证素材的两张帧图。

```jsonl
{"prompt":"灰色桌面上，黄色圆片位于左侧。v7slide 圆片匀速滑向右侧并停住。","first_frame_path":"image/circle_start.png","last_frame_path":"image/circle_end.png"}
```

## 本地验证与交付

对每个包沿用已知 `path`，按[单文件上限和校验命令](files.md#单文件上限与存储配额)选择全量检查。通常运行 `bl dataset validate --file "$path" --schema video --full-validate --output json`。万相指南所示 API 路径规定 ZIP ≤1 GB；另外核对所用 CLI 上传端点能否受理该模型的 ZIP。报告应分别写明样本用途、任务类型、通过的行数、全包媒体检查覆盖量和待核项。

| 看到的结果 | 怎样修正和复验 |
| --- | --- |
| `MISSING_PROMPT`、`EMPTY_PROMPT` 或 `DANGLING_MEDIA_REFS` | 用行号定位缺描述的样本，用回执中的文件名定位悬空引用。补真实画面描述或修正路径与包内文件后，重打包并重跑原命令。 |
| 针对首尾帧任务，CLI 输出 `valid: true`，某行却只有首帧 | 通用 `video` 校验同时接纳首帧任务和验证数据。逐行另核对任务与角色，首尾帧任务要有对应尾帧，训练行还要有目标视频。缺输入时报告行号及字段，保留原任务，补齐后再验。 |
| 路径已通过，但出现 `UNUSUAL_MEDIA_EXT`，或视频无法正常播放 | 用媒体解码工具逐件打开，读实际格式、宽高和时长，检查全片及首尾帧。必要时从原素材重导、转码或裁剪，并同步清单。CLI 全量解析 JSONL，包内引用仅抽查，格式警告或退出码都不能代替逐件核验。 |

准备完成后保留训练与验证各自的文件或已核实的 Files ID。交接视频任务用 `bl finetune video create` 的 `--datasets`、`--validations`。万相 2.7 首尾帧还需要请求里的 `task_type=kf2v`，用 `bl finetune video create --help` 核对本机能否传入此参数。若没有入口，交付已准备的数据及待核的提交能力，避免按默认首帧任务开训。 [百炼 CLI 微调命令](https://help.aliyun.com/zh/model-studio/cli/finetune)
