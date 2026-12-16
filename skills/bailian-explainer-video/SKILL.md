---
name: bailian-explainer-video
description: >-
  把产品资料（文档/CHANGELOG/PR/截图）做成带中文配音的功能讲解视频：分幕剧本、现场视觉设计、
  bl TTS 配音、Remotion 渲染、ffprobe 复核。当用户要求把资料做成介绍视频/讲解视频时使用；
  不适用实拍剪辑、已有视频混剪、纯文生视频素材。
metadata:
  author: Qinxuan
  version: 1.2.0
  tags:
    - video
    - remotion
    - tts
    - bailian
    - explainer
---

# 资料 → 产品功能介绍讲解视频

把一份产品资料变成带中文配音的讲解短片：代码渲染画面（Remotion）+ bl TTS 配音 + ffmpeg 复核。
视觉风格**每次任务现设计**，本 skill 只固化管线、时间轴契约与复核门禁；template/ 是灰阶中性起点，不是风格模板。

## Purpose 概述

面向「有一份产品资料，想要一支能直接发的功能介绍短片」的场景。六阶段管线 + 三道确认门禁
（G1 剧本 / G2 额度 / G3 渲染），产出前必须过 `scripts/review.sh` 复核三件套。
依赖百炼 CLI（`bl`）与 Remotion。任何 API Key 不得写入文件。

## When to use / 不适用

- 用：用户给资料（文档、CHANGELOG、PR、网页、截图）要一支产品功能介绍/讲解/最佳实践小视频。
- 不用：实拍或录屏素材剪辑、已有视频混剪（走剪辑类 skill）；只要文生视频/图生视频素材（走 `bailian-gen`）；只要脚本不出片（直接写剧本即可）。

## 百炼 CLI 依赖

安装或升级前须取得用户授权，也可交由已安装的 `bailian-cli` Skill 处理。

- 首次使用百炼 CLI 前，运行 `bl --version`。
- 若未安装，按[官方安装指引](https://bailian.aliyun.com/cli/install.md)安装，再运行 `bl --version` 验证。

## Prerequisites 前置条件（环境探测与 hand-off 边界）

先读 [references/environment.md](references/environment.md)：bl 探测、鉴权、ffmpeg/ffprobe、Chrome 路径、shell 约定。

| 前置项 | 怎么确认 | 缺失时 |
| --- | --- | --- |
| bailian-cli（`bl`） | `command -v bl`，按上节核对版本 | 按「百炼 CLI 依赖」处理 |
| DashScope 鉴权 | `DASHSCOPE_API_KEY` 环境变量，或 `bl auth login` | 走 `bailian-protocol`；key 永不写进 skill/脚本/工程文件 |
| ffmpeg / ffprobe | `command -v ffmpeg ffprobe` | 提示用户 `brew install ffmpeg`，不自动装 |
| 浏览器（Remotion） | 探测本机 Chrome/Chromium/Edge 路径 | 传 `--browser-executable`；都没有则让 remotion 联网下载 |
| Node + pnpm | `zsh -lic 'node -v && pnpm -v'` | 非交互 shell 拿不到 fnm 管理的 Node，命令一律走登录式 zsh |

- 鉴权 / consent / 错误上报 → 软 hand-off `bailian-protocol`。
- `bl speech/image/video/vision` 的 flag 细节 → 软 hand-off `bailian-gen`；本 skill 只写「管线里怎么用」。
- Remotion 通用规则（音频/字体/序列/测量文本）→ 软引用 `remotion-best-practices` 对应 rules；本 skill 只固化对话驱动幕结构这一私有契约。

## 六阶段管线

工作目录：每个任务新建 `~/bl/<topic>-video/`（或用户指定），`zsh <skill>/scripts/scaffold.sh --dest <dir> --name <pkg> --id <CompositionId>` 起步。

| 阶段 | 产物 | 详见 | 门禁 |
| --- | --- | --- | --- |
| ① 资料理解 | `notes.md` 事实清单（每条带出处） | [script-and-pacing](references/script-and-pacing.md) | vision describe 计入 G2 |
| ② 剧本撰写 | `script.md` 视频剧本 → 确认后提取 `lines.json` | [script-and-pacing](references/script-and-pacing.md) | **G1 剧本确认** |
| ③ 视觉设计 | 改 `src/theme.ts` token + 每幕 `src/scenes/*.tsx` | [visual-design](references/visual-design.md) | still 单帧风格确认；生图计入 G2 |
| ④ TTS 配音 | `public/audio/*.wav` + `src/dialogue.json` + `boundaries.json` | [tts-production](references/tts-production.md) | **G2 额度确认** |
| ⑤ 装配渲染 | `out/<name>.mp4` | [render-and-review](references/render-and-review.md) | **G3 渲染确认** |
| ⑥ 复核交付 | `out/review/`（规格/静音/抽帧）+ 交付说明 | [render-and-review](references/render-and-review.md) | 三件套全绿才交付 |

## Consent gates（硬规则）

- **G1 剧本确认**：`script.md`（头部：标题/目标时长/受众/风格方向/角色与音色阵容；逐幕：画面布局与动画节拍、角色台词全文、预估时长、notes.md 事实出处）必须给用户过目并**明确确认**后才进③④；改稿后重新确认。台词以确认版剧本为唯一真相。
- **G2 额度确认**：调 bl 前报「TTS 行数 × 预估秒数、模型/音色；生图张数」给用户确认；vision describe 同计。
- **G3 渲染确认**：告知预估耗时后**后台**执行渲染，期间可用 still 预览。
- 任何 API key 不写入 skill/脚本/工程文件；只依赖 `DASHSCOPE_API_KEY` 环境变量或 `bl auth login`。

## Instructions（按需加载）

按阶段调用脚本，缺什么先读对应 reference；node / pnpm / remotion 一律用 `zsh -lic "node -v"` 这种登录式
zsh 形式执行（fnm 管理的 Node 在非交互 shell 里取不到），skill 脚本用解释器显式调用。

- 起步：运行 `scripts/scaffold.sh` 建工程目录，再执行 `zsh -lic "pnpm install"` 安装依赖。
- 写剧本 / 提取台词：使用 `references/script-and-pacing.md`，产出 script.md 与 lines.json。
- 配音：调用 `scripts/synth-dialogue.sh`，再执行 `scripts/build-dialogue.mjs` 回测时长。
- 渲染 / 复核：运行 `scripts/review.sh`，三件套全绿才交付。

| 何时 | 读/执行 |
| --- | --- |
| 环境探测、bl/ffmpeg/Chrome 缺失 | [references/environment.md](references/environment.md) |
| 写 notes.md / script.md / lines.json | [references/script-and-pacing.md](references/script-and-pacing.md)（含剧本模板） |
| 定 token、画幕、still 确认 | [references/visual-design.md](references/visual-design.md) |
| 选音色、跑 synth、回测时长 | [references/tts-production.md](references/tts-production.md) + `scripts/synth-dialogue.sh`、`scripts/build-dialogue.mjs` |
| 渲染、估时、复核、回修 | [references/render-and-review.md](references/render-and-review.md) + `scripts/review.sh` |
| 想看一个完整成品长什么样 | [references/case-oauth-explainer.md](references/case-oauth-explainer.md)（蓝色 PPT 仅案例） |
| 新任务起步 | `scripts/scaffold.sh` |

## template/ 脚手架内含文件

`scripts/scaffold.sh` 整体拷贝下列文件到任务目录并替换 `__PROJECT_NAME__` / `__COMPOSITION_ID__` 占位符。
它们是灰阶中性起点（非风格模板），③ 阶段按现设计覆盖 `theme.ts` 与幕组件，不要留着示例幕交付。

| 文件 | 作用 | 通常改不改 |
| --- | --- | --- |
| `template/package.json` | Remotion 依赖与脚本入口，`__PROJECT_NAME__` 由 scaffold 替换 | 改包名/加插件 |
| `template/tsconfig.json` | TS 编译配置（JSX、ESNext） | 一般不改 |
| `template/remotion.config.ts` | 渲染默认值（并发、输出目录） | 按机器调 |
| `template/src/index.ts` | 注册 Root，Remotion 入口 | 不改 |
| `template/src/Root.tsx` | `<Composition>` 声明，`__COMPOSITION_ID__` 由 scaffold 替换；时长由 boundaries 回灌 | 改 id/尺寸 |
| `template/src/scenes/index.ts` | 幕 id → 组件的注册表 | 加幕时改 |
| `template/src/scenes/ExampleScene.tsx` | 灰阶示例幕，命名与节拍参照 | 替换为真实幕 |
| `template/src/components.tsx` | 通用部件（标题、要点、代码卡） | 按需扩展 |
| `template/src/theme.ts` | 颜色/字号 token 与 FPS、LEAD/GAP/TAIL 常量 | ③ 必改 |
| `template/src/timeline.ts` | `gapOf` 等帧换算（旁白幕 q=0 折叠 GAP） | 一般不改 |
| `template/src/dialogue.json` | 占位配音数据，④ 由 `scripts/build-dialogue.mjs` 覆写 | 勿手改 |

## 可用脚本

| 脚本 | 作用 | 调用方式 |
| --- | --- | --- |
| `scripts/scaffold.sh` | 拷 template 到任务目录，替换包名与 Composition id | `zsh "$SKILL/scripts/scaffold.sh" --dest <dir> --name <pkg> --id <Id>` |
| `scripts/synth-dialogue.sh` | 逐行 TTS 出 wav，按输入指纹决定复用还是重合成 | `zsh "$SKILL/scripts/synth-dialogue.sh" --project <dir> --rate 1.2` |
| `scripts/build-dialogue.mjs` | ffprobe 实测配音时长，回灌 dialogue.json + boundaries.json | `node "$SKILL/scripts/build-dialogue.mjs" --project <dir>` |
| `scripts/review.sh` | 复核三件套（规格 / 静音 / 按幕抽帧） | `zsh "$SKILL/scripts/review.sh" --project <dir> --mp4 out/<name>.mp4` |
| `scripts/review-check.mjs` | review.sh 的比对内核，不单独调用 | 由 `scripts/review.sh` 调用 |

宿主提供脚本执行工具时，可直接 `run_script(script="scripts/synth-dialogue.sh", args=["--project", "<dir>", "--rate", "1.2"])`；
没有该工具就用上面的 `zsh` / `node` 直调。脚本不带执行权限位，**不要 chmod**，一律显式指定解释器。

## Examples 示例

一次完整跑法（示例：把某功能的 CHANGELOG 做成 8 幕对话片，约 150s）：

```sh
SKILL="$HOME/.agents/skills/bailian-explainer-video"
zsh "$SKILL/scripts/scaffold.sh" --dest ~/bl/oauth-video --name oauth-video --id ExplainerVideo
# 读资料 → 写 notes.md → 写 script.md → 交用户确认（G1）→ 提取 lines.json / voices.json
zsh "$SKILL/scripts/synth-dialogue.sh" --project ~/bl/oauth-video --rate 1.2   # G2 确认额度后
node "$SKILL/scripts/build-dialogue.mjs" --project ~/bl/oauth-video
zsh -lic "cd ~/bl/oauth-video && pnpm install"
zsh -lic "cd ~/bl/oauth-video && pnpm exec remotion render src/index.ts ExplainerVideo out/oauth.mp4"
zsh "$SKILL/scripts/review.sh" --project ~/bl/oauth-video --mp4 out/oauth.mp4
```

期望输出（全绿才交付）：

```text
PASS resolution 1920x1080 | 1920x1080
PASS fps 30 | 30/1
PASS duration within 1s | 151.45s vs expected 151.43s
REVIEW_AUTOMATED_PASS
```

## 交付门禁

- `scripts/review.sh` 三件套全绿：ffprobe 规格（时长±1s、1920×1080、30fps、h264+aac）；silencedetect 静音区对照 boundaries.json；按幕抽帧目验无溢出/黑帧。
- 画面与配音文案逐条对 `notes.md` 与**确认版 script.md**（幕序/画面要素/台词一致，防 hallucinate）。
- 交付物：mp4 + script.md + dialogue.json + 抽帧图 + 复核输出。
- 回修循环：布局→改 scene 先 still 验证再全量；配音→改 script.md 对应幕→重新 G1→单行重合成→build→重渲。同一问题修 2 次仍失败→上报用户，不硬交付。

## Limitations 限制（已知约束）

**能力范围**

- 只做「代码渲染画面 + TTS 配音」的讲解片。实拍或录屏素材剪辑、已有视频混剪不在范围内（走剪辑类 skill）；只要文生视频 / 图生视频素材走 `bailian-gen`。
- **每幕最多 2 条台词**（单人旁白 1 条，或一问一答 2 条），这是 build-dialogue 的硬校验。三人对话、群聊、主持加多嘉宾需要改代码才出得来。
- 画面动效只有淡入、上移、弹出三种入场和终端打字机，**没有转场、路径动画或视频级动效**；需要就自己写 Remotion 组件。
- 每幕只有问、答两条音轨，**没有背景音乐位**；台词文字是画在对话带里的内嵌字幕，**不导出 srt 或外挂字幕**。
- 外部截图只能整张静态贴入（放 `public/` 下用 `<Img>` 引入）。裁剪、局部放大、箭头标注、打码**没有现成组件**。

**精度与容量**

- 时长预估按中文标定，中文误差约 ±20%；**英文台词会把预估低估约 4 倍**，动画节拍一律用实测答秒。
- 音色与模型绑定，跨模型复用音色会失效；rate 或台词改动后必须重跑时长回测。
- 渲染耗时与机器强相关，必须实测外推。超过约 3 分钟要拆成多个 Composition 分段渲染再拼接，而复核一次只认一份 boundaries，**分段片只能按段各复核一次，拼好的整片没有复核口径**。
- 画面信息密度受 1080p 与中文字号下限约束。台词过长要靠**改写压缩小句**（并列项交给画面）——实测拆幕不会减少 TTS 换气，只会把停顿从幕内挪到幕间。

## Troubleshooting 常见问题（现象 / 原因 / 处理）

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| TTS 报 unknown option 或参数解析失败 | 台词以 `--` 开头被当成 flag | 走 synth 脚本（一律 `--text-file`），不要手拼 `--text` |
| bl 返回 401 / 鉴权失败 | 未登录或 `DASHSCOPE_API_KEY` 缺失 | `bl auth login`；key 不写进任何文件；细节 hand-off `bailian-protocol` |
| 渲染卡在下载 headless shell | 代理环境变量劫持下载 | 探测本机浏览器传 `--browser-executable`，或加去代理前缀 |
| 动画与配音错位、末位元素不出现 | 改了 rate/台词没回测，或节拍双重缩放 | 重跑 build-dialogue；节拍写 start + 比例 × 实测答秒 |
| review 报 stray silence FAIL | 某行配音缺失/截断，或 boundaries 已过期 | 看 `out/review/silence-long.txt` 定位；重跑 build 再复核。句读处 0.35–0.75s 换气只出 INFO，不算失败 |
| still / render 几秒内 SIGABRT 或启动即退 | 受限执行环境里拉不起浏览器进程，不是工程问题 | 先用一条最便宜的渲染探测确认，再改到宿主 / 非沙箱执行，别反复重试 |
| review 报缺配音 | 某行 wav 不存在或指纹不匹配 | 按提示补跑 synth（指纹机制会自动重合成变更过的行） |
| synth 报 `SYNTH_FAILED` 且 0 条音频 | lines.json/voices.json 非法或有效台词 0 条；或 `bl` 返回 0 却没落出 wav | 按报错行修 JSON/音色再跑，别把无音频成片当成功交付；解析失败不会打印 `SYNTH_ALL_DONE` |
| 抽帧目录为空 | 抽帧失败但被忽略 | review.sh 已把抽帧失败计入退出码；检查 ffmpeg 是否可用 |
| 听感发碎、停顿偏多 | 单条台词小句太多（实测 99 字含 7 个「，。；」会出 5 个内部停顿） | 看 build-dialogue 末尾的 CHOPPY_LINES 定位到行，改写压缩小句、并列项交给画面；拆幕无效 |
| 英文片 G2 报出的额度明显偏小 | 预估公式按中文标定，英文会低估约 4 倍 | 先合成一行拿实测秒再按行数外推上报，别直接用预估秒 |
